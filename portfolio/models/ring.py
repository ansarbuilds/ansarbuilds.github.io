"""The stations: a ring built round a star. This is one twelfth of it, 20 in
radius, lying flat (y is its width). Mirrored it is a sixth, and six make it."""
import math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from forge import *

F = Forge("ring", 31); R = F.rnd; F.crisp = True
W = math.radians(30); up = V((0, 1, 0))
def P(r, y, t): return (r * math.sin(t * W), y, r * math.cos(t * W))
def ax(t): a = t * W; return V((math.sin(a), 0, math.cos(a))), V((math.cos(a), 0, -math.sin(a)))   # out, along
def put(r, y, t, size, mat=DARK, bevel=.03, taper=1.0): # size: along, across, out
    o, a = ax(t); return F.box(P(r, y, t), (size[0], size[2], size[1]), mat, bevel, (a, o, up), taper)
def bar(rows, mat, bevel=.03, steps=10, t0=0, t1=1, angle=30): # a profile of (r, y) swept along the ring
    F.loft([[P(r, y, lerp(t0, t1, i / steps)) for r, y in rows] for i in range(steps + 1)], mat, bevel, caps=False, angle=angle)
OUT = lambda r, h: (lambda u, v: P(r, lerp(-h, h, v), u))
SIDE = lambda y, r0, r1: (lambda u, v: P(lerp(r0, r1, v), y, u))

# --- the beam: a dark core, armour outside, collectors facing the star ---------
bar([(19.35, -.95), (19.35, .95), (19.7, 1.12), (20.5, 1.12), (20.75, .85), (20.75, -.85), (20.5, -1.12), (19.7, -1.12)], DARK, .02, 16)
us = [0, .07, .16, .235, .33, .40, .50, .575, .66, .75, .83, .92, 1.0]
F.tiles(OUT(20.76, .86), us, [0, .20, .40], (.003, .012), .0, .10, skip={(2, 1), (6, 0), (9, 1)}, split=.5, nu=2, nv=1, bevel=.025, jitter=.7)
F.tiles(OUT(20.76, .86), us, [.60, .80, 1], (.003, .012), .0, .10, skip={(4, 0), (7, 1), (10, 0)}, split=.5, nu=2, nv=1, bevel=.025, jitter=.7)
for i in range(30): # the lane of light down the outside
    put(20.77, 0, (i + .5) / 30, (.27, .10, .05), GLOW, 0)
    if i % 2: put(20.80, .17, (i + .5) / 30, (.10, .07, .12), METAL, 0); put(20.80, -.17, (i + .5) / 30, (.10, .07, .12), METAL, 0)
for y, f in ((1.13, -1), (-1.13, 1)):
    S = SIDE(y, 19.72, 20.48)
    F.tiles(S, us, [0, .46, 1], (.003, .03), .0, .09, skip={(1, 0), (4, 1), (5, 0), (8, 1), (10, 0)}, flip=f, split=.4, nu=2, nv=1, bevel=.02, jitter=.7)
    F.clutter(S, (0, 1), (.05, .95), 90, .15, f, .05)
F.clutter(OUT(20.76, .86), (0, 1), (.04, .38), 60, .15, 1, .06); F.clutter(OUT(20.76, .86), (0, 1), (.62, .96), 60, .15, 1, .06)
# Facing the star: ribbed collectors between frames.
for i in range(36):
    t = (i + .5) / 36; put(19.30, 0, t, (.045, 1.86, .14), METAL, 0)
    if i % 6 == 3: put(19.25, 0, t, (.16, 2.05, .24), ARMOUR, .02)
    elif i % 2: put(19.33, .46, t, (.22, .74, .04), RUBBER, 0); put(19.33, -.46, t, (.22, .74, .04), RUBBER, 0)
for y in (1.0, 0, -1.0): F.tube([P(19.22, y, i / 14) for i in range(15)], .045, METAL, 6)

