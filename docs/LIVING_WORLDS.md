# Living worlds in the BattleTech Construction Kit

Use a living world when an action should change what happens on a later
visit. For example, blowing a gap in a fence opens the road and exposes
the party to a lookout. Silencing the lookout stops its warning. Calling
the last relief crew empties the lift even if the party retreats.

Runtime **0.5.0** supports these features in separately authored
[v4 adventures](LARGE_WORLDS.md), with either the CHI presentation or
independent art. Original, Updated and their native campaign imports keep
their existing rules and saves. Keep a released package for its players
before editing or upgrading. A changed campaign needs a new game.

## Play The Last Freight

Build with `./scripts/build.sh` and use Python with Pillow. The generator
reads the supplied DOS 1.03 installation and needs a fresh directory under
`work/`. Skip generation if the directory already contains the demo.
Keep the extracted tables, game and captures private.

```sh
python3 tools/living_world_demo.py --output work/last-freight
```

Start the game from the repository root. This uses a separate quicksave.

```sh
d=work/last-freight
./build/btech-port --project "$d/game" --data "Original DOS" \
    --dialogue-data "$d/dialogue-data.bin" --combat-data "$d/combat-data.bin" \
    --world-data "$d/world-data.bin" --save-file "$d/player.btp"
```

1. Walk north to the west signal box in Mile End. Choose **Toggle breach**.
   Check the road on the Space menu map. Walk east through the gap while
   the post is active to see the searchlight message.
2. Use the east signal box to **Silence the post**. Close and reopen the
   gap from this side. **Switch west road** closes or restores a different
   stretch of road west of the signal box.
3. Choose **Intercept the lift**. The train moves with combat rounds.
   The test fight ends after two rounds if you hold. Try calling the
   lift again after deployment. Retreat also leaves the lift empty.
4. Take the freight terminal further east to North Quay on Boreal. Read the
   two dispatches. The return terminal is north of the landing point.
   Return to Aster and check the signal box again.

To jump straight to the moving train, append
`--load "$d/train/checkpoint-moving.btp"` to the player command. For the
pending second dispatch use `--load "$d/crossing/checkpoint-pending.btp"`.
These saves match the generated game. The short test campaign has no
story ending. Ctrl + Shift + Esc quits.

## Edit the campaign

```sh
python3 tools/game_editor.py work/last-freight/source
```

The **source** directory contains the editable modules. **Play** runs
the draft. Build to a separate folder to keep the reference game and
its checkpoints available. For a new campaign enable **Large worlds**
in the campaign sources panel, then place a town on each planet.

* In **Worlds / planets**, choose **Composed** with **Grid and labels**.
  Orange outlines mark regions, pink outlines mark terrain changes and
  cyan paths join actor stops. Choose **Select** and drag a rectangle.
  Open **Living world** to add a region, define a terrain change or put
  the first stop of an actor at the selection's top left.
* Choose **Living world → Manage definitions** to edit **Terrain**,
  **Actors**, **Travel** and **Schedule** in the mission inspector.
  **Show on map** locates the definition, the first stop or the arrival.
  **Runtime preview** shows initial tiles and actors at minute zero,
  before startup events. Use **Play** to see later states.
* Use **Regions** to give an area a name, a type and optional entry and
  exit events. Use **Groups** for the total number of reserve units.
  Leave stock blank to keep the existing per-battle behaviour.
* Wire a definition to an event. For example, create a terrain change
  filled with a road tile over a fence, add a `terrain` event with value
  `1`, then connect the event to a signal box choice. Set its failure
  branch to explain that the site is occupied. A second `terrain` event
  with value `0` will restore the underlying tiles. Use a `check` of
  `changed` to make one choice handle both directions.

### Coordinates and limits

All coordinates start at zero and increase east and south. Rectangles
are `[x, y, width, height]` in whole tiles. Use exactly one of `map` or
`world` for a rectangle. Local coordinates move with a town when its
origin changes. Planet coordinates stay fixed. Each planet has its own
geography, even when two towns occupy identical coordinates.

| Collection | Campaign limit | Meaning |
| --- | ---: | --- |
| `regions` | 32 | Optional `kind` of `district`, `road`, `terrain`, `encounter` or `settlement`. Pair `change` with `active` to require the original (0) or changed (1) surface. |
| `terrain_changes` | 128 | One replacement project tile per rectangle, initially off. Turning it off reveals the composed terrain including town overlays. |
| `world_actors` | 32 | `npc`, `vehicle`, `train` or `post`. Each uses a default project tile and 1–64 ordered planet tile pairs. Enter stops as `10,12 11,12 12,12` in the editor. A stationary actor has one stop. |
| `travel_links` | 64 | A one-way trip from a planet to a placed map on another planet. The landing `at` uses local **half-tiles**. Define the return trip separately. |
| `world_events` | 64 | An event ID and an absolute deadline in minutes, fired once per campaign. |
| `combat_groups` | 16 | Optional `stock` of 0–65,535 individual units per reserve group. A two-unit group needs at least two units remaining. |

For an actor that turns, enter one space-separated tile ID per stop in
**Tile IDs per stop** (the optional `stop_tiles` array). A shuttle visiting
the same square in both directions can show a different cab on each pass.
Each pose must match the default tile's terrain and mini-map colour. A
waiting actor keeps its current pose until it moves. Leave the field blank
to use the same tile throughout the route.

