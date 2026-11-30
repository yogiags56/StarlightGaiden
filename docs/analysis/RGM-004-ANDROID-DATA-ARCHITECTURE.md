# RGM-004 — Android Data Architecture

Working repository: `yogiags56/StarlightGaiden`
Reference: `sergiomanzur/regaiden-recomp`
Pinned reference revision: `e5befd20e67939d939319149d1c1177b8e6c5cd6`

## 1. Scope and status

This document defines the Android-local data layout and records the storage behavior found in the pinned upstream Android implementation. It is an architecture specification, not a claim that the proposed directories or asset manager are already implemented.

The Android build currently checks out the pinned upstream source during CI, applies StarlightGaiden integration scripts, and builds the upstream Android Gradle project. This repository does not currently contain a standalone Android application module. Runtime integration must therefore be applied through the guarded CI integration layer until a deliberate source-import decision is made.

## 2. Verified upstream behavior

### ROM onboarding

Inspected:
- `android/app/src/main/java/com/capcom/regaiden/GameActivity.java`
- `src/recompiled/rom_loader.c`
- `src/recompiled/rom_loader.h`
- `android/app/src/main/AndroidManifest.xml`
- `android/app/build.gradle`
- `android/app/jni/CMakeLists.txt`
- `src/recompiled/hd_pack.c`
- `src/recompiled/config_ini.c`
- `src/recompiled/Resident_Evil_Gaiden__USA__main.c`

The Java activity:
1. Checks the app's `getFilesDir()` for `Resident Evil Gaiden (USA).gbc`.
2. Checks several legacy absolute paths, including `/sdcard/ROMs/GBC/`, `/sdcard/Roms/GBC/`, `/sdcard/Download/`, and the app external-files directory.
3. Validates exact size (2,097,152 bytes) and SHA-256 before accepting a ROM.
4. Uses the Android Storage Access Framework document picker when the ROM is not found.
5. Copies selected, verified ROM bytes into `getFilesDir()`.
6. Restarts the activity after successful import.

The native ROM loader separately validates the same size and SHA-256. On Android it checks SDL internal and external storage paths for the canonical filename and `rom.gbc`, then waits for the Java picker flow to populate internal storage.

### Existing limitations

- Legacy direct `/sdcard` probing is not a reliable modern Android import mechanism; the document picker is the user-facing fallback.
- The Java import currently buffers the ROM in memory before writing it, then writes directly to the final file. A future improvement should stream to a temporary file, hash while copying, fsync/close, and atomically rename only after validation.
- The native loader and Java activity both validate the ROM. This duplicate validation is useful as a trust boundary, but it should share a single documented identity contract.
- The Android manifest declares broad legacy storage permissions including `MANAGE_EXTERNAL_STORAGE`; the inspected ROM picker flow does not require broad storage access. Remove permissions only after verifying every other app feature and export path.
- The current Android CMake target compiles the runtime, ROM loader, HD pack, config, touch overlay and graphics/audio components. It does not by itself establish a project-owned asset installer or manifest-driven asset resolver.
- HD pack defaults to relative `hd_pack`; the config defaults `hd_pack_path=hd_pack`. Relative paths depend on process working directory and are not a robust Android app-data contract.
- The main program accepts `--save-dir` and `--data-mod`, but the inspected Android Gradle configuration does not establish that these arguments are passed by the launcher. Do not assume persistence/data-mod paths are configured on Android without tracing the launch arguments and platform persistence implementation.

## 3. Proposed Android storage contract

Use app-private internal storage as the canonical runtime source. This keeps gameplay offline, avoids broad shared-storage permissions, and protects the ROM and mutable saves from unrelated applications.

Proposed layout under Android `Context.getFilesDir()`:

```text
files/
├── Resident Evil Gaiden (USA).gbc       # canonical ROM path; retain for current loader
├── config/
│   ├── config.ini                       # runtime settings (when path is wired)
│   └── asset-manifest.json              # installed asset catalog
├── saves/
│   ├── battery/                         # battery-backed RAM / save data
│   ├── rtc/                             # RTC persistence, if separate
│   └── states/                          # user savestates, if enabled
├── assets/
│   ├── hd_pack/
│   │   ├── backgrounds/
│   │   ├── monsters/
│   │   └── portraits/
│   ├── characters/                      # future semantic character assets
│   ├── environments/                    # future scene/environment assets
│   ├── ui/                              # future UI assets
│   └── audio/                            # optional original/replacement audio
├── mods/
│   └── data/                             # validated data-mod manifests only
├── cache/
│   ├── staging/                          # incomplete imports; never load directly
│   └── thumbnails/
└── logs/
```

