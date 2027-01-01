# Drawing places the player can remember

[Game direction](GAME_DIRECTION.md) · [Gameplay study](CHI_GAMEPLAY_STUDY.md) ·
[Local reference sheets](CHI_STYLE_GUIDE.md) · [Visual inspection](VISUAL_INSPECTION.md)

**Brief.** The first glance tells you where the machine can go. The
second tells you who lives here. On the third visit something has changed.
Test the work at all three distances, from the travel map down to a
character's hand. Use the original DOS game and the owner's local
references to calibrate scale and technique. Treat the Construction Kit
examples as engineering demonstrations when judging style.

The observations below are **VERIFIED** in the local sheets, renderer or
named captures. The drawing procedures and proposed scenes are art
direction. They can be changed where the result reads better in play.

## Work from the player's window out

At native scale 104 pixels of a 320 × 200 frame belong to the player.
The remaining 216 × 200 show only 13½ by 12½ terrain tiles. A screen can
start halfway through a tile. A whole-map illustration easily hides an
unconvincing walk. Frame the picture from the player's feet first.

1. Sketch a start, a destination and an obstacle in three flat values.
   Place a turn where a second landmark comes into sight. Draw the return
   view as well. A flash of water through a gate is often a better clue
   than another road sign.
2. Place a machine and a pedestrian in the actual field of view. Keep a
   path of quiet ground at the actor's feet. A white roof edge or a
   striped hazard line can swallow a moving limb. Move that accent to
   the side the player *looks towards*.
3. Hide text, people and entrance icons. Describe the view in a sentence.
   If the description works equally well in the next town, change the
   footprint, route or skyline before adding decoration.
4. Add detail in groups. A pump needs a line to the water, a maintenance
   access and a clean patch where the truck stops. A lone cylinder
   repeated every few squares explains nothing.
5. Check the middle of the walk with both the exit and destination out
   of sight. A player returning after a save still needs a bearing.

## How neighbourhoods differ

Review the full base maps in the local reference viewer, then stand
inside them. The sheets omit actors and runtime changes. Counts below
are distinct **base tile IDs** and **active entrance records** from a fresh
Original import. Several records can serve one venue.

| Sheet | IDs / entries | Observation to borrow |
| --- | --- | --- |
| 01 · Citadel | 219 / 8 | Northern ceremonial frontage, a huge dish to the east and a tight street grid of workshops to the west. An electric perimeter separates the exercise ground. Lakes bite into a large area of quiet green. Going east feels different from going west. |
| 02 · Starport | 203 / 12 | A constrained western approach, dense blocks, long blue flanks and a southwest arena with a narrow connection. Its enclosure contains rough ground, woods and water. You can picture where fighting belongs. |
| 03 | 107 / 8 | Red prison perimeter, a yard with real emptiness, cliffs and water. The wall controls the approach before anyone speaks. |
| 04 and 05 | 88 / 8 and 55 / 8 | Connected sheds, branches ending at equipment and roads that bend around stone or ponds. A very small vocabulary can still draw a distinct plan. |
| 06 and 08 | 67 / 8 each | Scattered buildings with little continuous paving. Natural edges and the spaces between roofs carry navigation. A road at every door would be the wrong rule. |
| 07 | 89 / 8 | The forest wraps the clearing. Side ranges and a hooked shed frame an unusually wide lawn. A tiny red detail reads because the ground around it is empty. |
| 09 and 10 | 70 / 8 and 120 / 10 | Compare water dividing the walk into crossings with a strong built perimeter and circuit. Change which way the player must approach the same service. |
| 11 · Ruins | 243 / 1 | Same origin as 01. Only the barracks entry remains active. 3,449 of 4,096 cells retain their graphic number when the bank name is ignored. Changing the bank and selected shapes makes familiar routes painful to recognise. |
| 12–15 | Special locations | Compare the isolated destination, the concealed approach, corridors and the astronomical puzzle. A change in visual language is earned by a change in what the player does. |

**A useful trick.** Repeat a service's *identifying feature*. Give a
communications office the same mast wherever it occurs. Give one mast
a parade ground, another an alley alongside the shipyard, a third a
makeshift field generator. People can learn what to look for while
remembering which journey took them there.

## Build the large map before filling it

* Draw coastlines, mountain passes, drainage and reasons for transport.
  Place two major bearings on each long trip. Keep the names consistent
  in local gossip, journal, overhead view and contracts. On a second
  planet change the economics of travel and the terrain it follows.
  A palette swap alone leaves identical decisions.
