"""Original 16-colour drawings for the Dry Creek crossing and gate."""


def span(paint):
    """Draw in plan and project the exposed faces towards the lower right."""
    # The traffic surface occupies three editable tiles. Reserve the last
    # seven columns for the eastern beam, including its dark lower edge.
    pixels = []
    for y in range(112):
        end = min(y, 111-y)
        plank, groove = divmod(y, 5)
        line = ['86660'[groove]] * 48
        if groove in (1, 2):
            x = 5 + (plank*13 + (plank//3)*3) % 29
            line[x:x+3] = '868' if groove == 1 else '660'
        for x in (6, 35):
            if groove == 2:
                line[x] = '0'
        for x in (10, 26):
            line[x:x+6] = '078870' if y % 16 else '080800'
            if y % 16 in (1, 14):
                line[x+2] = '7'

        # Steel coping above the timber and a repeating diagonal brace
        # below it. Stop the girder at the projected corner of each bank.
        line[:4] = '0f70'
        line[37:41] = '0f70'
        for depth in range(7):
            row = y-depth-1
            line[41+depth] = ('07800000'[row % 8] if depth < 6 else '0')
            if row < 7 or row > 96:
                line[41+depth] = '2'

        # Flare the off-centre CHI road into the bridge. The south end
        # has a raised threshold with two ramps for the steel runners.
        if end < 10:
            left, right = max(0,24-3*end), min(48,32+2*end)
            line = list('2'*left + '07' + '8'*(right-left-4) + '07' + '2'*(48-right))
            if end >= 8:
                line[4:38] = ('7' if end == 8 else '0') * 34
        if 96 <= y < 103:
            d = y-96
            line[:d] = '2'*d
            line[d:41+d] = '0' + '18f7880'[d]*39 + '0'
            for x in (10,26):
                line[x:x+6] = '078880'
        pixels.append(line)

    # The same posts cast down-right on both banks. Mirroring their light
    # or drawing only a square cap makes the south pair look detached.
    post = ('000000002222', '0ffffff70222', '07eeee770022', '077ee7770802',
            '077777770080', '000000000080', '088888880080', '208777778080',
            '220877777880', '222088888880', '222200000000')
    for y in (4, 94):
        for x in (0, 33):
            for dy, line in enumerate(post):
                for dx, ink in enumerate(line):
                    if ink != '2':
                        pixels[y+dy][x+dx] = ink
    # The joint rises in the middle, on the same tile as the decision.
    for x in range(4,37):
        lift = int(19 <= x < 31)
        for dy, ink in enumerate(('0', 'f', None, None, None, '8', '0')):
            pixels[36+dy-lift][x] = ink or ('e' if (x+dy)%8 < 4 else '0')

    cells = []
    for y in range(7):
        row = []
        for x in range(3):
            lines = [''.join(line[x*16:x*16+16]) for line in pixels[y*16:y*16+16]]
            part = {0:'North bearing', 2:'Loose joint', 6:'South bearing'}.get(y, 'Timber span')
            name = {(1,1):'deck', (1,2):'lip'}.get((x,y), f'span-{x}-{y}')
            row.append(paint(name, f'{part} {x+1}/{y+1}', lines))
        cells.append(row)
    return cells


def gate_post(paint, west):
    """A lamp on a square coping above the gate wall's two exposed faces."""
    rows = [
        '2200000000022222', '2207777777802222', '2207ffff77880222',
        '2207eeee77888022', '2207666677888802', '2207777777808800',
        '2200000000040880', '2220ccccccc44080', '2222000000004400',
        '2222204444440440', '22222204ee444040', '2222222046644400',
        '2222222204444440', '2222222220000000', '2222222222222222',
        '2222222222222222',
    ]
    # Join the perimeter on the outside of the pier. The crest of the
    # connecting wall lies behind the pier on its eastern side.
    if west:
        for i, strip in enumerate(('44','44','cc0','0000','4404c','44404c',
                                   '444404c','4444404c','44444404c','044444404c','2044444404c'), 5):
            rows[i] = strip + rows[i][len(strip):]
    else:
        for i, edge in enumerate((11, 12, 13, 14, 15), 5):
            rows[i] = rows[i][:edge] + ('44c04'[i-5] * (16-edge))
    side = 'west' if west else 'east'
    return paint('gate-'+side, 'Gate pier '+side, rows, 'wall', 9)


def tractor(paint):
    """Two cab angles, with the bonnet leading and the light fixed at NW."""
    # The tyres and tow hitch change ends, but the roof stays brighter than
    # the cab side. Keep a strip of the yard tracks running under the wheels.
    west = [
        '2222222222222222', '2222222000000222', '2222220ffffee022',
        '2266020eeeeee006', '6626020000000680', '2222020bb0390680',
        '2200000b30310680', '20feeee000000660', '20eeeeee66000000',
        '2060006600087800', '200878000e087800', '6080780860088800',
        '2008880000000002', '2200000288888822', '2222888222222222',
        '2222222222222222',
    ]
    east = [
        '2222222222222222', '2000000222222222', '20ffffee02222222',
        '20eeeeee02006662', '2000000060202226', '20bb039060802222',
        '20b3031060000002', '20000000eeeeef02', '20000066eeeeee02',
        '0087800666000602', '0087800e00878002', '0088800608078066',
        '2000000000888002', '2228888880000022', '2222222222888222',
        '2222222222222222',
    ]
    return (paint("tug", "Yard tractor west", west, color=14),
            paint("tug-east", "Yard tractor east", east, color=14))
