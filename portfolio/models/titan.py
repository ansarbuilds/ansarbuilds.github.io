"""The colossus: 60 long, two armoured decks around a furnace, one red eye.
It breaks across the middle (z = 0), so what is inside is built too."""
import math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from forge import *

F = Forge("titan", 23); R = F.rnd; F.crisp = F.splits = True
EYE = -31.0
wide = curve((-31, 5.2), (-24, 6.3), (-12, 7.2), (0, 8.4), (14, 9.6), (24, 9.2), (30, 7.6))
tall = curve((-31, 1.5), (-22, 2.4), (-6, 3.0), (10, 3.9), (24, 3.6), (30, 2.6))
lerpz = lambda u: lerp(-30.0, 30.0, u)
at = lambda z: (z + 30) / 60

# Each deck: over the top from the middle to the shoulder, then down the side.
def deck(side):
    def S(u, v):
        z = lerpz(u); w, h = wide(z), tall(z)
        if v < .55: k = v / .55; x, y = lerp(0, w - 1.5, k), 1.9 + h
        elif v < .72: k = (v - .55) / .17; x, y = lerp(w - 1.5, w, k), lerp(1.9 + h, 1.9 + h - 1.15, k)
        else: k = (v - .72) / .28; x, y = lerp(w, w - .55, k), lerp(1.9 + h - 1.15, 1.75, k)
        return (x, side * y, z)
    return S
cuts = [-30, -26.5, -22, -18.8, -14, -9.5, -6.2, -1.6, 0, 1.6, 6.5, 10.8, 14.6, 19, 23.4, 26.8, 30]
us = [at(z) for z in cuts]
for side in (1, -1):
    S = deck(side); core = lambda u, v, S=S, side=side: (lambda p: (p[0] * .965, p[1] - side * .22, p[2]))(S(u, v))
    F.sheet(core, DARK, 60, 26); fl = side
    rows = [0, .12, .26, .40, .55]
    bare = {(i, j) for i in range(16) for j in range(4) if R.random() < .20} | {(2, 0), (5, 0), (6, 1), (10, 0), (11, 2)}
    F.tiles(S, us, rows, (.0018, .006), -.05, .34, skip=bare, flip=fl, jitter=.75, split=.55, nu=1, nv=1, bevel=.07)
    F.tiles(S, us, [.56, .715], (.0018, .004), -.02, .30, flip=fl, jitter=.6, split=.75, nu=1, nv=1, bevel=.07)
    F.tiles(S, us, [.725, .86, .99], (.0018, .008), -.05, .36, skip={(i, R.randint(0, 1)) for i in range(16) if R.random() < .4}, flip=fl, jitter=.7, split=.6, nu=1, nv=1, bevel=.07)
    # A second layer, and what fills the gaps.
    for _ in range(64):
        u, v = R.uniform(.03, .93), R.choice([R.uniform(.02, .50), R.uniform(.74, .92)]); du, dv = R.uniform(.012, .045), R.uniform(.02, .06)
        F.plate(S, [(u, v), (u + du, v), (u + du, v + dv), (u, v + dv)], .22, R.uniform(.08, .5), flip=fl, nu=1, nv=1, bevel=.05)
    for i, j in bare: F.clutter(core, (us[i], us[i+1]), (rows[j] + .01, rows[j+1] - .01), 10, .52, fl)
    for z in cuts[1:-1]:
        if z: F.clutter(core, (at(z) - .004, at(z) + .004), (0, .98), 6, .34, fl)
    F.clutter(S, (.02, .98), (0, .53), 120, .36, fl, .28); F.clutter(S, (.02, .98), (.74, .97), 80, .30, fl, .26)
    # The city: towers in blocks, tallest towards the stern.
    for i in range(46):
        z = R.uniform(-22, 27); x = R.uniform(.3, wide(z) - 2.6); y = side * (1.9 + tall(z)); h = (.7 + 4.4 * R.random() ** 2.4 + 1.8 * max(0, (z - 2) / 25)) * (1 if side > 0 else .8); w, d = R.uniform(.45, 1.15), R.uniform(.5, 1.5)
        if abs(z) < 1.8: continue
        while h > .4:
            F.box((x, y + side * h / 2, z), (w * 2, h, d * 2), ARMOUR if R.random() < .7 else DARK, .06)
            if R.random() < .8: F.box((x + w * R.choice((-1, 1)), y + side * h * .45, z + R.uniform(-.4, .4) * d), (.24, h * .8, d * R.uniform(.3, .9)), DARK, .03)
            for k in range(R.randint(1, 3)): F.box((x, y + side * h * R.uniform(.3, .95), z), (w * 2.14, .10, d * 2.14), METAL, 0)
            y += side * h; h *= R.uniform(.25, .6); w *= R.uniform(.45, .8); d *= R.uniform(.45, .8); x += R.uniform(-.2, .2)
        if R.random() < .6: F.tube([(x, y, z), (x, y + side * R.uniform(.8, 2.4), z)], .045, METAL, 5)
        if R.random() < .4: F.lathe((x, y, z), [(.001, side * .22), (.34, side * .34), (.36, side * .28), (.08, side * .05), (.06, 0)], METAL, 12, 'y')
    # The command block, stepped back to back.
    for k, (z, w, h, d) in enumerate(((19, 4.6, 1.7, 7.0), (20.4, 3.3, 1.8, 4.6), (21.4, 2.1, 2.0, 2.8), (22, 1.0, 1.8, 1.4))):
        if side < 0 and k > 1: break
        y0 = 1.9 + tall(19) + [0, 1.6, 3.3, 5.2][k]
        F.box((0, side * (y0 + h / 2), z), (w * 2, h, d * 2), ARMOUR, .10, taper=1); top = lambda u, v, w=w, d=d, z=z, y=side * (y0 + h): (v * w, y, z + lerp(-d, d, u)); wall = lambda u, v, w=w, d=d, z=z, y0=y0, h=h: (w, side * (y0 + v * h), z + lerp(-d, d, u))
        F.clutter(top, (.04, .96), (.1, .95), 34, .30, fl); F.clutter(wall, (.04, .96), (.15, .85), 20, .26, -fl)
        for q in range(3): F.box((0, side * (y0 + h * (.25 + .28 * q)), z), (w * 2.05, .09, d * 2.03), METAL, 0)

