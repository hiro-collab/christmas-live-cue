"""Generate an original, premultiplied RGBA 64x64x30 snow texture array.

No source images, VJ project, or third-party assets are read.
Usage: python generate_snow_volume.py OUTPUT.rgba
"""
import math
import sys
from pathlib import Path

S, LAYERS = 64, 30
TAU = 2 * math.pi
# Independent sixfold drawings: (x, y, radius, rotation, glint phase)
FLAKES = ((29, 34, 14, .34, .12), (46, 20, 8.8, .07, .46),
          (14, 19, 6, .79, .78), (47, 45, 5.4, .54, .2), (21, 51, 3.7, .19, .61))


def shape(cx, cy, rad, rotation):
    def point(x, y, a):
        return (cx + rad * (x * math.cos(a) - y * math.sin(a)),
                cy + rad * (x * math.sin(a) + y * math.cos(a)))

    for arm in range(6):
        a = rotation + arm * TAU / 6
        yield point(.12, 0, a), point(1, 0, a), .044 * rad + .36
        yield point(.15, 0, a), point(.15, 0, a + TAU / 6), .045 * rad + .28
        for side in (-1, 1):
            for x, span, reach in ((.39, .22, .22), (.64, .16, .18), (.83, .09, .11)):
                if rad < 6 and x == .83:
                    continue
                yield point(x, 0, a), point(x + reach, side * span, a), .024 * rad + .46


def distance(x, y, a, b):
    dx, dy = b[0] - a[0], b[1] - a[1]
    t = min(1, max(0, ((x-a[0])*dx + (y-a[1])*dy)/(dx*dx + dy*dy)))
    return math.hypot(x - a[0] - t*dx, y - a[1] - t*dy)


def generate():
    masks = []
    for cx, cy, rad, angle, phase in FLAKES:
        strokes = tuple(shape(cx, cy, rad, angle))
        mask = []
        for y in range(S):
            for x in range(S):
                d = math.hypot(x+.5-cx, y+.5-cy)
                if d > rad + 4:
                    mask.append((0, 0))
                    continue
                edge = min(distance(x+.5, y+.5, a, b) - w*.5 for a,b,w in strokes)
                core = max(0, min(1, .76-edge))
                halo = math.exp(-max(0,edge)**2 / 3.0) * .19 + math.exp(-(d/2.4)**2) * .29
                mask.append((core, halo))
        masks.append(mask)
    data = bytearray()
    for i in range(LAYERS):
        t = i / LAYERS
        pulses = [max(0, math.cos(TAU*(t-phase)))**7 for _, _, _, _, phase in FLAKES]
        for j in range(S*S):
            alpha=red=green=blue=0
            for k, pulse in enumerate(pulses):
                core, halo = masks[k][j]
                amount = min(1, core*(.31+.68*pulse) + halo*(.28+.46*pulse))
                cool = (.05+.09*(1-pulse)) if k%2==0 else (.025+.045*(1-pulse))
                red += amount*(1-cool)
                green += amount*(1-cool*.38)
                blue += amount
                alpha += amount
            data.extend(round(255 * min(1, val)) for val in (red,green,blue,alpha))
    return data


if __name__ == "__main__":
    Path(sys.argv[1]).write_bytes(generate())