# --- habitats clamped over the beam ------------------------------------------------
for t, w, tall in ((.125, 1.25, 1.55), (.355, .95, 1.42), (.62, 1.45, 1.62), (.86, 1.0, 1.45)):
    o, a = ax(t); n = lambda s, a=a, t=t: t + s / (20 * W)
    for y in (1, -1):
        put(20.1, y * tall * .86, t, (w, .55, 1.75), ARMOUR, .06); put(20.1, y * (tall * .86 + .30), t, (w * .7, .16, 1.2), DARK, .03); put(20.1, y * (tall * .86 + .42), t, (w * .4, .12, .7), ARMOUR, .03)
        for k in (-.36, .36): put(20.1, y * tall * .86, n(k * w), (.10, .62, 1.86), METAL, .02)
        F.tube([P(20.1, y * (tall + .3), n(.2)), P(20.1, y * (tall + 1.0 + .5 * R.random()), n(.2))], .025, METAL, 5)
        F.clutter(lambda u, v, y=y, t=t, w=w, tall=tall, n=n: P(20.99, y * (tall * .86 + lerp(-.24, .24, v)), n(lerp(-.45, .45, u) * w)), (0, 1), (0, 1), 9, .13, y)
    put(20.95, 0, t, (w * .92, 1.7, .34), ARMOUR, .05); put(21.13, 0, t, (w * .5, 1.1, .16), DARK, .03); put(21.22, .32, t, (w * .34, .18, .08), GLOW, 0); put(21.22, -.32, t, (w * .34, .18, .08), GLOW, 0)
    put(19.2, 0, t, (w * .8, 1.9, .3), ARMOUR, .05); put(19.02, 0, t, (w * .4, .9, .14), GLOW, 0)
    for k in (-.5, .5): put(20.15, 0, n(k * w), (.16, 2.62, 2.2), DARK, .03)
# Tanks along one shoulder, a truss with a rail outside the other.
for i, t in enumerate((.215, .245, .275, .47, .50, .53, .735, .765, .965)):
    y = 1.42 if i // 3 % 2 else -1.42; o, a = ax(t); pts = [V(P(20.1, y, t)) + o * k for k in (-.42, -.36, .36, .42)]
    F.loft([[p + (up * math.cos(b) + a * math.sin(b)) * r for b in (j / 12 * math.tau for j in range(12))] for p, r in zip(pts, (.10, .21, .21, .10))], METAL if i % 3 else ARMOUR, 0); put(20.1, y * .88, t, (.12, .28, .5), DARK, 0)
for i in range(25):
    t = i / 24; a, b = P(21.7, .10, t), P(21.7, -.10, t)
    if i < 24: n = (i + 1) / 24; F.tube([a, P(21.7, -.10, n)] if i % 2 else [b, P(21.7, .10, n)], .018, METAL, 4)
    if i % 4 == 2: F.tube([P(20.8, .5, t), P(21.7, .10, t)], .035, METAL, 5); F.tube([P(20.8, -.5, t), P(21.7, -.10, t)], .035, METAL, 5)
for y in (.12, -.12): bar([(21.66, y - .035), (21.66, y + .035), (21.74, y + .035), (21.74, y - .035)], METAL, 0, 12)
for t in (.29, .55, .79): put(21.72, 0, t, (.55, .34, .26), ARMOUR, .03); put(21.87, 0, t, (.2, .1, .05), GLOW, 0) # cars on the rail

# --- radiators and dishes ------------------------------------------------------------
for t in (.245, .74):
    for y in (1, -1):
        F.tube([P(20.1, y * 1.1, t), P(20.1, y * 3.5, t)], .06, METAL, 6)
        for k in range(6):
            h = y * (1.75 + k * .32); put(20.1, h, t, (1.25 - .06 * k, .27, .035), DARK if k % 2 else RUBBER, 0); put(20.1, h + y * .15, t, (1.3 - .06 * k, .03, .07), METAL, 0)
