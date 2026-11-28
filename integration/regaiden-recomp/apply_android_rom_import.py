#!/usr/bin/env python3
"""Apply a guarded streaming ROM importer to the pinned Android upstream."""
from pathlib import Path
import argparse
MARKER = "STARLIGHTGAIDEN_ATOMIC_ROM_IMPORT"

def replace_once(text, old, new, label):
    count = text.count(old)
    if count != 1:
        raise RuntimeError(f"{label}: expected exactly one anchor, found {count}")
    return text.replace(old, new, 1)

def transform(source):
    if MARKER in source:
        return source
    source = replace_once(source, "import java.io.FileOutputStream;\n",
        "import java.io.FileOutputStream;\n", "Java imports")
    start = source.find("    private void handlePickedRomUri(Uri uri) {")
    end = source.find("    private void showErrorDialog(String message) {", start)
    if start < 0 or end < 0:
        raise RuntimeError("ROM import method boundaries not found")
    method = r"""
    // STARLIGHTGAIDEN_ATOMIC_ROM_IMPORT: bounded streaming validation and staged promotion.
    private void handlePickedRomUri(Uri uri) {
        File staged = new File(getFilesDir(), ROM_FILENAME + ".importing");
        File destination = new File(getFilesDir(), ROM_FILENAME);
        File backup = new File(getFilesDir(), ROM_FILENAME + ".previous");
        boolean promoted = false;
        try {
            MessageDigest digest = MessageDigest.getInstance("SHA-256");
            long total = 0;
            try (InputStream in = getContentResolver().openInputStream(uri);
                 FileOutputStream out = new FileOutputStream(staged, false)) {
                if (in == null) throw new java.io.IOException("Could not read selected document");
                byte[] buffer = new byte[8192];
                int count;
                while ((count = in.read(buffer)) != -1) {
                    total += count;
                    if (total > RE_GAIDEN_ROM_SIZE)
                        throw new java.io.IOException("Selected file is larger than expected");
                    digest.update(buffer, 0, count);
                    out.write(buffer, 0, count);
                }
                out.flush();
                out.getFD().sync();
            }
            StringBuilder actualHash = new StringBuilder(64);
            for (byte value : digest.digest())
                actualHash.append(String.format(java.util.Locale.ROOT, "%02x", value & 0xff));
            if (total != RE_GAIDEN_ROM_SIZE || !RE_GAIDEN_SHA256.equals(actualHash.toString()))
                throw new java.io.IOException("ROM validation failed: size=" + total + ", SHA-256=" + actualHash);

            if (backup.exists() && !backup.delete())
                throw new java.io.IOException("Could not remove stale ROM backup");
            if (destination.exists() && !destination.renameTo(backup))
                throw new java.io.IOException("Could not preserve existing ROM");
            if (!staged.renameTo(destination)) {
                if (backup.exists()) backup.renameTo(destination);
                throw new java.io.IOException("Could not promote verified ROM");
            }
            promoted = true;
            if (backup.exists()) backup.delete();
            Log.i(TAG, "Verified ROM imported: " + destination.getAbsolutePath());
            Toast.makeText(this, "ROM verified successfully! Starting Resident Evil Gaiden...", Toast.LENGTH_SHORT).show();
            startVerifiedGame();
        } catch (Exception e) {
            Log.e(TAG, "Failed to import ROM safely", e);
            if (!promoted && backup.exists() && !destination.exists() && !backup.renameTo(destination))
                Log.e(TAG, "Could not restore previous ROM after failed import");
            showErrorDialog("Failed to import ROM: " + e.getMessage());
        } finally {
            if (staged.exists()) staged.delete();
        }
    }

"""
    return source[:start] + method + source[end:]

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("upstream", type=Path)
    path = parser.parse_args().upstream.resolve() / "android/app/src/main/java/com/capcom/regaiden/GameActivity.java"
    original = path.read_text(encoding="utf-8")
    updated = transform(original)
    if updated != original:
        path.write_text(updated, encoding="utf-8")
        print("Applied guarded Android streaming ROM importer.")
    else:
        print("Android streaming ROM importer already applied.")

if __name__ == "__main__":
    main()
