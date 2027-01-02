# Build, verification and original oracle — 2027-01-02

## WQ05 · Several paydays

The installed and portable builds each passed 18 new routes and 27 first-shift and postal regressions. The installed routes replayed through SDL and matched 672 frames in Windows under Wine. Both compatibility suites passed all 95 cases. The Construction Kit checked six save slots and rebuilt a changed source project. The two reference directories matched all 1,287 inventory entries. [Checks and reproduction commands](WQ05_PAYDAYS.md#verification)

## WQ04 · Two worlds

The local release and portable recipe each passed 27 two-way route and story checks from 13 checkpoints. The installed edition also passed 27 SDL keyboard replays and matched 767 captured frames on Windows under Wine. The medical probe tested treatment at skills 2 and 3. The Mapper route measured discovery before and after issue. The private launcher test made a new save, populated all six slots, resumed from the title, walked another step and saved the new position. The protected reference inventory matched all 1,287 entries. [Evidence and reproduction commands](WQ04_TWO_WORLDS.md#verification)

## WQ03 · Antias and the field trials

The playable first shift used terrain seed 3025 and the local CHI joins. Its compiled fingerprint was `14a29df1b4d381ec760bcaf17ec91327c9db5ddb656c4da995ade95fe368628f`. Evidence for this checkout is under `work/wq03/`. Use fresh directories for a repeat. [Reproduction commands and measured limits](WQ03_ENGINE.md#reproduce)

| Revision | Delivered |
| --- | --- |
| `1dea420` | Versioned campaign and save capacity |
| `b520f1d` | Storage and issue-condition accounting |
| `88bbfdc` | Terrain depth, persistent combat and advanced equipment |
| `310fcd2` | Playable pipe-road district and route checks |
| `259a890` | Separate current and previous launcher projects |

| Check | Result and evidence |
| --- | --- |
| Travel and payroll | `release-antias/verification/report.json` covers 17 routes from fresh starts and nine checkpoints. The pipe circuit took 804 ordinary inputs, crossing sectors on the outward and return trips. The SDL player reproduced every route. Windows executables under Wine matched 386 captured frames and the route state checks. |
| Shoreline | `release-antias/shore-linux/water-warning.btp` and its Windows counterpart matched byte for byte. The probe took a four-step input up to the deep-water edge, reloaded the warning, retreated, crossed a bridge, applied a dry terrain change and tested both cells of a BattleMech across a sector boundary. Tracked, wheeled and hover drives were exercised separately. |
| Construction Kit | A private Linux display exercised the launcher, keypad, all six slots, opening pages, map editing, event-branch Save/reopen, Undo, Build and Play. `editor-installed.log` records the results, including selection of the earlier personal projects. The range recipe separately edited, saved, reopened and undid an advanced weapon and equipment definition. |
| Firing and field service | `range-six/range-routes/report.json` has eight routes and eight checkpoints. Windows under Wine matched the 67 captures. The two `fleet/trace.txt` files record 23 mounts, eight empty bins, the Gauss critical and three repairable double sinks. Separate saves cover an in-flight ground shot, one surviving reserve, a blocked repair exit, re-entry, the completed repair and a paid ammunition refill. |
| Worst-case project | `range-six/capacity.json` records 544 compiled scenes, 3,545 source files and the two identical builds. High IDs cross the old boundaries and both 32-bit mask boundaries. The 30,921-byte held save loads and resaves identically. Short, extended, corrupt-queue and future-version inputs are refused. |
| Compatibility | Linux and Windows x64 under Wine each passed 95 CTests. Original, Updated, both editable imports and projects v1–v5 retained their saved bytes and rendered frames. All 48 scene comparisons passed. Seven Bell Run routes and nine Cinder Line routes passed through SDL and both checkpoint modes under Wine. The two reference inventories match all 1,287 entries. |

The GUI run used Linux. A physical Windows install and a blind first-time player's navigation review remain open.

## WQ01 · The Long Walk

[Play and edit](WINTER_QUARTERS_PLAY.md) · [Plan](WINTER_QUARTERS_PRODUCTION.md)

**Verified on Linux and with Windows executables under Wine.** Started at
`8b8e422`. Runtime 0.7.0, authored adventure v5, ordinary seed
`11223583` (31, 66, 171). The seven checkpoint files use the v56
progress payload for contracts. Continuations use the saved random state.
The shift uses local CHI DOS 1.03 resources. The launcher and editor
checks used isolated Linux desktops. Native Windows GUI testing and
an unaided first-time player's navigation review remain open.

| Revision | Scope |
| --- | --- |
| `4337627` | Title, Mara, editable SHD-2H and recipe inputs |
| `820fc83` | Dry Creek, first shift, Bryan, routes, launcher and authoring |
| `64af383` | Pike, Teo, personal recollections, final playable content |
| `71c45f0` | Payroll, linked winter street, editor, six slots and replay checks |
| `82c955b` | Include the five paintings in both kit distributions, installed probe and play guide |

The private evidence is under `work/wq01/proof/`. The source revision
starts with `e980dafd9591e196`. The playable fingerprint is
`8d3a567775f963d19901f00ad8c07de64814ec218fa52425099735c379c3cb2a`.
Two fresh builds agreed on source, inputs, routes and game. The
editor rebuild and the bundled Linux CLI produced that same fingerprint.
The source has 317 files. The 12-file game passed the release guard.
Original resources, captures and player saves stay outside version control.

### Repeat WQ01

Build the tools and prepare the local caches as in the
[Linux guide](../README.md#build-and-run-on-linux). Use new output paths.
Omit `--windows` if the Windows cross-build and Wine are unavailable.
The GUI probes use Xvfb. The launcher creates a private test profile.

```sh
python3 tools/reference_guard.py record --manifest work/shift-entry.json
python3 tools/author.py capabilities
python3 tools/author.py recipe list
python3 tools/winter_verify.py --output work/shift-proof --sdl --windows
python3 tools/author.py inspect work/shift-proof/source --query summary
python3 tools/author.py validate work/shift-proof/source
python3 tests/test_winter_quarters.py -v
python3 tools/native_smoke.py --editor-winter-only
python3 tools/native_smoke.py --editor-bell-run-only
python3 tools/native_smoke.py --editor-cinder-only
python3 -m unittest discover -s tests -v -p 'test_*.py' \
  -k test_app_runtime -k test_chi_fidelity -k test_bell_run -k test_campaign_ \
  -k test_authoring. -k test_authoring_analysis -k test_visual_inspection
python3 tests/test_cinder_line.py
python3 tests/test_delivery.py
python3 tools/author_delivery_probe.py
ctest --test-dir build -j 2 --output-on-failure
python3 tools/windows_check.py --ctest -j 2
python3 tools/chi_fidelity.py check --scenes-only
python3 tools/reference_guard.py verify --manifest work/shift-entry.json
python3 tools/reference_guard.py verify
```

### Antias, 3025 · Illustrated opening

Use the WQ01 checks above or run `python3 tests/test_winter_quarters.py`.
Under `verification/setup-street`, compare frames 001, 004, 007 and 010
for the title, planet, salt flats and licence. Inspect 013, 016 and 019
for Bryan, the chit and the first directions. Frame 022 is the first step
on foot. The street test checks the actual pixels above each caption, the
three text bands, a held page, a reload in orbit and the skip to Bryan.
The desk route follows the tanks and the red cross using ordinary keys.

The 16 routes and seven checkpoints passed with 1,147 compared steps
and identical final saves. SDL matched 2,211 inputs. The Windows build
under Wine matched all 343 frames across 32 runs. The isolated launcher
test exercised Space, Enter, all six slots, Continue and the earlier
projects. It also changed the orbital caption and heading, checked the
skip destination and undid the edit. The separate independent renderer
check uses the Beacon fixture and its own font.

### Revised Dry Creek

Run the WQ01 commands above. In the new output, use the `verification/setup-keys`
captures to inspect the span from the north (005), at the joint (009),
from the south (012) and on the return (015). The same keyboard sequence
passes the gate (019 and 021), turns east (024) and reaches the striped
sill (027 and 030). The joint must still be safe on the return.

The [tile review](CHI_SKILLS.md) flagged 19 joins at ten cells in the
first build. All cleared in the revised map and its composed world crop.
The static check compared 28 structural edges and left 32 custom tiles
for visual inspection. Recovery's sign, opening, sill and road now line
up at x 29. The supporting examples for the doorway are Land 115 in
maps 01 and 04. The span and gate piers are original campaign art.

All 16 routes and seven checkpoints passed, with 901 compared steps and
byte-identical final saves. SDL reproduced 2,147 inputs. The Windows runner
under Wine matched 32 runs and 257 captured frames. The editor smoke test
checks that both earlier personal projects remain separately selectable.
The working yard check follows the tractor from the road at y 46. Seven
captures cover all six stops and the wrap. Each compares the live 16 × 16
crop with the inspector's selected artwork for that direction.
The general world search still reaches its position budget. The routes
exercise the first shift and its detours, without exhaustive planet coverage.

### WQ01 evidence before the Dry Creek revision

* All 16 route pairs matched across 849 compared steps, including
  byte-identical final saves. Seven shared checkpoints cover the opening
  street, Bryan's offer, the fork, the joint, the keys, the moment after
  settlement and the pay office. The Hawk is on loan at the keys and
  gone when the counterfoil is due. A second visit cannot pay again.
  The camera, accident chit, old crack, brace, detour, new split and tow
  survive saving. The ticket can be declined, purchased later and inspected.
* Gross 500, levy 20. Bracing, a detour and an early tow left 480.
  A fresh split and a late tow after a split both left 445. A ticket
  after a clean delivery left 380. The posted 35 charge applies only to
  a deliberate unbraced impact. WQ01 uses a zero-value loan and one of
  two payroll contracts. Physical issue damage remains work for WQ03.
* The title held through 90 idle ticks and advanced one page on a
  keypress. Direct inputs verified the diagonal junction and the
  Recovery entrance at one, two and four steps. The Hawk also reached
  the warning, joint, gate and diagonal hand-in at all three speeds.
  Trying to enter too far to the side can meet the wall. The same
  west, north and west turn reached the linked winter doorway after
  a refresh, with a separate local response. That test surface stays
  in a disposable project. Its ground substitution is provisional.
* Linux SDL reproduced 2,039 ordinary inputs with five closing idle ticks
  per case. Windows under Wine matched 32 runs, including step states,
  actions, saved bytes and 233 frames. Linux and Wine each passed 95/95
  CTests. All 48 CHI scenes matched across Original, Updated and local
  editable imports. The targeted Python runs passed 103 regression,
  five Cinder Line, six first-shift and four delivery tests. These include
  legacy formats, actor and save boundaries, the Bell Run and the visual
  inspection fixture with three deliberately introduced defects.
* Linux desktop tests for all three campaigns exercised New, F5, Continue,
  Open editor, branch change, Save, reopen, Undo, three comparisons,
  Build and Play. The Winter Quarters check filled slots two through six
  from the Space menu after Continue, including keypad input. The private
  report is `work/winter-quarters-gui-report.json`. The local player sheets
  are `work/wq01/First-shift.png` and `work/wq01/Review.png`.
* Built [both kit folders](CONSTRUCTION_KIT_DELIVERY.md). Each included
  all five paintings byte for byte. The packaged Linux authoring probe
  created the project without CHI setup. Its separate checked build
  with local CHI inputs passed all 16 routes. See `work/wq01/packaged.json`.
* Validation passed. The static graph reaches all 125 nodes from declared
  roots. The bounded navigation search reported `navigation.budget` for
  the 1,024 × 1,024 planet. The declared routes cover all eight yard and
  camp entrances. The wilderness has no claim of exhaustive coverage.
  All 1,287 reference entries matched `work/wq01/entry.json`, including
  content, modes and modification times. The historical guard still lists
  only the earlier `UnBattletech/.git` and `UnBattletech/.git/config`
  differences. The three pre-existing Last Beacon edits were left alone.

### The Long Walk · seeded countryside

Build with `python3 tools/winter_verify.py --output work/wq-country --sdl`
using a fresh destination. Seed 3025 passed 16 routes, seven checkpoints
and 1,182 compared steps. Linux SDL matched 2,446 inputs, plus idle
ticks. Windows under Wine matched 363 frames against Linux. Inspect the
`haul` route for the northern salt pan and `yard` for the southern pumps.
Both cross the town boundary and return. Check the entry directions in
`setup-street` frame 019 and the nurse's follow-up after asking Mara a
question. Read the choices in context as well as checking the text scan.

The [atlas example](WINTER_QUARTERS_PLAY.md#generate-an-atlas) also passed
the campaign checks at seed 810. CHI tile review around Dry Creek
(`--world wq:antias --rect 456 440 104 112`) found no warnings across
11,648 cells and 28 reference edge comparisons. A separate sweep of
the four native terrain families found only the five covered river edges
on each side of the hand-drawn bridge. These checks establish local
joins and tested routes. Distant land can be disconnected.

### WQ02 · Antias surface

Use `python3 tools/winter_verify.py --local-joins --sdl --output work/antias-local`
for the launcher's private build. Omit `--local-joins` and change the output
for the portable recipe. Both tested seed 3025 through 16 routes and seven
checkpoints including the trip to the second pan. The local run matched
1,188 compared steps, 2,498 Linux SDL inputs and 367 frames in the Wine
comparison. Terrain review covered 13,312 cells and 28 structural edges
in the 104 × 128 crop at (456,424), with no warnings. The bank test checks
both native and portable worlds. The SDL desktop smoke covered a private
first launch, earlier projects, save and resume, all six slots, editing,
Undo, rebuild and Play. An unconfigured install can still build a
portable project. Only a new private build reads the owner's join shapes.

### Capacity after WQ01

The first shift occupies one world, 256 sectors, 16,384 discovery cells,
one placed map, eight entrances, 206 tiles, 375 local jigsaws (367 portable), one scheduled
actor, six regions and 248,576 authored pixels. There are three people,
one chassis, 130 events, ten variables, six objectives and four contracts.
The compiled adventure with its prologue is 1,232,073 bytes locally (1,216,943 portable). The 23 rows of
`projected-budget.json` compare measured chapter use with the
[whole-game estimate](winter-quarters-budget.json). The projection reports
`failed` because the full plan exceeds v5 by 340 events, 35 combat groups,
74 hooks and 13 tactical units. The playable chapter fits. The WQ02
load test reproduces each of the four failures independently.

## WQ02 · Range Six

The [play guide](WINTER_QUARTERS_PLAY.md#see-the-new-terrain) covers the
terrain visible in the first shift. The [trial instructions](WQ02_TRIAL.md#reproduce)
contain campaign spoilers. Use a fresh directory and private slots.

The 2 January run used the Antias changes in `bdbda40` and the exercise
in `d7d3e5c`. The original and rebuilt packages agreed in each case.

| Package | Seed | Package fingerprint |
| --- | --- | --- |
| Antias with local joins | World 3025 | `ca63d5698ea9be4cd514a9c1f153c3740c01ea943d0fec1b2ba0d0990f603e59` |
| Range Six | Default state 31, 66, 171 | `63295a2c4b94f0b3fae8cfb29158ee5323df982bb2af7d1ce983d80a8f5810b6` |

* Range Six had 25 reachable events and no analysis diagnostics. The source
  survived an edit, save, reopen and undo. Eight routes from eight checkpoints
  matched across 193 compared steps, including the saves. Linux SDL matched
  5,689 keyboard inputs. Windows under Wine matched 67 frames. The two builds
  also produced identical bytes for 31 additional probe saves of 27,692 bytes
  each. See `work/wq02/range/` for the local run.
* The bounded test loaded 32 maps and two full-size worlds. V5 rejected
  the first excess event, group, hook and persistent unit at counts
  1,025, 17, 33 and 33 respectively. The [capacity table](WQ02_TRIAL.md#capacity-and-storage)
  records the load sizes, remaining space and proposed changes for WQ03a.
* The Antias static search hit its node budget. The routes above establish
  the tested journeys only. Separately, an automated return path in the
  range reported unreachable while ten Left inputs succeeded with the
  whole formation. The `road` case retains the keyboard replay.
* The 66 targeted Python tests and three trial tests passed, along with
  95 CTest cases on Linux, 95 under Wine and 48 CHI reference scenes.
  Original, Updated, their two editable imports and projects at versions
  1–5 passed cross-build save and frame checks. Linux launcher and editor
  smoke tests also covered The Bell Run and The Cinder Line. Native
  Windows testing and an uninterrupted human campaign remain open.
  The reference guard verified all 1,287 entries against
  `work/wq02-entry.json`.

## Winter Quarters planning checks

**VERIFIED locally** for the [production plan](WINTER_QUARTERS_PRODUCTION.md)
at `134fc5b`, before the playable first shift. All totals in the
[cost sheet](winter-quarters-budget.json) are estimates. Summing the act
rows gives 20 story operations and 12 optional jobs. The artwork calculation
gives 891,904 pixels. Two 1,024-square surfaces and eight full detached
interiors use 33,280 discovery cells.

Compared 23 planned totals to the native v5 capacities using the existing
budget reader with a local Cinder Line v5 source for its format limits.
The four expected negative reserves were 340 events, 35 combat groups,
74 hooks and 13 persistent tactical units. To repeat against a built v5
source, supply its directory as the final argument below.

```sh
PYTHONPATH=tools python3 -c '
import json, sys
from pathlib import Path
from cinder_verify import ProjectDocument, binary, budget
source = ProjectDocument(Path(sys.argv[1]), binary("btp-project"))
plan = json.loads(Path("docs/winter-quarters-budget.json").read_text())
report = budget(source, plan)
print(report["format"])
for key, row in report["capacity"].items():
    if row["reserve"] < 0:
        print(key, row["planned"], row["limit"], row["reserve"])
' work/b12/proof/source
```

The local reading copies are `work/Winter-Quarters-Plan.html` and
`work/Winter-Quarters-Plan.pdf`. They include the owner's three draft
illustrations and stay outside Git. Checked the HTML at desktop and phone
widths, its internal navigation, three yard views and playback of the
56-second title study. Checked the 21-page A4 edition for complete
operation and batch lists. The previous historical reference differences
documented below remain. All 1,287 entries match this pass's entry manifest.

## Campaign design study

**VERIFIED locally** against entry revision `1f2e5a2`. See the
[study and replay instructions](CHI_GAMEPLAY_STUDY.md#reproduce-the-observations).
This was a documentation, music and observation pass. No player changes.

* Verified 48 replay comparisons across both built-in editions and fresh
  imports, with a local index of 1,492 references. Separate DOSBox sessions
  used a disposable copy, 10,000 cycles, option 3 for graphics and disk
  and no imported saves. Both opening cards matched the player in RGB.
  The first-time question, party indicators and audience layout differed.
* Reached the imported Original ending after 75,573 inputs. The same
  route split into 50 pieces across saves reproduced the uninterrupted
  final JSON, frame and save exactly. The credit shortcut was used twice.
  Coverage was 17 of 26 building programs with zero reported faults or
  unresolved observations. This route leaves other branches untested.
* Compared two authored games, checked three deliberate visual defects
  in nine inspection frames and tested the proposed writing in a private
  Cinder copy. Tested arrival, entry, optional weighing dialogue, terms,
  acceptance and cancellation. Staged the garage and reunion separately.
* Both music studies decode to 56 seconds of 48 kHz stereo audio in WAV
  and MP3. The local illustrated report loaded all 110 images and both
  cues in Chrome. Checked inspection zoom, the map comparison, links
  and desktop and narrow layouts. The linked edition is at
  `work/chi-direction/index.html`. The self-contained edition at
  `work/chi-direction/BattleTech-Field-Notes.html` embeds the handbook,
  images and MP3s. Verified playback and switching between both cues.
  Both reports stay private because they use locally supplied material.
* All 1,287 reference entries match the start-of-study manifest.
  The historical guard retains the two previously recorded differences
  at `UnBattletech/.git` and `UnBattletech/.git/config`.

## M6 Batch 12

[Play or edit The Cinder Line](CINDER_LINE.md) · [Capacity](CAMPAIGN_CAPACITY.md)

**VERIFIED locally.** Entry revision `e374524`. Development and route
checks used the local DOS 1.03 data. A separate clean checkout with
private resources kept the full Python run independent of the owner's
three edited Last Beacon files.

| Commit | Change |
| --- | --- |
| `538a16b` | Runtime 0.7.0, adventure v5, authoring tools, identity validation and save checks |
| `2769863` | Reuse terrain brushes and campaign generation, preserve The Bell Run |
| `0b86183` | The Cinder Line chapter, production budget, desktop and route checks |
| `1e71724` | Preserve legacy template identities, exercise invalid saves and a two-machine combat reload |

### Reproduce the checks

Use unused output paths. Run the reference checks in a workspace with both
reference trees. The Windows commands require the cross-build dependencies
and Wine. The desktop checks use a private display and temporary profiles.

```sh
mkdir -p work
python3 tools/reference_guard.py record --manifest work/cinder-entry.json
./scripts/build.sh
./scripts/build-windows.sh
ctest --test-dir build -j 2 --output-on-failure
python3 tools/windows_check.py --ctest -j 2
python3 tests/test_campaign_capacity.py
python3 tests/test_cinder_line.py
python3 tests/test_bell_run.py
python3 tools/cinder_verify.py --output work/cinder-proof --sdl --windows
python3 tools/chi_fidelity.py check --scenes-only
python3 tools/native_smoke.py --editor-cinder-only
python3 tools/native_smoke.py --editor-bell-run-only
python3 -m unittest discover -v -s tests -p 'test_*.py'
python3 tools/reference_guard.py verify --manifest work/cinder-entry.json
python3 tools/reference_guard.py verify
```

### Results

* Linux and Windows under Wine passed 95/95 CTest cases each. All 48
  historical CHI scenes matched. The Bell Run passed 10 tests. Its
  source, game files and route plan were byte-identical to the prior
  batch. Targeted v5 checks passed 11 capacity and five chapter tests.
  The clean checkout at `1e71724` passed all 614 Python tests in 259 seconds.
* The chapter rebuilt twice with 341 source files and a 1,242,991-byte
  adventure. The [scope](../examples/authoring/cinder-line/scope.json)
  fits every measured collection. A second test loaded all projected
  counts together with placeholder data. The event graph reaches 108
  of 108 nodes from its declared roots. This is a static graph result.
* All nine v56 checkpoint comparisons matched uninterrupted final saves
  across 806 compared steps. The routes cover a premature visit, hiring,
  publication, secrecy, retreat, deferral, street contacts, all 12 sales
  and returning with two crewed machines. The two full jobs cross both
  planets twice and revisit altered towns. Publication, secrecy and a
  public return with Kit and the Rook left 6,450, 6,950 and 5,250 C-bills.
  Another Linux check saved the two pilots during round four, reloaded
  and won with the same final save as continuous play.
* The nine SDL replays reproduced 8,152 ordinary inputs. Matched runs
  included five idle ticks per case for SDL shutdown. Linux and Windows
  under Wine agreed on states, saves and all 164 captures across 18
  resumed and uninterrupted runs. The two desktop tests covered New
  game, F5, Continue, Open editor, a saved and reopened branch change,
  Undo, three route comparisons, a build and Play.
* All 1,287 reference entries matched the entry manifest including
  contents, modes and modification times. The historical guard still
  reports only the two pre-existing differences at `UnBattletech/.git`
  and `UnBattletech/.git/config`. The owner's three Last Beacon files
  and 97 existing save files retained their entry hashes.

Private reports are in `work/b12/proof/`. The [recipe](../examples/authoring/cinder-line/recipe.json)
and the inputs indexed by `build-report.json` reproduce the chapter.
The guide's separate `recipe build --check` and `inspect` commands also
passed and produced identical game files and route plan.

| Evidence | Digest |
| --- | --- |
| Source revision | `0bea572431316a2bab97d60f0a04221add7cf4ae81e4620dd73bc6025c2ca2bb` |
| Package fingerprint | `ea6716822d21349b0fdb88741eed688a3d86e559291ba77eef3a04dd467d8534` |
| routes.json SHA-256 | `dcc1079d0ca17d960908dd77dc973b8b2cfabec49db57781293245f30fdf135b` |

**UNKNOWN** beyond the declared travel routes. Automatic navigation
stopped at 262,144 reachable positions on each planet. New destinations
need explicit outward and return tests. Native Windows, unaided human
navigation, physical listening and manual combat balance remain open.
The remaining chapters are estimates. Only Dead Weight is playable.

## M6 Batch 11

[Audit and decisions](M6_COMPATIBILITY_AUDIT.md) · [Play The Bell Run](BELL_RUN.md)

**VERIFIED locally.** Entry revision `69f0de8`. I tested in a local clone
with a private DOS 1.03 copy and the existing development dependencies.
The three Last Beacon working files stayed outside the clone. I applied
fixes there and in the main checkout. Delivery used a second checkout at
`30ab20c` with the tested binaries.

| Commit | Change |
| --- | --- |
| `4ff814a` | Create the missing CTest output directory and resolve local Wine dependencies for a fresh prefix |
| `fd2ad34` | Read the active profile's settings and drive The Bell Run through an unpacked kit |
| `deedcb4` | Stage playable revisions, check one saved snapshot and publish a verified migrated copy |
| `30ab20c` | Check renamed saves, keep source paths private and produce repeatable archives |
| `2b54b88` | Add a valid rescue checkpoint and 21 rejected variants to the existing route test |

### Rebuild and repeat

Run in a fresh checkout with the [build prerequisites](../README.md#build-and-run-on-linux)
and local data. Choose unused evidence directories. Run the reference
checks where both reference trees are present.

```sh
mkdir -p work
python3 tools/reference_guard.py record --manifest work/audit-entry.json
./scripts/build.sh "-DCMAKE_C_FLAGS_DEBUG=-g -fstack-usage -ffile-prefix-map=$PWD=."
./scripts/build-windows.sh "-DCMAKE_C_FLAGS_DEBUG=-g -fstack-usage -ffile-prefix-map=$PWD=. -ffile-prefix-map=$(readlink -f local-deps)=local-deps"
ctest --test-dir build -j 2 --output-on-failure
python3 tools/windows_check.py --ctest -j 2
python3 -m unittest discover -s tests -p 'test_*.py'
python3 tools/chi_fidelity.py check --scenes-only
python3 tools/bell_verify.py --output work/bell-proof --windows --sdl
python3 tools/native_smoke.py --editor-bell-run-only
python3 tools/reference_guard.py verify --manifest work/audit-entry.json
python3 tools/reference_guard.py verify
```

All 95 cases passed on Linux and all 95 under Wine. The initial clean
Linux run had five failures writing to the missing directory. A new Wine
prefix could not load the local zlib dependency. Both fixes passed in
the fresh build. The Python suite passed 607 tests in 258.3 seconds.
All ten Bell Run tests passed again after the additional rejection
checks. The launcher and editor journey also passed from the working
checkout. All 48 scenes for Original and Updated, including comparisons
with their private imports, matched pre-M6 commit `5348e28`.

LeakSanitizer needed process tracing on this host. The sandbox blocked
initialisation. The permitted run with tracing passed all 95 cases in
109.85 seconds.

```sh
env -u CFLAGS -u CPPFLAGS -u CXXFLAGS -u LDFLAGS PATH=/usr/bin:/bin \
  cmake -S . -B build/sanitize -DCMAKE_C_COMPILER=/usr/bin/gcc \
  -DCMAKE_C_FLAGS=-fno-pie -DCMAKE_EXE_LINKER_FLAGS=-no-pie \
  -DCMAKE_BUILD_TYPE=Debug -DBTP_SANITIZE=ON -DBTP_FRONTEND=OFF
env PATH=/usr/bin:/bin cmake --build build/sanitize -j 3
UBSAN_OPTIONS=halt_on_error=1 ASAN_OPTIONS=detect_leaks=1 \
  ctest --test-dir build/sanitize -j 2 --output-on-failure
env PATH=/usr/bin:/bin cmake -S . -B build/release -DCMAKE_BUILD_TYPE=Release \
  -DBTP_FRONTEND=OFF -DBUILD_TESTING=OFF
env PATH=/usr/bin:/bin cmake --build build/release -j 3
```

The auxiliary Release build inherited the host's Conda GCC 7.5 compiler
selection. The primary native build used GCC 15.2. Compare peak memory,
ordinary inputs and final bytes after building both.

```sh
set -e
proof=work/bell-proof
mkdir -p work/bell-memory
for route in crew steel retreat reserve early decline return
do
  start="$proof/verification/case-$route/from-start"
  for variant in release sanitize
  do
    out="work/bell-memory/$route-$variant"
    UBSAN_OPTIONS=halt_on_error=1 ASAN_OPTIONS=detect_leaks=1 \
      /usr/bin/time -f '%M KiB %e s' -o "$out.time" "build/$variant/btech-headless" \
      --project "$proof/game" --data "Original DOS" --dialogue-data work/talk-data.bin \
      --combat-data work/combat-data.bin --world-data work/world-data.bin \
      --replay "$start/replay.actions" --frame "$out.ppm" --save "$out.btp" \
      --save-file "$out-slot.btp" > "$out.json"
    cmp "$start/final.ppm" "$out.ppm"
    cmp "$start"/final-*.btp "$out.btp"
  done
  cmp "work/bell-memory/$route-release.json" "work/bell-memory/$route-sanitize.json"
done
```

The [recipe](../examples/authoring/bell-run/recipe.json) reproduced revision
`228ef43d5405dc531ec07b1248cdf806546a4c30d911e9ef8e37ff5fa5ba78ff`
and fingerprint
`648f31981a3339aeb513f85814eb63791b44437f5c0101989327fc7fdd64b791`.
All 847 compared steps and nine checkpoints passed. The seven cases
took 9.36 seconds in comparison mode. The focused pair took 1.97 seconds.
SDL matched 20,799 inputs plus five idle ticks per run. Wine matched
213 captures across fourteen runs. The separately unpacked Windows
headless player also matched the seven final saves and frames.

### Clean installation and archive identity

Use a clean checkout with the built binaries. Each kit and archive needs
an unused path. The two runs shared the same binaries, dependencies and
compression tools. Compiler reproducibility across hosts remains untested.

```sh
set -e
for build in A B
do
  for platform in windows linux
  do
    python3 tools/delivery.py --platform "$platform" --archive \
      --output "work/$build/Construction Kit-$platform"
  done
done
cmp "work/A/Construction Kit-linux.tar.gz" "work/B/Construction Kit-linux.tar.gz"
cmp "work/A/Construction Kit-windows.zip" "work/B/Construction Kit-windows.zip"
mkdir work/installed
tar -xzf "work/A/Construction Kit-linux.tar.gz" -C work/installed
python3 -m zipfile -e "work/A/Construction Kit-windows.zip" work/installed
python3 tools/native_smoke.py --delivery-only "$PWD/work/installed/Construction Kit-linux" \
  --delivery-data "$PWD/Original DOS" --delivery-output "$PWD/work/install-proof"
```

The tested archives in `work/b11/A/` were built from `30ab20c`, before
the additional test and documentation commits.

| Kit | Files excluding inventory | SHA-256 of both archives |
| --- | ---: | --- |
| Linux | 2,534 | `9bc3002efd6e17a111c9534935e118475c72b6b59b5f14351a94054f0751dda3` |
| Windows | 1,324 | `30fda255458c9370452644a35496a5c5a0500456c56facbe7f91b8bc1efed1cd` |

All five Linux installation checks used the delivered Python, Tk and
SDL on a private display, outside the checkout. The Bell Run used the
separate DOS copy and generated fresh caches. The Windows kit requires
Python with Tk and Pillow for the editor. **UNKNOWN** on a native Windows
desktop. See [desktop acceptance](CONSTRUCTION_KIT_DELIVERY.md#native-windows-acceptance-sequence).

Private evidence under `work/b11/` includes build and test logs,
`python-final.log`, `bell-final.log`, `profile.log`, `installed.log`,
`installed-proof/evidence.json`, `slots.log` and
`clean/work/b11-proof/verification/report.json`. The local `old.py`
driver used copies of the owner's slots. `installed.py` exercised the
unpacked Windows player. Temporary player slot copies and redundant
builds were removed after the audit. The tested archives and the
unpacked players remain. All 97 recorded save paths and the three Last
Beacon files retained their entry hashes. All 1,287 reference entries
matched the entry snapshot. The historical check still reports only
the pre-existing changes at `UnBattletech/.git` and `UnBattletech/.git/config`.

## M6 Batch 10

**VERIFIED for the two recorded journeys.** Local commit `d033669` includes
the presentation fixes and a manual input regression. The Bell Run package
fingerprint remains the Batch 9 value. No map, content, timing or save format
changed. Private evidence lives in `work/b10/` on this checkout.

### Visual review

I inspected 320 × 200 frames and nearest-neighbour 640 × 400 enlargements
from the player, including consecutive movement frames and combat stages.
The local comparison was against the 48 Original/Updated pre-M6 port scenes
from `tools/chi_fidelity.py`. This measures continuity with the port.
No new DOSBox or physical XT comparison was made.

* The old authored entry screen replaced the map with almost empty panels.
  The CHI renderer now reuses the native 216 × 56 prompt at (104,72). The
  Bell dispatch Yes frame matches the Original armour shop prompt pixel
  for pixel outside the eight-pixel building-name row. Right highlights No.
  The independent renderer keeps its existing layout.
* Returning from Morrow, the journal showed the completed freight job on
  page 1. It now opens on the first active assignment, page 3 of 5 here.
  Left twice still finds the receipt. Saved page order is unchanged.
* The detour left the eastbound road south past the tanks and approached
  Eastport from below. I missed the packet office to the west. Its brass
  sign was visible at 2× and two right inputs found the door. No second
  miss occurred on the scripted return. The paired dishes mark the bend
  on Morrow. The tanks survived the trip home and the mill changed visibly.
  The sectors scrolled through both town edges without a departure prompt.
  The map revealed a narrow explored corridor. The blue walker and bell
  signs are small at 1×. Several roofs repeat and the grass between the
  road and entrances leaves fewer cues than the dense Citadel frontage.
* The Jenner changed gait across inputs 34–37. Holding at 34 and sampling
  after 8, 12, 16 and 20 idle steps produced three distinct electric field
  images at (248,0) in the 16 × 64 crop. The gap was visible in battle
  and during exploration afterward. The dialogue and rescue choices fitted the panels
  examined. The control question follows the breach and crew messages.
  There is no training cockpit sequence on this field encounter.
* **INFERRED** landmark legibility. I already knew the route from Batch 9.
  The new southern approach tests recovering from a missed entrance.
  **UNKNOWN** whether a first-time human can find both roads unaided.
  The real-time runs used SDL dummy drivers. Visual inspection sampled
  frames from the same inputs, without live human observation or listening.

### Combat and audio

| Route | Inputs before SDL tail | Real time | Seven-round interval | Result |
| --- | ---: | ---: | ---: | --- |
| Manual detour | 2,610 | 83.760 s | 66.336 s | 3,200 C-bills, assigned Jenner |
| Computer, crew | 2,985 | 95.753 s | 76.160 s | 2,840 after refit and ammo, crossed breach |

Each route ran from the opening to beyond payday without reloads. Both
saved the miners together. The manual watch selected Walk, two steps east
and Begin Fight, then advanced rounds without selecting weapons. The
automatic mask stayed zero. Kel survived. **APPROXIMATE difficulty.** The
volunteers and seven-round timer permit a passive win on this seed. Review
that trade-off before extending the campaign. I left combat balance alone.

At 32 ms per logical input the first round started at 501 and 475
respectively. Victory text appeared at 2,574 and 2,855. The last active
effect samples in the state trace occurred at 2,552 and 2,841. Neither
queue exceeded one effect. The first computer-controlled beam ran at 484,
strike at 514 and visible impact at 517. Reference inputs
`ordinary-combat.actions` show the same 30-step beam-to-strike interval
at 4,805 and 4,835. The computer run also exercised shot and destruction
sounds. Both SDL reports showed 48 kHz, peak queue 4,096 bytes (about
43 ms), with 2,037,576 and 2,316,090 nonzero samples respectively. Both
recordings matched their inputs plus five trailing idle ticks, with exact
headless final JSON and frame equality. Menu reading time was scripted.
Speaker timbre, device latency and perceived pacing remain **UNKNOWN**.

### Reproduce

Run from the prepared checkout with a fresh private output. The manual
fixture contains ordinary input names and repeat counts. The computer
route comes from Batch 9. For an individual screenshot, replay a prefix
with `build/btech-headless` and `--frame` in place of the SDL options.

```sh
env PATH=/usr/bin:/bin cmake --build build -j 4
env PATH=/usr/bin:/bin cmake --build build-windows -j 4
python3 tests/test_bell_run.py
python3 tests/test_chi_bridge.py
ctest --test-dir build -j 2 --output-on-failure
python3 tools/windows_check.py --ctest -j 2
python3 tools/chi_fidelity.py check --scenes-only
python3 tools/author.py recipe build --file examples/authoring/bell-run/recipe.json \
  --output work/b10-replay --check
d=work/b10-replay
python3 -c 'import json
for key,n in json.load(open("tests/fixtures/bell-manual.json")):
    for _ in range(n): print(key)' > "$d/manual"
cp "$d/verification/case-crew/from-start/replay.actions" "$d/auto"
for name in manual auto
do
  SDL_VIDEODRIVER=dummy SDL_RENDER_DRIVER=software SDL_AUDIODRIVER=dummy \
  ./build/btech-port --project "$d/game" --data "Original DOS" \
    --combat-data work/combat-data.bin --dialogue-data work/talk-data.bin \
    --world-data work/world-data.bin --smoke-replay --replay "$d/$name" \
    --save-file "$d/$name.btp" --record "$d/$name.actual" \
    --audio-report "$d/$name.report" --frame "$d/$name.ppm" > "$d/$name.state"
done
python3 tools/reference_guard.py verify --manifest work/m6-b10-entry.json
python3 tools/reference_guard.py verify
```

All 8 Bell Run tests, 10 mixed CHI quest tests, 95 Linux CTests, 95
Windows/Wine CTests and 48 scene checks passed. All 1,287 reference entries
matched the local entry manifest. Historical differences remain confined to
`UnBattletech/.git` and `UnBattletech/.git/config`. All three owner-edited
Last Beacon files matched their entry hashes. No private art was staged.

## M6 Batch 9

[Play and edit The Bell Run](BELL_RUN.md). The local commits are
`ddba2cd` for short authored pilot names, `5d7f0f7` for the campaign,
launcher and recipe, `bc31306` for editor, rendering and cross-platform
checks, `1984733` for ordinary SDL replays and `e7a8aa5` for the CHI
quest compatibility fix. No save format or engine version changed.
All captures, route logs, generated packages and save
files are local evidence.

From a configured build with the local CHI 1.03 files and prepared caches,
use fresh output paths. See the [Linux build](../README.md#build-and-run-on-linux)
and [Windows build](../README.md#windows-build-and-run) for prerequisites.

```sh
env PATH=/usr/bin:/bin cmake --build build -j 4
env PATH=/usr/bin:/bin cmake --build build-windows -j 4
python3 tools/author.py recipe build --file examples/authoring/bell-run/recipe.json \
  --output work/m6-b9-bell --check
python3 tools/bell_verify.py --output work/m6-b9-proof --sdl --windows
python3 tools/native_smoke.py --editor-bell-run-only
python3 tests/test_bell_run.py
python3 tests/test_chi_bridge.py
python3 -m unittest discover -s tests -p 'test_[a]*.py'
python3 -m unittest discover -s tests -p 'test_[c]*.py'
python3 -m unittest discover -s tests -p 'test_[d-z]*.py'
ctest --test-dir build -j 2 --output-on-failure
python3 tools/windows_check.py --ctest -j 2
python3 tools/chi_fidelity.py check --scenes-only
python3 tools/reference_guard.py verify --manifest work/m6-b9-entry.json
python3 tools/reference_guard.py verify
```

The extended check rebuilds the recipe, samples consecutive watches and
times the focused cases. The optional SDL comparison was added and run
against the same retained verification directory after the Wine pass.
The command above combines both checks on a fresh run. Omit `--windows`
without the Wine toolchain. The entry manifest is local to this checkout.

**VERIFIED.** The clean CLI check took 11.421 seconds here. Two separate
builds agreed on source revision
`228ef43d5405dc531ec07b1248cdf806546a4c30d911e9ef8e37ff5fa5ba78ff`,
package fingerprint
`648f31981a3339aeb513f85814eb63791b44437f5c0101989327fc7fdd64b791`,
input hashes, routes, metadata and gameplay files. The release check passed
on 16 files. The 102 events had no graph diagnostics. Each of the two
1,024 × 1,024 worlds has two towns. Between them the worlds use 33 distinct
jigsaws. The scenario covers all six entrances.

Nine checkpoints served seven routes. All 847 declared steps matched
between the reconstructed paths and uninterrupted runs, including state
hashes, actions, events, outcomes and exact final saves. Each directory
`verification/case-<id>/from-start/` contains the ordinary inputs in
`replay.actions`, a scenario, a report, event and combat logs, captures
and a final save. The corresponding `from-checkpoint/` holds the resumed run.

| Route | Result | From start (inputs) | After loading (inputs) |
| --- | --- | ---: | ---: |
| `early` | Watch and packet unavailable before the contract, hire still offered | 116 | 115 |
| `crew` | Volunteers restore Brass by round three, payment, salvage, refit, rearm and crossing the gap both ways | 2,985 | 95 |
| `steel` | Six hours later, Brass disabled, two racks, refit and second victory in the Jenner | 4,592 | 2,265 |
| `retreat` | Withdrawal leaves the gap open and reserves spent, followed by a successful retry | 2,948 | 2,480 |
| `reserve` | Last rack spent on the Hawk, reserves exhausted, another watch with a fresh scout | 6,468 | 3,612 |
| `return` | Revisit the rescued mine and return with the Jenner, ruined mill and breach retained | 3,284 | 394 |
| `decline` | Wait at the pump, fail to book the return passage, resume the rescue choice | 406 | 168 |

The focused `crew` and `return` cases took 1.8909 seconds including six
shared setup stages of 2,890 inputs in total. The two tails used 489
more. The verification pass also ran 20 combinations of `crew`, `steel`,
`retreat` and `reserve` at 5 through 9 rounds, starting funds 100, gross
pay 1,000 and repair cost 400. All passed. This parameter sweep preceded
the editor key-order fix and is recorded in `work/b9-sample.log`.

**VERIFIED, ordinary input and presentation.** The standalone headless game
recreated each scenario's save and final frame from the 20,799 actions
alone. SDL with dummy drivers recorded exactly those inputs plus its five
trailing idle ticks per run. Replaying the recorded length matched final
state, frame and save bytes in all seven cases. Comparing at different
lengths changes animation and clock state. The Windows runner under Wine
matched Linux on all fourteen uninterrupted and resumed runs, including
step hashes, inputs, event and combat traces, save bytes and 213 PPM frames.

The pixel test projects the two tanks and both dishes through the actual
camera. Each 16 × 16 crop matched the indexed drawing on both trips.
The mill crop changed on the return trip. The area after Kel's name is
clear. Previously the native fallback left part of Jason visible. The first
fix hid Jason in an imported CHI campaign with optional quests loaded
before the native party was initialised. The new regression test failed
on that revision. Checking which story is active restored the complete
opening frame in both editions, including the Windows Original under Wine.

In an isolated Xvfb session the launcher created a private copy, started
the SDL game, accepted Space, Up and F5, quit, then continued the quicksave.
The editor opened Bellwater, redirected the first rescue choice, saved,
reopened, used Undo, saved and reopened again. It compared all three
linked routes, rebuilt identical files and played the project. The launcher
save was unchanged. See `work/bell-run-gui-report.json`.

**APPROXIMATE balance.** Both paths used seeds 11223583, 2213581, 404657,
510506 and 912345. In two consecutive seven-round watches per seed,
computer control won 10/10 with Brass and 10/10 without Brass. Neither
branch used a refit. Mean armour loss per watch was 12.6 and 17.0
respectively, with zero structure loss on both. Human difficulty remains
unmeasured.

**Limits.** The analyser issued `navigation.budget` for each world after
262,144 positions. The successful walks prove the chosen paths. Other
approaches can remain untested. **INFERRED** from the surviving landmarks,
the turns should be recognisable. **UNKNOWN** until Batch 10 are first-time
navigation, real-time pacing and sound order. Wine does not verify a native
Windows desktop session.

**Regression checks.** The initial 600 Python tests passed in four groups
(86 + 7 + 207 + 300), as did 95 Linux and 95 Windows/Wine CTests and 48
Original/Updated reference scene checks. After adding the mixed-campaign
test and rebuilding both targets, all 10 bridge tests and 7 Bell Run tests
passed, bringing the total to 601 distinct Python tests. All 48 reference
scenes and five targeted CTests passed again. The Windows headless player
also reproduced the `crew` route's final frame and save bytes from the
recorded actions. The entry manifest matched all
1,287 entries in both reference trees. The historical manifest still differs
only in `UnBattletech/.git` and `UnBattletech/.git/config`, both pre-existing.
The owner's three modified Last Beacon JSON files retained their entry hashes.

## M6 Batch 8

Local commits `4ee3f0c`, `1ed7a6b` and `eda66d0` add campaign route comparisons
and the Narrative workspace. The native scenario runner can record the hash of each
serialized state and align events and outcomes to input steps. The 0.6.0 game
and authored v4 save format retain their existing behavior.
[Author and play the trial](CAMPAIGN_ROUTES.md)

```sh
env PATH=/usr/bin:/bin cmake --build build --target btp-author-playtest -j 4
env PATH=/usr/bin:/bin cmake --build build-windows --target btp-author-playtest -j 4
python3 tests/test_campaign_routes.py
python3 tests/test_scenario_checkpoints.py
python3 tools/campaign_routes_demo.py --output work/m6-b8-campaign-final --windows
python3 tools/author.py routes work/m6-b8-campaign-final/copper/source \
  --file work/m6-b8-campaign-final/routes.json --case tow-crew --case ferry-crew \
  --output work/m6-b8-focused-final
python3 tools/native_smoke.py --editor-narrative-only
python3 tools/native_smoke.py --editor-chi-bridge-only
python3 -m unittest discover -s tests -p 'test_*.py'
ctest --test-dir build -j 2 --output-on-failure
python3 tools/windows_check.py --ctest -j 2
python3 tools/chi_fidelity.py check --scenes-only
python3 tools/reference_guard.py verify --manifest work/m6-b8-entry.json
```

**VERIFIED.** The independent trial builds a private extension of Copper Line.
Eight routes share seven saves. Every continuation matches its uninterrupted
counterpart on logical inputs, story events, battle outcomes, serialized state
at each declared step and exact final save bytes.

| Route | Observed consequence | From start (ticks) | From checkpoint (ticks) |
| --- | --- | ---: | ---: |
| `last-wave` | Exhausted the reserve, won the battle and settled for 2,050 C-bills | 615 | 463 |
| `tow-recovery` | Withdrew the convoy, recruited Ivo and returned a duplicate manifest for 2,015 C-bills | 196 | 139 |
| `tow-crew` | Reached the crew at minute 45 via the open road | 88 | 2 |
| `ferry-crew` | Waited until minute 165, saved the crew by ferry and saw the flooded road | 91 | 5 |
| `late-tow` | Arrived at minute 195, met the flooded-road branch and kept the objective active | 94 | 2 |
| `carrier-loss` | Enemy AI destroyed the named signal carrier, failed its objective and returned a surviving party to exploration | 64 | 22 |
| `ending` | Filed the final report, reached the ending and verified that Accept requests exit | 592 | 3 |
| `continue` | Kept exploring and handed in the freight report | 606 | 17 |

The focused rescue run generated three setups, shared 86 setup inputs and
played seven further inputs across the two selected routes. Six cases were
unselected. These tick counts describe simulation work. Wall time also includes
loading the game. The retained-evidence test perturbs a copy of two saved-state
checks and verifies that the comparison points to the earlier step and event.
Rules and RNG still come from the native player.

The World Survey journey also passed the route comparison for a save immediately
after landing on the second planet. The 27-step route used 346 inputs from the
start and 224 after loading, with exact final save equality and both planets'
discovery retained. The plan and evidence are under `work/m6-b8-two-planets/`.

Linux and Windows under Wine matched for all sixteen new-game and resumed
plays, including per-step evidence, inputs, event and combat traces and final
save bytes. Evidence is under `work/m6-b8-campaign-final/verification/` and
`work/m6-b8-campaign-final/windows/`. This comparison uses the independent trial
and one recorded seed. Existing seeded suites cover other cases separately.

The Linux Tk smoke test ran at 1024 × 768. It found two objectives by one shared
title, followed a schedule link, inspected a condition, changed the rescue
destination through its form, and ran both branches. The wrong branch opened
`copper:ferry-report` from its assertion. A deliberately wrong tile expectation
opened (35, 24) in Lark Crossing, in tile coordinates. Undo restored the original
revision and both comparisons passed. The editor launched an isolated SDL
session at the saved choice, then rebuilt the same package fingerprint. The
existing mixed CHI quest workspace also passed its smoke test. Screens
are `work/narrative-context-gui.png` and `work/narrative-routes-gui.png`.

All 593 Python tests passed in four groups, including six campaign-route tests.
The 95 Linux and 95 Windows/Wine CTest checks passed, and all 48 Original and
Enhanced CHI reference scenes matched. The reference guard rechecked all 1,287
entries against the Batch 8 entry snapshot. The historical baseline reports
the existing `UnBattletech/.git` and `.git/config` differences. The owner's
existing demo edits remain byte-identical to their entry state.

## M6 Batch 7

Local commits `949dd70`, `a8553bc` and `d33c394` add checkpoint capture,
the editor view and source navigation refinements. The player records visual
metadata only for requested captures. Runtime rules and the save format are
unchanged. The [visual inspection guide](VISUAL_INSPECTION.md) describes the
report, editor, plan schema and current tracing limits.

Run from a built checkout with Python 3 and Pillow. The CHI trial needs a
locally supplied DOS 1.03 installation; the independent trial does not. All
output directories below must be fresh. The Windows comparison needs the
Windows player build and Wine.

```sh
env PATH=/usr/bin:/bin cmake --build build --target btp-author-playtest -j 2
env PATH=/usr/bin:/bin cmake --build build-windows --target btp-author-playtest -j 2
python3 tests/test_visual_inspection.py
python3 tools/visual_trial.py --output work/m6-b7-inspection-final
python3 tools/visual_trial.py --independent --output work/m6-b7-portable
python3 tools/author.py visual trace work/m6-b7-inspection-final/report \
  --frame walking-2 --at 212 74
python3 tools/visual_windows_check.py work/m6-b7-inspection-final/report \
  --output work/m6-b7-windows-final --data 'Original DOS' \
  --dialogue-data work/m6-b7-inspection-final/dialogue-data.bin \
  --combat-data work/m6-b7-inspection-final/combat-data.bin \
  --world-data work/m6-b7-inspection-final/world-data.bin
python3 tools/native_smoke.py --editor-visual-report-only
python3 tools/native_smoke.py --editor-authoring-only
ctest --test-dir build -j 2 --output-on-failure
python3 tools/windows_check.py --ctest -j 2
python3 tools/chi_fidelity.py check --scenes-only
```

**VERIFIED.** The CHI trial captures nine frames in three shots from two checkpoints.
At `spur:home` map tiles (12, 13) and (13, 13), the intentionally damaged
`visual:road` differs on 16 edge pixels against a threshold of two. Its world
tile is (45, 29). Frames at ticks 13, 15, 17 and 19 alternate the animated
stripe with a fixed camera. Walking captures `visual:rook` frame 6, whose
silhouette centre differs from the median by 5.25 pixels against a tolerance
of two. Pixel (212, 74) at `walking-2` resolves the ground and the opaque
sprite candidate, including the image and its `chi:red-stinger` origin.
`spur:lamps-offer` is identified by ID and text field. Its oversize draft
would use 32 rows against 21, but the shared validator rejects its length, so
its crop is a simulation. The independent-art trial also completed all three
checks. These thresholds identify material to review, not artistic verdicts.

The actual Tk workspace test captured the independent trial, clicked through
to its map, sprite and dialogue editors and checked that the project revision
remained unchanged. The offline report's click handling was exercised in a
JavaScript test. For the CHI trial, Linux and Windows under Wine produced
identical pixels, camera metadata, final states and save bytes for all nine
captures. The Windows result is `work/m6-b7-windows-final/report.json`.
Local report and desktop evidence are under `work/m6-b7-inspection-final`
and `work/visual-report-gui.png` respectively. Original artwork in the
private trial is not committed.

The 587 Python tests passed in four groups. One group was interrupted during
the initial parallel run and passed when rerun separately. The 13 visual
tests were rerun after the final dialogue navigation adjustment. All 95 CTest
checks passed on Linux and all 95 under Windows/Wine. All 48 original and updated
CHI reference scenes matched. The historical reference manifest reports
pre-existing differences in `UnBattletech/.git` and its config. A manifest
recorded at Batch 7 entry verified all 1,287 reference entries unchanged
through this work. The owner's existing demo edits were preserved.

## M6 Batch 6

Local commits `7193beb` (queries and failed destinations), `520eb03`
(district compiler, review and replay), `d0fa16d` (editor inspection and
Undo), `918a70c` (frontage search and SDL verification) and `54d6c97`
(eight-job boundary and instrumented runner) extend the
authoring tools. Runtime 0.6.0 and authored v4 save v56 are unchanged.
[Play, edit and reproduce The Night Shift](DISTRICT_RECIPES.md)

Run from a built checkout with the local DOS 1.03 installation. Choose
fresh output directories. The Windows and sanitizer checks use the
existing Windows and instrumented builds. The independent generator
works with just the repository examples and native tools.

```sh
python3 tests/test_authoring_context.py
python3 tests/test_district_recipe.py
python3 tools/district_demo.py --windows --output work/m6-b6-switchyard
python3 tools/district_demo.py --independent --output work/m6-b6-search
python3 tools/district_demo.py --sanitize --output work/m6-b6-instrumented
python3 tools/author.py recipe replay work/m6-b6-switchyard/district \
    --repair work/m6-b6-switchyard/repair --output work/m6-b6-rebuilt
diff -qr work/m6-b6-switchyard/game work/m6-b6-rebuilt/game
python3 tools/author.py lint work/m6-b6-switchyard/source --data 'Original DOS' \
    --dialogue-data work/m6-b6-switchyard/dialogue-data.bin \
    --combat-data work/m6-b6-switchyard/combat-data.bin \
    --world-data work/m6-b6-switchyard/world-data.bin \
    --output work/m6-b6-switchyard/lint.json
python3 tools/native_smoke.py --editor-district-only
python3 tools/native_smoke.py --editor-review-selection-only
python3 tools/native_smoke.py --editor-world-review-only
python3 tools/native_smoke.py --editor-authoring-only
python3 -m unittest discover -s tests -p 'test_*.py'
ctest --test-dir build -j 2 --output-on-failure
python3 tools/windows_check.py --ctest -j 2
python3 tools/chi_fidelity.py check --scenes-only
```

**VERIFIED.** The test base comes from `tools/district_demo.py` and
`large_world_demo.template`. The CHI and independent paths use
`examples/adventure-demo` and `examples/beacon-demo` respectively.
The shared input is `examples/authoring/district/switchyard.json`.
The 24 × 24 district begins at world tile (56, 16) on a 128 × 64 planet.
It crosses the x=64 sector boundary. The protected Mill Pond overlay and
its tile dependencies remain unchanged. The 49 operations in three groups
make 48 object changes. The final lint run reports 37/37 graph nodes
reachable from declared roots, 31,535 initial-party positions, three maps,
two encounters and zero diagnostics.

The trial places `spur:box` at (24, 10) on legal ground inside a sealed
yard. Step 8 reports `route.unreachable` at that door. The automatic search
reproduces the failure and rules out (24, 8), (22, 8) and (26, 8). The
fourth candidate (24, 24) passes. These are local movement coordinates.
The only correction is one `marker.move` scoped to `adventure.maps/spur:east`.
The composition of the reviewed changes matches the corrected recipe's
source revision. A separate test protects the successful position and
verifies that the search finds another reachable, legal placement.

| Generated route | Inputs and checks | CHI ticks | Independent ticks | Ending balance |
| --- | --- | ---: | ---: | ---: |
| contracts | 45 steps, two victories and payments, repeat visit | 260 | 198 | 2,050 |
| gates | 22 steps, out-of-order visit, early hand-in and retreat | 119 | 119 | 500 |

The CHI runs produce identical final state and save bytes on Linux and
Windows under Wine. Both editions of the trial resume from `paid-1` and
`paid-2` with identical final saves. The instrumented Linux player
completes the search, both cases and both continuations with leak checks
enabled. The 1024 × 768 Linux Tk test opens the recipe, inspects the
source event routes, runs both cases from Checks, applies and undoes the
district, inspects the two door previews, then applies, undoes, redoes,
saves and reopens the correction. Both reopened cases pass. Their SDL
action recordings, final states and pixels match headless replays with
the same five trailing idle inputs. Local screenshots are
`work/district-{events,checks,repair}.png`.

Replaying from retained inputs reproduces every exported file, including
the source map, receipts and attribution (7 CHI files, 10 independent).
The first comparison found missing README, license and credits files in
authoring snapshots. Snapshots now preserve the same document list used
for export, and replay checks their hashes independently of save identity.
The corrected CHI source revision is
`3ae09f1e94190c4813c67362095d80a7924e31bbcacfd008d26594f554ca18c3`.
The CHI runtime fingerprint is
`7831171d0fdaf367a5bb17e729c1c03c4a59cc15340f8901104aba62be188148`.
The independent fingerprint is
`3c800807e1f805e4011c31f0419181bd9343a0ce6a22c9a1403b1d7e7b34b8fa`.

An independent 147-step test chains the two patrols and six deliveries,
collects the eight payments for a final balance of 5,950 and rejects a
ninth job at `$.jobs`.

**Compatibility.** All 574 Python tests passed across nine groups,
including 18 new query and district tests. All 95 native tests passed
on Linux and again on Windows under Wine. All 48 frozen Original and
Updated CHI scenes matched. The entry guard matched all 1,287 entries
in both reference trees. The historical guard still reports the two
pre-existing differences at `UnBattletech/.git` and its `config`.
The three owner-edited Last Beacon JSON files retained their entry hashes.

```sh
python3 tools/reference_guard.py verify --manifest work/m6-b6-entry.json
python3 tools/reference_guard.py verify
```

**APPROXIMATE.** Ranking door positions by nearby wall geometry cannot
determine which building was intended. **UNKNOWN.** Native Windows Tk,
large-campaign arrival sequences and the suitability of these two short
encounters for a longer economy remain untested. The independent fixture
is suitable for regression tests. Use local CHI materials for art review.

## M6 Batch 5

Local commits `266842a` and `e72ed93` implement contracts, named unit state,
repeatable waves and the authoring tools. `b580a0a` adds the journal and
loan protection in crew assignment. `7b0c1a8` and `f49213b` extend the
tests and payoff range. Use fresh output directories.
[Copper Line play and authoring guide](CAMPAIGN_PROGRESS.md)

```sh
./scripts/build.sh
python3 tests/test_campaign_progress.py
python3 tests/test_living_world.py
python3 tools/convoy_demo.py --output work/copper-check
python3 tools/author.py inspect work/copper-check/source
env PATH="$PWD/local-deps/xvfb/usr/bin:$PATH" \
    xvfb-run -a -s '-screen 0 1440x940x24 -nolisten tcp' \
    python3 tools/editor_campaign_progress_smoke.py --output work/copper-editor
```

**VERIFIED.** The 72-step crossing takes 615 logical ticks. A 500 C-bill
balance becomes 375 on acceptance. A repeat acceptance is harmless and
hand-in before delivery is rejected. In the 12-round battle defenders
defeat seven waves of two scouts. The first two rounds run with the
battery disabled. Repair completes in round 3. A second fault in round
6 starts another repair. A scheduled wagon occupies the battery anchor
in rounds 8 and 9. The battery returns after the wagon clears it in
round 10. Mica arrives in round 3 and Sable in round 6.

The loan has 146 maximum armour points and 96 structure points. It
returns with four missing armour points. The agreed 2,400 C-bill maximum
gives a 40 C-bill damage charge after rounding up. The final 2,050 C-bill
balance includes 1,800 gross pay, a 125 entry fee, an 85 deduction and
40 for damage. A second hand-in pays nothing. See
`crossing/step-071.png` for the account and `crossing/events.jsonl`
for the dated wave and repair records.

**VERIFIED.** The 49-step retreat and rescue takes 196 ticks. Both
carriers withdraw, two reserve units stay spent, and repair retains all
three rounds. Ivo joins for 75 C-bills and recovers the manifest at the
tow camp. Payment leaves 2,015 C-bills and returns the undamaged loan.
An additional live ambush test destroys Sable while Mica arrives.
Only Mica's relationship credit is paid. A separate retreat test loads
the save and re-enters the encounter, comparing both carriers' saved
positions and damage with the new live records.

**VERIFIED.** Seven checkpoint continuations in fresh Linux processes
match the final save bytes. Both complete routes on the Windows player
under Wine match results, the five intermediate frames, both final frames,
seven checkpoint files and both final saves. Both Linux SDL routes
also match headless playback of their recordings, including the five
trailing idle ticks. The ordinary player loads the pre-payment checkpoint
and reproduces the final receipt from the rest of the key recording.
The editor test edits terms, updates a named unit,
round-trips wave and event forms, uses Undo and Redo, rebuilds the
reopened source and reruns both routes.

```sh
ctest --test-dir build -j 2 --output-on-failure
./scripts/build-windows.sh
python3 tools/windows_check.py --ctest -j 2
python3 tools/convoy_demo.py --windows --output work/copper-line-b5
python3 tools/chi_fidelity.py check --scenes-only
./scripts/test-sanitize.sh --core-only
python3 -m unittest discover -s tests -p 'test_*.py'
```

To replay with the instrumented author runner, build with the sanitizer
script and use a fresh directory.

```sh
env PYTHONPATH=tools python3 - <<'PY'
from pathlib import Path
import convoy_demo as demo
out = Path("work/copper-sanitized")
out.mkdir()
demo.RUNNER = demo.ROOT / "build/sanitize/btp-author-playtest"
print(demo.verify(demo.make_game(out), out))
PY
```

**Bounds and compatibility.** All 556 Python regression tests pass across
nine groups. All 95 native regression tests pass on Linux, Windows under
Wine and with sanitizers. The instrumented author runner completes both
routes and all seven checkpoint continuations.
The twelve focused tests exercise rejected
hand-in, payoff with and without funds, loan resale protection, blocked
whole-wave deployment, named unit re-entry, corrupt receipts, an earned
rescue and the transaction API. Batch 4's ten v55 tests and the 48 frozen
CHI scene checks pass. The reference guard matched 1,287 entries at batch
entry. The historical guard retains its two pre-existing
`UnBattletech/.git` metadata differences. Native Windows desktop
behaviour and the balance of a full campaign siege remain **UNKNOWN**.

## M6 Batch 4

The [living world guide](LIVING_WORLDS.md) has the player command and editor
instructions. Local commits `1c0520e` and `76886b1` implement the simulation,
save extension and native tools. `32790ae` adds the authoring contract and
freight yard trials, `bce67b5` adds the editor and `ae12b6b` extends the tests.
The trial reads the local DOS resources. Keep all generated files private.
Use a new output directory for each run.

```sh
./scripts/build.sh
python3 tests/test_living_world.py
python3 tools/living_world_demo.py --output work/freight-check
python3 tools/author.py inspect work/freight-check/source
env PATH="$PWD/local-deps/xvfb/usr/bin:$PATH" \
    xvfb-run -a -s '-screen 0 1440x940x24 -nolisten tcp' \
    python3 tools/editor_living_world_smoke.py --output work/freight-kit
env PATH="$PWD/local-deps/xvfb/usr/bin:$PATH" \
    xvfb-run -a -s '-screen 0 1440x940x24 -nolisten tcp' \
    python3 tools/editor_large_world_smoke.py --output work/freight-large
```

The focused tests make an independent temporary game and need no DOS
assets after the tools are built. The other commands exercise the CHI
presentation and the real Tk workspace. The Windows pass adds `--windows`
to the generator after the cross-build and Wine setup.

```sh
ctest --test-dir build -j 2 --output-on-failure
./scripts/build-windows.sh
python3 tools/windows_check.py --ctest -j 2
python3 tools/living_world_demo.py --windows --output work/last-freight
./scripts/test-sanitize.sh --core-only
python3 -m unittest discover -s tests -p 'test_*.py'
python3 tools/chi_fidelity.py check --scenes-only
```

To exercise the new routes with the instrumented player after the sanitizer
build, use the independent fixture and a fresh output directory.

```sh
env PYTHONPATH=tools python3 - <<'PY'
from pathlib import Path
import living_world_demo as demo
out = Path("work/freight-sanitized")
out.mkdir()
demo.RUNNER = demo.ROOT / "build/sanitize/btp-author-playtest"
print(demo.verify(demo.make_game(out, False), out, False))
PY
```

### Reproduction and evidence

**VERIFIED.** Aster and Boreal have matching town origins at (956,964).
The first town spans the sector edge at x = 960. The 116-step `crossing`
route takes 206 logical ticks. It saves west of town and inside, cuts the
west road, breaches the wall from the west, checks the line in both
directions, closes the gap from the east and tests the blocked approach
again. It reopens the breach from the east. Compare `crossing/step-008.png`
and `step-040.png` at pixel (262,137). The discovered fence at local
tile (10,13) changes from red to grey road. Boreal retains the fence.
The observation zone triggers when the road opens. Silencing the post
prevents a second warning.

**VERIFIED.** Deploying the last unit leaves an empty lift after retreat,
two 720-minute journeys and a 480-minute wait. The final minute is 2,039.
The off-planet truck and clerk follow their timetables. The pending save
opens the first dispatch with the second still due. The 15-step `train`
route takes 426 logical ticks with CHI presentation and 186 with the
independent presentation. For local half-tiles (24,14) to (38,14), the
combat line-of-sight check reports blocked, clear and blocked at minutes
1, 2 and 3. See `train/step-006.png`, `step-009.png` and `step-013.png`.

**VERIFIED.** Seven crossing saves and one mid-fight save each resumed in
a fresh process and reproduced the uninterrupted final save byte for byte.
Both native routes and the eight continuations also passed with the
sanitized runner using independent art. Linux and Windows under Wine
matched the two route results, nine intermediate frames, both final frames,
nine checkpoint files and both final saves. The normal Linux player also
loaded the mid-fight save and produced the identical final bytes.

```sh
d=work/last-freight
./build/btech-port --headless --project "$d/game" --data "Original DOS" \
    --dialogue-data "$d/dialogue-data.bin" --combat-data "$d/combat-data.bin" \
    --world-data "$d/world-data.bin" --load "$d/train/checkpoint-moving.btp" \
    --replay "$d/train/resume-moving/replay.actions" --save "$d/reloaded.btp"
cmp "$d/reloaded.btp" "$d"/train/final-*.btp
```

**VERIFIED.** Both Linux SDL routes in Xvfb recorded the expected logical
keys plus five idle ticks. Headless playback of each recording matched
the final JSON, pixels and save. The following commands repeat that check.

```sh
d=work/last-freight
for route in crossing train
do
    out="$d/$route"
    env PATH="$PWD/local-deps/xvfb/usr/bin:$PATH" SDL_AUDIODRIVER=dummy \
        SDL_RENDER_DRIVER=software xvfb-run -a -s '-screen 0 1440x940x24 -nolisten tcp' \
        ./build/btech-port --project "$d/game" --data "Original DOS" \
        --dialogue-data "$d/dialogue-data.bin" --combat-data "$d/combat-data.bin" \
        --world-data "$d/world-data.bin" --save-file "$out/play.btp" \
        --smoke-replay --smoke-fast --replay "$out/replay.actions" \
        --record "$out/native.actions" --frame "$out/native.ppm" \
        --save "$out/native.btp" > "$out/native.json"
    ./build/btech-headless --project "$d/game" --data "Original DOS" \
        --dialogue-data "$d/dialogue-data.bin" --combat-data "$d/combat-data.bin" \
        --world-data "$d/world-data.bin" --save-file "$out/play.btp" \
        --replay "$out/native.actions" --frame "$out/headless.ppm" \
        --save "$out/headless.btp" > "$out/headless.json"
    for suffix in json ppm btp
    do
        cmp "$out/native.$suffix" "$out/headless.$suffix" || exit 1
    done
done
```

**VERIFIED.** The editor smoke test used a planet selection, edited
records, visited the actor on the map, exercised Undo and Redo, round-tripped
the event forms, reopened the project and replayed both routes. The earlier
large-world editor test passed. The ten focused tests also cover bad
coordinates, overlap, occupied sites, partial deployment, blocked landings,
contact events, equal deadlines, a million-minute wait, graph and Lua
agreement, protected areas and corrupt payloads with recalculated checksums.

**Compatibility and limits.** All 544 Python tests passed. All 95 CTest
cases passed on Linux, under Wine and with sanitizers. All 48 frozen CHI
scene checks passed against the pre-M6 port. The batch-entry guard matched
1,287 entries. The historical guard still reports only the pre-existing
`UnBattletech/.git` and `UnBattletech/.git/config` differences. Native
Windows desktop behaviour remains **UNKNOWN**. The new clock and moving cover are authored extensions. The
scripted fight tests persistence and timing. Siege balance, persistent
damage to individual non-party units and full campaign pacing remain open.

## M6 Batch 3

Build the native tools, install Pillow and use a fresh output directory
under `work/`. The trial requires the local DOS installation. Its winter
artwork, projects, screenshots and extracted data must stay private.

```sh
./scripts/build.sh
python3 tools/native_smoke.py --world-paint-only
env PATH="$PWD/local-deps/xvfb/usr/bin:$PATH" \
    xvfb-run -a -s '-screen 0 1600x1050x24 -nolisten tcp' \
    python3 tools/terrain_trial.py --editor --output work/landmark
python3 tools/large_world_demo.py --chi --output work/yard-check
python3 -m unittest discover -s tests -p test_large_worlds.py
python3 tools/chi_fidelity.py check --scenes-only
```

For a player-only run omit Xvfb and `--editor`. Add `--windows` with the
cross-build and isolated Wine prefix. To get before/after pairs, add
`--before /absolute/path/to/old/btp-author-playtest` using the Linux runner
from `f9d0897`. Build that runner separately with CMake if necessary.
The two runners receive the same package and inputs. Open
`work/landmark/index.html` locally. Expand each stop to compare the Tk
viewport with the game. The route report records the inputs, checkpoints
and movement coordinates. The Construction Kit can open `work/landmark/source`.

For a first visit, try finding the infirmary before looking at the frames.
Enter it to travel to the next version of the settlement. To start in winter
append `--load "$d/route/checkpoint-blind.btp"` to the player command.

```sh
d=work/landmark
./build/btech-port --project "$d/game" --data "Original DOS" \
    --dialogue-data "$d/dialogue-data.bin" --combat-data "$d/combat-data.bin" \
    --world-data "$d/world-data.bin"
```

### Reproduced differences

* **Boreal, tile (970,978).** Compare `journey/step-040.ppm` from the
  old and new `large_world_demo.py --chi` runs. The old version filled open
  ground with diagonal shadow 82 and repeated corner 97 on the roof at
  (965,970). The new fixture uses meadow 65, through road 70 on row 978
  and roof centre 182. The original sample project was left intact.
* **Yard approach, half-tile (1916,1922).** From the start move east ten
  steps. In `before/yard-approach.png` the sign at (1920,1918) is absent.
  In `yard-approach.png` its 8 × 8 icon starts at screen (236,56).
  V4 players now consider visible door art in adjacent sectors.
* **Overhead, half-tile (1944,1908).** Compare the two `overhead.png`
  files at step 24. One sample per jigsaw discarded the road. V4 now
  resolves each discovered tile after overlays. Left moves the viewport
  from tile (704,856) to (640,856). Reloading that checkpoint reproduces
  the panned frame. Right restores the original frame.

### Evidence and limits

**VERIFIED.** The three 24 × 24 settlements start at world tiles (952,944),
(120,112) and (504,496). For each, the pond crosses the west boundary
and a jigsaw seam. The road and shed cover a deliberate water patch.
Three attempts east at local half-tile (26,28) stop at (27,28) because
the second foot would enter the shed. The 84-step scenario visits each
infirmary and returns to the first settlement. Linux and Windows under
Wine agree on all 24 captured frames, the final frame, result and save.

**VERIFIED.** Eighteen X11 canvas captures matched 766,080 gameplay pixels
after excluding the two party sprite rectangles and adding the sign from
its definition. 371 overhead colours matched outside the player marker.
The test checks compiled crops, entrance visibility, all four world corners
and two phases of an electric fence in a jigsaw. A separate check compares
the imported editor's TINYLAND raster with the Citadel gameplay reveal
across 36 blocks, or 2,300 pixels outside the player dot. The large-world
editor workflow and the revised two-planet CHI journey also passed.

**VERIFIED within this fixture.** A walker chooses east or north by sampling
two road cross-sections on each rendered frame. It receives no route, map
data or destination marker. After 58 movement inputs the runtime confirmed
the snowbound infirmary. This tests the readability of one unbranched
route. Human recall, a finished winter art set and Windows desktop usability
remain **UNKNOWN**. The three layouts are linked authoring examples.
Batch 4 tests persistent changes to terrain at one location.

**VERIFIED compatibility.** All 95 CTest cases passed on Linux, under Wine
and with sanitizers. All 534 Python tests and 48 frozen CHI scene checks
passed. The batch-entry guard matched 1,287 reference entries. The older
guard still reports the pre-existing `UnBattletech/.git` and
`UnBattletech/.git/config` differences.

## M6 Batch 2

Build normally, then run these checks from the repository root. Choose new
output directories. The Windows check uses the cross-build and test prefix.
The editor smoke test uses a private X display and Pillow.

```sh
python3 tools/large_world_demo.py --output work/world-lab
python3 tools/large_world_demo.py --chi --output work/world-lab-chi
python3 tools/large_world_demo.py --windows --output work/world-lab-windows
xvfb-run -a -s '-screen 0 1440x940x24 -nolisten tcp' \
    python3 tools/editor_large_world_smoke.py --output work/world-lab-editor
python3 -m unittest discover -s tests -p test_large_worlds.py
python3 tools/chi_fidelity.py check --scenes-only
```

**VERIFIED.** The two full planets and detached interior used 512 sectors
and 32,784 discovery cells. The 53-step, 282-tick independent route on Linux
and Windows under Wine produced identical final BTG1 v54 saves. The route
also passed with local CHI art and presentation on Linux. A second process
resumed the named checkpoint at the final sector of the second planet and
reproduced the final save bytes. The tests check an undiscovered coordinate
on the second planet and in the interior before either is visited. Re-entering
the first planet leaves both other discovery ranges intact. A checksum-valid
save with an out-of-range fog bit is refused. Three full planets validate
and adding a further sector is rejected.

**VERIFIED editor workflow.** Two full-size planets were created in Tk.
The test placed and dragged a town, undid the move, made a linked variant,
painted under its overlay and stamped a jigsaw. The compiler returned the
variant's visible tiles and its own entrance position. The game launched
from the unsaved second-planet draft, then the project saved, reopened,
rebuilt from modules and passed the prescribed route. The dedicated refresh
test retains local overlay art, entrance identity and event after a shared
entrance moves. The smoke test uses owned sample art for edit verification.

**VERIFIED compatibility.** Native Linux, Windows under Wine and the address,
undefined behavior and leak sanitizer runs each passed 95 CTest cases.
The Python suite passed 532 tests. The frozen 48 scene checks passed for
Original and Updated, including the editable imports and restore comparisons.
The same two smaller planets on the 0.3.0 and 0.4.0 players produce identical
20,640-byte v3 saves. The historical v49–v51 fixtures also reload and resave
identically. The two reference trees matched all 1,287 entries recorded at
batch entry. The older guard still shows the two pre-existing Git paths
documented below.

### Measurements on this host

Warm filesystem, optimized Linux x86-64 build, seven new validator processes
per package. Times include process startup. Peak RSS is the highest observed.

| Package | 0.3.0 validation and RSS | 0.4.0 validation and RSS |
| --- | --- | --- |
| Beacon demo | 7.7 ms, 21.9 MiB | 2.8 ms, 6.1 MiB |
| Two 512 × 512 planets and an interior | 14.2 ms, 25.6 MiB | 10.0 ms, 12.6 MiB |
| Two 1,024 × 1,024 planets and an interior | Over budget | 29.3 ms, 33.4 MiB |

The full fixture's compiled adventure file is 911,842 bytes. The native
scenario and its checkpoints took about 0.10 seconds. Its route searches
examined up to 84 positions. The existing planner uses a bounded 16 MiB
position index for one full planet at a time. Simple Tk fixture actions took
48–141 ms, with the save and validation handled by the worker in about
201 ms. A repeated open, edit and build verifies this workflow. More varied
terrain, large assets and long obstructed paths will have different costs.

**UNKNOWN.** Visual fidelity of a finished seasonal town, native Windows
desktop usability and performance at the largest valid content mix.
Installers and distributable desktop archives are outside this source batch.

## M6 Batch 1

Run from the repository root. Use a Python environment with Pillow and Tk,
the local DOS 1.03 installation and the build dependencies described in
the [README](../README.md). The final command generates a new private
reference directory. See [CHI style guide](CHI_STYLE_GUIDE.md) for its
contents and provenance.

```sh
./scripts/build.sh
ctest --test-dir build -j 2 --output-on-failure
python3 -m unittest discover -s tests -p 'test_*.py'
./scripts/test-sanitize.sh --core-only
./scripts/build-windows.sh
python3 tools/windows_check.py --ctest -j 2
xvfb-run -a -s '-screen 0 1440x900x24 -nolisten tcp' python3 tools/editor_gameplay_smoke.py
python3 tools/chi_fidelity.py check
```

**VERIFIED on 2027-01-01.** Source build 0.3.0 passed 95 native tests,
528 Python tests and 95 Windows tests under Wine. The Linux sanitizer run
was interrupted after 76 passes. Tests 77–95 passed on resumption with
`ctest --test-dir build/sanitize --output-on-failure -I 77,95 -j 2`.
The affected core and school tests were rechecked after fixture maintenance.
The real Tk editor ran under Xvfb with the Campaign rules page, Undo, Redo,
Save and Play. The Windows desktop GUI and new distribution archives were
outside this run.

**VERIFIED against the pre-M6 port.** All 24 checkpoints in each edition
matched the baseline built from `5348e28`. The 48 built-in and 48 imported
cases include state, frame and save comparisons with restoration. Only
fingerprints and metadata are tracked. Each built-in also matched its
editable import for 75,573 inputs, sampled presentation and all six save
slots. A separate local 36,316-input Updated route reached the ending with
Enhanced selected throughout and resumed 44 distinct held contexts.
The route used the retained local acceptance trace with SHA-256
`eaedfd8b1937a7180838d355cea8fa519487eaf7442d6b3fe77854a690fece46`.
See [editable campaign acceptance](CHI_ACCEPTANCE.md).

**VERIFIED against archived DOS observations.** Rechecked the historical
core, scripts, shops, saves, school, training and animation programs, SDL
dummy-driver smoke checks and M1 through M2kl comparisons individually.
The sprite evidence covers 376 indexed crops, 30 walking checkpoints and
63 NPC updates. Other checks include 183 border cells and 198 animation
frames from 22 files. The replay tools translate old idle counts using
the fractional outdoor clock. Captured expectations and non-idle player
inputs remain intact. This run used archived observations. No new DOSBox
capture or physical XT measurement was made.

**Reference integrity.** The starting snapshot and final check agreed on
all 1,287 entries under the two reference directories. The older guard
manifest already differed at `UnBattletech/.git` and
`UnBattletech/.git/config` before Batch 1. The historical guard still
reports those two paths. Keep its baseline intact when investigating.

## Hospital purchase cash footer — 2026-10-24

**VERIFIED script positioning and targeted native rendering.** HOSPITAL.BLD's
surgery offer moves to `(0,22)` for its balance, then `(0,0)` for the offer
(decoded offsets 4005 and 4021). Medical kits and facility fees use the same
layout. The renderer now separates that anchored footer from flowing text;
inline cash insertions remain inline. The original native-action-10 suffix at
DS:4C18 selects white and prints a period after the green number. Yes/No uses
the original highlighted selection below the question.

Linux player/headless and affected tests build. `later-story-primary`,
`space-menu-six-slots-title` and `mechit-original-visit` pass (5.47 s combined).
The ordinary hospital route compares offer pixels with balances 1 and 58,669:
only the cash regions change. Both kit-offer captures were visually inspected
at `work/hospital-kit-{59327,59331}.png`; the existing route still verifies
purchases and saved continuation at every input. Script state/save encoding
is unchanged. No new DOS screenshot or Windows run is claimed for this fix.

## World painting and shared construction workshops — 2026-10-24

**VERIFIED within the measured Linux GUI/native and Windows/Wine scope.**
Usage: [world painting](WORLD_TERRAIN_EDITING.md) and
[shared workshops](CONSTRUCTION_LIBRARY.md#edit-directly-in-the-shared-library).

- The affected Python run passes **155 tests**, zero failures/errors/skips,
  in 50.83 s. Exact suite patterns/output are retained in
  `work/world-authoring-20261024/python-focused.{json,log}`. Additional final
  checks are listed below; this is not a new full-suite regression claim.
- Native preview tests pass **7/7** and tile transport tests **8/8**. They
  cover bounded/cancelled transport, native tile-grid agreement, towns and
  underlays, TINYLAND glyph pixels/palette and actual edited miniature art.
- Final spatial tests pass **21/21**, 25.43 s, including native depth and
  miniature-art protection/review checks. Linux and Windows builds pass;
  both platforms pass the edited-world native proof and the untouched-world
  comparison: **6,291,456 queries** across three seeds and both invasion
  states, all fifteen town maps/edge render banks, and deep-water checks.
  The separate Windows binary-preview byte comparison remains **UNKNOWN**:
  Wine's sandboxed runtime-lock creation failed and its approval request was
  interrupted. Its zero-byte output is not passing evidence. Private fixture:
  `work/world-edit-model-20261024/`.
- `python3 tools/native_smoke.py --world-paint-only`: **PASS**. Real Linux Tk
  painting covers terrain Brush/Line/Rectangle, explicit jigsaws, fine tiles,
  replacement/erasure, Undo/Redo, cancelled draft strokes, town placement,
  relative-to-exact conversion, flipped-line cancellation, neighbour-aware
  pixel editing, Save/reopen and reachable tools at 1024 × 740. Evidence:
  `work/world-paint-gui.json` and `work/world-paint-*.png`.
- `python3 tools/native_smoke.py --map-construction-only`: **PASS**, including
  authored-world jigsaw replacement over fine paint, navigation overview and
  right-click neighbour context, plus the existing construction, draft and
  SDL/headless save journey. Native CHI and independent worlds retain their
  separate representations.
- **24 construction tests pass**. `python3 tools/construction_workshop_smoke.py`
  passes real drawing of three-story courtyards, zero-story walls and roads,
  pixel edits, scoped Save/Play, canvas reopening, pattern recapture, variants,
  cancel/discard/recovery, animated tiles and original-atlas export. The open
  game remains unchanged. Screenshots: `work/construction-workshop-proof/`.
- `python3 tools/native_smoke.py --library-editor-only`: **PASS** after fixing
  a pre-existing missing resource context in Unit Library sprite previews.
  Covers original silhouettes, infantry, property/sprite edits, imports,
  Undo/Redo, project export, actual launcher/F5 continuation, both original
  edition logo flows and launch from another directory.
- Preservation passes: **1,287 reference entries** retain content/mode/mtime;
  three owner-modified demo files retain their hashes; twenty normal saves
  retain bytes/mtimes; four recovered-progress payload copies remain intact.
  Report: `work/world-authoring-20261024/preservation.json`.

Original-derived imports and screenshots remain local and ignored. Native
Windows Tk interaction remains **UNKNOWN**. These source changes are available
through `./BtechPort`; the preceding packaged-delivery record describes older
packages, which have not been regenerated for this feature pass.

## Post-audit packaged delivery — 2026-10-24

**VERIFIED within the Linux/Wine scope.** [Full results and commands](DELIVERY_REFRESH_20261024.md).

- Six affected Python tests pass. Both platforms' five native delivery targets
  build sequentially with two jobs; production gameplay/save code is unchanged.
- Final packages identify source `fa7740e`; packaged modules match reviewed
  source bytes. Linux/Windows directories and archives pass provenance and all
  inventoried file hashes (2,444/1,234 files including manifests).
- Four Linux bundled-runtime checks pass: runtime/independent CLI, fresh CHI
  import/reconstruction, real editor import/edit/Save/Play, and launcher/editor
  Saved games with native Continue, recovery, old revisions and moved roots.
- Actual shipped Windows validators and twelve save state/byte round trips
  match Linux under Wine; twelve cross-edition loads reject. Edited/reconstructed
  fingerprints and both five-input SDL intro replays also match.
- Both references, three owner edits, twenty normal saves and recovered source/
  progress remain unchanged. Native Windows Tk remains UNKNOWN.

Private evidence: `work/delivery-refresh-20261024/`, especially
`linux-proof-final/evidence.json`, `windows-proof-final/evidence.json`,
`packages.json` and `preservation-after.json`. Earlier failed harness/sandbox
runs remain recorded; the final runs use new evidence directories.

## Independent Astra audit and fixes — 2026-10-24

**VERIFIED for the bounded review in [CHI_ASTRA_AUDIT.md](CHI_ASTRA_AUDIT.md).**

- **78 affected Python tests pass**, zero skips/failures (42.84 s), covering
  catalogue/recovery/runtime, import/setup/recipe, endgame migration, evidence
  guards, distribution and bridge integration. Exact suite patterns and output
  are in `work/audit-astra-20261024/python-focused.{json,log}`. This is an
  affected-suite run, not a new full Python/native regression claim.
- Fresh bridge evidence passes four journeys and **58 held saves per platform**.
  All **174 Linux/Windows save/frame/next-state artifacts** match; remaining
  journey inputs now use decoded saves. Missing/changed/stale artifacts and
  faults/unresolved observations have explicit rejection cases.
- Real Linux launcher/editor saved-game journeys pass with Linux and
  Windows/Wine players, including moving the working project and continuing
  its retained save, browsing while the editor draft is invalid, and clearing
  stale rows after failed discovery. Reports are
  `work/saved-games-gui{,-windows}.json`; earlier reports are retained under
  `work/audit-astra-20261024/prior-gui/`.
- Recipe tests reproduce edited original BLD/native dialogue leakage, prove
  exclusion through local baseline references, and rebuild identical runtime
  content. Import/reconstruction/endgame output tests reject both immutable
  reference roots even when a different DOS source is selected. No actual
  reference directory is used as a mutation target in these tests.
- Independent checks of existing Enhanced full-route artifacts verify hashes,
  eight complete continuations, platform equality and measured coverage. Both
  older C4.5 ending traces were also remeasured. A real 4,418-input Enhanced
  prefix verifies alternate-source reads; the full campaign was not regenerated.
- The affected native bridge test executable was rebuilt sequentially on both
  platforms with two jobs. Use `env PATH=/usr/bin:/bin cmake --build ...` to
  avoid this host's incompatible Conda linker. Production game rules, native
  save encoding and native player binaries were unchanged.
- Both references retain all **1,287 content/mode/mtime entries**. The three
  pending demo edits retain their hashes, twenty normal saves retain bytes and
  mtimes, and the recovered source/progress payloads remain unchanged.

```sh
python3 -m unittest discover -s tests -p 'test_chi_evidence_guards.py' -v
python3 -m unittest discover -s tests -p 'test_save_catalogue.py' -v
python3 -m unittest discover -s tests -p 'test_chi_recipe.py' -v
python3 tools/native_smoke.py --saved-games-only
python3 tools/native_smoke.py --saved-games-only --windows
python3 tools/chi_bridge_evidence.py --output work/new-audit-bridge
python3 tools/chi_bridge_evidence.py --output work/new-audit-bridge --windows
```

The bridge command uses the retained private imported pair by default; use
`--source PATH` for another pair. Fresh reports are under
`work/audit-astra-20261024/bridge/`; read-only campaign checks are recorded in
`campaign-evidence-audit.json`. Native Windows Python/Tk remains UNKNOWN;
the subsequent package refresh is recorded above.

## Save management and Enhanced-only campaign — 2026-10-24

**VERIFIED within the declared Linux/Wine scope.**
[Save-management usage](EDITOR_SAVE_GAMES.md),
[Enhanced evidence and limits](CHI_ENHANCED_ACCEPTANCE.md).

- Full Python suite: 473 passing tests (140.320 s). Twelve focused saved-game
  tests pass after the final concurrent-publication and exact-project lookup
  additions. They cover all six slots, both normal editions, older projects,
  draft identity, invalid/foreign saves, occupied recovery, failed copies and
  concurrent revision retention.
- Real Linux launcher/editor journeys pass with Linux and Windows/Wine players:
  native Continue/F5/quit, backups, occupied-slot rejection, vacant recovery,
  old-project Continue and visible controls at the tested window sizes.
- Seven affected native save/project/training/invasion cases pass on Linux
  (7.26 s) and Windows/Wine (29.33 s). Both affected native tools build with
  two jobs and no warnings. Core production combat rules are unchanged.
- Fresh Enhanced-only ending: 36,316 built-in/imported comparisons, Enhanced
  asserted after every input and 44 decoded contexts on each platform. Eight
  fresh-process saved continuations reach the identical final state/save.
  Linux/Windows ending save, frame, canonical JSON and BLD trace, plus all eight
  held saves, are byte-identical.
- Observed BLD coverage: 17/26 programs, 826/1,816 instructions, 152/578 branch
  destinations, zero faults. This is a declared successful route with normal
  computer control, bounded ordinary input planning and authorized credits;
  it does not prove every random battle or DOS branch.

```sh
python3 -m unittest discover -s tests -p 'test_save_catalogue.py' -v
python3 tools/native_smoke.py --saved-games-only
python3 tools/native_smoke.py --saved-games-only --windows
python3 tools/chi_enhanced_acceptance.py --output work/new-enhanced-proof
python3 tools/chi_enhanced_acceptance.py --output work/new-enhanced-proof --windows
```

Private reports: `work/saved-games-gui{,-windows}.json`, screenshots with the
same prefixes, `work/chi-enhanced-verified-20261024/` and build/regression logs
in `work/chi-enhanced-route-20261024/`. Native Windows Tk and refreshed delivery
archives remain separate next tasks; the later Astra audit is recorded above.

## Save retention, recovery and original death popup — 2026-10-24

**VERIFIED for the declared checks.** See [save recovery](EDITOR_SAVE_GAMES.md)
and [original popup evidence and limits](GAME_OVER_PRESENTATION.md).

- The full Python suite passes 462 tests (132.123 s); all three focused native
  dialogue migration cases pass after adding the copy-updater case.
- 95/95 Linux native tests pass (49.62 s) and 95/95 Windows/Wine native tests
  pass (352.75 s). Five focused native checks pass on each platform after the
  final text-range bounds adjustment. Builds use two jobs and have no warnings.
- Jason/Rex death popup interiors match two original-derived RGB hash cases.
  Native held saves preserve both acknowledgement phases; Yes resets the game,
  No exits. Actual SDL window checks pass on Linux and Windows/Wine.
- Fresh v25 imports reach both declared endings; Updated selects Legacy in
  Settings. Enhanced-only completion was not yet verified in that increment;
  the separate follow-up above now supplies that evidence.
- Save-retention checks cover repeated editor Play, project-specific filenames,
  vacant-slot recovery, invalid checksums, wrong revisions and preserving
  occupied slots. The actual recovered save keeps its complete progress payload
  at tick 85,092 and 33,300 C-bills after the presentation-only update.

```sh
python3 -m unittest discover -s tests -p 'test_play_save_recovery.py' -v
python3 -m unittest discover -s tests -p 'test_native_dialogue_migration.py' -v
ctest --test-dir build --output-on-failure -R game-over-original-popup
python3 tools/native_smoke.py --game-over-only
python3 tools/native_smoke.py --game-over-only --windows
```

Private logs: `work/jason-death/`; GUI report: `work/game-over-gui.json`;
fresh-route evidence: `work/jason-death/fresh-endings/evidence.json`.
The earlier C5 archives below predate these later fixes.

## Combined CHI campaign and delivery acceptance — 2026-10-24

**C4.5 passes; C5 implementation is verified for Linux/Wine.** Native Windows
Tk remains unverified; the later Astra audit is recorded above.
[Full matrix and measured coverage](CHI_ACCEPTANCE.md).

- 456 Python tests pass (133.211 s). The focused six recipe tests also pass after
  final original-reference validation changes (11.240 s).
- 94/94 Linux native tests pass (48.25 s), then 94/94 Windows/Wine native tests
  pass (345.31 s). UTF-8 argv and wide file operations fix real Unicode failures.
- Fresh aggregate acceptance passes on Linux and Wine: 365,690 default parity
  ticks plus 75,556 Updated complete-route ticks; actual ending assertions for
  both editions, 52 BLD round trips and twelve isolated native slots.
- Updated's complete route explicitly chooses Legacy in Settings. The previous
  Original input stream did not complete default Enhanced training; older broad
  completion wording is corrected. Enhanced-focused mission/party checks remain.
- Both ending traces execute 17 programs, 872 instructions and 181 branch
  destinations out of 26/1,816/578. Native handler internals are UNKNOWN.
- Fresh service/mission/spatial/bridge cases pass. Same-project complete saves,
  frames, JSON states and BLD traces match across Linux/Wine. Bridge evidence
  compares every one of 58 held saves, frames and next-state artifacts.
- Linux GUI Retry, Unicode import, unsaved recipe export/reconstruct, occupied
  output preservation, both profile Play defaults, Save/reopen/source navigation
  and cancellation pass. The window-enumeration race fix is confined to tooling.
- Actual Linux (2,422 files) and Windows (1,212 files) archives pass the payload
  and inventory guard. Packaged Linux desktop/CLI, fresh both-profile import,
  moved Unicode projects, twelve saves, edited quest reconstruction and clean
  Last Beacon reconstruction all pass outside the checkout.

```sh
python3 tools/chi_acceptance.py --output work/chi-import/acceptance-new
python3 tools/chi_acceptance.py --output work/chi-import/acceptance-new --windows
python3 tools/native_smoke.py --editor-chi-import-only
python3 tools/native_smoke.py --delivery-only "work/chi-import/c5-work/Construction Kit Linux é 漢字"
python3 tools/asset_provenance.py check-staged
```

Evidence: `work/chi-import/c45-verified/`; logs and actual packages:
`work/chi-import/c5-work/`. `--windows-details` resumes the remaining service/map
checks from successful baseline/mission/bridge reports. The initial harness
assumed a mechanism helper retained a save it deliberately deletes; the affected
service/map checks were rerun with explicit retained-artifact reporting.
References (1,287 content/mode/mtime entries), three owner files and twenty normal
saves passed preservation checks. No original-derived observations are committed.

Earlier sections below describe their historical increment, not today's gate.

## Mixed CHI quest continuations — 2026-10-24

**C4.4b/C4.4c implemented.** See [quest authoring](CHI_QUEST_AUTHORING.md) and
the [continuation contract](CHI_EVENT_BRIDGE_DESIGN.md). The optional bridge
preserves native startup and only borrows explicitly verified ComStar adapters.

- **443 Python tests pass** (117.466 s), including nine bridge authoring/runtime
  cases. Tests cover shared GUI/CLI edits, transactional rollback, scopes and
  protection, schema/source builds, graph edges, stale saves and observations.
  All 70 focused CHI cases then pass (64.124 s) after importer metadata and
  native-default helper updates; six coverage cases (2.692 s) and the GUI
  journey pass after the final adapter-outcome display refinement.
- **94 Linux native tests pass** (48.06 s); all **94 Windows native tests pass**
  under isolated Wine (342.37 s). Linux/Windows builds use two jobs;
  no compiler warnings. New continuations are exercised separately using private
  imported fixtures, never by committing original payloads as test data.
- Both editions pass real doorway → dialogue → native purchase → dialogue →
  sound → film → authored battle → one-time reward → native exploration.
  Victory, retreat, defeat, cancellation, zero funds and repeat visits pass.
- Both editions pass native BLD → event → native bank → event → original BLD
  menu, four held frames, rejected depth/cycles, a recoverable tight-loop fault,
  explicit failure/cancel labels and a native fault after a committed reward.
- **58 held checkpoints on each platform** compare loaded/unloaded renders and
  the next ordinary input. Linux and Wine produce identical bytes for all
  **58 saves, 58 frames and 58 canonical continuation states**. This includes
  partially typed bank amounts, receipts, sound, film, battle and return states.
- An enabled but unused bridge preserves **206,738 native gameplay/RNG ticks**
  and rendered checkpoints across both editions' bank, training/invasion and
  service fixtures on Linux and Wine; all six final held route saves are
  byte-identical across platforms. Only fixed added bridge/event metadata is included
  in the baseline state before comparing; gameplay differences are not ignored.
- The real Linux GUI journey passes quest/native map separation, typed events,
  graph/BLD calls, doorway and adapter forms, pending Save, Undo/Redo, recovery,
  invalid-input navigation, Save/reopen and Play without external DOS paths.
  Its screenshot is inspected. Native Windows Python/Tk remains UNKNOWN.

```sh
python3 -m unittest discover -s tests -p 'test_chi_bridge.py' -v
python3 tools/chi_bridge_evidence.py --source work/chi-import/first-pair \
  --output work/new-bridge-evidence
python3 tools/chi_bridge_evidence.py --output work/new-bridge-evidence --windows
python3 tools/chi_bridge_evidence.py --source work/chi-import/first-pair \
  --output work/new-bridge-defaults --defaults
python3 tools/chi_bridge_evidence.py --source work/chi-import/first-pair \
  --output work/new-bridge-defaults --defaults --windows
python3 tools/native_smoke.py --editor-chi-bridge-only
```

Retained evidence: `work/chi-import/c44-final/{linux,windows}-evidence.json`,
`work/chi-import/c44-defaults/{linux,windows}-defaults.json`, `work/chi-import/c44-*` logs,
`work/chi-bridge-gui.json` and `work/chi-quest-editor.png`. These checks do not
claim every original campaign branch or new DOS screen comparisons. C4.5 still
owns the aggregate campaign gate; C5 owns final distribution/setup acceptance.
The completion ledger `work/chi-import/c44-completion.json` records evidence
hashes. Final preservation verifies 1,287 reference content/mode/mtime entries,
all three pending owner files and all twenty normal saves (bytes/mtime).

## Native import usability and script observation — 2026-10-24

**PASS for the first C4.4 increment on Linux and Windows/Wine.** This delivers native BLD
observations and fixes reported map navigation/startup issues. It does not
complete the mixed-interpreter bridge or added-quest example. See
[coverage usage](CHI_NATIVE_COVERAGE.md) and [remaining work](CHI_EVENT_BRIDGE_DESIGN.md).

- **433 Python tests pass** (101.089 s), including five native coverage cases
  and the native-startup command regression. All six coverage cases pass after
  final fault-boundary handling and the additional unresolved-branch case
  (2.600 s); the latter was added after the full suite run.
- **94 Linux native tests pass** (48.31 s). All twelve affected script/content/
  project/save checks pass after final fault instrumentation (11.20 s). Linux
  and Windows builds are sequential, use two compile jobs and have no warnings.
  All **94 Windows native tests pass** under isolated Wine (342.37 s).
- The bank, ordinary-service and complete fresh-campaign fixtures pass
  **269,500 traced gameplay ticks** across both editions. Traced and untraced
  Linux runs have identical canonical state, exact saved bytes and final frames.
  All six Windows replays match Linux state, save bytes, frames and BLD trace
  bytes exactly, covering the same 269,500 ticks on each platform.
  Reports cover all 26 programs, retain unvisited branches and report no faults
  on those routes. They do not claim every instruction/branch was visited.
- Saving at the bank's amount-entry prompt and resuming preserves the exact
  final save. Prefix plus continued trace equals the full execution trace;
  the resumed header explicitly identifies a continuation. Old imports resolve
  source locations without mutation. Wrong content revisions, invalid headers
  and mismatching source labels are rejected. A branch outside declared source
  destinations remains visible as unresolved evidence, with its original choice
  and offsets, rather than disappearing from the report.
- The Linux GUI import journey verifies actual SDL Play starts on the
  Infocom/Westwood logo using a saved state, records a native trace, displays
  coverage and opens an observed ComStar instruction in its source tab.
  Save/reopen, Undo/Redo, Stop and import cancellation also pass.
- The Linux map GUI journey reproduces an old import without `chi_spatial`,
  opens maps from the newly visible project-tree entry and verifies one Undoable
  enable step. Painting, all 15 maps/four banks, moved-town preview, jigsaws,
  sprite editing and Save/reopen pass. Actual SDL **Play here** saves directly
  in local exploration at the requested half-tile coordinates `(69, 25)`.
- The user's existing C2 `first-pair` projects still match the built-in editions
  over **270,302 gameplay/RNG comparison ticks**, including rendered checkpoints
  for ordinary services, alternate services and the complete fresh-campaign
  route, plus twelve isolated slots. These tests did not reproduce the reported
  BLD appearance differences. They compare port/import behavior, not fresh DOS
  screenshots of every building screen.
- Both reference trees retain **1,287 content/mode/mtime entries**. Three pending
  owner files retain their hashes; twenty normal saves retain bytes and mtimes.
  Existing registered imports are not upgraded. No generated campaigns, original
  text/assets, traces or saved evidence are included in the commits.

Private evidence: `work/chi-import/c44-{python-regression,native-linux,
native-final-focused,native-windows,coverage-final,preflight-visual}.log`,
`work/chi-import/c44-trace-evidence/evidence.json` and per-profile coverage,
`work/chi-import/c44-trace-evidence/windows-evidence.json`,
`work/chi-import/c44-preservation.json`, `work/chi-import/c44-reference-guard.log`,
`work/chi-import-gui.json`, `work/chi-spatial-gui.json`,
`work/chi-import-play-logo.png` and `work/chi-script-coverage.png`.

```sh
python3 -m unittest discover -s tests -p test_chi_coverage.py
python3 -m unittest discover -s tests -p test_chi_import.py
python3 tools/native_smoke.py --editor-chi-import-only
python3 tools/native_smoke.py --editor-chi-spatial-only
```

For retained headless observations, use `--bld-trace FILE` with each replay and
the imported project, then run `tools/chi_coverage.py` on that exact project
revision. Compare a second replay without tracing using `--save` and `--frame`.
The fixture names used above are `reference-bank.actions`,
`ordinary-services.actions` and `ordinary-fresh-campaign.actions` under
`tests/fixtures/`. The appearance comparison also uses
`ordinary-alternate-services.actions`.

**Limits:** a recorded instruction is execution evidence, not proof of correct
behavior. Native C-handler branches remain unknown; enter/return records expose
only the BLD boundary. Relocated return boundaries without an exact source node
are retained explicitly. Native Windows Python/Tk remains UNKNOWN. C4.4's mixed
saved continuations and added quest, C4.5's aggregate gate and C5 remain open.

## Native mission authoring — 2026-10-24

**PASS for C4.3's declared scope on Linux and Windows/Wine.**
See [mission usage](CHI_MISSION_AUTHORING.md),
[campaign coverage](CHI_CAMPAIGN_COVERAGE.md) and
[contract](CHI_IMPORT_CONTRACT.md#c43-native-mission-content-extension).
C4.4–C4.5 and C5 remain open.

- **427 Python tests pass** (104.696 s), including nine new mission contract
  cases. After final catalogue additions, all nine pass again (10.710 s).
- **94 Linux native tests pass** (49.53 s); all 33 affected native cases pass
  again after the final arena/infantry/cache settings (28.96 s). Builds are
  sequential, use two compile jobs and finish without compiler warnings.
  All **94 Windows native tests pass** under isolated Wine (356.16 s).
- The synthetic `chi-native-mission-contract` CTest needs no original assets.
  It checks settings/control/count/formation/outcome consumption, role resolution,
  text references, reward amounts and malformed/combined parameter rejection.
- Default imports preserve all **52 encrypted BLD files byte-for-byte** and
  pass **365,690 gameplay/RNG comparison ticks per platform** against C4.2
  projects: in each profile, 3,088 funded-class, 414 bank, 44,192 training-combat,
  58,763 service, 815 alternate-service and 75,573 fresh-campaign-through-ending
  ticks. Comparisons use the established source-address/text normalization;
  arbitrary gameplay/RNG differences are not normalized away.
- The unchanged C2 built-in comparison passes **108,156 ticks**, intro/presentation
  checks and twelve isolated project save slots on both platforms.
- Seven edited scenarios in both editions pass **1,728 ticks and 70 exact held
  save/reload/render checkpoints per platform**. They test changed initial
  funds/cap/stats; training force/roster/control/retreat-pass/return text and BLD
  resume; earlier ruin switch with four Jenners and physical escape; four quiz
  rounds; arena rental/fixed fields/spectator/one guard/escape; cache entry,
  terminal, moved secret overlay and final prerequisites/ending; encounter
  refusal and larger rewards through subsequent weapon/victory pages without
  duplicate payment. All **26 final Linux/Windows save pairs are byte-identical**.
- The real Linux mission GUI journey passes typed values/roles, Undo/Redo,
  invalid-draft rollback/recovery and exact error navigation, filtering,
  pending-field Save/reopen and native Play with external DOS paths absent.
  At 1000×730, value controls remain visible with a usable table and horizontal
  scroll. Existing BLD and service GUI journeys pass too.
- Both reference trees retain all **1,287 content/mode/mtime entries**. The
  three pending owner files retain their exact hashes, and all twenty observed
  normal saves retain their bytes/mtimes. No private assets or generated
  campaigns are staged; the provenance check passes for nine tracked examples.

The edited scenarios explicitly use **declared checkpoints**: doorway placement
suppresses unrelated random encounters, the training BLD selects a chosen mission
through an actual confirmation, arena alarm starts at the spectator-hit boundary,
encounter rewards start at a victorious outcome boundary, and cache overlay/
final-door checks set their local prerequisite boundary. Their subsequent native
flow, saves and script returns are real. These are focused mechanism tests,
separate from the unchanged 75,573-tick complete fresh-game input route.

Save validation now follows configured quiz rounds, mission forces, ending
requirements and cash bounds throughout loot pages. New-game allowance aliases
and pending-payment state are initialized consistently. The suspended NPC check
uses the configured Citadel origin/ruin threshold. Defaults preserve the existing
state layout and rules. The tests exposed these cases; unrelated save
constraints and native continuations retain their existing behavior.

Private evidence: `work/chi-import/c43-evidence-final/evidence.json`,
`c43-evidence-final/windows-evidence.json`, `c43-python-regression.log`,
`c43-python-missions-final.log`, `c43-native-regression.log`,
`c43-native-final-focused.log`, `c43-parity-linux.log`, `c43-preservation.json`,
`work/chi-missions-gui.json` and `work/chi-mission-editor.png`.
Full Windows regression/parity results are retained as `c43-native-windows.log` and
`c43-parity-windows.log`.

```sh
python3 tools/chi_mission_evidence.py \
  --output work/chi-import/NEW-MISSION-EVIDENCE \
  --previous work/chi-import/c42-evidence-final5/base
python3 tools/chi_mission_evidence.py --windows \
  --output work/chi-import/NEW-MISSION-EVIDENCE
python3 -m unittest discover -s tests -p test_chi_missions.py
python3 tools/native_smoke.py --editor-chi-missions-only
```

The previous directory must contain retained C4.2 `original`/`updated` projects.
Use a new output directory; the evidence generator never overwrites one. The
`--edited-only` option skips repeated baseline routes while debugging changed
examples. The Windows replay uses an isolated Wine prefix and different output
save names, then compares every final held save against Linux. Normal game saves
and the user's Wine prefix are not used.

**Limits:** these are port-to-import comparisons and bounded edited-content
proofs, not fresh DOS verification of every combination/branch. Native Windows
Python/Tk remains UNKNOWN. Native menu sizes, slot capacities, map/tile semantics
and generic combat algorithms remain engine contracts. The complete aggregate
campaign gate and new-event bridge are still C4.5/C4.4.

## Native service authoring — 2026-10-24

**PASS for C4.2's declared scope.** See [usage](CHI_SERVICE_AUTHORING.md),
[contract](CHI_IMPORT_CONTRACT.md#c42-native-service-content-extension) and
[progress](CHI_IMPORT_PROGRESS.md#c42--native-service-content-and-context-registry).
C4.3–C4.5 and C5 remain open.

- **418 Python tests pass** (87.619 s), including eight new service cases.
  **93 Linux native tests pass** (47.19 s). The full **93 Windows native tests**
  pass under isolated Wine (338.86 s); ten focused service/compiler/theft/save/
  market/class/movement cases pass (34.97 s) after the final world-market caller
  and bounds adjustments. Sequential two-job builds have no warnings. Tests run
  against finished executables; a prior Python run that overlapped a relink is
  superseded by the final clean run.
- The independent `chi-native-service-contract` CTest needs no original assets.
  It checks strict parameters, defaults, bounded text references, partial repair
  costs, recruit limits/ranks and rejected malformed/range inputs.
  Private Python tests compare the 47-entry registry against every decoded F5
  pair: all 76 match. They verify schemas, exact compiled bytes, linked text/
  money operands, named actions, scoped command receipts, source conversion/
  build, protection lookup, invalid-edit rollback, broker IDs and old-project
  enable/Undo with custom dialogue preserved.
- All 26 programs in both fresh profiles compile to their original encrypted
  files: **52 byte-identical BLDs**. Five replay fixtures per edition match the
  retained C4.1 imports for **214,544 gameplay/RNG ticks per platform**. Expected
  text spans and byte addresses use the C4.1 normalizer; other encoded state
  and RNG must match. The built-in comparison passes again for **108,156 ticks**,
  presentation checkpoints, original intros and twelve isolated slots on each
  platform. These compare the built-in port, rather than new DOS executions.
- Actual building-entry fixtures prove an armour price change with recipient
  selection and reload before assignment; hospital price/cooldown changes with
  reload before and after acknowledgement; and a configured prison timer,
  first-attempt theft, changed reward and script return. A timer-85 prison save
  reloads under its configured 100-tick limit. Controlled fixtures explicitly
  suppress random encounters through native state; they do not claim a new
  complete route from the opening. Edited class routes cover **6,176 ticks**.
  Separate mechanics assertions exercise partial repairs, healing once-only
  effects, recruitment, broker stock and the later-world market caller.
  All **18 final Linux/Windows held-save pairs are byte-identical**.
- The real Linux service GUI journey passes cost/stock editing, action browsing,
  Undo/Redo, invalid draft rollback/recovery, parameter problem navigation,
  Save of pending fields, reopen and Play without external DOS paths. The
  existing BLD GUI journey passes again. Native Windows Python/Tk remains UNKNOWN.
- Reference guard retains **1,287 unchanged content/mode/mtime entries**. Three
  pending owner files and twenty normal saves retain their recorded values.
  Original-derived sources/evidence remain private; staging provenance checks
  continue to cover the nine tracked project manifests.

Retained evidence is under `work/chi-import/c42-evidence-final5/`:
`evidence.json`, `windows-evidence.json`, `paired-saves.json` and `parity.json`.
Build/regression logs use `work/chi-import/c42-*`. Full Windows CTest output is
copied before the focused follow-up replaces CTest's temporary log. GUI report:
`work/chi-services-gui.json`; capture: `work/chi-service-editor.png`.

Reproduce using a new destination and an unedited prior C4.1 pair:

```sh
python3 tools/chi_service_evidence.py \
  --output work/chi-import/my-c42-evidence \
  --previous work/chi-import/c41-evidence-final/base
python3 -m unittest discover -s tests -p test_chi_services.py
python3 tools/native_smoke.py --editor-chi-services-only
python3 tools/native_smoke.py --editor-chi-bld-only
ctest --test-dir build --output-on-failure
python3 tools/windows_check.py --ctest
```

The evidence report lists native executables and arguments for all 22 proof
commands. For Windows use `python3 tools/windows_check.py` with the corresponding
`build-windows/*.exe` and a different held-save filename. The service helper's
modes are `--mechanics PROJECT UNUSED_PATH`, `--route PROJECT ACTIONS SAVE`,
`--purchase PROJECT SAVE`, `--healing PROJECT SAVE`, `--prison PROJECT SAVE`.
`--mechanics` performs controlled assertions without creating a save. The C2
parity helper/arguments remain unchanged except for the new base-project paths;
do not run Linux and Windows parity helpers concurrently.

Verification is bounded to the stated fixtures. New service combinations retain
their native preconditions, dynamic text still needs layout review, and complete
campaign/branch acceptance remains C4.5/C5. Mission and new-event authoring are
not claimed by this gate. Strict save identity requires retaining old project
revisions when enabling/changing services.

## Labelled BLD authoring — 2026-10-24

**PASS for C4.1's declared scope.** See [usage](BLD_AUTHORING.md),
[contract](CHI_IMPORT_CONTRACT.md#c41-labelled-bld-source-extension) and
[progress](CHI_IMPORT_PROGRESS.md#c41--labelled-bld-sources-and-compiler).
C4.2–C4.5 and C5 remain open.

- Sequential Linux/Windows builds pass with two jobs and no warnings.
  **410 Python tests pass** (83.194 s), including ten BLD cases. A final focused
  ten-case run passes in 8.493 s. **92 Linux native tests pass** (49.36 s);
  **all 92 Windows native tests pass under isolated Wine** (336.78 s).
- The independent `chi-script-compiler` CTest uses synthetic programs, without
  original assets. It checks preserved data, labels/menus, byte arithmetic,
  colour spans, bounded execution and rejected malformed/context-invalid source.
  Private imports prove all 26 original programs compile to their exact original
  encrypted files in both profiles: 52 byte-identical results.
- Lengthened dialogue and inserted instructions after native class/training
  calls pass five replay fixtures in each edition: 3,088 funded-class ticks,
  414 bank ticks, 44,192 training-combat ticks, 58,763 service ticks and 815
  alternate-service ticks. This totals **214,544 gameplay/RNG ticks per platform**.
  Only expected text spans and byte addresses are normalized; native choices,
  remaining encoded script/gameplay state and RNG must match. Held saves cover
  classes, banking, menus, checkpoints and training after the Citadel is ruined.
- A real armour-shop entrance runs a private edited preamble whose dialogue,
  condition, jump, menu choice and native action all affect success. Waiting
  text/menu saves reload on both platforms; other content revisions reject them.
  All **eleven** final Linux/Windows held-save pairs match byte-for-byte.
- The unedited comparison passes again for both source-enabled profiles on
  Linux and Wine: **108,156 ticks**, rendered checkpoints, encoded state/RNG,
  original presentation and twelve isolated slots. This uses the built-in port
  as the gameplay oracle, not a fresh DOS audit of every campaign branch.
- The real Linux GUI journey passes typed edits, Undo/Redo, invalid-operand and
  invalid-menu rollback/recovery, source-label problem navigation, Save/reopen
  and Play without external original-resource paths. Report:
  `work/chi-bld-gui.json`; capture: `work/chi-bld-editor.png`. Native Windows
  Python/Tk interaction remains UNKNOWN.
- Reference guard passes 1,287 unchanged content/mode/mtime entries. Three
  pending owner files and twenty normal saves retain their recorded values.
  Extracted source and all retained evidence remain ignored private content.

The retained set is `work/chi-import/c41-evidence-final/`: `evidence.json`,
`linux-final.json`, `windows-final.json`, `cross-platform-held-saves.json` and
`parity-final.json`. Regression/build logs use `work/chi-import/c41-*`; the
Windows native log is copied from CTest's complete `LastTest.log`.

Reproduce after the normal build/cache preparation, choosing a new directory:

```sh
python3 tools/chi_bld_evidence.py --output work/chi-import/my-c41-evidence
./build/btp-chi-bld-tests --roundtrip work/chi-import/my-c41-evidence/base/original
./build/btp-chi-bld-tests --roundtrip work/chi-import/my-c41-evidence/base/updated
./build/btp-chi-bld-tests --compare \
  work/chi-import/my-c41-evidence/base/original \
  work/chi-import/my-c41-evidence/relocated-original \
  tests/fixtures/ordinary-services.actions work/chi-import/services-held.btp
./build/btp-chi-bld-tests --story \
  work/chi-import/my-c41-evidence/story work/chi-import/story-held.btp
python3 -m unittest discover -s tests -p test_chi_bld.py
python3 tools/native_smoke.py --editor-chi-bld-only
ctest --test-dir build --output-on-failure
python3 tools/windows_check.py --ctest
```

For the Windows private proofs, replace `./build/btp-chi-bld-tests` with
`python3 tools/windows_check.py build-windows/btp-chi-bld-tests.exe` and use a
different held-save filename. Run all five fixtures in each profile, as recorded
above. The unchanged parity helper/arguments remain those of C2, pointing to
the new base projects; do not run Linux/Wine parity helpers concurrently.

Source contexts, byte/text/JSON budgets and native service preconditions remain
bounded. Original instruction ranges are preserved; deletion, general calls,
recursion, arbitrary authored-event continuations and automatic text reflow are
unsupported. Full campaign coverage and service/mission authoring remain future
gates. Enabling sources changes strict imported-save identity.

## CHI spatial and presentation authoring — 2026-10-23

**PASS for C3's declared scope.** See [usage](CHI_IMPORT.md),
[format contracts](CHI_IMPORT_CONTRACT.md#c3-spatial-and-presentation-extension)
and [progress](CHI_IMPORT_PROGRESS.md). C4/C5 remain open.

- Linux and Windows builds pass, sequentially with at most two compiler jobs.
  **400 Python tests pass** (69.886 s), including 17 private-data C3 cases.
  **91 Linux native tests pass** (50.37 s), and **all 91 Windows native tests
  pass under isolated Wine** (334.22 s). No native Windows Python/Tk claim.
- The private `btp-chi-spatial-tests` helper compares every structure, header and
  rule cell of all 15 maps, all four native art banks at centre/edge checkpoints,
  invasion graphics switches and generator state/tables. It compares all
  1,048,576 terrain cells at seeds `0x020304`, `1`, `0xabcdef`, before/after
  invasion, for both imports on Linux and Wine. Deep-water crossings are
  separately sampled on a 16-half-step grid; this is not every possible step.
  These compare to the built-in port path, not new DOS runs at every seed.
- Both unedited profiles still pass the C2 helper: **108,156 gameplay ticks**,
  encoded state/RNG/script positions, rendered checkpoints, intro screens,
  held-script reload and twelve isolated slots. Normal and foreign project saves
  remain rejected. Linux evidence is `c3-parity-final-linux.log`; Wine output is
  retained in `c3-windows-evidence.json` under `work/chi-import/`.
- `tools/chi_spatial_evidence.py` retains 15 separate edits with validated
  Undo/Redo and Save/reopen: blocked tile, moved door, NPC route, town/Citadel/
  starport movement, broker entrance, custom jigsaw using >256 tile definitions,
  sprite, startup film, title, portrait, font, speaker program/speed and animated
  force field. Native proofs pass on both platforms. Moving the Citadel retains
  all 44,192 local gameplay/RNG ticks in the training fixture. Edited startup
  film save/reload passes during that real route; Linux/Windows save bytes match
  (`726a16253416c6fda28de134542aeadae99ddc1ada8bddbde525f89bcc89a4f1`).
- Shared model checks include exact projection/schema round trips, bad-edit
  rollback, bounded native world grids, C2 enable/Undo, modular source/build,
  scoped edits, stable-slot cloning and library provenance. Native world review
  renders moved-town detail, and region protection detects indirect generator,
  numeric movement-rule and tile-sheet patch changes.
- Real Linux GUI journeys pass native map painting, all maps/four banks,
  Undo/Redo, moved-town overview, jigsaw drawing, native sprite copy/edit,
  Save/reopen, Play without external resource paths and Stop. The original import/
  text/cancellation journey passes again. Captures: `work/chi-world-editor.png`,
  `work/chi-resource-editor.png`; journey report: `work/chi-spatial-gui.json`.
- Reference guard passes **1,287 unchanged content/mode/mtime entries**. The
  three pending owner files retain their baseline SHA-256 values; all twenty
  observed normal saves retain hashes/mtimes. Generated campaigns, decoded art,
  caches and saved proofs remain ignored private data.

Reproduce after the normal build/cache preparation, using a **new** output folder:

```sh
python3 tools/chi_spatial_evidence.py --output work/chi-import/my-c3-evidence
./build/btp-chi-spatial-tests "Original DOS" work/talk-data.bin \
  work/combat-data.bin work/world-data.bin \
  work/chi-import/my-c3-evidence/base/original
./build/btp-chi-spatial-tests "Original DOS" work/talk-data.bin \
  work/combat-data.bin work/world-data.bin \
  work/chi-import/my-c3-evidence/base/updated
python3 -m unittest discover -s tests -p test_chi_spatial.py
python3 tools/native_smoke.py --editor-chi-spatial-only
python3 tools/native_smoke.py --editor-chi-import-only
python3 tools/windows_check.py --ctest
```

For Windows spatial/edit proofs, prefix the same helper arguments with
`python3 tools/windows_check.py build-windows/btp-chi-spatial-tests.exe`.
`evidence.json` lists each retained base/project/kind for `--proof BASE EDIT KIND`.
`--held-film PROJECT ACTIONS SAVE` and `--moved-route BASE EDIT ACTIONS` use
`tests/fixtures/ordinary-training-combat.actions`. Do not run the Linux and
Windows C2 parity helpers concurrently: their temporary slot filenames coincide.

Native map counts/dimensions, door/route slots and sector alignment remain
bounded; see the usage guide. Full campaign branch coverage, editable BLD/native
service/mission definitions and arbitrary authored-event continuations remain
C4. General edited-campaign reconstruction recipes and complete delivery
acceptance remain C5. Adding spatial support to a C2 project changes its strict
content identity: keep that old project/revision for its old imported saves.

## CHI campaign import first pass — 2026-10-23

**PASS for C1–C2's declared slice and editing scope.** See
[instructions](CHI_IMPORT.md), [contracts](CHI_IMPORT_CONTRACT.md) and
[progress](CHI_IMPORT_PROGRESS.md). C3–C5 are not claimed complete.

- C1 inventory: 77 source files, 76 raw resource copies, 26 BLDs and 1,816
  statically reachable instructions; all native actions 1–47 have script contexts.
- Linux/Windows builds pass, run sequentially with two compilation jobs. Linux
  uses `/usr/bin` tools because the host's older Conda linker rejects system
  RELR sections. Neither reference directory is changed to build or extract.
- **383/383 Python tests pass**, 55.758 s. Ten importer cases cover validation,
  atomic publication/cancellation/races, edition/save isolation, text editing,
  source Save/build, actual native popup pixels, public export/reconstruction
  and edited-cache rejection.
- **91/91 Linux native tests pass**, 49.04 s. An older Updated test assumed that
  clearing the roster selects Original; it now checks explicit Original
  capabilities while definitions remain present. This exercises the intended
  import contract rather than preserving the obsolete inference.
- `btp-chi-import-tests` compares each profile with its corresponding built-in
  across 44,192 + 6,637 + 1,923 + 1,326 actions: **108,156 total ticks** across
  both profiles. Encoded gameplay state (normalizing only the project marker),
  RNG, script positions and rendered checkpoints match. Original loan records
  and native dialogue bytes match exactly. Logo/title/question transitions,
  held-message reload and twelve slot round-trips pass; foreign project/normal
  saves are rejected. The same helper passes under Wine.
- The 6,637-action combat route produces identical final JSON, save bytes and
  320×200 PPM on Linux/Windows for each imported profile. Five affected Windows
  regression tests pass under isolated Wine, 17.93 s. Wine's lock requires the
  ordinary external runtime directory; no personal Wine prefix is used.
- Real Linux GUI journey passes launcher import, Both profiles, visible progress,
  Edit, native text Apply/Undo/Redo, Save/reopen, native Play with external paths
  absent, Stop and cancel-without-publication. Private captures are
  `work/chi-import-wizard.png` and `work/chi-import-dialogue.png`.
- Public baseline cleanup stages HEAD graphics independently of the three dirty
  owner files. Twenty placeholders replace derived pixels; recipes restore base
  tiles. Seventeen custom variants remain private and are not reproduced by
  those recipes. The staged-blob guard passes all nine tracked project manifests.
  A built Linux distribution's nine example projects pass payload checks. Git
  history is not rewritten; arbitrary art with stripped provenance cannot be
  identified automatically by this guard.

Final focused checks also cover multiline/CR/colour bytes on Linux and Wine,
NUL/total-text-budget rejection, persistent launcher registration and Updated
settings save/reload after removing all added units. They preserve explicit
edition features independently of roster size. The editor's actions remain
visible at the tested 1024×740 workspace size.

The final packaged Linux kit also passes import through its bundled Python and
play through its bundled native runner for both profiles, from a cwd without
original files/caches. Nine packaged example projects pass the provenance guard.
The post-run scan observes 2,398 files (including generated Python bytecode),
with no recognized original resource hashes or BTTA/BTCC/BTW3 payload headers.
Evidence: `work/chi-import/{bundled-import,packaged-verification}.json`.
Final native parity reruns are retained as `parity-final-linux.log` and
`parity-final-windows.log`; the final Wine settings and multiline proofs also pass.

Reproduction, after the normal build/cache preparation:

```sh
python3 tools/chi_audit.py
python3 tools/chi_import.py --data "Original DOS" \
  --output "work/chi-import/reproduction" --edition both
./build/btp-chi-import-tests "Original DOS" work/talk-data.bin \
  work/combat-data.bin work/world-data.bin content/updated/roster.json \
  work/chi-import/reproduction/original work/chi-import/reproduction/updated \
  tests/fixtures/ordinary-training-combat.actions \
  tests/fixtures/ordinary-combat.actions \
  tests/fixtures/reference-mission-pass.actions \
  tests/fixtures/reference-mission-fail.actions
python3 -m unittest discover -s tests -p test_chi_import.py -v
python3 tools/native_smoke.py --editor-chi-import-only
python3 tools/asset_provenance.py check-staged
```

Private logs/hashes: `work/chi-import/{parity-linux,parity-windows,build-linux,
build-windows,native-regression,python-regression,windows-focused,gui}.log`,
`cross-platform.json`, `baseline.json` and `normal-saves.json`. Normal save
preservation observations include their hashes and mtimes predating C1. Full
campaign/branch execution, physical speaker equivalence and native Windows
Python/Tk are **not established** by these tests.

## Editor responsiveness follow-up — 2026-10-23

**PASS within the declared large-campaign fixture.** Batch 1 is committed as
`24ffd98`; this subsequent batch changes Python editor copies, history flushing,
source-table caching and table sorting bookkeeping. Gameplay code and save
formats are unchanged.

- Full Python regression: **373/373 pass**, 48.716 s,
  `work/responsiveness-python.log`. Four new snapshot safety tests cover current
  and saved/source baseline isolation, history omission from workers, no-op
  flushes, pending/invalid drafts and full rollback even after direct mutations
  to historical data during a failed transaction.
- Measured GUI operations: `work/responsiveness-before.json` and
  `work/responsiveness-after.json`, with separate `.prof`/`-profile.txt` files.
  Same 40-map/403-event/two-world source campaign, 20 accumulated Undo states,
  three samples per operation. Median ordinary snapshot **282.05 → 24.94 ms**;
  Undo/Redo **1,087.53 → 18.47 ms**; unchanged source-table refresh
  **372.24 → 0.07 ms**; pending-field snapshot **355.04 → 212.11 ms**.
  Full rollback transactions remain about **145 ms**. These are local measured
  operations, not a claimed universal speedup. [Details](EDITOR_RESPONSIVENESS.md).
- `--editor-responsiveness-only`: **PASS**, including source cache invalidation
  on new/deleted/undone objects, a 1,000-row three-state sorting table, child rows,
  detach/reparent, cancellation with edits/Undo, stale validation and source
  Save/reopen. `work/responsiveness-after.log` records the run.
- Existing `--editor-capacity-only`: **PASS**, including actual map 40 paint,
  event 383 edits, source diagnostics, Undo repair, Save/reopen, Build and normal
  SDL Play/Stop. **56.3 ms** open, **219.3 ms** maximum heartbeat gap, **133,024
  KiB** peak RSS; `work/responsiveness-capacity.log` and
  `work/editor-campaign-capacity.json`.
- Existing `--editor-style-only` and `--editor-collaboration-only`: **PASS**,
  `work/responsiveness-style.log` and `work/responsiveness-collaboration.log`.
  Cover heading sorts/selection, dropdown typing, source edits, reviewed/live
  proposals, recovery, Undo/Save, cancellation and ordinary Play on disposable
  copies. Final `--editor-suites-only`: **PASS**,
  `work/responsiveness-suites.log`, covering the new suite workspace after the
  shared snapshot/history/table changes.
- The **91 native tests**, sequential Linux/Windows builds and exact
  Windows/Wine scenario save comparison from batch 1 remain applicable: batch 2
  changes no C sources or native build inputs. Reference and user-file hash
  guards are repeated before committing.

Native Windows Python/Tk interaction remains unverified. Initial reconstruction,
large redraws and transactions with pending fields still need bounded synchronous
work; this batch does not claim a 100 ms ceiling for all supported content.

## Suite authoring and coverage — 2026-10-23

**PASS within the existing bounded scenario/runtime contracts.**
See [usage and limits](TEST_SUITE_AUTHORING.md). No native gameplay or save-format
changes were needed.

- Python regression: **368/368 pass** in 48.656 s,
  `work/suite-authoring-python.log`; final focused suite tests **10/10 pass**,
  `work/suite-authoring-tests.log`, including cancellation after the first native
  seed run, which retains partial coverage without reporting a whole-case pass.
- Native regression: **91/91 pass**, 46.63 s,
  `work/suite-authoring-native.log`. Linux then Windows builds pass at `-j2`:
  `work/suite-authoring-linux-build.log`, `work/suite-authoring-windows-build.log`.
- Private-display GUI: **PASS**, `work/suite-authoring-gui.log` and
  `work/suite-authoring-gui.json`. Tests cover actual forms, two-seed runs,
  source Save/reopen, recoverable step drafts, preview without consuming drafts,
  Undo/Redo, selected/full native checks, failure navigation, export of a pending
  draft and cancellation. Screenshots: `work/suite-authoring-cases.png` and
  `work/suite-authoring-coverage.png` (1024×740).
- Retained source-project demo: **PASS**,
  `work/suite-authoring-verified/report.json`. Three cases/five full runs and
  two selected runs; omitted cases remain Not run. Windows/Wine reproduces the
  selected nine-tick case with identical native state and save bytes. The first
  sandboxed Wine attempt could not create its runtime lock; the successful
  isolated-prefix run used the approved host invocation.
- Reference guard: **1,287 entries unchanged**, including content, modes and
  mtimes. Last Beacon's three pre-existing dirty files retain their recorded
  SHA-256 hashes (`work/suite-performance-baseline.json`).

The native GUI has been tested with Linux Tk; Wine verifies the game runner,
not the Windows Python/Tk editor. Objective starters require an authored route;
dependency inventory is not proof of gameplay or arbitrary Lua coverage.

## Review-linked scenario selection — 2026-10-23

**VERIFIED within the declared fixtures and dependency budgets.** Implementation
`e7b7a2e` adds [explained selections and retained suite inputs](SCENARIO_SELECTION.md)
to Changes/Checks and the CLI. No native gameplay code, save format or capacity
changed in this increment.

- Full Python regression: **359/359 PASS**, 49.974 s,
  `work/review-selection-python-final.log`. After final input-budget and compact
  case-summary adjustments, focused selection tests **15/15 PASS**, 1.867 s,
  `work/review-selection-focused-final.log`, and existing suite tests **10/10
  PASS**, 2.102 s, `work/review-selection-suites-final.log`. Cases cover local and
  shared changes, both graph revisions, implicit regions/hooks/groups, legacy
  single worlds/character tiles, package images, opaque Lua/raw/checkpoint/control,
  graph budget fallback, editor-only versus shared configuration, source modules,
  preserved import filenames, retained input tampering, stale base/candidate/report,
  empty selections, cancellation, CLI relative report paths and seed preservation.
- Native regression: **91/91 PASS**, 48.13 s,
  `work/review-selection-native.log`. Linux and Windows builds pass sequentially
  with the system PATH and at most two compiler jobs, without compiler warnings:
  `work/review-selection-build-linux.log`,
  `work/review-selection-build-windows.log`. No native changes required a fresh
  sanitizer investigation.
- `python3 tools/review_selection_demo.py --output
  work/review-selection-cross-platform --windows`: **PASS**,
  `work/review-selection-cross-platform.log` and the retained directory's
  `report.json`. This independent package has two isolated sites and a two-planet
  world journey. A yard briefing selects **yard**; shared grass selects **range
  and world**; a shared Rook definition selects **all three**; a port move selects
  **world**. The full suite has five runs, including two seeds for each site.
  The two selected yard runs match their full-suite counterparts in final native
  state, observed coverage, exact save bytes and ordinary-input replay.
  Full suite **0.1445 s**, selected **0.0539 s**, saving **0.0906 s** on this host.
  Those measurements include suite fixture preparation/native snapshots but
  exclude dependency analysis/input capture; they are not a general speed claim.
  The first selected case completes in **9 ticks**, with identical Windows/Wine
  state and save bytes. The initial Wine attempt encountered the sandbox's
  read-only runtime lock directory; the isolated-prefix check then passed outside
  that wrapper. Windows Python/Tk interaction is not covered.
- `python3 tools/native_smoke.py --editor-review-selection-only`: **PASS**,
  `work/review-selection-gui.log` and `work/review-selection-gui.json`.
  The GUI loads a proposal/suite, displays explanations, toggles a case with
  Space, runs selected/full suites, disables an empty selection, resets omitted
  cases to **Not run** after a later partial run, and recommends all cases for
  opaque input. It rejects stale worker display updates, preserves the live
  document, then applies, undoes/redoes, saves and reopens through the existing
  review workflow. An early layout check caught clipped explanatory text; the
  final **1024×740** dock exposes Cases, Why this case and Reports pages.
  Inspected captures: `work/review-selection-cases.png`,
  `work/review-selection-explanation.png`, `work/review-selection-unknown.png`.
  Final Xvfb verification used a private display outside the filesystem sandbox
  after the sandbox blocked display startup.
- Existing collaborative editor regression: **PASS**,
  `work/review-selection-gui-regression.log`. Its private Last Beacon copy covers
  human dialogue/roof/door edits, snapshots, protections, proposals, partial groups,
  invalid/stale drafts, cancellation, recovery, application, Undo/save, ordinary
  Play, scope replacement and Unit Library isolation.
- Reference guard: **1,287 entries unchanged** in content, mode and mtime,
  `work/review-selection-reference.log`. The three pending Last Beacon files
  retain their turn-start hashes, recorded in
  `work/review-selection-preservation.json`, and are excluded from these commits.

The dependency inventory deliberately follows all structured branches and whole
composed worlds. Lua, saved-state roots, original external content, raw input,
arbitrary fixture changes and exhausted budgets remain unknown and recommend a
full suite. An omitted case is not proven independent. Suggestions and reports
do not bypass application validation or establish general mission solvability.

## World review and regional protection — 2026-10-23

**VERIFIED within the declared content and review budgets.** Implementation
`a03641d` adds [composed world review and region protection](WORLD_REVIEW.md).
Gameplay, save formats, runtime capacities and the original/updated editions
are unchanged.

- Full Python regression: **344/344 PASS**, 48.994 s,
  `work/world-review-python.log`. Fourteen new cases exercise jigsaw/patch/town
  composition, legacy single worlds, added/removed planets, shared image/palette
  dependencies, world/town protection, source modules, named exceptions,
  narrowed acceptance, Undo/save, stale inputs, native field errors, cancellation,
  CLI crops and the 64-crop limit. Early test assertions were corrected to
  account for durable receipts/source formatting and the native diagnostic;
  the complete final suite passes.
- Native regression: **91/91 PASS**, 49.18 s,
  `work/world-review-native.log`. Linux and Windows builds pass sequentially
  with the system PATH and at most two compiler jobs, without warnings:
  `work/world-review-linux-build.log`, `work/world-review-windows-build.log`.
  This increment changes Python authoring code; no native implementation changed.
- `python3 tools/world_review_demo.py --output
  work/world-review-cross-platform-verified --windows`: **PASS**. The independent
  two-planet fixture rejects replacement of a protected pond, accepts the port
  and Boreal groups without an override, reviews both planets, then checks
  one-step Undo/Redo and Save/reopen. The ordinary-input journey completes before
  editing in **346 ticks** and after moving the port in **342 ticks**, with three
  mechs, a tracked vehicle and two infantry. It checks source-town entrances,
  party formation, transfers, discovery and checkpoints. The Windows runner
  under isolated Wine matches the revised Linux result and **exact save bytes**.
  Reports, copied inputs and captures remain in that directory; console evidence
  is `work/world-review-windows-verified.log`. The initial Wine attempt hit the
  sandbox's read-only runtime lock directory; verification then ran outside
  that wrapper using the isolated test prefix.
- `python3 tools/native_smoke.py --editor-world-review-only`: **PASS**,
  `work/world-review-gui.log`, `work/world-review-gui.json`. The GUI drags a world
  selection, creates a protection rule, reviews two composed planets, requests
  paired town/terrain details, changes editable zoom and Ctrl-wheel zoom, opens
  the correct town/planet, discards an old worker completion, narrows groups,
  applies, undoes/redoes, saves/reopens and launches/stops ordinary SDL Play.
  The tested **1024×740** layout switches to a location dropdown so pictures and
  actions stay visible. Inspected captures: `work/world-review-town.png` and
  `work/world-review-terrain.png`. Xvfb used a private display outside the
  filesystem sandbox; the user's desktop/save slots were not used.
- Existing collaborative editor journey: **PASS**,
  `work/world-review-collaboration-regression.log`. Its private Last Beacon copy
  covers human dialogue, roof and doorway changes, local-map protections, live
  proposals, partial groups, stale/invalid drafts, cancellation, recovery, opt-in
  application, Undo/save and ordinary Play after the shared-control changes.
- `python3 tools/world_review_demo.py --large --output
  work/world-review-large-verified`: **PASS**. A native-valid **1024×1024** world,
  with every local map placed inside its discovery capacity, has one far-corner
  tile changed under full-world protection. Both 1024-square overviews render,
  the conflict is detected, and a full-pixel corner crop is retained. On this
  host `/usr/bin/time -v` measures **1.13 s / 38,400 KiB maximum RSS**:
  `work/world-review-large.time`, `work/world-review-large.log` and the retained
  `work/world-review-large-verified/` input/report. This measures review and
  preservation, not whole-world gameplay coverage.
- Reference guard: **1,287 entries unchanged** in content, mode and mtime,
  `work/world-review-reference.log`. `work/world-review-preservation.json`
  confirms the three pending Last Beacon files retain their turn-start hashes.
  They are excluded from the implementation and documentation commits.

World previews show first-frame pixels; overview samples and sector bounding
rectangles are labelled. Maximum crops/rules/area budgets are discoverable through
capabilities. Matching pictures alone do not prove mission logic or general
solvability. Native Windows Python/Tk interaction remains **UNKNOWN**; Windows
claims here cover cross-builds and native game/validator execution under Wine.

## Saved-journey scenarios — 2026-10-23

**VERIFIED within the declared journeys and supported save format.**
Implementation `1681942` adds [named checkpoints and pinned scenario starts](SAVED_JOURNEYS.md)
to the native authoring runner, CLI/suites and editor. Game rules, saves and
content capacities are unchanged.

- Full Python regression: **330/330 PASS**, 43.813 s,
  `work/checkpoint-python.log`. Native regression: **91/91 PASS**, 47.29 s,
  `work/checkpoint-native.log`.
- Focused saved-journey tests: **8/8 PASS**, 1.682 s,
  `work/checkpoint-start-tests.log`. They compare complete saves and ordinary
  input suffixes across two planets, source projects, a later contract and
  midbattle continuation. They exercise pinned input copies after deleting the
  source save, preserved RNG/ticks, ordinary headless replay, relative paths in
  CLI/suites, missing/corrupt/stale/hash-mismatched inputs, seed-sweep refusal,
  unique safe names, native no-overwrite/hash guards and cancellation.
  **10/10 scenario regressions PASS**, 2.090 s,
  `work/checkpoint-scenario-regression.log`, after the final casualty-report
  correction. Newly ejected pilots can contribute new losses; wrecks already
  present in a resumed save are excluded from new-loss counts.
- ASan/UBSan/LSan: **8/8 PASS**, 4.665 s,
  `work/checkpoint-sanitize-verified.log`. Build the runner in `build/sanitize`,
  then set `BTP_CHECKPOINT_RUNNER` to its absolute path for the focused tests.
  The initial sandbox run failed because LeakSanitizer cannot operate under
  ptrace; the successful run retained leak checking outside that wrapper.
- Linux/Windows builds pass sequentially with system PATH and at most two
  compiler jobs: `work/checkpoint-linux-build.log`,
  `work/checkpoint-metrics-build.log`, `work/checkpoint-windows-build.log`.
  No build warnings were emitted. The focused sanitizer build is recorded in
  `work/checkpoint-sanitize-build.log`.
- `python3 tools/checkpoint_demo.py --output work/checkpoint-journeys-final
  --cairn --windows`: **PASS**. World Survey resumes in **224 of 346 ticks**;
  Cairn's later escort resumes in **1,949 of 4,458**; its round-2 defence resumes
  in **1,933 of 2,508**. Each matches the full journey's final save and exact
  ordinary-input suffix. All three Windows continuations also match Linux's
  reported state and save bytes. Reports, traces, captures and staged inputs
  are under `work/checkpoint-journeys-final/`; console evidence is
  `work/checkpoint-windows-final.log`. Wine uses the isolated test prefix; its
  first sandbox attempt failed at the runtime lock directory. Native Windows
  Python/Tk remains **UNKNOWN**.
- The three Linux comparison journeys (six native runs, including project
  staging) take **1.20 s** with **34,636 KiB maximum RSS** on this host,
  measured by `/usr/bin/time -v` in `work/checkpoint-timing.log`.
  `work/checkpoint-journeys-measured/` preserves those inputs and results.
  This is a declared small-fixture measurement, not a maximum-world benchmark.
- `python3 tools/native_smoke.py --editor-checkpoints-only`: **PASS**,
  `work/checkpoint-scenarios-gui.log`. The real GUI chooses a scenario, runs it,
  selects its named checkpoint, resumes with the saved RNG, inspects state and
  the report tab, compares final saves, launches/stops the interactive player,
  continues ordinary actions and rejects changed current content in Problems.
  Controls remain visible at 1024×768. Inspected screenshots:
  `work/checkpoint-scenarios-editor.png`, `work/checkpoint-scenarios-stale.png`.
  Xvfb required a private display outside the sandbox; the user's desktop and
  saves were not used.
- `work/checkpoint-reference.log`: **1,287 reference entries unchanged** in
  content, mode and mtime. `work/checkpoint-preservation.json` confirms the
  three pending Last Beacon files retain the hashes recorded at turn start.
  They are excluded from these commits.

Reports explicitly cover the continuation only, retain the copied initial save,
and distinguish whole-battle reductions from measurements since a checkpoint.
Exact-content matching is deliberate; no automatic migration or arbitrary game
state editing is provided. General campaign solvability, opaque Lua paths and
combat balance are not established by these tests.

## World-route verification — 2026-10-23

**VERIFIED within the declared routes, initial-party geometry and budgets.**
Implementation `1a9c51b` adds the [AI4 world-route extension](WORLD_ROUTE_VERIFICATION.md).
Changes are authoring/frontend verification helpers; gameplay rules, content
limits, the original campaign and save formats are unchanged.

- `python3 -m unittest discover -s tests -p 'test_*.py'`: **322/322 PASS**,
  41.913 s, `work/world-routes-python.log`.
- `ctest --test-dir build --output-on-failure`: **91/91 PASS**, 46.80 s,
  `work/world-routes-native.log`. Includes existing original/Updated gameplay,
  saves, authored campaigns and movement fixtures.
- Linux/Windows incremental builds pass with system PATH, at most two compiler
  jobs and sequential builds, with no warnings in
  `work/world-routes-linux-build.log`, `work/world-routes-windows-build.log`.
- `tests/test_world_routes.py`: **12/12 PASS**, 1.143 s,
  `work/world-routes-tests.log`. Covers two planets, six party members, all
  three stride settings, town tiles over water with a tracked vehicle, an
  entrance in a city spanning a sector boundary, source-project staging,
  world discovery retained across transfer/checkpoints and exact ordinary-input
  replay save equality. A one-tile gap admits the leader alone but rejects the
  full formation. A four-step input stops before an outer mech hits a building,
  then the planner routes around it. Blocked/missing/out-of-bounds targets,
  explicit transfer requirements, region interruption and schema rejection
  produce distinct evidence without silently acknowledging events.
- The maximum-size fixture fills a **1024 × 1024 tile** planet and walks from
  movement position **[32,52] to [1936,1940]** in the far town, with compact
  formation and a checkpoint. A* examines fewer than 10,000 positions in this
  open-ground fixture. The separate broad flood reaches its 262,144-position
  budget and reports incomplete/unknown coverage, not unreachable entrances.
- ASan/UBSan/LSan: **12/12 PASS**, 2.443 s,
  `work/world-routes-sanitize-verified.log`. Build the two author tools in
  `build/sanitize`, then set `BTP_ROUTE_RUNNER` and `BTP_ROUTE_ANALYZER` to
  their absolute paths when running the focused tests. The first sandbox run
  failed because LeakSanitizer cannot operate under ptrace; rerunning outside
  that sandbox passed with leak checking enabled.
- `python3 tools/native_smoke.py --editor-world-routes-only`: **PASS**,
  `work/world-routes-gui.log`. The real GUI runs Check mission on a sealed town
  entrance, navigates to its source map/marker, undoes the wall, and clears the
  finding after rechecking. A native route-budget diagnostic opens Aster at
  world movement [180,80], marking tile [90,40]. Zoom retains the marker and
  Save/reopen retains only the authored terrain. Inspected screenshots:
  `work/world-routes-town.png`, `work/world-routes-planet.png`.
  Sandbox Xvfb startup was blocked; the successful run used a private display
  outside the sandbox, not the user's desktop.
- `python3 tools/world_route_demo.py --output work/world-survey-windows-verified
  --windows`: **PASS**. The new independent fixture completes both planets and
  the return shuttle in **346 ordinary input ticks**. Linux and the actual
  Windows runner under isolated Wine have **identical reported state and final
  save bytes**, including all checkpoints. Evidence is under that directory,
  with `windows/report.json` and `journey/report.json`. The earlier sandbox
  attempt was blocked by Wine's runtime lock directory; the verified run uses
  the existing isolated test prefix. Native Windows Python/Tk is still untested.
- `work/world-survey-analysis.json` records the default two-world geometry
  scan: 59,996 reachable initial-party positions, both floods complete and no
  diagnostics. `work/world-routes-reference.log` verifies **1,287 immutable
  reference entries** unchanged in content, mode and mtime. The three pending
  Last Beacon files match `work/world-routes-baseline.json` and are excluded
  from the milestone commits.

These results establish the recorded journeys, not arbitrary Lua/condition
reachability, all later party compositions, shortest-path optimality or general
campaign solvability. Other entrance prompts require explicit scenario choices.
The subsequent saved-checkpoint scenario milestone is recorded above.

## AI8 recorded campaign and delivery — 2026-10-23

**VERIFIED within the recorded brief, routes and platform boundaries.**
Implementation `446d71a` supplies [Greybank Dispatch](CAMPAIGN_RECIPES.md),
parameter/schema discovery, source and package outputs, retained commands,
failure/repair evidence and offline CLI delivery. No native engine or save
format changes were required; the campaign uses existing adventure v2/save v51.

- Full Python regression **310/310 PASS**, 40.568 s,
  `work/ai8-python.log`. Five recipe tests cover recorded replay, both branches,
  services/defer/retreat/abandonment/failure, parameter changes, generated
  scenario schemas, unknown/invalid inputs, refusal to overwrite, cancellation,
  useful missing-resource reports and display-independent discovery. Delivery
  tests cover actual console argument/stdout/exit-code preservation from paths
  with spaces. The focused recipe run is `work/ai8-recipe-tests.log`.
- Native regression **91/91 PASS**, 23.38 s, `work/ai8-native.log`.
  Linux and Windows builds pass separately with at most two compiler jobs:
  `work/ai8-linux-build.log`, `work/ai8-windows-build.log`.
- The recorded [brief](../examples/authoring/greybank/BRIEF.md) precedes the
  implementation. `recipe build --file examples/authoring/greybank/recipe.json
  --output work/ai8-greybank --check` creates five maps, 104 events, three mech
  definitions and two vehicle definitions, with original resources declared
  separately. `work/ai8-demo.log` and `work/ai8-greybank/demo-report.json` retain
  generation, dependency, check and artifact results. The default journey took
  **10.05 s**, with **66,324 KiB maximum RSS** reported by `/usr/bin/time`
  (`work/ai8-timing.log`). This is a host measurement, not a maximum-size benchmark.
- The generated suite completes **8/8 runs**: assault and recovery through
  defence/escort at seeds **11223583** and **2213581**, plus defer, ordinary
  retreat, recovery abandonment and defence failure. Full routes use ordinary
  input, repairs, repeated reward checks and checkpoints during active defence
  and escort. They finish in 3,692–5,485 ticks. The independent Beacon fixture
  also passes its checkpoint/render route without original resources.
- A deliberately overlapping raider produces **`deployment.overlap`** and a
  failed assault route. A scoped `marker.move` repairs it. Both command files,
  native/static findings and failure artifacts remain under
  `work/ai8-greybank/checks/`. Replaying the recorded creation batch against the
  retained template and rebuilding source yields the same runtime fingerprint
  as the deliverable and repaired source:
  `d55236f72e41fa690bede5fd50acf8a9a0313b2a53eb8aa4c9b4bb6bb51faa3f`.
  This establishes recorded-command reproduction, not deterministic model sampling.
- `python3 tools/native_smoke.py --editor-campaign-demo-only`: **PASS**,
  `work/ai8-gui.log`. Scripted real GUI terrain/text edits on a disposable
  source project survive a protected, scoped briefing proposal, one-step
  Undo/Redo, Save/reopen and native Play/Stop. Inspected
  `work/ai8-gui-review.png`, `work/ai8-gui-depot.png` and native exploration/
  battle frames (`work/ai8-game-step-002.png`, `work/ai8-game-step-034.png`).
  Maps, event graph and roster SVGs are in `work/ai8-greybank/visuals/`.
- Linux distribution: **2,289 inventoried files / 145.0 MiB**, including its
  local Python 3.13/Tk/Pillow/SDL runtime; requires compatible glibc 2.42+ and
  X11. `work/releases/AI8 Construction Kit Linux` passes the full packaged
  launcher/editor/player and authoring probe from outside the checkout:
  `work/ai8-installed-linux.log`. Console discovery, create/source/build,
  gameplay/checkpoints, JSON error exit codes and missing-asset diagnostics
  pass from spaced/relative paths. A minimal folder containing only the native
  executable plays/saves an independent export without Python, tools or a model.
- The full Greybank assault/defence/escort replay also **passes** in
  `work/ai8-native-only`: a copied native player, runtime package, attribution
  documents and recorded ordinary inputs, with no Python/authoring tools/model
  and `PATH=/nonexistent`. Its final save is byte-identical to the scenario run.
  Exact command, file inventory and hash: `work/ai8-native-only/report.json`.
- Windows distribution: **1,079 inventoried files / 48.3 MiB**, with native
  binaries/DLLs, Author.cmd, schemas and recipes. No full Windows Python runtime
  was supplied; prerequisites are explicitly recorded. Packaged assault and
  recovery routes **PASS** under isolated Wine and produce final saves identical
  to Linux. `tools/windows_campaign_probe.py` also invokes the actual Author.cmd
  through Wine cmd with a native interpreter stub: spaced arguments, caller
  directory, stdout and exit status **23** survive. Reports/logs:
  `work/ai8-windows-verified/report.json`, `work/ai8-windows-probe.log`.
  The stub establishes forwarding, **not Windows Python execution**.
- Human-readable source credits, numeric-data licence distinctions and full
  GPL text accompany the new game; import provenance remains in
  `LIBRARY-SOURCES.json`. Its 208 owned artwork images have no original-art-copy
  entries in the asset report. Original graphics/sound remain external references.
- Reference guard: **1,287 entries unchanged**, `work/ai8-reference.log`.
  The three pending Last Beacon files still match `work/ai8-baseline.json` and
  remain outside the milestone commits. `git diff --check` passes.

**UNKNOWN:** native Windows Python/Tk interaction, a bundled full Windows
Python installation and wider world navigation. Other recipe parameters/layouts
need their own scenarios; sampled computer-combat outcomes do not prove general
balance. Next proposed: world-route verification across jigsaws, towns and planets.

## AI7b measured campaign capacity — 2026-10-22

**VERIFIED within the declared fixtures:** optional adventure v3 supports
64 local maps, 64 encounters, 1,024 events and 128 objectives/variables.
Original/v1/v2 formats keep their behavior and save codecs. Runtime 0.2.0,
the schema, GUI upgrade and AI capabilities agree on explicit requirements.
The [capacity audit](CAMPAIGN_CAPACITY.md) records handles, discovery, codec
layout, unchanged limits, measurements and upgrade/refusal policy.
Implementation commit: `134f7c9`.

- Full Python regression: **304/304 PASS**, 30.873 s,
  `work/ai7b-python.log`; final focused capacity regression **9/9 PASS**,
  `work/ai7b-capacity-tests.log`. These exercise a complete 20-contract route,
  reproducible source builds, simultaneous maximum counts, each one-over-bound
  refusal, old-format limits, actual v49/v50/v51 saved fixtures, byte-identical
  resave, upgrade Undo/Redo, current-format inspection, high event once bits,
  variable/objective 127, encounter 63, generated scene 319, page 128 of the
  journal, optional combat continuation, malformed extensions/downgrades and
  distinct discovery for local maps at the same coordinates without planets.
- Native regression **91/91 PASS**, 23.18 s, `work/ai7b-native.log`. Current
  Linux and Windows targets build with at most two jobs, sequentially:
  `work/ai7b-linux-build.log`, `work/ai7b-windows-build.log`.
- The pre-change binaries at `5219a1a` accept the eight-contract campaign
  (16 maps / 163 events) and reject the 20-contract campaign at map 17.
  `work/ai7b-before/measurements.json` records diagnostics, time and peak RSS.
  Pre-change Original, Updated and authored v49/v50/v51 saves load and resave
  **identical bytes and logical projections**: `work/ai7b-old-saves.json`.
  Independent old saves are retained in `tests/fixtures/capacity-v*.btp`, with
  [provenance](../tests/fixtures/capacity-saves.md). An old binary refuses the
  explicit v52 payload; cross-format migration and strict-content mismatches
  are refused without overwriting the original save.
- `python3 tools/campaign_capacity.py --output work/ai7b-frontier --verify`
  **PASS**, `work/ai7b-fixture.log`. The 573-file / 1,212,945-byte source fixture
  has 40 local maps, two planets, 20 encounters, 403 events and 40 variables and
  objectives. Its two builds have fingerprint
  `9f97fc0010c27f9e157dc8bed290f34b6e7d681aaf4e84859f622f1bfc2b5a7c`.
  All 20 battles and checkpoints complete through ordinary inputs in
  1,326 ticks / 142 scenario steps, final credits 4,000. Repeated weak-guardian
  contracts test infrastructure, not encounter variety or campaign balance.
- Windows under isolated Wine: the 20-contract route, simultaneous maxima,
  high encounter with combat hook and held journal page 128 **PASS**. Final
  save bytes match Linux in all four cases (`work/ai7b-cross-platform.json`);
  logs `work/ai7b-windows-{scenario,maximum,combat,journal}.log`. The new authored
  payload remains 20,480 bytes / 20,640 bytes including its project envelope.
- AddressSanitizer, UndefinedBehaviorSanitizer and LeakSanitizer: the same
  four declared cases **PASS**, `work/ai7b-sanitize-{frontier,maximum,combat,journal}.log`.
  Refreshed the existing sanitizer CMake configuration before rebuilding the
  bounded targets. Leak checks needed execution outside the tracing sandbox;
  no sanitizer was disabled to obtain these results.
- `python3 tools/native_smoke.py --editor-capacity-only`: **PASS**,
  `work/ai7b-gui.log`. Real controls exercise explicit upgrade, Undo/Redo,
  Save/reopen, mouse painting on map 40, the second planet, a late event's
  inspector, source-file diagnostic/navigation, repair, Build/export/reopen
  and SDL Play/Stop. Inspected `work/editor-campaign-capacity.png` and the
  native `work/ai7b-journal-128.png`; buttons/scrollbars and journal text fit.
- Capacity tests exposed two old journal-page guards at 32, now keyed to
  format/version. The checkpoint reporter also no longer erases a loader/save
  diagnostic by copying its own error buffer onto itself.
- Memory/timing: `work/ai7b-measurements.json` and
  `work/editor-campaign-capacity.json`. Fixed adventure/project allocation grows
  by **3.54 MiB**, live state by **580 bytes**. Twenty-contract native validation
  took 19.9–20.7 ms / 28.7–28.8 MiB peak RSS; simultaneous maxima with
  checkpoint/render took 95 ms / 49.7 MiB. The GUI journey peaked at 136.2 MiB,
  opened its large source/map view in 55 ms and had a maximum heartbeat gap of
  594 ms across synchronous document/view work. These host measurements do not
  establish performance at arbitrary combinations of every aggregate limit.
- Reference guard: **1,287 entries unchanged**, `work/ai7b-reference.log`.
  The three user-edited Last Beacon files match `work/ai7b-baseline.json` and
  remain outside the implementation commits. `git diff --check` passes.

Native Windows Tk, broad world traversal and general combat balance remain
**UNKNOWN**. V1/v2-to-v3 saves require a new campaign; compatible same-format
revision migration retains its existing narrower policy. AI8 is recorded above.

## AI7a campaign source modules — 2026-10-22

**VERIFIED within the following fixtures:** optional `SOURCE.json` projects
compile into the unchanged native package format. Normal editor/command edits
return objects and dialogue to their source owners. Deterministic runtime
serialization preserves save identity across source formatting, grouping and
author-note changes; gameplay edits retain strict-content refusal. Deliberate
conversion creates a separate source directory and does not migrate old saves.
The [source/build guide](CAMPAIGN_SOURCES.md) describes commands and limits.

- Full Python regression: **295/295 PASS**, 27.597 s,
  `work/ai7a-python.log`. The 15 source tests cover conversion, dependency and
  attribution retention, grouped mission files, source budgets, duplicate and
  unsafe inputs, text references/conflicts, array reordering, addition/removal,
  artwork Undo/Redo, revisions, idempotent batches, external edits, source-path
  errors, interrupted multi-file save recovery, retained review/check identity,
  launcher compilation/resume and actual native save compatibility/refusal.
- Native regression: **91/91 PASS**, 23.19 s, `work/ai7a-native.log`. Linux
  player/validator/scenario targets and Windows validator/scenario/headless
  targets build with two jobs; these are current targets with no C changes.
  Logs: `work/ai7a-linux-build.log`, `work/ai7a-windows-build.log`.
- `python3 tools/native_smoke.py --editor-source-only`: **PASS**,
  `work/ai7a-gui.log`. Actual controls exercise conversion without replacing the
  open package, source object navigation, event inspector edits, asynchronous
  Save, Undo/Redo, mouse map painting, recovery/reopen, a deliberately broken
  event's source error and Problems navigation, Build, SDL Play/Stop and a
  local-session snapshot with the advertised source revision. Inspected
  `work/editor-campaign-sources.png`: controls, object/source table and both
  scrollbars are visible in the workspace.
- Existing `--editor-authoring-only` regression: **PASS**,
  `work/ai7a-authoring-gui.log`, covering real package editing, command batches,
  catalogue, validation findings, stale work and Play. The new workflow also
  exposed and fixed a queued Tk text Modified event after restoring a validation
  snapshot; restoration no longer falsely marks dialogue dirty and cancels Save.
- `python3 tools/source_campaign_demo.py --output work/ai7a-cairn-planets --verify`:
  **PASS**, `work/ai7a-demo.log`. Cairn Passage's defence and escort missions are
  placed across two 256 × 256 tile jigsaw planets and three local maps, with
  35 events. The source contains **387 files / 1,568,548 bytes**. Two builds have
  identical runtime bytes and fingerprint
  `d4f7ab40039196dc072c9a468e3998dda8d29ae7ee19b63c9f60d43bb3a28410`.
  The normal-input route completes both objectives, keeps the transport alive
  and finishes with 12,000 credits, with two checkpoint round-trips. Report/seed/runtime
  hash and event/combat traces are in `work/ai7a-cairn-planets/scenario/`.
- The Windows scenario executable runs that same compiled package/route under
  isolated Wine: **PASS**, `work/ai7a-windows-scenario.log`, artifacts in
  `work/ai7a-windows-scenario/`. Final state and final save bytes match Linux
  exactly. This verifies the exported runtime package, not native Windows Tk.
- One measured source CLI build of that fixture: **0.31 s / 43,364 KiB peak RSS**,
  `work/ai7a-build-metrics.txt`; output hashes in `work/ai7a-measured-build.json`.
  Python 3.13.5, Linux x86-64, kernel 6.17.0-41, glibc 2.42; the full Python regression was also
  running on this host. This is a bounded small-fixture observation, not a
  large-campaign capacity or GUI responsiveness benchmark.
- Reference guard: **1,287 entries unchanged** (content/mode/mtime),
  `work/ai7a-reference.log`. The user's three Last Beacon files still match
  `work/ai7a-baseline.json` and remain outside this change.

Source input budgets are 4,096 files / 128 MiB. Runtime/save layouts and limits
are unchanged. **AI7b** capacity extension, broader world traversal/balance,
native Windows Tk and a full AI8 campaign/distribution remain **UNKNOWN/future**.


## Right-angle road turns — 2026-10-21

**VERIFIED:** all four independent turn parts (north/east, east/south,
south/west and west/north) have visible previews above the Road designer's
footprint. T-junctions remain visible in the other pane. Selection and the
context menu share tile assignment, creation, cloning and pixel editing.
The pixel editor centres each turn with its two adjoining road tiles. The
Footprint form also offers all four turn orientations.

- Construction/style/library/context regression: **41/41 PASS**, 2.243 s,
  `work/road-turn-regression.log`. The focused style checks pass **9/9**,
  including actual road-brush selection for every corner, sample orientation,
  old-style completion preserving existing artwork, and save/reopen.
- `python3 tools/native_smoke.py --editor-style-only`: **PASS**, retained in
  `work/road-turn-gui.log`. Clicks and right-click menus exercise all eight
  turn/T previews and their pixel-editor neighbourhoods; all four turn
  footprint presets also apply successfully. Existing T-junction, wall,
  description, sorting and dropdown checks remain covered.
- Inspected `work/road-turn-cards.png`: all eight labelled previews and the
  main footprint/road canvases are visible, with the active turn highlighted.
- Reference guard confirms **1,287 entries unchanged**,
  `work/road-turn-reference.log`. Last Beacon's user edits are outside this
  editor change. Runtime formats are unchanged; native Windows Tk remains
  **UNKNOWN**.

## Visible road T-junctions — 2026-10-21

**VERIFIED:** the Road designer exposes all four junction previews together,
including when the saved demonstration footprint contains no T-junctions.
Each selects its independent part and opens pixel editing with a labelled
3 × 3 sample of that style's road tiles. The saved footprint is preserved.

- Python regression: **279/279 PASS**, 25.697 s,
  `work/road-junction-python.log`. Focused construction tests pass **8/8**,
  including all four branch directions, neighbour context and completion of
  an older road style without replacing its existing part assignments/artwork.
- `python3 tools/native_smoke.py --editor-style-only`: **PASS**,
  retained in `work/road-junction-gui.log`. Actual clicks select each visible
  junction; right-click menus open and Escape dismisses them. Each pixel editor
  shows its three adjoining road tiles. Existing footprint selection, pickers,
  zero-story walls, graph descriptions, sorting and dropdown checks still pass.
- Inspected `work/road-junction-cards.png`: the four labelled previews are
  visible above the main road preview, with the selected centre highlighted.
- The inspected Last Beacon road set already had 16 part assignments and four
  distinct T-junction images. Its current user edits were retained and are
  outside this change. Reference guard confirms **1,287 entries unchanged**,
  `work/road-junction-reference.log`.

This is an editor-only change; native game/save formats are unchanged. Native
Windows Tk interaction remains **UNKNOWN**. Restart the Construction Kit after
saving open work to load the updated Python editor.

## Combat missions, construction coverage and editor controls — 2026-10-21

**VERIFIED within the routes and bounds below:** AI6b lifecycle hooks, reserve
deployment, scripted outcomes and AI6c friendly/neutral escort actors. See
[combat semantics](COMBAT_MISSIONS.md) and [delivery scope](AI6_COMBAT_DELIVERY.md).

- `ctest --test-dir build --output-on-failure`: **91/91 PASS**, 47.48 s,
  `work/ai6-final-native.log`. Existing original-campaign regressions remain
  included. Core tests exercise blocked atomic waves, simultaneous casualties,
  presentation/audio ordering, repeated hooks, outcomes, waypoint movement and
  version-51 save/reload. The final test-artifact cleanup passes separately.
- `python3 -m unittest discover -s tests -p 'test_*.py'`: **277/277 PASS**,
  25.304 s, `work/ai6-final-python.log`. Tests cover command/schema integration,
  invalid missions, construction coverage (47 roof masks, face joins and all
  road connections), custom animated joins, manual overrides, library round
  trips, zero-story walls and legacy campaign save recovery.
- Cairn Passage's recorded suite: **9/9 runs PASS**, 1.6549 s,
  `work/ai6-cairn-suite-2/suite-report.json`. Three defence seeds, three escort
  seeds, retreat, real transport destruction and the complete two-contract
  route exercise the actual C player, including checkpoints and payment.
  Generated artwork is reproducible; original sprites remain external assets.
- Linux and Windows builds use **two jobs**. `python3 tools/windows_check.py
  --ctest -R 'authored-|cairn-|authoring-'`: **18/18 PASS** under isolated Wine,
  57.04 s, `work/ai6-windows-tests.log`. The earlier replay failures were stale
  artifact saves bound to older fixture content. Checkpoint/final artifact names
  now include the content digest; ordinary save compatibility checks remain.
- Private-display editor journeys all pass: `--editor-combat-mission-only`
  (`work/ai6-combat-editor.log`), `--editor-style-only`
  (`work/ai6-editor-style.log`), `--construction-library-only`
  (`work/ai6-construction-library-gui.log`) and `--library-editor-only`
  (`work/ai6-unit-library-gui.log`). These exercise actual forms, validation,
  Undo/recovery, Save/reopen, library import/export and SDL Play.
- The style journey checks all four T-junction pickers, a zero-story wall
  drawn on a map, all 54 Last Beacon graph descriptions and their bounds at
  four zoom levels. Real heading clicks cycle numeric/text sorting and restore
  original order after refresh, preserving selection. Closed readonly, editable
  and open-list dropdown typing all pass. Screenshots inspected include
  `work/style-road-junctions.png` and `work/style-zero-wall.png`.
- Local Unit Library normalization updated 47 existing entries, preserving
  designation-code spelling, character names, statistics and graphics.
- Reference guard: **1,287 entries unchanged** (content/mode/mtime),
  `work/ai6-final-reference.log`. Last Beacon's additional user map/art/style
  edits are retained; the event-description commit contains only those notes.

Initial sandboxed GUI/Wine runs could not create their required display/socket
resources; the isolated checks above ran with approval. Native Windows Tk,
general tactical balance, arbitrary Lua routes and campaign-scale navigation
remain **UNKNOWN**. Escort waypoints currently use coordinate forms, not a
drag-to-route map tool. Complete style coverage supplies editable joins/defaults;
it does not certify the artistic quality of every custom tile combination.

## Original and Updated save recovery — 2026-10-21

**VERIFIED:** the ten older `work/player-save*.btp` campaign files were intact.
The desktop launcher's newer save folder hid them from its six-slot menu.
All six Original slots and Updated slots 1, 4, 5 and 6 were backed up, copied
to their corresponding empty desktop slots and loaded by the current native
player. Before/after canonical state digests match; source hashes and mtimes
remain unchanged. Both launcher Continue commands load successfully. The local
backup and load report are located through `work/save-recovery-latest.txt`.

The default launcher now copies older campaign slots only into missing desktop
slots. Three regressions verify edition/slot separation, existing-save priority,
source preservation, repeat recovery, private-state isolation and actual native
launch/resume. Project saves retain their exact-content namespaces.


## Shared Construction Library — 2026-10-20

**VERIFIED:** persistent building/wall/road definitions and fixed patterns
share their required tile/art closure between projects. This is authoring-only;
no runtime C or original-resource changes follow AI6a.

- Full Python regression: **260/260 PASS**, 22.012 s,
  `work/construction-library-python.log`.
- Ten new focused tests: **10/10 PASS**, 0.850 s,
  `work/construction-library-tests.log`. All three construction types,
  fixed patterns/empty cells, palette conversion, animation frames/cadence,
  pixel layers/credits/tags, same-ID collision remapping, atomic failures,
  original-asset requirements, revisions/stale updates, read-only
  search/contact sheets, CLI export and reviewed import→draw batches.
- `python3 tools/native_smoke.py --construction-library-only`: **PASS**,
  `work/construction-library-gui.log`. Actual designer/Pattern Library save
  forms export four kinds, library closing/reopening retains entries, another
  project imports all four with one-step Undo/Redo, and the imported building
  rules draw a new three-storey courtyard. Save/reopen agrees. An explicit
  update increments the shared revision while preserving the source project.
  Recovery restores an unfinished export without publishing it.
- Inspected `work/construction-library-browser.png`,
  `work/construction-library-drawn.png` and the narrow layout; wrapping was
  improved and the GUI test repeated at 960×620.
- The four existing Last Beacon construction sets were copied into the local
  ignored `work/construction-library/`: Comstar, Low Building, Blue Office
  Building and Wall set. All validate. Source package files are unchanged.
  Headless catalogue and contact-sheet exports succeed for all four, including
  their explicit original-art references (`work/construction-library-catalogue.json`,
  `work/construction-library-last-beacon.svg`).
- Reference guard again confirms **1,287 entries unchanged**
  (`work/construction-library-reference.log`); Last Beacon's three files still
  match the separate user commit. The library model imports without Tk, and
  its published schema matches the live contract.

The prior AI6a native **87/87** and focused Windows **7/7** results below cover
the unchanged runtime. Linux editor interaction is verified; native Windows
Tk interaction remains unverified. New footprints still use the existing
construction generator and its editable defaults for undefined parts.
The shared library is user data and is not included in Git or game packages.

## AI6a mission state and editor repairs — 2026-10-20

**VERIFIED:** optional regions, typed variables, explicit objective states,
compound checks, bounded Lua queries and saved pending triggers.
The [lifecycle reference](MISSION_STATE.md) defines the implemented scope;
[Argent Recovery](../examples/argent-recovery/README.md) supplies a reproducible
command-created mission.

- Native regression: **87/87 PASS**, 45.39 s (`work/ai6a-native.log`).
  Includes original campaign, authored movement/combat/services and six new
  extraction routes.
- Python regression: **250/250 PASS**, 21.551 s (`work/ai6a-python.log`).
  New cases cover schema/C agreement, invalid bounds/references/types,
  command transactions, condition dependencies, analysis roots, mixed legacy
  objectives, error destinations and reproducible generation.
- After strengthening the core test for transfers, preview initialization,
  world/city coordinates and combat return anchors, focused native mission
  tests pass **7/7**, 0.36 s (`work/ai6a-mission-tests.log`).
- Windows cross-build uses two compiler jobs. The same seven mission tests
  pass under isolated Wine: **7/7**, 22.16 s
  (`work/ai6a-windows-tests.log`). The first sandboxed run could not create
  Wine's runtime socket; the approved run succeeded. Native Windows Tk
  interaction remains unverified.
- `python3 tools/native_smoke.py --editor-mission-only`: **PASS**
  (`work/ai6a-mission-editor.log`). Real rectangle dragging, invalid bounds
  retained in a modal draft, correction, Undo/Redo, Show on map, counters,
  booleans, objective creation, compound condition editing, draft recovery,
  Save/reopen and SDL Play/Stop. Inspected
  `work/editor-mission-regions.png` and `work/editor-mission-play.png`.
- `python3 tools/native_smoke.py --editor-focus-only`: **PASS**
  (`work/ai6a-dialog-focus.log`). KWin verifies actual Encounter/Entrance/NPC
  forms, nested grabs, early destruction, file chooser cancellation and
  focus/stacking. A blocked entrance reported from Units resolves to the
  correct map marker; Output receives a navigation link. Repeated popup
  Escape, outside clicks, tile chooser dismissal and parent grab restoration
  pass. Tk retains its menu grab until its normal unpost operation.
- Reference guard: **1,287 entries unchanged**, including content/mode/mtime,
  against `work/reference-before-map-construction.json`.
- User-authored Last Beacon cleanup committed separately as `2982ad9`;
  its three edited JSON files pass project validation. Verification uses
  disposable copies; no source map regeneration.

The mission scenarios cover success, abandonment, repeat visits, once-only
collection/payment, battle victory/defeat/retreat and checkpoint reloads.
The focused core test covers overlapping hooks saved between dialogues,
multi-step crossing interruption, arithmetic bounds, terminal objective rules,
journal state and Lua queries. These establish the declared routes, not
arbitrary script reachability, full world navigation or general combat balance.
Combat lifecycle hooks/reinforcements and escort actors remain AI6b/AI6c.

## Editor modal mapping repair — 2026-10-20

**VERIFIED:** Entrance, Encounter and NPC forms acquire their modal grab only
after the desktop maps the window. The shared helper also covers reference
pickers, named choices, command search and recovery prompts; nested dialogs
restore only a still-visible parent. It does not run a nested event loop during
form construction.

`python3 tools/native_smoke.py --editor-focus-only`: **PASS** with a private
Xvfb/KWin desktop (`work/ai6a-dialog-focus.log`). Actual map toolbar clicks
open all three forms; nested enemy placement returns its grab; early destruction,
invalid-field focus, file-chooser cancellation and minimize/restore also pass.
The initial sandboxed attempt could not bind a local display socket; the
approved private-display run succeeded.

## AI5 collaborative authoring — 2026-10-20

**VERIFIED:** core review/protection/session protocol in `5c8f5ff`; editor
integration and collaboration journey in `519bc41`. No runtime C code or
original game resources changed. The authoring CLI and manual editor remain
usable without a connected model.

- Full Python suite: **240/240 PASS**, 21.243 s,
  `work/ai5-python-tests.log`. After final review-report bounding changes, the
  focused authoring suite also passes **58/58**, 4.092 s,
  `work/ai5-authoring-tests.log`.
- Native CTests: **80/80 PASS**, 46.13 s, `work/ai5-native-tests.log`, covering
  original gameplay, authored games, mission analysis and seeded suites.
- `python3 tools/native_smoke.py --editor-collaboration-only`: **PASS** on a
  private Linux Xvfb display; `work/ai5-collaboration-smoke.log`.
- Existing `--editor-authoring-only`: **PASS**; catalogue, original sprite
  preview, tagged tile picking, metadata Undo/Save, mission finding navigation,
  repair/stale checks, command-file exchange and normal Play remain usable.
  Log: `work/ai5-existing-editor-smoke.log`.
- The retained revised Last Beacon passes `btp-battletech-demo-tests`, including
  two contracts, recruitment, broker/vehicles, crew, withdrawal, once-only
  rewards, both endings and saves. Its road/relay battles take **687/2,212**
  simulation ticks. Log: `work/ai5-revised-game-route.log`.
- Reference guard: **1,287 entries unchanged** against
  `work/reference-before-map-construction.json`, including content/mode/mtime.
  The three pre-existing Last Beacon working-tree files still match
  `work/authoring-discovery-baseline.json`; they remain outside these commits.

### Collaborative completion gate

The GUI journey starts from a disposable copy of the user's current Last
Beacon. Normal mouse gestures paint a roof cell and drag the exchange door.
The event inspector changes the briefing and leaves another sentence as a
pending draft. Actual protection forms register the dialogue field, roof
rectangle and doorway position.

Another Python CLI process submits a live snapshot, then a two-group proposal
to move the road encounter's opponent and extend a road. The review leaves the
live document untouched; it shows the actual before/after pixels and attaches
a mission check with the exact candidate revision. Apply preserves town data
and construction metadata. One Undo returns to the human-edited revision,
including the previously pending sentence. Redo, Save and reopening agree.

Further GUI cases exercise:

- dependency-group selection requiring recheck before Apply;
- session write-scope refusal and invalid roster drafts remaining visible;
- edits made while a real worker is running, producing stale results;
- cancellation both before launch and during preparation;
- opt-in automatic application, with protected conflicts still held for review;
- closing/reopening the review tab, reopening the workspace, and recovering an
  unfinished protection form through the normal recovery flow;
- project replacement stopping its session;
- normal SDL Play/Stop with no session connected;
- a separately opened Unit Library design, automatic scoped application and
  library Save, while the game's identically named unit remains unchanged.

Core tests cover object/field/region protection (including shared tile changes),
explicit named exceptions, group dependency closure, missing dependency
validation, captured imports, retry receipts, scope/root mismatch, displaced
construction details, malformed policy, stale publication, bounded IDs,
candidate-check tampering and an interrupted journalled save followed by
recovery/retry.

The tests exposed and fixed a stale proposal-selection problem after partial
recheck and garbage collection of Tk variables on background worker threads.
The GUI process now collects cycles on its owning thread. The review view also
switches to a compact proposal selector at narrow widths, scrolls its content
and keeps action buttons accessible at **960 × 620**.

Screenshots inspected: `work/editor-collaboration-maps.png`,
`work/editor-collaboration-review.png`, `work/editor-collaboration-small.png`.
`work/collaboration-lab/latest.json` identifies the retained playable copy and
its revision, human edits and source-file hashes. Adjacent review copies retain
the requests, complete before/after packages and visual evidence. They are
verification artifacts; their original temporary editing scopes have closed.

### Boundaries

Native Windows Python/Tk and its live-session filesystem behavior remain
**UNKNOWN**; this pass did not repeat the prior Windows C/Wine evidence.
The local inbox is a collaboration interface, not a security sandbox against
arbitrary writes by another process. Prose briefs/constraints are advisory;
scope, protection and revisions are enforced.

Map-region protection and paired review images cover local maps. World objects
and fields can be protected, and existing authoring commands can create/paint
jigsaw worlds, place towns and export composed world previews. Larger campaign
capacity is AI7 work; world-wide path verification is still outside the current
native local-map analysis. The existing AI4 limits on arbitrary Lua, later
party compositions and general combat balance remain.

Review records, captured imports, previews and jobs have explicit limits in
the [guide](AI_AUTHORING_GUIDE.md#connect-an-external-author-to-the-open-editor).
Old sessions are not automatically resumed after restart; ready artifacts stay
reviewable and a new session requires an explicit Start. Save in a Unit Library
scope replaces its temporary package, ending that session. No remote network
transport, provider adapter, embedded chat or new mission mechanics are included.

## AI authoring discovery and mission testing — 2026-10-19

**VERIFIED:** approved steps 1–4 are complete in implementation commits
`f519114` and `d88ecd3`, following the paused checkpoint `4ad570e`. Shared
discovery/visuals and mission checks use the existing document, graphics,
movement and gameplay implementations. No AI service or network is needed.

- Native build: `env PATH=/usr/bin:/bin cmake --build build -j2` **PASS**.
- `python3 -m unittest discover -s tests -p 'test_*.py'`: **218/218 PASS**, 19.664 s.
  Focused coverage includes **12 catalogue**, **8 analysis** and **10 scenario**
  tests alongside the earlier authoring/library/editor regressions.
- `ctest --test-dir build --output-on-failure`: **80/80 PASS**, 44.41 s,
  including the original campaign, Last Beacon, and recorded authoring routes.
- `python3 tools/native_smoke.py --editor-authoring-only`: **PASS** on private
  Linux Xvfb. Real GUI paths exercise numeric/armament search, original sprite
  previews, metadata forms, tagged tile selection, metadata Undo/Save/reopen,
  owned tile use, catalogue tab restoration and event-reference search.
  Mission findings open their map/marker; repaired findings clear; edits made
  during analysis cause stale-result refusal. The earlier paint, command-file
  import, one-step Undo/Redo, conflict handling and normal SDL Play still pass.
  Screenshot: `work/editor-catalogue.png`.
- Windows cross-build: `btp-project`, `btp-author-playtest`,
  `btp-author-analyze`, `btech-port` **PASS**, two compiler jobs.
  `python3 tools/windows_check.py --ctest -R '^authoring-'`: **8/8 PASS** under
  isolated Wine, 0.90 s. The Windows analyzer also checks the independent Beacon
  project successfully, two maps / 5,398 reached positions / no findings.
  Native Windows Python/Tk interaction and writer locking remain **UNKNOWN**.
- Reference guard: **1,287 entries unchanged** against
  `work/reference-before-map-construction.json` (content, mode and mtime).
  The user's three pre-existing Last Beacon edits match
  `work/authoring-discovery-baseline.json`; they were neither changed nor staged.

### Discovery, visuals and analysis

Catalogue tests cover numeric/weapon selection, metadata dry-run/Undo,
dependency closure and library provenance, atlas notes, exact decoded pixels
and content hashes, animated copies and cadence, directional/action strips,
world/city composition and focused event graphs. Previewing is read-only;
edited artwork changes its hash. Original-resource-dependent artwork is marked
separately from project-owned art. No decoded original assets are committed.

Native analysis uses actual C terrain, whole-party movement and door contacts
for the initial party, arriving from the start and explicit transfers. Tests
exercise blocked starts/arrivals, sealed doors, deployment terrain/separation
and overlaps, disconnected graph branches, synchronous cycles and objective
flag/access warnings. Objective-access warnings are conservative when Lua is
present. Relay Contract lint reports no findings over two maps and 4,248 reached
compact-formation positions. Reports declare unsupported world routes and
opaque conditions/Lua; absence of errors does not prove all-game solvability.

The separate playable authoring lab passes at
`work/authoring-lab-20261019/demo-report.json`. Its recorded workflow searches
the attributed numeric catalogue, imports a Firefly FFL-4A with dependencies,
annotates industrial parts/roads and creates/clones a three-frame 128 ms owned
force field. It exports contact/animation/map/event SVGs, deliberately overlaps
deployment, diagnoses `deployment.overlap`, observes the three victory routes
fail, repairs through a revision-scoped batch and passes the three reruns.
An integration test reproduces this in a disposable directory and verifies
the template is unchanged. Existing Last Beacon and the shared library are
read-only inputs. Reproduce with:

```sh
python3 tools/authoring_demo.py --output work/my-authoring-lab
```

Exports were visually inspected, including the GUI catalogue and labelled lab
contact sheet/map. Local review images:
`work/authoring-lab-20261019/selection-review.png`,
`work/authoring-lab-20261019/depot-review.png` and
`work/authoring-discovery-animated-review.png`. Pixel/timing tests establish
the selected assets, not visual parity of every possible project.

### Ordinary-input branches and combat samples

The recorded Relay Contract suite passes **10/10 runs**, 0.7026 s locally, across
eight cases: three computer-control victory seeds, contract decline/cancel,
entry cancellation, encounter decline, real menu retreat, natural hold-policy
defeat, and an explicitly identified validated low-funds fixture. Victory saves
and reloads during round one and checks the once-only 4,000-credit reward.
Retreat returns through the field; defeat executes its town-return branch.

The pre-cleanup battle observer preserves outcomes/rounds for diagnostics.
Metrics exclude FF energy/unused ammunition bins and distinguish a destroyed
mech from its ejected pilot. Default-seed victory loses 20 armour / 3 structure
and depletes six rounds; retreat depletes none; natural defeat loses one mech.
Three victory seeds win in 1–2 rounds without losing a mech; this is only a
declared small sample, not a general balance claim.

`test_authoring_scenarios.py`: **10/10 PASS**, including initial RNG observation,
default-state equivalence, failed assertion/tick budget evidence, pre-launch
cancellation/deadline, fixture isolation, partial failure reports, selected-case
reruns, the real suite and the discovery/repair lab. Evidence:
`work/authoring-resume-20261019/route-suite-02/`. Reports retain exact staged
content, seed, runtime/scenario hashes, named state, trace, input replay, held
captures and save files. Ambiguous same-target branch labels are excluded from
coverage. Fixture reports retain source revision and recipe hash; no test input
teleports a party or forces a combat result.

Limits remain explicit: 256 steps / 120,000 ticks / 45 seconds per run; at most
16 cases / 32 runs / eight seeds per case / 300 seconds per suite. Cancellation
terminates the child player and preserves partial evidence. The pre-cleanup
battle observer is optional diagnostics and is outside saved game state.

Arbitrary Lua/condition reachability, world navigation, later party variations,
arbitrary checkpoint-start scenarios and broad balance remain **UNKNOWN**.
The pass makes no new DOS-fidelity or complete-tabletop-rule claim. AI5
protected content, richer change review and live sessions remain proposed.

## Discovery and mission checks — archived pause, 2026-10-18

The pending checks below were completed in the 2026-10-19 result above. This
section records the earlier pause rather than current work remaining.

Focused tests: **29/29 PASS** (14 existing authoring, 8 catalogue, 7 mission
analysis), plus **18/18 Unit Library PASS**. The private-display authoring GUI
journey passes with catalogue weapon search, original sprite preview, metadata
form, tagged tile picker, existing batch Undo/stale checks and normal Play.
Native authoring/player-analysis tools build with the system toolchain and two
jobs. Relay Contract lint reports no findings across two maps and 4,248 reached
compact-formation positions. Reference guard: **1,287 entries unchanged**.

The expanded seed/hold/retreat/suite paths, newest Check mission GUI action,
full regressions and Windows checks are **PENDING**, not covered by the older
completed results below. See the [handoff](AI_AUTHORING_HANDOFF.md) for exact
resume work and commands.

## AI authoring first pass — 2026-10-18

**VERIFIED** at implementation commit `4f1ff6f`: API v1 inspection and
transactional editing over the shared editor document; compiled C capability
limits; schema corrections for sprite action
tracks, tile dimensions/pixel case, services, objectives and person artwork.
Command descriptors generate the reference and batch/scenario schemas.

- Native build: `env PATH=/usr/bin:/bin cmake --build build -j2` passes.
  The inherited Conda linker could not read host `.relr.dyn` sections; the
  documented system toolchain succeeded. No compiler configuration was changed.
- `python3 -m unittest discover -s tests -p 'test_*.py'`: **188/188 PASS**, 17.67 s.
  Fourteen authoring tests cover read-only/headless inspection, dry runs,
  connected batches, invalid references/capacities, cancellation, scope,
  stale disk/document revisions, human paint, Undo/Redo, durable request retries,
  interrupted saves, schemas, construction details, planets, image/Lua imports,
  scenario failure reports and deterministic package reproduction.
- `ctest --test-dir build --output-on-failure`: **73/73 PASS**, 44.41 s,
  including the original campaign and Last Beacon contract routes.
- `python3 tools/native_smoke.py --editor-authoring-only`: **PASS** on isolated
  Linux Xvfb. Real mouse painting on a building, summary export, menu-invoked
  command-file application, one-step Undo/Redo, stale revision refusal,
  save/reopen and normal SDL Play are exercised. Screenshot:
  `work/editor-authoring.png`. Tk remains outside headless imports.
- Relay Contract: 99 recorded authoring commands create 2 maps, 29 events,
  editable constructions/patterns and the imported Phoenix Hawk/Trebuchet/Jenner.
  Its normal 39-step route passes in **1,701 ticks**. Independent headless run:
  **0.164 s**, with real combat, repair no-op/no charge, 4,000-credit payment,
  repeat-payment refusal, objective completion and save/reload. Report:
  `work/authoring/relay-route-01/report.json`; frames and replay accompany it.
- Full-map preview generated through the shared tile decoder and visually
  inspected alongside the player's frame: `work/authoring/depot.png` and
  `work/authoring/relay-route-01/step-006.png`. This verifies this map rendering
  path, not all collision or arbitrary mission reachability.
- Memory/timing fixture: a disposable copy of the user's 128-image Last Beacon,
  applying 100 event-text patches as one saved batch: **0.544 s** for apply,
  **0.70 s** total process elapsed, **36,712 KiB** peak RSS (`/usr/bin/time`).
  The batch retains one Undo snapshot. This is a declared local fixture, not
  a maximum-size campaign benchmark or a hardware-independent guarantee.
- Windows cross-build: `btp-project`, `btp-author-playtest`, `btech-port` pass
  with **two** compiler jobs. `python3 tools/windows_check.py --ctest -R
  '^authoring-relay-contract$'`: **1/1 PASS** under isolated Wine, 3.24 s,
  including combat and exact save/reload. Native Windows Python/Tk and writer
  locking are **UNKNOWN**; Wine's C test does not establish those results.
- Reference guard: **1,287 entries unchanged** against
  `work/reference-before-map-construction.json`. The test-time Last Beacon
  baseline matched `bed75e9`; authoring checks used disposable copies. Later
  artwork/map edits found in its working tree were left untouched and unstaged.

The C loader remains the semantic authority. Schema checks are structural;
they do not prove route reachability, animation frame references, budgets that
interact, or arbitrary Lua behavior. Broader discovery/testing is recorded in
the bounded pass above; AI5 live sessions/protected review remain later work.
This original scenario uses the
ordinary runtime initial RNG state; it is not a multi-seed balance study.
No new DOS fidelity or tabletop-rule claim is made by the authored demo.

Further execution details and reproducible commands are in the
[author guide](AI_AUTHORING_GUIDE.md) and [recorded recipe](../examples/authoring/README.md).

## Last Beacon user revision and AI authoring plan — 2026-10-18

The user requested committing their revised Last Beacon and recording a plan
for AI authoring while preserving the editor. Commit `bed75e9` contains exactly
the supplied `adventure.json`, `graphics.json` and `EDITOR.json`; no generator
or content repair was applied. It retains construction sets, footprints, pixel
layers and tile provenance as well as the playable map graphics.

**VERIFIED in this increment:**

- `build/btp-project validate examples/battletech-demo`: valid, 19 unit
  definitions, 29 weapons, three maps and 54 event nodes. Content fingerprint:
  `4c251fa7411d3179b45e853f943e06ffa172a4602ff359f2da4bda71259d23cb`.
- `ctest --test-dir build -R '^battletech-demo-contracts$' --output-on-failure`:
  **1/1 PASS**, 0.87 s. This exercises the existing complete contract route and
  its saved progression on the revised maps.
- All 40 local links in the new plan resolve, and all eight milestones have
  completion gates. `git diff --check` passes.
- Reference guard: **1,287/1,287 entries unchanged** against
  `work/reference-before-map-construction.json` (content, mode and mtime).

The [AI authoring plan](AI_AUTHORING_PLAN.md) records scope, dependencies,
acceptance tests and compatibility requirements for eight future milestones.
It does not implement their API, CLI, new mission hooks or review controls.
Full native/Python/platform/GUI suites were not rerun for the planning document;
their preceding results remain recorded below. Validation and the route test
do not establish a new side-by-side visual or platform verification.

## Authored terrain animation — 2026-10-18

The original terrain renderer explicitly forced frame zero for every authored
tile. **VERIFIED:** authored `chi:land` now uses the shared original substitution
for slots 87–91, 105–107, 111 and 113. The user's current demo references 106,
107, 111 and 113 directly, so these require no project migration. The destroyed
bank stays static. The existing [original execution evidence](M3C_PROGRESS.md#map-electricity)
establishes the source frames; no new DOS hardware-timing claim is made.

- Native build passes using `env PATH=/usr/bin:/bin cmake --build build -j2`.
  The initial shell PATH selected an incompatible Conda linker; using the
  system tools resolved it without changing dependencies or project settings.
- `ctest --test-dir build --output-on-failure`: **72/72 PASS**, 44.53 s,
  `work/tile-animation-native-tests.log`. Sprite/render checks now exercise
  every logical tick across two authored CHI cycles, unchanged collision,
  static destroyed tiles, custom tile timing in CHI and independent views,
  and the existing default duration. Existing saved-clock checks still pass.
- `python3 -m unittest discover -s tests -p 'test_*.py'`: **174/174 PASS**,
  17.048 s, `work/tile-animation-python-tests.log`. Added checks cover original
  decoder mappings, complete animated Clone/Edit, filtered bulk-copy Undo,
  timing save/reopen, default duration, stale preview cache removal and rejected
  malformed transport/timing fields. Both C loader and JSON schema describe the
  optional tile-only `frame_ticks` property.
- `python3 tools/native_smoke.py --editor-tile-animation-only`: **PASS**.
  Actual Tk map/chooser images cycle automatically, Pause stays frozen, source
  banks remain distinct, and previewing creates no dirty/Undo changes.
  Animated-only selection, badges, filter memory, copied frames, duration/frame
  editing and save/reopen pass. Building/Wall/Road previews reuse the live image
  without geometry changes; closing cancels the timer.
- `--editor-play-tile-only`: **PASS** with animations enabled, including
  asynchronous correction/retry, startup diagnostics, real player launch/Stop,
  surrounding-tile editing and all three construction-context workflows.
- `--editor-usability-only`: **PASS**, including shared Undo/recovery, save
  correction/retry, actual Play/Stop and 100/150/200% interface scaling. The
  larger fixture's longest heartbeat was 36.8 ms, peak RSS 89.6 MiB. These are
  bounded regression measurements, not performance guarantees for every map.

Screenshots: `work/editor-animated-map.png` and
`work/editor-animated-tile-picker.png`. Checks use disposable projects. Old
single-frame owned copies cannot recover missing frames automatically; cloning
their animated source again preserves the new complete loop. Native Windows
and macOS GUI timing remain **UNKNOWN**.
Reference guard: **1,287/1,287 entries unchanged** against
`work/reference-before-map-construction.json`. The user's pre-existing demo
changes remain unmodified and outside these commits.

## Play retries and contextual tile editing — 2026-10-18

The user's saved demo validates successfully. A basic corrected-entrance retry
already launched, but Play did not reject stale validation results, old Problems
persisted after success, and player startup failures were reported only as an
ended session. The exact earlier interactive failure is **UNKNOWN**; the
following controlled correction/failure paths are **VERIFIED**:

- `python3 tools/native_smoke.py --editor-play-tile-only`: blocked entrance
  rejection followed by correction, direct toolbar Play of unsaved data,
  corrections during validation, stale-success rejection, cleared Problems,
  real player startup errors/logs, retry and Stop. Snapshot coordinates match
  the current draft while the original on-disk project stays untouched.
- The same journey right-clicks a visible map overlay, edits the centre of its
  3 × 3 surroundings, rejects neighbour writes, exercises zoom/scroll, shared
  artwork, Undo/Redo and save/reopen. Building/Wall/Road preview editing and
  cloning preserve the actual clicked context and the original cloned artwork.
- `python3 -m unittest discover -s tests -p 'test_*.py'`: **169/169 PASS**,
  16.607 s (`work/editor-play-tile-python-tests.log`). Added model checks cover
  both map formats, transparent overlays, map/jigsaw edges, shared draft art,
  every projected construction cell and unused/removed preview parts.
- Existing `--editor-usability-only`, `--world-art-editor-only`,
  `--map-construction-only` and `--editor-canvas-only`: **PASS**. This includes
  recovery, background save failure/retry, real SDL Play/Stop, sprite input,
  new/edit/clone jigsaw tiles and identical constructed-map SDL/headless frames.
  Existing pointer tests now target the editable centre tile and use Shift with
  map right-drag erasure; ordinary right-click opens the context menu.

Evidence: `work/editor-tile-neighbours.png` and
`work/editor-{building,wall,road}-tile-neighbours.png`. Reference guard confirms
**1,287 entries unchanged** against `work/reference-before-map-construction.json`.
These checks use disposable projects, preserve the user's demo files, and do
not require a C engine rebuild. Native Windows/macOS Tk remains **UNKNOWN**.

## Visible tile painting — 2026-10-18

**VERIFIED:** a read-only inspection of the user's demo found a base water tile
hidden by an overlay. Generated buildings used ordinary overlay tiles while
the default brush targeted Base; marker label hit testing also took priority
over Paint. The updated default edits the contributing visible layer per cell,
and marker dragging requires Move markers.

- `python3 -m unittest discover -s tests -p 'test_*.py'`: **164/164 PASS**,
  16.185 s (`work/editor-paint-python-tests.log`). Six added regressions cover
  both row formats, stacked/transparent layers, visible flood boundaries,
  erase, explicit underpainting, rectangle/paste and painted construction
  details through rebuilding, atomic Undo and save/reopen.
- `python3 tools/native_smoke.py --editor-paint-only`: **PASS**. Real palette
  clicks leave construction mode; water paints roofs and ground; drafts remain
  uncommitted until release; Fill, explicit layers, outside-overlay guidance,
  footprint extension, Cut/Paste, marker-label painting, Move markers,
  Playtest start visibility and world/city brush boundaries all pass.
  The result validates with the C loader and reopens with matching metadata.
- Existing `--editor-visual-only`, `--map-construction-only`,
  `--world-art-editor-only` and `--editor-canvas-only`: **PASS**,
  including marker drags using the dedicated tool, CHI graphics, construction
  patterns, saved footprints, recovery and matching SDL/headless frames.

Evidence: `work/editor-painted-building.png` and the existing construction
captures. Reference guard verifies **1,287/1,287 entries unchanged** using
`python3 tools/reference_guard.py verify --manifest work/reference-before-map-construction.json`.
User demo files are not modified by these checks. No C engine change
or rebuild is needed; the player already composes these tiles and collisions.

## Canvas zoom and visible tools — 2026-10-18

**VERIFIED:** `python3 tools/native_smoke.py --editor-canvas-only` exercises real
Tk widgets on a private display and disposable Beacon project:

- Ctrl+Button-4/5 and Ctrl+MouseWheel, accumulated partial wheel deltas, ordinary
  wheel isolation, pointer anchoring, editable percentages, bounds, invalid and
  incomplete input, Escape restoration and navigation restoration.
- All local-map tool buttons, selected-state changes from clicks and shortcuts,
  contextual construction settings, narrow/wide layouts and 100/150/200% scale.
- Map selection after zoom, graph node dragging at 75%, Fit synchronization,
  world redraw after repositioning, jigsaw tile painting, construction footprint
  painting, and tile/sprite pixel editing with Undo.
- Zoom leaves project files and revision unchanged. Save/validation and callback
  teardown pass. Screenshot: `work/editor-canvas-map.png`.

`python3 -m unittest discover -s tests -p 'test_*.py'`: **158/158 PASS**, 16.132 s
(`work/editor-canvas-python-tests.log`). The initial run exposed Unit Library
preview generation borrowing the edited demo's map and missing its owned tile
art. Previews now generate a neutral range, with a regression for schema-2,
custom-tile and world edits in the template. The user's demo files are untouched.

Existing `--editor-visual-only`, `--world-art-editor-only`,
`--map-construction-only` and `--editor-usability-only` journeys pass, including
actual CHI tile decoding, marker movement, artwork/frames, recovery, shared
saves and isolated Play/Stop. Direct box/cross/courtyard/mixed-height/wall
drawing and saved footprint reshaping still pass, with matching SDL/headless
output. Large test gestures use the zoom dropdown to fit a small map dock.
Reference guard: **1,287/1,287 unchanged** using
`python3 tools/reference_guard.py verify --manifest work/reference-before-map-construction.json`.
No engine changes or rebuild. Native Windows/macOS wheel interaction and
physical high-resolution pointing devices remain **UNKNOWN**; the MouseWheel
input path is generated under Linux Tk, not verified on Windows hardware.

## Direct footprint drawing — 2026-10-18

**VERIFIED:** the map construction controls draw new footprints from a tile
style. The style designer's demonstration shape is no longer the map brush.

| Check | Actual result |
| --- | --- |
| Python suite | **157/157 PASS**, 15.906 s, including five new drawn-construction cases |
| Footprint model | Box, extended cross, erased hole, mixed heights, three-story courtyard and connected wall; 32-story projection; map-edge rejection is atomic |
| Persistent objects | Footprints/heights and their generated overlays save/reopen; subsequent edits replace one overlay; removing all footprint cells reveals the untouched ground |
| Preservation | Existing styles retain their demonstration footprint; newly needed parts join the style; manually painted layers are rejected for rebuilding rather than overwritten |
| Actual Tk drawing | Pointer-driven rectangle, multiple-stroke cross, right-drag erasure, raised section, courtyard with width 2, and connected three-story wall; live preview changes no committed game data |
| History/recovery | One Undo per stroke includes art/style/object changes; fresh workspace restores unfinished map drawing and edits saved footprints without duplicate overlays |
| Actual player | The newly drawn courtyard's SDL and headless frames and state digests match |
| Existing GUI journeys | Visual tile picker and remembered views, ordinary map/marker editing, workspace tab Close, shared history, event drafts, recovery, background saves and Play/Stop pass |
| References | **1,287/1,287 unchanged**; existing user edits in the BattleTech demo are left unstaged |

Commands: `python3 -m unittest discover -s tests -p 'test_*.py'`,
`python3 tools/native_smoke.py --map-construction-only`,
`python3 tools/native_smoke.py --editor-visual-only`,
`python3 tools/native_smoke.py --editor-usability-only`, and the reference guard
command below. The construction GUI journey now also runs
`tools/drawn_construction_smoke.py` on a disposable map with clear arrival points.

Local evidence: `work/drawn-construction-{box-preview,cross-and-heights,three-story-courtyard,wall,reopened-and-reshaped}.png`
and `work/drawn-construction-{player,headless}.ppm`. Native Windows Tk remains
**UNKNOWN**. The C engine was unchanged and not rebuilt; the native CTest results
below are earlier milestone verification.

## Map construction and tile workflow — 2026-10-18

Implementation milestone: `9bc57ae`, followed by usability/provenance verification
and the [updated authoring guide](M5_WORLD_ART_EDITOR.md#buildings-walls-and-roads).
Tests use disposable project and settings directories; the existing user's
`examples/battletech-demo/adventure.json` edit is preserved. No engine source or
original resource changed.

**Preview picker follow-up — VERIFIED:** building, wall and road designers now
offer explicit Project tiles / All tiles choices with an optional sheet filter.
`--editor-visual-only` passed against both real CHI sheets: automatic registration
and assignment use one Undo, repeated choices reuse definitions, same-numbered
graphics from different sheets remain distinct, Cancel leaves data unchanged,
and saved assignments survive reopening. The controls fit at 560×410.
`test_map_construction.py` passed
**11/11**, including aggregate sheet cloning and hidden-source filtering;
`--map-construction-only` also passed the workspace/recovery/SDL journey.
Reference verification remains **1,287/1,287 unchanged**. Screenshots are local
`work/editor-graphics-construction-{building,wall,road}.png`. The full-suite and
native results below are from the preceding construction milestone, not reruns
for this picker-only change.

**Map placement and browsing memory follow-up — VERIFIED:**

- `--editor-visual-only`: independent Project tiles / All tiles / filtered-sheet
  selections and both scroll offsets survive switching and a fresh editor
  reading preferences from disk. Remembering navigation changes no game file
  or Undo entry. Existing tile registration/assignment checks still pass.
- `--map-construction-only`: visible Construct controls place a saved building
  and three-storey wall, undo/redo a placement, create a road design and draw
  connected junctions. All design types reappear after reopening; selecting
  Building/Road in Tool arms their saved designs. Recovery and matching
  SDL/headless state and frames still pass.
- `--editor-usability-only`: right-click **Close** closes the captured tab even
  after selection changes, leaves other tabs open and preserves the reusable
  map controller. Existing unsaved-edit cancellation, recovery, background-save,
  100/150/200% layouts and isolated Play/Stop journeys pass.
- **11/11** targeted construction tests pass. **1,287/1,287** reference entries
  remain unchanged. The engine was not changed or rebuilt in this follow-up.

Local screenshots: `work/map-construction-map-tools.png` and
`work/editor-graphics-remembered-position.png`. Full-suite numbers below remain
the earlier milestone results.

| Check | Actual result |
| --- | --- |
| Full Python suite | **151/151 PASS**, 15.824 s |
| Native CTests | **72/72 PASS**, 44.50 s, existing build |
| Construction model | PASS: concave cross corners, height projection, wall height bounds, road endpoint/cross junctions, layer isolation, whole-block bounds and rollback |
| Tile management | PASS: actual original 250-tile sheet bulk-cloned to independent RGBA images; collision defaults retained; C validation and one-step Undo restore the source project |
| References and patterns | PASS: referenced part deletion needs replacement; replacement updates templates/patterns; export/import remaps IDs and retains tile origins through repeated cloning |
| World creation | PASS: visible Create world action at 100/150/200% scaling, 128×128 jigsaw defaults, local maps placed as cities, player validation; long scrolling form keeps its actions visible |
| Construction GUI | PASS: stepped cross building, three-storey wall, auto-connected road strokes, preview-cell clone/edit, whole-building overlay placement and invalid edge-paste rejection |
| Terrain and jigsaws | PASS: local cut/Undo/paste, world selection/cut/paste, jigsaw line drawing, context New tile and saved jigsaw pattern |
| Persistence and recovery | PASS: artwork/templates/patterns save and reopen; a fresh workspace restores unfinished height painting and invalid footprint form input, then saves corrected work |
| Actual game output | PASS: constructed building appears in SDL; its saved state digest and full 320×200 frame exactly match the headless renderer |
| Existing GUI checks | PASS: original decoded tile chooser/marker drags; world/art/sprite/planet workflows; workspace drafts, errors, navigation, recovery, shared history and isolated Play/Stop |
| References | **1,287/1,287 unchanged**, content/mode/mtime against `work/reference-before-map-construction.json` |

Screenshots confirm that complete previews and their actions remain accessible.
Construction presets are authored conveniences; these tests
do not claim that their artwork is pixel-identical to original game buildings.

Run the checks:

```sh
python3 -m unittest discover -s tests -p 'test_*.py'
ctest --test-dir build --output-on-failure
python3 tools/native_smoke.py --map-construction-only
python3 tools/native_smoke.py --editor-visual-only
python3 tools/native_smoke.py --world-art-editor-only
python3 tools/native_smoke.py --editor-usability-only
python3 tools/reference_guard.py verify --manifest work/reference-before-map-construction.json
```

Local evidence: `work/map-construction-{create-world,building,wall,roads,patterns,jigsaw,tile-browser,saved}.png`
and `work/map-construction-{player,headless}.ppm`. A PNG conversion of the player
frame is `work/map-construction-player.png`. The original-sheet screenshots and
copied original tiles remain local test artifacts, outside Git.

**UNKNOWN:** native Windows Tk interaction and physical multi-monitor behaviour.
The existing Wine engine results below are prior verification, not a new run
of the Python editor. No new Windows package was produced for this increment.

## Editor workspace UI5 — 2026-10-18

The [workspace guide](EDITOR_WORKSPACE.md) describes the implemented UI1–UI5
flows. All destructive/recovery tests use temporary project, library and editor
state directories. The user's existing demo edit is preserved.

| Check | Actual result |
| --- | --- |
| Full Python suite | **141/141 PASS**, 15.83 s |
| Native build and CTests | **72/72 PASS**, 44.48 s; build capped at two jobs |
| Windows cross-build and Wine CTests | **72/72 PASS**, 271.47 s; separate two-job build and private Wine prefix |
| Workspace usability | PASS: visible errors, raw-draft rollback, tab reuse, navigation, shared art history, project save/reopen and layout persistence |
| Background save integrity | PASS: edit during validation writes nothing; edit during durable write stays unsaved; simulated disk-write failure preserves disk/current work and permits retry |
| Recovery | PASS: fresh-session invalid unit/action fields, layered art and event text; missing source restored into a separate copy; baseline conflict rejected by model test |
| Library scopes | PASS: asynchronous load, same-ID project/design independence, partial Save All, library art/field recovery, real SDL design preview, coordinated dependent-tab close |
| Existing GUI journeys | PASS: roster, map/events, decoded original graphics and marker drags, worlds/art/sprites, library/launcher and construction-kit services/checkpoints |
| Window-manager interaction | PASS under isolated **KWin/Xvfb/DBus**: invalid-field focus, transient dialog stacking, real file-chooser cancellation/grab restoration, minimize/restore |
| Scaling | Captures inspected at **100/150/200%**; compact menus, wrapping toolbars and scrollable palettes/forms keep controls reachable |
| Play/Stop | PASS: real SDL private-snapshot launch, process-specific Stop, cancellation of preparation leaves unrelated jobs running |
| Linux package | PASS: bundled launcher/workspace, PNG round trip, validator and SDL player run from `/tmp` using the kit's runtime |
| Windows package | Created successfully with player/SDL DLLs and the workspace modules; requires installed Python/Tk/Pillow. Native Tk execution remains UNKNOWN |
| References | **1,287/1,287 unchanged**, including content, mode and mtime, against `work/reference-before-editor-usability.json` |

The native engine was not changed by this UI refactor. The full native and
Windows/Wine suites form an integration check; repeated C rebuilds and campaign
playthroughs were not used for each presentation adjustment. Earlier sanitizer
results remain in the preceding milestone record rather than being claimed as
a new UI5 run.

Performance was measured with a 10 ms Tk heartbeat while taking a detached
validation snapshot. The Beacon-derived ordinary edit gave initial feedback in
**8.9 ms**, with a longest heartbeat gap of **25.3 ms**. The larger declared
fixture contains **200 units, 16 maps, 256 events and 1,024 extra images**
(2,928,194 package bytes): feedback **34.3 ms**, validation completion **121.7 ms**,
longest heartbeat gap **34.4 ms**, process peak/current RSS **89.2 MiB** after the
full multi-journey test. This meets the proposed 100 ms feedback/500 ms progress
targets on these fixtures. It does not establish those bounds for every author
project, atlas size or original-resource extraction. Linux memory uses
`/proc/self/status` VmHWM/VmRSS; inherited pre-exec resource counters are excluded.

UI5 implementation commit: `283da27`. The packages are
`work/releases/ConstructionKit-ui5-linux` (**2,087 inventoried files**) and
`work/releases/ConstructionKit-ui5-windows` (**877**). Every recorded size/hash
matches; private work, reference trees, library working copies and game saves
are excluded. The Linux kit bundles Python 3.13, Tk 8.6, Pillow and SDL; this
host's bundle requires glibc 2.42+, X11 and system fonts. Windows output includes
no Python runtime. These local packages capture the implementation commit;
this subsequent documentation update records their actual verification.

```sh
python3 tools/delivery.py --output work/releases/ConstructionKit-ui5-linux
python3 tools/delivery.py --platform windows --output work/releases/ConstructionKit-ui5-windows
python3 tools/native_smoke.py --delivery-only work/releases/ConstructionKit-ui5-linux
```

Reproduce the new checks:

```sh
python3 -m unittest discover -s tests -p 'test_*.py'
python3 tools/native_smoke.py --editor-usability-only
python3 tools/native_smoke.py --editor-library-workspace-only
python3 tools/native_smoke.py --editor-focus-only
python3 tools/native_smoke.py --editor-benchmark-only
python3 tools/native_smoke.py --editor-visual-only
python3 tools/windows_check.py --ctest
python3 tools/reference_guard.py verify --manifest work/reference-before-editor-usability.json
```

Local visual evidence: `work/editor-workspace.png`,
`work/editor-workspace-sprite.png`, `work/editor-workspace-graph.png`,
`work/editor-scale-{100,150,200}.png`, `work/editor-kwin-focus.png` and
`work/editor-performance.json`. These are generated local evidence, not
redistributed original-game assets. `--editor-benchmark-only` measures a fresh
process and replaces the performance JSON with that run's results.

**UNKNOWN:** native Windows Python/Tk interaction and physical multi-monitor
behaviour. KWin inside a private display verifies real window-manager policies,
but does not establish all desktop/monitor configurations. On native Windows:

1. Run `ConstructionKit.cmd` and `py -3 tools/runtime_probe.py` using installed
   Python/Tk/Pillow, or the kit's supplied full Python installation.
2. Create a Beacon-template copy; edit a unit and its sprite, open a map and an
   event, then save/reopen. Confirm shared Undo and independent library saves.
3. Submit invalid ammunition/animation fields; cancel a file chooser and an
   unsaved close. Check visible errors, keyboard focus and retained input.
4. Exercise View's 100/150/200% scales, keyboard-only navigation, minimize/restore
   and moving between available monitors. Reset layout after removing a monitor.
5. On the disposable copy, interrupt the editor with an unsaved invalid field
   and art change; reopen and recover them. Run/stop a playtest and verify the
   editor still has its work and ordinary save files remain intact.

## Editor UI4 — 2026-10-18

**VERIFIED (Linux private display / real shared validator):**
`python3 tools/native_smoke.py --editor-usability-only` passes the existing
ownership/workspace journeys and a new fresh-session recovery journey. Shared
artwork Undo/Redo restores layers; recovery restores invalid mass and animation
fields, unfinished dialogue and layered art without altering package files.
Correcting the fields then saves and retires the recovery record.

`python3 -m unittest discover -s tests -p test_editor_safety.py` passes three
data-integrity checks: grouped history/rollback, referenced-weapon replacement,
and recovery refusal after an external baseline change. Existing editor-model
tests also pass (7). Native Windows GUI behaviour is still **UNKNOWN**.


## Editor usability UI1

`python3 tools/native_smoke.py --editor-usability-only` passes real Tk checks for
inline invalid ammunition/action input, modal ownership, cancel-close, saving
unapplied artwork and rollback of both document changes and invalid field text.
The existing construction-kit and library-editor GUI journeys also pass, as do
7 editor-model and 17 unit-library tests. This is private-display Linux evidence;
real window-manager stacking and native Windows focus remain later checks.

Library saves prepare a fresh validated temporary baseline before the durable
library write, retaining revision-conflict detection and preserving drafts when
validation fails. The new reference baseline contains 1,287 entries in
`work/reference-before-editor-usability.json`.

The UI2 extension of the same regression opens roster, map, graphics, pixel,
event graph and objective views inside a single Tk window, checks tab reuse,
Back/Forward, saves unapplied artwork and persists the layout. Screenshot:
`work/editor-workspace.png`. The existing launcher/library workflow continues
to pass after the editor entry point switches to the workspace.

UI3 extends that journey to verify that editing a unit sprite creates no map
editor, Back restores the selected map, event-inspector text saves correctly,
and Cancel preserves unfinished inspector fields. The construction-kit and
world-art GUI journeys pass. Two graph tests cover loops, disconnected events,
deterministic non-overlapping placement and bounded neighbour selection.
Screenshots: `work/editor-workspace-sprite.png` and
`work/editor-workspace-graph.png`.

## Construction Kit five-milestone verification — 2026-10-18

- Linux build: two jobs; **72/72 CTests** (44.51 s), **136/136 Python tests**
  (15.88 s). The strengthened action-duration/one-cue test passes separately.
- **9/9 ASan/UBSan/LeakSanitizer checks** (0.86 s) cover authored animation,
  services, vehicles, independent game, formation, event continuations, project
  loading, combat pacing and save integrity. The sandbox initially prevented
  LeakSanitizer's process inspection; the same checks passed outside tracing.
- Windows cross-build succeeds. The same **9/9 engine checks pass under Wine**;
  seven Windows SDL screens (town, overview, inspection, planet, combat, victory,
  depot) match headless state/pixels and pass F5/F9 continuations.
- Linux Tk workflows pass for service/quest graphs, checkpoints and flags,
  building stamps/formation overlays, layered pixel editing and named actions.
  The Unit Library workflow passes unit/sprite edits, per-character infantry art,
  import/export, undo/redo, launcher start/resume and Original/Updated startup.
- The bundled Linux interpreter runs the real launcher, roster/map editor,
  PNG round trip, C validator and SDL player from outside the checkout. System
  Python/Tk/Pillow are not used by that packaged invocation.
- All **1,287 reference entries** match `work/reference-before-editor-five.json`.
  The existing user's demo terrain changes remain uncommitted and untouched.

Logs: `work/editor-five-native.log`, `work/editor-five-python.log`,
`work/editor-five-windows.log`, and `work/editor-five-sanitize-outside.log`.
The initial traced sanitizer failure remains separately recorded.

```sh
python3 tools/native_smoke.py --construction-kit-only
python3 tools/native_smoke.py --library-editor-only
python3 tools/native_smoke.py --windows --vehicles-only
python3 tools/native_smoke.py --delivery-only work/releases/ConstructionKit-linux
```

See [delivery bounds and native Windows probe](CONSTRUCTION_KIT_DELIVERY.md).
**Native Windows Tk remains unverified.** Windows output requires installed
Python/Tk/Pillow unless the packager supplies a full Windows Python tree. Linux
runtime bundles require compatible glibc, X11 and system fonts; they are not an
all-distributions packaging guarantee.

## Unit Library and desktop launcher

The [Unit Library/launcher guide](UNIT_LIBRARY_AND_LAUNCHER.md) records the
implemented workflows, source/adaptation distinctions and remaining bounds.

### Classic catalogue and original animation defaults — 2026-10-18

- **126/126 Python tests**, 14.66 s.
- **17/17 library cases** with the ASan/UBSan/LeakSanitizer C validator,
  14.99 s; the gameplay subprocess remains the ordinary headless player.
- Every one of the **25 new mechs** initializes with its specified mass,
  movement and sprite bit, enters real computer-controlled combat and fires
  player weapons during a bounded 1,800-tick scenario. These check adapter
  functionality, not tabletop combat parity or full battles for every chassis.
- All 25 import together with shared dependencies; a game starts/saves with
  new King Crab/Spider units. Armour, weapons, heat sinks, ammunition splitting
  and specific source adaptations have regression coverage.
- Original-infantry reference preview/edit/export/import and rejection by
  independent projects, one-time migration, edited-stat preservation, owned-art
  preservation and idempotent seeding pass. The catalogue seeds without a cache.
- Linux Tk/SDL library smoke passes, including exact decoded-frame comparisons
  for Locust, red Stinger, cached Jenner and infantry, plus the prior editing,
  launcher, quicksave and clean-entry workflows.
- The Windows C validator under Wine accepts `mech-library 1.0.0` with
  **25 mechs / 16 weapon definitions**. No C runtime rebuild was required.
- **1,287/1,287 reference entries** remain unchanged against
  `work/reference-before-library-expansion.json`; the existing user map diff
  remains outside this work. The user's 57-entry library was backed up to
  `work/unit-library-before-classic-20261018` and updated to 82 entries.

Source records are pinned/hashed in `content/catalogues/mechs/sources.json`.
No live downloads are used by the tests or normal library population.

### Earlier launcher milestone

| Milestone check | Result |
| --- | --- |
| Full Python suite | **120/120**, 5.25 s |
| Focused native gameplay | **4/4**, 1.07 s |
| Library tests with ASan/UBSan/LeakSanitizer validator | **11/11**, 2.44 s |
| Windows/Wine exporter and validator | Original seven-model export validates |
| Linux library/editor/launcher GUI | Editing, imports/exports, sprites, new hovercraft, revisions, cancel-close, Undo/Redo, save/reopen/export and minimum layout pass |
| Linux SDL from launcher | Imported-vehicle project starts and resumes a real F5 save; Original and Updated start at their normal logos |
| Portable executable entry | Starts from a different directory with clean system Python |
| Existing world/art/sprite GUI workflow | Pass |
| Reference directories | **1,287/1,287** unchanged against this turn's snapshot |

The four native suites are `vehicles-multiple-planets`,
`battletech-demo-contracts`, `authored-adventure-continuations` and
`authored-project-content`. The eleven new Python cases exercise editable
revisions/stale windows, variants, dependency closure/equipment, imported vehicle
play, shared-weapon conflicts, invalid/import-dependency rollback, attribution
history/export, free infantry identities, independent-to-CHI sprites, original
blueprint export and launcher save namespaces. Metadata-only changes retain the
same game namespace. The UI also checks that closing a library respects cancelled
unsaved unit edits. Screenshots: `work/unit-library.png`,
`work/btechport-launcher.png`.

LeakSanitizer refuses the sandbox's tracing environment; the eleven-validator
run passed outside that sandbox with leak checking retained. The original-unit
tool is the only new C execution path; native and MinGW builds used two jobs,
one platform build at a time. Existing C runtime/save semantics are unchanged.
The application build helper also configures and builds its three targets.

```sh
python3 -m unittest discover -s tests -p 'test_*.py'
python3 tools/native_smoke.py --library-editor-only
python3 tools/native_smoke.py --world-art-editor-only
env BTP_PROJECT_TOOL="$PWD/build/sanitize/btp-project" \
  python3 -m unittest discover -s tests -p test_unit_library.py
```

The historical reference guard still has the previously documented external
Git-config metadata drift; this increment changed neither tree nor the baseline.
Native Windows Tk, file associations, desktop security prompts and physical
audio are outside these checks. Linux Tk/SDL and Windows C/Wine results are
reported separately.

## Sprite workflow and BattleTech-demo vehicles

The [dedicated sprite editor](SPRITE_EDITOR.md) adds direction/pose labels,
thumbnails, next/previous navigation, independent animation preview, frame
copy/paste and preview-only onion skin. The original shared mech/character gaits
and new 32-image per-unit layouts are distinguished explicitly.

Fresh checks for this follow-up:

- **109/109 Python tests**, 4.20 s, including six new sprite cases.
- **3/3 focused native suites**: vehicle/planet rules, authored formation and
  the BattleTech demo. The expanded demo test also passes after adding stock
  checks for all ten vehicles, an ordinary grouped-menu Skulker purchase,
  assignment to Cole, field movement and entry into mixed mech/vehicle combat.
- **Linux Tk world/art workflow passes**: both sprite entry points, direction
  and thumbnail navigation, copies/pastes/undo/redo, separate playback, timer
  cleanup, character aliases, scrolling, staging, Apply/discard and save/reopen.
- **15/15 Linux SDL demo screens** pass F5/F9 with identical resumed headless
  state/full-frame pixels. These include vehicle purchase, field and combat.
  The complete original two-contract demo route still reaches its final payment.
- New-project/export/reimport preserve all 19 definitions, vehicle artwork and
  `VEHICLE-SOURCE-README.md`. Existing hand-edited demo maps, tile choices and
  entrance coordinates were compared with the pre-change copy and preserved.

Screenshots inspected: `work/sprite-editor.png` and
`work/adventure-vehicle-{purchase,field,combat}.png`. The demo is version 1.1.0;
its changed package fingerprint requires a new demo game. Both reference trees
match the 1,287-entry snapshot taken before the demo update; the older historical
guard's pre-existing Git metadata qualification below still applies.

No C runtime or save format changed in this follow-up. Native Windows Tk remains
unverified, and Windows/Wine was not rerun for this Python UI/data change. The
preceding broad native/Wine/sanitizer results below are historical checks.

## World, art, vehicles and planets

The [world/art guide](M5_WORLD_ART_EDITOR.md) and
[vehicle/planet guide](M5_VEHICLES_AND_PLANETS.md) describe this new authoring
increment and its approximation boundaries.

| Check | Result |
| --- | --- |
| Native CTest regression suite | **70/70**, 44.03 s |
| Python tool/editor regression suite | **103/103**, 4.20 s |
| Focused Windows/Wine CTest | **9/9**, 28.29 s |
| Focused ASan/UBSan/LeakSanitizer | **9/9**, 0.69 s |
| Python world/art/unit tests with sanitized C tools | **15/15**, 2.01 s |
| Linux Tk | Roster, map/events, original tile/marker and world/art workflows pass |
| Vehicle SDL held screens | **7/7 Linux and 7/7 Windows/Wine**, F5/F9 and full state/pixel comparisons |

The later vehicle checkpoint expansion and Vedette bow-machine-gun correction
were checked again through the vehicle sanitizer suite and both SDL platforms.
The full C suite was not repeatedly rerun for these data/test-only refinements.
Builds used two jobs, with only one platform build running at a time.

The vehicle C scenario follows ordinary movement/entrance actions through two
planets at identical city coordinates, runs an actual three-versus-two battle
with computer orders, returns and buys a vehicle. Saves are round-tripped during
travel, combat, results and trading. Rules tests exercise all ten vehicle models,
drive terrain, movement, no jump/kick/heat and damage facings. New Python checks
cover catalogue import/re-import/export, independent unit sprite assignments,
equipment validation, separate local/planet discovery, legacy single-world fog
migration, a door contacted across a sector boundary, and atomic map/art saves.

Pixel tests check alpha-preserving transforms, rectangular animation constraints,
copying indexed tiles without modifying sources, local/shared undo and independent
clones. Real GUI checks paint pixels, flip/undo, clone frames/tiles, invoke the
palette and sprite context menus, import vehicles, animate previews, paint under
the blinking map cursor, drag cities, switch planets and save/reopen. Minimum-size
windows retain their toolbars, tile palette and marker controls. Screenshots in
ignored `work/`: `pixel-editor.png`, `roster-vehicle-editor.png`,
`editor-graphics-minimum.png`, `world-art-editor.png` and `vehicle-lab-*.ppm`.

```sh
ctest --test-dir build --output-on-failure
python3 -m unittest discover -s tests -p 'test_*.py'
python3 tools/native_smoke.py --world-art-editor-only
python3 tools/native_smoke.py --editor-visual-only
python3 tools/native_smoke.py --map-editor-only
python3 tools/native_smoke.py --editor-only
python3 tools/native_smoke.py --vehicles-only
python3 tools/native_smoke.py --windows --vehicles-only
```

The nine focused C suites match
`vehicles-multiple-planets|independent-game-complete|authored-|combat-primary-rules|combat-primary-cooling|combat-primary-physical|save-file-integrity`.
Run them with `ctest --test-dir build/sanitize --output-on-failure -R '...'`
or `python3 tools/windows_check.py --ctest -R '...'` after the appropriate build.
For the 15 sanitized Python cases, set `BTP_PROJECT_TOOL` and `BTP_HEADLESS` to
absolute paths in `build/sanitize`, then discover `test_*editor.py`.

**Reference check qualification:** 1,285/1,287 entries match the historical
content/mode/mtime baseline exactly. The two differences are `UnBattletech/.git`
and its `config`: a single `vscode-merge-base = origin/main` line was added, with
timestamps 2026-10-17 12:02:30 UTC. Removing only that line in memory reproduces
the original config SHA-256. All supplied game assets, reference source and
research files match. The reference files and guard baseline were left as found;
the strict guard's nonzero result is not presented as a pass.

These tests verify authored features and regressions. They do not establish
tabletop vehicle fidelity, DOS equivalence for new features, native Windows Tk
behavior or physical audio/driver behavior.

The [visual editor increment](EDITOR_GRAPHICS_AND_DRAGGING.md#verification)
passes **69 native CTests, 88 Python tests**, three focused Wine/sanitizer
suites per platform and all three Linux Tk workflows. Tests exercise original
tile decoding, binary Windows/Linux atlas equality, graphic picking, dragging
every marker kind, one-step history, cancellation, save/reopen and minimum sizes.

## Independent game and map/event editor

Roadmap tasks 4 and 5 now have a self-contained demonstration and a first useful
roster/map/event editor. The [implementation/verification guide](M5_INDEPENDENT_GAME_EDITOR.md)
records commands, schema/API bounds and evidence: **67/67 native CTest**,
**69/69 Python tests**, **8/8 focused Windows/Wine** and **8/8 focused sanitizer
suites**, plus **8 independent Python tests using sanitized binaries**.
Linux and Windows SDL each pass nine held F5/F9 screens with matching resumed
headless state/pixels, and the complete ordinary-input quest with battle,
payment and ending. This runs from an isolated directory containing only the
declared demo package; no original resource/cache arguments are supplied.

The real Linux Tk check creates/paints a map and overlay, uses undo/redo,
authors a branching event, places NPC/encounter records, saves/reopens both
roster and map edits, exports and launches Play here. The existing roster GUI
check remains separate. Native Windows Tk and physical audio/driver testing
remain outside those claims. Lua tests include compile errors, missing OS API,
undeclared command targets, infinite loops and allocation-budget exhaustion.
An interrupted two-file editor save restores both original snapshots on reopen.

```sh
python3 tools/native_smoke.py --independent-only
python3 tools/native_smoke.py --windows --independent-only
python3 tools/native_smoke.py --map-editor-only
```

## Authored maps, events and roster editor

Roadmap tasks 1–3 and the small roster portion of task 5 are implemented.
The [verification record](M5_MAPS_EVENTS_EDITOR.md#verification) gives the
tested behavior and limits: **66/66 native CTest**, **59/59 Python tests**,
**9/9 focused Windows/Wine** and **9/9 focused sanitizer suites**. Another
**26 Python tests** pass using sanitized player/validator binaries.
Linux and Windows/Wine each pass ten authored SDL save/load checkpoints with
matching headless state and pixels. The Linux Tk smoke edits/saves/reopens a
roster, exercises undo/redo and loadout forms, and launches the real player.
The native Windows Tk desktop remains unverified.

Repeat the full CTest/Python commands below, or focus on the authored work:

```sh
ctest --test-dir build -R authored-adventure-continuations --output-on-failure
python3 -m unittest discover -s tests -p 'test_adventure_tools.py'
python3 -m unittest discover -s tests -p 'test_editor_model.py'
python3 tools/native_smoke.py --adventure-only
python3 tools/native_smoke.py --windows --adventure-only
python3 tools/native_smoke.py --editor-only
```

These are independently authored feature tests, not DOS equivalence claims.
Original campaign behavior remains covered by the existing oracle regressions.
See the [guide](M5_MAPS_EVENTS_EDITOR.md) for package requirements, saved
continuations, editor setup and current authoring bounds.

## Broker categories and roster 0.4.0

**VERIFIED within these bounds:** Buy exposes four weight classes, with
tonnage/name ordering, scrolling, Back, Enter/Space selection and saved held
choices. The lifecycle suite covers all **31 models**, including all eight new
definitions, movement, firing every fitted weapon, cooling, repair/reload,
inspection, garage allocation, sale and salvage. Energy-only Ostsol/Cicada
records do not charge for reloads. The first 23 definitions are unchanged.

Save checks cover old flat menus and category menus against the archived
0.1.0/0.2.0/0.3.0 packs: scrolled models, Back, pending Yes/No, completed
purchases, empty classes, and new stock sorting ahead of a held selection.
Both Enhanced and Legacy category states round-trip; Legacy works with no
optional combat rule file. Invalid class/count/definition combinations fail
validation. Six-slot and original-save regression tests remain in the suite.

| Check | Result |
| --- | --- |
| Full native CTest | **64/64**, 42.86 s |
| Python tools/parser tests | **33/33**, 2.71 s |
| Focused ASan/UBSan/LeakSanitizer | **9/9**, 4.24 s |
| Focused Windows/Wine CTest | **9/9**, 30.46 s; default stack reserve |
| Linux SDL | **46/46** window scenarios |
| Windows/Wine SDL | **46/46** window scenarios |

The nine focused suites cover Updated roster/combat, original save round-trips,
Space/six-slot menus, Mech-It visits, combat shots/cooling, core formats and save
file integrity. SDL checks cover all four categories and restored full frames,
21 purchases including all eight additions, scrolling/wrap, Atlas confirmation,
full bays, selling and replacement. The Linux review sheet is
`work/broker-categories-review.png`; logs are `work/broker-categories-*.log`.
Windows category frames also match the native headless renderer after reload.

Repeat with the normal build, CTest and Python commands below, plus
`python3 tools/native_smoke.py --updated-only` and its `--windows` variant.
The authored broker/roster additions have no original-DOS counterpart. Their
campaign balance, unique mech artwork and a physical Windows run remain
outside these checks. The full original-game campaign route was not replayed;
the existing original oracle suites passed in the full native run.

Category menus add **BTPk/v46**, storing the weight class at payload byte 20005
inside Updated's BTU2 envelope. Ordinary states retain v44/v45. No existing
unit definition, original save layout, combat rule or asset was changed.

## Updated combat release

All five [LRM milestones](MECH_MOVEMENT_AND_LRM_AI.md) are implemented. The
full native run passes **64/64 suites** in 41.82 seconds; Python passes
**32/32**. The focused Updated policy test passes **25,136 checks**, covering
profile parsing/identity, six slots, old-save migration, range boundaries,
pure queries, heat/ammo/damage legality, paths through terrain and streets,
escape bounds, the arena spectator, per-unit controls and saved shot effects.
A final UI/layout check passes the Updated and original combat-UI suites.

Nine focused sanitizer suites pass with ASan/UBSan/LeakSanitizer, as do the
same nine Windows/Wine suites. Selection:
`updated-combat-policy|updated-roster-lifecycle|original-game-roundtrips|combat-primary-(shots|rules|enemy-ai|navigation|cooling)|combat-ui-save-progression`.
Build one platform at a time with **two jobs**. The policy tests use synthetic
maps/loadouts where declared; they do not replace original executable fixtures.

Linux and Windows SDL each pass **18 scenarios**: nine startup/edition checks
and nine held rules/combat/import states. The checks use real Space/F5/F9 input,
edition-aware paths and exact resumed headless state/pixels. The settings and
minimum-range panels were also visually reviewed. The held retreat/effect
files contain declared synthetic actors; loading them for UI comparison
uses the normal game's terrain, not the in-memory open-ground audit map.

The seeded audit covers **1,344 cases**, with identical normalized CSV output
on Linux and Windows. It compares Legacy, Legacy order planning with Enhanced
rules/live firing, and the complete Enhanced profile. Conditions, results,
limitations and 24-mech planning timings are in the
[release results](MECH_MOVEMENT_AND_LRM_AI.md#release-results). This measures
authored Updated tactics; original numeric behavior remains covered by the
separate executable-derived fixtures.

```sh
ctest --test-dir build --output-on-failure
python3 -m unittest discover -s tests -p 'test_*.py'
./build/btp-lrm-ai-audit 'Original DOS' > work/lrm/comparison.csv 2> work/lrm/performance.log
python3 tools/windows_check.py build-windows/btp-lrm-ai-audit.exe 'Original DOS' > work/lrm/comparison-windows.csv
python3 tools/native_smoke.py --updated-combat-only
python3 tools/native_smoke.py --windows --updated-combat-only
```

Local logs are `work/lrm-native.log`, `work/lrm-python.log`,
`work/lrm-final-native.log`, `work/lrm-sanitize.log`, `work/lrm-windows.log`,
`work/lrm-sdl-linux.log` and `work/lrm-sdl-windows.log`; scenarios, snapshots,
CSV comparisons and review images are under `work/lrm/`.
Native CTest creates the held prerequisites before the SDL checks.
The normalized comparison CSV has SHA-256
`073ece834488e754ba2c222a6b49e74d8091ddd61165eaaaabd5d3f43a2b6130`.

Current combat data remains **BTCC/v12**. Enhanced saves and the new settings
pages use **BTPj/v45** (20,480 bytes) in **BTU2**, binding rules and roster.
Ordinary Legacy/Original states retain **BTPi/v44** and their old envelopes.
Old Updated and imported Original games select Legacy; fresh Updated games
select Enhanced if their pack supplies a valid `combat.json`.

## Weapon effects, fire and mech audits

The [weapon/fire increment](WEAPON_PRESENTATION.md) passes **63/63 native
CTest suites** (41.84 seconds) and **32/32 Python tests**. Seven focused
ASan/UBSan/LeakSanitizer suites pass (5.88 seconds), as do the same seven
Windows/Wine suites (23.98 seconds). Subsequent focused checks cover the final
queued-report crop and visible-movement versus empty-microstep fire behavior.

Original observations include **2,400 weapon presentations**, **720 fire/debris
redraws**, and **1,872 movement allowances** using the dimensions of the current
roster and original loans. The weapon suite also checks 200 timed/sound
sequences, every older saved presentation stage, saved PCM and held report
pixels. Linux and Windows SDL each pass five F5/F9 animation continuations:
firing pose, missile flight, beam sound, impact and outdoor fire, with exact
headless state/pixel comparison and dummy audio.

The [requested movement/LRM analysis](MECH_MOVEMENT_AND_LRM_AI.md) adds 644
controlled native planner probes and 24 original LRM to-hit observations.
Those planner scenarios establish the recorded behavior; they are not a whole
campaign AI-quality comparison. That audit did not change AI or numeric rules;
the subsequent Updated implementation and its separate verification are above.

That increment used **BTCC/v12** and **BTPi/v44** saves,
with the same 20,480-byte payload and separate Original/Updated envelopes.
Older held presentation states and fire phases migrate explicitly. The fresh
ending uses 75,573 inputs and spy replacement 58,886 after replay regeneration.

```sh
ctest --test-dir build --output-on-failure
python3 -m unittest discover -s tests -p 'test_*.py'
python3 tools/native_smoke.py --weapon-effects-only
python3 tools/native_smoke.py --windows --weapon-effects-only
```

The focused sanitizer/Wine selection is:
`weapon-presentation-primary|world-marks-primary|mech-movement-extended-primary|combat-ui-save-progression|combat-primary-pacing|original-game-roundtrips|updated-roster-lifecycle`.
Local traces, scenario output, GUI frames and logs are in
`work/weapon-presentation/`. Explicit retrace requests and event/geometry order
are verified; physical XT CPU/blit time and speaker calibration remain outside
those claims.

## Combat pacing correction

That increment passed **61/61 native CTest suites** (41.68 seconds), together with **32/32
Python tests**. Five focused combat/roster suites pass with
ASan/UBSan/LeakSanitizer (5.08 seconds) and under Windows/Wine (17.64 seconds).
Linux and Windows SDL each pass four normal-clock pacing scenarios with
exact input/state/pixels: movement, a held attack, Enter and Space. The GUI
checks use isolated displays, generated test saves and a dummy audio sink.

The new original-executable fixture observes 48 complete waves across all six
speed settings, graphics on/off and zero/one/two attacks. The regression checks
the verified post-attack wait boundary, free movement, graphics-off pose skips,
queued reports and save/PCM continuation. Existing numeric combat, sound,
outtake, arena, spy, Updated roster and fresh-ending checks also pass. The
input-only routes were regenerated for the deliberate pacing change; the
original apprenticeship checkpoint comparison was rerun against those inputs.

The same default-speed movement-only checkpoint takes 122 native ticks before
the change and 12 afterwards: 3.904 s versus 0.384 s. This measures removal of
the erroneous native waits; physical XT wall-clock equivalence and detailed
weapon-animation cadence remain approximate. See [the audit](COMBAT_PACING.md)
for original call sites, limits, the unchanged save formats and next work.

```sh
python3 tools/make_combat_pacing_vectors.py
ctest --test-dir build --output-on-failure
python3 -m unittest discover -s tests -p 'test_*.py'
python3 tools/native_smoke.py --combat-pacing-only
python3 tools/native_smoke.py --windows --combat-pacing-only
```

The focused sanitizer/Wine selection is:
`combat-primary-pacing|combat-ui-save-progression|combat-event-primary|combat-primary-complete-encounters|updated-roster-lifecycle`.
Local before/after measurements and platform logs are in `work/combat-pacing/`.

## Updated roster 0.3.0 and building artwork

The preceding roster/art follow-up passed **60/60 native CTest suites**, **32/32
Python tests**, five focused ASan/UBSan/LeakSanitizer suites and the same five
Windows/Wine suites. All 23 models pass the lifecycle checks, including the
Grasshopper's 22 heat sinks and all ten Stalker weapons. Both earlier released
rosters load with their held menus, damaged mechs, ammunition, crew and credits.
The ten ordinary building portraits each pass exact pixel,
held-save and real-script continuation checks. All original cinema animation
IDs and the training quiz retain their rendering priority. Missing art falls
back independently; malformed art rolls back the complete content switch.

Linux and Windows SDL each pass 34 selector/trading scenarios and ten real-window
portrait/F5/F9/full-frame checks. The bounded commands are:

```sh
python3 tools/native_smoke.py --building-art-only
python3 tools/native_smoke.py --windows --building-art-only
python3 tools/native_smoke.py --updated-only
python3 tools/native_smoke.py --windows --updated-only
```

See [the recorded results](M5A_ROSTER_SLICE.md#030-roster-and-three-more-illustrations--2026-10-17)
and [asset provenance](../content/updated/art/README.md). These optional pictures
are new authored content, separate from original-game differential evidence.

## M5-P1–P5 preparation

The current **57 CTest suites** pass on Linux (41.94 seconds), under ASan/UBSan/LeakSanitizer
(133.48 seconds), and under Windows/Wine (222.08 seconds). The content-lifetime
suite now has 100 checks, including lookup boundaries. P2–P4 each passed all
native suites and exact before/after comparisons for fresh-campaign, spy and
ordinary-service routes. The existing BTPe/v40 save/cache formats are unchanged.

All **41 Windows SDL portability checks** pass, including six slots,
character/mech/map views, failed loads, nineteen held combat pages and ordered
sound. **Eleven Linux Mech-It checks** pass: four service/recruitment routes and
seven F5/F9 held continuations. Windows checks use the actual MinGW player with
the default stack reserve, on Wine/private X11; audio is queued to a dummy sink.
These checks do not measure physical Windows devices or XT speakers.

**Nineteen Python tool tests** pass, including fourteen authoring cases. The
regular `scripts/test.sh` now includes all Python `test_*.py` suites. The new
[prototype](../examples/content-demo/README.md) validates without the original
resources or a compiled player; it does not make custom units loadable yet.

```sh
ctest --test-dir build --output-on-failure
./scripts/test-sanitize.sh --core-only
python3 tools/windows_check.py --ctest
python3 -m unittest discover -s tests -p 'test_*.py'
python3 tools/validate_content.py examples/content-demo/content.json
python3 tools/native_smoke.py --windows --portability-only
python3 tools/native_smoke.py --mechit-only
python3 tools/reference_guard.py verify
```

For a local before/after comparison, retain the prior headless executable before
editing and run `python3 tools/verify_preparation.py --before PATH`. It compares
every canonical trace record and final save/frame bytes using private temporary
slots. The local pre-P2 binary remains in `work/m5-preparation/before`; it is not
a distributed fixture. See [scope and evidence](M5_PREPARATION.md) for the
increment-by-increment record and the previously verified P1 loader cases.

## Previous cadence and portability sweep

That sweep had **56 CTest suites**. Saves are **BTPe/v40**, with a
20,480-byte payload and explicit older-version migrations. Local caches are
**BTTA/v24** (373 strings, 15,226 bytes), BTCB/v11 and BTW3. Original assets,
extracted text, screenshots and RAM remain outside Git.

```sh
./scripts/build.sh
ctest --test-dir build --output-on-failure
./scripts/test-sanitize.sh --core-only
python3 -m unittest discover -s tests -p test_tools.py
./scripts/build-windows.sh
python3 tools/windows_check.py --ctest
python3 tools/native_smoke.py --windows --portability-only
```

The sanitizer command rebuilds all current core suites. Process inspection
requires running outside the restricted sandbox; leak detection stays enabled.
Native checks use a private X11 display and bounded scripts, avoiding interactive
terminal-input approvals. The Windows option runs the actual MinGW executable
under an isolated Wine prefix, with Linux headless output as its state/pixel
oracle. `--portability-only` groups keypad/diagonals, intro, menu/inspection/map,
six slots, failed loads, combat controls and sequential sound checks. Its SDL
sound device is a dummy sink; physical Windows output is outside that claim.
Individual groups remain available, for example `--windows --controls-only`.
`--completion-only` retains the earlier theatre/salvage Space/F5/F9 and cinema
checks. No DOS emulator is needed for ordinary build/test runs.

The optional original-executable generators require the local Unicorn package.
Only numeric observations and hashes enter fixtures:

| Tool under `tools/` | Current comparison bounds |
| --- | --- |
| `make_complete_encounter_vectors.py` | Eight complete outdoor/arena/prison encounters, 24 waves |
| `make_complete_encounter_vectors.py --towns` | Four additional complete Starport/MAP4 encounters, 20 waves; full records, RNG, positions, heat, facing and outcomes |
| `make_quiet_ejection_vectors.py` | Twelve original selected-header/ejection combinations, before/after complete 88-by-88 interiors |
| `make_combat_visibility_vectors.py` | 2,582 original unit visibility flags, including cross-sector positions |
| `make_cache_follow_vectors.py` | 768 continuous original inputs in both cache rooms with 1/5/8 people; all positions after each input |
| `make_story_branch_vectors.py` | 248 complete HUT/MAYOR/THEATER branches, including parties of 1/4/5/8 and ordered waits/sound/animation requests |
| `make_battle_text_vectors.py --deaths` | 384 casualty/ejection texts; 256 brief/verbose 88-by-88 interiors |
| `make_salvage_live_vectors.py` | Three complete 216-by-88 live result panels, including borders |
| `make_cache_movement_vectors.py` | 5,760 formation collision/first-contact cases in both cache rooms |
| `make_theater_text_vectors.py` | 17 film/held-page interiors with original wrapping, scrolling and final clear |
| `make_presentation_timing_vectors.py` | All 22 ANMs with three caller flags, ordered retrace/startup sound requests and all six combat speeds |
| `make_npc_timing_observations.py RUN` | 160 live idle samples, 159 consecutive state/RNG transitions; measured mean 156.825 ms |

The existing 384-loop/552-page salvage, 133-wave town combat, 10,512 town
collision, 534 cache-rule and 928 alternate-service corpora remain in use.
The two earlier 64-wave Starport traces are still bounded traces; the newly
completed Starport fights use different declared positions and seeds.

NPC/world idle timing now accumulates eleven nominal 70 Hz retraces; keyboard
input performs an immediate update and resets the countdown. Tests compare
1,100 host ticks to 224 complete outdoor frames with save/load, RNG, recruitment
and economy checks. BTPe/v40 stores two little-endian fractional clocks at
16010–16013 and an 18-byte quiet header/ejection state at 16014–16031. Old byte
clocks migrate elapsed time without RNG draws; absent old headers cannot be
reconstructed. The envelope remains 20,480 payload bytes plus 16 header bytes.

The ordinary fresh campaign now has **83,339 inputs**; spy replacement has
**66,760**. Both restore before every input. Corrected key/idle cadence required
regenerated inputs and waits. Run `make_followup_replays.py --training`,
`make_arena_outcome_replays.py`, `make_spy_replay.py` and
`make_fresh_campaign_replay.py` in that order, then
`make_campaign_checkpoint_vectors.py` for the actual apprenticeship contexts.
The continuous cache comparison complements 2,400 saved native compatibility
steps; it does not claim exact DOS recovery from malformed legacy formations.

**2026-10-16 verification:** all 56 Linux suites pass (42.10 seconds), all 56
ASan/UBSan/LeakSanitizer suites pass (135.56 seconds), and all 56 Windows suites
pass under Wine (220.12 seconds). Five Python tool tests also pass. Windows
checks exposed and fixed exclusive save creation, replacement of existing
slots, path separators in tests and stack overflow in the large combat/audio
decoder. The Windows stack reserve remains its default 2 MB. Decoder rejection
preserves existing output and is checked with leak detection enabled.

All **41 Windows SDL checks** pass: keypad/diagonals, intro/credit shortcut,
Space choices, six saves/loads, held character/mech/map views, failed-load
preservation, combat popups, individual Computer assignments and Space
interruption. Nineteen held combat pages pass F5/F9 with exact state/pixel
continuation. The combat sound case queues 44,468 nonzero samples; the return
to base case queues none, and the device backlog stays within three ticks.
The final report-buffer capacity adjustment also passes focused Linux,
sanitizer and Windows combat-panel checks. This dummy-device result is not a
physical audio recording.

See [the current report](M4_PORTABILITY_SWEEP.md) for exact evidence and limits.
Physical Windows devices and 8 MHz XT speaker calibration remain unverified.
Reference content, mode and mtime are checked against 1,287 baseline entries,
including nested Git metadata. Dependency archive hashes are recorded in
[windows-dependencies.json](windows-dependencies.json).

Historical commands/results below describe their original milestone bounds;
the current route counts and save/cache versions above take precedence.

## Earlier presentation increments (historical)

The earlier build had 53 CTest suites. Internal saves were BTPa/v36, with a
20,480-byte payload; old versions retain explicit migrations. Current caches
are BTTA/v22, BTCB/v11 and BTW3. The world seed is the original `0x020304`.
The older sections below describe earlier increments.
That increment passed all 53 regular and ASan/UBSan/LeakSanitizer core
suites and three native Starport-boundary encounter/menu/F5/F9 checks.
`encounter-placement-reachability` covers 44 legal positions with ten seeds
each, infantry/single-mech/mixed parties, 1,404 reachable enemies, unchanged
candidate records/RNG and saved offers. Its independent terrain components
reproduced the former trapped spawn at party `(1274,1078)`, seed 1: enemy ID20
at `(1298,1092)`. The same test now passes. Original code supplies the footprint
and cursor-offset evidence; the added connectivity guard is explicitly a
requested correction, not an original-parity claim.
`python3 tools/native_smoke.py --encounters-only` creates controlled encounter
prerequisites through the test executable, then compares actual SDL combat-menu
entry and F5/F9 against headless state and complete pixels for all three parties.
The optional `python3 tools/audit_encounter_placement.py` records 25 original
terrain-placement observations from its documented private DOS snapshot.
The preceding batch passed all 52 then-existing suites, five Python tool tests,
16 combat F5/F9 pages, six arena/prison/theft SDL tails, all nine building/theft
follow-up tails and the ordinary hospital conversation. The earlier historical
sanitizer corpus also passed.
The preceding 48-suite increment also passed every native M4
acceptance section and all nine follow-up tails. Campaign/story/cache sections
passed in focused reruns after an outdated ammo-editor checkpoint label was
corrected; see the current evidence for that test-harness correction.
The final reference guard checks all 1,287 entries, including Git metadata.
Only the editor's precisely identified merge-base metadata drift is restored
to its established baseline before this guard runs.
`make_live_campaign_vectors.py` adds 25 complete original waves/7,252 checks;
`make_aftermath_ui_vectors.py` adds six complete original lower-right panels.
`--controls-only` checks physical keypad arrows/Enter, bank digits with Num Lock,
and a letter/function key closing the current/legacy ending. The cache suite
checks five visible companions, stale formation recovery and the final exit
flag. Campaign tests migrate an active v29 invasion and its per-actor waypoints,
then compare continued inputs. See [current evidence](M4_FIDELITY_EVIDENCE.md).
Native focused checks: `--intro-only`, `--menu-only` and `--presentation-only`
on `tools/native_smoke.py`. The menu probe includes saving/loading from the
character, mech and overhead screens. These compare actual recorded SDL keys,
complete canonical state and exact continued pixels.
`--overhead-only` presses real Space keys through settings and the map entry,
then reads the actual X11 window pixels and checks visible terrain and F5/F9.
The four animated player-marker pixels can change between save and screenshot;
this asynchronous comparison excludes only those pixels and checks their 2x2
shape. The separate primary DOS comparison matches all 64,000 pixels with no
masks. Post-F9 comparison replays the measured idle ticks, including marker RNG.
`--m4-acceptance` bundles the native intro, six-slot menu, inspection, overhead,
audio, original-save, aftermath, crew, campaign, hospital/jail and cache checks.
`--story-only` includes paid treatment of an injured original GAME2 party.
`--followups-only` checks native newspaper/chow, cinema, both hut outcomes,
laser distribution, prison search, arena escape and spy removal/replacement
from saved ordinary prefixes.
`--cache-only` verifies terminals, doors, the Phoenix display, map-room puzzle,
ending and real F5/F9 while the map room and Phoenix display are open.

Primary numeric generators: `make_mech_view_vectors.py`,
`make_world_view_vectors.py`, `make_story_vectors.py` and
`make_speaker_timing_vectors.py`, all under tools/. They use the owner EXE in
private emulated RAM and commit only numeric projections/source identities.
`make_world_mark_vectors.py` adds 126 original world-debris ring writes and
`make_arena_finish_vectors.py` adds 28 arena completion cases.
`make_town_npc_vectors.py` adds 50 original town initialization/expiry and
45 Talk-waypoint cases. `make_town_talk_replay.py` records a 772-input ordinary
arrival/hospital conversation; `native_smoke.py --town-only` runs its SDL tail.
The town suite also compares 64 Starport/outside encounter contexts and restores
roaming, menu suspension, the hospital selector, reply and returned BLD menu.
`medical-ui-primary.json` records five complete original treatment/notice crops,
including a fully healed party with the recovery timer still active. The menu
test reaches that branch by actual treatment and a second Heal, saves the held
notice, and compares complete state after restored acknowledgement.
`test-sanitize.sh --historical-only` rebuilds and reruns the older oracle/replay
corpus without repeating the already-passing CTest suites. This batch used it
after updating a legacy assertion which expected an absent Talk category to
fault; original execution establishes the empty-room response instead.
`make_arena_outcome_replays.py` records owned/rented wins/losses and prison
loss. `native_smoke.py --arena-only` runs all five tails plus arena theft;
the headless arena suite restores before every input and tests old stuck-menu
recovery. Pre-v34 decorative marks migrate to an empty ring, because their
world origin was not stored; original GAME saves retain their exact ring.
`make_theft_vectors.py` adds 68 executed prison/arena setup cases;
`make_event_audit_vectors.py` adds 154 weapon-sound and encounter-choice cases.
The follow-up generators `make_armour_repair_vectors.py`,
`make_purchase_recipient_vectors.py`, `make_world_water_vectors.py`,
`make_world_view_vectors.py`, `make_mixed_encounter_vectors.py` and
`make_recruitment_vectors.py` document their original routine/caller boundaries.
The last adds 314 recruitment, inspection and post-wave spy cases.
`make_followup_replays.py --training` regenerates dependent ordinary routes in
order when gameplay/presentation timing changes. Routine native checks replay
short saved tails, so adding a later mission does not require repeatedly playing
every earlier mission in real time.
`make_fresh_campaign_replay.py` records 73,026 fresh-cadet inputs through the
cache ending; `make_spy_replay.py` records 56,936 through inspection, spy removal
and replacement recruitment. C integration restores and continues before
every input. Only the ending route uses the authorized credit shortcut; neither
imports an original save or edits quest flags, coordinates, skills or RNG.
World tests check three mechs and five people at a roof strip: the entire party
stops, then a deliberate turn goes around the obstacle. Each intermediate step
and moving member's gait is checked after restoration. `town-movement-primary`
adds 40 played DOS formation observations, 1,920 bounded collision decisions,
480 doorway decisions, 50 sprite anchors and 121,024 Starport infantry paths.
The corresponding `make_formation_*`, `make_town_formation_vectors.py` and
`make_combat_anchor_vectors.py` tools retain only numeric results/provenance.
Speaker timing is a nominal 8 MHz 8088 model; physical hardware filtering and
interrupt/prefetch costs remain approximate. See [M4 follow-up evidence](M4_FOLLOWUPS_EVIDENCE.md).
`make_speaker_event_vectors.py` now compares the complete ordered tone/noise
stream and nominal active PIT clocks for all eighteen effects; the native WAV
audit is stored locally under `work/m4-audit/isolated-speaker/`. No physical XT
recording or waveform equality is asserted. `make_phoenix_palette_vectors.py`
executes the original ENDMECH decoder and palette writer; the cache suite
checks all 64,000 Phoenix pixels and the native cache acceptance checks F5/F9.
`make_target_ui_vectors.py` records eight unmasked original weapon/target/
withdrawal regions. The combat UI suite checks those in addition to its nine
earlier menu/scan regions and restores before every target/withdrawal input.
`native_smoke.py --combat-ui-only` also checks actual F5/F9 on the weapon list,
target selector and both withdrawal pages. All 51 regular suites and the five
Python tool tests pass; focused sanitizer checks cover these changed paths.
`make_weapon_menu_vectors.py` adds 30 unmasked regions from 20 original held
pages. The input test keeps the original selected row, verifies both override
choices and cancellation, checks empty/destroyed weapons, and exercises Kick
and infantry selection. It restores before every input and migrates v34 foot
weapon lists. Six more held pages pass actual native F5/F9 (13 combat pages
in total). BTPZ/v35 stores presentation bits at payload offset 10233; the
combat annex and total payload lengths are unchanged. BTTA/v21 contains 331
original text ranges (14,473 bytes including the font and provenance header).

`make_weapon_warning_vectors.py` adds 36 original heat/sensor/order gate cases
and nine complete RGB regions across seven live DOS pages. `test_combat_ui`
restores before every input and checks acknowledgement order writes, delayed
weapon-list normalization, cooled-mech reopening and v35 migration. Three more
held warning pages pass native F5/F9 (16 combat pages total). BTPa/v36 adds no
payload bytes; BTTA/v22 has 334 strings and is 14,644 bytes.

The native intro starts at the logos. Use `--intro-preview` for equivalent
headless replay. Escape cancels; Ctrl+Shift+Escape quits. Shift-held K/Y/R adds
10,000 credits in every screen. Space opens settings, inspection, the overhead
map and all six slots while outdoors.

## M4 menu and combat presentation increment

The subsequent original-save increment adds a **36th CTest suite** and
23,766 assertions. All six owner GAME files roundtrip byte-for-byte; the
original reader/writer spans independently reproduce them. `BTPL/v21`
retains the original opaque envelope and flags 64..99. Focused native checks:
`python3 tools/native_smoke.py --original-save-only`. Optional executed codec
audit: `python3 tools/original_save_oracle.py`. No reference files are written.

Current increment: **35 CTest suites**, full historical regression and full
headless ASan/UBSan/LeakSanitizer pass. Four original popup crops and all title
RGB pixels match. All 18 speaker programs and 990 outtake decisions match
executed original instructions. See [M4 working evidence](M4_PROGRESS.md) for
precise scope, internal BTPK/v20 offsets and remaining M4 work.

Focused SDL verification, including actual queued combat PCM:

```sh
python3 tools/native_smoke.py --presentation-only
python3 tools/native_smoke.py --menu-only
python3 tools/native_smoke.py --campaign-only
```

Each uses private ordinary-input checkpoints and compares full recorded input,
state and pixels. Speaker timing/filtering remains approximate; outtakes have
no embedded sound track. Optional primary regeneration:
`python3 tools/make_sound_vectors.py`. The optional oracle is not a build or
runtime dependency. Historic counts below describe their original increments.

## Historical M3d–M3h acceptance

**34 CTest suites, the complete historical headless regression, five Python
tool tests and headless ASan/UBSan/LeakSanitizer pass.** Native SDL checks cover
the invasion/loss, Starport, Rex, technician/services, recruitment crest, ammo
input and title-music save contexts. The SDL backend itself is not instrumented.
Current BTPI/v18 saves have 16,384-byte payloads / 16,400-byte BTS1 files.
Historical sections retain their old format names, counts and prerequisites.

```sh
./scripts/build.sh
./scripts/test.sh
python3 tools/native_smoke.py --campaign-only
./scripts/test-sanitize.sh
```

For a focused follow-up after a core change, `ctest --test-dir build
--output-on-failure` and `./scripts/test-sanitize.sh --core-only` run the 34
current suites, including every-input campaign restoration. The full default
scripts additionally run the historical corpus and Python differential checks.
Run the full suite for milestone acceptance. Leak detection stays enabled;
sanitizer execution uses the previously approved whole script outside the
sandbox's ptrace wrapper.

The five later routes are `ordinary-invasion`, `ordinary-invasion-loss`,
`ordinary-starport`, `ordinary-rex` and `ordinary-services` under
`tests/fixtures/`. Native focused checks build the prefix with ordinary
headless inputs, save normally, then send the bounded tail through SDL.
They compare all recorded inputs, canonical state and final RGB pixels. The
498/560/991/1,193/226-input tails each take roughly 0.5–2.5 seconds on this host.
F5/F9 probes use real X11 keys and bounded continued clocks at O6 recruitment,
partial ammo input and title music. Ammo also checks Backspace erasure, Escape
clear and Space ignored. Window-close events end these probes without changing
the logical state. This avoids replaying 25 minutes of normal pacing for each
later feature, while the full core route checks its actual prerequisites.

To open a later playable state:

```sh
./build/btech-port --replay tests/fixtures/ordinary-starport.actions
./build/btech-port --replay tests/fixtures/ordinary-rex.actions
./build/btech-port --replay tests/fixtures/ordinary-services.actions
```

Regenerate input-only routes when their behavior changes:

```sh
python3 tools/make_campaign_replay.py 4 0
python3 tools/make_campaign_replay.py 4 1 --loss
python3 tools/make_later_campaign_replay.py
```

The last command tries bounded real key delays at the technician's pause to
select the non-hostile recruitment coin. It does not edit RNG, story flags or
save payloads. All earlier quiz, invasion and town requirements are reached by
ordinary inputs. Its full service route has 48,159 actions and 96,694 C assertions.

Original numeric fixture regeneration is optional research, using the pinned
Unicorn tool environment and ignored original snapshots:

```sh
python3 tools/make_world_vectors.py
python3 tools/make_party_vectors.py
python3 tools/make_service_vectors.py
python3 tools/make_audio_vectors.py
```

The comparisons cover 30 whole generated sectors / three seeds, 65 recruitment
records, 18 mixed encounter candidates, 47 service cases, 128 speaker pitches,
the full 17,409-IRQ title fingerprint and original building portraits. Native
world generation reads static numeric inputs from BTW2; `prepare_world.py`
extracts those without running an emulator. Build/runtime need no Unicorn.

Audio can be inspected without a display or audio device:

```sh
./build/btech-headless --title-preview --frame work/title.ppm
./build/btp-audio-render "Original DOS" work/title-music.wav
./build/btech-port --title-preview
./build/btech-port --mute
```

Ordinary new native games include the title; headless defaults and existing
campaign fixtures start at the initialized MAP1 baseline. Use `--title-preview`
when replaying a recording made from a new native title screen. Logs made from
a loaded save need that same `--load` context. Original GAME files are not supported.
Speaker divisor/timing and saved PCM continuation are verified; host filtering,
latency, other sound dispatch and full screen parity are not claimed. See
[M3d–M3h evidence and limits](M3D_H_PROGRESS.md).

## Historical M3c acceptance

**26 CTest suites, complete headless regression and headless
ASan/UBSan/LeakSanitizer pass.** Current saves use BTPG/v16: 4,096-byte payload,
4,112-byte BTS1 file. Historical sections below retain their milestone counts.
The SDL backend is exercised natively but is not sanitizer-instrumented.

Original comparisons add 126 live complete turns, 108 waypoint cases, 128 flame
cases, 161 pose/gait programs, 60 map-animation crops, 144 encounter constructions
and 225 result/rank/RNG cases. The controlled live harness refreshes terrain and
cover even for idle orders, avoiding stale capture prerequisites. Player-mech
destruction's pilot evacuation is outside that comparison. Native loss and
withdrawal are covered separately. No separate smoke/spread rule is invented.

```sh
./scripts/build.sh
./scripts/test.sh
python3 tools/make_training_combat_replay.py --campaign
python3 tools/native_smoke.py --training-combat-only
python3 tools/native_smoke.py --world-only
./scripts/test-sanitize.sh
```

Third combat has 5,378 ordinary inputs / 20 fresh-process save points; the
five-mission/service route has 36,755 / 54; Kick-only has 5,358 / 20;
Rick/device and sixth victory has 43,996 / 55. C integration also restores before
every input. The sixth route uses four real withdrawals and their original
skill-practice results before victory. The final-microstep effect regression
checks that presentation completes before the command menu returns.

Native X11 full input/state/frame equality passes for five-mission playback
(36,760 ticks, 39.16s), Kick-only (5,363, 5.85s) and Rick/sixth (44,001, 46.90s).
Normal durations are 1,176.32s, 171.62s and 1,408.03s: about 30× faster.
Twelve real-time F5/F9 contexts cover queued routes, Yes/No replacement, firing,
course payment, Rick dialogue/device, sixth launch and victory. A separate
real-key F4/F5/F9 check compares the generated area map and exact continued pixels.

At M3c the build prepared `work/world-data.bin` with the existing optional research
wheel, Unicorn 2.1.4 under `local-deps/python`. It executes unmodified original
terrain routines from the hash-checked EXE, with no RAM capture dependency.
The C runtime needs no emulator. BTW1 is an 80-byte provenance/area/seed header
plus 36,864 tiles, default seed 123456. This is a bounded generated cache, not an
original static world file. Nine sector hashes, all 4,096 MAP1 overlay tiles,
malformed-cache rejection, saved-clock rendering and closed border values pass.
F4 is a frontend view toggle; it does not change logical actions or campaign gates.

Regenerate new numeric fixtures only during original research:

```sh
python3 tools/make_combat_live_turns.py
python3 tools/make_combat_waypoints.py
python3 tools/make_fire_vectors.py
python3 tools/make_effect_vectors.py
python3 tools/make_terrain_animation_vectors.py
python3 tools/make_training_combat_vectors.py
python3 tools/prepare_world.py --fixture tests/fixtures/world-sectors.txt
```

See [M3c evidence and limits](M3C_PROGRESS.md). All 1,287 reference content/mode/
mtime entries match the baseline. No assets or RAM enter the committed fixtures.

## M3a manual weapons combat

The historical M3a **16 CTest suites** and the **5214-input** ordinary combat/victory/report
route pass, with **20 fresh-process continuations**. Native X11 combat,
six real-time F5/F9 contexts and headless ASan/UBSan/LeakSanitizer pass.
The shell stays stationary by the user's request; original comparisons retain
the observed moving-target AI through a dedicated comparison entry point.
See [combat evidence](M3_COMBAT_EVIDENCE.md) for prerequisites and limits.

```sh
ctest --test-dir build --output-on-failure
python3 tools/make_combat_replay.py
python3 tools/native_smoke.py --combat-only
./scripts/test-sanitize.sh
```

The 5219-tick accelerated SDL route measured **4.95s**, versus **167.01s** at
normal pacing, with identical complete inputs, final state and pixels. Real-time
save checks cover computer prompt, route preview/confirmation, weapons, target
and turn execution; each saved-state continuation and final frame matches the
headless renderer. Core checks compare original arrow glyphs in all eight
directions before/after route confirmation and after actual movement. Graphics
options cannot change numeric combat state, and the firing indicator resumes
from a save. M3a used BTPE/v14; historical M3b used BTPF/v15 as described below.

## M3b physical attacks, Mechit-Lube and two encounters

**Historical M3b: 19 CTest suites passed.** Primary comparisons add **600** physical/personal
weapon cases, **128** enemy decisions/paths and **105** encounter/apprenticeship
cases. The 35978-input ordinary five-assignment/Mechit-Lube route has 35
fresh-process continuations; the 5202-input Kick-only victory has 13. A C suite
makes 109704 assertions, restoring before each ordinary input and checking
kicks/ammunition, damaged hips, walk/run/jump heat, target cycling, defeat/flee,
course payment/refusal/decline/repeat and atomic invalid-save rejection.

```sh
ctest --test-dir build --output-on-failure
python3 tools/make_training_combat_replay.py
python3 tools/make_training_combat_replay.py --kick
python3 tools/native_smoke.py --training-combat-only
./scripts/test-sanitize.sh
```

Native X11 routes preserve complete inputs, final state and pixels. Nine new
real-time F5/F9 checks restore Kick selection/order, run/jump preview, Mechit
confirmation/completion and turn execution with exact headless continuation
and pixels. The five-mission route took **34.24s / 35983 ticks** versus its
normal **1151.46s** duration; the Kick route took **4.86s / 5207 ticks** versus
166.62s. Headless ASan/UBSan/LeakSanitizer and historical comparisons pass.

Focused tests reuse saved ordinary-play checkpoints. New original rules run
bounded instructions, avoiding repeated DOS sessions; a full input-only route
still checks progression from the start. The native replay bound is 131072
ticks to accommodate the longer funding/progression route. Normal play pacing
is unchanged. Full original multi-actor initiative/turn parity, persistent
terrain fire and owned-mech services remain unverified/unimplemented; see
[M3b evidence](M3B_TRAINING_EVIDENCE.md).

## Native commands

Run these commands from the checkout root.

```sh
./scripts/build.sh
./build/btech-port --data "Original DOS"
./build/btech-port --replay tests/fixtures/citadel-hall.actions
./build/btech-port --replay tests/fixtures/citadel-katrina.actions
./build/btech-port --replay tests/fixtures/citadel-arrival.actions
./build/btech-port --smoke-shops --replay tests/fixtures/reference-shops.actions
./build/btech-port --smoke-replay --replay tests/fixtures/reference-bank.actions
./build/btech-port --replay tests/fixtures/reference-bank-rates.actions
./build/btech-port --shop-talk-checkpoint armor
./build/btech-port --shop-talk-checkpoint weapon
./build/btech-port --conversation-checkpoint --replay tests/fixtures/citadel-talk.actions
./scripts/test.sh
./scripts/test.sh --x11
./scripts/test-sanitize.sh
```

The build script uses our proven EXEPACK reader through `tools/prepare_talk.py` to generate ignored `work/talk-data.bin` and its provenance sidecar from the audited original executable. BTT6 has 87 strings and the original 2048-byte font in 4937 bytes (420-byte header, 2469-byte text blob). It then selects installed host GCC 15.2/CMake and clears inherited Conda compiler/linker flags for its child commands. Direct builds with this shell's older Conda linker fail on host libc's `.relr.dyn`. No shell or Git configuration changes or network calls are needed. Outputs are `build/btech-port`, `build/btech-headless`, `build/btp-tests`, `build/btp-script-tests`, `build/btp-npc-tests`, `build/btp-shop-tests` `build/btp-bank-tests`, `build/btp-save-tests` `build/btp-school-tests` `build/btp-training-tests` and `build/btp-anm-tests`. Python is required for conversion/testing, not by the running C game.

The runtime reads MAP1, BTTLTECH, MECHSHAP, BTSTATS, CITADEL, COMSTAR, ARMOR, WEAPON, TRAINING, BARRACKS, LOUNGE, REPAIR, BTBORDER and all 22 ANMs directly, plus the local EXE text cache. For another resource/cache location, run `python3 tools/prepare_talk.py --data DIRECTORY --output CACHE` and pass `--data DIRECTORY --dialogue-data CACHE` to the executable. Wrong source/image hashes, malformed caches and missing files fail visibly. See [Talk provenance](M2_TALK_EVIDENCE.md) and [banking evidence](M2_BANKING_EVIDENCE.md).

SDL2 2.32.4 runtime is installed; development headers are under ignored `local-deps/sdl2/`. Conventional SDL2 installations also work; `SDL_GetTicks64` requires 2.0.18 or later. With a normal compiler environment:

```sh
python3 tools/prepare_talk.py
cmake -S . -B build -DCMAKE_BUILD_TYPE=Debug
cmake --build build
```

Core/data/pixel tests build without SDL using `-DBTP_FRONTEND=OFF`. Synthetic CTest suites can build without original assets/cache; corpus/native checks require them. The Windows build is now checked under Wine; see the current verification above.
Physical Windows drivers and hardware remain unverified.

Arrows move/select; held perpendicular arrows form a diagonal while walking/driving. Keypad 1/3/7/9 and End/PgDn/Home/PgUp move diagonally; keypad 2/4/6/8 moves cardinally. Enter/Space confirms/continues; Backspace declines entry or recovers unsupported choices; F3 toggles diagnostics; F5 saves; F9 loads; R restarts; Esc quits. In bank amounts, digits type (maximum seven), Backspace erases, Escape clears to 0 without quitting/submitting, and Enter submits; Space is ignored. The 32ms step, key repetition, delays and flushing are **APPROXIMATE**. Replays accept lowercase `up`, `down`, `left`, `right`, `up-left`, `up-right`, `down-left`, `down-right`, `idle`, `accept`, `cancel`, `0`–`9` and `clear`, one per line:

```sh
./build/btech-port --record work/my-walk.actions
./build/btech-headless --replay work/my-walk.actions --trace --frame work/my-walk.ppm
```

Records include idle ticks. Restart is visibly refused while recording because reset is not a replay action. Unknown actions fail. The VM supports the bounded Citadel, bank, two-shop and Mechit-Lube menus, Hall, Katrina/repeat, `F5 0C` local Talk, F6 Yes/No, positioned cash/account text and exit/re-entry. Bank native actions `06/07/08` handle accounts/buy/sell with serializable company selection and amount entry. Class services `04/05` implement the verified personal-skill courses. Training services `01/02/03` implement six MechWarrior launch/result/return loops; action `43` delivers Rick's lounge invitation. Mechit-Lube actions `14/15/16` handle Jason's apprenticeship and `17/20/29/44` support the early no-owned-mech service/menu contexts. Later assignments, owned-mech services and nonlocal Talk contexts remain explicit faults. Failed choices roll back story/result/cash/investment/equipment/technician writes across restored pauses; Backspace recovers to the menu. This recovery is a prototype control, not original behavior. Headless faults return failure and can still write diagnostic frames.

## ComStar and both shops' Talk oracle

```sh
python3 tools/reference_session.py --script tools/reference-bank.json
python3 tools/reference_session.py --script tools/reference-bank-rates.json
python3 tools/reference_session.py --script tools/reference-armor-talk.json
python3 tools/reference_session.py --script tools/reference-weapon-talk.json
python3 tools/verify_m2f.py
python3 tools/verify_m2f.py --live
build/btp-bank-tests "Original DOS"
python3 tools/native_smoke.py --m2f-only
python3 tools/native_smoke.py --bank-input-only
```

The committed bank/rates fixtures use ordinary inputs and an unpatched working
copy. They compare 33 + 29 checkpoints, all three balances and exact original
text hashes. `bank-frames.csv` records 460 stable samples during the fixed-player
outdoor wait; every one of its 459 complete steps matches cash/accounts, cap,
all eight NPCs, phase/timer/RNG/search/bias. Both wraps match: `[30,1,1]` plus
cash 3 becomes `[31,0,2]` plus cash 18, then assets 51 suppress the next updates.
Original adjacent-human collision establishes a single half-coordinate footprint.

Shop Talk has 28 Armor and 48 Weapons ordinary-route/empty checkpoints, then 11
controlled occupied-handler checkpoints per shop. Each explicit precondition
places slots 1 and 4 in the room with timers 5/7 and result 91; a before/after
audit records exactly the occupancy/result writes in the child emulator. No
resource, executable or save is patched. Default gameplay uses ordinary NPC
travel. Controlled snapshots establish name ordering, Done, remembered selection,
both replies/result clearing and return; they do not prove natural occupied-shop
arrival. Outdoor post-exit timers are excluded from that disabled-travel demo.

`--live` rechecks all 160 checkpoints against the ignored original RAM exports,
full BLD/native text bytes and cursor/party. To export a new run, use
`--export bank|bank-rates|armor-talk|weapon-talk --reference-run DIRECTORY`;
do not overwrite factual fixtures until its observation/projection is reviewed.
The original numeric editor buffer after a receipt may contain formatted cash,
not the earlier typed amount. Recorded keys/frames establish the latter.

The bank C suite restores/re-encodes/continues all 7297 ticks of six replays and
checks synthetic arithmetic/input/atomic-validation/migration/rollback cases.
Native X11 runs bank (419 ticks), rates (2247), Armor Talk (19), Weapons Talk
(19) and synthetic editing (349); each full action record and final JSON equals
headless replay. The synthetic editor check appends leading zero, digits,
Backspace, Escape clear and Enter to the verified bank-entry prefix, and ends
with cash 5/investments `[30,0,0]`. It is not an additional DOS observation.
Whole scripts use private displays and close automatically; no terminal input
is sent one key at a time.

## Two-shop oracle and replay

```sh
python3 tools/reference_session.py --script tools/reference-shops.json
python3 tools/reference_session.py --script tools/reference-shop-boundaries.json
python3 tools/verify_m2e.py
python3 tools/verify_m2e.py --reference-run work/reference-runs/1791690976267363973
python3 tools/verify_m2e.py --boundaries --reference-run work/reference-runs/1791691394449093827
python3 tools/native_smoke.py --shops-only
```

Both DOS runs use ordinary inputs, private displays, read-only snapshots and
unpatched work copies. The first records 50→0 for the flak vest and 15→13 for
the knife; final equipment is weapon 1, armor 1/protection 25. The second checks
No for both goods and insufficient funds for another vest, preserving equipment.
Its longer final wait receives another allowance (13→28). Modes/highlights are
checked against original frames; expected PCs/text ranges come from original
BLD paths, not a captured guest IP. [Shop evidence](M2_SHOPS_EVIDENCE.md) records
primary executable addresses and discrepancies in provisional native labels.

Committed fixtures are numeric fields, actions, resource offsets and hashes;
proprietary text and memory stay ignored. To re-export a run, use
`verify_m2e.py --export DIRECTORY` (add `--boundaries` for the second script).
Idle ticks derive from consecutive D323 observations, and that counter matches
at every checkpoint. The placement of original NPC frames between road keys
and wall-clock timing are excluded from route parity. Existing complete-frame
NPC verification remains separate.

## Save/load and paid Class verification

```sh
build/btp-save-tests "Original DOS"
build/btp-school-tests "Original DOS"
python3 tools/verify_m2g.py
python3 tools/verify_m2h.py
python3 tools/native_smoke.py --school-only
./build/btech-port --smoke-replay --replay tests/fixtures/reference-class-funded.actions
```

F5/F9 uses `work/player-save.btp` by default; `--save-file FILE` selects a slot.
`--load FILE` restores before a replay and `--save FILE` writes on successful
exit. Failed loads leave the current session intact; loading while recording is
refused. Native notices appear in the window title. Original GAME files are not
supported. See [save evidence](M2_SAVE_EVIDENCE.md) for failure and durability scope.

PASS: 12520 save-file assertions across 137 replay snapshots; 31 fresh-process
states with exact full-JSON restore and 1024-tick continuation. Native F5/F9
restores a partially entered bank amount, including after a missing-file error.
M2g BTP7/BTS1 migration and independently recomputed valid-CRC/invalid-state
rejection are checked.

PASS: 59197 school assertions; all subjects/ranks, price boundaries, mastery,
32-bit cash borrow, Withdraw, rollback, saturated countdowns and migration.
The 15 audit and 49 funded original checkpoints match exact text hashes,
cash/skills/story/menu state and frame counter. All 3271 route ticks restore
and continue identically. The two new frame captures match 460 complete outdoor
steps / 462 samples over all 70 observed NPC/RNG/economy fields; ranks and
countdowns use separate RAM checkpoints. Native SDL sends all 3093 funded-route
ticks and its complete final state equals the recorded headless replay.

The ordinary route funds a 75-credit course from 87 cash, raises the first skill
to rank 1, enforces cooldown 255→0 outdoors, then offers tuition 200 and refuses
with cash 27 unchanged. Higher ranks and the other subjects are supported by
primary instructions and boundary tests, not additional live paid-course traces.
Personal Class leaves mission counter 0 unchanged. M2j adds the first MechWarrior mission and barracks sleep separately. See [training evidence](M2_TRAINING_EVIDENCE.md).

## First mission, all goods, lounge and diagonals

```sh
build/btp-training-tests "Original DOS"
python3 tools/verify_m2j.py
python3 tools/native_smoke.py --training-only
python3 tools/native_smoke.py --diagonal-only
./build/btech-port --replay tests/fixtures/reference-diagonal-mech.actions
./build/btech-port --smoke-replay --replay tests/fixtures/reference-mission-pass.actions
python3 tools/reference_session.py --script tools/reference-mission-pass-sleep.json
python3 tools/reference_session.py --script tools/reference-full-shops-lounge.json
python3 tools/reference_session.py --script tools/reference-lounge-rick.json
python3 tools/reference_session.py --script tools/reference-diagonal-human.json
python3 tools/reference_session.py --script tools/reference-diagonal-mech.json
```

All 325 original checkpoints pass: mission success/sleep 100, failure 69,
full goods/ordinary lounge 77, controlled Rick lounge 8, diagonal human 19,
diagonal mission/entry 52. Text hashes derive directly from original BLD/EXE;
fixtures contain numeric projections and actions. Every observed new phase
saves, restarts and continues through an identical bounded tail. Quiz RNG/answer
selection, mech/human gait and terrain penalties are compared explicitly.
The 2219 training assertions include quiz failure, all loan choices, timer
boundaries, sleep/repeat gates, Rick/device state, invalid saves and continuation.
Full shop tests exercise exact/short/high-word funding, No and replacement
for all sixteen goods. Disk continuation now includes all 22 logical actions.

`full-goods` uses an audited 20000-credit test budget. `lounge` uses the explicit
Rick prerequisite from `lounge-rick-context.json`; default Talk supplies no
story precondition. Mission/diagonal routes use ordinary gameplay inputs.
The failed mission's corner wait is normalized to four native timer updates;
exact DOS CPU-time parity is excluded. Original dream animation 8/parameter 1 is now played and saved by M2m; sound remains absent.
The native quiz uses original diagram pixels and font with an approximate pointer UI.
M3a adds third-assignment manual weapons combat; later launches still fail
visibly before changing progress or the loan.
See [M2j evidence](M2_MISSION_EVIDENCE.md) for addresses, run identities and limits.

Native mission success/failure/all-goods/lounge runs match complete inputs and
final headless JSON. Real F5/F9 restores changed quiz, active mission and dream
states. The diagonal check sends actual X11 key events for keypad, Home/PgUp/
End/PgDn, simultaneous perpendicular arrow chords, releases and bank keypad
amount editing; complete native records and final JSON match headless replay.
The default full native smoke includes both new groups. Private displays close
automatically and use no interactive terminal input.

## M2k–M2m rubble, cadet gates and animations

```sh
python3 tools/verify_m2kl.py
python3 tools/make_training_replay.py
python3 tools/verify_animations.py --frame work/rubble-result.ppm --dream-frame work/rest-wake.ppm
python3 tools/native_smoke.py --rubble-only
./build/btech-port --smoke-replay --smoke-fast --replay tests/fixtures/ordinary-rubble-story.actions
```

The first verifier compares 181 original state/text checkpoints under three
explicit original RNG prerequisites and tests 100 fresh-process continuations.
The second runs an independent 3940-input native progression with no edits;
it writes `work/rest-wake.ppm`, while the first writes `work/rubble-result.ppm`.
The animation verifier checks all 22 files, original RAM observations, font
identity and both pixel crops. Source images/RAM remain ignored; fixtures store
only numeric observations and hashes. ANM timing normalizes 70Hz VGA retraces
onto the fixed 32ms clock, excluding original decode cost and keyboard buffering.

A fresh ordinary original run can be captured with:

```sh
python3 tools/reference_session.py --script tools/reference-rubble-story.json
```

The audited successful run is `work/reference-runs/1791705480602565515`.
Exporting its facts uses `verify_m2kl.py --export` and
`verify_animations.py --export`; the ordinary native route generator uses
`make_training_replay.py --generate`. Export/generation requires that ignored
original capture; ordinary regression execution uses committed fixtures and
local original assets only. Do not replace factual fixtures without reviewing
their projection. [Evidence and limits](M2_RUBBLE_ANIMATION_EVIDENCE.md) document
the long-wait RNG gap, live Wasp coverage and instruction/test-only Locust branch.

## Historical internal state encoding (M3b)

The table below describes that earlier milestone; current BTPe/v40 additions
are documented above and in `port/core/game.c`.

`BTPF` (version 15) was the then-tested **2048-byte internal core encoding**
(2064-byte BTS1 file), stored by F5/F9 inside a 16-byte length/CRC envelope.
Its annex adds seven-unit combat, enemy orders/paths, target selection, Kick
and defeat; technician/apprenticeship and their rollback values persist too.
BTPD/v13 and BTPE/v14 migrate from their historical 1024-byte payloads.
BTPD introduced combat and the high allowance byte; BTPE added a
three-tick firing-indicator countdown. BTPD migration starts without an active
indicator. Previously planned target paths in old combat saves cannot move the
stationary shell after loading. BTPC/v12 retains its historical 512-byte size
and migrates with no active combat. Original GAME compatibility is unimplemented.

Earlier saves retain quiz/mission/entry direction, story/checkpoint bytes, cap
rollback, animation request/progress and walking indices; older saves start
missing gait at the first frame for the stored facing. BTP7 (384 bytes) migrates
with zero personal-skill ranks and no active course. BTP6 (320 bytes) migrates
with empty investments/no bank service while preserving cash/equipment. BTP1
(24), BTP2 (64), BTP3 (128) and BTP4 (160 bytes) disable travel because they
never stored its clock. BTP4 retains Talk/occupancy; earlier versions carry none.
BTP5 (224 bytes) migrates the recorded unspent baseline to cash 35 when its
pending allowance marker is set, otherwise 50 when travel is enabled. Legacy
equipment defaults to zero where missing. Migration reconstructs only fields
the old format could represent.

Fields through byte 449 keep their historical positions; magic/version is
BTPF/15. BTPA/v10 (448 bytes) and BTPB/v11 (512 bytes) migrate with no active
animation. BTPB introduced rubble/mech-rank fields; BTPC added cutscene progress.
Words/ticks are little-endian; reserved bytes must be zero. Fields added since BTP2:

| Byte offsets | BTPF field |
|---|---|
| 59–65 | Story bytes 16–22; bytes 0–15 remain at 24–39 |
| 66 | BLD text span count, bounded to eight |
| 68–99 | Eight 16-bit `(offset,length)` pairs; unused pairs zero |
| 100–122 | Story rollback checkpoint |
| 123 | Checkpoint-valid byte |
| 124–127 | Talk phase, remembered NPC selection, occupant count/mask |
| 128–143 | Eight packed-state/occupancy pairs |
| 144–147 | Room, reply actor, D33A result, D339 recruitment context |
| 148–149 | Result rollback checkpoint, visible scenario marker |
| 150–152 | NPC system disabled/lazy/ready, original phase, native tick remainder |
| 153–159 | Three RNG bytes, 16-bit search counter, candidate bias, explicit fault |
| 160–199 | Eight `(packed X word, packed Y word, direction byte)` records |
| 200–201 | Outdoor loop timer, assets-below-cap marker (validated against cash + investments) |
| 67, 202–223 | Reserved zero |
| 224–232 | 32-bit credits, 16-bit cap, weapon/armor/protection bytes |
| 233–237 | Story byte 39, its rollback, Yes/No selection, native service, cash insertion index |
| 238–241 | 32-bit displayed cash snapshot |
| 242–272 | Independent remembered selectors for menu IDs 0–30; unsupported IDs zero |
| 273–277 | Confirmation target, current text column/row, cash-present marker |
| 278–293 | Eight column/row bytes for original text spans |
| 294–300 | Credit/weapon/armor/protection rollback checkpoint |
| 301–319 | Reserved zero |
| 320–331 | Three unsigned 32-bit investment balances |
| 332–343 | Three investment rollback balances |
| 344–347 | Bank phase, company, outcome, clipped-request flag |
| 348–355 | Unsigned 32-bit available balance and transferred amount |
| 356–363 | Seven-digit editor buffer with zero terminator/tail |
| 364 | Account-display flag |
| 365–383 | Reserved zero |
| 384–386 | Three personal weapon-skill ranks, each 0–4 |
| 387–389 | Skill rollback ranks |
| 390–393 | Course phase, selected subject, prior rank and outcome |
| 394 | Player walking index, original frame minus 16 (0–15) |
| 395–402 | Eight NPC walking indices (0–15) |
| 403–406 | Story indices 45,46,47,51 |
| 407–410 | Rollback values for indices 45,46,47,51 |
| 411–412 | Allowance-cap rollback word |
| 413–416 | Animation request/parameter, mech-result insertion selector/index |
| 417 | Pending entrance action, including diagonals |
| 418–424 | Quiz phase, selected label, round, point, failure and 16-bit used-point mask |
| 425 | Reserved zero |
| 426–433 | Mission phase, corner/warning/idle, gait/direction and 16-bit elapsed |
| 434–436 | Assignment, rubble objective index and underlying tile |
| 437–440 | Two mech skill ranks and their rollback values |
| 441–445 | Animation active context, kind, step, cycle and hold |
| 446–449 | Remaining retraces and fixed-clock fractional remainder |
| 450–451 | Story/checkpoint index 52: high allowance bytes |
| 452–455 | Technician, apprenticeship flag and rollback values |
| 456–459 | Story/checkpoint indices 24 and 32 |
| 460–511 | Reserved zero |
| 512–877 | Combat units (125-byte records plus position/heat), UI/options/orders, counters, paths and last shot |
| 878 | Firing-indicator countdown, 0–3; reserved zero in BTPD/v13 |
| 879–895 | Reserved zero; legacy combat prefix remains 384 bytes |
| 896–908 | Unit count, current target, Kick, defeat, last attacker/target and seven infantry flags |
| 909–1713 | Five additional combat records, movement/gait state and paths |
| 1714–1802 | Additional enemy modes, six enemy order lists and fired masks |
| 1803–2047 | Reserved zero |

BLD text spans concatenate exact bytes without added separators. Native Talk suspends after its operand, clears BLD spans and assembles text from checked EXE/MAP1 references. Bank text combines original literals, numeric input and positioned account values; the digest represents that documented concatenation, not pixel equality. Original case/spaces and bank color controls survive the cache. Decoding validates native PC, occupant mask/count, actor, result, bank phase/editor and checkpoint consistency. More than eight BLD spans, malformed operands/targets, unsupported indexes and exhausted instruction budgets stop explicitly. The sparse story model covers `D30C[0..22]` plus indices 24,32,39,45,46,47,51,52 and explicit native contexts. Index 23 is the separately modeled outdoor timer; other indexes in 23–38 remain unsupported in the VM. CLI `story_flags` keeps its prior 23-byte projection; Mechit-Lube flags, `shop_refusal`, `recruitment`, `talk_result`, `device` and `allowance_cap` expose the additional fields separately. Restore callers must supply the active slot's BLD via `btp_building_bld`. Immediate purchase/account-display services finish inside one tick; Talk and bank input serialize suspended services. Receipts wait on original bytecode FB, without an extra native pause.

## Passed checks and scope

| Check | Actual result | What it establishes |
|---|---|---|
| CTest sprites | PASS, 848 assertions | Atlas bounds, black outline/transparency, palette, 8×8/24×24 clipping, extreme coordinates, eight gait programs, water rule and BTP8/BTP9 migration. |
| CTest core | PASS, 269 synthetic assertions | RLE/map bounds, movement/collision, edges, state restoration/validation, palette and mixed-case glyph regression. |
| CTest script | PASS, 58 synthetic assertions | BLD size/decrypt/bounds, unsupported operations/index/font/scene/menu, byte wrapping, signed tables, concatenation, span limits and native suspension/return. |
| CTest NPC | PASS, 24 synthetic assertions | RNG vectors, first/later allowance wraps, proximity freeze, positive/zero arrival, expiry, timer guard, BTP9 validation/restoration and BTP4 migration. |
| CTest shops | PASS, 40 synthetic assertions | Variable menus/targets, F6 branches, F0 bounds, sparse state, dynamic cash bounds, native-service budget. |
| `build/btp-shop-tests "Original DOS"` | PASS, 33253 assertions | Restore/continue all 6137 ticks of two full shop replays; 49/50 and 1/2-credit boundaries, No, unsupported-context recovery and all sixteen goods, malformed/atomic state, allowance overshoot, BTP5 migration. |
| Shop differential | PASS, 56 purchase + 65 boundary checkpoints | Original cursor/party, complete RAM BLDs, exact text hashes, menus/confirmation, credit/result/equipment changes and return; ordinary inputs only. |
| Native X11 shops | PASS, 3064 ticks | SDL input/presentation through both purchases and outdoor return; full final JSON matches headless recorded replay. |
| CTest bank | PASS, 16 synthetic assertions | Pre-update cap comparison, account RNG schedule, wrapping arithmetic and Baker growth threshold. |
| `build/btp-bank-tests "Original DOS"` | PASS, 78178 assertions | Restore/re-encode/continue all 7297 new replay ticks; amount editing, unsigned transfers across all three companies, zero/clipping/refusals, BTP6 migration, rollback and malformed atomic state. |
| Bank/shop Talk differential | PASS, 160 original checkpoints | 33 bank + 29 rates + 28 empty Armor + 48 empty Weapons + 11 occupied per shop; original cursor/party, BLD/native text, cash/accounts, flags/results/menu memory and return. Occupied handlers use controlled preconditions. |
| Bank outdoor oracle | PASS, 459 complete frame steps / 460 samples | All 70 numeric fields, two wraps, account returns/allowance, complete NPC/RNG/loop/search equality; no capture gaps skipped. |
| Native X11 bank/Talk/editor | PASS, five checks | Bank 419, rates 2247, occupied Armor/Weapons 19 each, synthetic editor 349 ticks; complete recorded input/final JSON equality with headless replay. |
| `build/btp-tests "Original DOS"` | PASS, 5776 assertions including synthetic checks | 14 MTPs/12 graphics; prior Citadel routes; Talk Done/result/retention, exact lengths, restored pauses, corrupt state/cache, rollback, BTP1/BTP2/BTP3 migration. Multiple occupants/wrap are structural tests, not live parity claims. |
| `build/btp-script-tests "Original DOS"` | PASS, 95 assertions including synthetic checks | Authentic menu/Hall/Katrina texts/effects, repeat denial, retention, exit, native Class/menu suspension and F5 0C continuation. Unknown-action rollback remains covered using a test-owned corrupted BLD copy. |
| Python unpacker/converter | PASS, 4 tests | Synthetic stream/header/run rejection, actual image hash/anchor, deterministic cache/address/string-hash provenance and wrong-version rejection. |
| Movement projection | PASS, 31 original states / 30 actions | Positions/gate match original cursor and party[0], including repeated wall/hedge blocks; all 88 original hashes match. |
| Hall projection | PASS, 16 original checkpoints / 20 native states | Positions, gate, 16 bytes, pending step/exit, seven text digests, six waits and retained selection. |
| Katrina projection | PASS, 20 original checkpoints / 20 native states | Positions, gate, bytes 0–21, first-visit persistence, denial, re-entry highlight and four text hashes. Byte 22 only compared before outdoor countdown resumes. |
| Talk projection | PASS, 10 controlled + 3 unmodified empty-room checkpoints | Positions, bytes 0–22, exact 42-byte menu/162-byte reply/47-byte empty response, Done preserving result, NPC clearing result, both selections and return/exit. NPC arrival and post-exit timers excluded. |
| NPC oracle and natural route | PASS, 1741 NPC assertions; 570 complete frame steps, two arrivals, 56 player/story checkpoints | Exact observed positions/destinations/directions/timers/phase/loop/RNG/search; 68 player-movement gaps skipped. Persistence at every checked frame; ordinary-input arrival/reply/return with original text hashes and building suspension. |
| Native SDL dummy/private X11 | PASS, four short regressions plus X11 natural arrival | Window, SDL input/presentation, bounded exit and records: movement 8 ticks; Hall/Katrina/Talk 24 each; full arrival/reply/exit 2621. Actual native final JSON equals headless replay including NPC/RNG. |
| ASan/UBSan/LeakSanitizer | PASS, headless core/data/pixels/VM/NPC/economy/corpus and all earlier/new bank/shop-Talk replays | No detected address, undefined-behavior or leak errors in these paths. SDL/backend not sanitizer-instrumented. LeakSanitizer requires execution outside the ptrace sandbox. |
| Training/diagonal C suite | PASS, 17269 assertions including synthetic checks | Quiz failure and loan choices, timer thresholds, terrain and blocked diagonal gait, sleep gates, Rick/device branch, invalid saves and continuation. |
| M2j differential | PASS, 325 checkpoints | First mission success/failure/sleep, all goods, lounge and human/mech diagonals; exact text/state/gait/terrain and fresh-process continuation. Controlled funding/Rick prerequisites and timing normalization remain explicit. |
| M2k/l comparison | PASS, 181 original checkpoints and 100 fresh-process restarts | State/text/rubble/gating under three explicit original RNG prerequisites; unseeded long-wait NPC/RNG parity remains open. |
| Ordinary native progression | PASS, 3940 logical inputs | Both results, sleep and rested third briefing with no state/RNG edits. |
| ANM decoding/oracle | PASS, 198 frames across 22 files; 39 original buffers | Independent C/Python byte equality, original packed-frame hashes/offsets, malformed input and sequence/timing checks. |
| Font/border/dream pixels | PASS, 2048 font bytes, 183 border cells, 7744 dream pixels | Original RAM font, frame geometry/colors and final O8 RGB crop; whole-screen parity is not claimed. |
| Save files | PASS, 17413 assertions / 175 replay snapshots | File integrity, atomic rejection, legacy migration and every action's restored continuation. |
| Combat instructions | PASS, 2099 primitive + 896 shot + 779 navigation + 648 cooling cases | Original numeric rules/records/RNG; separate LOS bounds diagnostic is not counted as original parity. |
| Combat turn projection | PASS, 35 original turns | Original moving-target AI enabled explicitly; positions/directions/heat, full record hashes and RNG through destruction, controlled prerequisites. |
| Combat C integration | PASS, 20120 assertions | 5214 restored input continuations, stationary shell, arrow glyphs/actual movement in eight directions, graphics-independent rules, three loan/withdrawal paths and v12/v13/v14 migration. |
| Combat ordinary replay | PASS, 5214 inputs and 20 fresh-process continuations | Three assignments, victory/report/exit and 500 allowance cap; no state/RNG edits. End-to-end combat victory uses Locust. |
| Combat native X11 | PASS, 5219 ticks and six F5/F9 contexts | Exact complete input/state/frame equality; real-time restored continuation and pixels. Accelerated route 4.95s; normal tick duration 167.01s. |
| Reference guard | PASS, 1287 entries | Both supplied trees match content/mode/mtime/entries/symlinks, including reference Git metadata. Access times excluded. |

Repeated canonical outputs are identical and unknown input fails. Original credits stay 35 in the short Citadel traces. M2e added two purchases; M2f adds actual balances and returns in the local 50-cap economy. Wider economy/day progression remains deferred. Screens establish modes/highlights/order; PCs are bytecode-derived. None of these checks establishes full timing, global RNG, pixels, Windows or campaign parity.

`test.sh --x11` adds private-display SDL scenarios and closes automatically.
Long replays use `--smoke-fast`; each logical 32ms tick still polls SDL, consumes
one action and renders a frame. Final records/state/pixels are compared with
headless replay. The 3945-tick rubble/story run measured 3.63 seconds versus
126.24 seconds at normal pacing (about 35× for this replay). Short real-key,
walking/animation and F5/F9 probes retain real-time pacing. Normal gameplay
and smoke runs without this flag keep normal pacing.

Use `python3 tools/native_smoke.py` for the complete native suite. Focused
options are `--shops-only`, `--m2f-only`, `--bank-input-only`, `--save-only`,
`--school-only`, `--sprites-only`, `--training-only`, `--diagonal-only` and
`--rubble-only`. The latter covers an ordinary two-mission/rest route and four
real-time F5/F9 animation/pickup/carrying checkpoints. Test complete scripts;
no interactive terminal input is sent. Plain `test.sh` needs no display/audio
device. Sanitizers cover core/data/software rendering, without instrumenting
SDL/backend. Run focused checks during changes and the full suites at a
milestone boundary; do not repeatedly recapture unchanged DOS observations.

## NPC arrival original comparison

[NPC evidence](M2_NPC_EVIDENCE.md) records primary addresses, the initialized baseline and the limits of the RNG schedule:

```sh
./build/btech-port --replay tests/fixtures/citadel-arrival.actions
python3 tools/verify_m2d.py
build/btp-npc-tests "Original DOS" tests/fixtures/npc-frames.csv
python3 tools/reference_session.py --script tools/reference-npc.json
python3 tools/verify_m2d.py --reference-run work/reference-runs/1791689346416199589
```

Substitute the printed directory for a fresh reference run. The whole JSON script uses ordinary keys, a read-only NPC observer and an adaptive bounded wait for arrival. The observer polls only its child emulator and requires two identical numeric projections before retaining a sample. `wait-npc` observes genuine hidden coordinates/nonzero stay timer; `keys-fast` reaches the entry prompt before expiry. No guest context is injected. Raw screenshots/RAM stay ignored; the committed CSV/JSON contain only numerical facts, actions and hashes.

The final original M2d run yielded 639 stable observations. The verifier matches 570 complete outdoor frame steps and two arrivals, explicitly skipping 68 gaps with missing player movement before resuming from the next captured state. Each verified frame checks identical continuation after current BTPF encode/decode. It compares NPC position, destination, direction, packed/timer pairs, phase, loop timer, RNG and search/bias; it does not claim equality across skipped intervals. The first wrap consumes three account RNG draws, later wraps none, for that unspent 35-credit/50-cap baseline. M2f now extends the model to actual balances/returns and another 459 gap-free full frame comparisons. M2h adds the saturated outdoor countdowns for story bytes 20–22; wider day/cap progression remains deferred.

The default native route has 2612 logical ticks, including idles, and ends on the original 162-byte reply. Fifty-six player/story checkpoints compare by non-idle input ordinal; elapsed-time NPC fields at route checkpoints are excluded from this projection. The frame corpus establishes their step behavior separately. Native entry/building suspension and return/exit pass. `--smoke-arrival --replay tests/fixtures/citadel-arrival.actions` sends the entire route through SDL events, appends nine return/exit/idle actions, and closes at tick 2621. The X11 test compares actual native JSON with its headless replay, including every NPC/RNG field.

Original/native reply frames were visually inspected for mixed case and readable text. M2i now replaces the green markers with verified atlas sprites; the historical M2d trace did not record animation frames. Full startup, exact wall-clock cadence, world/edge/party rules, player movement against NPCs, global RNG/economy and pixels are outside parity. The separate M2c handler checkpoint keeps travel disabled and is never used to establish natural arrival.

## Talk original comparison

A quick Citadel visit from the normal initialized start is empty. Talk shows its original response and returns. The earlier isolated NPC handler is also playable in a visibly labeled controlled scenario:

```sh
./build/btech-port --conversation-checkpoint --replay tests/fixtures/citadel-talk.actions
python3 tools/verify_m2c.py
python3 tools/reference_session.py --script tools/reference-talk.json
python3 tools/verify_m2c.py --reference-run work/reference-runs/1791685774441704966 \
    --empty-reference-run work/reference-runs/1791684527855747449
```

The native replay opens on the NPC reply; Enter/Space returns to the Citadel menu. Without `--replay`, five Up, Enter, three Down, Enter opens the NPC menu. Done returns immediately. The NPC opens the authentic reply. Both menus retain selection independently. Recording/replaying this scenario requires `--conversation-checkpoint` in both commands: action logs do not carry initial-state metadata.

The original script applies an **explicit controlled precondition** at the initial Citadel menu. Only eight NPC pairs and D33A are written in the child emulator, with separate before/after audit and snapshot. No executable/resource/save file is patched. Default reference scripts remain read-only apart from normal gameplay. This verifies the handler under that precondition, not NPC travel or a naturally reached campaign state. The empty-room trace is unmodified. See [M2_TALK_EVIDENCE.md](M2_TALK_EVIDENCE.md).

The verifier reconstructs text directly from original EXE/MAP1 bytes, independently of the cache, and checks live RAM text/name sources and the full BLD payload. Byte 13 persists; Done preserves result 91; the reply clears it to 0. NPC equality is required in the building and excluded on exit, when original travel resumes. `--smoke-talk` exercises the full 19-action path plus five idle ticks. Native mixed-case text was inspected; glyphs/layout and imagery remain approximate. This local reply makes no RNG draw; outer-world dialogue and recruitment are unsupported.

## Katrina original comparison

[Katrina evidence](M2_KATRINA_EVIDENCE.md) records primary bytecode/machine-code findings and the bounded first-visit/repeat/exit/re-entry trace:

```sh
python3 tools/reference_session.py --script tools/reference-katrina.json
python3 tools/verify_m2b.py --reference-run work/reference-runs/1791683236787259649
```

Substitute the printed run directory for a fresh comparison. The successful original run has 20 checkpoints; the verifier matches cursor and party[0], bytes 0–21, recorded credits and full decrypted RAM payloads against the committed factual fixture and native replay. Four text hashes check original case and exact concatenation. Screens were inspected to establish dialogue order, modes and selection; the verifier does not infer them from an assumed DOS mode byte.

**Explicit exclusion:** the original sets byte 22 to 255, freezes it in the building, then counts down outdoors. The recorded exit/re-entry values depend on elapsed original-loop timing. Native state retains 255; no equality is claimed for that field after exit. Byte 6 does persist across exit/re-entry and is compared. Broader timer/day/economy parity is unfinished.

Without DOSBox:

```sh
python3 tools/verify_m2b.py
./build/btech-headless --replay tests/fixtures/citadel-katrina.actions --trace --frame work/katrina.ppm
```

`--smoke-katrina` exercises the 19-action loop through queued SDL events, then five idle ticks, ending on the re-entered menu with Leave selected. Native records are replayed against the same canonical state. Case-sensitive text rendering was also inspected in the generated native frame; original glyph shapes, wrapping and scene imagery remain approximate. These historical Katrina checks do not establish later mission-progress branches or original saves. M2h separately verifies paid personal Class and the outdoor countdown model.

## Citadel original comparison

[Citadel evidence](M2_CITADEL_EVIDENCE.md) records exact trigger/decrypt/opcode findings and confidence. Run the original and compare the printed run directory:

```sh
python3 tools/reference_session.py --script tools/reference-citadel.json
python3 tools/verify_m2.py --reference-run work/reference-runs/1791682077232453392
```

The input script waits through arrival/text rendering, selects Hall of Legends, advances six screens, selects Leave from the retained Hall highlight, and takes one south step. The verifier compares fresh original cursor **and party[0]**, 16 state bytes, unchanged credits and all 4328 decrypted bytes with the fixture/core. Seven native text digests are checked against the original resource. Snapshot mode labels come from captured screen observations; the verifier does not read an assumed DOS mode enum or claim that VM PC was captured from the live interpreter.

Without DOSBox:

```sh
python3 tools/verify_m2.py
./build/btech-headless --replay tests/fixtures/citadel-hall.actions --trace --frame work/citadel-hall.ppm
```

`--smoke-citadel` feeds a bounded set of logical controls through the native SDL event queue. Its records and screenshots remain in ignored `work/`. Error-branch checks require a failing process exit with `unsupported opcode`; they also verify explicit recovery. This does not establish the other Citadel choices, complete story flags, economy, pixel equality or original timing.

## Original-game reference sequence

Spice86 cannot run with this checkout alone: no dotnet executable, no matching external Spice86 tree, and no prebuilt reference executable. DOSBox 0.74-3 is the practical oracle. It executes an unpatched copy of `BTECH.EXE`, not UnBattletech's runtime.

One-time working copy, if absent:

```sh
mkdir -p work/dos
cp -a "Original DOS/." work/dos/
```

Reference command:

```sh
python3 tools/reference_session.py --script tools/reference-movement.json
```

The script selects `3` for VGA, `3` for hard disk, waits through startup, uses the recorded title/menu keys, then walks the road, the south wall, the hedge and the west wall. Intro/menu inputs remain part of the recorded sequence. Coordinates already exist during the initial question screen; the native slice begins directly at those initialized MAP1 coordinates and omits the original startup menus. This is a scenario fixture, not a claim to reproduce every new-game variable.

Every invocation creates `work/reference-runs/<unique-id>/`: `inputs.jsonl`, DOSBox/Xvfb logs/config, raw 320×200 PNGs, read-only guest-RAM exports, and JSON snapshots. `work/reference-latest.txt` gives the newest directory. The harness owns a private Xvfb display, focuses only its own DOSBox window, does not receive interactive stdin, and terminates both child processes. Files read/mounted by DOSBox are only under `work/dos/`; originals are never mounted writable. Failures stop the script rather than silently accepting absent captures.

To compare a fresh run with the native core and compute the frame report, substitute its printed directory:

```sh
python3 tools/verify_m1.py --reference-run work/reference-runs/1791680299506554032
```

`tools/verify_m1.py` uses Python's standard library for state comparison; Pillow is required only for the optional PNG/pixel report. All 88 original hashes are checked first. Regression fixtures contain only factual coordinates/actions and provenance; proprietary PNGs/RAM/resource bytes are kept out of the fixtures. Before launch, the reference harness also checks working-copy resources against the manifest, excluding mutable GAME saves.

**VERIFIED observations:** initial raw X/Y `0C45:C019` → half coordinates `(69,25)`, nominal cursor tile `(34,12)`; party[0] coordinates agree. Gate `85`; runtime UI selector `2`, narrow-panel value `1`, world-active byte `0`, scene bytes recorded as zero. `w014A` is `1` while movement works; interpreting the harness's historical `suspend` field as a global pause flag is unproven. Credits are `20` at the initial question snapshot and `35` in the later walk snapshot; allowance/timing parity is excluded from M1.

The game image is located using its known unpacked string offset `37A88`, then validated against BIOS data and entry bytes; the load segment in these runs is `01A2`. Common DS is load + `36DB`; the map-buffer DS is load + `1C6C`. Runtime selector pointers resolve state, UI and cursor storage. Reko's load base `0800` and old Spice86 aliases are not used as raw file offsets or native-core addresses. Original MAP1 payload bytes are present at guest offset `1F0FD`. The 24×24 working grid at map DS + `07AD` matches all 576 corresponding MAP1 tile IDs at map region origin `(24,0)` in the recorded start. It is not a tile-property LUT or proof of a static global world.

Cursor tile projection floors both half coordinates. Player collision in the recorded trace instead samples `ceil(x_half/2), floor(y_half/2)`: west moves `68→67` succeed although the nominal cursor enters tile 33, then `67→66` blocks on its wall. Tile ID threshold 85 and this offset rule reproduce the tested route. Generalization to additional scenes, multi-unit footprints and world edges remains **INFERRED/UNKNOWN**; native map edges currently block deliberately.

## Graphics comparison and exact deviations

All 64,000 independently decoded C BTTLTECH pixels match the secondary reference tilesheet under the standard EGA palette. MAP1 uses 16×16 tiles, block-normalized map data, and an observed terrain remap 5→9, 9→1. At the tested start, the original right panel begins at X=104; its map crop origin is `(464,104)` after the first east step, matching camera `x_half*8−96, y_half*8−96`. Native resolution is 320×200, scaled without filtering.

**VERIFIED for that frame:** 42,625 / 43,200 right-panel pixels equal, **98.669%**. The remaining 575 pixels include omitted NPC/sprite overlays and the approximate player marker; their complete causes are not assigned without further tests. The independently drawn left diagnostic panel replaces original status/animation/menu graphics. Whole-screen equality is not claimed. Palette/camera parity for other graphics modes remains **UNKNOWN**.

Remaining differences: no full NPC startup/world travel/followers, later campaign/day progression, owned-mech services/party assignment, wider encounters/combat, original GAME compatibility or audio. M3a implements bounded manual weapons training; M3b adds Kick, moving/retaliating opponents in the fourth/fifth assignments and early Mechit-Lube services. General computer control, persistent terrain fire, exact weapon effects and the waypoint queue remain deferred. M2k–M2m adds rubble/rest progression and launch/dream playback. M2j verifies the first mission/cap reward/sleep loop and all shop goods; wider progression remains deferred. M2f adds three local investment balances/returns and both shops' Talk to the earlier purchases/conversation. Unsupported actions still stop visibly. Original font and borders are verified; remaining layout, pauses and status imagery remain approximate. The 98.669% figure above is the historical M1 comparison frame, not current pixel parity. No complete campaign or global map is claimed.

## Dependency provenance

Packages were downloaded through the configured Ubuntu archive with `apt-get download` and extracted with `dpkg-deb -x`; no privileged system package installation or arbitrary remote script was used. Original-game graphics are loaded directly, not copied from the GPL project. Existing GPL tooling was exercised only on copies to audit decoding/round trips.

| Local package | Destination | SHA-256 |
|---|---|---|
| dosbox 0.74-3-5build2 amd64 | `local-deps/dosbox/` | `f7fabe8e4923ec503349f8c7466ab132395e83ba03aa1e382955c09f434c4433` |
| libsdl-net1.2 1.2.8-6build1 amd64 | `local-deps/dosbox/` | `3a060ffbfb07f8046ee78c7211fe67932717bc6a4f52daca9860cd60c3396dd2` |
| libsdl-sound1.2 1.0.3-9build4 amd64 | `local-deps/dosbox/` | `c02bfb7fe9e20189b4c5556f73acab4c1b53594db6ff10dde58d11be0be97d10` |
| libmikmod3 3.3.13-1 amd64 | `local-deps/dosbox/` | `f2b562ffcd8bf90947487ce3ded3363f2afeef0cce07e6732d1b691bb8d297ab` |
| libsdl2-dev 2.32.4+dfsg-1 amd64 | `local-deps/sdl2/` | `90a21699bdb8f6f491b92dba345a85b1ab865c54cd59c527b91603a2d1a13b17` |
| xvfb 2:21.1.18-1ubuntu1.1 amd64 | `local-deps/xvfb/` | `a980a874e0b5663ada7ff1f145ce91b87ba03a40bd5d4fde335bf6d0f1a4ed06` |

The harness supplies a process-local library path for DOSBox's extracted libraries and dummy audio. X11/XTest libraries and fonts were already present. There is no audio device dependency in the slice. These packages are local ignored dependencies, not new implementation source. No new dependencies were needed for M2a–M2m.


## M2i sprite verification

```sh
python3 tools/verify_sprites.py
python3 tools/native_smoke.py --sprites-only
./build/btech-port --sprite-preview
```

PASS: 376 original RAM crops / 45472 indexed pixels, 30 walking checkpoints,
four exact 8×8 player screenshot crops, 63 uninterrupted NPC animation frames
and fresh-process continuation. Native SDL movement emits exactly the replayed
headless pixels/state; the original-mech preview animates, presents the same
static grid and exits normally. F5/F9 also passes with the new walking state.
The complete regression and ASan/UBSan/LeakSanitizer suites include these checks.
A sandboxed sanitizer attempt failed because LeakSanitizer cannot run under
ptrace; the approved whole script runs outside that wrapper, with leak checking
still enabled. No dependencies or reference-directory changes were required.

M2i sources, export commands, exact evidence runs and remaining limits are in
[M2_SPRITE_EVIDENCE.md](M2_SPRITE_EVIDENCE.md). The historical M2i payload is 416
bytes, BTP9; M2j extended it to 448 bytes, BTPA/v10; BTPC/v12 uses 512 bytes;
historical BTPE/v14 uses 1024 bytes; BTPF/v15 uses 2048 bytes; BTPG/v16
used 4096 bytes. Current BTPI/v18 uses 16384 bytes, as described above.
Existing progress and old migrations remain covered.
Mech ownership, party combat and portraits were added in M3d–M3h. Remaining
status UI, whole-screen and complete timing parity are not claimed. The three
loan choices, earlier assignments, original combat/map frames and O0/O8
playback remain covered.
