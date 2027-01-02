# BattleTech · Winter Quarters

![Winter Quarters title painting](../examples/authoring/winter-quarters/opening.png)

## The Long Walk

Dry Creek, Antias. Summer, 3025. Your first job pays five hundred C-bills.
The Shadow Hawk is eight kilometres out on the salt. Bryan would like
you to walk it back. There's some doubt whether it can.

You start on foot as Renn with an accident chit and an empty pocket.
This first shift is a complete job. You can turn it down, come back,
explore on either side of the north gate, get paid, spend some of the
money and revisit the people you met. You can take the pipe road to another
settlement even before signing for the job. The shift has no combat or timer.

## Play it

1. From this checkout run `./BtechPort` on Linux or `BtechPort.cmd` on
   Windows. Restart the launcher if it was open during the update.
2. Under **Game or project** select **Winter Quarters (Several Paydays)**.
   Choose **New game**. If necessary use **Player setup** to select your
   own DOS 1.03 folder containing `BTECH.EXE`. First launch prepares the
   local resources and makes a personal editable copy.
3. Press **Space** or **Enter** on the maker's card. The title holds while
   *Steel at Dawn* plays once. Advance again for **New game** or **Continue**.
   Continue opens this edition's six slots. New game opens three illustrated
   pages about Antias and your first shift. Esc during those pages takes
   you straight to Bryan's offer and the directions for your first errand.
   Walk with the arrows. Outside, press **Space** for the Objective journal.
4. To stop, press **F5** and then **Ctrl+Shift+Esc**. The launcher’s
   **Continue quicksave** resumes slot one. To pick any of the six,
   start at the title and choose **Continue**.

**Several Paydays** opens a separate editable project with fresh slots. To
resume a previous version, choose its entry in the launcher. **Two Worlds**,
**The Long Walk - Antias**, **The Long Walk**, **Antias, 3025**, **Dry Creek,
working yard**, **Dry Creek, revised** and **first shift, WIP** appear when
you have those copies.

To see the tractor, walk east along the main lane towards Recovery.
Watch the strip of tracks just north of the road as you walk. The cab
and bonnet change ends when the tractor starts back. The yard clock
advances with your steps.

