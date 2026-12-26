"""The tunnel: ten units to one, 30 in radius, a bay 65 long. A piece is half a
slice of it, standing on +y; mirrored it is a slice, and slices make the ring.
RUBBER is the wall of writing (meshes.js), which also bends it all to the way."""
import math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from forge import *

F = Forge("tunnel", 53); R = F.rnd; F.crisp = True; L = 32.5
W = math.radians(22.5) # half a slice of wall; gates have wider ones
def P(r, t, z): return (r * math.sin(t * W), r * math.cos(t * W), z)
def ax(t): a = t * W; return V((math.cos(a), -math.sin(a), 0)), V((math.sin(a), math.cos(a), 0)), V((0, 0, 1)) # along, out, forward
def put(r, t, z, size, mat=DARK, bevel=0, taper=1.0): return F.box(P(r, t, z), size, mat, bevel, ax(t), taper) # size: along, out, forward
def bar(rows, mat, t0=0, t1=1, steps=6, bevel=0, close=True): # a profile of (r, z) swept round
    F.loft([[P(r, lerp(t0, t1, i / steps), z) for r, z in rows] for i in range(steps + 1)], mat, bevel, caps=False, closed=close)
def pipe(r, t, rad, mat=METAL, gap=8.1, sides=10):
    F.tube([P(r, t, -L), P(r, t, L)], rad, mat, sides)
    for i in range(int(65 / gap)): z = -L + (i + .5) * 65 / int(65 / gap); F.lathe(P(r, t, z), [(rad * .9, -.45), (rad * 1.4, -.40), (rad * 1.4, .40), (rad * .9, .45)], DARK if i % 3 else ARMOUR, sides)
WALL = lambda r, t0, t1, z0=-L, z1=L: (lambda u, v: P(r, lerp(t0, t1, v), lerp(z0, z1, u)))

def shell():
    bar([(30.6, -L), (30.6, L)], SCREEN_, steps=6, close=False)
    for k in range(4): # ribs, a quarter of a bay apart
        z = -L + (k + .5) * 65 / 4
        bar([(28.7, z - .9), (28.7, z + .9), (29.2, z + 1.3), (30.6, z + 1.3), (30.6, z - 1.3), (29.2, z - 1.3)], ARMOUR)
        bar([(28.45, z - .28), (28.45, z + .28), (28.8, z + .28), (28.8, z - .28)], METAL)
        for i in range(7): put(28.62, (i + .5) / 7, z + .62, (.34, .22, .34), METAL); put(28.62, (i + .5) / 7, z - .62, (.34, .22, .34), METAL)
def spine(lamp=True): # the girder down the middle of a slice
    put(29.2, 0, 0, (3.0, 1.0, 65), DARK); put(27.0, 0, 0, (2.3, .5, 65), ARMOUR, .06)
    for i in range(20):
        z = -L + i * 3.25; F.tube([P(28.8, .10, z), P(27.2, .075, z + 1.62), P(28.8, .10, z + 3.25)], .15, METAL, 5)
        if i % 5 == 2: put(27.9, 0, z, (2.9, 2.3, .8), ARMOUR, .06)
    if lamp:
        for i in range(8): put(26.66, 0, -L + (i + .5) * 65 / 8, (.62, .16, 6.2), GLOW); put(26.68, 0, -L + i * 65 / 8, (1.5, .5, .7), METAL)
def rack(t, z, w, h, d): # a cabinet of machines with its lights
    put(30 - h / 2, t, z, (w, h, d), DARK, .06); n = int(d / .9)
    for i in range(n):
        zz = z - d / 2 + (i + .5) * d / n; put(30 - h - .10, t, zz, (w * .88, .24, d / n * .72), ARMOUR if R.random() < .55 else METAL)
        if R.random() < .5: put(30 - h - .25, t + R.uniform(-.3, .3) * w / 30 / W, zz, (w * R.uniform(.10, .34), .08, .16), GLOW)
    for s in (-.52, .52): put(30 - h / 2 - .1, t, z + s * d, (w * 1.06, h + .3, .3), METAL)

