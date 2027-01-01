"""Lay both freight corridors continuously before cutting out the four towns."""

from campaign_terrain import brushes
from landmark_art import draw_art


def key(name):
    return "cinder:" + name


# The freight crane silhouette faces toward the platform. This is an editable
# package tile, composed in the same palette as the dish and pressure vessels.
CRANE = [
    "2222200002222222",
    "22220effe0002222",
    "2220e60e6e660022",
    "220effeeeeeee602",
    "20e6000600000002",
    "200220e602220222",
    "222220e602220222",
    "222220e602220222",
    "222220e602220222",
    "22220eee60200022",
    "2220e0bb060c4c02",
    "2220e09906044402",
    "220eeeeee6000002",
    "2007777778802222",
    "2070888080800222",
    "2200222000002222",
]

# Twelve by five pieces. Each road spans the sector boundary at x=512 or 768.
HOME = (464, 304)
AWAY = (720, 688)
TOWNS = (
    ("scales", "Weighhouse", "calder", 0),
    ("lift", "High Lift", "calder", 64),
    ("cut", "The Cut", "sleet", 0),
    ("salt", "Salt Pier", "sleet", 64),
)
# Each person has a definition and a real entrance, separate from the signs.
# This also lets the renderer remove a hired companion from their former post.
LOCALS = (
    (
        "scales",
        "fenn",
        "Fenn",
        4,
        17,
        "The diamond over the road marks the scales. Pell will pay you to find out why eleven men weigh less than a bag of flour.",
    ),
    (
        "scales",
        "jo",
        "Jo",
        14,
        22,
        "My father stamped that weighbridge himself. They never thought to check the little roll of paper inside it.",
    ),
    (
        "scales",
        "bruck",
        "Bruck",
        23,
        17,
        "A field gate draws power off the yard. See the lights behind the office? Nobody comes through there on a picket day.",
    ),
    (
        "scales",
        "lyra",
        "Lyra",
        24,
        26,
        "The parts shed is just west of me. You'll want a new coat of armour if you've been to the Cut.",
    ),
    (
        "lift",
        "west",
        "West",
        5,
        17,
        "Salt Pier is on Sleet. Turn west as soon as you land. If the road looks wrong, follow the red tanks.",
    ),
    (
        "lift",
        "ora",
        "Ora",
        14,
        22,
        "The packet master doesn't ask questions. Even let me take my bass aboard. Thought it was a rifle.",
    ),
    (
        "lift",
        "hess",
        "Hess",
        22,
        17,
        "You'll see an old Hawk through the fence. It flew here. How it gets home is the buyer's problem.",
    ),
    (
        "lift",
        "cedar",
        "Cedar",
        26,
        23,
        "The scales are west. Once you pass the grain towers, you're nearly there.",
    ),
    (
        "cut",
        "min",
        "Min",
        6,
        17,
        "They cut power to the bunkhouse. I can hear the men playing cards in there. Coins on a metal table.",
    ),
    (
        "cut",
        "otho",
        "Otho",
        16,
        23,
        "If we read the names aloud, their families can get a court order. If we don't, the guards will take a shot at you.",
    ),
    (
        "cut",
        "pip",
        "Pip",
        25,
        17,
        "We had a bet on who could spot a JumpShip first. Then we found out where the jump point is.",
    ),
    (
        "cut",
        "ren",
        "Ren",
        24,
        27,
        "Our scales put a dot beside a dead load. Eleven dots, all made with the same pen. Ask Sera at the silver roof.",
    ),
    (
        "salt",
        "lum",
        "Lum",
        6,
        17,
        "Home is across the water and up the lift. The diamond by that dish is the booking office.",
    ),
    (
        "salt",
        "nell",
        "Nell",
        14,
        24,
        "The hired guns have a short contract. Keep them looking at you until the crew are aboard, then break contact.",
    ),
    (
        "salt",
        "gin",
        "Gin",
        24,
        17,
        "There's a break in the road where the bank washed out. The detour goes south around the water then back north.",
    ),
    ("salt", "kit", "Kit Vale", 24, 26, ""),
)


