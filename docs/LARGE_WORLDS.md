# Large worlds in the BattleTech Construction Kit

Runtime 0.4.0 supports two or three continuous 1,024 × 1,024-tile planets
in one authored campaign. Settlements are local maps placed over the surface.
Walk across a settlement boundary like any other stretch of terrain. Use
ordinary transfer events for interiors or instant travel. Runtime 0.5.0
adds [timed journeys and living worlds](LIVING_WORLDS.md) for campaigns
with persistent terrain, schedules, moving cover and finite reserves.

## Build a world and place a settlement

1. Open **Worlds / planets** in an authored project. Choose **Create world**.
   The default is 128 × 128 jigsaws, each eight tiles square. Select
   **Enable large worlds (v4)** when offered. You can also upgrade under
   **Project → Campaign sources and build**. Keep the earlier package for
   existing saves. Undo can reverse the format change in the editor.
2. Use **Place city** to select an available local map and set its origin in
   world tiles. A map may cross a 64-tile sector edge. **Move city** drags
   the whole settlement. Entrances, encounters, regions and transfer targets
   use local coordinates, so the map and its attached events move together.
   Select a settlement by name to center it, or double-click it to edit its
   local terrain and entrances.
3. Paint with **Jigsaw** for broad changes and **Tile** for individual
   patches. Choose **Composed** to see the game surface, **Terrain** to edit
   under settlements, or **Jigsaws** to inspect the base without patches.
   Stamping a jigsaw clears existing fine patches in its footprint.
   **Entrances** toggles the blue door markers. The overview pans the detail
   view, and Ctrl + mouse wheel zooms the detail from either canvas. Moving,
   stamping and painting each get one undo entry per stroke.
4. Open **Runtime preview** for the compiled 32 × 24 crop at the center
   of the detail view. This reads the player's resolved tile IDs and
   entrance positions. The editor draws the returned crop with its loaded
   tile art. Use **Play here** for an actual gameplay frame, full party
   collision and event behavior. Play can stage unsaved edits.

Projects can use their own art or depend on the player's local CHI data.
For a CHI-style campaign, choose textures and graphic scale from the actual
CHI reference library. The navigation fixture uses test layouts and is
separate from campaign art production. See the [CHI style guide](CHI_STYLE_GUIDE.md).

## Inspect a route

Choose a terrain layer, then use the display selector beside **Grid and labels**.

* **Artwork** shows the terrain at full detail at 100% zoom. Visible jigsaw
  animations use the tile preview clock from four pixels per tile upwards.
  Clear **Grid and labels** and **Entrances** for an unobstructed view.
  The next **Runtime preview** also follows the entrance toggle.
* **Walls** hatches wall tiles in red. Try **Play here** to check the
  whole formation, water depth and movement restrictions for a unit.
* **Overhead** uses each tile's `mini_color` in the project's display palette.
  The small navigator samples these colours. Zoom into the main view to see
  every tile. The editor shows the whole landscape without exploration fog.

In a v4 game open the overhead map from the Space menu. Each pixel covers
one tile. The outlined cross marks the party. Arrows move the camera by
64 tiles until the edge. Space returns to play. The game remembers a
panned view when a checkpoint is loaded. Discovery still covers 8 × 8
blocks. Earlier formats retain their previous map display.
For a working example see [the private terrain trial](TESTING.md#m6-batch-3).

## Link a second settlement to the same layout

In the destination planet, use **Town layout → Create linked variant**.
Select a template local map, name the variant and enter its new world origin.
Optional substitutions such as `beacon:grass=beacon:road` exchange artwork
between tiles with the same terrain rule. Keep shared roads and landmarks in
the template. Use the variant's overlays for local detail, and edit its
entrance events and icons independently.

**Refresh layout** rebuilds the variant's base from the template. It updates
linked entrance positions and retains the variant's entrance IDs, events,
artwork and overlays. New template entrances start with the template's event.
An entrance deleted in the variant stays omitted. If a door disappears
from the template, the variant retains it as a local door. Review new doors
and any destination-specific event links after refreshing. **Detach layout**
keeps the compiled map and removes its authoring link.

The links live in `EDITOR.json`. The player uses the resulting ordinary
maps. Both package and source projects can refresh their links. Refresh
is explicit so a template edit cannot silently overwrite a hand-placed
variant. Follow it with Validate and a route check before building a release.

## Formats and budgets

| Measure | Adventure v1–v3 | Adventure v4 |
| --- | ---: | ---: |
| Largest planet | 1,024 × 1,024 | 1,024 × 1,024 |
| 64 × 64 sectors across all worlds | 256 | 768 |
| Discovery cells across worlds and interiors | 16,384 | 57,344 |
| Local map origin, tile coordinate | 0–960 | 0–1,008, with the whole map in bounds |
| Authored save version | Existing reader for the format | 54 by default, 55 with living world features, 56 with campaign progression |

V4 has the same quest and local map budgets as v3. Up to 16 world IDs
can share the sector budget. With all three full planets present,
8,192 discovery cells remain available for detached maps. A discovery cell
covers eight tiles square. The world and each detached map get their own
range, including when their coordinates match.

The loader resolves stable jigsaw and tile IDs once, composes each sector
on the heap and layers sparse tile patches and settlement maps over it.
The same cells feed the rule map, render, navigation and terrain inspector.
Sector allocation follows the loaded dimensions and retains 16-bit scene
handles. This keeps movement independent of a cache's eviction order.
For changes during play, v4 supports up to 128 replacement rectangles.
The loader still enforces the 16 MiB/300,000-node parser budget, 4,096
patch records per world and all local map and actor limits.

The v54 payload adds 5,120 bytes of discovery bits to the existing 20,480-byte
base. A v54 BTG1 save is 25,760 bytes with its project header. Living world
state adds 296 bytes for v55. [Campaign progression](CAMPAIGN_PROGRESS.md)
adds another 1,636 bytes for v56, bringing The Bell Run to 27,692 bytes.
Each binds the exact content digest. V1–v3 retain their payload sizes and discovery layouts.
Cross-format save migration is refused. The native CHI quest bridge keeps
its separate v53 format and supports authored quest maps through v3.

In a revision-bound authoring request, use `{"op":"campaign.upgrade","version":4}`
before creating a second full world. Use `world.create`, `world.paint`,
`world.patch`, `city.place`, `city.variant` and `city.refresh` for world edits.
Run `author.py inspect` for the current package's remaining budget.
See the [commands](AUTHORING_COMMANDS.md) and [world routes](WORLD_ROUTE_VERIFICATION.md).

## Try it

```sh
python3 tools/large_world_demo.py --output work/my-world-lab
python3 tools/game_editor.py work/my-world-lab/source
./build/btech-port --project work/my-world-lab/game
./build/btp-project preview-world work/my-world-lab/game lab:world-1 952 960 32 24
```

Add `--chi` to the first command for the CHI presentation using your
supplied DOS files, and pass `--data` there if the files live elsewhere.
The generator builds both planets plus one interior, builds the modular
source and uses the native route planner to walk around and back into each
town. It transfers between planets by shuttle, exercises discovery, saves
with the overhead map and entrance prompts open, and resumes the second
planet's shuttle prompt in a separate process. Use a new output directory.
See the [measured checks](TESTING.md#m6-batch-2).
