---
name: chi-tile-knowledge
description: "Use when identifying CHI tile sheets, deciding which pieces belong together, checking an entrance or researching an unfamiliar roof, road, bank or wall."
---

# CHI Tile knowledge

Read [the tile workflow](../../../docs/CHI_SKILLS.md) and [the style guide](../../../docs/CHI_STYLE_GUIDE.md). Work from the repo root. Use only the owner's supplied DOS installation. Keep all extracted examples in ignored work/ and both reference directories unchanged.

1. Trace the visible cell through overlays and resolve its project ID to sheet and graphic. If given only a screenshot, locate a source map or matching frame first. Distinguish displayed pixels, animation frame, collision rule and overhead colour.
2. Run `python3 tools/chi_tiles.py lookup chi:land-97` with the exact ID. Use `find "Mechit-Lube"` for named thresholds or `find roof` for human labels. The labels are incomplete. Read the counts, all four sides and the 5 × 5 contexts. Blank margins mean unknown. A projected wall rule alone cannot identify a building.
3. Open matching crops in a private catalogue made with `python3 tools/chi_tiles.py catalog --output work/NEW`. Compare two different locations when possible. Check how light, recesses, faces and paving continue. For a custom tile inspect its source art and its rendered neighbours instead.
4. Return the source ID, observed placements with coordinates and counts, likely role and orientation, competing interpretations and a suggested use or test. Disclose missing evidence. Never infer a service from one nearby tile or declare a new use forbidden because it is rare.
