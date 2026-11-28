# RGM-003 — Graphics, Sprite and HD Asset Pipeline Audit

Reference repository: `sergiomanzur/regaiden-recomp`
Pinned revision: `e5befd20e67939d939319149d1c1177b8e6c5cd6`
Working repository: `yogiags56/StarlightGaiden`, branch `work/rgm-001e3-bootstrap`

## Scope and files inspected

- `src/recompiled/runtime/include/ppu.h`
- `src/recompiled/asset_dump.h`, `src/recompiled/asset_dump.c`
- `src/recompiled/hd_pack.h`, `src/recompiled/hd_pack.c`
- `src/recompiled/widescreen_ppu.h`, `src/recompiled/widescreen_ppu.c`
- `tests/test_asset_dump.c`
- Android JNI CMake source list (cross-check from RGM-002.1)

## 1. Native Game Boy Color graphics model

The reference PPU defines a 160x144 native framebuffer, 8x8 tiles of 16 bytes each (2 bits per pixel), 384 physical tiles per VRAM bank, two 8 KiB VRAM banks, OAM entries with position/tile/flags, and CGB BG/OBJ palette RAM (64 bytes each). CGB tile attributes include bank, palette, X/Y flip and priority information.

This is the actual graphics foundation. It is not a conventional sprite-sheet renderer: the game updates VRAM tile data, tile maps, palettes and OAM as it runs. The PPU composes the native frame from those runtime structures.

## 2. Asset dump is a diagnostic/export tool, not an asset replacement loader

`asset_dump_capture()` captures a snapshot on the emulation thread between frames. It exports:
- 16 tile sheets: 2 VRAM banks × BG/OBJ × 8 palettes. Each PNG is 128x192, arranged as 16 columns × 24 rows of 8x8 tiles (384 tiles).
- Two complete 32×32 tile maps: `map_9800.png` and `map_9c00.png`, each 256x256, interpreting tile addressing and CGB bank/palette/flip attributes.
- `framebuffer.png`: native 160x144 frame.
- `manifest.txt`: register snapshot and format/authoring notes.

Important limitations explicitly documented by the source:
- Only graphics currently loaded in VRAM are captured; the game streams graphics, so different rooms, battles, dialogues and menus must be represented by captures at their respective states.
- Tile sheets and map PNGs are not supported automatic replacement filenames. They are references for identifying/cropping/repainting art.
- A final palette snapshot cannot reconstruct raster palette changes in the complete maps.
- Captures are references, not an automatically generated replacement pack.
- The public API says capture is between frames; output parent must already exist and partial capture directories may remain after write errors.

The test `test_asset_dump.c` builds synthetic VRAM/PPU data, independently decodes the PNGs with stb, and checks dimensions, selected pixels, CGB bank/palette/flip behavior, signed tile addressing, and invalid-input/error cases. It does not prove every live-game scene has been captured.

## 3. HD pack loader and actual supported overlays

`HDPackConfig` controls overall enablement and separate background, monster and portrait toggles. The pack is opt-in by default (`enabled = false`). It scans PNGs under:
- `hd_pack/backgrounds/`
- `hd_pack/monsters/`
- `hd_pack/portraits/`

The loader stores up to 64 textures, accepts PNG files up to 32 MiB on the SDL_RWops path, and creates SDL textures when a renderer is supplied. The source's documented/known filenames include:
- `backgrounds/battle.png`, `backgrounds/battle_0.png`
- `monsters/monster.png`, `monsters/zombie_0.png`
- `portraits/barry.png`, `portraits/leon.png`, `portraits/lucia.png`

Actual rendering behavior is narrower than the filenames suggest:
- Battle is detected using `ctx->wram[0x0900] > 0`. The first loaded texture whose name contains `backgrounds/battle` is stretched over the viewport.
- Monster selection searches for the first `monsters/zombie` match, then falls back to `monsters/monster`; it is scaled into a square around 70% of viewport height.
- Dialogue portrait rendering searches only for `portraits/barry`. The code checks the LCD window is on-screen, rejects UI screens, and checks bottom-anchored dialogue WY bounds (72–134). It sizes the portrait to fit the dialogue box.
- There is no selection logic for Leon or Lucia in the inspected render function. Their presence in the sample directory/known list does not mean they are selected dynamically.
- Prefix search returns the first loaded match; suffixes are not scene IDs. Directory iteration order should not be treated as deterministic asset selection.
- The fallback known-file loop runs only when zero textures were loaded from the scanned directories. A partially populated directory does not automatically fill missing known entries.

The sample PNGs in `hd_pack/` are reference/demo content and must not be mistaken for a complete character art set.

## 4. Widescreen behavior is conservative background history, not full map reconstruction

The widescreen module defines native 160×144, widescreen 256×144 and ultrawide 336×144 output. It preserves the native viewport in the center and attempts to extend the sides using background tiles observed during previous frames.

It records visible background tiles, CGB attributes and palette state while scrolling. It resets history on detectable context/ROM changes, cycle rewind, tile mode/palette changes, large camera jumps, conflicting tile changes, visible window/UI, LCD-off or untrusted states. Unseen scenery is black. The header explicitly says this does not decode the room map or reconstruct offscreen actors.

Thus widescreen extension is a best-effort observed-scene cache, not a complete world renderer or source of offscreen sprite assets.

## 5. Android inclusion

The Android JNI CMake source list inspected in RGM-002.1 includes `asset_dump.c`, `hd_pack.c`, `widescreen_ppu.c`, `lighting.c`, `postprocess.c`, `touch_overlay.c`, and the PPU/runtime sources. Android therefore compiles these systems into the native target. Compilation/inclusion alone does not prove the HD pack is enabled, that a complete user-authored asset pack exists, or that every overlay renders correctly on a device.

## 6. Implications for StarlightGaiden

1. Preserve the native PPU and original 160×144 frame as the ground-truth rendering path.
2. Treat asset dumping as an analysis/authoring aid. Capture live game states only when a concrete graphics question requires them; do not turn it into a mandatory manual checklist.
3. Build a documented asset-pack schema with explicit stable identifiers and deterministic selection before expanding beyond the reference's prefix-based battle/Barry overlay.
4. Do not assume Leon/Lucia portraits or arbitrary character sprites are dynamically supported just because sample filenames exist.
5. For new character designs, wait for the user's reference photos before defining their final appearance. Keep artwork creation separate from the technical asset pipeline.
6. Add focused synthetic tests for any loader/indexing/selection changes; do not claim device rendering validation without an actual device test.

## 7. Status

- Native PPU dimensions, tile/OAM/palette structures: inspected.
- Asset dump format and limitations: inspected.
- Asset dump synthetic tests: inspected.
- HD pack loading and overlay selection behavior: inspected.
- Widescreen history and invalidation behavior: inspected.
- Android compilation inclusion: cross-checked.
- Full live-game sprite inventory and all character animation sequences: not established by this audit.
- Actual Android device rendering: not verified in this audit.
