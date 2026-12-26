"""The film's lead craft. Blender -b --python models/ship.py -- [look|bake]"""
import math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from forge import *

F = Forge("ship", 11); R = F.rnd
Z0, Z1 = -1.08, 1.86
half = curve((-1.08, .175), (-.8, .235), (-.3, .285), (.2, .255), (.7, .185), (1.2, .115), (1.6, .058), (1.86, .012))
top = curve((-1.08, .085), (-.7, .150), (-.2, .172), (.25, .150), (.7, .105), (1.2, .062), (1.6, .032), (1.86, .008))
low = curve((-1.08, .070), (-.6, .118), (0, .130), (.6, .098), (1.2, .060), (1.6, .034), (1.86, .008))
drop = curve((-1.08, .0), (.3, .0), (1.0, -.022), (1.86, -.062))

def hull(u, v, grow=1.0):
    z = lerp(Z0, Z1, u); a = v * math.pi; c, s = math.cos(a), math.sin(a)
    return (half(z) * abs(s) ** .92 * grow, (top(z) if c > 0 else -low(z)) * abs(c) ** 1.22 * grow * (1 if c >= 0 else 1) + drop(z), z)
at = lambda z: (z - Z0) / (Z1 - Z0)

# --- fuselage: a dark core, machinery on it, armour over that ---------------
F.sheet(lambda u, v: hull(u, v, .945), DARK, 60, 24)
for k, (z, g) in enumerate(((-1.09, .90), (-1.125, .82), (-1.16, .72), (-1.195, .60), (-1.23, .46))): # tail: stacked radiator rings
    F.loft([[(half(-1.08) * g * math.sin(a) * w, (top(-1.08) if math.cos(a) > 0 else low(-1.08)) * g * math.cos(a) * w, zz) for a in (i / 24 * math.tau for i in range(24))] for zz, w in ((z + .012, 1), (z - .010, .97))], METAL if k % 2 else DARK, .003)
F.box((0, 0, -1.15), (.12, .07, .20), DARK, .01); F.lathe((0, .0, -1.24), [(.030, 0), (.026, -.03), (.001, -.03)], GLOW, 16)
us = [at(z) for z in (-1.06, -.84, -.56, -.33, -.06, .22, .58, .96, 1.34, 1.60, 1.845)]
S = lambda u, v: hull(u, v, .95)
sk = {(i, 0) for i in (0, 1, 2)}
F.tiles(S, us, [.0, .17, .37, .492], (.0016, .006), .001, .0085, skip=sk | {(i, 0) for i in (5, 6)} | {(4, 1)}, nv=6, split=.30, jitter=.55)
F.tiles(S, us, [.508, .68, .84, 1.0], (.0016, .006), .001, .0080, skip={(2, 1), (3, 1), (4, 2)}, nv=6, split=.30, jitter=.55)
# A second, smaller layer: access panels and strakes.
for z0, z1, v0, v1 in ((-.02, .16, .20, .31), (.27, .44, .30, .42), (.55, .74, .36, .45), (-.55, -.40, .22, .33), (.86, 1.04, .08, .20), (1.16, 1.30, .10, .26), (-.28, -.10, .385, .46), (-.78, -.66, .20, .33), (.10, .20, .06, .13)):
    F.plate(S, [(at(z0), v0), (at(z1), v0 + .01), (at(z1) - .004, v1 - .01), (at(z0) + .006, v1)], .0085, .0050, nu=3, nv=3, bevel=.002)
# The reactor trench down the back.
for i in range(13):
    z = -1.0 + i * .054; y = top(z) * .92
    F.box((0, y - .012, z), (.118, .036, .016), METAL, .004)
    if i < 12: F.box((0, y - .014, z + .027), (.060, .018, .024), GLOW, .002)
