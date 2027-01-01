"""Rebuild a separate, editable chapter on Calder and Sleet."""

from authored_recipe import CampaignRecipe, ROOT
from authoring_contract import integer, obj
from cinder_maps import key, maps
from cinder_story import story, NOTES
from cinder_routes import plan

DEFAULT = ROOT / "examples/authoring/cinder-line/recipe.json"
FORMAT = "btp-cinder-line-recipe-v1"
FIELDS = dict(
    format={"const": FORMAT},
    package_id=dict(type="string", pattern=r"^[a-z][a-z0-9-]{0,30}$"),
    title=dict(type="string", minLength=1, maxLength=80),
    starting_credits=integer(200, 100000),
    survey_pay=integer(1300, 100000),
    escort_pay=integer(1500, 100000),
    hold_rounds=integer(4, 7),
)
SCHEMA = obj(FIELDS, FIELDS)
CREDITS = """# The Cinder Line

Original fan chapter developed with AI assistance as part of BtechPort,
continuing the work with Sol 6.1 and Astra. The engine builds on research
credited in the project README, including UnBattletech. It uses no original
game source. Supply your own CHI DOS 1.03 files for graphics, font and sound.

This chapter uses the project's Updated portraits, editable tank, dish and
diamond landmarks, and the Frontier template's Rook and Kite. The Jenner,
Phoenix Hawk and Trebuchet adapt numeric records by the MegaMek mm-data
contributors under CC BY-NC-SA 4.0. See LIBRARY-SOURCES.json, sources.json
and SOURCE-README.md. These records retain their own licence alongside the
GPL-3.0-only chapter and project artwork.
"""
RECIPE = CampaignRecipe(
    DEFAULT,
    SCHEMA,
    tuple(
        ROOT / "examples/authoring/units" / (name + ".json")
        for name in ("jenner", "phoenix-hawk", "trebuchet")
    ),
    ("training", "comstar", "lounge", "broker", "inventor"),
    ("cinder_maps.py", "cinder_story.py", "cinder_routes.py", "cinder_recipe.py"),
    CREDITS,
    key,
    plan,
    story,
    maps,
    NOTES,
)


def describe():
    return dict(
        id="cinder-line",
        format=FORMAT,
        schema=SCHEMA,
        example=str(DEFAULT.relative_to(ROOT)),
        brief="examples/authoring/cinder-line/BRIEF.md",
        guide="docs/CINDER_LINE.md",
        components=[
            "Two round trips between Calder and Sleet",
            "Civilian release or tactical withdrawal",
            "A crew hire and four exchanges",
        ],
        dependency="Runtime 0.7.0 and local CHI DOS 1.03 for checks and play.",
        commands=[
            "recipe list",
            "recipe build --file RECIPE --output NEW_DIRECTORY [--check] [--play]",
        ],
    )
