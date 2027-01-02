"""Shared terrain, road, building and indexed landmark brushes for CHI projects."""

from types import SimpleNamespace
from landmark_art import draw_art, DISH, TANK


def brushes(art, key, prefix, sign_name, sign):
    tiles = []

    def tile(name, graphic, kind, mini, sheet="chi:land"):
        tiles.append(
            dict(
                id=key(name),
                sheet=sheet,
                graphic=graphic,
                terrain=kind,
                mini_color=mini,
            )
        )
        return key(name)

    # N/E/S/W bank masks select the edge pieces on the local CHI sheet.
    water, stone, trees = [
        [tile(f"{name}-{i}", base + i, kind, color) for i in range(16)]
        for name, base, kind, color in (
            ("bank", 0, "water", 1),
            ("stone", 48, "rough", 8),
            ("wood", 32, "woods", 10),
        )
    ]
    grass = [tile(f"grass-{i}", 64 + i, "clear", 2) for i in range(4)]
    road = {i: tile(f"road-{i}", i, "clear", 7) for i in (69, 70, 72, 73, 75, 76, 77)}
    fence = tile("fence", 87, "wall", 11)
    doors = draw_art(art, sign_name, sign, 8, prefix)[0][0]
    tank, dish = [
        tile(
            name,
            draw_art(art, name, lines, prefix=prefix)[0][0],
            "wall",
            14,
            "package:art",
        )
        for name, lines in (("tank", TANK), ("dish", DISH))
    ]
    slate = (182, 179, 180, 181, 183, 184)
    silver = (121, 237, 238, 240, 239, 244)
    roof = {
        i: tile(f"roof-{i}", i, "wall", 3 if i in slate else 9) for i in slate + silver
    }
    ruin = {i: tile(f"burnt-{i}", i, "wall", 6, "chi:destroyed") for i in slate}

    def field(w, h, n=0):
        return [
            [grass[(x * x + 3 * y + x * y + y // 3 + n) % 4] for x in range(w)]
            for y in range(h)
        ]

    def grove(grid, bank, x, y, rx, ry):
        # The outline is evaluated across map and jigsaw edges before slicing.
        cells = {
            (i, j)
            for j in range(y - ry, y + ry + 1)
            for i in range(x - rx, x + rx + 1)
            if (i - x) ** 2 * ry**2 + (j - y) ** 2 * rx**2 <= rx**2 * ry**2
        }
        for i, j in cells:
            mask = sum(
                bit
                for bit, at in (
                    (1, (i, j - 1)),
                    (2, (i + 1, j)),
                    (4, (i, j + 1)),
                    (8, (i - 1, j)),
                )
                if at in cells
            )
            grid[j][i] = bank[mask]

    def shed(grid, x, y, w, h, parts=slate):
        mid, tr, right, br, bottom, bl = map(roof.get, parts)
        for row in range(h - 1):
            grid[y + row][x : x + w] = [mid] * (w - 1) + [right if row else tr]
        grid[y + h - 1][x : x + w] = [bl] + [bottom] * (w - 2) + [br]

    def horizontal(grid, y, left, right):
        grid[y][left : right + 1] = [road[70]] * (right - left + 1)

    def vertical(grid, x, top, bottom):
        for row in grid[top : bottom + 1]:
            row[x] = road[69]

    return SimpleNamespace(
        tiles=tiles,
        grass=grass,
        water=water,
        stone=stone,
        trees=trees,
        road=road,
        fence=fence,
        doors=doors,
        tank=tank,
        dish=dish,
        slate=slate,
        silver=silver,
        ruin=ruin,
        field=field,
        grove=grove,
        shed=shed,
        horizontal=horizontal,
        vertical=vertical,
    )
