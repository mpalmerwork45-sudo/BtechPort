# WQ04 · Two worlds and a morning mail run

**Play from the launcher.** Select **Winter Quarters (Two Worlds)** and choose **New game**. At Dry Creek, find stores in Shed 02 on the back lane and ask about the survey trainer. The college lends you its viewer. Your task is to decide which road can carry the morning mail. You can take the roads in either order, stop early and resume with the marks already on your card. The clerk returns you to the same desk on Antias. The main story reaches Leden later. [Player guide](WINTER_QUARTERS_PLAY.md#visit-the-winter-country)

## Field equipment

| Item | Where it comes from | What changes in play |
| --- | --- | --- |
| MedKit | The Dry Creek infirmary charges 75 C-bills. Ask about supplies or visit the dispensary one tile west of Mara's door. | The party can use its dressings for field treatment through **Heal Characters** in the Space menu. |
| Mapper | File the winter postal card with both marks, then ask the Dry Creek stores clerk for the instrument. | Where walking reveals nearby terrain, the Mapper surveys the current 64 × 64 sector. Exploration is recorded separately on each planet. |
| Field Surgery Kit | The same dispensary charges 375 C-bills. | A party with medical skill 3 or higher can use the advanced treatment table. Renn starts with medical skill 1. Hiring and training belong to WQ05. |

Both medical rolls are reusable. Buying one twice leaves your money alone. The counter quotes its price before purchase and handles coming up short. The first shift and the survey can both be finished before buying supplies.

## Terrain and towns

Each planet has 1,024 × 1,024 terrain tiles in 256 sectors. Antias has a salt basin, dry ridges, a freight spur and a working pipe district. Follow the pressure tanks from Dry Creek to Pipe End and look for the intake on the low road. On Leden, two mountain ranges flank a crooked sound. The high postal road follows the railway past snow fences and a signal. The low road crosses the lead on timber decking and passes a weather mast. Switch House and Wind Post both have entrances and people or instruments with a purpose. Shallow approaches allow wading. Deep water stops infantry and mechs.

Dry Creek starts at world tile (488, 464). Postal Yard starts at (704, 688). Its street layout is linked to Dry Creek in the Construction Kit. At local tile (20, 46), the same west turn leads past two tanks to the red cross at (11, 41). In winter the shed walls, road surface, plough, doors and people change. A refresh of the shared street preserves the two winter services and local overlays. Three separately switchable patches in Dry Creek let a later chapter change the yard in play.

The verification tool renders both complete composed surfaces at one pixel per tile, including settlement overlays. It checks the water boundary and the overhead colours for all 16 joining shapes of water, scree and cliff. At walking scale the cliff has a raised face and the scree has loose stones. At overhead scale the cliff cap is white, scree is dark grey and water is blue. The following local images were generated for this checkout. Repeating the verification below produces them in your chosen output folder. [Full local atlas](../work/wq04/release/two-planets.png) · [Five paired player views](../work/wq04/release/paired-streets.png)

## Title and saves

The quiet maker's card advances to the title painting. The original 56-second recording of *Steel at Dawn* plays once while the title is held. Advancing cuts the cue and opens **New game** and **Continue**. Continue offers the six slots for this edition. New game opens the illustrated prologue. Esc in the prologue takes the player straight to Bryan's briefing. **F5** and **F9** use the selected slot.

The optional manifest field `title_audio` binds an event to `title.wav` and its SHA-256. The source and compiled project both support a silent installation with the same saved-game identity. A supplied recording must match the binding and be 24 kHz mono 16-bit PCM. Music and effects have separate 0–100 volume controls. The production project credits the recording to OpenAI Sound and keeps the editable game separate from earlier editions. [Player controls](WINTER_QUARTERS_PLAY.md#play-it)

## Verification

| Check | Observed result |
| --- | --- |
| Two-way exploration | The Antias road cases visited sectors (7,7), (8,7), (8,8) and (9,8). The Leden circuits crossed six sectors between (11,11) and (13,12). Both orders, filing, early return and a save at the remote mast were exercised. |
| Gameplay | All 27 routes from 13 checkpoints produced the same final save as uninterrupted play. All 27 ordinary keyboard replays also matched SDL state, frame and save. Linux and the Windows executable under Wine matched 767 captured frames across 54 runs. |
| Town editing | Compared five pairs of native 320 × 200 frames at the same local movement coordinates, from the street through the clinic doorway. Edited a summer tile, refreshed Postal Yard, saved and reopened, then undid and rebuilt to the original fingerprint. |
| Medical and survey gear | Tested both purchases, insufficient cash, repeat acquisition, Mapper issue and discovery. A controlled field injury exercised the actual skill-2 and skill-3 healing rolls. Equipment, yard damage and deep-water warning saves matched byte for byte between Linux and Wine. |
| Launcher and editor | A private Linux desktop filled six slots, loaded an existing slot from a cold title, moved and saved there, quit during music, and exercised editor Save, reopen, Undo, Build and Play. |
| Title audio | Ten playback cases passed on each platform, including a held title, early advance, separate volume levels, missing music and resumed games. Full playback generated 2,688,000 title samples at the 48 kHz output rate and ended once. |
| Compatibility | Linux and Windows under Wine each passed 95 CTests. All 48 original-campaign scene comparisons passed. Twelve saved-game fixtures per platform covered both editions, both editable CHI imports, Bell, Cinder, the previous pipe-road release and formats v1–v5. |

An independent AI reviewer followed the winter directions cold. The map and story reviews prompted clearer road bearings, winter doors that meet the ground, and distinct art for ridges and scree. First-time human navigation, listening on physical speakers and a native Windows desktop remain for the later playtest. The walkthroughs cover the named corridors. The atlas covers the full terrain.

The installed local build uses 6 maps, 189 event nodes, 359 tile definitions, 748 jigsaws and 347,136 authored art pixels. The full-campaign estimate reserves 928 of the engine's 1,024 jigsaws. The two editions were each rebuilt reproducibly. Their fingerprints differ because the launcher reads the local CHI terrain joins. [Campaign budget](winter-quarters-budget.json)

| Build | Compiled fingerprint |
| --- | --- |
| Local terrain joins | `13452aa224ea6f5cb3d3a363b8c408c25e14551495eb09208377676fec7b8276` |
| Portable recipe | `062b7b6211b8ed6edcaa0f53f143ffc6e9e09a9b8f24ae9523cc348ce20a834d` |

## Reproduce

Configure your own DOS 1.03 files in **Player setup**. Run these commands from the checkout with fresh output directories.

```sh
./scripts/build.sh
cmake --build build --target btp-winter-probe
python3 tools/winter_verify.py --output work/my-wq04 --local-joins --shoreline --sdl
python3 tools/winter_title_check.py work/my-wq04/game --output work/my-wq04-audio
python3 tools/native_smoke.py --editor-winter-only
```

The first verifier writes the two atlases, paired street approach, route recordings, budget and edit/undo proof. For the portable recipe, omit `--local-joins` and give it a new output directory. With the Windows build, probe and Wine available, add `--windows` to the route verifier and run the title checker a second time with `--windows` and a fresh output directory.

The launcher keeps the editable project at `work/roster-editor/campaigns/winter-quarters-two-worlds/source/`. Older personal editions keep their own launcher entries and save families. [Production plan](WINTER_QUARTERS_PRODUCTION.md)
