# Batch 11 campaign compatibility audit

January 1, 2027 · entry revision `69f0de8` · runtime 0.6.0

**Recommendation.** Start the first playable chapter with an authored v4
project, a new package ID and the local CHI presentation. Keep both CHI
editions and their private editable imports on their existing loaders.
Before filling two planets, count the campaign's people, shop inventories
and encounter definitions. Those limits apply across the whole project.

[Play the trial](BELL_RUN.md) · [Repeat the checks](TESTING.md#m6-batch-11)
· [Roadmap](M6_CAMPAIGN_ROADMAP.md)

## Scope and confidence

This was a fresh local audit. I rebuilt from a separate checkout, reviewed
the readers and writers, compared pre-M6 scenes and Batch 9 evidence,
and ran the delivered applications from outside the source tree.
A separate person or model has yet to sign off. The checks establish
compatibility with measured builds and fixtures. They do not establish
complete fidelity to the DOS release.

| Finding | Evidence | Decision |
| --- | --- | --- |
| VERIFIED on Linux and Wine | 95 native cases on each, 95 with sanitizers, 607 Python tests and 48 historical scenes | Keep the existing edition and content boundaries. |
| VERIFIED for The Bell Run | Seven routes, 847 compared steps, nine checkpoints, 20,799 ordinary inputs, 213 matching Windows captures | Use saved checkpoints for iteration and repeat full routes at release. |
| VERIFIED for the checked revisions | 28 historical slots, 15 distinct saves, unchanged state and frames across two further reloads | Retain every playable revision that has saves. |
| INFERRED for a full game | Two large planets work with a small cast. Each planet's automatic navigation search reached its budget. | Cost the full cast and service stocks, then test explicit routes into every district. |
| APPROXIMATE | RSS, elapsed time, difficulty and likely navigation effort vary by setup and player. | Measure again on a dense chapter. Keep the first-time playtest open. |
| UNKNOWN | Native Windows desktop behavior, physical speaker quality and first-time navigation | Follow [Windows acceptance](CONSTRUCTION_KIT_DELIVERY.md#native-windows-acceptance-sequence) and [open questions](OPEN_QUESTIONS.md#m6-campaign-work). |

## Boundaries worth keeping

* [Project loading](../port/data/project.c) checks the package and definition
  identities and selects startup. Native CHI uses its BLD interpreter and
  edition rules. The private CHI quest bridge uses v53 and supports authored
  maps through v3. V4 requires authored startup. The Bell Run requests
  `chi-original-dos-1.03` and `chi:updated-lrm-v1`. External resources
  and the choice of combat rules are separate decisions.
* [Modular sources](../tools/campaign_source.py) produce the files in
  [the playable package](../tools/editor_model.py). Runtime array order
  matters. Editor notes and splitting source files can leave the playable
  fingerprint unchanged. Launch keeps the matching compiled revision with
  [the save catalogue](../tools/save_catalogue.py). A short directory key
  helps find a game. The native loader verifies the full fingerprint.
* [Adventure loading](../port/data/adventure.c) allocates sectors on the
  heap as worlds are declared. It resolves jigsaws, patches and city
  overlays before play. Discovery has its own ranges. The world and town
  use the same composed ground on both sides of the seam. The
  [mission](../port/core/mission_state.c), [living world](../port/core/living_world.c)
  and [progression](../port/core/contracts.c) readers check the enabled
  features and saved indices against the loaded definitions.

### Storage and campaign capacity

| Resource | Bell Run | Shared capacity for v4 |
| --- | ---: | ---: |
| 64 × 64 sectors | 512 | 768 |
| Discovery cells | 32,768 | 57,344 |
| Local maps | 4 | 64 |
| Jigsaw definitions | 33 | 1,024 |
| Tile definitions | 80 | 4,096 |
| Event nodes | 102 | 1,024 |
| People / shop inventories | 1 / 0 | 16 / 16 |
| Regions / terrain changes | 6 / 7 | 32 / 128 |
| Contracts / named tactical units | 2 / 1 | 32 / 32 |
| Combat groups / hooks | 3 / 3 | 16 / 32 |

See [native limits](../port/data/adventure_limits.h) and
[editor limits](../tools/campaign_limits.py). The 1,065,764-byte adventure
fits the 16 MiB and 300,000-node parser limits. A denser file can exhaust
nodes before bytes. The worlds use 128 × 128 pieces each, at 8 × 8 tiles
per piece. Four overlaid towns consume no detached interior discovery cells.
The [planning example](M6_CAMPAIGN_ROADMAP.md#batch-2-capacity-and-world-editor)
would need 20 people and 18 inventories. The example is an estimate.
Count actual persistent definitions separately from portraits, speaking
roles and scheduled scenery before changing storage.

**Memory.** Seven ordinary headless replays peaked at 44,828–45,136 KiB
RSS in an optimised Linux build and 109,044–115,308 KiB under ASan/UBSan
with leak detection. They agreed on the final state, frame and save for
each route. Repeating the documented comparison gave 44,736–45,076 KiB
and 109,044–115,196 KiB respectively. The editor, desktop graphics driver and dense production
assets are outside these measurements. Keep eager composition for now.

GCC stack-usage reports for `port/` showed individual frames up to 78,672
bytes on Linux (DOS save conversion) and 87,056 on MinGW (save loading).
The Windows player reserves 2 MiB. Single-frame estimates cannot prove a
worst-case call chain. Keep large terrain and resource buffers off the
stack. The Windows combat test also ran in the fresh Wine prefix.
The ordinary GCC 15 and MinGW builds were clean. The auxiliary Conda GCC
7.5 optimised build reported conversion, overflow-assumption and possible
uninitialised tile-index warnings. The tile lookup writes the index on
success and the caller returns on failure. The sanitizer build also
reported two unsigned health-display conversions. No runtime sanitizer
finding occurred on the tested inputs. Compiler warnings remain for review.

### Save identity and migration

[Envelope checks](../port/data/save.c) precede [payload decoding](../port/core/state_codec.c).
The reader checks lengths, checksum, tags, reserved fields, edition,
rules and project identity. An Updated save needs its matching roster
or an unchanged compatible prefix. Project saves require their saved
version and content. Recomputing a checksum alone cannot satisfy the
remaining checks.

| Save | Header | Scope |
| --- | ---: | --- |
| BTS1 | 16 bytes | Original and supported historical states |
| BTU1 / BTU2 | 112 bytes | Updated roster, with explicit combat rules in BTU2 |
| BTG1 | 160 bytes | Exact playable project and rules |

V54 uses a 25,600-byte payload. V55 adds 296 bytes of living state.
V56 adds 1,636 bytes for progression, leaving 1,140 bytes inside the
current 28,672-byte maximum payload. That difference is a buffer margin.
Any new persisted system needs a format decision, feature gates, explicit
encoding and migration tests. No schema or save version changed here.

* **Old slots.** I copied six command-line Original and four Updated
  slots plus one private project slot. The launcher tree contributed
  six Original, four Updated and seven private project slots, including
  historical copies. Payload versions were 14, 33, 40, 42, 43, 44 and 47.
  I matched each project against its own validated snapshot. The 18
  older files whose bytes changed on first re-save then produced stable
  bytes. All 28 preserved the reported state and image across the three
  loads. The 16 Updated and project slots were refused by Original.
  The checked-in v49–51 authored fixtures also re-saved identically.
* **Rejection.** [The rescue checkpoint test](../tests/test_bell_run.py)
  accepts the original and refuses 21 damaged or re-labelled copies,
  including truncated v52, v54 and v55 forms with corrected checksums,
  an unknown version, invalid rules and another content identity.
  No rejected input produced a replacement file.
* **Fix.** [Migration](../tools/save_migration.py) used to send modular
  directories directly to the player, which could not find `project.json`.
  It also re-read the chosen save between checking it and changing the
  header. The tool now reads one bounded slot, stages both playable
  revisions, checks the state digest with both readers, rechecks the
  source directories and publishes a complete copy exclusively.
  An appended active objective would start inactive in a zeroed old slot.
  Such migrations now fail. A changed objective title migrated with the
  entire payload intact. An external edit stopped publication. Native
  imports retain the narrow [endgame dialogue exception](CONSTRUCTION_KIT_DELIVERY.md#migrate-a-saved-game-deliberately).

## Reproduction and ownership

The rebuilt campaign matched the Batch 9 recipe, route plan, 291 source
files and 16 game files. Across 23 setup and play directories, all action,
scenario, event and combat files and all 46 saves agreed. Of 267 frames,
260 matched the older build. The seven differences were identical pairs
of journal screens. [Batch 10](TESTING.md#m6-batch-10) moved the opening
page from completed delivery 1/5 to active return 3/5. Two state hashes
per affected trace changed around that selection. Subsequent saves agree.

The full graph reached 102 events from declared roots. Both world searches
reported `navigation.budget`. A graph reachability result cannot guarantee
every road or door is usable. The tested journeys exercised all six
entrances. In 20 computer-controlled watches every defence succeeded.
Mean armour reduction was 12.6 with Brass and 17.0 without. This is a
reason to playtest difficulty before extending the economy.

* A fresh checkout lacked `work/m4-audit`, breaking five tests. CMake now
  creates it. The unpacked Wine installation needed a local DLL search
  path for a new prefix. The test wrapper supplies that path per process.
* Player setup now follows the selected launcher profile. The delivered
  Linux runtime created three fresh caches using an external DOS folder.
  It played, saved, resumed, edited a branch, reopened, undid and rebuilt
  the project. The same run covered private imports, reconstruction and
  the saved-games window. The installed Windows headless executable
  matched all seven final saves and images under Wine.
* [Delivery](../tools/delivery.py) uses indexed examples, catalogues and
  recipes. Builds and tools still come from disk. Use a clean checkout
  and freshly built binaries. Archives normalise timestamps, permissions
  and owner metadata. Both pairs made from the same inputs matched.
  Different compiler, runtime or compression versions can change bytes.
* [Release checks](../tools/release_guard.py) reject known DOS resources,
  private imports, cache and save signatures including renamed files,
  declared private artwork and recognised original tile pixels. Both
  archive formats passed full inventory checks. Neither contained the
  local home path. Unknown or transformed art still needs provenance
  review. Keep private imports, recordings, saves and DOS data local.
* The [campaign credits](../tools/bell_recipe.py) travel with the game.
  They identify the separate MegaMek mm-data contributions to the
  Jenner and Phoenix Hawk under CC BY-NC-SA 4.0. The original graphics,
  font and audio come from the player's CHI 1.03 installation. Preserve
  the attribution and licence documents when editing or exporting.
