# RGM-002 — Game Core and Native Hook Audit

Reference repository: `sergiomanzur/regaiden-recomp`
Pinned revision: `e5befd20e67939d939319149d1c1177b8e6c5cd6`
Working repository: `yogiags56/StarlightGaiden`, branch `work/rgm-001e3-bootstrap`

## Confirmed game-core structure

The generated game entry points are declared in `src/recompiled/Resident_Evil_Gaiden__USA_.h`:

- `Resident_Evil_Gaiden__USA__default_config()`
- `Resident_Evil_Gaiden__USA__init(GBContext*)`
- `Resident_Evil_Gaiden__USA__run(GBContext*)`
- `Resident_Evil_Gaiden__USA__main(argc, argv)`

The generated translation unit `Resident_Evil_Gaiden__USA_.c` declares bank dispatch functions for banks 0x00–0x7F and 0xFF. The generated source tree is split into dispatch chunks and hundreds of `funcs_*.c` units. This is a bank-aware static recompilation structure, not a conventional hand-written game loop.

## Main/runtime lifecycle confirmed

Inspected `src/recompiled/Resident_Evil_Gaiden__USA__main.c`.

The main path:
1. Parses command-line configuration (ROM path, input scripts, save/persistence, savestate, data mods, diagnostics, frame limits, native presentation mode and optional port-module controls).
2. Calls `rom_loader_acquire_rom(explicit_rom_path)`; exits if a valid Resident Evil Gaiden USA GBC ROM is unavailable.
3. Configures runtime and initializes the GB context.
4. Calls the generated game `init(ctx)`.
5. Runs emulation in frame boundaries using `gb_reset_frame(ctx)` and `gb_run_cycles(ctx, ...)` until `ctx->frame_done`.
6. In the SDL path, polls platform events, presents framebuffer output and performs frame pacing.
7. Performs configured state dumps, savestate/persistence and shutdown.

The headless/differential path and SDL interactive path are distinct. Do not treat a headless test pass as proof of Android UI or touch behavior.

## Port module integration points

The main source includes `gbrt_port.h` and has code guarded by `GBRT_ENABLE_PORT_MODULE`.

When compiled with that feature, the main path constructs `GBPortMetadata` with:
- game ID/title: `Resident_Evil_Gaiden__USA_`
- ROM SHA-256: `9a97678cbd8da02c8763e977674e17f460c06ea8b73bad35c52fe6817f506d44`
- ROM size: `2097152`

It also constructs a `GBPortHost`, supports scheduled port UI toggles and port input events, can disable the port module, and can write port state JSON. This is a concrete host integration seam.

Important: the inspected `main.c` excerpt shows where port input events are dispatched, but this audit does not yet prove which game-specific actions or semantic state fields are currently implemented by the port module. The port module producer and action mapping require separate source inspection.

## Presentation integration distinction

The main program accepts `--native-presentation native|original` and forwards the selected value to runtime configuration. The presentation API itself validates ROM identity and completed-frame boundaries. Its widescreen compositor can deliberately fall back for invalid scenes, transitions, raster effects, LCD-off frames, uncovered camera areas and unmodeled sprite occlusion.

The presence of these interfaces does not prove the game-specific scene producer is complete. Continue auditing the producer and exact call sites before assuming the semantic map/sprite data is populated for every scene.

## Findings and next actions

- Confirmed: generated bank-dispatch game core and public init/run entry points.
- Confirmed: ROM validation/acquisition occurs before context/game initialization.
- Confirmed: frame-driven execution lifecycle and separate SDL/headless paths.
- Confirmed: optional port-module host/input/state integration exists behind a compile-time feature.
- Not yet confirmed: complete port module input-to-game-action mapping.
- Not yet confirmed: game-specific presentation scene producer coverage.
- Not yet confirmed: exact CMake/Gradle feature flags used by the StarlightGaiden Android build.

Next audit should inspect `gbrt_port.h`, port module implementation, CMake feature definitions, and Android touch event forwarding. Only after confirming these call paths should StarlightGaiden add project-specific hooks. Prefer reuse over a parallel implementation.
