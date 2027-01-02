# Campaign skills for the Battletech Construction Kit

The twelve [project skills](../.agents/skills) are stored with the code. Open a new
Codex session in this trusted checkout and type `$chi-` to select one. If a
client has no skill discovery, point it to the corresponding `SKILL.md`.
A skill supplies instructions when used. It does not start a background
process, choose a model or send data anywhere. The checker runs offline.

## First review

Ask for a separate read-only review before accepting a location. For example,

> Use $chi-map-reviewer to review Dry Creek in work/wq01/proof/source.
> Look at the walk to Recovery as a player would. Check the map against
> the supplied DOS examples. Give coordinates, visible consequences and
> evidence. Leave the project untouched.

Give the reviewer the project and route or captures, keeping the designer's
explanation for later. Resolve the reported problems, then walk the same
approach again. A reviewer can recommend changes. The author owns the edit.

### Two separate passes on a new district

> Use $chi-wilderness-designer to compare four [Antias layouts](WINTER_QUARTERS_PLAY.md#generate-an-atlas).
> Keep Dry Creek and both approaches playable. Show me how a pilot could
> recognise the road home on foot and from the cockpit.

> Use $chi-story-reviewer on the opening through the first pay slip.
> Read it without the walkthrough. At each fork tell me where you think
> you should go, why, and whether you want to find out what happens next.
> Give me one line worth keeping and one you would cut. Check the journal too.

The first pass needs the composed world and ground views. The second
needs the player's sequence of scenes, including replies after leaving and
returning. Give the findings to the map designer and writer together.
If a character points out two tanks, check there are two visible from
the approach where the player hears about them.

### Depth and movement

* Keep the grid square. Trace the southeast projection from a nearby
  building onto each new raised object. Check the top, south face, east
  face and the join with the ground. At a bridge, follow both banks under
  the span and check where the road rises onto the deck. A line of bright
  edges alone can look like a flat road marking.
* Watch an entire patrol or shuttle cycle in player frames, including the
  last stop back to the first. Compare the same square on both passes.
  Check which end leads, whether the ground lines up around the wheels
  and whether the lighting stays fixed when the vehicle turns. For
  scheduled actors see [per-stop artwork](LIVING_WORLDS.md).
* For a repeatable example run
  `python3 -m unittest discover -s tests -p test_winter_quarters.py -k tractor`
  with the local CHI resources prepared. This checks the selected artwork
  and the actual player pixels. Judge the silhouette at native size too.

### Available skills

| Skill | Use it for |
| --- | --- |
| [$chi-tile-knowledge](../.agents/skills/chi-tile-knowledge/SKILL.md) | Identify the actual graphic, its neighbours and examples |
| [$chi-map-designer](../.agents/skills/chi-map-designer/SKILL.md) | Lay out terrain, structures, streets and world joins |
| [$chi-wilderness-designer](../.agents/skills/chi-wilderness-designer/SKILL.md) | Shape broad terrain, settle routes and check what changes over a long walk |
| [$chi-map-reviewer](../.agents/skills/chi-map-reviewer/SKILL.md) | Evaluate player views independently and report suspect assemblies |
| [$chi-pixel-artist](../.agents/skills/chi-pixel-artist/SKILL.md) | Draw original tiles, transitions and animation frames |
| [$chi-scene-artist](../.agents/skills/chi-scene-artist/SKILL.md) | Compose story inserts, interiors and titles |
| [$chi-writer](../.agents/skills/chi-writer/SKILL.md) | Write dialogue, choices and journal text that fit the panel |
| [$chi-story-reviewer](../.agents/skills/chi-story-reviewer/SKILL.md) | Read cold for interest, character voice, clear directions and in-world language |
| [$chi-mission-designer](../.agents/skills/chi-mission-designer/SKILL.md) | Build choices, missions, rewards and recovery paths |
| [$chi-playtester](../.agents/skills/chi-playtester/SKILL.md) | Verify routes, real input, saves and presentation |
| [$chi-continuity-reviewer](../.agents/skills/chi-continuity-reviewer/SKILL.md) | Trace facts, payments, character knowledge and consequences |
| [$chi-audio-designer](../.agents/skills/chi-audio-designer/SKILL.md) | Plan original cues and test sound timing and interruption |

## Inspect real terrain

Build the native tools once as described in the [README](../README.md).
Use the owner's local DOS 1.03 installation. From the repository root run

```sh
python3 tools/chi_tiles.py lookup chi:land-97
python3 tools/chi_tiles.py find Mechit-Lube
python3 tools/chi_tiles.py catalog --output work/tile-book
python3 tools/chi_tiles.py check PROJECT --map MAP_ID --output work/map-review
python3 tools/chi_tiles.py check PROJECT --world WORLD_ID --rect 0 0 64 48
```

Replace PROJECT with the editable project directory and use its actual IDs.
Pass `--data "/path/to/DOS"` before the subcommand to override `Original DOS`.
Use a fresh directory for each output. Keep the generated index.json,
index.html and PNGs private in ignored work/. Open index.html locally.
The catalogue shows each tile plus up to three examples. Lookup returns a
5 × 5 example for every place where that ID occurs. Find searches ID,
interpretation and active door names. Each distinct entrance cell has a
sample of the three tiles immediately above it. Several services can share
a facade. The review gallery also shows the ground under each local
entrance without the live icon. Compare the visible doorway, approach and
actual trigger. Unclassified artwork still has measured counts and examples.

In the Construction Kit choose **Project → Check CHI tiles** on an authored
adventure. This takes a snapshot including pending edits and checks all local
maps. Double-click a warning in Problems to visit it. The log lists custom
samples. Rerun after changes. The editor shows up to 100 warnings. CLI
`check` prints JSON if no output is given and includes up to 200 warnings
plus the total and one manual sample per unmapped graphic ID per map.
For a large world use bounded CLI rectangles of at most 65,536 tiles.
They include surrounding joins, jigsaws, patches and overlaid towns.
Positions in crops and `tile_at` are zero-based tiles. Diagnostic
`location.at` uses half-tile movement units for editor navigation.

## Read the evidence

The shared checker verifies the installation and counts four-way neighbours
in 15 stored maps and 17 jigsaw templates. It preserves separate sheet IDs.
A candidate is a land structure with a wall terrain hint seen in at least two
places. For a direction with at least eight observations, at most three
different neighbours and only wall neighbours, it reports an unexpected
same-sheet join. A corner can produce two warnings. The counts include only
actual neighbours within each source rectangle. They describe precedent,
not traversal rules. The source counts omit runtime alterations.

Warnings are advisory and do not change the project or block play. No
warnings can also mean few applicable examples. Review custom art, animated
frames, doors, repetitive ground, road ends, silhouettes and collision in
the [player view](VISUAL_INSPECTION.md). Only use `visual trace` on output
from `visual report`. With ordinary scenario output, inspect the step
images and matching state records alongside the static gallery. Use
[the illustrated study](CAMPAIGN_ART.md)
and [reference library](CHI_STYLE_GUIDE.md) for wider context. Keep both
reference directories unchanged and never stage extracted artwork.
