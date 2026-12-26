"""The city: five towers, the elevated line, its trains and a freighter. Ten
units to a block. GLASS is a wall of rooms and RUBBER a screen (meshes.js)."""
import math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from forge import *

F = Forge("city", 77); R = F.rnd; F.crisp = True; SCREEN = RUBBER
def b(x, y, z, w, h, d, mat=DARK, bevel=0): # centre in x and z, foot in y; whole sizes
    return F.box((x, y + h / 2, z), (w, h, d), mat, bevel)
def twice(z): return (z, -z)

def shaft(hx, hz, y0, y1, floor=.95, pier=1.35, skin=ARMOUR, x=0, z=0, every=1, slab=.20):
    """Glass, floors standing out of it, and piers standing out of those."""
    b(x, y0, z, hx * 2, y1 - y0, hz * 2, GLASS); n = max(1, round((y1 - y0) / floor)); step = (y1 - y0) / n
    for i in range(0, n + 1, every): b(x, y0 + i * step - slab / 2, z, hx * 2 + .16, slab, hz * 2 + .16, skin if i % 8 else METAL)
    k = max(2, round(hz * 2 / pier)); m = max(2, round(hx * 2 / pier))
    for i in range(k + 1):
        for s in ((1,) if x == 0 else (1, -1)): b(x + s * (hx + .07), y0, z + lerp(-hz, hz, i / k), .22, y1 - y0, .26, skin)
    for i in range(m + 1):
        px = lerp(-hx, hx, i / m)
        if x + px > -.2:
            for s in (1, -1): b(x + px, y0, z + s * (hz + .07), .26, y1 - y0, .22, skin)
def plant(hx, hz, y, h=1.2): # a floor of machinery
    b(0, y, 0, hx * 2 + .3, h, hz * 2 + .3, DARK)
    for i in range(int(hz * 5)): b(hx + .2, y + .12, lerp(-hz, hz, (i + .5) / int(hz * 5)), .16, h - .24, .10, METAL)
    for i in range(int(hx * 5)):
        for s in (1, -1): b(lerp(0, hx, (i + .5) / int(hx * 5)), y + .12, s * (hz + .2), .10, h - .24, .16, METAL)
    b(0, y + h, 0, hx * 2 + .7, .2, hz * 2 + .7, ARMOUR); b(0, y - .1, 0, hx * 2 + .7, .2, hz * 2 + .7, ARMOUR)
def roof(hx, hz, y, mast=6):
    b(0, y, 0, hx * 2 + .3, .5, hz * 2 + .3, ARMOUR, .05); S = lambda u, v: (lerp(.1, hx * .95, u), y + .5, lerp(-hz * .95, hz * .95, v)); F.clutter(S, (0, 1), (0, 1), int(14 + hx * hz * 2), .42, -1)
    for _ in range(4): x, z = R.uniform(.4, hx * .7), R.uniform(-hz * .7, hz * .7); b(x, y + .5, z, R.uniform(.6, 1.6), R.uniform(.4, 1.3), R.uniform(.6, 1.6), R.choice((ARMOUR, DARK, METAL)), .04)
    F.lathe((hx * .55, y + .9, hz * .45), [(.55, 0), (.6, .1), (.6, 1.1), (.05, 1.45)], METAL, 12, 'y'); b(hx * .55, y + .5, hz * .45, .9, .4, .9, DARK)
    if mast: F.tube([(0, y, 0), (0, y + mast, 0)], .10, METAL, 6); F.tube([(0, y + mast * .5, 0), (0, y + mast * 1.35, 0)], .045, METAL, 5); b(0, y + mast * 1.3, 0, .16, .22, .16, GLOW)
    for k in range(3): b(0, y + mast * (.2 + .17 * k), 0, .9 - .2 * k, .08, .9 - .2 * k, METAL)
    F.tube([(hx * .8, y, -hz * .7), (hx * .8, y + 2.4, -hz * .7)], .035, METAL, 5)