* The native CHI field is 1,024 × 1,024 tiles, organised as 128 × 128
  blocks. A jigsaw is 8 × 8 tiles. A seed shapes broad levels. Equal
  neighbours contribute north 1, east 2, south 4 and west 8. The 16
  masks choose joined pieces. Level 16 has a special piece. Coordinate
  parity selects flips, including the matching edge art. This is a
  controlled way of reusing irregular borders. See
  [generator](../port/data/generate.c) and [composition](../port/core/world.c).
* Town blocks participate in that decision **before** the adjacent
  countryside is drawn. Excluding them from equal-height joins is why a
  forest can end properly. The stored town then supplies its own tiles.
  TINYLAND uses another projection of the descriptor, with special
  handling for a town. A resized terrain screenshot will give wrong clues.
* For authored worlds use the editor's world pieces, settlement overlays,
  per-tile rules and miniature colours. The native algorithm explains the
  look. Authored layouts can be placed deliberately. Paint beyond the
  settlement rectangle, continue each outlet and approach it from outside.
  Test all four edges, corners and the journey back with partial discovery.
  A road should not stop for a town-load question. Reserve a transition
  for an actual journey such as taking a DropShip.
* Give a changed settlement recognisable survivors. Keep a crooked spur,
  the line of a wall or a dent in the shore. Reconcile the overhead view,
  revealed area, collision, service availability, combat surface and
  return coordinates after loading each version. Grass over old deep
  water and a ruined roof with an active teller both break belief.

## Drawing bench

### Light and materials

Review the 16 × 16 cells at 1× and enlarged by an integer. Use a hard
pencil, connected shapes and a deliberate light edge. Break long lines
with plausible joints. Reserve pure white, yellow and cyan for things
that catch light or need attention. Save the darkest gaps for occlusion,
undercuts and separations. A one-pixel black line at this scale can
read as a structural joint.

| Reference sample | Measured structure | Application to new work |
| --- | --- | --- |
| Land 64–67 | A single green carries 220–246 of 256 pixels. The remaining 10–36 marks are light green. | Draw a quiet field first. Place a few pairs and broken tufts, with differences in density. Avoid a regular checkerboard of variants. |
| Land 69 and 70 | Dark and pale greys, a black edge and a substantial grass margin share a cell. | Keep the road cross-section aligned at both joins. At a turn carry the kerb around the outside. Put a drain or worn apron only where work happens. |
| Land 121 | Three values of corrugated metal. Half of the tile is mid-grey. | Repeating ribs give a roof direction. Let the area read as one plane. Interrupt it at a ridge, vent or repaired patch. |
| Land 238 and 239 | Equal colour counts on two different edge orientations. | Glazed fascia turns a corner by changing the drawing, keeping the same light family. Inspect which edge is lit before rotating. |
| Land 144, 155 and 173 | Blue structure, small bright marks, dark gaps and much more local contrast. | Detail a doorway, functional apparatus or important upper floor. A whole street of focal points loses the entrance. |

Work from displayed colours. In [the renderer](../port/frontend/pixels.c)
the terrain lookup maps source 5 to 9 and 9 to 1. A sprite's source 0
is transparent and 1 can be opaque black. Drawing with the raw indices
as standard RGB colours changes both shape and lighting. Screens, borders
and some special scenes have separate handling. In fresh art choose
crisp opaque pixels and clear cutouts. Inspect dark limbs against cyan,
green and black. More colours are available where they help a particular
picture. Judge them beside existing terrain at playing size.

### Construct a roof, then the street beneath it

1. Start in plan. Keep roads and roof perimeters square to the screen.
   The appearance of depth comes from stepping the visible faces down
   and right beneath the plan. A diamond grid gives a different game.
2. Draw a cross-shaped footprint and a courtyard as tests. Solve a straight
   roof edge, outside corner, inset corner, thin wing, end and junction.
   Pick one fascia thickness per storey. Repeat the depth cue on every
   exposed wing. A recess needs an inward return and a little darkness
   where the faces meet. Keep the court open.
3. At two and three stories check ledges, rear wings and narrow slots.
   Mark which cells obstruct travel. Keep the ground at the visible sill
   usable. Compare a foot soldier, a full party and the widest permitted
   formation before placing the door. A roof's top is a poor contact point.
4. Give the street one continuous surface into the sill. Try worn concrete,
   rails that end at a buffer, flanking bollards, steps or a lit recess.
   Test the shape unoccupied, approached diagonally and hidden by a
   standing unit. Put any optional navigation aid in a separate help mode.