for t, y in ((.44, 1), (.93, -1)):
    c = V(P(20.5, y * 1.9, t)); F.tube([P(20.4, y * 1.1, t), c], .05, METAL, 6)
    F.loft([[c + up * y * d + (V((1, 0, 0)) * math.cos(b) + V((0, 0, 1)) * math.sin(b)) * r for b in (j / 18 * math.tau for j in range(18))] for r, d in ((.06, -.05), (.34, .05), (.52, .22), (.50, .23), (.32, .09), (.04, .02))], ARMOUR, 0); F.tube([c, c + up * y * .42], .015, METAL, 4)

# --- the spire: where ships come in, in the middle of each sixth ------------------------
put(21.5, 0, 0, (1.9, 1.5, 1.9), ARMOUR, .09); put(21.5, 0, 0, (2.1, .5, 1.5), DARK, .04); put(21.5, 0, 0, (.9, 1.9, 1.3), DARK, .05)
put(23.2, 0, 0, (.85, .85, 2.2), DARK, .05)
for r in (22.55, 22.95, 23.35, 23.75, 24.15): put(r, 0, 0, (1.05, 1.05, .14), METAL, .02)
for s in (-1, 1): F.tube([(.52 , s * .52, 22.3), (.52, s * .52, 24.4)], .06, METAL, 6)
put(24.7, 0, 0, (1.3, 5.6, .85), ARMOUR, .09); put(24.7, 0, 0, (.9, 6.4, .5), DARK, .05); put(25.2, 0, 0, (.7, 4.4, .3), DARK, .04)
for i in range(12):
    y = -2.5 + i * .455; put(24.7, y, 0, (1.42, .09, .97), METAL, 0)
    if i % 3 != 1: put(25.36, y + .2, 0, (.44, .16, .05), GLOW, 0)
wall = lambda s: (lambda u, v: (.655, lerp(-2.7, 2.7, u), 24.7 + lerp(-.38, .38, v) * s)); F.clutter(wall(1), (0, 1), (0, 1), 46, .16, 1)
for y in (3.2, -3.2):
    s = 1 if y > 0 else -1; F.tube([(0, y, 24.7), (0, y + s * 1.6, 24.7)], .04, METAL, 5); F.tube([(.25, y, 24.6), (.25, y + s * .8, 24.6)], .025, METAL, 5); put(24.7, y, 0, (.5, .3, .9), ARMOUR, .04)
for s in (-1, 1): # arms that catch what docks
    F.loft([[(x, s * y + k * .16, z + m * .16) for k, m in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for x, y, z in ((.5, 1.6, 25), (1.3, 1.9, 25.6), (1.45, 1.75, 26.5), (1.1, 1.5, 27.0))], ARMOUR, .03)
F.lathe((0, 0, 25.3), [(.42, 0), (.46, .12), (.34, .16), (.30, .05)], METAL, 20, bevel=.01); F.lathe((0, 0, 25.3), [(.30, .06), (.001, .04)], GLOW, 16)

F.join()
from finish import finish
def marks(p, X, Y, Z):
    red = (.62, .13, .02); stripe = p.step(p.do("FRACT", p.mul(p.do("ADD", X, Y), 1.7)), .52, .48)
    yield p.mul(stripe, p.step(Z, 24.0, 24.05), p.step(p.do("ABSOLUTE", Y), 2.25, 2.3)), red
    yield p.mul(p.step(p.do("ABSOLUTE", p.do("ADD", X, -7.0)), .16, .14)), red
if __name__ == "__main__" and sys.argv[-1] == "look": # six sixths, to see it whole
    pass
finish(F, sys.argv[-1], dict(scale=3.4, size=6.0, seam=.8, plain=40, texture=2048, paint=((.16, .165, .18), (.40, .40, .415)), dust=(.27, .24, .21), grime=(.020, .018, .017), soot=(-90, -99), burn=(-90, -99), glow=(.7, .88, 1), marks=marks, views=(
    ("out", (11, 7, 34), (3, 0, 20.5), 38), ("in", (5, 5, 8), (4, 0, 20), 34), ("near", (8.5, 3.2, 26), (5.5, 0, 20), 40))))
