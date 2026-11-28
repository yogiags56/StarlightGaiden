# Reference-First Study — Resident Evil Gaiden

## Working agreement

- Reference implementation: `sergiomanzur/regaiden-recomp`.
- Working implementation: `yogiags56/StarlightGaiden`, branch `work/rgm-001e3-bootstrap`.
- The reference repository is read-only input for study. All project-specific changes belong in StarlightGaiden.
- The user-supplied ROM remains local and must never be committed, uploaded as a workflow artifact, or copied into the public repository.

## Reference snapshot inspected

- Repository: https://github.com/sergiomanzur/regaiden-recomp
- Inspected revision: `e5befd20e67939d939319149d1c1177b8e6c5cd6`
- Repository description: native static C/C++ recompilation of Resident Evil Gaiden (GBC), with widescreen, dynamic 2D lighting and HD texture pack support.
- README identifies C11/C++20, SDL2, Dear ImGui and OpenGL ES 3.
- README lists Windows, Android ARM64 and Linux (WIP); Android is described as supported with touch controls, ROM onboarding and external asset packs.
- The source tree contains generated game recompilation units, a runtime (interpreter, PPU, audio, presentation, host configuration and semantic/gameplay mutation modules), SDL platform integration, Android Java activity, touch overlay, state dump, graphics asset dump, cheats, HD texture and music-pack modules.
- The Android application uses package namespace `com.capcom.regaiden` according to the README's documented external data path.
- README documents optional dash, configurable viewport modes, flashlight/post-processing, savestates, cheats, graphics dumping, HD texture packs and replacement music. These are reference-project claims; each must be verified against the pinned source/build before being treated as a StarlightGaiden guarantee.

## Local reference ROM supplied for analysis

- Archive: `Resident Evil Gaiden (USA).zip`
- Archive contains one entry: `Resident Evil Gaiden (USA).gbc`
- Extracted ROM size: 2,097,152 bytes (2 MiB).
- SHA-256: `9a97678cbd8da02c8763e977674e17f460c06ea8b73bad35c52fe6817f506d44`
- The ROM is a local analysis input only. Do not put the ROM or its contents in Git commits, CI artifacts, public logs, or release packages.

## Study strategy

1. Inspect the reference README, changelog, source modules, Android integration and tests at a pinned commit.
2. Compare each relevant module with the corresponding StarlightGaiden integration and record exact file/commit provenance.
3. Port only required fixes or enhancements into StarlightGaiden, with narrow patches and regression tests.
4. Build ARM64 APK and run static/package checks. Distinguish successful compilation from device runtime verification.
5. Use ROM-derived analysis only where source inspection cannot answer a concrete question; do not require manual gameplay capture as the default workflow.

## Initial module map

| Area | Reference source area | Study focus |
|---|---|---|
| Recompiled game | `src/recompiled/Resident_Evil_Gaiden__USA_*.c/.h` | Generated game logic and call dispatch |
| Runtime / emulation | `src/recompiled/runtime/` | CPU/runtime, PPU, audio, semantic state |
| Host / rendering | `runtime/src/platform_sdl.cpp`, `widescreen_ppu.*`, `lighting.*`, `postprocess.*` | SDL, viewport and visual pipeline |
| Android | `android/app/`, `touch_overlay.*` | Activity, packaging, touch input, storage |
| Asset tools | `asset_dump.*`, `hd_pack.*`, `music_pack.*` | Export/import assets and custom content |
| State inspection | `state_dump.*`, runtime semantic APIs | Reuse existing state inspection before inventing a new capture protocol |
| Regression | `tests/` | Port relevant tests and add regression coverage |

## Important distinction

The reference project is not merely a document or a ROM disassembly: it already provides a native recompilation and Android port. StarlightGaiden should therefore begin by understanding and adapting that working implementation, not by independently reverse-engineering basic movement, room state and rendering unless a specific missing feature requires it.
