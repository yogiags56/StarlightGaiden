# RGM-002 — Reference-First Source Study and Adaptation

## Working rule

- Reference repository: `sergiomanzur/regaiden-recomp`. Read it as an external technical reference; do not push changes there.
- Work repository: `yogiags56/StarlightGaiden`. All project-owned implementation, tests, documentation, and Android builds belong here.
- Local ROM: the user-supplied Resident Evil Gaiden (USA) image is a private test input. Never commit, publish, or include it in CI artifacts.

## Why this replaces the manual-first path

The reference project already contains a working native recompilation, Android ARM64 integration, input handling, graphics dumping, save-state support, and documented game-state investigations. StarlightGaiden should first study and adapt those existing implementations. Manual runtime captures are a validation tool for specific unknowns, not a prerequisite for every development step.

## Study sequence

### RGM-002A — Repository and provenance audit
- Pin the exact reference commit used for each audit.
- Inventory source modules, build configuration, Android shell, dependencies, licenses, tests, and asset/data boundaries.
- Identify which parts are already integrated into the work repository and which remain reference-only.
- Record differences without copying third-party source blindly.

### RGM-002B — Core runtime and platform audit
- Trace the Game Boy CPU/memory/PPU/APU integration and the static recompilation boundary.
- Trace Android activity, JNI, SDL lifecycle, storage, orientation, and touch input.
- Confirm how ROM selection/loading is performed and how user-provided ROM files are handled.
- Compare upstream desktop and Android build configurations.

### RGM-002C — Presentation and content pipeline audit
- Trace native 160x144 rendering, viewport scaling, widescreen behavior, shaders, flashlight, battle composition, dialogue portraits, and HD texture lookup.
- Document the actual supported asset naming, dimensions, alpha, reload behavior, and storage paths.
- Keep exploration tilemap replacement distinct from battle background/monster/portrait replacement.

### RGM-002D — Gameplay and state audit
- Reuse documented findings and source-level evidence for bank selection, music IDs, battle/UI detection, player data, and scene transitions.
- Mark unverified heuristics explicitly.
- Use the local ROM only for controlled local inspection and compatibility checks. No raw ROM bytes or derived copyrighted assets are committed.
- Request runtime captures only where source review and local automated tests cannot settle a concrete question.

### RGM-002E — Adaptation matrix
For each subsystem, classify it as:
- reuse as-is (with attribution/license compliance),
- adapt for StarlightGaiden,
- replace,
- defer,
- blocked by missing evidence.

Each decision must name the source files/modules, target files/modules, tests, and acceptance criteria.

### RGM-002F — Implementation and verification
- Implement one subsystem at a time in the work repository.
- Add regression tests and Android ARM64 CI coverage.
- Verify on the local ROM where practical, without bundling the ROM.
- Keep reference commit and work-repository commit recorded in each milestone report.

## Immediate deliverables

1. Reference repository inventory and pinned commit.
2. Subsystem comparison against current StarlightGaiden.
3. ROM handling and Android onboarding compatibility review.
4. Prioritized adaptation matrix with the first low-risk implementation selected.

## Evidence policy

A README feature list is a lead, not proof of current behavior. Confirm important behavior in implementation and tests. Distinguish source-confirmed facts, documented claims, local ROM observations, synthetic tests, and device tests. Do not report a feature as verified merely because the reference README describes it.
