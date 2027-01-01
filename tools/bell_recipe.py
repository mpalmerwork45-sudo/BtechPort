"""Build The Bell Run entirely from shipped authoring inputs. No DOS reads."""

import copy
from authoring_contract import integer, obj
from authored_recipe import CampaignRecipe, ROOT
from bell_maps import key, maps
from bell_story import story, NOTES
from bell_routes import plan

DEFAULT = ROOT / "examples/authoring/bell-run/recipe.json"
FORMAT = "btp-bell-run-recipe-v1"
FIELDS = dict(
    format={"const": FORMAT},
    package_id=dict(type="string", pattern=r"^[a-z][a-z0-9-]{0,30}$"),
    title=dict(type="string", minLength=1, maxLength=80),
    starting_credits=integer(100, 100000),
    delivery_pay=integer(1000, 100000),
    repair_cost=integer(1, 400),
    hold_rounds=integer(5, 9),
)
SCHEMA = obj(FIELDS, FIELDS)
SLOTS = ("training", "comstar", "hospital", "inventor")
UNITS = tuple(
    ROOT / "examples/authoring/units" / f"{name}.json"
    for name in ("jenner", "phoenix-hawk")
)


def describe():
    return dict(
        id="bell-run",
        format=FORMAT,
        schema=SCHEMA,
        example=str(DEFAULT.relative_to(ROOT)),
        brief="examples/authoring/bell-run/BRIEF.md",
        components=[
            "Bellwater and Eastport on Vesper",
            "Morrow Quay and Number Nine",
            "Repeatable defence of the east wall",
        ],
        boundary="The recipe tunes the account and watch length. All maps, dialogue, units and objectives are editable in source.",
        dependency="chi-original-dos-1.03 for checks and play. Original files supplied separately.",
        commands=[
            "recipe list",
            "recipe build --file RECIPE --output NEW_DIRECTORY [--check] [--play]",
        ],
    )


CREDITS = """# The Bell Run

Original fan campaign created with AI assistance, continuing the project's work
with Sol 6.1 and Astra. The independent engine builds on the reverse engineering
credited in the BtechPort README, especially UnBattletech. It uses no original
game source code. Supply CHI DOS 1.03 separately for the graphics, font and sound.

The dispatcher, operator, clinician and engineer use the project's Updated
building portraits. Tank and dish drawings come from the project's terrain
trial. The Frontier editor template supplies the Rook and basis of the Cutter.
These are fictional units for the scenario.

The Jenner and Phoenix Hawk adapt the MegaMek mm-data contributors' numeric
records under CC BY-NC-SA 4.0. See SOURCE-README.md and sources.json for the
wider source roster and LIBRARY-SOURCES.json for the imported records. Their
licence is separate from the GPL-3.0-only scenario and project artwork.
"""


def prepare(content):
    # A light harassment unit. Let the defenders take attrition over several
    # rounds even though the scouts have a low chance of disabling a Hawk.
    cutter = copy.deepcopy(
        next(m for m in content["mechs"] if m["id"] == "workshop:rook")
    )
    cutter.update(
        id=key("cutter"),
        name="Cutter picket",
        label="Cutter",
        presentation="workshop:reverse-leg",
    )
    cutter["loadout"] = [
        dict(weapon="workshop:cool-beam", location=arm, ammunition=0)
        for arm in ("left_arm", "right_arm")
    ]
    cutter["armor"] = dict.fromkeys(cutter["armor"], 4)
    cutter["structure"] = dict.fromkeys(cutter["structure"], 4)
    content["mechs"].append(cutter)


RECIPE = CampaignRecipe(
    DEFAULT,
    SCHEMA,
    UNITS,
    SLOTS,
    ("bell_maps.py", "bell_story.py", "bell_routes.py", "bell_recipe.py"),
    CREDITS,
    key,
    plan,
    story,
    maps,
    NOTES,
    prepare,
)
compose, expand, build = RECIPE.compose, RECIPE.expand, RECIPE.build
launcher_project, verify = RECIPE.launcher_project, RECIPE.verify