for x in (.040, .066): F.tube([(x, top(z) * .93 + .012, z) for z in (-1.02, -.9, -.75, -.6, -.45, -.36)], .0075, METAL)
for z in (-.95, -.78, -.61, -.44): F.box((.052, top(z) * .93 + .012, z), (.055, .022, .030), DARK, .004)
F.clutter(S, (at(-1.02), at(-.38)), (.05, .15), 46, .026)
F.clutter(S, (at(-.32), at(-.08)), (.54, .68), 60, .028); F.clutter(S, (at(-.05), at(.2)), (.38, .47), 16, .024); F.clutter(S, (at(-.05), at(.2)), (.18, .35), 40, .026); F.clutter(S, (at(-.06), at(.2)), (.85, .99), 34, .028)

# --- canopy -----------------------------------------------------------------
cw, ch = curve((.24, .03), (.36, .086), (.62, .098), (.90, .066), (1.13, .012)), curve((.24, .012), (.38, .078), (.60, .098), (.88, .062), (1.13, .004))
def glass(u, v, grow=1.0):
    z = lerp(.24, 1.13, u); a = v * math.pi / 2
    return (cw(z) * math.sin(a) ** .9 * grow, top(z) * .84 + drop(z) + ch(z) * math.cos(a) ** .9 * grow, z)
F.sheet(glass, GLASS, 34, 12)
for u in (.17, .40, .66): F.tube([V(glass(u, k / 10, 1.02)) for k in range(11)], .0075, ARMOUR)
F.tube([V(glass(k / 24, .97, 1.05)) for k in range(25)], .013, ARMOUR); F.tube([V(glass(k / 20 * .66 , .0, 1.02)) for k in range(21)], .0055, ARMOUR)
F.tiles(lambda u, v: (lerp(cw(lerp(.2, 1.2, u)) + .006, half(lerp(.2, 1.2, u)) * .55 + .02, v), top(lerp(.2, 1.2, u)) * (.90 - .28 * v) + drop(lerp(.2, 1.2, u)), lerp(.2, 1.2, u)), [0, .3, .6, .95], [0, 1], (.004, .02), .0, .008)

# --- wings --------------------------------------------------------------------
X0, X1 = .20, 1.44
lead, tail = curve((.20, .78), (.34, .46), (.60, .16), (1.0, -.20), (1.44, -.62)), curve((.20, -.80), (.8, -.88), (1.44, -1.02))
thick, sag = curve((.20, .066), (.5, .050), (1.0, .030), (1.44, .016)), lambda x: -max(x - .25, 0) * .26
def wing(side, grow=1.0):
    def W(u, v):
        x = lerp(X0, X1, u); c = v; z = lerp(lead(x), tail(x), c)
        return (x, sag(x) + side * thick(x) * grow * (min(1, (c / .16)) ** .55) * (1 - .72 * max(0, (c - .30) / .70) ** 1.3), z)
    return W
for side in (1, -1): F.sheet(wing(side, .86), DARK, 30, 26)
spans = [.03, .17, .33, .50, .67, .84, .985]
for side in (1, -1):
    W = wing(side, .90); fl = side
    # The leading edge is a strip of bare metal; then two rows of plates, a
    # working gap, and the flaps.
    F.tiles(W, spans, [.0, .075], (.0025, .001), .0, .006, METAL, fl, nu=4, nv=5, bevel=.002)
    F.tiles(W, spans, [.10, .30, .56, .735], (.0035, .004), .001, .0075, ARMOUR, fl, skip={(1, 1), (3, 2)} if side > 0 else {(0, 1), (2, 1), (4, 0)}, split=.45, nu=4, nv=5)
    F.tiles(W, [.14, .36, .60, .82], [.785, .99], (.006, .004), .0, .010, ARMOUR, fl, nu=4, nv=4)
    F.clutter(W, (.18, .32), (.32, .54), 44, .026, fl); F.clutter(W, (.52, .66), (.58, .72), 26, .022, fl)
    F.clutter(W, (.05, .95), (.745, .775), 40, .016, fl)
    for x0, x1, v0, v1 in ((.08, .15, .14, .26), (.36, .46, .34, .44), (.54, .62, .13, .24), (.72, .80, .34, .50), (.88, .95, .14, .40), (.40, .47, .60, .70), (.70, .78, .60, .70)):
        F.plate(W, [(x0, v0), (x1, v0), (x1, v1), (x0, v1)], .0075, .0045, ARMOUR if R.random() < .7 else METAL, fl, nu=2, nv=2, bevel=.002, seg=1)
