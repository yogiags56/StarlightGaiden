# Reference Source Audit — Runtime and Android (Pinned Snapshot)

- Reference: `sergiomanzur/regaiden-recomp`
- Revision: `e5befd20e67939d939319149d1c1177b8e6c5cd6`
- Working repository: `yogiags56/StarlightGaiden`, branch `work/rgm-001e3-bootstrap`

## 1. Runtime architecture confirmed from headers and implementation

### Semantic memory reader

Files inspected:
- `src/recompiled/runtime/include/gbrt_semantic.h`
- `src/recompiled/runtime/src/gbrt_semantic.c`

The API defines explicit memory spaces: physical ROM, external RAM, WRAM, banked WRAM and RTC. It supports LIVE, SAVE and LIVE_ORIGINAL read modes, validates ABI and ROM SHA-256 identity, and returns explicit status codes for invalid arguments, ABI/ROM mismatch, wrong mode, out-of-range and read failures.

A transactional write API stages ERAM/WRAM changes, supports validation, and requires synchronous safepoint use while guest execution is paused. This is a safer basis for future state inspection/modification than ad-hoc raw memory writes.

### Presentation API

Files inspected:
- `src/recompiled/runtime/include/gbrt_presentation.h`
- `src/recompiled/runtime/src/gbrt_presentation.c`

The API explicitly models:
- Scene kinds: unknown, overworld, battle, menu.
- Map group/number, regions, block data, player and camera coordinates.
- Semantic map sprites, visibility and priority.
- Battle player/enemy species, levels and phase.
- UI draw commands, timing, hardware snapshot and accurate 160x144 pixels.

The presentation source binds to an exact ROM SHA-256 and size. Scene/UI data is validated, and presentation composition can fall back for invalid scenes, transitions, raster effects, disabled LCD, uncovered camera areas and unmodeled occlusion.

Important limitation: the API documentation says the runtime does not infer game meaning from raw WRAM or generated symbol names. Game-specific semantic state must be submitted by game/port integration at completed-frame safepoints. Thus the API is available, but its game-specific producer and exact correctness still require audit.

### Host configuration and data overlays

Files inspected:
- `gbrt_host_configuration.h`
- `gbrt_gameplay_mutation.h`
- `gbrt_data_mod.h`

Host configuration has a versioned ABI/schema/policy contract, canonical parsing and range validation. Data overlays are immutable, fail-closed, bound to exact ROM size/hash and expected source bytes; original ROM data remains recoverable. Gameplay mutation writes use a versioned spec and semantic transaction, only at the exact native binding pre-phase, with no partial commit on failure.

These are reusable mechanisms; do not invent a second generic patch/configuration framework without a demonstrated gap.

## 2. Android implementation confirmed

Files inspected:
- `android/app/src/main/java/com/capcom/regaiden/GameActivity.java`
- `android/app/src/main/AndroidManifest.xml`
- `android/app/build.gradle`

Build configuration at this snapshot:
- application ID / namespace: `com.capcom.regaiden`
- minSdk 24, targetSdk 34, compileSdk 34
- NDK 26.2.11394342
- ARM64-only ABI filter `arm64-v8a`
- versionCode 6, versionName 0.4.2
- native build uses CMake 3.22.1 and optimized C/C++ flags.

ROM onboarding:
- Looks first in app-internal storage.
- Checks a list of legacy external paths, then copies a verified ROM to internal storage.
- If no ROM is found, opens Android document picker; selected bytes are size/hash checked before copying internally.
- ROM identity is fixed to 2,097,152 bytes and SHA-256 `9a97678cbd8da02c8763e977674e17f460c06ea8b73bad35c52fe6817f506d44`.
- App uses SDL2 + `libmain.so`, immersive fullscreen and full-sensor orientation.

Observed review note: the fallback file-path list includes `/sdcard/Download/` (singular Android directory name), not `Downloads/`. The Storage Access Framework picker is the more reliable modern Android path and avoids relying on broad filesystem access. Do not alter this behavior until we compare the complete ROM loader path and user experience in StarlightGaiden.

## 3. Existing regression coverage

At this revision, `tests/CMakeLists.txt` registers:
- `test_widescreen`
- `test_music_pack`
- `test_asset_dump`

The inspected widescreen tests exercise scene/history invalidation, scrolling continuity, camera coverage, palette/window changes, cache eviction and aspect mode changes. These are concrete regression tests worth preserving when modifying the corresponding modules.

## 4. Implications for StarlightGaiden

1. Stop treating manual gameplay capture as the default prerequisite for understanding basic runtime behavior. First reuse the existing semantic/presentation interfaces and source-level game integration.
2. Audit the producer of `GBPresentationScene` and native game hooks to determine what semantic data is already populated for this exact ROM.
3. Reuse the reference's semantic reader, presentation snapshot, state dump and asset dump before designing new inspection plumbing.
4. Keep manual captures only as optional evidence for unresolved visual/gameplay mismatches.
5. Compare the Android ROM onboarding path against the user's requested offline/data-folder experience. Do not assume the current reference implementation already provides public `Android/data` storage or fully offline operation.
6. Preserve the existing ARM64-only packaging unless a separate ABI target is explicitly approved.

## 5. Status and open questions

- Runtime API surface: inspected.
- Android manifest/build settings: inspected.
- Android ROM onboarding flow: inspected.
- Game-specific presentation producer: not yet fully audited.
- Actual ROM loader and initialization path: not yet fully audited.
- Full touch control mapping and UI flow: not yet fully audited.
- Runtime device/performance behavior: not verified on user's device.
