"""Generate a new premultiplied RGBA 64×64×30 snow array; Python stdlib only.

No input images. Raw layout: frame-major, each image ordered from bottom row
to top row, then left to right. Output works with WebGL2 TEXTURE_2D_ARRAY.
"""
import argparse
import hashlib
import math
from pathlib import Path

SIDE, DEPTH = 64, 30
TAU = 2 * math.pi
# Orchard of three separately articulated snow crystals: local x, y, visible
# radius, orientation. Paths are independently designed, not extracted.
FLAKES = (
    ((17.5, 31.5), (0.9, 3.4), (3.1, 14.4), .06, .13, .49, .78),
    ((32.2, 46.0), (2.8, 1.2), (2.5, 9.5), .40, .19, .28, .18),
    ((46.0, 21.0), (3.4, 2.7), (3.0, 14.8), .12, .24, .34, .22),
)
# Slightly cool neutral hues stay separable under colored light, without
# encoding a color-rainbow cycle into the motion.
HUES = ((.91, .97, 1), (.96, .98, 1), (.92, .98, 1))


def trajectory(which, layer):
    centre, span, radii, p, crest, skew, secondary = FLAKES[which]
    t = TAU * (layer / DEPTH)
    x = centre[0] + span[0] * (math.sin(t + TAU * p) + .16 * math.sin(2*t + .6))
    y = centre[1] + span[1] * (math.cos(t + TAU * (p + .18)) + .14 * math.sin(2*t + .2))
    wave = .5 + .5*math.cos(t - TAU*crest + skew*math.sin(t-.5))
    echo_phase = .80 + .035*which
    echo = .5 + .5*math.cos(t - TAU*echo_phase)
    bloom = min(1, .94*wave**1.55 + secondary*1.07*echo**3.35)
    radius = radii[0] + (radii[1]-radii[0]) * bloom
    roll = .15 + .31*which + .14*math.sin(t + TAU*p) + .045*math.cos(2*t + which)
    # Glints belong to each flake and move with it. No detached spark layer.
    highlight = (.5+.5*math.cos(t - TAU*(crest+.04)))**9
    glint = min(1, highlight + .84*secondary*echo**7)
    return x, y, radius, roll, glint


def segment(points, x0, y0, x1, y1, w, v, energy):
    # Local-space geometry; tapered radius from endpoint to endpoint.
    points.append((x0, y0, x1, y1, w, v, energy))


def skeleton(which):
    strokes = []
    for arm in range(6):
        a = arm * TAU/6
        c, s = math.cos(a), math.sin(a)

        def line(x0,y0,x1,y1,w,v,e):
            segment(strokes, x0*c-y0*s, x0*s+y0*c, x1*c-y1*s, x1*s+y1*c, w,v,e)

        line(0,0,1,0,.048,.023,.96)
        line(.20,0,.10,.173,.042,.042,.84)
        for side in (-1,1):
            for x, run, rise, width in (
                (.34,.23,.245,.041),(.53,.205,.19,.036),(.72,.148,.14,.032)
            ):
                line(x,0,x+run,side*rise,width,.018,.88)
            if which != 1:
                line(.49,side*.145,.61,side*.28,.025,.014,.70)
            if which == 2:
                line(.69,side*.097,.77,side*.205,.021,.012,.65)
    return strokes


SKELETONS = tuple(skeleton(i) for i in range(3))


def raster(which, layer):
    x, y, radius, roll, glint = trajectory(which, layer)
    c, s = math.cos(roll), math.sin(roll)
    pixels = [0.] * (SIDE*SIDE)
    for x0,y0,x1,y1,w,v,e in SKELETONS[which]:
        ax,ay=x+radius*(x0*c-y0*s), y+radius*(x0*s+y0*c)
        bx,by=x+radius*(x1*c-y1*s), y+radius*(x1*s+y1*c)
        dx,dy=bx-ax,by-ay
        inverse=1/(dx*dx+dy*dy)
        margin=2.5
        for yy in range(max(0,math.floor(min(ay,by)-margin)),min(SIDE,math.ceil(max(ay,by)+margin))):
            for xx in range(max(0,math.floor(min(ax,bx)-margin)),min(SIDE,math.ceil(max(ax,bx)+margin))):
                px,py=xx+.5-ax,yy+.5-ay
                u=min(1,max(0,(px*dx+py*dy)*inverse))
                distance=math.hypot(px-u*dx,py-u*dy)
                width=.28 + radius*(w+(v-w)*u)
                body=min(1,max(0,width+.54-distance))
                body=body*body*(3-2*body)
                halo=max(0,1-distance/(1.25+width))**2
                signal=min(.98,e*(.56+.33*glint)*body + (.07+.14*glint)*halo)
                index=yy*SIDE+xx
                pixels[index]=max(signal,pixels[index])
    return pixels


def build():
    frames=[]
    for layer in range(DEPTH):
        rgba=[0.]*(SIDE*SIDE*4)
        for which in range(3):
            tone=HUES[which]
            for i,a in enumerate(raster(which,layer)):
                if not a:
                    continue
                j=i*4
                keep=1-a
                for k in range(3):
                    rgba[j+k]=rgba[j+k]*keep+a*tone[k]
                rgba[j+3]=rgba[j+3]*keep+a
        frames.append(bytes(round(v*255) for v in rgba))
    return frames


if __name__ == '__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('output',type=Path,help='Destination .rgba file')
    args=p.parse_args()
    raw=b''.join(build())
    args.output.write_bytes(raw)
    print(f'{len(raw)} bytes, SHA256 {hashlib.sha256(raw).hexdigest()}')
