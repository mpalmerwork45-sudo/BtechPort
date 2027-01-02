"""The intake circuit east of Dry Creek. Coordinates here are whole tiles from the yard."""

# Outbound pipe road, service loop and the spurs to the two doorways.
PIPE = ((19, 71), (118, 71))
LOOP = ((62, 71), (62, 87), (118, 87), (118, 71))
CLERK = (112, 68)
GAUGE = (68, 84)


def rail_tiles(paint):
    # A freight spur crosses both branches of the pipe road. Keep the rail
    # gauge continuous through the wood-planked crossing at walking scale.
    from PIL import Image, ImageDraw
    from winter_snow_art import pixels
    result=[]
    for crossing in (False,True):
        im=Image.new("P",(16,16),2)
        pen=ImageDraw.Draw(im)
        if crossing:
            pen.rectangle((0,8,15,15),fill=8)
            pen.line((0,8,15,8),fill=7)
            pen.line((0,14,15,14),fill=0)
        for y in (2,7,12):
            pen.rectangle((3,y,13,y+1),fill=6)
        for x in (5,11):
            pen.line((x,0,x,15),fill=7)
            pen.line((x+1,0,x+1,15),fill=0)
        result.append(paint("freight-level" if crossing else "freight-rail",
                            "Planked crossing" if crossing else "Yard railway",pixels(im),color=6))
    return result


def pipe_roads(brush, local, origin, freight):
    ox, oy = origin
    tracks = {(24, 70), (19, 70)}
    for line in (PIPE, LOOP, ((112, 71), CLERK), ((68, 87), GAUGE)):
        for (x, y), (u, v) in zip(line, line[1:]):
            for t in range(max(abs(u-x), abs(v-y))+1):
                tracks.add((x+((u>x)-(u<x))*t, y+((v>y)-(v<y))*t))
    # Grade the clearings before cutting the jigsaws. Settlement edges
    # and their approach roads then share one ground layer on every seed.
    for sx, sy, width, height in ((104,64,24,24),(56,80,24,16)):
        for y, row in enumerate(brush.field(width,height,sx)):
            for x, tile in enumerate(row):
                local[ox+sx+x,oy+sy+y] = tile
    # Keep a traversable shoulder for a full-size chassis on every bend.
    for x, y in tracks:
        if x < 25:
            continue
        for dx, dy in ((1, 0), (-1, 0), (0, -1), (0, 1)):
            local[ox+x+dx, oy+y+dy] = brush.grass[(x+y+dx+dy)%4]
    masks = {1: 69, 4: 69, 5: 69, 2: 70, 8: 70, 10: 70, 3: 77, 6: 72, 9: 75,
             12: 73, 7: 78, 11: 76, 14: 71}
    for x, y in tracks:
        if y == 70 and x in (19, 24):
            continue
        joins = sum(1 << i for i, (dx, dy) in enumerate(((0,-1),(1,0),(0,1),(-1,0)))
                    if (x+dx, y+dy) in tracks)
        local[ox+x, oy+y] = brush.road[masks[joins]]
    # Between two service sidings, west of the pressure vessels. The spur
    # stays on the shelf clear of wooded and river banks even on another seed.
    for y in range(64,95):
        local[ox+90,oy+y]=freight[int(y in (71,87))]
    local[ox+89,oy+64]=local[ox+89,oy+94]=brush.tank
    # Pairs of pressure tanks mark distance along the main line.
    for x, y in ((37,68),(38,68),(50,68),(51,68),(84,68),(85,68)):
        local[ox+x, oy+y] = brush.tank
    families = {tile: bank for bank in (brush.stone,brush.water,brush.trees) for tile in bank}
    for (x,y), tile in list(local.items()):
        if y < oy+67 or x < ox+17 or tile not in families:
            continue
        bank = families[tile]
        mask = sum(1<<i for i,(dx,dy) in enumerate(((0,-1),(1,0),(0,1),(-1,0)))
                   if local.get((x+dx,y+dy)) in bank)
        local[x,y] = bank[mask]


def settlements(brush, key, origin, pieces, layout, lamp, valve):
    catalogue = {piece["id"]: piece["rows"] for piece in pieces}
    def site(name, title, x, y, width, height, door, label, event):
        # Inherit the actual jigsaw underneath. Only the works and their
        # immediate banks replace it, so the terrain continues past the town.
        ox, oy = origin[0]+x, origin[1]+y
        grid = [[catalogue[layout[v//8][u//8]][v%8][u%8] for u in range(ox, ox+width)]
                for v in range(oy, oy+height)]
        px, py = door[0]-x, door[1]-y
        room = dict(id=key(name+"-door"), name=label, at=[2*px,2*py], event=key(event), icon=lamp)
        return dict(id=key(name), name=title, origin=[ox,oy], rows=grid, entrances=[room], overlays=[])

    works = site("pipe-end", "Pipe End", 104, 64, 24, 24, CLERK, "water office", "water-desk")
    grid = works["rows"]
    brush.shed(grid, 5, 1, 6, 3)
    brush.shed(grid, 15, 3, 4, 3)
    brush.grove(grid, brush.water, 4, 14, 4, 2)
    brush.grove(grid, brush.trees, 5, 18, 3, 1)
    grid[4][4] = grid[5][4] = brush.tank
    grid[2][11] = brush.dish
    grid[6][19] = brush.tank
    grid[22][13] = valve
    gauge = site("chain-nine", "Chain Nine", 56, 80, 24, 16, GAUGE, "gauge house", "read-gauge")
    grid = gauge["rows"]
    brush.grove(grid, brush.water, 16, 11, 4, 2)
    brush.shed(grid, 10, 1, 4, 3)
    grid[2][14] = brush.dish
    grid[4][15] = brush.tank
    return [works, gauge]