# --- between the decks: the furnace, its louvres and the ribs ------------------
F.box((0, 0, 0), (10.4, 3.9, 57), DARK, .1)
for i in range(56):
    z = -28 + i * 1.0
    if abs(z) < .6: continue
    x = min(wide(z) - 1.3, 5.2 + .05 * (i % 3)); 
    for y in (-1.15, 0, 1.15): F.box((5.24, y + .18, z), (.10, .62, .72), GLOW, 0)
    F.box((5.55, 0, z + .5), (.75, 3.8, .16), METAL, .03)
    if i % 2: F.box((5.62, .62, z), (.34, .14, 1.0), DARK, .02); F.box((5.62, -.62, z), (.34, .14, 1.0), DARK, .02)
for i in range(13):
    z = -27 + i * 4.5
    if abs(z) < 1.5: continue
    w = wide(z); F.box((w - 1.0, 0, z), (1.1, 4.2, 1.2), ARMOUR, .10); F.box((w - .35, 0, z), (.5, 2.4, .7), METAL, .06); F.box((w - 2.6, 0, z), (3.2, .7, .6), DARK, .06)
    F.tube([(w - .5, 1.8, z + .9), (w - .7, .4, z + 1.3), (w - .7, -.4, z + 1.7), (w - .5, -1.8, z + 2.0)], .11, METAL, 6)
for y in (1.55, -1.55): F.tube([(wide(z) - .85, y, z) for z in range(-28, 0, 3)] + [(wide(-.4) - .85, y, -.4)], .13, METAL, 7); F.tube([(wide(.4) - .85, y, .4)] + [(wide(z) - .85, y, z) for z in range(3, 29, 3)], .13, METAL, 7)

