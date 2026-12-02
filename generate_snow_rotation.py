"""Generate a new premultiplied RGBA 128×128×60 snow array; Python stdlib only.

Independent sixfold vector artwork; no input images. The key poses are
hand-set from measured centres, visible spans and angles of the original.
Two render samples per original frame keep fast rotations crisp. Raw layout: frame-major, each image ordered from bottom row
to top row, then left to right. Output works with WebGL2 TEXTURE_2D_ARRAY.
"""
import argparse
import hashlib
import math
from pathlib import Path

SIDE, DEPTH = 128, 60
REFERENCE_DEPTH = 30
SCALE = SIDE/64
TAU = 2 * math.pi
# Key poses: (centre x, centre y, approximate visible diameter). The right
# track leads; the left has two separate swells, one on each side of the loop.
# Poses 9 and 23 use estimates because shapes touch or fade below threshold.
KEYS = (
 ((15.3,32.3,7),(15.3,31.4,6),(15.2,29.9,5),(15.7,28.6,7.5),(15.3,28.6,11),(15.3,27.9,15.5),(15.4,27.5,20),(15.3,27.5,25.5),(15.3,27.9,31),(15.3,27.8,34),
  (15.1,32,11),(14.9,30.7,14.5),(14.9,29.4,19.5),(15.1,28.6,25.5),(15,27.6,30.5),(15.8,25.4,35)),
 ((34.5,43.9,11),(33.8,44.1,13.5),(32.9,43.5,13.5),(31.6,43.5,16.5),(31.8,43.5,18),(31.1,44,18),(30.9,43.9,19.5),(30.9,44.2,20),(31,44.3,20),(31,44.5,21),
  (34.4,43.8,9),(33.3,44.1,7.5),(32.2,44.1,5),(31.6,44.3,3.5),(30.4,44,2.4),(28.8,43.7,9.5)),
 ((42.9,18.7,17),(43.8,19.3,21),(44.8,20.3,23.5),(45.8,21.6,25.5),(46,22,27),(46.4,22.6,28),(46.6,23.1,29.5),(46.5,23.1,29.5),(46.4,22.8,29.5),(46.1,22.4,30),
  (42.9,18.8,14.5),(44.3,20.2,10.5),(45.4,21.1,8),(45.9,22.1,4.5),(46.7,22.8,3.5),(47.6,25.2,14.5)),
)
ORDER = tuple(range(10))+tuple(range(8,-1,-1))+tuple(range(10,16))+tuple(range(14,9,-1))
assert len(ORDER)==REFERENCE_DEPTH
HUES = ((.93,.98,1),(.97,.99,1),(.92,.97,1))
# The three motifs keep their own motion and breathing; reserve distinct peak sizes.
DIAMETER_SCALE = (.70,.58,1.)
CORE_RADIUS = .24

# Angle knots, degrees in the bottom-up texture plane. Derived from
# sixfold orientation plus adjacent-frame polar correlations; when a flake
# is tiny or overlaps, use the common orientation trend. Sixfold symmetry
# leaves whole-arm identity ambiguous, so these are visual fit estimates.
ROTATION_KEYS = (
 (-2,-13,-8,-19,28,59,79,89,93,92, -40,-64,-79,-86,-86,-78),
 (-2, -7,-9,-15,26,58,79,89,94,92, -39,-61,-80,-88,-90,-79),
 (-2,-12,-12,-18,23,54,75,86,89,87, -43,-66,-83,-87,-86,-82),
)

def interpolate(poses, z):
    base=math.floor(z)
    u=z-base
    p,a,b,q=[poses[ORDER[i%REFERENCE_DEPTH]] for i in range(base-1,base+3)]
    def slope(a,b):
        return 2*a*b/(a+b) if a*b>0 else 0.
    m,n=slope(a-p,b-a),slope(b-a,q-b)
    return (2*u**3-3*u*u+1)*a+(u**3-2*u*u+u)*m+(-2*u**3+3*u*u)*b+(u**3-u*u)*n

def track(which,z):
    return tuple(interpolate(v,z) for v in zip(*KEYS[which]))

def angle(which,z):
    return interpolate(ROTATION_KEYS[which],z)

