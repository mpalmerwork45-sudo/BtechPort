# WQ03 · Antias and the field trials

The playable addition is a journey on Antias. Two roads link Dry Creek, a water office and an intake station. Each place offers a reason to stop. Players can discover the stations in either order, reload out in the district and return to town a different way. Leden has a private engine fixture. Its first public expedition is part of WQ04. [Spoiler-free play and edit instructions](WINTER_QUARTERS_PLAY.md#take-the-pipe-road)

## Planet walking

Antias uses two terrain tiles of wading depth. The engine looks for dry accessible terrain within the world's configured distance, measured through cardinal steps. It reads the final composed terrain, including a city, bridge, island or active terrain change across a sector edge. A person tests the cell underfoot. A BattleMech tests both ground cells. The whole party must fit before each half-step. A four-step order can stop partway and the next input can take the party back to shore. Ground vehicles keep their drive restrictions and hovercraft can cross deep water.

Adventure v6 authors can set `wading_tiles` from 0 to 8 for each planet. Zero preserves the earlier authored movement rules. The original CHI adapter evaluates its own surrounding world descriptors and literal terrain overrides. The two-tile setting is a design choice for Antias. [Walking rules](AUTHORED_WALKING.md#shore-depth-on-authored-worlds)

## Capacity, ownership and payroll

The first-shift campaign uses adventure v6, runtime 0.8 and save format 57. The full-size test builds two 1,024 × 1,024 surfaces plus 32 local maps. It measures 1,364 events of 2,048, 51 combat groups of 64, 106 hooks of 128, 45 persistent actors of 64 and 33,280 discovery cells of 57,344. The editable projection contains 3,545 source files. Its held-hook save occupies 30,921 bytes including the project envelope. The final event, group, hook and actor IDs each survive a pending and a suspended hook. [Capacity fixture](../tools/winter_extended.py)

Four machines can deploy together. Eight additional machines can occupy storage racks. Each rack records its depot, hull, equipment, bins, critical damage and preferred crew. A full-bay exchange stages both records and restores an available crew member by identity. A player can store the lance, take a loan and collect their own machine later. The clerk in Shed 02 opens the yard book.

A contract records each panel when the pilot takes the keys. The yard charges for new damage to that panel up to the agreed cap. Fixing an unrelated panel cannot reduce that charge. The two first-shift invoices take 500 C-bills gross and apply a levy of 20, with 35 more for the damaged return. The receipts therefore pay 480 or 445 before other work or purchases. The field trials also exercise a full party, damage on separate panels, loan custody and eight occupied racks. [Contracts and settlement](../port/core/contracts.c)

## What the private range exercises

| Mechanic | Observable behaviour |
| --- | --- |
| Fixed fire | An observer supplies a ground coordinate. The battery keeps the last fix if the observer goes down. Both renderers mark the lane. A passing obstruction shortens the line, and a unit moving into it can take the shot. A shot into empty ground spends its attack and its effect ends at that ground coordinate. |
| Reserves | A named pair shares finite stock. Withdrawing after one casualty preserves the survivor's position, armour, remaining rounds and route. Re-entry keeps the kill count. Both members of the old wave must be gone before the reserve reuses their slots. The `group_kills` condition counts losses across waves. |
| Field repair | The `owned_service` hook can take a specified bay or the highest-priced eligible damaged machine. The example costs 50 and takes two round boundaries. A unit under repair cannot move, fire or trade. An occupied exit delays release. Re-entry resumes the job. It returns the same machine and crew with the same ammunition. |
| Reinforcement and escort | A new group waits for space for all its members. A moving actor can stop an arrival. Hostile patrols and friendly escorts can follow authored waypoints. The test runs both a manual hold and computer combat to completion. |

The range source contains four original 24 × 24 walking sprites, with eight headings and four poses per heading. The Black Knight BL-6-KNT, Highlander HGN-732, King Crab KGC-000 and Nightstar NSR-9J keep the published loadouts in the variant sheet. It records their walk, run and jump allowances, armour, structure, ammunition, heat and provisional prices. The generated source and game include their data credits. [Variant sheet and pinned data sources](WQ02_TRIAL.md#the-four-machines)

| New behaviour | Kit implementation |
| --- | --- |
| Gauss rifle | Each round delivers 15 damage for one heat. Targets up to three map-distance units away add two to the target number. The next three units add one. A newly destroyed rifle deals 20 internal damage, with excess transferred inward. The rounds themselves are inert. [Gauss rifle](https://www.sarna.net/wiki/Gauss_rifle) |
| ER PPC | The authored shot does 10 damage for 15 heat, reaches 23 tabletop hexes and has no close-range penalty. Each hex spans three range units in this adaptation. [ER PPC](https://www.sarna.net/wiki/Extended-Range_Particle_Projector_Cannon) |
| Medium pulse laser | Six damage, four heat, six hexes maximum. The same attack query used by the player and the computer applies the two-point targeting bonus. [Medium pulse laser](https://www.sarna.net/wiki/Medium_Pulse_Laser) |
| Double heat sink | The Nightstar dissipates 28 points with intact equipment. Eleven integral doubles supply 22 and three external sinks supply six. One external critical removes two points of cooling until repaired. [Double heat sink](https://www.sarna.net/wiki/Double_Heat_Sink) |

All 23 mounts fire in the rules drill. The eight finite bins expend 132 rounds. A dry bin drops out of the computer's fire orders. The field-service and rearm tests check that a repair preserves spent ammunition and a paid refill restores it once. The Construction Kit edits these behaviours in a v6 project. Earlier formats keep their original definition choices.

**Remaining approximations.** Range Six uses the kit's compact critical slots, provisional prices and existing ballistic, PPC and laser effects. The Nightstar's integrated sinks are a cooling capacity. Individual integrated sink criticals, tabletop engine architecture, CASE and active-probe rules have no separate simulation in this trial. The pictured four machines are technical fixtures. Their introduction to the player belongs to the later story.

## Reproduce

Build the player and focused probe. Use the local DOS resources configured in Player setup and fresh output directories. These commands give the two projects different save families.

```sh
./scripts/build.sh
env PATH=/usr/bin:/bin cmake --build build --target btp-winter-probe -j 2
python3 tools/winter_verify.py --local-joins --shoreline --sdl --output work/my-antias-check
python3 tools/winter_extended.py --output work/my-range-check
```

Select **My project** in the launcher. Open `work/my-antias-check/source` to edit the public shift or `work/my-range-check/range-source` for the trials. The matching compiled packages are `game` and `range-game` respectively. For the usual player entry, select **Winter Quarters (The Long Walk - Antias)**. The verification scripts accept `--windows` when the Windows build, probe and Wine are available. [Verification record](TESTING.md#wq03--antias-and-the-field-trials)
