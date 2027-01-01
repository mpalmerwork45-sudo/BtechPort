# The Bell Run

The shift bell is silent in Bellwater. Six people are trapped in a mine
on Morrow. Someone needs to get the bell onto the next packet, and the
only machine dispatch can spare is a hired Jenner.

This short campaign follows Kel across two planets. You can walk straight
from town onto the road and see the next settlement come into view. A
packet boat takes you between planets. Each crossing takes two game days.
Your choices on Morrow affect the defence of Bellwater when you get home.

## Start playing

Use the [build instructions](../README.md#build-and-run-on-linux) and supply
your own CHI DOS 1.03 directory. The campaign uses local terrain, character
graphics, fonts and sound. It also uses the project's Updated portraits
and editable landmark art. No original game files ship with the recipe.

1. Run `./BtechPort` on Linux or open `BtechPort.cmd` on Windows.
   In an unpacked kit use `./ConstructionKit` or `ConstructionKit.cmd`.
2. Select **The Bell Run (campaign)** and **New game**. If asked for
   resources, use **Player setup** to set **Original game folder** to
   the directory containing `BTECH.EXE`. Choose **Save setup**, then
   **New game**. The launcher can generate missing caches. From a source
   checkout, use **Build application** first if the binaries are missing.
3. Press Space to dismiss the opening message. Walk north four steps to the brass bell
   below the silver roof. Accept the entrance and ask **Why the bell?**
   or **Sign for the Jenner**.
4. Follow the road east through the electric gate. Keep the lake and
   twin tanks on your left. Look for the silver shed beyond the single dish.

Use the arrow keys to move and Enter or Space to confirm. Outside a
conversation, Space opens the menu. **Show Overhead Map** shows explored
ground. **Objective journal** shows directions and receipts. F5 saves,
F9 reloads, and Ctrl+Shift+Esc quits. **Continue quicksave** in the launcher
uses the F5 save for the selected version.

<details>
<summary>Route hints, rescue outcomes and the first watch</summary>

* **Eastport.** Hand in the bell and Jenner. With the standard recipe,
  400 starting C-bills, 100 hire, 1,800 pay and 100 freight leave 2,000.
  Take the packet to Morrow. Kel arrives on foot.
* **Morrow Quay.** Follow the road east to the bend, north to the twin
  dishes, west a short way and north to the silver pump house at Number
  Nine. If you choose **Wait**, you can come back. The captain waits for
  news before sailing.
* **Number Nine.** Both rescues save six. **Drop steel. Lift six.** brings
  two militia volunteers home to repair Brass in battle. You have one
  armour rack. **Winch them up slowly** takes six more hours. You have two
  racks and the crew stays behind to recover.
* **Return.** Retrace the bends to the grey shed at the quay. Sail back
  and follow the lake road west. The mill is in ruins. Turn north to the
  watch dish inside the electric wall.
* **Bellwater.** Take the Phoenix Hawk loan. You can leave and save before
  choosing **Defend the breach**. Hold for seven rounds. Computer control
  works. With the volunteers, Brass can fight from round three. The new gap
  in the wall stays open after withdrawal or victory. You can try again.
* **Payday.** Return west to dispatch and collect 1,200 C-bills. The Hawk
  goes back and a half-armoured Jenner with empty bins is yours. Use
  **Space → Allocate men in 'Mechs** to put Kel in it. The foundry is
  southeast of dispatch, below the road. Armour costs 300 and one rack
  per successful repair. Rearming costs 60. You can spend a rack on the
  Hawk before giving it back, so check the supply first.
* **Afterwards.** Sail again, revisit the mine, explore or take another
  watch. The first bounty and salvage only pay once. The reserve contains
  eight cutters deployed in pairs. Each watch also has a new lead scout
  so the defence stays playable after those reserves run out.

</details>

## Edit your copy

With **The Bell Run (campaign)** selected, click **Open editor**. First
use creates `work/roster-editor/campaigns/bell-run/source/`. The launcher
keeps using that copy. Reopening or choosing New game preserves your
edits. Changes to playable content get separate save slots. The launcher
keeps the earlier version with its saves under
`work/roster-editor/games/bell-run/`. Use **Saved games...** to find them.

* **Worlds / planets** contains Vesper and Morrow. Each is 1,024 × 1,024
  tiles, built from 128 × 128 jigsaws of 8 × 8 tiles. The two journeys use
  four editable town maps and connecting road pieces. Farther afield the
  terrain is open wilderness. The story is concentrated along those roads.
* **Maps** contains Bellwater, Eastport, Morrow Quay and Number Nine.
  Change the settlement here and the rural stretch in the world editor.
  The town overlays sit on grass. Moving a town requires reconnecting
  its approach roads.
* In **Project → Narrative → Route checks**, choose **Open plan…** and
  select `routes.json` beside the `source` directory. Find `bell:rescue`
  under **Story and links** and choose **Test routes**. The two rescues and
  the decision to wait are linked to that choice. Try **Compare from start**
  or **Play from checkpoint** to start at the selected route's saved scene.
* Use **Change branch…** to change a destination. Save and replay the
  affected routes. If you intentionally change a menu label, path, reward
  or outcome, update the corresponding inputs or assertions in your
  `routes.json`. Use **Project → Campaign sources and build** to compile a
  fresh playable package. See [the route guide](CAMPAIGN_ROUTES.md).

## Generate a separate copy

From a built source checkout, choose a new output directory each time.

```sh
python3 tools/author.py recipe list
python3 tools/author.py recipe build \
  --file examples/authoring/bell-run/recipe.json \
  --output work/my-bell-run --check
python3 tools/game_editor.py work/my-bell-run/source
```

Add `--play` to the build command to launch after the checks, with saves
under `play/`. Omit both `--check` and `--play` to generate the project
without DOS data. Checks and play default to `Original DOS/` and the three
prepared caches in `work/`. Override with `--data`, `--dialogue-data`,
`--combat-data` and `--world-data` if needed.

Copy [the recipe](../examples/authoring/bell-run/recipe.json) to tune
`package_id`, `title`, `starting_credits` (100–100,000), `delivery_pay`
(1,000–100,000), `repair_cost` (1–400) or `hold_rounds` (5–9). This recipe
generates one authored adventure. To write a different campaign, edit the
generated source modules. The native game reads the compiled v4 package
without Python, the recipe or an AI service.

| Output | Purpose |
| --- | --- |
| `source/` | Editable campaign, including dialogue, terrain, units, credits and data licences |
| `game/` | Compiled game for the native player |
| `recipe.json`, `routes.json` | Parameters, ordinary input sequences, checkpoints and expected outcomes |
| `build-report.json`, `demo-report.json` | Input hashes, package identity, prerequisites and check results |
| `reproduction/`, `analysis.json`, `verification/` | Second build, bounded map analysis and private replay evidence from `--check` |

Keep generated captures and saves private. The map analyser reaches its search
limit on both worlds. The route checks exercise the actual paths to all
six entrances. See [verification and limits](TESTING.md#m6-batch-9).
