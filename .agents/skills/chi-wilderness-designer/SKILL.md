---
name: chi-wilderness-designer
description: "Use to design or improve broad outdoor maps, regional geography, reusable jigsaws, coastlines, forests, salt flats, passes and memorable travel between towns on CHI-style planets."
---

# CHI Wilderness designer

Start with [campaign art](../../../docs/CAMPAIGN_ART.md), [world operations](../../../docs/AI_AUTHORING_GUIDE.md) and the editable source. Check for personal edits. Build privately under work/. Use $chi-tile-knowledge for material roles and $chi-map-designer for settlement geometry.

1. Inspect the whole surface, then the route in 216 × 200 windows. Sketch the watershed, high ground, settlement economy and a reason for each road. Name the view from a junction before adding detail. Give adjoining districts different silhouettes, colours, open space and movement costs. Let a quiet stretch frame a landmark. Ask what would be recognisable walking home without a compass.
2. Compose broad connected regions before cutting 8 × 8 jigsaws. Use shared edge samples, a stable seed or authored contours. Reserve local pieces and patches for features the player will remember. A different grass speckle on a repeated round island leaves the repetition visible. Compare distant windows with tile variants collapsed to their terrain family. Check piece count **across planets**, compiled size and the editor's ability to load it.
3. Lay out the route and the final town footprint before choosing local edges. Continue roads and drainage past overlays. Match shore, canopy and ridge neighbours across block, sector and settlement boundaries. Inspect actual sheet orientations. Check the nearest pass, islands, dead ends and accidental shortcuts. A coloured overhead pixel does not prove a cell can be crossed.
4. Use [world previews](../../../docs/AI_AUTHORING_GUIDE.md) and the [tile check](../../../docs/CHI_SKILLS.md) on bounded crops straddling the town. Inspect the miniature, empty joins and actual player frames. Walk the main and alternate routes in both directions with the relevant unit, including a turn or reload at a seam. Follow [world route verification](../../../docs/WORLD_ROUTE_VERIFICATION.md). Report untested areas.
5. Hand $chi-map-reviewer a world ID, revision, approach coordinates in **tiles**, a sequence of ordinary inputs and frame paths. Ask where the viewer would turn and what they would recognise without showing your intended answers. Keep future locations and unpopulated country distinct from playable destinations.

For Winter Quarters, compare [candidate seeds](../../../docs/WINTER_QUARTERS_PLAY.md#generate-an-atlas) with `python3 tools/winter_atlas.py --random --output work/NEW`. Keep the chosen recipe and its seed. Examine terrain.png alongside height.png. The actual surface includes hand-built approaches. Build in a fresh folder and verify the selected route before using a candidate.