5. Use [Construction Library](CONSTRUCTION_LIBRARY.md) for reusable styles.
   Review the 47 roof masks, eight face bands and outside cell. For a wall
   test zero-storey coping and three heights. For roads test all 16 masks,
   especially four elbows and four T branches. Edit shared joins with
   eight neighbours visible. Keep one-off dents and loading gear on the
   actual map. Recheck existing placements after redrawing a style.

**Worked proposal for a weighbridge.** From the south, carry two dull
steel runners north out of the road. Stop them under a yellow-black
buffer a machine can stand beside. Offset a narrow glazed cabin to the
west on short supports. Step its roof over one side of the scale.
Through a gap to the east, show the dark end of a freight car and one
red tail lamp. The access stair meets a clear square immediately beside
the runner. The clerk looks east at the car in the interior view. On the
return, keep the runners, cabin and stair. Replace the sealed car with
an empty siding and a cluster of people. Inspect that view from the road
before the player reaches the clerk.

### Four different arrivals for the same story

These are sketches for a future Cinder revision, with the present
[chapter](CINDER_LINE.md) retained for comparison. Change where a person
turns, what blocks their sight and what must be crossed.

| Destination | First glimpse and approach | Detail visible on return |
| --- | --- | --- |
| Weighhouse, Calder | See the freight car before its scale. Follow the rails to the offset booth described above. The eastbound road slips behind a grain elevator. | An uncoupled car and fresh boot prints by the weighbridge. |
| High Lift, Calder | A tall stepped hoist straddles a cutting. Arrive from below, skirt a winch drum, take a short side stair to a projecting ticket window. | The loading cage has moved. A lit departure board is visible from both roads. |
| Salt Pier, Sleet | Step onto a dogleg quay. The dark water beside the gangway keeps the far shore out of reach. A customs shed runs along the quay. | A lighter sits on the other side. A worker closes the chain across the old berth. |
| The Cut, Sleet | Come down between spoil banks into a court of linked low buildings. A wash line crosses the gap. The occupied bunkhouse has a stove pipe and worn steps. | The stove is cold. A truck-sized gap through the stockade opens the walk back to the road. |

Take an unlabelled capture from one screen away, one step away and just
after leaving. Shuffle the images. Ask a second reader which belong
together and where they would walk. A repaired approach should still
work with all help marks off. An accessibility overlay can then make
the same functioning path easier to follow.

### A person in a room, 88 × 88

The reference squares are tiny stage sets. In O17 a banner and long
window arches do most of the work. A guard is cropped at one side, a
second figure sits much deeper in the room. In O18 a mechanic's face
and hand hold the bottom while steel tracks and a hanging tool fill the
upper region. O19 gives a crowd a single object of attention. O20 frames
a sporting arena through an opening. O21 places the salesman between
hardware and a counter of small goods. In O17, O18 and O21 roughly a
fifth to a quarter of the pixels are black. Leave room for shadows.
Judge their size by the light in the room.

**Original example.** Draw the weigh clerk from inside the scale house.

1. Block three masses at actual size. Window and pale morning light in
   the upper left, a round dial at the right, one dark shoulder crossing
   the bottom. Keep the perspective of the counter consistent with
   looking slightly down from a cockpit ladder.
2. Cut a face in profile against the light. Make the nose, collar and
   hand readable before adding eyes. Turn the gaze toward the needle.
   Give the thumb a light edge where it pins a greasy ticket to the glass.
3. Use two steps of warm red on the hand, cool greys for the box, a patch
   of blue cloth. Reserve near-white for the ticket, one glint on the
   dial and a cheek plane. Let two adjacent dark shapes merge away from
   the important gesture. Use broken alternating pixels in a narrow
   transition, never an even speckle over the face.
4. Queue the action in the image and finish it in the prose. If the
   hand is already covering a figure, the next line can ask the player
   to make him move it. Do not explain the drawing twice.
5. For a short insert, hold the case steady and change the needle, a
   reflection or the grip. O0 uses a series of poses for a cockpit
   action. O8 reads in three views of a siren. Some rooms need only
   one still. Test the first, most legible and last frame with the text.
   Verify what remains after a skip and after re-entry.

### Moving people, machines and the ground

* **8 × 8 person.** Reserve head, jacket, a gap between the legs and a
  single identifying mark. Keep the feet on the ground in the contact
  poses. Read the facing from the shoulder and arm before spending
  pixels on a face. Test the silhouette on grass, pavement and shadow.
