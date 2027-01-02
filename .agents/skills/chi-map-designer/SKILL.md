---
name: chi-map-designer
description: "Use when creating or changing a top-down campaign map, terrain, building footprint, crossing, town edge, world jigsaw or route through a settlement."
---

# CHI Map designer

Read [campaign art](../../../docs/CAMPAIGN_ART.md) and [the authoring guide](../../../docs/AI_AUTHORING_GUIDE.md). Identify the editable source or recipe and record existing edits before working. Use an isolated build under work/. Leave original files and personal saves alone.

1. Describe who works here, where the player arrives, one landmark, two destinations and an alternate route. Block in the walkable negative space. Test what is legible in the 216 × 200 player viewport in both directions.
2. Consult $chi-tile-knowledge for comparable districts and complete structures. Plan square footprints, then step lit and shaded faces down and right. Carry inner corners into returns, roofs into walls and a usable sill into the street. Give bridges approaches, edges, bearings and a readable passage over water. Draw a new piece when no suitable one exists.
3. Compose roads, water and woodland across seams, patches and town overlays. Vary quiet ground by use and material. Check the miniature separately. Keep tile coordinates distinct from movement coordinates. Use authored templates for repeatable geometry.
4. Run `python3 tools/author.py validate PROJECT` and the [tile check](../../../docs/CHI_SKILLS.md). Rehearse foot and permitted vehicle approaches, diagonal entries, retreat, and return after state changes. Provide the source IDs, crops, frames, route evidence and unresolved risks for $chi-map-reviewer.

For country between settlements and long approaches use $chi-wilderness-designer. Inspect the journey at several scales before detailing a junction.