def street(hx, hz, h=3.4): # shops: lit fronts, canopies, signs over the pavement
    b(0, 0, 0, hx * 2, h, hz * 2, DARK); b(0, h, 0, hx * 2 + .5, .35, hz * 2 + .5, ARMOUR, .05)
    for i in range(5):
        z = lerp(-hz, hz, (i + .5) / 5); b(hx + .02, .25, z, .10, 1.5, hz * .33, GLASS); b(hx + .30, 1.95, z, .75, .10, hz * .36, METAL); b(hx + .12, 2.2, z, .12, .32, hz * .30, GLOW if i % 2 else SCREEN)
        for s in (1, -1): b(lerp(0, hx, i / 5) + .3, .25, s * (hz + .02), hx * .16, 1.5, .10, GLASS)
    S = lambda u, v: (hx + .02, lerp(2.4, h, v), lerp(-hz, hz, u)); F.clutter(S, (0, 1), (0, 1), 26, .30, 1)
def side(hx, hz, y0, y1, count, size=.36): # what gets bolted to a wall over the years
    F.clutter(lambda u, v: (hx + .10, lerp(y0, y1, v), lerp(-hz, hz, u)), (.05, .95), (0, 1), count, size, 1)
    for s in (1, -1): F.clutter(lambda u, v, s=s: (lerp(.1, hx, u), lerp(y0, y1, v), s * (hz + .10)), (.05, .95), (0, 1), count // 2, size, s)
    for _ in range(3): z = R.uniform(-hz * .8, hz * .8); F.tube([(hx + .22, y0, z), (hx + .22, lerp(y0, y1, R.uniform(.5, 1)), z)], .07, METAL, 5)
def sign(x, y, z, h, w=1.3): # a blade sign standing out from the wall
    b(x + w / 2, y, z, w, h, .34, DARK, .03); b(x + w / 2, y + .15, z + .19, w - .25, h - .3, .06, SCREEN); b(x + w / 2, y + .15, z - .19, w - .25, h - .3, .06, SCREEN)
    b(x + w + .03, y, z, .07, h, .12, GLOW); 
    for k in (.2, .8): b(x - .1, y + h * k, z, .7, .10, .10, METAL)
def screen(hx, y, z, h, w): b(hx + .30, y, z, .30, h, w, DARK, .04); b(hx + .47, y + .15, z, .06, h - .3, w - .3, SCREEN); b(hx + .47, y - .12, z, .10, .10, w, GLOW)

# 0: a slab of offices.
street(4.2, 4.2); shaft(3.7, 3.7, 3.75, 13.5); plant(3.7, 3.7, 13.6); shaft(3.45, 3.45, 15, 26, pier=.95); side(3.7, 3.7, 4, 13, 34); side(3.45, 3.45, 15, 25, 20); roof(3.45, 3.45, 26, 5); screen(3.7, 6.2, .6, 5.6, 3.6); sign(3.75, 15.2, -2.6, 7)
F.group("slab")
# 1: stepped back three times, lit at each step.
street(4.4, 4.4, 4); shaft(4.0, 4.0, 4.35, 17, pier=1.6); roof(4.0, 4.0, 17, 0); shaft(3.0, 3.0, 17.6, 31, pier=1.2); roof(3.0, 3.0, 31, 0); shaft(1.95, 1.95, 31.6, 41, pier=.98); plant(1.95, 1.95, 41, 1.6); roof(1.4, 1.4, 42.8, 9)
for hx, y in ((4.12, 17.5), (3.12, 31.5)): b(0, y, 0, hx * 2 + .1, .10, hx * 2 + .1, GLOW)
for s in (1, -1): F.loft([[(x, y, s * z) for x, z in ((2.7, 3.02), (3.02, 3.02), (3.02, 2.7))] for y in (17.6, 33.5)], METAL)
side(4, 4, 5, 16.5, 40); side(3, 3, 18, 30, 24); sign(4.05, 6.4, 2.5, 9, 1.5); screen(3.0, 21, -.2, 7, 3)
F.group("steps")
# 2: a tall one: fins running its whole height, and a lit crown.
street(4.1, 4.1, 5); shaft(3.3, 3.3, 5.35, 54, pier=1.65, every=2)
for z in twice(3.3): b(3.3, 5.3, z, .8, 53, .8, ARMOUR, .06)
for z in (-1.1, 1.1): b(3.55, 5.3, z, .6, 56, .20, METAL)
for s in (1, -1): b(1.1, 5.3, s * 3.55, .20, 56, .6, METAL)
for y in (20, 37): plant(3.35, 3.35, y, 1.5)
for i in range(5): b(0, 54.4 + i * 1.0, 0, 6.4 - i * .7, .5, 6.4 - i * .7, METAL if i % 2 else ARMOUR); b(0, 54.9 + i * 1.0, 0, 5.6 - i * .7, .5, 5.6 - i * .7, GLOW)
roof(1.5, 1.5, 59.4, 9); side(3.45, 3.45, 6, 52, 60); screen(3.5, 9, 0, 9, 2.0)
F.group("spire")
# 3: grown rather than planned: blocks piled on blocks.
street(4.3, 4.3, 3.2); y = 3.5; hx = 3.9
for i in range(7):
    h = R.uniform(3.6, 5.6); hz = R.uniform(3.0, 4.2); hx = R.uniform(3.0, 4.1); shaft(hx, hz, y, y + h, pier=R.choice((.9, 1.3, 1.9)), skin=R.choice((ARMOUR, DARK, METAL))); side(hx, hz, y, y + h, 26, .42)
    if i % 2: w = R.uniform(1.2, 2.2); shaft(.75, w / 2 + .2, y + .4, y + h - .5, x=hx + .75, z=R.uniform(-1.6, 1.6), pier=.9, skin=ARMOUR); 
    for _ in range(4): z = R.uniform(-hz * .8, hz * .8); q = y + R.uniform(.5, h - 1); b(hx + .5, q, z, 1.0, .10, 1.3, METAL); b(hx + .97, q, z, .06, .5, 1.3, DARK)
    b(0, y + h, 0, hx * 2 + .5, .4, hz * 2 + .5, DARK); y += h + .4
    if i in (1, 4): sign(hx + .05, y - h * .9, 2.2, 6.5)
    if i in (2, 5): screen(hx, y - 4.2, -.8, 3.4, 4.2)
roof(hx, 3.2, y, 7)
F.group("stack")
# 4: round, ribbed, with a halo.
street(4.2, 4.2, 4.2); N = 28
F.lathe((0, 4.5, 0), [(3.55, 0), (3.55, 36.5)], GLASS, N, 'y')
for i in range(39): F.lathe((0, 4.5 + i * .95, 0), [(3.52, -.10), (3.72, -.10), (3.72, .10), (3.52, .10)], ARMOUR if i % 9 else METAL, N, 'y', loop=True)
for i in range(14):
    a = (i + .5) / 14 * math.tau
    if math.cos(a) > -.1: F.box((3.8 * math.cos(a), 22.7, 3.8 * math.sin(a)), (.34, 37, .2), METAL, 0, (V((math.cos(a), 0, math.sin(a))), V((0, 1, 0)), V((-math.sin(a), 0, math.cos(a)))))
for y, r in ((14, 4.6), (28, 4.4), (41, 4.9)): F.lathe((0, y, 0), [(3.5, -.3), (r, -.2), (r + .1, 0), (r, .25), (3.5, .35)], ARMOUR, N, 'y', loop=True); F.lathe((0, y, 0), [(r + .02, -.1), (r + .16, -.1), (r + .16, .06), (r + .02, .06)], GLOW, N, 'y', loop=True)
roof(2.6, 2.6, 41.3, 10); sign(3.8, 7, 0, 6)
F.group("round")

# The line: 30 long. One beam at x = 5; its mirror is the other.
for s, w in ((0, 1.0),): b(5, 13.2, 0, 1.9, .5, 30, ARMOUR); b(5, 12.6, 0, 1.1, .7, 30, DARK); b(5, 13.7, 0, .34, .28, 30, METAL)
for x in (4.02, 5.98): b(x, 13.5, 0, .10, .5, 30, METAL); b(x, 13.62, 0, .13, .08, 30, GLOW)
for i in range(20): b(5, 13.68, -14.25 + i * 1.5, 1.7, .10, .22, DARK); b(4.0, 12.75, -14.25 + i * 1.5, .5, .4, .14, METAL); b(6.0, 12.75, -14.25 + i * 1.5, .5, .4, .14, METAL)
F.clutter(lambda u, v: (lerp(4.2, 5.8, v), 12.58, lerp(-15, 15, u)), (0, 1), (0, 1), 34, .30, 1)
for y, x in ((12.9, 6.35), (12.7, 6.42)): F.tube([(x, y - (.22 if k % 2 else 0), -15 + k * 1.875) for k in range(17)], .06, RUBBER if False else DARK, 5)
F.loft([[(5 + a * w, y, c * d) for a, c in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for y, w, d in ((0, .75, .85), (.7, .75, .85), (.8, .45, .55), (10.6, .42, .5), (12.6, 1.0, .8))], ARMOUR, .06); b(5, 9.6, 0, 1.0, .25, 1.1, METAL); b(5, 3, .56, .5, 2.2, .06, SCREEN); b(5, 5.6, 0, .96, .12, 1.12, GLOW)
F.tube([(5.4, 11, 0), (7.6, 11.8, 0), (7.9, 11.6, 0)], .07, METAL, 6); b(7.9, 11.35, 0, .3, .12, .8, GLOW)
for z in (-9, 9): F.tube([(9.3, 0, z), (9.3, 5.2, z), (8.7, 5.7, z), (7.9, 5.75, z)], .07, METAL, 6); b(8.0, 5.62, z, .8, .08, .26, GLOW); b(9.3, 0, z, .3, .8, .3, DARK)
F.group("track")

# Trains: a car, and the end of one. y = 0 is the rail.
def ring_(w, h, y): return [(x * w, y + v * h) for x, v in ((-1, -.55), (-.86, -.95), (.86, -.95), (1, -.55), (1.0, .35), (.82, .86), (.5, 1), (-.5, 1), (-.82, .86), (-1, .35))]
def car(z0, z1, nose=False):
    rows = [(z0, 1), (z1, 1)] if not nose else [(z0, 1), (lerp(z0, z1, .55), 1), (lerp(z0, z1, .8), .93), (lerp(z0, z1, .94), .78), (z1, .55)]
    F.loft([[(x * (k if k == 1 else k + .04), y * k + (1 - k) * .55, z) for x, y in ring_(1.42, 1.32, 1.75)] for z, k in rows], ARMOUR, .04); L = (z1 - z0) * (.62 if nose else 1); n = int(L / 1.55)
    b(1.42, 1.55, z0 + L / 2, .06, .95, L - .5, DARK); 
    for i in range(n):
        z = z0 + (i + .5) * L / n; b(1.45, 1.66, z, .06, .72, L / n - .28, GLOW)
        if i % 3 == 1: b(1.46, .55, z - L / n / 2, .06, 2.0, .10, METAL)
    b(1.44, .78, z0 + L / 2, .05, .10, L, GLOW); b(.8, .1, z0 + L / 2, 1.1, .5, L * .9, DARK); b(0, 3.02, z0 + L * .3, 1.5, .26, 2.6, DARK, .04); b(0, 3.02, z0 + L * .72, 1.2, .2, 3.2, METAL, .03)
    for z in (z0 + L * .18, z0 + L * .82): b(0, .0, z, 2.1, .45, 2.4, METAL); b(1.1, -.1, z, .2, .5, 1.8, DARK)
    F.clutter(lambda u, v: (lerp(.1, .7, v), 3.05, lerp(z0, z0 + L, u)), (.05, .95), (0, 1), 10, .22, -1)
car(-8.5, 8.5); b(0, .5, 8.65, 2.2, 2.2, .5, DARK); F.group("car")
car(-8.5, 8.5, True); b(0, .5, -8.65, 2.2, 2.2, .5, DARK); b(.62, 1.1, 8.15, .5, .2, .5, GLOW); b(0, 2.05, 7.35, 1.7, .55, .7, SCREEN if False else GLASS); F.group("cab")

# The freighter: a spine, slung containers, and lamps under it. 90 long.
F.loft([[(x * w, y * h + 1, z) for x, y in ((-1, -.3), (-.7, -1), (.7, -1), (1, -.3), (.8, .6), (.4, 1), (-.4, 1), (-.8, .6))] for z, w, h in ((45, 1.6, 1.0), (40, 3.4, 2.2), (30, 4.4, 3.0), (0, 4.8, 3.2), (-30, 5.4, 3.6), (-42, 4.6, 3.0))], DARK, .2)
S = lambda u, v: (lambda w, h, z: (w * math.sin(v * math.pi) ** .8, 1 + h * math.cos(v * math.pi), z))(*[curve(*k)(lerp(-42, 45, u)) for k in (((45, 1.7), (30, 4.7), (0, 5.1), (-30, 5.7), (-42, 4.8)), ((45, 1.0), (30, 3.1), (0, 3.3), (-30, 3.7), (-42, 3.0)))], lerp(-42, 45, u))
F.tiles(S, [i / 14 for i in range(15)], [0, .16, .32, .5], (.002, .01), .05, .30, skip={(2, 1), (5, 0), (8, 2), (10, 1)}, nu=2, nv=3, split=.5, bevel=.05); F.clutter(S, (.02, .98), (.02, .5), 150, .6, 1, .15)
for i in range(5):
    z = 26 - i * 13; b(3.1, -6.4, z, 5.2, 4.2, 10.6, ARMOUR if i % 2 else METAL, .15); b(5.72, -5.9, z, .1, .3, 9.6, GLOW)
    for k in range(9): b(5.75, -6.2, z - 4.6 + k * 1.15, .16, 3.8, .2, DARK)
    for k in (-3.5, 3.5): b(2.6, -2.4, z + k, .5, 2.6, .6, METAL)
b(0, 4, -24, 5, 3.4, 14, ARMOUR, .2); b(0, 7.4, -27, 3.4, 2.2, 6, ARMOUR, .15); b(0, 8.1, -23.9, 3.0, .7, .2, GLASS); b(1.75, 8.1, -27, .1, .7, 5, GLASS); F.tube([(0, 9, -28), (0, 15, -28)], .09, METAL, 5); b(0, 15, -28, .3, .3, .3, GLOW); F.clutter(lambda u, v: (lerp(.2, 2.4, u), 7.42, lerp(-30, -17.4, v)), (0, 1), (0, 1), 26, .5, -1)
for x, y in ((8, 2.5), (8, -3)):
    F.loft([[(xx, y + s * .5, z) for z, s in ((-20, -1), (-20, 1), (-32, 1), (-32, -1))] for xx in (3, x)], ARMOUR, .1)
    F.lathe((x, y, -26), [(1.5, 8), (2.1, 7), (2.3, 2), (2.1, -6), (1.6, -9), (1.4, -8.6), (1.3, 7)], ARMOUR, 20, loop=True, bevel=.05); F.lathe((x, y, -26), [(1.5, -7.6), (.001, -7.2)], GLOW, 16); F.lathe((x, y, -26), [(2.36, 1), (2.45, .9), (2.45, .2), (2.36, .1)], GLOW, 20, loop=True)
for z in (34, 18, 2, -14, -36): b(1.2, -2.6, z, .8, .3, .8, GLOW)
F.group("freighter")

F.join()
from finish import finish
finish(F, sys.argv[-1], dict(scale=3.0, size=9.0, seam=2.4, plain=900, texture=2048, paint=((.10, .105, .12), (.26, .265, .28)), dust=(.16, .145, .13), grime=(.014, .013, .013), soot=(-9000, -9001), burn=(-9000, -9001), glow=(1, .6, .3), marks=lambda p, X, Y, Z: [], views=(
    ("towers", (26, 14, 26), (0, 14, 0), 24), ("stack", (24, 16, 1224), (0, 18, 1200), 26), ("line", (16, 19, 2024), (3, 11, 1996), 26), ("freighter", (34, 6, 3250), (0, 0, 3198), 26))))
