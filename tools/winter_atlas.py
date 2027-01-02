"""Compare seeded Antias relief and editable campaign terrain without DOS assets."""

import argparse
import json
from pathlib import Path
from random import SystemRandom
from types import SimpleNamespace

from PIL import Image, ImageDraw, ImageFont

from art_editing import DEFAULT_COLORS
from winter_country import regions
from winter_maps import ORIGIN, key, maps
from winter_recipe import DEFAULT
from world_review import Surface


def candidate(seed, folder):
    folder.mkdir()
    recipe = json.loads(DEFAULT.read_text(encoding="utf-8"))
    recipe.update(terrain_seed=seed, package_id=f"antias-{seed}",
                  title=f"Winter Quarters - Antias {seed}")
    (folder / "recipe.json").write_text(json.dumps(recipe, indent=2) + "\n", encoding="utf-8")

    # Keep the same relief scale for each seed. The coastline is at grey 71.
    height, _ = regions(seed)
    relief = bytes(max(0, min(255, 128 + z * 3)) for row in height for z in row)
    grey = Image.frombytes("L", (128, 128), relief)
    grey.save(folder / "height.png")

    # Compose the actual pieces and city. A biome tint alone can hide joins.
    adventure = maps({"images": []}, terrain_seed=seed)
    planet = Surface(SimpleNamespace(adventure=adventure), key("antias"))
    colors = {t["id"]: bytes.fromhex(DEFAULT_COLORS[t["mini_color"]])
              for t in adventure["tiles"]}
    data = b"".join(colors[t] for y in range(1024) for t in planet.row(y))
    terrain = Image.frombytes("RGB", (1024, 1024), data)
    terrain.save(folder / "terrain.png")
    return terrain, grey, len(adventure["jigsaws"])


def atlas(seeds, output):
    if not 1 <= len(seeds) <= 8 or len(set(seeds)) != len(seeds):
        raise ValueError("Choose one to eight distinct seeds")
    if any(not 0 <= seed < 2**31 for seed in seeds):
        raise ValueError("Seeds must be between 0 and 2147483647")
    output.mkdir(parents=True, exist_ok=False)
    sheet = Image.new("RGB", (min(2, len(seeds)) * 528, 64 + 400 * ((len(seeds)+1)//2)), "#0c1728")
    draw = ImageDraw.Draw(sheet)
    try:
        font = ImageFont.truetype("DejaVuSansMono.ttf", 15)
    except OSError:
        font = ImageFont.load_default()

    def label(x, y, text, color="#e2edf6"):
        draw.text((x, y), text, fill=color, font=font)

    label(16, 16, "ANTIAS   /   RELIEF AND TERRAIN", "#ffc664")
    label(16, 39, "White square marks Dry Creek. Higher land is lighter.")
    for i, seed in enumerate(seeds):
        x, y = 16 + (i % 2) * 528, 80 + (i // 2) * 400
        terrain, grey, count = candidate(seed, output / str(seed))
        label(x, y, f"SEED  {seed}", "#ffc664")
        sheet.paste(terrain.resize((352, 352), Image.Resampling.NEAREST), (x, y+28))
        cx = x + (ORIGIN[0] + 24) * 352 // 1024
        cy = y + 28 + (ORIGIN[1] + 32) * 352 // 1024
        draw.rectangle((cx-10, cy-13, cx+10, cy+13), outline="white", width=2)
        sheet.paste(grey, (x+368, y+28))
        label(x+368, y+168, "128 x 128")
        label(x+368, y+190, f"{count} jigsaws")
    sheet.save(output / "atlas.png")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True, help="new directory")
    group = parser.add_mutually_exclusive_group()
    group.add_argument("--seeds", nargs="+", type=int, default=[3025, 810, 1969, 42])
    group.add_argument("--random", action="store_true", help="pick four fresh seeds")
    args = parser.parse_args()
    seeds = SystemRandom().sample(range(2**31), 4) if args.random else args.seeds
    try:
        atlas(seeds, args.output)
    except (ValueError, FileExistsError) as error:
        parser.error(str(error))
    print(args.output / "atlas.png")


if __name__ == "__main__":
    main()