# --- side batteries ------------------------------------------------------------
for z in (-17, -9, 6, 14, 22):
    for side in (1, -1):
        w = wide(z); F.box((w + .25, side * 3.3, z), (1.5, 1.3, 4.4), ARMOUR, .12); F.box((w + .9, side * 3.3, z), (.5, .8, 3.4), DARK, .06)
        for k in (-1.2, 0, 1.2): F.lathe((w + 1.0, side * 3.3, z + k), [(.30, 0), (.34, .25), (.26, .3), (.22, .7), (.001, .7)], METAL, 12, 'x', .02); F.tube([(w + 1.3, side * 3.3, z + k), (w + 1.5, side * 3.36, z + k - 2.2)], .10, METAL, 7)

# --- the eye --------------------------------------------------------------------
E = V((0, 0, EYE)); fz = V((0, 0, 1))
F.lathe(E, [(5.9, 1.6), (6.0, .2), (5.75, -1.3), (5.35, -1.75), (4.75, -1.55), (4.45, -.7), (4.45, 1.2), (5.0, 1.7)], ARMOUR, 72, bevel=.05, loop=True)
F.lathe(E, [(4.50, .9), (4.50, .5), (.001, .55)], GLASS, 64)
F.lathe(E, [(5.22, -1.79), (5.30, -1.83), (5.40, -1.80), (5.34, -1.70)], GLOW, 72, loop=True)
for r, z in ((3.9, -.1), (2.9, .12), (1.8, .28)): F.lathe(E, [(r + .16, z), (r, z - .16), (r - .10, z), (r, z + .2)], METAL, 60, loop=True)
for i in range(24):
    a = (i + .5) / 24 * math.tau; d = V((math.cos(a), math.sin(a), 0)); n = V((-d.y, d.x, 0))
    F.box(E + d * 5.85 + fz * -.1, (.62, .9, 2.4), DARK if i % 2 else ARMOUR, .06, (n, d, fz)); F.box(E + d * 5.55 + fz * -1.62, (.5, .6, .3), METAL, .04, (n, d, fz))
    if i % 2: F.tube([E + d * 6.1 + fz * -.9, E + d * 6.5 + fz * .5, E + d * 6.0 + fz * 2.2], .13, METAL, 6)
for i in range(14): # iris blades, curling in
    a = i / 14 * math.tau; rows = []
    for k in range(6):
        t = k / 5; r = lerp(4.5, 2.25, t); b = a + t * .62; w = lerp(.42, .05, t); d = V((math.cos(b), math.sin(b), 0)); n = V((-d.y, d.x, 0))
        rows.append([E + d * r + n * (r * w * s) + fz * (lerp(-.35, .05, t) + z + .10 * s) for s, z in ((-1, 0), (1, 0), (1, .09), (-1, .09))])
    F.loft(rows, METAL if i % 2 else DARK, .02)
for i in range(6): # talons round it, reaching forward
    a = (i + .5) / 6 * math.tau; d = V((math.cos(a), math.sin(a), 0)); n = V((-d.y, d.x, 0)); rows = []
    for z, r, h, w in ((6, 5.6, .5, .9), (2, 6.7, .9, 1.25), (-1.5, 7.3, .9, 1.05), (-4.2, 7.0, .65, .65), (-6.4, 6.0, .3, .28), (-7.4, 5.3, .06, .05)): rows.append([E + d * (r + b * h) + n * (s * w) + fz * z for s, b in ((-1, -.6), (-.6, -1), (.6, -1), (1, -.6), (.75, .7), (0, 1), (-.75, .7))])
    F.loft(rows, ARMOUR, .06); 
    for k in range(5): F.box(E + d * (7.5 - .02 * k) + fz * (1.8 - k * .8), (1.5, .5, .26), DARK, .04, (n, d, fz))
    F.tube([E + d * 6.2 + fz * 2.5, E + d * 5.7 + fz * .6], .24, METAL, 8)