On a fresh checkout [build the application](../README.md#build-and-run-on-linux)
first. The launcher uses Python 3 with Tk. Install Pillow in the same
interpreter for the first import of the campaign illustrations. On Ubuntu
the packages are `python3-tk` and `python3-pil`. All preparation runs
locally. The game uses your installation for the terrain, sprites, font
and other CHI resources. No DOS data is supplied.

| Control | Use |
| --- | --- |
| Arrows or numeric keypad | Walk. Use the keypad corners for diagonals. |
| Space or Enter | Advance text, confirm a choice or answer the door. |
| Esc | Skip the prologue, or back out of a question or menu. |
| Space outdoors | Inspect, change movement rate, read the objective journal, show the overhead map or use the six save slots. |
| F5 / F9 | Save / reload the selected slot. A new game starts on slot one. |
| Ctrl+Shift+Esc | Quit the player. |

The first shift starts at one step per key with Enhanced rules. Try a
save at the bridge and another at the counter. The same street remains
open at the end of the shift. Talk to Bryan again after getting paid.

## After the first payday

Bryan has more work. Mara keeps a second list in Shed 03, and freight crews
talk at the tavern south of Recovery. Find the lettered sheds as you head off
the salt or take the quarry road to Limekiln. The first range pass is free once
you qualify through the college, a tow job or a C-bill reservation. Paid bouts
show the stake before you accept. Leave the driving school and come back any time.

The freight-yard broker can buy, sell and store owned machines. The repair bay
next door takes small jobs, and the south tally at Recovery pays even if your
wallet is empty. Ask around for people to hire. Iona at the infirmary can use a
Field Surgery Kit in the field.

**For a first playtest**, see if you can find the infirmary without
opening the directions below. After the job, try explaining what was
wrong, which part you could be charged for and where you'd go next.
The automated tests check the route and the money. The street has to
make sense to a person who has never seen the map.

<details>
<summary>Directions and pay figures for a second run</summary>

* Walk west past the two fuel tanks. Take the turning north around the
  silver shed marked 03. Follow the bend west to the red cross.
* Get the stamped chit. Go back around Three and head east across the
  crossroads. Turn north to the striped door under 01, by a single
  tank and the yellow tractor. Ask Bryan for the terms before leaving.
* At camp, compare the frames from the gun camera. The actuator turns
  freely. The trouble is in the left sole plate. You can leave the
  machine and return to the hut for another look.
* Head south to the cribbing. Brace the foot before crossing the
  bridge or take the long haul road east, south and west. If the heel
  catches you can still back out. The tractor can also bring you home.
* Come through the north gate and turn east at the crossroads. Take the
  Hawk up to the striped sill. Centre it on the driveway. At four steps
  per key a diagonal adjustment can help. Check the invoice, then give
  back the keys. Pike will let you read the slip again.
* Find Teo in the night mess. Go south around 04 and approach the lamp
  on the south wall. Decline and return later or pay 100 for a Saturday
  test ticket. The paid reservation stays in the journal.

| Return | Gross | Repatriation | Fresh damage | Take home | After the optional ticket |
| --- | ---: | ---: | ---: | ---: | ---: |
| Braced, haul road or early tow | 500 | 20 | 0 | 480 | 380 |
| Forced crossing, even with a later tow | 500 | 20 | 35 | 445 | 345 |

</details>

## What you can edit

Choose the same game and **Open editor**. On first use the launcher
creates `work/roster-editor/campaigns/winter-quarters-several-paydays/source/`.
Later launches reopen that copy and preserve your changes. You can select
an earlier personal copy by its previous launcher entry, including **Antias
before the pipe road** and **Antias before the yard book**. The compiled versions and saves are under
`work/roster-editor/games/winter-quarters/`. The launcher groups slots
by the exact game content. Earlier revisions remain in **Saved games…**.
If you edit the game, use the matching revision to resume an old save.

* In the event graph open `wq:orbit`, `wq:flats` or `wq:licence` to edit
  the heading, caption, picture, next page or Esc destination. See
  [picture events](M5_WORLD_ART_EDITOR.md#illustrated-pages) for the limits.
  The title is `wq:opening`. Bryan gives directions in `wq:first-steps`.
* **Worlds / planets** lets you select Antias or Leden. Both are
  1,024 × 1,024 tiles. **Maps** opens Dry Creek, Pipe End, Chain Nine, the
  freight yard, the salt pan, Limekiln and the survey bore on Antias. On
  Leden it opens Postal Yard, Switch House and Wind Post.
  Edit a settlement's entrances, events and local streets there. Use
  **Planet settings** to edit the wading distance.
* In **Project → Narrative → Route checks → Open plan…**, choose the
  `routes.json` beside `source/`. Select `wq:range-menu` in **Story and links**,
  then **Test routes**. **Compare from start** checks selected outcomes
  against uninterrupted play. **Change branch…** changes a destination.
  Update the plan when changing a label, price or landmark.
* **Project → Campaign sources and build** creates a standalone project
  directory for the BtechPort player. Choose **Play from start** to try
  a change. To start over without disturbing your edits, build a new
  directory from the recipe below and open it under **My project**.

```sh
python3 tools/author.py recipe build \
  --file examples/authoring/winter-quarters/recipe.json \
  --output work/my-first-shift --check
```

Choose an unused output name each time. Open `work/my-first-shift/source/`
to edit or `work/my-first-shift/game/` to play. The [WQ05 checks](WQ05_PAYDAYS.md#verification)
cover both worlds. The [recipe inputs](../examples/authoring/winter-quarters/)
include the [image generation prompts and conversion settings](../examples/authoring/winter-quarters/art-prompts.json).

## Scope of this build

The shift records the Shadow Hawk's condition when you take the keys.
Fresh damage lives on the machine and affects the invoice. The clerk in
Shed 02 keeps the yard book for storing and exchanging owned machines.
The current campaign covers three paydays, crew and used stock, Saturday at
the range and the optional winter postal survey. The next chapter begins at
Dry Creek's north gate.

[Full production plan and model recommendations](WINTER_QUARTERS_PRODUCTION.md)
and [story design](WINTER_QUARTERS.md) contain spoilers.

## Visit the winter country

Find stores in **Shed 02**, on the back lane south of the main Dry Creek
crossroads. Enter **Try the survey trainer**. This is a college exercise set
on Leden. The clerk keeps your place in Dry Creek. Return a borrowed work
machine to Recovery before sitting at the viewer. The trainer is free.

The postmistress at Switch House and the instrument at Wind Post each have
part of the morning dispatch. Visit them in either order. Your route card
and the people you meet give bearings for both the high and low roads.
You can save at either stop. Return to **winter stores, Shed 02** to file
your card or stop the reel early. You can pick up a partial card later.

| Field gear | How to get it | What it does |
| --- | --- | --- |
| MedKit | Dry Creek infirmary, 75 C-bills | Improves field treatment through **Heal Characters** in the Space menu. |
| Field Surgery Kit | Dry Creek infirmary, 375 C-bills | Gives a medic with medical skill 3 or higher access to the advanced treatment table. The basic kit still helps a less experienced crew. |
| Mapper | After filing the signed postal card, ask the Dry Creek stores clerk | Charts the current 64 × 64 sector of the planet as you travel. The map is also usable before earning it. |

The kits are permanent party equipment. The nurse charges once per kit.
Renn starts with medical skill 1. The first recovery job and postal survey
are playable without buying either roll. You can leave the main road and
visit the water office on Antias before taking the first job.

For separate title and effects levels the player accepts `--music-volume 0..100`
and `--effects-volume 0..100`. `--mute` silences both.

## Take the pipe road

Follow Dry Creek's south lane past the sheds. Turn east at the pair of
tanks. Repeated pairs of pressure tanks lead to the Water Office at Pipe
End. The clerk knows the low road. You can take it back or explore
it first. The overhead map records the country you have visited.

At the river, infantry and BattleMechs can wade two terrain tiles from
dry ground. At the next deep step the party stops and a message appears.
Turn back to shore or take the road bridge. Hovercraft can cross open water.

## See the new terrain

WQ02 adds new country to the first shift. The separate technical trial
adds no story chapter.

Walk north from the camp across the white salt. Look for the break in
the rocky ridge. Beyond the pass, a small dry lake lies in yellow dunes.
The grass gives way to sand, then a thin ochre rim around the basin.

The launcher reads the original joining shapes from your verified CHI
files on first creation. It mirrors the edges using the same rule as CHI.
In **Worlds / planets** look for CHI Wood, CHI Sea, CHI Ridge and CHI
Scrub in the jigsaws. Salt and Sand are new drawings and pieces.
The layout stays editable. Keep these private copies local. The
distribution guard rejects their original-derived layout metadata.
Share the portable recipe instead. The command-line and atlas recipes
use independent joins so you can generate them before setting up CHI.
Both versions have the same roads, landmarks and first job.

## Generate an atlas

From the repository root, use Python with Pillow. Give each run a fresh
output directory. No DOS data is needed to make the previews.

```sh
python3 tools/winter_atlas.py --output work/antias-options --seeds 3025 810 1969 42
python3 tools/winter_atlas.py --output work/antias-surprise --random
```

Open `atlas.png` in either directory. The white box marks Dry Creek.
Each numbered subdirectory has a 128 × 128 greyscale heightmap,
a full 1,024 × 1,024 terrain overview with the town in place, and a
recipe. Higher ground is lighter in the heightmap. The terrain view
uses each tile's overview colour. Local rivers, salt, roads and buildings
are drawn over the relief. The game stores ordinary editable jigsaws.

Choose a seed by the shape of a journey. For example, 810 has a deep
southern gulf. Build the candidate separately with your local CHI data.

```sh
python3 tools/author.py recipe build --file work/antias-options/810/recipe.json --output work/antias-810 --check
```

Choose **My project** and open the new `source/` in the editor. Each atlas
recipe has its own package ID. The standard game uses seed 3025. Supply
one to eight different numbers from 0 through 2147483647, or use
`--random` to record four new seeds. Regenerating produces a fresh
project. Keep edits in the project you chose.

These are starting points for a designer. The first shift and its
approaches stay fixed. Check routes to any new locations on foot and
in a mech. There may be isolated islands or long stretches of empty
country. The generator places no extra settlements or missions.
