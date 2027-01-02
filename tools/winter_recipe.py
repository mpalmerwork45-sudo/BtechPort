"""Editable Winter Quarters. CHI data is resolved only at play time."""

from authored_recipe import CampaignRecipe, ROOT
from authoring_contract import integer, obj
from winter_maps import key, maps, INPUTS
from winter_story import story, NOTES
from winter_worlds import finish
from winter_payday_story import NOTES as PAYDAY_NOTES, ROSTER, SCENES, JENNER, PHOENIX, THUNDERBOLT
from winter_payday_routes import plan as payday_plan

DEFAULT = INPUTS / "recipe.json"
FORMAT = "btp-winter-quarters-recipe-v1"
FIELDS = dict(
    format={"const": FORMAT},
    package_id=dict(type="string", pattern=r"^[a-z][a-z0-9-]{0,30}$"),
    title=dict(type="string", minLength=1, maxLength=80),
    starting_credits=integer(0, 100000),
)
SCHEMA = obj(dict(FIELDS, terrain_seed=integer(0, 2147483647)), FIELDS)

CREDITS = """# Winter Quarters

Based on the owner's campaign draft 02. New scenes, illustrations and
playtests developed with AI assistance. The title, three panoramas, accident chit
and the interiors and portraits were painted with OpenAI imagegen and converted
to native size. See art-prompts.json
in examples/authoring/winter-quarters for the prompts and conversion.
The title recording, Steel at Dawn, was composed for this project with OpenAI
Sound. The package contains a 24 kHz mono transfer of the approved 56-second master.
The foundry card, snow country, postal stations and railway are original pixel art.

Original tractor, bridge and gate pixel drawings are built from winter_span.py. Salt terrain is drawn by winter_country.py.

The independent GPL-3.0-only engine builds on work acknowledged in the
BtechPort README, including UnBattletech. No original game source code
or DOS assets are included. Supply CHI DOS 1.03 locally.

The five unit definitions adapt the MegaMek mm-data contributors' numeric
records via the Updated roster. This data retains CC BY-NC-SA 4.0 terms.
See sources.json, SOURCE-README.md and LIBRARY-SOURCES.json.
"""


def prepare(content):
    # Strip Frontier's starter chassis and weapons from the editable roster.
    content["mechs"] = [m for m in content["mechs"] if m["id"] in ROSTER]
    for collection in ("weapons", "equipment", "presentations", "ammunition"):
        content[collection] = [item for item in content[collection]
                               if not item["id"].startswith("workshop:")]
    # Dry Creek prices used training stock on a local wage scale. The
    # factory-fitted machines still take several contracts to afford.
    retail = {JENNER: 1600, PHOENIX: 2600, THUNDERBOLT: 4600}
    for unit in content["mechs"]:
        if unit["id"] in retail:
            unit["price"] = retail[unit["id"]]


def several_paydays(params):
    from winter_payday_story import extend
    return extend(story(params))


RECIPE = CampaignRecipe(
    DEFAULT, SCHEMA, tuple(ROOT / "examples/authoring/units" / (name + ".json")
                          for name in ("shadow-hawk", "jenner", "phoenix-hawk", "thunderbolt", "marauder")),
    (), ("winter_maps.py", "winter_leden.py", "winter_snow_art.py", "winter_worlds.py", "town_layouts.py",
         "winter_country.py", "winter_pump_country.py", "winter_basins.py", "winter_span.py", "winter_story.py",
         "winter_routes.py", "winter_payday_routes.py", "winter_payday_story.py", "winter_payday_maps.py", "winter_recipe.py"),
    CREDITS, key, payday_plan, several_paydays, maps, dict(NOTES, **PAYDAY_NOTES), prepare,
    inputs=tuple(INPUTS / f for f in ("title.wav", "maker.png", "opening.png", "orbit.png", "flats.png",
                                     "licence.png", "form.png", "mara.png", "bryan.png",
                                     "pike.png", "teo.png", "art-prompts.json",
                                     *(name + ".png" for name in SCENES))),
    finish_document=finish, launcher_folder="winter-quarters-several-paydays-portable", map_options=("terrain_seed",),
)


def local_recipe(data):
    """Private launcher copy with CHI terrain. Portable recipes work without DOS reads."""
    from dataclasses import replace
    from winter_basins import local_joins

    def private_maps(art, **options):
        # Resolve only for a new build. Opening an existing campaign must
        # never regenerate terrain under the player's edits or saves.
        return maps(art, joins_source=local_joins(data), **options)

    return replace(RECIPE, maps=private_maps, launcher_folder="winter-quarters-several-paydays",
                   private_terrain=True,
                   credits=RECIPE.credits + "\nPrivate project. Jigsaw layouts use local CHI data. Share the portable recipe only.\n")


def describe():
    return dict(
        id="winter-quarters", format=FORMAT, schema=SCHEMA,
        example=str(DEFAULT.relative_to(ROOT)), brief=str((INPUTS / "BRIEF.md").relative_to(ROOT)),
        guide="docs/WINTER_QUARTERS_PLAY.md",
        components=["Two planetary surfaces", "Several paydays", "Limekiln practice and bouts",
                    "The freight yard and infirmary", "Leden postal survey", "Title and saved games"],
        dependency="Pillow for first build and CHI DOS 1.03 for checks and play.",
        commands=["recipe list", "recipe build --file RECIPE --output NEW_DIRECTORY [--check] [--play]"],
    )