Regions may overlap. The party cursor determines membership, with each
half-tile coordinate rounded down to a tile. The first matching region
names the overhead view. Give a small district priority over its parent
town by placing it earlier. During a battle region checks use the
exploration return point. Region types describe the area. Attach an
event to initiate an encounter or perform another action.

Terrain changes and actor stops must be disjoint from each other and from
entrance tiles. A single actor can revisit its own stops. The project
tile determines movement, line of sight, art and overhead colour. A wall
tile makes a train act as cover. Approaching an actor with an `event`
runs its contact event in place of the step. Keep initial stops clear of
the starting formation. The simulation protects occupied positions,
including the return formation during combat. These actors are one-tile
objects with persistent IDs, enabled state and stop index. Use combat
units for weapons, hit points or autonomous combat decisions.

## Clock and events

The clock starts on day 1 at 00:00. These are design choices for new games.

| Action | Elapsed campaign minutes |
| --- | ---: |
| Accepted half-step, including a diagonal or resumed step after declining entry | 1 |
| A two- or four-step input | 1 per accepted half-step, stopping at a trigger or obstruction |
| Committed combat round | 1 before the round-start hooks |
| Idle, blocked step, menu, dialogue, animations, retreat or ordinary transfer | 0 |
| Successful `wait` or `travel` | Authored duration of 1–1,000,000 |

Every time advance samples all enabled actors, including those on other
planets. The desired stop is `floor(minutes / period) % number_of_stops`.
The period is 1–1,000,000 minutes. If the departure or destination tile
is occupied, the actor stays at its previous stop until a later time
advance can move it. Re-enabling an actor samples the current schedule.
Fast-forward samples the final time once, skipping intermediate stops.
At 1,000,000,000 minutes the clock stops. A wait or trip that would exceed
the limit fails before changing time or position.

On returning to exploration, pending region exits precede entries in
declaration order. Due timed events then run earliest first, with ties
resolved in declaration order. They wait for the current dialogue, event
chain or battle to finish. Each is marked fired before dispatch. A save
during a message remembers both that message and later outstanding work.

All four new event operations require `id`, `next` and `failure`. A repeated
request for the same terrain or actor state succeeds without another edit.
A blocked change follows the failure branch. Travel checks the source
planet and the entire arrival formation before charging time. Actor and
terrain events can run in combat hooks. Wait and travel require leaving
combat first.

```json
[
  {"id":"freight:breach","op":"terrain","change":"freight:gap","value":1,"next":"lab:end","failure":"freight:busy"},
  {"id":"freight:silence","op":"actor","actor":"freight:lookout","value":0,"next":"lab:end","failure":"freight:busy"},
  {"id":"freight:outbound","op":"travel","link":"freight:to-quay","next":"lab:end","failure":"freight:busy"},
  {"id":"freight:rest","op":"wait","minutes":480,"next":"lab:end","failure":"freight:busy"}
]
```

Use `check` with `minutes` (no ID), `changed` (change ID), `enabled` or
`stop` (actor ID), or `stock` (finite reserve group ID). Bounded Lua can
read `game.minutes()`, `game.changed(id)`, `game.actor(id)` (enabled boolean
and zero-based stop), and `game.stock(id)`. Return a declared
`game.command` route to change the world.

Set `reserve` to 1 and add `stock` to give a group a finite pool. The
existing `reinforce` event must place the entire group to consume stock.
An exhausted or blocked group takes the failure branch. A group can
deploy once per battle. Its remaining stock survives retreat, a new
encounter, travel and reload. Individual casualties and damage to the
group do not persist. The encounter still has 12 non-party unit slots
in total, including reserved units, allies and neutrals.

## Authoring and replay

```sh
python3 tools/author.py capabilities
python3 tools/author.py inspect work/last-freight/source
./build/btp-project preview-world work/last-freight/game freight:world 956 964 24 24
```

Inspect `runtime.living_world` and the project's capacity. Use the
[revisioned commands](AUTHORING_COMMANDS.md) `object.put`, `object.patch`
and `object.remove` on the collections above. Protecting a region includes
replacement tiles and every actor stop that intersects it. The route
checker considers the starting position, transfers and travel arrivals
at minute zero. A later event or a moving obstacle can change the result.
Use the [demo scenarios](../tools/living_world_demo.py) to test actual
decisions, scheduled changes and re-entry.

Playtest state exposes `living` with minutes, changes, actors, stock and
fired events by ID. In an `assert` step use `minutes` directly or an ID
with `value` for `changed`, `enabled`, `stop`, `stock` or `fired`.
The `tile` assertion takes a local map, tile position and tile ID. The
`los` assertion uses local half-tiles and the combat line-of-sight check.

```json
{"op":"assert","minutes":2,"stop":"freight:freighter","value":2,
 "los":{"map":"lab:yard","from":[24,14],"to":[38,14],"clear":1}}
```

### Saves

V4 projects without these features retain v54. A new region type, planet
region, finite stock, clock condition, living world definition or new
operation opts the project into v55. The BTG1 envelope binds the save
to the exact compiled package. The `BTPt` payload is 25,896 bytes, or
26,056 bytes including the header. Its last 296 bytes contain the
little-endian minute count, four reserved zero bytes, 128 change flags,
32 actor enable flags, 32 stop indices, 64 fired flags and 16 little-endian
16-bit stock counts. IDs resolve in the bound package's declaration order.
The loader rejects incompatible versions and invalid state. See
[Batch 4 verification](TESTING.md#m6-batch-4) for the test evidence.
