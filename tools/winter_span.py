"""Original 16-colour drawings for the Dry Creek crossing and gate."""


def span(paint):
    """Draw the whole span first, then slice it into editable 16-pixel cells."""
    # The local road runs off-centre. Flare it into two worn steel tracks,
    # leaving the same three clear tiles for the Hawk across the whole deck.
    pixels = []
    for y in range(112):
        end = min(y, 111-y)
        plank, groove = divmod(y, 5)
        timber = '86660'[groove]
        line = [timber] * 48
        if groove in (1, 2):
            # Offset knots and checks so they never repeat down a tile seam.
            x = 5 + (plank*13 + (plank//3)*3) % 34
            line[x:x+3] = '868' if groove == 1 else '660'
        for x in (7, 39):
            line[x] = '0' if groove == 2 else timber
        for x in (13, 29):
            line[x:x+6] = '078870' if y % 16 else '080800'
            if y % 16 in (1, 14):
                line[x+2] = '7'
        # West and east girders share a light direction. The eastern edge
        # drops into the shadow of the truss, even at the waterline.
        line[:5], line[-6:] = '0f780', '0f7800'
        if y % 16 in (2, 3, 4):
            line[:5], line[-6:] = '07780', '077800'
        if end < 11:
            # Splayed verge, then the bearing plate with paired post caps.
            left, right = max(0,24-3*end), min(48,32+2*end)
            line = list('2'*left + '07' + '8'*(right-left-4) + '07' + '2'*(48-right))
            if end in (9, 10):
                line[6:42] = ('7' if end == 9 else '0') * 36
        if 4 <= end < 15:
            cap = ('00000000', '07777770', '07ffff80', '07eeee80', '0700ee80',
                   '07e00080', '07eee080', '07888880', '00888800', '00000000', '00000000')
            # Anchor the posts into the ends of the beams at both banks.
            i = end-4 if y < 56 else 14-end
            line[:8] = cap[i]
            line[-8:] = cap[i]
        pixels.append(line)
    # A sprung expansion bar lies across the same row as the decision,
    # distinct from the continuous longitudinal runners and the handrails.
    for x in range(5,42):
        lift = int(21 <= x < 34)
        for dy, ink in enumerate(('0', 'f', None, None, None, '8', '0')):
            pixels[36+dy-lift][x] = ink or ('e' if (x+dy)%8 < 4 else '0')

    cells, seen = [], {}
    for y in range(7):
        row = []
        for x in range(3):
            lines = tuple(''.join(line[x*16:x*16+16]) for line in pixels[y*16:y*16+16])
            if lines not in seen:
                part = {0:'North bearing', 2:'Loose joint', 6:'South bearing'}.get(y, 'Timber span')
                name = {(1,1):'deck', (1,2):'lip'}.get((x,y), f'span-{x}-{y}')
                seen[lines] = paint(name, f'{part} {x+1}/{y+1}', lines)
            row.append(seen[lines])
        cells.append(row)
    return cells


def gate_post(paint, west):
    """Terminate the red perimeter in a solid pier and an amber lamp."""
    rows = [
        '2222200000002222', '2222077777770222', '22220ffffff80222',
        '222207eeee780222', '2222076666780222', '4444077777780222',
        '4444000000000222', 'cccc0cccccc40222', '0000044444440222',
        '4444040000440222', '4444040ee0440222', '4444040000440222',
        '4444044444440222', '4444000000000222', '0444088888880022',
        '2044000000000022',
    ]
    if not west:
        # The red wall slopes down to the right. Continue that slope from
        # the eastern pier without reversing the light on the cap.
        join = ('2222',)*5 + ('4444','4444','cccc','0000','4444','4444',
                              '4444','4444','4444','4444','4444')
        rows = ['222' + r[4:13] + tail for r, tail in zip(rows, join)]
    side = 'west' if west else 'east'
    return paint('gate-'+side, 'Gate pier '+side, rows, 'wall', 9)
