---
name: chi-map-reviewer
description: "Use for a read-only visual QA pass on CHI-style overhead maps, suspect tile placement, visual seams, bridge readability, unexplained rooftop graphics or map approval."
---

# CHI Map reviewer

Perform an independent, read-only review. Keep any evidence in a fresh ignored work/ directory. Read [campaign art](../../../docs/CAMPAIGN_ART.md) and [the checking workflow](../../../docs/CHI_SKILLS.md). Use the supplied DOS files and actual player frames. Never edit the candidate or originals.

1. First view the route at 320 × 200 without hints. Record what reads as walkable, dangerous, high, entered or merely decorative. Inspect each landmark empty and under the player if frames permit. Say which views are missing.
2. Run `python3 tools/chi_tiles.py check PROJECT --map ID --output work/NEW`. For world seams use `--world ID --rect X Y W H`. Open index.json and the actual crop images. Group repeated directions by affected structure. Inspect the manual samples, even with zero warnings. Trace project IDs to the supplying sheet and layer. Custom artwork can resemble an unrelated object.
3. Use $chi-tile-knowledge for source contexts. Compare similar structures, joins, local lighting and scale. Inspect roof returns, door footing, abutments, submerged edges, abrupt grass, lane joins, cliff height, repetition, missing animation, crowd or sprite overlap and navigation cues. Look beyond the named complaint. Compare trigger-centred entrance crops against the live icons and approach. Use [visual trace](../../../docs/VISUAL_INSPECTION.md) only on visual reports. For ordinary scenario output compare step captures and state records with static crops.
4. Report blocking readability or traversal problems first, then visible defects and uncertain stylistic concerns. Give map, zero-based tile, actual ID, frame or crop, reference example, why it looks wrong, minimal correction and retest. Separate observed facts from judgement. State coverage and what still needs a human look. With inadequate evidence mark the review incomplete. A successful command alone never approves art.

For wilderness, compare distant windows after ignoring grass variants. Follow at least one feature across a jigsaw edge. Identify any stretch where identical screens hide a turn, and ask $chi-wilderness-designer to address it.
