# The Cinder Line

## Chapter one · Dead Weight

The [campaign design brief](GAME_DIRECTION.md) and [art direction](CAMPAIGN_ART.md)
explore an alternative opening and four new arrivals. Those pages are
creative proposals. The play instructions here describe the current chapter.

An ore train rolls into Weighhouse without its driver. The freight
company says eleven railway workers came home in a sealed car. Pell has
weighed the car. It's empty.

You play Ellis, a mercenary with a Phoenix Hawk and 450 C-bills.
This is an original, editable BattleTech fan chapter built with AI
assistance. It has its own story, maps, rules and save slots. It uses
the CHI presentation with local DOS graphics, sound and fonts, the
project's Updated portraits and editable freight signs, cranes, tanks
and dishes. The two freight roads and four towns are playable. The
surrounding wilderness is open to exploration. Later chapters are plans.

## Play

1. Run `./BtechPort` on Linux or `BtechPort.cmd` on Windows. In a fresh
   source checkout, [build the player](../README.md#build-and-run-on-linux)
   first or choose **Build application** in the launcher.
2. Choose **The Cinder Line (chapter 1)**, then **New game**.
   If asked, set **Player setup → Original game folder** to your own
   CHI DOS 1.03 folder containing `BTECH.EXE` and save the settings.
3. Space advances text. Move with the arrows, including diagonals on
   the keypad. Enter or Space confirms a selection. Walk up to a person
   or a yellow diamond to interact. Esc backs out of choices.
4. In the field, press Space for **Objective journal** and **Show Overhead
   Map**. F5 quicksaves and F9 reloads. Ctrl+Shift+Esc exits. Use
   **Continue quicksave** to resume the same revision. The chapter
   starts in Enhanced combat mode.

**First playtest.** Try it with only those controls. Note the first place
where the next destination or an instruction is unclear. Save on each
planet and reload. Record the landmark, journal text, direction of travel
and whether you could recognise the destination on your return. Try
manual combat before testing computer control. Record the rounds survived,
damage and whether you could complete the trip after withdrawing. The
automated runs use the computer for the five-round defence.

<details>
<summary>Directions and outcomes for a second run</summary>

* At the start tap Up twice. Take the audit at the yellow diamond.
  Head east along the road past the grain towers to the silver booking
  office at High Lift. The trip to Sleet takes three game days.
* From Salt Pier follow the road west. It turns south around the lake,
  then west, north and west again. Talk to Sera at the Cut. Broadcasting
  the names gets the families a court order. Sealing the roll pays 500
  immediately and leaves the company guards in place.
* Return east to Salt Pier, cross to Calder and go west to Pell.
  Filing the audit pays 1,800 less 100 freight. The north gate opens.
  Pick up the extraction contract. The repair bay is southeast of Pell.
* You can hire Kit Vale for 200 southeast of the Salt Pier booking
  office. The Salt exchange nearby sells a Rook under **Yard stock →
  Mechs → Medium** for 1,000. Assign Kit in **Allocate men in 'Mechs**
  on the Space menu. Finish the assignments with **Done**.
* Go back to Sera on Sleet. Serve the court order or cover the train for
  five rounds. Withdrawal leaves the assignment open. After success,
  the yard empties. Take the packet back to Calder. Fresh freight
  appears by the scales. Collect 4,300 at the weighhouse.
* With no purchases, the public and sealed routes finish with 6,450 and
  6,950 respectively. The public route with Kit and a Rook leaves 5,250.
  The money is paid only once. **Keep exploring** leaves the two planets
  open. Revisit Pell for **Close the chapter** and press Space at the end.

</details>

## Edit

Choose **Open editor** with the chapter selected. First launch creates
`work/roster-editor/campaigns/cinder-line/source/` in a source checkout.
The launcher reuses that copy and preserves edits. The compiled revisions
and slots live under `work/roster-editor/games/cinder-line/`. Keep the
old revision for old saves. **Saved games…** lists them.

* **Worlds / planets** contains Calder and Sleet. Each planet has 128 × 128
  jigsaws of 8 × 8 tiles. Edit town overlays in **Maps** and the road
  between them in the world editor. Reconnect approaches after moving a town.
* **Project → Narrative → Route checks → Open plan…** opens `routes.json`
  next to `source/`. Select `cinder:copy` in **Story and links** and
  use **Test routes** for the two outcomes and the option to wait.
  **Compare from start** checks against uninterrupted play. Change
  destinations with **Change branch…**. Update the plan if you change
  labels, coordinates, rewards or outcomes.
* **Project → Campaign sources and build** creates a new game package.
  See [campaign limits](CAMPAIGN_CAPACITY.md) for the v5 upgrade in
  other projects. The chapter is already v5.

For an independent authoring workspace, choose an unused output directory.

```sh
python3 tools/author.py recipe build --file examples/authoring/cinder-line/recipe.json --output work/my-cinder --check
python3 tools/game_editor.py work/my-cinder/source
python3 tools/author.py inspect work/my-cinder/source --query summary
```

Add `--play` to the build command to start the verified game. Omit both
`--play` and `--check` to generate source and a playable package without
reading any DOS files. The [recipe](../examples/authoring/cinder-line/recipe.json)
sets the package ID, title, starting funds, two contract payments and defence duration.
Run `python3 tools/author.py recipe list` for allowed values.
The package carries credits for the supplied data and artwork. Keep local
DOS files, saves, compiled projects and playtest images private.

## Production plan

The following is a working outline for a larger game. The title, systems,
characters, geography and costs are provisional. The plan leaves the
built-in campaigns, private imports, Last Beacon and The Bell Run separate.

| Stage | Proposed work | Playable acceptance |
| --- | --- | --- |
| 1 · Dead Weight | Audit and extraction on both planets | Return with a court order or survive the siding. Hire Kit, revisit both yards and settle once. Implemented. |
| 2 · The Switch | Two jobs restoring a Calder branch line. Introduce a fifth settlement and one interior. | Save during an interrupted repair. Show how each outcome changes the departure road and a broker inventory. |
| 3 · Salt Debt | Two jobs on Sleet. Add a sixth settlement, ration depot and a rival labour agent. | Test paid passage and a free fallback with zero money. Return after a missed deadline. |
| 4 · Through Freight | Two contracts moving an escort and spare parts in opposite directions. | Preserve the escort's condition through retreat, repairs and a return crossing. Test a two-machine party. |
| 5 · Black Signal | Two contracts to expose or protect the freight syndicate. | Use prior evidence to change the opposition and keep both political paths finishable. |
| 6 · Last Manifest | Two contracts opening the last corridor and resolving the dispute. | Verify distinct endings, unpaid and paid branches, returning crew, and continued free travel before exit. |

The [scope file](../examples/authoring/cinder-line/scope.json) contains
whole-campaign totals **including** Dead Weight. The verifier compares them
with the actual source and compiled loader. A [separate test](../tests/test_cinder_line.py)
builds all counts together with placeholder definitions. The test establishes
storage feasibility. Each later chapter will need real route and balance checks.

| Resource | Chapter | Planned total | Shared capacity |
| --- | ---: | ---: | ---: |
| Planets | 2 | 2 | 16 |
| 64 × 64 sectors | 512 | 512 | 768 |
| Discovery cells | 32,768 | 33,920 | 57,344 |
| Local maps | 4 | 24 | 64 |
| People | 17 | 29 | 32 |
| Shop inventories | 12 | 18 | 32 |
| Regions | 6 | 26 | 32 |
| Contracts | 2 | 12 | 32 |
| Objectives | 2 | 36 | 128 |
| Encounters | 1 | 12 | 64 |
| Combat groups | 1 | 13 | 16 |
| Combat hooks | 3 | 27 | 32 |
| Named tactical units | 0 | 12 | 32 |
| Events | 108 | 780 | 1,024 |
| Flags | 4 | 44 | 64 |
| Terrain changes | 3 | 42 | 128 |
| Travel links | 2 | 8 | 64 |

* **Maps.** Six towns, six detached interiors and twelve tactical maps
  fit the plan. Eighteen detached 64 × 64 maps add 1,152 discovery
  cells. The current fight uses the existing town map. A detached
  version is included in the future allowance.
* **Cast and trade.** One lead and four street contacts at each of six
  towns, plus four further specialists, make 29. Portrait-only speakers
  and the eleven people represented by the extraction objective take no
  additional actor slots. Three separate sales in each settlement give
  18 inventories. Each sale can reference many shared machines.
* **Combat.** Reserve one group and two hooks per fight, plus a second
  group and three extra hooks across the twelve fights. Use ordinary
  encounter enemies when they need no triggers. The first operation
  uses one group and three hooks. Up to twelve non-party units can
  participate per encounter including reserves. Review each new chapter
  against the remaining three groups and five hooks.
* **Writing.** Allow three objectives and 65 event nodes per contract
  on average. Count entrance triggers, service dialogue and travel
  in those totals. The two planets share all budgets. Further expansion
  should use measured needs. The JSON loader also has independent byte
  and node limits. A denser game may hit them before collection caps.

For each chapter, retain a clean source build and route plan, verify
exploration and both return journeys, compare saves at a decision and
during combat, and test a fresh player profile. Include an unprompted
human playtest before growing the route network. See [Batch 12
verification](TESTING.md#m6-batch-12).
