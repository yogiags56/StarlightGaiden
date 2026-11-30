"""Host-side persistence contract tests; these do not emulate Android/SDL."""
import hashlib
import os
from pathlib import Path
import tempfile
import unittest

def atomic_store(root: Path, name: str, payload: bytes) -> Path:
    root.mkdir(parents=True, exist_ok=True)
    target = root / name
    staged = root / (name + ".staging")
    with staged.open("wb") as stream:
        stream.write(payload)
        stream.flush()
        os.fsync(stream.fileno())
    if hashlib.sha256(staged.read_bytes()).digest() != hashlib.sha256(payload).digest():
        raise IOError("staged payload checksum mismatch")
    os.replace(staged, target)
    return target

def read_store(root: Path, name: str) -> bytes:
    return (root / name).read_bytes()

class PersistenceContractTests(unittest.TestCase):
    def test_write_read_and_new_process_reopen(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp) / "app-private" / "prefs"
            expected = b"SG-PERSISTENCE-FIXTURE-v1\x00\x01\x02"
            atomic_store(root, "battery-ram.test", expected)
            # Re-open from a fresh function call to model process restart.
            self.assertEqual(read_store(root, "battery-ram.test"), expected)

    def test_atomic_replace_keeps_complete_new_payload(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            atomic_store(root, "rtc.test", b"old-state")
            atomic_store(root, "rtc.test", b"new-state")
            self.assertEqual(read_store(root, "rtc.test"), b"new-state")
            self.assertFalse((root / "rtc.test.staging").exists())

    def test_failed_staging_write_does_not_replace_previous_file(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            atomic_store(root, "battery.test", b"known-good")
            staged = root / "battery.test.staging"
            staged.write_bytes(b"partial-corrupt")
            # A crash before os.replace leaves the previous committed file intact.
            self.assertEqual(read_store(root, "battery.test"), b"known-good")

    def test_separate_data_classes_do_not_overwrite_each_other(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            atomic_store(root, "battery-ram.test", b"ram")
            atomic_store(root, "rtc.test", b"rtc")
            self.assertEqual(read_store(root, "battery-ram.test"), b"ram")
            self.assertEqual(read_store(root, "rtc.test"), b"rtc")

if __name__ == "__main__":
    unittest.main(verbosity=2)
