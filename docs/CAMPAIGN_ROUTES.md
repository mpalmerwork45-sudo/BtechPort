# Campaign route checks and Narrative

Use **Project → Narrative** in the Construction Kit to read a scene in context,
change a branch, and play just the routes affected by the edit. A campaign route
plan records how to reach a scene from a normal new game. The native player makes
the saves at those boundaries. Two routes can start from the same saved choice,
and a longer setup can continue from an earlier save in the same run.

## Try the Copper Line trial

Build the player and editor tools as described in the README. The trial uses
the repository's independent art. Choose a fresh output directory.

```sh
python3 tools/campaign_routes_demo.py --output work/copper-routes
python3 tools/game_editor.py work/copper-routes/copper/source
```

1. Open **Project → Narrative → Route checks**. Choose **Open plan…** and
   select `work/copper-routes/routes.json`.
2. Select **Rescue before the flood** and **Rescue after the flood** with
   Ctrl or Shift. **Run selected** plays both from the same checked save.
   Double-click either route to open its starting event. **Play from checkpoint**
   opens that scene in the game for manual testing with isolated test slots.
3. On **Story and links**, search for `copper:rescue-board`, select the event,
   and choose **Change branch…**. Use the destination's ID when two labels
   look the same. **Edit** opens the editor for the selected record.
   Double-click a connection to follow it. **Test routes** selects the
   plan's routes associated with the current event.
4. Try changing **Send the tow crew** to `copper:ferry-report`. Rerun the two
   routes. The route expecting `copper:safe` fails and opens the event actually
   reached when you double-click its finding. Use **Undo** to restore the branch,
   repeat the checks, then use **Project → Campaign sources and build** for a
   fresh playable build. Terrain failures open the asserted map tile, even
   when the party was elsewhere.

Search by ID, title, type or dialogue. The story pane shows the selected record's
text, explicit conditions and destinations. Its connections cover entrances,
timed schedules, objectives, encounters and other records referenced by ID.
Lua behavior needs a gameplay route to verify it. Definitions with the same
display title retain distinct IDs throughout selection and editing.

## Author route plans

A plan uses the [campaign route schema](../schemas/campaign-routes-v1.schema.json)
and the existing scenario steps. `checkpoints` are setup sequences. Give each
an `id` and `steps`, and optionally `after` to continue from another checkpoint.
The setup should finish at a place the game can save, such as a dialogue choice,
combat hook or exploration scene. `cases` define what to do from each checkpoint
and what to assert. `event` is an editor link to the scene that the case exercises.
Read the generated trial plan for complete sequences, including the timed flood
and the battle that loses a named carrier.

```json
{
  "format": "btp-campaign-routes-v1",
  "checkpoints": [
    {"id": "briefing", "steps": [{"op": "pages"}, {"op": "assert", "event": "demo:reply"}]}
  ],
  "cases": [
    {"id": "help", "checkpoint": "briefing", "event": "demo:reply",
     "steps": [{"op": "choose", "label": "Offer help"}, {"op": "assert", "event": "demo:accept"}]},
    {"id": "leave", "checkpoint": "briefing", "event": "demo:reply",
     "steps": [{"op": "choose", "label": "Leave"}, {"op": "assert", "phase": "exploration"}]}
  ]
}
```

Use the report to check which choice labels, coordinates and consequences your
game actually produces. Choose a fresh output folder outside the project.

```sh
python3 tools/author.py routes work/copper-routes/copper/source \
  --file work/copper-routes/routes.json --case tow-crew --case ferry-crew \
  --output work/copper-rescue-check
python3 tools/author.py routes work/copper-routes/copper/source \
  --file work/copper-routes/routes.json --compare \
  --output work/copper-route-comparison
```

Omit `--case` to run the whole plan. Use the normal `--data`, `--dialogue-data`,
`--combat-data` and `--world-data` paths for a project that uses local CHI art.
An optional `seed` sets the new-game RNG. Continuations keep the saved RNG.
`expected_revision` pins the whole authoring revision. Omit it in a working
plan you intend to use during edits. Plans allow up to 16 checkpoints and 16
cases, with 256 steps per uninterrupted route and 120,000 logical ticks per
native scenario. The default wall-clock budget is 180 seconds for the run, with
up to 45 seconds per native scenario. Stops and failures retain existing evidence.

## Read the report

**Run selected** generates the saves required by those routes and shares each
setup within the run. It plays the current draft, including unsaved editor
edits. Each new run regenerates its saves using that draft because the player
ties saves to the exact compiled game. A short setup is useful when several
scenes share an opening leg. Interactive play from a retained save uses its
recorded game snapshot. The Narrative view requires the report's revision to
match before jumping to a source or starting a checkpoint.

**Compare from start** also executes each selected route as one uninterrupted
scenario. At each scenario step it checks the logical inputs, emitted events,
battle outcomes and serialized state. The final save files must match byte for
byte. Reports give the first differing step and available event or coordinates.
A failure shared by both runs keeps its original assertion message. A route
whose setup failed may have no continuation evidence. A successful comparison
covers the recorded inputs, seed and game revision.

The output preserves the plan, each scenario, input log, event trace, snapshot,
and any checkpoints and final saves that the player wrote. `report.json` lists
the routes, setup saves, first failure or difference, and links to evidence.
The editor records its report path in **Output**. Skipped routes show **Not run**
and are excluded from pass claims. **Matched** means a successful uninterrupted
comparison. **Passed** in a focused run means its own assertions completed.
For picture checks at the same kinds of save points, use visual inspection.
[Visual inspection guide](VISUAL_INSPECTION.md)

Batch 8 uses authored campaign events. The original and Enhanced games retain
their existing fidelity checks. To reproduce the trial on both platforms, add
`--windows` with the Windows player built and Wine available. See the
[verification record](TESTING.md#m6-batch-8).
