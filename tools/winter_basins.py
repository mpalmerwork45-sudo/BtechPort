"""Dry country brushes. Author new 16-pixel tiles, or resolve local CHI joins."""

from functools import lru_cache
from random import Random

# The upwind ridge is pale. Broken ochre strokes fall away to the southeast.
# Each stamp is small enough to avoid a continuous stripe across a tile row.
DUNE = (
    ".......ffff..",
    "....fffeeeef.",
    "..ffeeee6666f",
    ".feee66666...",
    "ee6666....6..",
    ".6...6.......",
)
CRACK = (
    "...........77",
    ".......77778.",
    "......78.....",
    ".....7.......",
    ".77778.......",
    "7....77......",
    ".......7.....",
    "........7....",
)


def dry_tile(mask, salt=False, variant=0, playa=False):
    """Overlap exposed edges at corners. Keep the centre free for detail."""
    rng = Random(4519 + variant + 31 * mask + 101 * salt)
    rows = []
    for y in range(16):
        line = []
        for x in range(16):
            edges = [
                (d, i)
                for i, d in enumerate((y, 15 - x, 15 - y, x))
                if not mask & 1 << i
            ]
            depth, side = min(edges, default=(16, 0))
            along = x if side in (0, 2) else y
            # Lobes of windblown soil meet turf at a common offset on a seam.
            edge = (2, 2, 3, 4, 3, 3, 2, 1, 1, 2, 3, 3, 4, 4, 3, 2)[along]
            if depth < edge:
                ink = (
                    ("e" if rng.randrange(7) else "6")
                    if playa
                    else ("2" if rng.randrange(7) else "a")
                )
            elif depth == edge:
                ink = ("7" if salt else "6") if rng.randrange(6) else "2"
            elif depth == edge + 1 and side in (1, 2):
                ink = rng.choice("778f" if salt else "666e")
            elif salt:
                ink = "7" if rng.randrange(23) == 0 else "f"
            else:
                ink = rng.choice("66f") if rng.randrange(22) == 0 else "e"
            line.append(ink)
        rows.append(line)
    if mask == 15 and variant:
        stamp = CRACK if salt else DUNE
        left, top = [(0, 0), (1, 3), (2, 8), (0, 1)][variant]
        for dy, strokes in enumerate(stamp):
            for dx, c in enumerate(strokes):
                if c != ".":
                    rows[top + dy][left + dx] = c
    return ["".join(line) for line in rows]


def sand_tiles(paint):
    bank = [
        paint(f"sand-{n}", f"Dune edge {n}", dry_tile(n), color=14) for n in range(16)
    ]
    return bank, [bank[15]] + [
        paint(f"slip-{n}", f"Windward dune {n}", dry_tile(15, variant=n), color=14)
        for n in range(1, 4)
    ]


def arid_regions(height, biome):
    """Below the western divide, runoff collects on two closed basin floors."""
    for y, row in enumerate(biome):
        for x, kind in enumerate(row):
            # A different profile on the two sides of the range. Keep the
            # existing coasts, open ocean and major uplands intact.
            if kind in ("sea", "ridge"):
                continue
            drift = height[(y * 2) % 128][(x * 2) % 128]
            west = (x - 46) ** 2 + 2 * (y - 43) ** 2
            east = 2 * (x - 89) ** 2 + (y - 83) ** 2
            if min(west, east) < 424 + 4 * drift:
                row[x] = "salt" if height[y][x] < -7 else "sand"
            # The salt road climbs between two horns of the local ridge.
            if (x - 64) ** 2 + 3 * (y - 52) ** 2 < 94 + drift:
                row[x] = "salt" if (x - 63) ** 2 + 3 * (y - 53) ** 2 < 23 else "sand"


def texture(rows, variants, variant):
    """Scatter small clusters on unbroken interior tiles. Avoid a wallpaper repeat."""
    rng = Random(117 + variant)
    for y, row in enumerate(rows):
        for x, tile in enumerate(row):
            if tile == variants[0] and not rng.randrange(5):
                row[x] = rng.choice(variants[1:])


def local_joins(data):
    """Cache only the checked owner's inputs in memory while making a private world."""
    from chi_import import read_source, plain_path
    from chi_spatial import extract, resolved_jigsaw
    from prepare_world import extract as world

    files = read_source(plain_path(data))
    spatial = extract(
        {"chi/" + name: raw for name, raw in files.items()}
        | {"chi/world-data.bin": world(files["BTECH.EXE"], files["MAP1.MTP"])[0]}
    )
    table = spatial["world"]
    ids = {tile: n for n, tile in enumerate(spatial["land"])}

    @lru_cache(maxsize=65)
    def offsets(mask, flip):
        # Mirror the neighbour mask *before* looking up the shape. The editor
        # then mirrors the cells and each edge graphic back into world space.
        if mask == 16:
            flip = 0
        else:
            if flip & 2:
                mask = table["flips"][mask]
            if flip & 1:
                mask = table["flips"][32 + mask]
        grid = resolved_jigsaw(
            spatial, table["joins"][mask], 16 if mask == 16 else 0, flip
        )
        return tuple(tuple(ids[tile] for tile in row) for row in grid)

    return offsets


def dry_piece(bank, inside, background, joins, variant, salt):
    """Make a wind-cut lobe with its full eight-cell mouth on joined sides."""
    edges = (
        (2, 2, 3, 4, 3, 3, 2, 2),
        (2, 1, 2, 2, 1, 2, 3, 2),
        (2, 3, 3, 2, 2, 1, 1, 2),
        (2, 1, 1, 2, 4, 4, 3, 2),
    )
    patch = set()
    for y in range(8):
        for x in range(8):
            depths = (y, 7 - x, 7 - y, x)
            # Always cover corners required by another open side.
            if any(d == 0 and joins & 1 << i for i, d in enumerate(depths)):
                patch.add((x, y))
                continue
            along = (x, y, 7 - x, 7 - y)
            if all(
                joins & 1 << i or d >= edges[(variant + i + int(salt)) % 4][along[i]]
                for i, d in enumerate(depths)
            ):
                patch.add((x, y))
    if not joins:
        patch.update(((3, 3), (4, 3), (4, 4)))
    rows = [row[:] for row in background]
    for x, y in patch:
        mask = 0
        for i, (nx, ny) in enumerate(((x, y - 1), (x + 1, y), (x, y + 1), (x - 1, y))):
            outside = nx not in range(8) or ny not in range(8)
            if (nx, ny) in patch or (outside and joins & 1 << i):
                mask |= 1 << i
        rows[y][x] = bank[mask]
    texture(rows, inside, joins * 7 + variant)
    return rows
