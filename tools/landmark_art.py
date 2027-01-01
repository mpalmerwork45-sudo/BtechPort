"""Editable indexed landmark drawings shared by the terrain trial and new games."""

from art_editing import DEFAULT_COLORS, new_image


def draw_art(art, name, rows, block=16, prefix="trial"):
    """Pack small original indexed drawings into editable tile cells."""
    result = []
    for y in range(0, len(rows), block):
        strip = []
        for x in range(0, len(rows[0]), block):
            im = new_image(
                prefix,
                art["images"],
                name,
                "tile" if block == 16 else "icon",
                block,
                block,
            )
            im["frames"][0] = [
                "".join(
                    DEFAULT_COLORS[int(c, 16)] + "ff" if c != "." else "00000000"
                    for c in row[x : x + block]
                )
                for row in rows[y : y + block]
            ]
            art["images"].append(im)
            strip.append(im["id"])
        result.append(strip)
    return result


TANK = [
    "2222200000022222",
    "22200ffff7700222",
    "220ffffff7778022",
    "20ff777777778802",
    "2077777777888802",
    "2077888888880002",
    "20f7000000001802",
    "20f7777788811802",
    "20f4cccc44444002",
    "20f4444444411802",
    "20f7777788811802",
    "20f7777788811802",
    "2207777788811002",
    "2220088881100002",
    "2222200000000022",
    "2222222000000222",
]

DISH = [
    "2222222222222222",
    "2200222222202222",
    "220f0222220e0222",
    "220ff02220e02222",
    "220ff7020e022222",
    "220ff770e0222222",
    "2220ff7700222222",
    "2220bf7770222222",
    "22220bb777022222",
    "2222200b77802222",
    "2222228000000222",
    "2222207802222222",
    "2222078780222222",
    "2220888888022222",
    "2200000000000222",
    "2222222200000022",
]
