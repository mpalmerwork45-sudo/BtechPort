# CHI style guide and local reference library

Use the [gameplay study](CHI_GAMEPLAY_STUDY.md) for scene comparisons,
[art and map direction](CAMPAIGN_ART.md) for drawing procedures and
the [campaign design brief](GAME_DIRECTION.md) for story, tone and review.

**Visual authority.** Use the player's supplied DOS 1.03 files, the original
executable observations and the native renderer. Evaluate new material inside
a 320×200 game frame. Concept art and campaign sketches communicate landmarks,
routes and narrative intent. Choose colour, detail, scale, perspective and
animation by studying actual CHI scenes. Use existing terrain directly wherever
it fits.

## Build and search a private library

Build the native tools and use a Python environment with Pillow. The project
needs a supported, unmodified local game installation. From the repository root
run the following command for a new local report.

```sh
python3 tools/chi_fidelity.py check --output work/my-chi-references
```

Open `work/my-chi-references/index.html` in a browser. Filter sheets, zoom
and point at a terrain cell to read its ID. Each sheet links to the
full-resolution PNG. Omit `--output` for a fresh unique folder on each run.
Use `--data "/path/to/your/DOS/installation"` to choose a different source.
Use `--scenes-only` for a replay report without the reference sheets.

The tool checks the [import inventory](CHI_IMPORT.md), stages two temporary
private imports and isolated saves, and removes its temporary directories on
exit. All reports go to a new directory under ignored `work/`. It refuses
existing destinations, symlink paths and either reference tree. The report
contains local, decoded original material. Keep screenshots, extracted colours,
source tables, maps, animation frames, inputs from private games and imports
out of public packages and commits. Supply original assets at the user's
installation. The tracked fixture stores input and result hashes and basic
scene metadata.

```sh
python3 tools/chi_fidelity.py find work/my-chi-references chi:land-87
python3 tools/chi_fidelity.py find work/my-chi-references electricity
python3 tools/chi_fidelity.py find work/my-chi-references Citadel wall --limit 4
python3 tools/chi_fidelity.py find work/my-chi-references chi:walk-146
python3 tools/chi_fidelity.py find work/my-chi-references original:doorway
python3 tools/chi_fidelity.py art work/my-chi-references examples/battletech-demo
python3 tools/chi_fidelity.py art work/my-chi-references examples/battletech-demo \
    --image vehicles:patton-sprite --reference chi:walk-146
```

An exact ID takes precedence. Other terms must all match the asset ID,
kind, source or tags. `find` returns up to 100 matches per call. Use
`index.json` for complete enumeration. `report.json` records the baseline
commit, player and source hashes, scene results, ticks, combat phases,
animation and audio state. Check `passed` before using the library.
The build command exits 0 for a match, 1 for scene differences and 2 for
a command, data or execution failure.

| Entries | What the reference index provides |
| --- | --- |
| 1,000 tiles | Four 250-cell banks with displayed colours, source graphic, raw rule, miniature index, measured usage and neighbour examples |
| 15 local maps and 17 jigsaws | Full base rows at native tile scale. The assembled map examples omit runtime actors, overlays and fog. |
| 2 composed world views | TINYLAND as rendered through the editor's native world decoder, before and after the Citadel change |
| 376 sprite crops and 5 walking sets | Source indices, masks in PNG alpha and frame orders for eight directions |
| 22 animated scenes | All 198 decoded frames, arranged in strips or sheets, with per-frame retrace units |
| 6 screens and 1 font | Source sheets including the original border, title, inspection and miniature resources, plus 256 glyphs |
| 48 player scenes | Original and Updated versions of 24 input checkpoints, from logos through the return from training combat |

**Interpreting an entry.** `file` is relative to the library.
`crop` and each entry of `crops` are zero-based pixel rectangles
`[x,y,width,height]`. Tile `example_xy` coordinates are in **tiles**. Use
`chi:map-01` or the named piece to see the surrounding 3×3 cells. Usage counts
are per stored base map and template. Each cardinal edge reports the five most
frequent adjacent IDs observed there, with counts. This excludes wraparound,
sector boundaries outside the template, actor overlays and generated world
frequency. The terrain tag is the editor's coarse rule projection. For actual
passability or water depth, test the composed cell with the native player.

## Workflow for new material

1. Select one scene for scale and one local map for its buildings and terrain.
   For example, study `original:citadel`, `chi:map-01` and `chi:map-11` together.
   Record reference IDs in working notes. Prefer the existing `chi:land` or
   `chi:destroyed` sheet and graphic ID when the tile already exists.
2. For a new biome, preserve the footprint and joins of a small existing
   group. Design a replacement centre, straight edges, inner and outer corners,
   shadows and transitions for the needed terrain. Match the density of the
   original single-pixel marks and the direction of light. Test against
   ordinary grass, road, walls, shallow water and the world edge.