* **24 × 24 machine.** Pick one structural fact at a distance, such as
  a long forward hull, reverse knee or offset launcher. Order near leg,
  torso and far leg in depth. Keep the cockpit mass stable as the feet
  exchange load. Use four poses per direction. A supported or passing
  foot should explain every change in height. For a vehicle, roll the
  tread or wheel detail under a stable hull. Keep the turret legible.
* The [sprite editor](SPRITE_EDITOR.md) can scrub each direction and
  display the preceding pose. Legacy sheets can reuse and reorder poses.
  Check the direction table in the reference index. A new 32-image gait
  can afford dedicated diagonals. Align to the ground anchor. In
  [authored art](../port/frontend/art.c) a larger machine is centred
  horizontally and bottom-aligned to the 24-pixel box.
* Foot soldiers test exact contact. A machine can reach one half-step
  either side of its ground anchor. In compact formation the first machine
  is two half-steps north of the cursor. Test the *entire* formation at
  1, 2 and 4 steps, including a follower opening the door, a declined
  prompt and an immediate turn. Gait advances once per input. See
  [walking evidence](AUTHORED_WALKING.md).
* Original electric land IDs 87–91, 105–107, 111 and 113 have a
  three-phase loop, four 32 ms ticks per phase in the port. A flattened
  copy needs its own loop. Hold posts still, vary the arc and inspect
  the join through all phases. Give moving detail a purpose. A sparking
  fence draws the eye and promises a rule about crossing it.

### The painted title

Start with a small monochrome thumbnail. The eye should find the name,
the danger and the human stake on separate reads. Reserve lettering
space before painting. Use large dark wedges and one light source.
Bring the subject out with a hard rim. Group the midtones into metal,
cloth and sky. Break up a bright transition with a deliberate run of
one-pixel hatching or irregular flecks. Leave a dark pocket behind the
subtitle. Hand-space the letters. Check the smallest counter in each
letter and the silhouette at native size.

For a freight story, look up from between rails. An enormous planted
foot stops inches from a switch. In its shadow a green-sleeved worker
holds a signal lamp at danger. One empty cab window catches first light.
Let the rail, the worker's arm and the window form the visual path.
The title asks why the machine stopped. The opening lets the player
find out. Use an original composition and maker's card.

## Find a wrong pixel and decide who owns it

1. Reproduce it with the same game revision, entrance, camera, tick,
   facing and party. Keep a frame before, during and after. Save a
   failing action prefix. Isolate the part that differs. A moving NPC,
   wallet or status bar can invalidate a whole-frame comparison.
2. Review the ground alone against the runtime and collision overlay.
   A bad seam in both views suggests the tile, orientation or layer.
   A correct ground with an odd shape only in play suggests a marker,
   overlay, sprite anchor, clipping, stale effects or UI. Check the
   bank and the location *after* composition. Record a half-step as
   such, never as a tile index.
3. Compare a moving sequence with a fixed camera, then a fixed landmark
   with a moving camera. A defect following one foot belongs to a pose.
   A one-pixel discontinuity fixed to the world suggests an edge. A band
   fixed to the screen suggests clip bounds or an uncleared panel.
4. Use [the inspection procedure](VISUAL_INSPECTION.md) and click through
   to the owner in the editor. For combat, native CHI scenes and menus
   use timed captures and the renderer. Authoring pixel traces currently
   cover authored exploration. Re-run both directions after any repair.

```sh
python3 tools/visual_trial.py --output work/look-test
python3 tools/author.py visual trace work/look-test/report --frame walking-2 --at 212 74
```

**VERIFIED control.** The nine-frame trial flagged 16 differing pixels
along a road edge against tolerance 2, a shifted gait frame, and an
oversized text draft rejected by the validator. The latter is a labelled
simulation. At screen (212, 74) the ground was green Land 64 on
`spur:home` local tile (13, 11). The runtime was black. A candidate at
that point was the Rook's nontransparent frame 6. The trial deliberately
nudges it five pixels. A candidate alone cannot prove which layer won.
Confirm with the sequence.

**Artistic control.** The [reference checker](CHI_STYLE_GUIDE.md) flagged
one image in four in Cinder and one in three in Bell. Both were 8 × 8
icons compared against an 88 × 88 reference class. That is a size
warning, a poor prescription for a map icon. Enlarging the diamond would
make the problem worse. The job here is to give the building an entrance.
A clean palette check cannot detect four matching arrival pictures.