F.loft([[(x * w, y * h, z) for x, y in ((-1, -.6), (-.6, -1), (.6, -1), (1, -.6), (1, .6), (.6, 1), (-.6, 1), (-1, .6))] for z, w, h in ((EYE + 1.2, 4.4, 4.2), (EYE + 3, 5.6, 4.6), (EYE + 6, 6.0, 4.4))], DARK, .08)

# --- stern: engines ------------------------------------------------------------
for x, y, r in ((2.1, 3.3, 1.5), (5.6, 3.3, 1.25), (2.1, -3.3, 1.5), (5.6, -3.3, 1.25), (3.8, 0, 1.0)):
    F.lathe((x, y, 30), [(r * .9, -1), (r, .2), (r * 1.12, 1.3), (r * .96, 1.35), (r * .8, .3)], METAL, 30, bevel=.03); F.lathe((x, y, 30), [(r * .84, .4), (.001, .3)], GLOW, 24)
    for k in range(10): a = k / 10 * math.tau; d = V((math.cos(a), math.sin(a), 0)); F.box(V((x, y, 30.5)) + d * r * 1.08, (.22, .16, 1.3), DARK, .03, (V((-d.y, d.x, 0)), d, fz))

# --- inside, seen when it breaks -------------------------------------------------
for s in (-1, 1):
    for lev in range(-5, 6):
        y = lev * .98; w = wide(0) - (1.0 if abs(y) > 1.8 else 3.0)
        if abs(y) > 4.9: continue
        F.box((0, y, s * 1.2), (w * 2, .13, R.uniform(1.4, 2.3)), METAL, .02)
        for _ in range(10): x = R.uniform(.2, w); F.box((x, y + .45, s * R.uniform(.35, .9)), (R.uniform(.1, .9), R.uniform(.3, .8), .5), R.choice((DARK, METAL, DARK, GLOW)), .02)
    for _ in range(26): x, y = R.uniform(.2, 6.8), R.uniform(-4.6, 4.6); F.tube([(x, y, s * 1.6), (x + R.uniform(-.3, .3), y + R.uniform(-.3, .3), s * .06)], R.uniform(.04, .16), METAL, 5)
    F.box((0, 0, s * 2.1), ((wide(0) - 1.1) * 2, 8.6, .3), DARK, .02)

# Nothing may cross the cut: each half goes its own way.
F.join()
import bmesh, bpy
bm = bmesh.new(); bm.from_mesh(F.ob.data)
bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=(0, 0, 0), plane_no=(0, 1, 0), dist=1e-6); cut = [e for e in bm.edges if all(abs(v.co.y) < 1e-5 for v in e.verts)]; bmesh.ops.split_edges(bm, edges=cut); bmesh.ops.triangulate(bm, faces=bm.faces)
bm.to_mesh(F.ob.data); bm.free(); print("cut", len(F.ob.data.polygons))
from finish import finish
def marks(p, X, Y, Z):
    red = (.30, .020, .010)
    yield p.mul(p.step(p.do("ABSOLUTE", p.do("ADD", Z, 12.0)), .62, .58), p.step(p.do("ABSOLUTE", Y), 2.0, 2.05)), red
    yield p.mul(p.step(p.do("ABSOLUTE", p.do("ADD", Z, 10.6)), .22, .20), p.step(p.do("ABSOLUTE", Y), 2.0, 2.05)), red
finish(F, sys.argv[-1], dict(scale=12.0, size=15.0, seam=1.35, plain=40, texture=2048, paint=((.034, .037, .045), (.115, .120, .138)), dust=(.13, .115, .10), grime=(.010, .009, .009), soot=(-90, -99), burn=(-90, -99), glow=(1, .10, .03), marks=marks, views=(
    ("eye", (17, 9, -58), (0, 1, -14), 40), ("side", (48, 16, -18), (0, 0, 0), 40), ("rear", (30, 24, 48), (0, 0, 6), 40))))
