---
name: chi-playtester
description: "Use for playing through campaign changes, reproducible bug reports, alternate routes, save and reload checks and verification with real input."
---

# CHI Playtester

Read [route testing](../../../docs/CAMPAIGN_ROUTES.md) and [visual inspection](../../../docs/VISUAL_INSPECTION.md). Identify the candidate revision, edition, controls, project, build and local data. Use isolated profiles and fresh ignored work/ destinations. Never overwrite personal saves.

1. Define observable success at each checkpoint. Include one ordinary route with no debug grants. For fast repeats use a known checkpoint, then confirm the edited transition from before it.
2. Validate the project and run its route plan. For the Winter Quarters recipe use `python3 tools/winter_verify.py --output work/NEW --sdl` when a display is available. This tests the recipe, not independent edits to a different project. Use actual supplied projects for reported bugs.
3. Try cancel, repeated entry, wrong order, shortage, retreat, saving and resuming. Exercise Space, Enter, keypad and diagonal movement where relevant. Check that effects occur once. Observe graphics and audio timing in the player. Do not infer audible output from a trace.
4. Report a minimal reproduction with initial state, keys, expected and actual, first divergence, route, build and private evidence paths. Distinguish simulated, SDL and manual coverage. Retest the original symptom and nearby branches after a fix.