SCREEN_ = RUBBER
# 0: pipes, racks and plates with the writing between them.
shell(); spine(); pipe(28.6, .235, .62); pipe(28.9, .335, .40, ARMOUR, 5.4); pipe(29.1, .41, .22, METAL, 4.0, 6)
F.tiles(WALL(30.4, .47, 1.0), [i / 16 for i in range(17)], [0, .5, 1], (.004, .02), .0, .34, ARMOUR, flip=-1, skip={(i, j) for i in range(16) for j in range(2) if (i * 7 + j * 5) % 3}, split=.5, nu=1, nv=2, bevel=.05)
for z, t, w, h, d in ((-24, .70, 5.4, 2.0, 7.2), (-7.6, .62, 3.6, 1.5, 6.6), (8.8, .84, 3.8, 2.3, 8.4), (24.4, .66, 5.0, 1.7, 6.4)): rack(t, z, w, h, d)
F.clutter(WALL(30.3, .46, 1.0), (.01, .99), (0, 1), 120, .8, -1); F.clutter(WALL(28.7, .02, .10), (0, 1), (0, 1), 40, .4, -1)
for k in range(5): # loose cable, slung from rib to rib
    t = .50 + k * .017; F.tube([P(28.6 + .9 * math.sin(i / 32 * math.pi * 4) ** 2 * (1 - k * .12) - .9, t, -L + i * 65 / 32) for i in range(33)], .10 + .03 * (k % 3), DARK if k % 2 else METAL, 5)
F.group("racks")

# 1: a duct with fans in it, and long windows on the writing.
shell(); spine(False); pipe(28.3, .20, .85, ARMOUR, 10.8, 12); pipe(29.2, .30, .26, METAL, 4.6, 6)
for z in (-24.4, -8.1, 8.1, 24.4):
    c = P(28.7, 1.0, z); o = ax(1.0)[1]; a = ax(1.0)[0]; f = V((0, 0, 1))
    hoop_ = lambda r, d, n=24: [V(c) - o * d + (a * math.cos(j / n * math.tau) + f * math.sin(j / n * math.tau)) * r for j in range(n)]
    half = lambda ring: ring
    put(29.7, .80, z, (4.6, 1.2, 9.6), ARMOUR, .08); put(28.98, .80, z, (3.6, .4, 8.4), DARK, .05)
    for i in range(11): put(28.72, .80, z - 3.8 + i * .76, (3.3, .34, .16), METAL)
    put(28.7, .80, z + 4.4, (2.2, .2, .22), GLOW); put(28.7, .80, z - 4.4, (2.2, .2, .22), GLOW)
for z in (-16.2, 0, 16.2):
    put(29.4, .52, z, (2.6, 1.6, 5.4), DARK, .06); put(28.5, .52, z, (2.0, .3, 4.6), METAL, .04); put(28.32, .52, z, (.30, .10, 3.8), GLOW)
    F.tube([P(28.6, .22, z), P(27.6, .34, z), P(28.4, .50, z)], .30, ARMOUR, 8)
F.tiles(WALL(30.4, .40, .62), [i / 12 for i in range(13)], [0, 1], (.004, .02), .0, .34, ARMOUR, flip=-1, skip={(i, 0) for i in range(12) if i % 3 == 1}, split=.4, nu=1, nv=2, bevel=.05); F.clutter(WALL(30.3, .36, 1.0), (.01, .99), (0, 1), 90, .7, -1)
for i in range(8): put(26.66, 0, -L + (i + .5) * 65 / 8, (.30, .16, 2.4), GLOW)
F.group("ducts")

# 2: the collar a gate turns in: a sixth of a ring, held off the wall.
W = math.radians(30)
bar([(27.4, -3.4), (26.9, -2.6), (26.9, 2.6), (27.4, 3.4), (30.6, 4.2), (30.6, -4.2)], DARK, steps=8, bevel=.05)
for s in (-1, 1):
    bar([(27.2, s * 3.1), (27.2, s * 3.7), (28.0, s * 3.9), (28.0, s * 3.3)][::s], ARMOUR, steps=8, bevel=.04)
    for i in range(12): put(29.0, (i + .5) / 12, s * 3.86, (.9, 1.2, .3), METAL if i % 3 else ARMOUR, .04)
    for i in range(6): put(27.65, (i + .5) / 6, s * 3.98, (1.7, .16, .12), GLOW)