for u in (.22, .40, .57, .76): # flap drives
    x = lerp(X0, X1, u); z = tail(x)
    F.loft([[V((x + a * w, sag(x) - .030 + b * h, zz)) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for zz, w, h in ((z + .40, .004, .006), (z + .30, .013, .020), (z + .08, .013, .020), (z - .05, .005, .006))], ARMOUR, .004)
# Slots of light along the leading edge.
for a, b in ((.36, .49), (.53, .66), (.70, .83)): F.plate(wing(1, .92), [(a, .082), (b, .082), (b, .094), (a, .094)], .0, .006, GLOW, 1, nu=6, nv=1, bevel=.001, seg=1)

# Wing tips: canted blades above and below, on a pod.
tx, ty = 1.45, sag(1.45)
F.lathe((tx, ty, -.80), [(.004, .40), (.022, .32), (.034, .18), (.036, -.16), (.028, -.24), (.012, -.27)], ARMOUR, 14)
F.lathe((tx, ty, -.80), [(.0385, .06), (.0385, .02)], METAL, 14, bevel=.002); F.lathe((tx, ty, -.80), [(.0385, -.08), (.0385, -.13)], DARK, 14, bevel=.002)
def blade(base, tip, zs, zt, th, mat=ARMOUR, rudder=True):
    base, tip = V(base), V(tip); span = tip - base; n = span.normalized().cross(V((0, 0, 1))).normalized(); cut = .70
    def cell(c0, c1, t0, t1, w, m):
        rings = []
        for t in (t0, (t0 + t1) / 2, t1):
            z0, z1 = lerp(zs[0], zt[0], t), lerp(zs[1], zt[1], t); half_ = lerp(th, th * .4, t) * w; prof = []
            for c, k in ((c0, .15 if c0 == 0 else .9), (lerp(c0, c1, .3), 1), (lerp(c0, c1, .75), .85), (c1, .15 if c1 == 1 else .8)): prof.append((lerp(z0, z1, c), k))
            p = base + span * t; rings.append([p + n * half_ * k + V((0, 0, z)) for z, k in prof] + [p - n * half_ * k + V((0, 0, z)) for z, k in reversed(prof)])
        F.loft(rings, m, .003, angle=25)
    cell(.0, .16, 0, 1, 1, METAL); cell(.175, cut, 0, .46, 1.1, mat); cell(.175, cut, .475, 1, 1.1, mat); cell(.02, .98, .01, .99, .62, DARK)
    if rudder: cell(cut + .02, 1, .05, .52, .95, mat); cell(cut + .02, 1, .54, .95, .95, mat)
blade((tx, ty + .02, 0), (tx + .10, ty + .40, 0), (-.62, -1.02), (-.96, -1.16), .014); blade((tx, ty - .02, 0), (tx + .05, ty - .22, 0), (-.66, -.98), (-.90, -1.06), .012)
blade((.150, .10, 0), (.33, .47, 0), (-.50, -1.03), (-.97, -1.25), .020)          # tails
F.loft([[V((.150 + a * w, .105 + b * h, z)) for a, b in ((-1, -1), (1, -1), (.6, 1), (-.6, 1))] for z, w, h in ((-.36, .006, .004), (-.52, .030, .030), (-.95, .030, .030), (-1.07, .012, .012))], ARMOUR, .006)
blade((.115, -.035, 0), (.40, -.075, 0), (1.14, .92), (.94, .83), .010, rudder=False)  # canards
F.lathe((.115, -.035, 1.02), [(.024, .0), (.024, .05)], METAL, 14, axis='x', bevel=.004)

# --- engines ------------------------------------------------------------------
P = V((.40, -.035, -.72)); e = lambda *p: tuple(P + V(p))
F.lathe(P, [(.108, .54), (.128, .50), (.140, .30), (.142, -.02), (.130, -.20)], DARK, 36)
rad = curve((-.22, .134), (0, .146), (.3, .144), (.54, .118))
nac = lambda u, v: tuple(P + V((rad(lerp(-.22, .54, u)) * math.sin(v * math.tau), rad(lerp(-.22, .54, u)) * math.cos(v * math.tau), lerp(-.22, .54, u))))
F.tiles(nac, [0, .22, .42, .72, 1], [i / 8 for i in range(9)], (.007, .004), .001, .010, skip={(1, 0), (1, 3), (1, 6), (2, 4), (1, 7)}, nu=3, nv=6)
F.clutter(nac, (.24, .40), (0, 1), 90, .022); F.clutter(nac, (.44, .70), (.52, .61), 12, .022)
# Intake: lip, spike, blades.
F.lathe(P, [(.128, .53), (.134, .57), (.124, .60), (.110, .57), (.104, .44), (.110, .42)], METAL, 36, loop=True)
F.lathe(P, [(.001, .62), (.022, .57), (.044, .49), (.050, .42)], ARMOUR, 24); F.lathe(P, [(.106, .43), (.001, .425)], RUBBER, 24)
for i in range(18):
    a = i / 18 * math.tau; d, n = V((math.cos(a), math.sin(a), 0)), V((-math.sin(a), math.cos(a), 0)); f = V((0, 0, 1))
    F.box(P + d * .076 + f * .45, (.056, .004, .036), METAL, .001, (d, (n + f * .9).normalized(), (f - n * .9).normalized()))
# Nozzle: a hot throat, a ring of petals outside and in, and the drives between.
F.lathe(P, [(.128, -.19), (.122, -.27), (.090, -.30), (.088, -.20)], METAL, 36, loop=True)
F.lathe(P, [(.104, -.24), (.080, -.22), (.001, -.215)], GLOW, 28)
F.lathe(P, [(.001, -.36), (.020, -.31), (.036, -.24)], METAL, 18)
for i in range(14):
    a = i / 14 * math.tau; d, n = V((math.cos(a), math.sin(a), 0)), V((-math.sin(a), math.cos(a), 0)); w = math.tau / 14 * .46
    F.loft([[P + d * (r + k) + n * (r * w * s) + V((0, 0, z)) for s, k in ((-1, 0), (1, 0), (.88, t), (-.88, t))] for r, z, t in ((.126, -.24, .012), (.124, -.33, .012), (.112, -.43, .009), (.096, -.50, .005))], METAL, .002)
    F.loft([[P + d * (r + k) + n * (r * w * .9 * s) + V((0, 0, z)) for s, k in ((-1, 0), (1, 0), (1, .005), (-1, .005))] for r, z in ((.108, -.26), (.108, -.34), (.098, -.42), (.088, -.485))], DARK, .0)
    F.tube([P + d * .143 + V((0, 0, -.21)), P + d * .139 + V((0, 0, -.33))], .0048, METAL, 6); F.box(P + d * .146 + V((0, 0, -.225)), (.020, .024, .030), DARK, .003, (n, d, V((0, 0, 1))))
# Cooling fins round the waist, and what carries the engine.
for i in range(10):
    a = (i + .5) / 10 * math.tau; d, n = V((math.cos(a), math.sin(a), 0)), V((-math.sin(a), math.cos(a), 0))
    if d.x < -.75: continue
    for k in range(5): F.box(P + d * .160 + V((0, 0, -.045 - k * .026)), (.046, .020, .008), METAL, .0015, (n, d, V((0, 0, 1))))
F.lathe(P, [(.150, .075), (.158, .07), (.158, .045), (.150, .04)], GLOW, 36, loop=True)
F.loft([[V((x, y + b * h, z)) for z, b in ((-.40, 0), (-.52, 1), (-.92, 1), (-1.02, 0), (-.92, -1), (-.52, -1))] for x, y, h in ((.16, -.0, .070), (.30, -.018, .060))], DARK, .008)

# --- guns -----------------------------------------------------------------------
G = V((.70, -.182, -.02))
F.lathe(G, [(.012, .44), (.012, .10), (.020, .09), (.020, -.02)], METAL, 14)
F.lathe(G, [(.017, .50), (.020, .49), (.020, .40), (.013, .39), (.008, .40), (.008, .50)], DARK, 14, loop=True, bevel=.001)
for k in range(7): F.lathe(G, [(.018, .12 + k * .030), (.018, .132 + k * .030)], DARK, 14, bevel=.002)
F.loft([[G + V((a * w, b * h + .012, z)) for a, b in ((-1, -.8), (-.7, -1), (.7, -1), (1, -.8), (1, 1), (-1, 1))] for z, w, h in ((.10, .020, .022), (.04, .034, .034), (-.24, .034, .036), (-.40, .018, .020))], ARMOUR, .005)
F.box(G + V((0, .045, -.10)), (.024, .06, .20), DARK, .004); F.tube([G + V((.036, 0, -.2)), G + V((.040, .0, -.05)), G + V((.026, -.002, .10)), G + V((.016, .0, .16))], .005, RUBBER)
F.box((.0, -.128, -.30), (.20, .05, .56), DARK, .012, taper=1.0); F.clutter(lambda u, v: (lerp(.0, .09, v), -.152, lerp(-.56, -.04, u)), (0, 1), (0, 1), 40, .026, 1)
# Sensors, aerials, handholds.
F.tube([(.045, .12, -.18), (.050, .36, -.24)], .004, METAL, 6); F.box((.046, .165, -.18), (.022, .05, .05), DARK, .005)
F.tube([(.03, -.055, 1.70), (.03, -.060, 1.93)], .0035, METAL, 6)
F.lathe((.0, -.105, .92), [(.001, -.055), (.026, -.045), (.036, -.015), (.036, .02)], GLASS, 16, axis='y')

F.join()
from finish import finish
def marks(p, X, Y, Z):
    # The maker's orange: a band across each wing and a line down the nose.
    band = p.do("ABSOLUTE", p.do("ADD", p.do("ADD", Z, p.mul(X, .92)), -.27)); red = (.72, .085, .012)
    yield p.mul(p.step(band, .052, .049), p.step(X, .40, .403)), red
    yield p.mul(p.step(p.do("ABSOLUTE", p.do("ADD", band, -.075)), .012, .010), p.step(X, .40, .403)), red
    yield p.mul(p.step(p.do("ABSOLUTE", p.do("ADD", X, -.030)), .017, .015), p.step(Z, 1.13, 1.15), p.step(Y, -.06, -.05)), red
    yield p.mul(p.step(Y, .30, .302), p.step(X, 1.0, .99)), red
    # Stencils: rows of short dashes and a few blocks, too small to read.
    cell = lambda v, s: p.do("FRACT", p.do("DIVIDE", v, s))
    row = p.mul(p.step(cell(Z, .27), .06, .055), p.step(cell(p.do("ADD", X, .02), .115), .30, .28), p.step(p.do("FRACT", p.mul(Z, 95.0)), .55, .45)); yield row, (.05, .05, .055)
    yield p.mul(p.step(p.do("ABSOLUTE", p.do("ADD", Z, -.10)), .012, .010), p.step(X, .8, .803), p.step(p.do("FRACT", p.mul(p.do("ADD", X, Z), 26.0)), .52, .48)), (.03, .03, .032)
finish(F, sys.argv[-1], dict(scale=1.0, size=1.0, seam=.19, texture=2048, paint=((.27, .285, .315), (.60, .605, .62)), dust=(.30, .285, .27), grime=(.028, .025, .023), soot=(-.55, -1.25), burn=(-.80, -1.15), glow=(1, .42, .12), marks=marks, views=(
    ("rear", (1.7, 1.15, -3.3), (.05, 0, -.1), 42), ("front", (2.3, .9, 3.0), (.1, 0, .1), 42), ("engine", (1.25, .45, -2.3), (.35, .02, -.7), 60), ("cockpit", (1.0, .75, 1.75), (.1, .08, .55), 60))))