def maps(art):
    b = brushes(
        art,
        key,
        "cinder",
        "Freight diamond",
        [
            "...00...",
            "..0ee0..",
            ".0effe0.",
            "0ef00fe0",
            "0ef00fe0",
            ".0effe0.",
            "..0ee0..",
            "...00...",
        ],
    )
    # Tile 71 is the east-west junction with a spur to the south.
    b.road[71] = key("road-71")
    b.tiles.append(
        dict(id=b.road[71], sheet="chi:land", graphic=71, terrain="clear", mini_color=7)
    )
    crane = key("crane")
    b.tiles.append(
        dict(
            id=crane,
            sheet="package:art",
            terrain="wall",
            mini_color=14,
            graphic=draw_art(art, "Gantry", CRANE, prefix="cinder")[0][0],
        )
    )
    scenes, regions, pieces, worlds = [], [], [], []

    def piece(name, grid):
        pid = key("block-" + str(len(pieces)))
        pieces.append(dict(id=pid, name=name, rows=grid))
        return pid

    # Keep a dry verge around outlying pieces so opposite banks always meet.
    empty = piece("Pasture", b.field(8, 8))
    wild = []
    for i, (name, kind) in enumerate(
        (("Spruce", b.trees), ("Meltwater", b.water), ("Tailings", b.stone))
    ):
        group = []
        for n, (x, y, rx, ry) in enumerate(
            ((3, 3, 2, 2), (4, 4, 2, 1), (4, 3, 1, 2), (3, 4, 2, 2))
        ):
            tile = b.field(8, 8, n + i)
            b.grove(tile, kind, x, y, rx, ry)
            group.append(piece(f"{name} {n + 1}", tile))
        wild.append(group)

    def cut(grid, x, y, w, h):
        return [row[x : x + w] for row in grid[y : y + h]]

    def town(grid, info, origin, signs):
        name, title, _, dx = info
        entries = [
            dict(
                id=key(door),
                name=label,
                at=[2 * x, 2 * y],
                event=key(event),
                icon=b.doors,
            )
            for door, label, x, y, event in signs
        ]
        for place, person, label, x, y, _ in LOCALS:
            if place == name:
                entries.append(
                    dict(
                        id=key("meet-" + person),
                        name=label,
                        at=[2 * x, 2 * y],
                        event=key("talk-" + person),
                        person=key(person),
                    )
                )
        scenes.append(
            dict(
                id=key(name),
                name=title,
                origin=[origin[0] + dx, origin[1]],
                rows=cut(grid, dx, 0, 32, 40),
                overlays=[],
                entrances=entries,
            )
        )
        regions.append(
            dict(
                id=key(name + "-limits"),
                name=title,
                kind="settlement",
                map=key(name),
                rect=[0, 0, 32, 40],
                repeat="always",
            )
        )

    for away, (planet, origin) in enumerate((("Calder", HOME), ("Sleet", AWAY))):
        grid = b.field(96, 40, away)
        palette = (
            [empty] * 6
            + wild[0] * (1 if away else 4)
            + wild[1] * (3 if away else 1)
            + wild[2] * (4 if away else 1)
        )
        landscape = [
            [
                palette[
                    ((x + 3) * (y + 9) * 17 + (x * x + y * y) % 239 + x * 11 + away)
                    % len(palette)
                ]
                for x in range(128)
            ]
            for y in range(128)
        ]
        towns = TOWNS[away * 2 : away * 2 + 2]
        worlds.append(
            dict(
                id=key(planet.lower()),
                name=planet,
                cities=[key(t[0]) for t in towns],
                pieces=landscape,
                patches=[],
            )
        )
        for bank, x, y, rx, ry in [
            (b.stone, 7, 4, 5, 2),
            (b.trees, 25, 6, 5, 4),
            (b.stone, 19, 32, 4, 3),
            (b.water, 4, 32, 3, 5),
            (b.trees, 34, 8, 5, 5),
            (b.water, 36, 28, 6, 4),
            (b.trees, 60, 31, 5, 4),
            (b.stone, 69, 7, 4, 3),
            (b.water, 83, 6, 6, 3),
            (b.trees, 88, 34, 6, 3),
            (b.stone, 71, 31, 4, 3),
            (b.trees, 92, 12, 2, 4),
        ]:
            b.grove(grid, bank, x, y, rx, ry)
        b.horizontal(grid, 20, 2, 92)
        # The two stations share the same platform position. The port on Sleet
        # faces a broad lake. Its southern detour crosses the jigsaw seam twice.
        if away:
            b.grove(grid, b.water, 48, 16, 9, 7)
            b.horizontal(grid, 26, 38, 58)
            for x in (38, 58):
                b.vertical(grid, x, 20, 26)
            grid[20][38], grid[20][58] = b.road[73], b.road[72]
            grid[26][38], grid[26][58] = b.road[77], b.road[75]
            grid[24][46] = grid[24][50] = b.tank
            b.grove(grid, b.stone, 47, 34, 6, 3)
            b.grove(grid, b.stone, 64, 13, 3, 4)
            b.grove(grid, b.stone, 31, 24, 2, 2)
        else:
            for x in (35, 40, 45, 50, 55, 60):
                b.grove(grid, b.trees, x, 12 + (x % 3), 2, 3)
            b.grove(grid, b.stone, 46, 29, 3, 5)
            b.grove(grid, b.trees, 62, 22, 3, 1)
            for x in (42, 44, 46, 52, 54, 56):
                grid[17][x] = grid[16][x] = b.tank
            for y in range(5, 35):
                if not 18 <= y <= 22:
                    grid[y][29] = b.fence
            b.vertical(grid, 18, 6, 19)
            grid[20][18] = b.road[76]
            grid[13][16:21] = [b.fence] * 5
            grid[8][16] = grid[8][20] = b.tank
            b.shed(grid, 3, 23, 5, 4)
            b.shed(grid, 20, 22, 5, 4, b.silver)
            b.shed(grid, 9, 8, 5, 3)
        # Keep a three-tile clear apron for mounted arrivals and larger parties.
        b.shed(grid, 7, 12, 6, 4, b.silver)
        grid[14][6] = b.dish
        b.shed(grid, 71, 12, 6, 4, b.silver)
        grid[14][77] = b.dish
        b.shed(grid, 82, 10, 5, 5)
        b.shed(grid, 81, 23, 5, 4, b.silver)
        b.shed(grid, 67, 23, 5, 3)
        if away:
            b.shed(grid, 10, 25, 5, 3)
            b.shed(grid, 19, 12, 5, 3)
            # Keep the empty yard visible from the bunkhouse when the last
            # truck moves. Salt Pier overlooks the water on the other shore.
            grid[16][12:15] = [b.tank] * 3
            b.grove(grid, b.stone, 5, 14, 2, 2)
            grid[14][6] = b.dish
            grid[17][7] = crane
            b.grove(grid, b.water, 75, 28, 3, 4)
            grid[23][70] = grid[23][75] = crane
            grid[16][78] = grid[16][79] = b.dish
            for x in (68, 69, 72):
                grid[17][x] = b.fence
            b.vertical(grid, 80, 20, 27)
            grid[20][80] = b.road[71]
            left = [
                ("bunk", "Bunkhouse", 10, 18, "foreman"),
                ("cut-yard", "Pit exchange", 12, 29, "pit"),
            ]
            right = [
                ("pier", "Calder packet", 10, 18, "inbound"),
                ("salt-yard", "Salt exchange", 20, 28, "salt-shop"),
            ]
        else:
            # One row of field emitters leads the eye to the scales. Avoid
            # blocking the contacts at either side of the station diamond.
            grid[16][8] = grid[16][11] = b.fence
            grid[17][67] = grid[17][71] = crane
            grid[16][77] = grid[16][78] = b.tank
            grid[24][76] = grid[24][77] = b.tank
            b.grove(grid, b.trees, 66, 15, 2, 2)
            left = [
                ("desk", "Weighhouse", 10, 18, "desk-entry"),
                ("garage", "Rivet and plate", 22, 27, "garage"),
                ("yard", "Scrap exchange", 5, 28, "scrap"),
            ]
            right = [
                ("dock", "Sleet packet", 10, 18, "outbound"),
                ("lift-yard", "Lift exchange", 20, 28, "lift-shop"),
            ]
        town(grid, towns[0], origin, left)
        town(grid, towns[1], origin, right)
        regions.append(
            dict(
                id=key(planet.lower() + "-road"),
                name="Spillway" if away else "Grain towers",
                kind="road",
                world=key(planet.lower()),
                rect=[origin[0] + 32, origin[1] + 17, 32, 13],
                repeat="always",
            )
        )
        # The four middle columns hold only the country road. Town locations
        # have a clear backing so relocating a district leaves no duplicate art.
        for y in range(0, 40, 8):
            for x in range(0, 96, 8):
                landscape[(origin[1] + y) // 8][(origin[0] + x) // 8] = (
                    piece(f"{planet} {x // 8},{y // 8}", cut(grid, x, y, 8, 8))
                    if 32 <= x < 64
                    else empty
                )

    links = [
        dict(
            id=key(name),
            name=title,
            map=key(dest),
            at=[20, 40],
            minutes=4320,
            **{"from": key(source)},
        )
        for name, title, source, dest in (
            ("out", "Sleet packet", "calder", "salt"),
            ("back", "Calder packet", "sleet", "lift"),
        )
    ]
    changes = [
        dict(
            id=key("gate"),
            name="North crossing",
            map=key("scales"),
            rect=[17, 13, 3, 1],
            tile=b.road[69],
        ),
        dict(
            id=key("loads"),
            name="Crew freight",
            map=key("scales"),
            rect=[14, 15, 3, 1],
            tile=b.tank,
        ),
        dict(
            id=key("truck"),
            name="Empty ore yard",
            map=key("cut"),
            rect=[12, 16, 3, 1],
            tile=key("grass-1"),
        ),
    ]
    return dict(
        maps=scenes,
        regions=regions,
        jigsaws=pieces,
        tiles=b.tiles,
        worlds=worlds,
        terrain_changes=changes,
        travel_links=links,
    )