def trajectory(which, layer):
    z=layer*REFERENCE_DEPTH/DEPTH
    x,y,diameter=track(which,z)
    t=TAU*layer/DEPTH
    roll=math.radians(angle(which,z))
    glow=(.5+.5*math.cos(t-TAU*(.29+.11*which)))**7
    return x+.5,y+.5,diameter*.53*DIAMETER_SCALE[which],roll,glow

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

        if which == 2:
            # Dendritic crystal: one long, tapered backbone with three open
            # pairs of shorter side branches. The lower pairs also fork.
            # No closed frame, plate or diamond at the tip.
            # A hexagonal plate, with a dorsal ridge at each vertex. Start
            # the broad end of each arm at a vertex, not at the centre.
            r = CORE_RADIUS
            line(r,0,r*.5,r*math.sqrt(3)/2,.022,.022,.78)
            line(.15,0,.075,.15*math.sqrt(3)/2,.012,.012,.49)
            line(r*.87,0,.56,0,.069,.040,.97)
            line(.56,0,1,0,.040,.010,1.0)
            for side in (-1,1):
                for x,run,rise,width in (
                    (.24,.28,.25,.034),(.48,.23,.203,.029),(.70,.163,.141,.022)
                ):
                    line(x,0,x+run,side*rise,width,.010,.94)
                line(.366,side*.113,.504,side*.127,.014,.008,.84)
                line(.397,side*.14,.442,side*.254,.012,.007,.81)
                line(.576,side*.085,.694,side*.093,.013,.007,.85)
        else:
            line(0,0,1,0,.052,.022,.98)
            for side in (-1,1):
                for x, run, rise, width in (
                    (.29,.25,.22,.040),(.52,.20,.19,.037),(.73,.145,.13,.03)
                ):
                    line(x,0,x+run,side*rise,width,.016,.9)
                if which == 1:
                    line(.44,side*.13,.54,side*.23,.020,.013,.83)
            line(.24,0,.12,.208,.033,.033,.91)
    return strokes


SKELETONS = tuple(skeleton(i) for i in range(3))


def raster(which, layer):
    x, y, radius, roll, glint = trajectory(which, layer)
    x,y,radius=x*SCALE,y*SCALE,radius*SCALE
    c, s = math.cos(roll), math.sin(roll)
    pixels = [0.] * (SIDE*SIDE)
    if which == 2:
        # Fill the plate, but leave enough transparency to read its edges
        # and inset ridges when the flake fills the projection.
        reach = radius*CORE_RADIUS
        normals = tuple((math.cos(roll+(i+.5)*TAU/6),
                         math.sin(roll+(i+.5)*TAU/6)) for i in range(6))
        apothem = reach*math.sqrt(3)/2
        for yy in range(max(0,math.floor(y-reach-1)),min(SIDE,math.ceil(y+reach+1))):
            for xx in range(max(0,math.floor(x-reach-1)),min(SIDE,math.ceil(x+reach+1))):
                u,v=xx+.5-x,yy+.5-y
                d=apothem-max(u*nx+v*ny for nx,ny in normals)
                fill=max(0,min(1,d+.52))
                face=.29+.12*max(0,1-math.hypot(u,v)/reach)+.10*glint
                pixels[yy*SIDE+xx]=fill*face
    for x0,y0,x1,y1,w,v,e in SKELETONS[which]:
        ax,ay=x+radius*(x0*c-y0*s), y+radius*(x0*s+y0*c)
        bx,by=x+radius*(x1*c-y1*s), y+radius*(x1*s+y1*c)
        dx,dy=bx-ax,by-ay
        inverse=1/(dx*dx+dy*dy)
        margin=2.8*SCALE
        for yy in range(max(0,math.floor(min(ay,by)-margin)),min(SIDE,math.ceil(max(ay,by)+margin))):
            for xx in range(max(0,math.floor(min(ax,bx)-margin)),min(SIDE,math.ceil(max(ax,bx)+margin))):
                px,py=xx+.5-ax,yy+.5-ay
                u=min(1,max(0,(px*dx+py*dy)*inverse))
                distance=math.hypot(px-u*dx,py-u*dy)
                width=.22*SCALE + radius*(w+(v-w)*u)
                body=min(1,max(0,width+.54-distance))
                body=body*body*(3-2*body)
                halo=max(0,1-distance/(1.12*SCALE+width))**2
                signal=min(.98,e*(.78+.14*glint)*body + (.07+.14*glint)*halo)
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
