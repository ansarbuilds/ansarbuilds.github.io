"""What the colossus sends out: a hooded eye held by three claws."""
import math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from forge import *

F = Forge("hunter", 5); R = F.rnd; fz = V((0, 0, 1))
rad = curve((-.56, .13), (-.36, .235), (-.10, .285), (.16, .275), (.36, .235), (.46, .205))
S = lambda u, v: (rad(lerp(-.56, .46, u)) * math.sin(v * math.pi), rad(lerp(-.56, .46, u)) * math.cos(v * math.pi), lerp(-.56, .46, u))
F.sheet(lambda u, v: tuple(c * (.93 if i < 2 else 1) for i, c in enumerate(S(u, v))), DARK, 26, 22)
F.tiles(S, [0, .20, .42, .60, .82, 1], [0, 1/6, 1/3, .5, 2/3, 5/6, 1], (.012, .014), .0, .020, skip={(2, 0), (2, 1), (2, 2), (2, 3), (2, 4), (2, 5), (3, 2), (1, 4)}, nu=3, nv=4, jitter=.6, bevel=.005)
F.clutter(S, (.44, .58), (0, 1), 60, .040); F.clutter(S, (.22, .40), (.68, .82), 14, .035); F.clutter(S, (.62, .80), (.35, .48), 14, .035)
F.lathe((0, 0, -.02), [(.292, .02), (.300, .012), (.300, -.012), (.292, -.02)], GLOW, 40, loop=True)
# The eye, down a hood of rings.
F.lathe((0, 0, .46), [(.205, 0), (.215, .05), (.185, .07), (.165, .02), (.15, -.10), (.17, -.14)], METAL, 36, loop=True, bevel=.004)
F.lathe((0, 0, .46), [(.150, -.10), (.09, -.055), (.001, -.035)], GLOW, 28)
for i in range(9): a = i / 9 * math.tau; d = V((math.cos(a), math.sin(a), 0)); n = V((-d.y, d.x, 0)); F.box(V((0, 0, .44)) + d * .222, (.05, .035, .16), ARMOUR, .006, (n, d, fz)); F.box(V((0, 0, .40)) + d * .115, (.018, .07, .012), DARK, .003, (n, d, fz))
# Its engine.
F.lathe((0, 0, -.56), [(.13, .02), (.150, -.03), (.135, -.15), (.115, -.15), (.105, 0)], METAL, 28, bevel=.003, loop=True); F.lathe((0, 0, -.56), [(.108, -.04), (.001, -.02)], GLOW, 22)
for i in range(8): a = i / 8 * math.tau; d = V((math.cos(a), math.sin(a), 0)); F.box(V((0, 0, -.63)) + d * .155, (.035, .030, .13), DARK, .005, (V((-d.y, d.x, 0)), d, fz))
# Claws at 30, 150 and 270 degrees: up and out, then hooked forward.
for a in (math.pi / 6, math.pi * 5 / 6, -math.pi / 2):
    d = V((math.cos(a), math.sin(a), 0)); n = V((-d.y, d.x, 0)); on = lambda r, s, z: d * r + n * s + fz * z
    line = curve((-.80, .40), (-.45, .70), (0, .84), (.55, .80), (1.05, .58), (1.50, .22))
    def seg(z0, z1, k0, k1, mat, grow=1.0, steps=6):
        rows = []
        for i in range(steps + 1):
            z = lerp(z0, z1, i / steps); t = (z + .8) / 2.3; h = lerp(.095, .010, max(0, t) ** 1.3) * grow; w = lerp(.15, .008, max(0, t) ** 1.1) * grow; r = line(z)
            rows.append([on(r + h * b, w * s, z) for s, b in ((-1, -.2), (-.45, -1), (.45, -1), (1, -.2), (.5, .75), (0, 1), (-.5, .75))])
        F.loft(rows, mat, .006)
    seg(-.80, 1.44, 0, 0, DARK, .82, 16)
    for z0, z1 in ((-.80, -.48), (-.455, -.10), (-.03, .32), (.345, .66), (.685, .96)): seg(z0, z1, 0, 0, ARMOUR)
    seg(.985, 1.50, 0, 0, METAL, 1.0, 8)
    for z in (-.465, -.065, .33, .67): t = (z + .8) / 2.3; F.box(on(line(z) - .02, 0, z), (lerp(.30, .06, t), .07, .02), GLOW if z == -.065 else METAL, .003, (n, d, fz))
    # The arm that carries it, with rams and hoses.
    F.loft([[on(r, s * w, z + b * h) for s, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for r, z, w, h in ((.20, -.18, .055, .13), (.45, -.24, .040, .10), (.76, -.22, .045, .13))], ARMOUR, .008)
    for s in (-1, 1): F.tube([on(.24, s * .085, -.02), on(.72, s * .06, .10)], .020, METAL, 8); F.tube([on(.24, s * .085, -.02), on(.48, s * .075, .04)], .031, DARK, 8); F.tube([on(.22, s * .07, -.33), on(.38, s * .10, -.42), on(.55, s * .08, -.45), on(.70, s * .05, -.40)], .013, RUBBER, 6)
    # The fin behind, and a gun under the hook.
    F.loft([[on(r + dr, s * w, z) for z, s in ((z0, 0), (lerp(z0, z1, .3), 1), (z1, .3), (z1, -.3), (lerp(z0, z1, .3), -1))] for r, dr, z0, z1, w in ((.72, 0, -.34, -.80, .022), (.98, 0, -.62, -.94, .014), (1.18, 0, -.86, -1.02, .005))], ARMOUR, .004)
    F.lathe(on(line(.2) - .13, 0, .10), [(.030, -.12), (.034, 0), (.020, .02), (.018, .34), (.026, .35), (.026, .42), (.010, .42)], METAL, 12)
    skin = lambda u, v, d=d, n=n: tuple(d * (line(lerp(-.7, .8, u)) - .085 * lerp(1, .5, u)) + n * lerp(-.05, .05, v) + fz * lerp(-.7, .8, u)); F.clutter(skin, (.05, .9), (.1, .9), 26, .032)
F.join()
from finish import finish
finish(F, sys.argv[-1], dict(scale=.7, size=.8, seam=.16, plain=9, texture=1024, paint=((.040, .042, .052), (.125, .128, .145)), dust=(.13, .11, .095), grime=(.010, .009, .009), soot=(-.3, -.9), burn=(-.6, -.9), glow=(1, .10, .03), marks=lambda p, X, Y, Z: [(p.step(p.do("ABSOLUTE", p.do("ADD", Z, -.52)), .034, .030), (.40, .022, .010))], views=(
    ("front", (1.6, .9, 3.0), (0, 0, .2), 45), ("rear", (1.8, 1.0, -2.6), (0, 0, .1), 45))))
