# Visual inspection

Visual inspection captures the running player at named scenario checkpoints.
It makes a local, browsable report with frames, crops, map comparisons,
collision overlays and source locations. Use it to investigate visual issues
while writing a campaign and to give an AI author specific evidence to review.
The report works offline and does not edit the project or its saves.

## Try the deliberately flawed example

Build the project first as described in the [README](../README.md). The example
uses Python 3 with Pillow and a locally supplied CHI installation. Choose an
output directory that does not already exist.

```sh
python3 tools/visual_trial.py --output work/visual-study
python3 tools/game_editor.py work/visual-study/source
```

Open `work/visual-study/report/index.html` in a browser. In the Construction
Kit, choose **Project → Visual inspection → Open report…** and select
`work/visual-study/report/report.json`. Select a frame and a view, or select
one of the findings. Click a runtime pixel, then **Open selected source**.
Double-clicking a finding also opens its location. The road opens the map,
the Rook gait opens the sprite editor and the text finding opens its event.
The report is tied to the captured project revision. If the project changes,
capture again before navigating from the report to the editor.

The trial intentionally damages a road edge and shifts one sprite frame. It
also tests an oversized dialogue *draft*. The game validator rejects that draft
before it can be played, so its picture is a labelled layout simulation, not a
runtime screenshot. The normal dialogue screen is captured separately. To try
the workflow without original assets, use a fresh directory with
`python3 tools/visual_trial.py --independent --output work/visual-portable`.

The CHI trial copies local artwork into the private output directory and marks
its origin. Treat reports, screenshots and generated sources as local material
when they contain original assets. Do not commit or redistribute those assets.

## Capture your project

Create a [scenario](AI_AUTHORING_GUIDE.md#test-ordinary-gameplay-routes) with named
`checkpoint` steps. Create a visual plan like
[this example](../examples/authoring/visual/plan.json), referencing those names.
The plan can declare a series of frames, input direction, interval, crops and
optional checks for particular joins, sprite frames or dialogue drafts. The
[plan schema](../schemas/visual-plan-v1.schema.json) describes the limits.
Each shot resumes a copy of its checkpoint. Its movement or idle inputs do not
alter the main scenario or another shot.

With the project open in the Construction Kit, choose **Project → Visual
inspection**, select the scenario and plan, then choose **Capture**. Set up
the original data in **Project → Player setup** if the project needs it. The
capture runs in the background against a snapshot of the current project,
including unsaved edits. If edits occur while it runs, the report retains the
earlier snapshot and the editor tells you to capture again before navigation.

An automated author can use the same plan and inspect the structured results:

```sh
python3 tools/author.py visual report work/visual-study/source \
  --scenario examples/authoring/visual/scenario.json \
  --plan examples/authoring/visual/plan.json \
  --output work/visual-study/second-report \
  --data 'Original DOS' \
  --dialogue-data work/visual-study/dialogue-data.bin \
  --combat-data work/visual-study/combat-data.bin \
  --world-data work/visual-study/world-data.bin
python3 tools/author.py visual trace work/visual-study/second-report \
  --frame walking-2 --at 212 74
```

Use the data paths for your own project; omit them when its independent assets
need none. The optional `--expected-revision` rejects a stale project. The
output directory must be new and outside the project. `report.json` records
the revision, frames, camera, layer ownership, asset IDs and hashes, checks,
warnings and links to retained images. `index.html` is the offline browser
view. The scenario and plan are retained with the report for reproduction.

## Read the results

* **Runtime** is the 320 × 200 frame produced by the native player. Click it
  in the editor or browser for coordinates, the composed terrain and any unit
  whose drawing bounds include that pixel. The trace reports the package sprite
  frame and alpha where available. Later effects or drawing can obscure it, so
  a candidate is not proof that the sprite is the topmost visible pixel.
* **Map and runtime** places the composed ground alongside the actual frame.
  Characters, effects, markers and interface elements can make the two differ
  legitimately. Terrain provenance includes the world/map layer, tile
  definition, asset, original source when known and source file location.
* **Collision and movement** overlays a cell grid and terrain classification.
  Red indicates wall, blue water, amber rough terrain and green woods. Yellow
  outlines show unit drawing bounds. The green line shows movement between
  consecutive captured exploration frames when there was movement. These are
  inspection aids; use mission and route checks to verify actual traversability.
* **Finding crop** shows the selected join, sprite strip or simulated text
  layout. Join and sprite checks compare against thresholds in the plan.
  Different edges and changing silhouettes may be intentional and require
  human review. A finding marked **Review** is not an automatic verdict.

`passed` means the route and requested captures completed. It does not mean
every visual finding is acceptable. `incomplete` means the report contains
warnings or missing evidence. Read its diagnostics before relying on it.
Existing event and combat screens can be captured, and authored event captures
identify their event. Precise map/pixel tracing currently covers authored
exploration; combat, menus, cutscenes and native CHI campaign scenes do not
have a reliable map trace in this tool. Screenshots remain available for review.
The tool cannot judge aesthetics, dialogue quality or faithfulness to DOS.

See the [verification record](TESTING.md#m6-batch-7) for the trial and its
Linux and Windows/Wine comparisons.
