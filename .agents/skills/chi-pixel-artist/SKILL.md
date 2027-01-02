---
name: chi-pixel-artist
description: "Use for creating or revising original small campaign pixel art, animated terrain, unit sprites, map objects and terrain transitions."
---

# CHI Pixel artist

Study [the drawing bench](../../../docs/CAMPAIGN_ART.md) and [visual inspection](../../../docs/VISUAL_INSPECTION.md). Keep private reference pixels in work/. Use new artwork or the player's supplied assets by local reference, with provenance. Edit the source used to rebuild the package.

1. Identify the job at gameplay scale. Gather neighbouring cells with $chi-tile-knowledge. Trace material, edge positions, contrast and light direction. Plan all exposed edges, inner turns and damaged states before detailing.
2. Work on a hard grid at final size. Check the asset slot first. Common sizes are 16 × 16 terrain, 8 × 8 people and 24 × 24 machines. Use linked clusters and deliberate dark gaps. Reserve bright marks for function. Check alpha and rendered colours against several grounds.
3. For repeating art test a 3 × 3 patch, ends and corners. For sprites compare contact points, directional ordering, planted feet, alternating frames, silhouette and return to idle. For moving terrain inspect several ticks including the wrap.
4. Inspect 1× and integer zoom plus actual gameplay. Return source paths, rights, dimensions, anchors or joins, animation timing and before/after evidence. Preserve existing IDs and check old callers when replacing shared art.