Important compatibility rule: keep the verified ROM at the current `filesDir` root until the native loader is explicitly updated and tested. The subdirectories above are a target layout; do not create them and assume existing native code already reads them.

For Android-specific durable user-visible exports, use Storage Access Framework or MediaStore. Do not make Downloads the runtime source of truth. App-private files remain available without a network connection and do not require external-storage permission.

## 4. Import and integrity pipeline

ROM import:
1. User selects a document via SAF.
2. Stream bytes to `cache/staging/rom-import.tmp` with a strict maximum size.
3. Compute SHA-256 during the stream and count bytes.
4. Require exact expected size and exact expected ROM digest.
5. Flush and close the temporary file.
6. Atomically rename to `files/Resident Evil Gaiden (USA).gbc`.
7. Re-open and validate at native startup before executing guest code.
8. On any failure, delete only the staging file and preserve the last known-good ROM.

Asset pack import:
1. Accept only an explicitly selected local archive or a bundled, versioned asset pack.
2. Extract into a new staging directory; reject absolute paths, parent traversal, symlinks, duplicate normalized paths, oversized files, excessive entry counts and decompression bombs.
3. Validate manifest schema, file existence, dimensions, per-file checksum and ROM identity binding where applicable.
4. Keep the current installed pack untouched until the complete candidate passes validation.
5. Promote the new pack by directory rename or a small active-version pointer update.
6. Keep a rollback copy/version until the next successful launch.

No step requires an internet connection. Network update/download can be an optional future convenience, never a startup dependency.

## 5. Manifest contract

A future asset manifest should be versioned and deterministic. Minimum top-level fields:
- `schema_version`
- `pack_id`
- `pack_version`
- `source_rom` with exact size and SHA-256
- `assets[]` with stable ID, type, relative path, media type, dimensions (for images), checksum, and optional semantic selectors
- `integrity` policy

The manifest must not contain absolute paths. Asset selection must use stable IDs, not filesystem enumeration order or prefix-first matching. Unknown required schema versions, duplicate IDs, path traversal, hash mismatch and missing required files must fail closed. Optional assets may fall back to the original renderer.

The proposed asset manifest is separate from the upstream data-mod format. Do not pass an asset manifest to `--data-mod`.

## 6. Runtime path wiring required

Before the proposed layout can be considered implemented, the Android integration must:
- Resolve `filesDir` and `cacheDir` in Java and pass explicit, canonical paths to native code.
- Keep ROM path compatible with the existing loader or update the loader in the same tested change.
- Set HD pack path to `filesDir/assets/hd_pack` (or a versioned active directory).
- Set persistence directory to `filesDir/saves` after verifying the platform persistence API.
- Pass a data-mod path only when a validated data-mod file exists and its ROM binding matches.
- Keep imports/exports on SAF/MediaStore, never rely on raw shared-storage paths.
- Avoid storing regenerable caches in `filesDir` if Android cache storage is more appropriate.
- Never place ROMs or proprietary extracted assets in the repository, CI artifacts, or public releases.

## 7. Verification plan

Required tests before implementation is called complete:
- ROM import: correct file, wrong size, wrong digest, truncated stream, interrupted write, pre-existing valid ROM, pre-existing corrupt ROM.
- Atomicity: process interruption before rename leaves the old ROM intact.
- Pack import: valid pack, invalid JSON, unknown schema, duplicate asset ID, path traversal, symlink, missing file, wrong checksum, excessive archive size/entries.
- Offline: clean install plus locally imported ROM and asset pack launches with networking disabled.
- Storage lifecycle: app restart, process death during staging, app update, cache cleanup, low-storage condition.
- Android ARM64: verify JNI libraries and runtime path wiring on a physical device. CI APK assembly alone is not device validation.

## 8. Current status

| Area | Status |
|---|---|
| Existing Java ROM picker and hash validation | Source inspected |
| Native ROM loader and duplicate hash validation | Source inspected |
| Existing relative HD pack path | Source inspected |
| Existing save/data-mod CLI options | Source inspected; Android argument wiring not confirmed |
| App-private target directory layout | Proposed |
| Atomic streaming ROM importer | Not implemented |
| Versioned asset manifest/resolver | Not implemented |
| HD pack absolute app-private path wiring | Not implemented |
| Android offline physical-device test | Not performed |

## 9. Next implementation milestone

RGM-004.1 should implement the Java-side app-private storage resolver and safe ROM import in the existing upstream Android project through a guarded StarlightGaiden integration script. It should be idempotent, anchored to the pinned upstream revision, and covered by fixture tests. The follow-up must wire native ROM/HD/save paths explicitly and then run the Android ARM64 CI build. Do not change the runtime loader's ROM filename/path until the Java and native sides are updated together.
