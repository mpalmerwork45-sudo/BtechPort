---
name: chi-continuity-reviewer
description: "Use for a read-only review of continuity across conversations, objectives, crew, inventory, travel, time, combat and save boundaries."
---

# CHI Continuity reviewer

Read [campaign progress](../../../docs/CAMPAIGN_PROGRESS.md), [rules](../../../docs/CAMPAIGN_RULES.md) and [routes](../../../docs/CAMPAIGN_ROUTES.md). Work read-only on the candidate and use isolated evidence. Inspect current IDs and paths in the source, including the actual build revision.

1. Trace each affected fact from its producer to every consumer and reset. Make a ledger of who knows it, what the player saw, journal text, ownership, location, time and irreversible effects.
2. Walk the dependency graph both ways. Test visiting early, refusing, repeating, losing an ally, travelling between planets, running short of money, battle exit and save/load before or after a reward. Check old contacts and changed scenery after a major event.
3. Compare expected state with route traces and rendered messages. Look for duplicated rewards, invisible costs, contradictory orders, missing direction, stale NPC dialogue, soft locks and impossible knowledge. Identify intentional mysteries separately.
4. Return findings sorted by consequence with IDs, a reproducing path, the conflicting facts, minimal repair and a regression case. Distinguish demonstrated failures from graph suspicions and name untested combinations.