for t in (.30, .74):
    put(28.3, t, 0, (3.4, 2.4, 10.4), ARMOUR, .12); put(27.0, t, 0, (2.4, .6, 9.0), DARK, .05)
    for s in (-1, 1): F.tube([P(28.4, t, s * 5.0), P(29.4, t, s * 10.5)], .55, METAL, 10); F.tube([P(28.8, t, s * 7.2), P(29.8, t, s * 12.6)], .85, ARMOUR, 10); put(30, t, s * 12.6, (2.4, 1.2, 1.6), DARK, .06)
F.clutter(lambda u, v: P(26.88, u, lerp(-2.4, 2.4, v)), (0, 1), (0, 1), 40, .6, -1)
F.group("collar")

# 3: the outer turning ring, wound with coils, and its jaws.
bar([(22.4, -2.2), (22.0, -1.4), (22.0, 1.4), (22.4, 2.2), (25.6, 2.2), (26.2, 1.4), (26.2, -1.4), (25.6, -2.2)], DARK, steps=8, bevel=.05)
for i in range(18):
    t = (i + .5) / 18
    if .28 < t < .92: put(24.1, t, 0, (.42, 4.6, 5.1), METAL if i % 4 else ARMOUR, .04)
for s in (-1, 1):
    bar([(24.9, s * 2.2), (24.9, s * 2.7), (25.5, s * 2.7), (25.5, s * 2.2)][::s], ARMOUR, t0=.24, steps=7)
    for i in range(5): put(25.2, .32 + i * .135, s * 2.76, (1.7, .14, .12), GLOW)
put(23.4, 0, 0, (5.0, 6.4, 7.2), ARMOUR, .16); put(23.0, 0, 0, (3.6, 6.9, 7.9), DARK, .08); put(20.4, 0, 0, (3.4, 1.7, 8.6), ARMOUR, .12); put(19.6, 0, 0, (2.0, .5, 7.2), METAL, .05); put(19.32, 0, 0, (.9, .16, 6.2), GLOW)
for s in (-1, 1): put(22.6, 0, s * 4.0, (1.8, 2.8, .3), METAL, .04); put(22.6, 0, s * 4.18, (.5, 2.0, .10), GLOW); F.tube([P(24.8, .14, s * 2.6), P(21.2, .10, s * 3.6)], .34, METAL, 8)
F.clutter(lambda u, v: P(21.98, lerp(.12, 1, u), lerp(-1.3, 1.3, v)), (0, 1), (0, 1), 36, .5, -1); F.clutter(lambda u, v: (lerp(.2, 2.4, u), lerp(21.0, 26.2, v), -3.62), (0, 1), (0, 1), 26, .42, -1)
F.group("jaws")

# 4: the inner ring: thin, quick, the other way.
bar([(21.2, 4.6), (20.7, 4.9), (20.7, 6.1), (21.2, 6.4), (22.6, 6.4), (22.9, 5.5), (22.6, 4.6)], ARMOUR, steps=8, bevel=.05)
bar([(20.56, 5.35), (20.56, 5.65), (20.74, 5.65), (20.74, 5.35)], GLOW, t0=.12, t1=.86, steps=7)
for i in range(9): put(21.9, (i + .5) / 9, 5.5, (.5, 2.0, 2.3), METAL if i % 2 else DARK, .04)
for t in (0, .62): # vanes
    F.loft([[P(r, t + k, z) for k, z in ((-.035 * m, 5.5 - e), (.035 * m, 5.5 - e), (.10 * m, 5.5 + e), (.03 * m, 5.5 + e))] for r, m, e in ((21, 1, 1.2), (19.4, .9, 1.0), (18.4, .5, .6))], METAL, .03); put(18.36, t + .02, 5.6, (.5, .14, .9), GLOW)
F.group("vanes")

F.join()
from finish import finish
finish(F, sys.argv[-1], dict(scale=2.2, size=9.0, seam=1.8, plain=900, texture=2048, paint=((.09, .10, .105), (.30, .32, .32)), dust=(.15, .15, .14), grime=(.012, .014, .013), soot=(-9000, -9001), burn=(-9000, -9001), glow=(.4, 1, .75), marks=lambda p, X, Y, Z: [], views=(
    ("racks", (1, 6, -30), (4, 27, 6), 22), ("ducts", (1, 6, 370), (4, 27, 406), 22), ("collar", (2, 10, 778), (6, 26, 800), 26), ("jaws", (3, 12, 1184), (5, 23, 1200), 26), ("vanes", (3, 12, 1590), (5, 21, 1605), 26))))
