"""Original eight-heading field-test counters, drawn on a 24-pixel grid."""
from math import cos, pi, sin

from PIL import Image, ImageDraw


def range_sprite(model):
    # Shoulder width, hull height, left/right barrel reach, body and light.
    shapes = {
        "bl-6-knt": (3, 9, 2, 5, "#704b45", "#d78e69"),
        "hgn-732": (4, 8, 3, 6, "#486254", "#a3ba80"),
        "kgc-000": (5, 6, 5, 5, "#935038", "#e39a61"),
        "nsr-9j": (4, 10, 5, 5, "#4b5d76", "#a0b4c4"),
    }
    width, height, left, right, body, light = shapes[model]
    frames = []
    for direction in range(8):
        angle = direction * pi / 4
        for stride in (0, 1, 0, -1):
            image = Image.new("RGBA", (24, 24))
            draw = ImageDraw.Draw(image)

            def point(x, forward, z):
                return (round(11.5 + x*cos(angle) + forward*sin(angle)),
                        round(17 + .62*(x*sin(angle) - forward*cos(angle)) - z))

            def block(x, forward, z, length, depth, rise, color, top):
                roof = [point(x+i, forward+j, z+rise) for i,j in
                        ((-length,-depth), (length,-depth), (length,depth), (-length,depth))]
                base = [point(x+i, forward+j, z) for i,j in
                        ((-length,-depth), (length,-depth), (length,depth), (-length,depth))]
                for i in sorted(range(4), key=lambda i: base[i][1]+base[(i+1)%4][1]):
                    j = (i+1)%4
                    draw.polygon([base[i], base[j], roof[j], roof[i]], fill=color, outline="#202535")
                draw.polygon(roof, fill=top, outline="#292b38")

            # Paint distant limbs first. Feet move in opposing half strides
            # around a common ground contact, even on diagonal headings.
            sides = sorted((-1, 1), key=lambda side: point(side*width,0,0)[1])
            for side in sides:
                pace = stride*side*2
                x = side * (width-1)
                block(x, pace, 0, 1.8, 1.8, 1, "#373944", light)
                knee = 2 if model=="kgc-000" else 0
                draw.line([point(x,pace,1),point(x,knee+pace/2,3),point(side*2,0,5)],
                          fill="#272c38", width=3)
                draw.line([point(x,pace,1),point(x,knee+pace/2,3)], fill=body)
            block(0, 0, 4, width-1, 2, height-3, body, light)
            for side in sides:
                x = side*width
                reach = left if side<0 else right
                block(x, 0, height-4, 1.5, 1.8, 3, body, light)
                draw.line([point(x,0,height-3),point(x,reach,height-3)],
                          fill="#232733", width=3)
                draw.point(point(x,reach,height-3), fill="#c2a787")
            block(0, .7, height, 2 if model=="kgc-000" else 1.4, 1.4, 1.7, body, light)
            if direction in (2,3,4,5,6):
                draw.line([point(-1,2,height+1),point(1,2,height+1)],fill="#f1c968")
            raw = image.tobytes()
            frames.append([raw[i:i+96].hex() for i in range(0,len(raw),96)])
    return dict(id=f"trial:{model}-sprite", kind="sprite", name=f"{model.upper()} walking",
                width=24, height=24, frames=frames)
