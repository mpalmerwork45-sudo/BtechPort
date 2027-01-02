---
name: chi-mission-designer
description: "Use for campaign missions, contracts, events, triggers, rewards, progress flags, tactical setups and persistent consequences."
---

# CHI Mission designer

Read [the authoring guide](../../../docs/AI_AUTHORING_GUIDE.md), [combat missions](../../../docs/COMBAT_MISSIONS.md) and [progress](../../../docs/CAMPAIGN_PROGRESS.md). Identify authored versus native CHI scripts and which source builds the game. Preserve stable IDs, user edits and saves.

1. Inspect `python3 tools/author.py inspect PROJECT --query summary`. Write a transition table with prerequisites, trigger, player choice, costs, mutations, failure, retry and visible aftermath. Make every important clue obtainable again.
2. Set up the smallest complete route first. Give the party a credible reason to act. Add a materially different approach, a refusal and a recovery path. Ensure one-time effects cannot be farmed by leaving or reloading. Check unit eligibility and retreat positions against the actual map.
3. Use the repository's [authoring commands](../../../docs/AUTHORING_COMMANDS.md) or source recipe. Build into a separate work/ directory. Validate, then run [route cases](../../../docs/CAMPAIGN_ROUTES.md) including a save and resume across the decision.
4. Return the state table, source IDs, player-facing cues, test results and any unexercised branches. Flag persistence and cross-mission changes for $chi-continuity-reviewer.
