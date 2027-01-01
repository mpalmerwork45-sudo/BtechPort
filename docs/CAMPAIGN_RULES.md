# Campaign rules in the Construction Kit

**Available in runtime 0.3.0.** Use **Project → Campaign rules**. Select
available combat rules, the starting rule set, whether the player can change
it, walking distance, combat speed and outtake frequency. Changes apply to
the draft immediately. **Check draft** uses the native loader. Use Undo or
Redo to review a change and Play to try it. **Inherit game defaults** removes
the overrides while keeping the available rules.

**Save compatibility.** Before changing a released game, retain the old
package for its players. Even an explicit setting equal to the inherited
value can change the package fingerprint. Existing projects acquire no new
manifest section on inspection. Saved player choices take precedence at load.
A rule lock applies throughout the campaign and hides the combat switch.

## Inspect a package or source project

From the checkout after building, run the following examples.

```sh
./build/btp-project capabilities
./build/btp-project profile examples/beacon-demo
python3 tools/author.py capabilities
python3 tools/author.py inspect examples/beacon-demo
python3 tools/game_editor.py examples/beacon-demo
```

The C command reads a package. The authoring command also supports modular
sources and reports the compiled draft under `data.gameplay`. The top-level
`revision` is the editor transaction token. The `digest` inside the gameplay
report identifies the compiled game for saves. They have different purposes.

The native report identifies the campaign and presentation, selected defaults,
native BLD and broker availability, number of authored shops and Lua scripts,
quest bridge, adventure version (`event_graph`, zero when absent), number of
worlds, save policy and content digest. Broker availability still depends on
normal in-game location and progression.

| Campaign | Authoring model |
| --- | --- |
| `imported-original` | Native game and BLD with private editable data, fixed legacy rules |
| `imported-updated` | Updated native game and BLD, optional rule selection |
| `chi-training` | Earlier native training project |
| `authored-chi` | New adventure that uses local CHI resources |
| `independent` | New adventure with independent presentation |

For a new CHI-style story, examine an `authored-chi` project such as
`examples/battletech-demo`. Give the new project a unique package ID.
Use an editable import when intentionally extending the original storyline.
See [native quest authoring](CHI_QUEST_AUTHORING.md) and
[modular sources](CAMPAIGN_SOURCES.md).

## Manifest contract

The optional top-level `gameplay` member of `project.json` is a versioned
object. Only its format marker is required. The example below uses an Updated
rules package with a Legacy opening and no player switch.

```json
{
  "gameplay": {
    "format": "btp-gameplay-v1",
    "combat_default": "legacy",
    "allow_combat_change": 0,
    "movement_steps": 2,
    "combat_speed": 2,
    "outtakes": 1
  }
}
```

| Field | Values | Inherited value |
| --- | --- | --- |
| `combat_default` | `legacy` or `enhanced` | Enhanced when supplied and enabled by the edition, otherwise Legacy |
| `allow_combat_change` | 0 locked, 1 switchable | 1 only when both rule sets are available |
| `movement_steps` | 1, 2 or 4 half-tile steps per movement input | 1 |
| `combat_speed` | 0 fastest, 1 faster, 2 normal, 3 slower, 4 slowest, 5 keypress | 2 |
| `outtakes` | 0 very frequently, 1 frequently, 2 infrequently | 0 |

Use integers for switches. Unknown properties, booleans, unsupported versions,
invalid ranges, or Enhanced selection or switching without a compatible rules
profile fail validation. Walking, speed and outtakes remain player preferences.
Changing the default settings does not change the roster or import edition.
The combat switch is unavailable during held encounters.

## Authoring automation

Supply the following operation inside a [revisioned request](AI_AUTHORING_GUIDE.md#edit-an-existing-project)
with scope `["manifest","content"]`. The operation supplies the format marker
automatically. Start with a dry run.

```json
{
  "op": "project.configure",
  "changes": {
    "rules_profile": "chi:updated-lrm-v1",
    "gameplay": {"movement_steps": 2, "combat_default": "enhanced", "allow_combat_change": 1}
  }
}
```

The authoring service patches only the supplied fields. Use
`{"op":"project.configure","changes":{"gameplay":"inherit"}}` to remove
overrides. To select `chi:legacy-v1` on an ordinary authored game, remove
conflicting overrides in the same operation or explicitly choose Legacy
and disable switching. Selecting Updated installs the shipped distance
scale and LRM ranges. Reapplying the same profile keeps hand-tuned ranges.
Imported projects retain their edition even after roster changes.

The shared validator checks complete combinations after staging the draft.
Older runtimes can continue to run unchanged packages. Check
`runtime.gameplay` before emitting this section or the new graph queries.
Retain a known-good package before adopting new features. The save migration
tool rejects gameplay-policy changes. The established BTS1, BTU1/BTU2 and
BTG1 boundaries, six slots per edition and bridge continuation format remain
in place. See [saved games](EDITOR_SAVE_GAMES.md).

## Shared conditions

A quest can use the crew's actual skills, current kit inventory and C-bill
balance. The [mission condition reference](MISSION_STATE.md#shared-party-checks)
shows event graph and Lua examples. A native BLD condition checks the same
party through [shared functions](../port/core/commands.c). Authoring code
can branch without copying party data into quest variables. These reads
consume no credits or supplies and draw no random numbers.

See the [M6 roadmap](M6_CAMPAIGN_ROADMAP.md) for extension boundaries.