3. Build repeated landmarks from shared construction definitions. Keep their
   entrances and approach paths legible at native size across intact, damaged
   and winter variants. Use the editor's neighbour view to adjust seams.
   Check cover, access and overhead colour independently of artwork.
4. Check a unit moving in all eight directions beside a door, in a five-person
   party, over water and against light and dark terrain. Verify weapon and
   destruction timing with and without outtakes. A large portrait should never
   set the scale for the on-map unit.
5. Run `art` on the staged project. It checks authored RGBA images without
   saving or recovering the project. It reports canvas differences, off-palette
   opaque pixels and partial alpha. Use an exact reference to narrow the palette
   and dimensions and check an animated tile's frame count and timing. A
   broader comparison uses the observed colours of related asset classes.
   Review warnings by eye. A 32×32 vehicle can have extra transparent padding.
   A compliant palette alone gives no guarantee of correct artwork.
6. Play the changed area in the actual player. Check the scene with menus,
   effects, motion and the overhead map. Save, reload, reverse direction and
   cross the boundary again. Record the coordinates and input prefix for any
   differences. Keep new work editable and track asset origins through the
   [authoring workflow](AI_AUTHORING_GUIDE.md).

## Native dimensions and timing

| Area | Working rule and evidence |
| --- | --- |
| UI | Preserve the 320×200 raster. On the ordinary map the two left panels occupy 104 pixels and the right viewport occupies 216. Use integer zoom and nearest-neighbour scaling for review. Compose overlays with the native 8-pixel border pieces and font. See [renderer](../port/frontend/pixels.c). |
| Text | Use mixed case, the original line height, succinct prompts and compact menu rows. Check the longest line, the last choice, the C-bill footer, yellow selection and six-slot view. Compare `original:shop`, `original:stock`, `original:character` and `original:doorway`. |
| Terrain | One terrain tile is 16×16 pixels, a movement step is 8 pixels, a world piece is 8×8 terrain tiles. Buildings show roof and side depth toward the lower right. Plan the entrance on reachable ground. Check each member's full footprint in one-, two- and four-step travel. |
| Colours | Use the palette seen in the appropriate crop. Terrain, sprites, border, title and end screens have distinct display mappings. Source index zero is transparent for original sprites. Another sprite index can produce opaque black. Preserve that distinction. |
| Movement | Original human sprites use 8×8 crops and the main mechs use 24×24. A gait cycle uses four poses. Direction changes restart the cycle. Use the stored direction sequences for original sheets and the [sprite editor](SPRITE_EDITOR.md) for authored layouts. Keep bottom alignment stable. |
| Electricity | The ten animated land IDs are 87–91, 105–107, 111 and 113. Three frames advance every four 32 ms logical ticks. Preserve the land bank reference to retain automatic animation. A cloned static tile needs an authored loop. |
| Films | Native outtakes occupy 88×88 pixels. Retrace delays are different from simulation ticks. The launch, failed start and dream use distinct playback rules. Use [animation dispatch](../port/core/animation.c) for holds, repeats and sound sequencing. |
| Pacing | The port uses 32 ms steps. An idle outdoor update waits eleven nominal retraces with fractional carry. A movement input advances the outdoor clock once. Review [combat waits](COMBAT_PACING.md) independently of weapon and sound timing. Inspect notifications before wrecks, and silence after a fight. |

## What counts as evidence

**VERIFIED regression comparison.** The fingerprint fixture
[chi-fidelity-v1.json](../tests/fixtures/chi-fidelity-v1.json) was captured from
a fresh build of `5348e28` and cross-checked with the retained pre-change
binary. Inputs are explicit keys or prefixes of tracked actions. The tool
checks the input hash, tick, mode, state digest, raw PPM and save hashes.
It compares every exposed state field other than the package-specific state
digest between built-in and imported games. Each run also verifies identical
JSON state, save bytes and frame after reload within its own edition. The
committed baseline has no automated update command. Investigate a difference
against primary evidence before accepting any changed expectation.

**VERIFIED for specific original samples.** See [sprite evidence](M2_SPRITE_EVIDENCE.md),
[animation captures](M2_RUBBLE_ANIMATION_EVIDENCE.md), [outdoor timing](M4_PORTABILITY_SWEEP.md)
and [combat/UI evidence](M4_FIDELITY_EVIDENCE.md). The [test guide](TESTING.md#m6-batch-1)
separates these checks from port regressions. The automated comparison does
not judge artistic quality or audio output on real hardware. The next
[visual review batches](M6_CAMPAIGN_ROADMAP.md) expand that coverage.
