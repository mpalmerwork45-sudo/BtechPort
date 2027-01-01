# Build and review a district

A district recipe adds a town to an existing planet, sets up dispatch and
links one to eight jobs. It produces ordinary maps, entrances, conditions,
contracts, encounters and tests. Once applied, these are editable in the
Construction Kit. The player needs no recipe interpreter or AI service.

[Switchyard recipe](../examples/authoring/district/switchyard.json) ·
[JSON schema](../schemas/district-recipe-v1.schema.json) ·
[Verified runs](TESTING.md#m6-batch-6)

## Try The Night Shift

Start in the repository root with the [Linux build](../README.md#build-and-run-on-linux)
and Python with Pillow and Tk. The default trial uses your own DOS 1.03
resources for CHI presentation. Keep the work directory private. Choose a
fresh output name for each run. No existing game or player save is required.

```sh
python3 tools/district_demo.py --output work/night-shift
```

This exercises a broken draft in isolation, repairs one door, tests the
result and compares every exported file with a fresh build. The checked-in
recipe already uses the working entrance. To play the completed game, run

```sh
d=work/night-shift
./build/btech-port --project "$d/game" --data "Original DOS" \
    --dialogue-data "$d/dialogue-data.bin" --combat-data "$d/combat-data.bin" \
    --world-data "$d/world-data.bin" --save-file "$d/player.btp"
```

Follow the road east from Mill Pond to Switchyard. Take **Accept job** at
Rail dispatch, engage the picket at the middle signal box, then **Report
back**. Accept the next job and travel farther east to the key shop.
Reporting twice for the same work earns no additional money. Retreat leaves
the job open. The two payments take the balance from 500 to 2,050 C-bills.

To edit the result, use `python3 tools/game_editor.py work/night-shift/source`.
For tests without DOS data, add `--independent` to the generator and use a
different output path. That version uses portable test art. Use the CHI
version for visual reference.

## Review a new district in the editor

Create a starting world with an unplaced depot layout and a protected pond.

```sh
python3 tools/district_demo.py --base-only --output work/yard-editor
python3 tools/game_editor.py work/yard-editor/source
```

1. Open **Project → Changes and protection → Review changes**.
   Choose **Commands or recipe…** and open
   `examples/authoring/district/switchyard.json`. The worker takes a
   snapshot including valid open forms. The project stays unchanged.
2. Inspect the proposed **Maps**, **Worlds**, **Events** and **Before / after**.
   Check the new doors, the two positions of the same patrol and the
   existing protected pond. The **Events** tab shows descriptions and
   branch destinations for editable sources.
3. In **Checks**, choose **Recipe tests**, then **Run full suite**. A
   suggestion or a ready preview alone supplies no gameplay evidence.
   **Reports → Check mission** also checks initial access and deployment.
4. Keep the three groups selected for a playable tested district.
   **Recheck groups** prepares a separate proposal for a subset. Story
   requires the layout and tests require the story. A layout alone has
   no dispatch, contracts or test cases.
5. **Apply changes** uses one Undo step. Undo restores the previous map
   and removes the generated story and suite. Redo restores them.
   **Save** writes the approved project. Reopen it and use **Play →
   Test suites and coverage** to edit or rerun the owned cases.

**Open review…** opens an existing CLI proposal for that same project
directory. To work with an unsaved project from an external process, use a
[local session](AI_AUTHORING_GUIDE.md#connect-an-external-author-to-the-open-editor)
snapshot, plan against its revision and submit the resulting `commands.json`
to the live session. A review for the snapshot has a different project path.

## Headless workflow

These commands use a separate portable world so you can run them without
any CHI resources. Use a fresh directory outside the project for each
artifact. For a CHI-backed world, supply `--data "Original DOS"` on preview
commands and the four paths in the play example on player checks and
automatic door searches.

```sh
python3 tools/author.py recipe list
python3 tools/district_demo.py --independent --base-only --output work/yard
python3 tools/author.py inspect work/yard/source --query objects --collection worlds
python3 tools/author.py inspect work/yard/source --query region \
    --collection worlds --id spur:world --rect 42 16 32 24
rev=$(python3 tools/author.py inspect work/yard/source | \
    python3 -c 'import json,sys; print(json.load(sys.stdin)["revision"])')
python3 tools/author.py recipe plan work/yard/source --expected-revision "$rev" \
    --file examples/authoring/district/switchyard.json --output work/yard/plan
python3 tools/author.py inspect work/yard/plan/after --query region --id spur:district
python3 tools/author.py inspect work/yard/plan/after --query context --id spur:signal
python3 tools/author.py review check work/yard/plan --suite work/yard/plan/scenarios/suite.json
python3 tools/author.py recipe replay work/yard/plan --output work/yard/rebuilt
```

The plan is a preview. Replay makes a fresh editable `source/` and playable
`game/`. Both operations leave the base untouched. Once you have inspected
the result you can approve it in the editor, or publish it to the closed
project and build a release in a new directory.

```sh
python3 tools/author.py review apply work/yard/source work/yard/plan
python3 tools/author.py source build work/yard/source --output work/yard/release
```

An expected-revision mismatch means the world, story, graphics or editor
metadata changed. Inspect again before generating a fresh proposal. Never
update the stamp on an old command file to bypass this check. A protected
conflict requires a decision from the project owner. These recipes request
no overrides. A retry of an already handled request cannot resurrect an
undone change.

### Find the right object

* **Context** returns an object, its write scope, source location and
  incoming and outgoing references. For `spur:signal`, the first job sets
  it, the second job reads it and the test suite checks it. Use
  `--collection entrances --id spur:box` for the local door, owning map and
  linked event. Use a collection to disambiguate a shared ID. Explicit
  references are candidates when IDs repeat across collections. Lua
  bodies are opaque.
* **Region** accepts a named region ID or a map or planet ID with
  `--collection maps` or `--collection worlds`. Rectangles are
  `x y width height` in the owner's tile coordinates, up to 32 × 32.
  Omit the rectangle for the first crop. The result includes extent, tile
  definitions and nearby objects. A planet crop shows both visible rows
  and the ground beneath town overlays, plus jigsaw IDs. Features record
  their original owner and translated bounds. Schedules and terrain
  changes describe possible states. Check a specific time in the player.
* Pass `--limit` and `--offset` for another page of references or
  features. Supply the first response's `--expected-revision` to stop
  if the project changes between reads. Lists also expose `town_layouts`,
  `flags` and the case names in `test_suites`.

### Fix a failed walk

Use the individual scenario's `report.json`. It records the failed
one-based step, zero-based JSON path, stable entrance ID, map and position.
The example below uses the retained broken source and report from the
first trial. The corrected live source has a different revision.

```sh
d=work/night-shift
python3 tools/author.py inspect "$d/district/after" --query context --id spur:box
python3 tools/author.py recipe repair "$d/district/after" \
    --report "$d/blocked/report.json" --find-frontage --output "$d/alternative" \
    --data "Original DOS" --dialogue-data "$d/dialogue-data.bin" \
    --combat-data "$d/combat-data.bin" --world-data "$d/world-data.bin"
python3 tools/author.py review check "$d/alternative" --suite "$d/district/scenarios/suite.json" \
    --data "Original DOS" --dialogue-data "$d/dialogue-data.bin" \
    --combat-data "$d/combat-data.bin" --world-data "$d/world-data.bin"
python3 tools/author.py recipe replay "$d/district" --repair "$d/alternative" \
    --output "$d/rehearsal"
```

`--find-frontage` checks the sibling `scenario.json` against the report
hash and reproduces the failed walk in a fresh player. It considers up to
12 nearby clear or rough tiles immediately south of walls within a Manhattan
distance of 12 tiles. It prefers the same column and skips occupied,
protected and invalid candidates. The search has a 45-second budget with
a 12-second player limit per probe. Each probe uses ordinary inputs through
the failed walk. Review the result in `frontage.json` and the paired maps.
Run the whole route and related cases before accepting. **Recipe tests**
on this repair opens the complete previously failing scenario.

**APPROXIMATE.** A reachable frontage might belong to the wrong building.
When the intended entrance is known, replace `--find-frontage` with
`--at 24 24` to propose those exact local movement coordinates. Manual
placement still needs route checks. Both modes require a current
`route.unreachable` entrance diagnostic. Interrupted movement, a search
budget limit, another planet and a missing transfer require separate
diagnosis. Automatic probing uses new-game scenarios. Checkpoint saves
are tied to the previous content fingerprint.

### Keep the build reproducible

Keep the district plan's `before/`, `plan.json`, `recipe.json` and
`commands.json`. For each repair keep `plan.json`, `failure.json` and
`commands.json`. Pass repeated `--repair` options in application order.
The replay recompiles the data and checks the command hash, base and result
revisions, protection rules and attribution files. It uses the retained
base even when the live project has moved on. It skips the live project,
after snapshots, report command lines and absolute paths in old reports.
Keep the full review folders as well if you want their screenshots,
scenarios, test evidence or the original editor review.

Replay covers complete, conflict-free proposals. It builds the recorded
candidate regardless of whether you applied it to a project. A partial
group selection, later manual edits or an explicit protection exception
constitute a different result. Keep a fresh source snapshot of that result.
Revisions cover authored data. A new receipt history can change
`AUTHORING.json` while preserving identical gameplay. Compare builds of
the same plan and repair sequence for full file equality.

## Author a different district

Use the [example](../examples/authoring/district/switchyard.json) as a starting
point. The accepted format is `btp-district-recipe-v1`. The CLI also
returns the structural schema with `recipe list`.

| Field | Meaning |
| --- | --- |
| `world`, `map`, `id` | Existing planet ID, new local map ID and new district region ID. Use namespaced IDs. |
| `layout`, `at`, `tiles` | Existing original map without doors, world tile origin and optional same-terrain substitutions. The linked variant has its own doors. Use `city.refresh` to refresh the shared layout. |
| `office`, `jobs[].site` | Each has a distinct ID, display name, local half-tile `at` and optional icon. Leave room for the whole party to approach. |
| `templates` | Each formation has one to twelve enemies with a kind, existing definition ID and signed half-tile offset from the party. Use `person` for infantry and `mech` for chassis including vehicles. |
| `jobs[].deploy` | Choose the formation and local half-tile `party_at`. Omit deployment for a noncombat visit. Instances have separate editable encounter IDs. |
| `facts`, `fact`, `requires` | Named Boolean variables. Each job earns one distinct fact. An optional prerequisite must come from an earlier job. |
| `jobs` | Ordered dispatch queue. Supply the job ID, name, briefing, pay, success text, site and fact. Settlement unlocks the next offer. Return after withdrawal to retry. |
| `suite` | Unique project-owned suite ID. The generated `contracts` and `gates` cases use player actions, assertions and named checkpoints. |

The trial uses authored v4 rules and ordinary save v56. Earlier authored
formats need an explicit upgrade on a copy. The Original, Updated and imported
CHI campaigns retain their existing pipelines. Use a distinct set of IDs
for each new district. Jobs and district IDs need eight spare characters
for generated suffixes. Generated definitions use create-only operations.
This protects subsequent local edits. Change an existing district with
scoped patches, or regenerate on a clean base and review the differences.

The two generated cases assume an accessible dispatch office after the
opening pages and zero previous contract earnings. Add a travel or dialogue
prefix for a district reached later in a campaign. Adapt the test expectations
when adding earlier work, a loan, deductions, a different battle objective
or another custom branch. Existing campaign and tactical tools support
those edits. The formation template stays in the recipe and expands into
ordinary encounters once. Later edits to one encounter stay local.
