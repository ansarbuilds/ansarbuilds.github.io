"""The film: one shot, never cut. A tin machine is shown off in 1958, fails, and is
left on the back of a train. The train carries it through what happened next,
and each place it passes gives it something, until the line ends at my desk.

Everything stands along one track (+x). `CAR` is the wagon it sits on; the camera
rides with it. Each place is a function that says between which frames it can be
seen, so a stretch of the film only builds what it needs."""
import os
from kit import *
from robot import Robot
from shots import *

END = 1930
# Metres a second, at a frame. The rest follows from this: X(f) is where the train is.
SPEED = [(0, 0), (205, 0), (262, 5), (400, 6), (640, 7), (700, 4.5), (790, 4.5), (910, 5), (1040, 5), (1080, 8), (1185, 8), (1212, 4.2), (1300, 4.2), (1385, 0), (1716, 0), (1765, 5), (END, 14)]
def along(keys, f):
    for (a, p), (b, q) in zip(keys, keys[1:]):
        if f <= b: return p + (q - p) * max(0, f - a) / (b - a)
    return keys[-1][1]
_x = [0.0]
for _f in range(1, END + 40): _x.append(_x[-1] + along(SPEED, _f) / FPS)
X = lambda f: _x[max(0, min(len(_x) - 1, int(f)))]
RISE = lambda f: 42 * smooth(1752, END + 20, f)

PLACES = []
def place(a, b): return lambda fn: PLACES.append((a, b, fn)) or fn
class group:
    """Whatever is made inside stands in its own space, then is put down at `at`."""
    def __init__(self, at=(0, 0, 0), yaw=0, parent=None): self.at, self.yaw, self.parent = at, yaw, parent
    def __enter__(self): self.before = set(bpy.data.objects); return self
    def __exit__(self, *_):
        new = [o for o in bpy.data.objects if o not in self.before]; self.hub = empty(self.at, self.parent, "place"); self.hub.rotation_euler.z = rad(self.yaw); self.all = new
        for o in new:
            if not o.parent: o.parent = self.hub
def seen(objects, a, b):
    for o in objects:
        for f, off in ((0, a > 0), (a, False), (b, True)): o.hide_render = off; o.keyframe_insert("hide_render", frame=f)
        for c in curves_of(o):
            if c.data_path == "hide_render":
                for k in c.keyframe_points: k.interpolation = 'CONSTANT'
def many(shape, m, spots, name="many"):
    """One mesh of boxes: (size, at) each. A city is two of these."""
    V_, F = [], []
    for (sx, sy, sz), (x, y, z) in spots:
        n = len(V_); V_ += [(x + i * sx / 2, y + j * sy / 2, z + k * sz / 2) for k in (-1, 1) for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))]; F += [tuple(n + v for v in q) for q in ((3, 2, 1, 0), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7))]
    me = bpy.data.meshes.new(name); me.from_pydata(V_, [], F); return give(me, m, name, smooth=False)
def copy(o, at, s=None):
    q = bpy.data.objects.new("c", o.data); bpy.context.collection.objects.link(q); q.location = at; q.scale = s or o.scale; return q
def ground(m, x0, x1, y0, y1, z=0, rough=0, seed=2, cell=.5):
    """Land that sinks away at its two ends, so one place runs into the next."""
    nx, ny = int((x1 - x0) / cell), int((y1 - y0) / cell); pts = []
    for i in range(nx + 1):
        for j in range(ny + 1):
            x, y = x0 + (x1 - x0) * i / nx, y0 + (y1 - y0) * j / ny; edge = min(smooth(0, 9, x - x0 + 4 * noise.noise(V((y * .2, 3, seed)))), smooth(0, 9, x1 - x + 4 * noise.noise(V((y * .2, 7, seed))))); off = smooth(1.2, 5, abs(y - .45))
            pts.append((x, y, z + rough * (edge * (off * (.5 + .9 * noise.noise(V((x * .16, y * .16, seed)))) + .14 * noise.noise(V((x * .8, y * .8, 1)))) ) - (1 - edge) * .35))
    me = bpy.data.meshes.new("land"); me.from_pydata(pts, [], [(i * (ny + 1) + j, (i + 1) * (ny + 1) + j, (i + 1) * (ny + 1) + j + 1, i * (ny + 1) + j + 1) for i in range(nx) for j in range(ny)]); return give(me, m)


# --- the train ---------------------------------------------------------------
GAP, DECK = 3.0, .62
def wagon(x):
    W, D, S = mat("plank", (.20, .10, .05), .6, dirt=.8, scale=2.2, bump=.12), mat("iron", (.045, .043, .042), .5, .8, dirt=.6), mat("steel", (.52, .50, .47), .27, 1.0, dirt=.25); parts = []
    for i in range(9): box((2.5, .185, .06), W, (x, -.33 + i * .195, DECK - .03), bevel=.008)
    for y in (-.40, 1.30): box((2.56, .05, .14), D, (x, y, DECK - .10), bevel=.01)
    box((2.3, .9, .12), D, (x, .45, DECK - .15), bevel=.01); box((.62, .06, .06), D, (x - 1.5, .45, DECK - .15), bevel=.01)
    for a in (-.8, .8):
        for y in (-.17, 1.07):
            h = empty((x + a, y, .29)); h.rotation_euler.x = rad(90); lathe([(0, -.03), (.20, -.03), (.22, -.03), (.22, .03), (.17, .035), (.15, .012), (.05, .012), (.05, .05), (0, .05)], S, parent=h, sides=36)
            for q in range(5): b = box((.13, .022, .02), D, parent=h, bevel=0); t = q / 5 * math.tau; b.location = (.10 * math.cos(t), .10 * math.sin(t), .02); b.rotation_euler.z = t
            for f in range(0, END + 1, 6): h.rotation_euler.y = -X(f) / .22; h.keyframe_insert("rotation_euler", frame=f)
            for c in curves_of(h):
                for k in c.keyframe_points: k.interpolation = 'LINEAR'
        box((.05, 1.3, .05), S, (x + a, .45, .29), bevel=.01)
def track(x0, x1, y=.45):
    S, W = mat("rail", (.30, .28, .27), .25, 1.0, dirt=.5), mat("tie", (.05, .032, .022), .85, dirt=.5); many("", S, [((x1 - x0, .06, .05), ((x0 + x1) / 2, y + s * .62, .045)) for s in (-1, 1)]); many("", W, [((.20, 1.7, .05), (i * .62, y, -.005)) for i in range(int(x0 / .62), int(x1 / .62))])

def train(a, b):
    car = empty(name="car")
    for f in range(max(0, a - 2), b + 3):
        v = along(SPEED, f) / 6; car.location = (X(f), 0, RISE(f) + .006 * v * noise.noise(V((f * .45, 1, 2)))); car.rotation_euler = (rad(.35 * min(v, 1.2) * noise.noise(V((f * .21, 5, 1)))), rad(-9 * smooth(1752, 1830, f) + .12 * v * noise.noise(V((f * .5, 2, 9)))), 0); car.keyframe_insert("location", frame=f); car.keyframe_insert("rotation_euler", frame=f)
    for c in curves_of(car):
        for k in c.keyframe_points: k.interpolation = 'LINEAR'
    with group(parent=car):
        for i in range(6): wagon(-GAP * i)
        W = wood(); box((.62, .58, .34), W, (.82, .22, DECK + .17), bevel=.012); [box((.64, .03, .05), mat("iron"), (.82, .22 + s * .28, DECK + .17 + t * .13), bevel=.004) for s in (-1, 1) for t in (-1, 1)]
        # A lantern on a pole, the one light it is left with.
        S = mat("iron"); tube([(-1.12, .9, DECK), (-1.12, .9, 1.9), (-1.10, .86, 2.12), (-.98, .74, 2.16), (-.90, .66, 2.08)], .016, S); lathe([(.0, .15), (.05, .13), (.062, .10), (.062, .09), (.045, .09)], S, (-.90, .66, 1.92)); lathe([(.05, 0), (.058, .0), (.058, -.02), (0, -.02)], S, (-.90, .66, 1.92)); lathe([(.040, .0), (.046, .045), (.040, .09)], mat("lens2", (1, .8, .5), .1, glass=.8), (-.90, .66, 1.92), caps=False); ball(.022, glow("bulb", WARM, 60), (-.90, .66, 1.965))
        lamp('POINT', (-.86, .60, 1.96), power=16, colour=(1, .58, .24), size=.05)
    return car
def along_light(car, kind, at, to, size, *keys, **kw):
    """A light that rides along: (frame, watts, colour)."""
    l = lamp(kind, at, to, 0, size=size, **kw); l.parent = car; l.data.specular_factor = .4
    for f, p, c in keys: l.data.energy = p; l.data.color = c; l.data.keyframe_insert("energy", frame=f); l.data.keyframe_insert("color", frame=f)
    return l


# --- the machine -------------------------------------------------------------
SIT = dict(hpl=(-80, -3, 0), hpr=(-80, 3, 0), knl=(66, 0, 0), knr=(66, 0, 0), anl=(6, 0, 0), anr=(6, 0, 0)); SEAT = (0, -.15, -.26); LAP = dict(shl=(-16, 12, 0), shr=(-16, -12, 0), ell=(-36, 0, 0), elr=(-36, 0, 0), wrl=(0, 0, 0), wrr=(0, 0, 0))
def turn(v): return Euler([rad(a) for a in v]).to_matrix().to_4x4()
def reach(side, target, waist=(0, 0, 0), at=SEAT, yaw=0, start=(-40, 0, 0, -40), tip=.20):
    """Angles that put its fingers on a spot, given how it is leaning."""
    s = -1 if side == "l" else 1; T = Matrix.Translation; body = T(at) @ turn((0, 0, yaw)) @ T((0, 0, 1.08)) @ turn(waist) @ T((s * .355, 0, .49)); goal = V(target); a = list(start); step = 24.0
    def miss(a): return ((body @ turn(a[:3]) @ T((0, 0, -.33)) @ turn((a[3], 0, 0)) @ V((0, 0, -.31 - tip))) - goal).length + .0002 * (abs(a[2]) + abs(a[1])) + (10 if a[3] > -3 or a[3] < -125 else 0)
    best = miss(a)
    while step > .05:
        better = False
        for i in range(4):
            for d in (step, -step):
                b = list(a); b[i] += d; m = miss(b)
                if m < best: a, best, better = b, m, True
        if not better: step /= 2
    return {"sh" + side: tuple(a[:3]), "el" + side: (a[3], 0, 0)}
P1 = 1516 # when it gets to the desk
def machine(car, new=False):
    """`new`: the armour it has from the moment it learns to write."""
    r = Robot("new" if new else "tin", (0, 0, 0), 0, 1 if new else 0, power=0); r.root.parent = car; p = r.pose; far = P1
    # 1950, 1958: it comes on, it is shown off, it tries to get up.
    p(0, dict(at=SEAT, waist=(12, 0, 0), head=(12, 0, 0), yaw=0, sink=0, **SIT, **LAP)); p(34, dict(waist=(12, 0, 0), head=(12, 0, 0))); p(58, dict(waist=(2, 0, 0), head=(-2, 0, 0))); p(76, dict(head=(-6, 0, 24))); p(94, dict(head=(-6, 0, -26), waist=(0, 0, -5))); p(102, dict(shr=(-16, -12, 0), elr=(-36, 0, 0)))
    for i in range(4): p(114 + i * 9, dict(shr=(-10, -128 + (18 if i % 2 else -8), 0), elr=(-30 - (16 if i % 2 else -10), 0, 0), head=(-5, 8 if i % 2 else -6, 0), waist=(0, 0, 0)))
    p(140, dict(at=SEAT, knl=(66, 0, 0), knr=(66, 0, 0))); p(152, dict(shr=(22, -14, 0), shl=(22, 14, 0), ell=(-24, 0, 0), elr=(-24, 0, 0), waist=(20, 0, 0), head=(6, 0, 0), knl=(84, 0, 0), knr=(84, 0, 0))); p(166, dict(at=(0, -.27, -.16), waist=(34, 0, 0), head=(-8, 0, 0), hpl=(-70, -3, 0), hpr=(-70, 3, 0)))
    p(171, dict(at=(0, -.24, -.18), waist=(30, 5, 0), head=(-14, 9, 8))); p(177, dict(at=SEAT, waist=(-6, 0, 0), head=(-18, -8, 0), hpl=(-80, -3, 0), hpr=(-80, 3, 0), shl=(-30, 26, 0), shr=(-30, -26, 0))); p(185, dict(waist=(10, 0, 0), head=(8, 0, 0), **LAP)); p(204, dict(waist=(22, 0, 0), head=(34, 8, 0), knl=(66, 0, 0), knr=(66, 0, 0), shl=(-22, 8, 0), shr=(-22, -8, 0), ell=(-14, 0, 0), elr=(-14, 0, 0)))
    # 1974: nothing. Only the train moves it.
    for f in range(222, 412, 9): k = noise.noise(V((f * .1, 3, 0))); p(f, dict(waist=(22 + 1.6 * k, 2 * k, 0), head=(34 + 3 * k, 8 + 3 * k, 0)))
    # 1997: one trick.
    p(424, dict(waist=(16, 0, 0), head=(20, 0, 0))); p(438, dict(waist=(0, 0, 0), head=(-4, 0, 22), shr=(-22, -8, 0), elr=(-14, 0, 0))); p(450, dict(shr=(-6, -98, 0), elr=(-4, 0, 0), waist=(0, -4, 10), head=(-6, 0, 62))); p(520, dict(shr=(-6, -92, 0), elr=(-4, 0, 0), head=(-4, 0, 66), waist=(0, -3, 10))); p(540, dict(shr=(-16, -12, 0), elr=(-36, 0, 0), waist=(8, 0, 0), head=(16, 0, 0)))
    # 2012: two cards go in, and it opens its eye.
    p(596, dict(waist=(10, 0, 0), head=(20, 0, 0))); p(600, dict(waist=(17, 0, 0), head=(12, 0, 0))); p(612, dict(waist=(10, 0, 0), head=(18, 0, 0))); p(616, dict(waist=(17, 0, 0), head=(10, 0, 0))); p(632, dict(waist=(6, 0, 0), head=(16, 0, 0))); p(660, dict(waist=(-2, 0, 0), head=(-8, 0, 0), **LAP)); p(676, dict(head=(-8, 0, -34), waist=(-2, 0, -8))); p(696, dict(head=(-6, 0, 30), waist=(-2, 0, 6)))
    # 2016: the move.
    lean = (15, 0, 16); STONE = V((.80, .02, DECK + .34 + .06 + .012)); up = lambda h: reach("r", STONE + V((0, -.05 * h, h)), lean, start=(-50, -20, 0, -40))
    p(716, dict(head=(16, 0, 34), waist=lean, shr=(-16, -12, 0), elr=(-36, 0, 0))); p(734, up(.20)); p(746, up(.12)); p(753, up(0)); p(760, up(0)); p(772, dict(head=(16, 0, 34), waist=lean, **up(.18))); p(792, dict(head=(-6, 0, 10), waist=(0, 0, 0), **LAP))
    # 2017: the paper.
    p(812, dict(head=(-14, 0, 42))); p(832, dict(head=(-10, 0, 10), waist=(0, 0, 0), **LAP)); hold = dict(shl=(-30, 4, 8), shr=(-30, -4, -8), ell=(-70, 0, 0), elr=(-70, 0, 0)); p(848, dict(hold)); p(856, dict(head=(24, 0, -7), waist=(6, 0, 0))); p(872, dict(head=(25, 0, 7))); p(888, dict(head=(24, 0, -4))); p(900, dict(head=(-4, 0, 0), waist=(0, 0, 0), **hold)); p(916, dict(LAP))
    # 2022: a voice.
    p(924, dict(head=(12, 0, 0), waist=(4, 0, 0))); p(934, dict(head=(-10, 0, 0), waist=(-4, 0, 0))); p(944, dict(LAP)); p(962, dict(shl=(-14, 58, 0), shr=(-14, -58, 0), ell=(-26, 0, 0), elr=(-26, 0, 0)))
    for i, f in enumerate(range(944, 1036, 10)): p(f, dict(head=(-10 + (6 if i % 2 else 0), 5 * math.sin(i * 1.7), 24 * math.sin(i * .9)), waist=(-4, 0, 6 * math.sin(i * .9))))
    p(1022, dict(shl=(-10, 70, 0), shr=(-10, -70, 0), ell=(-30, 0, 0), elr=(-30, 0, 0))); p(1046, dict(LAP))
    # Then it isn't the only one.
    p(1064, dict(head=(-4, 0, -74), waist=(0, 0, -22))); p(1090, dict(head=(-4, 0, -66), waist=(0, 0, -20))); p(1130, dict(head=(-4, 0, 20), waist=(0, 0, 4), shr=(-16, -12, 0), elr=(-36, 0, 0))); p(1170, dict(head=(-5, 0, 66), waist=(0, 0, 18))); p(1196, dict(head=(0, 0, 14), waist=(4, 0, 4)))
    # 2025: it writes, on the air, as it goes by.
    pen = lambda q: reach("r", (.52, -.67, 1.12 + q), (4, 0, 4), start=(-50, -6, 0, -40), tip=.22); p(1198, dict(shr=(-16, -12, 0), elr=(-36, 0, 0)))
    for i, f in enumerate(range(1212, 1302, 5)): p(f, dict(head=(14, 0, 20 + 5 * math.sin(i * .8)), waist=(4, 0, 4), **pen(.03 * math.sin(i * 2.4))))
    p(1318, dict(head=(-4, 0, 34), waist=(2, 0, 6), **LAP)); p(1362, dict(head=(-2, 0, 20), waist=(2, 0, 2))); p(1384, dict(head=(4, 0, -4), waist=(4, 0, 0))); p(1396, dict(head=(2, 12, -4), waist=(4, 0, 0), at=SEAT, **SIT, **LAP))
    # The end of the line: it gets up.
    p(1406, dict(head=(18, 0, 0), waist=(10, 0, 0))); p(1416, dict(shl=(20, 14, 0), shr=(20, -14, 0), ell=(-22, 0, 0), elr=(-22, 0, 0), waist=(30, 0, 0), head=(0, 0, 0), knl=(84, 0, 0), knr=(84, 0, 0), hpl=(-80, -3, 0), hpr=(-80, 3, 0), at=(0, -.20, -.26))); p(1428, dict(at=(0, -.40, -.14), waist=(36, 0, 0), hpl=(-58, -3, 0), hpr=(-58, 3, 0), knl=(66, 0, 0), knr=(66, 0, 0), anl=(-8, 0, 0), anr=(-8, 0, 0)))
    p(1440, dict(at=(0, -.52, 0), waist=(4, 0, 0), hpl=(0, -4, 0), hpr=(0, 4, 0), knl=(2, 0, 0), knr=(2, 0, 0), anl=(0, 0, 0), anr=(0, 0, 0), shl=(-8, 44, 0), shr=(-8, -44, 0), ell=(-20, 0, 0), elr=(-20, 0, 0), head=(26, 0, 0))); p(1448, dict(at=(0, -.52, 0), waist=(-4, 5, 0), head=(22, -6, 0), shl=(-8, 62, 0), shr=(-8, -34, 0)))
    for f in range(1452, far + 1, 2): # short, unsure steps; then it has it
        t = (f - 1452) / (far - 1452); k = smooth(.1, .6, t); a = 2.75 * math.tau * t; s = math.sin(a) * smooth(1, .9, t) * lerp(.62, 1, k); w = 24 * s; go = smooth(-.08, 1.0, t) * 1.0; go = (go - smooth(-.08, 1.0, 0)) / (1 - smooth(-.08, 1.0, 0))
        p(f, dict(at=(lerp(0, .46, smooth(.2, 1, t)), lerp(-.52, -3.62, go), 0), hpl=(-w, -2, 0), hpr=(w, 2, 0), knl=(6 + 34 * max(0, math.cos(a)) * smooth(1, .92, t), 0, 0), knr=(6 + 34 * max(0, -math.cos(a)) * smooth(1, .92, t), 0, 0), anl=(.3 * w, 0, 0), anr=(-.3 * w, 0, 0), shl=(w * .9 * k, lerp(48, 9, k), 0), shr=(-w * .9 * k, -lerp(48, 9, k), 0), ell=(-22, 0, 0), elr=(-22, 0, 0), waist=(lerp(0, 4, k), lerp(4, 0, k) * math.sin(a), 5 * s), head=(lerp(26, 0, k), 0, -14 * smooth(.6, 1, t)), sink=.022 + .02 * math.cos(2 * a) * smooth(1, .92, t)))
    bend = (17, 0, -12); at = (.46, -3.62, 0); p(1530, dict(at=at, waist=bend, head=(10, 0, -16), sink=.01, hpl=(0, -2, 0), hpr=(0, 2, 0), knl=(3, 0, 0), knr=(3, 0, 0), shr=(-6, -9, 0), elr=(-24, 0, 0), shl=(0, 9, 0), ell=(-22, 0, 0))); p(1542, dict(waist=bend, **reach("l", (-.15, -3.97, 1.05), bend, at, start=(-30, 0, 0, -40), tip=.14))); p(1552, dict(head=(12, 8, -40))); p(1566, dict(head=(12, 8, -40))); p(1578, dict(head=(12, 0, -14)))
    # Both of us, on the way out. (Nobody is looking when it sits back down.)
    p(1690, dict(waist=bend, head=(12, 0, -14), at=at, sink=.01)); p(1692, dict(at=SEAT, waist=(0, 0, 0), head=(-6, 0, 0), yaw=0, sink=0, **SIT, **LAP)); p(1812, dict(head=(-6, 0, 0), waist=(0, 0, 0))); p(1830, dict(head=(-6, 6, -52), waist=(0, 0, -8))); p(1856, dict(head=(-6, 6, -52), waist=(0, 0, -8), **LAP)); p(1880, dict(head=(-14, 0, 0), waist=(-4, 0, 0))); p(END, dict(head=(-16, 0, 0), waist=(-5, 0, 0)))
    for i, f in enumerate([*range(262, 420, 13), *range(560, 700, 13), *range(800, 1300, 13)]): w = 4 * math.sin(i * 1.3); p(f, dict(knl=(66 + w, 0, 0), knr=(66 - w, 0, 0)))
    for i, f in enumerate(range(1720, END, 14)): w = 12 * math.sin(i * 1.1); p(f, dict(knl=(60 + w, 0, 0), knr=(60 - w, 0, 0)))
    wide, shut, soft = (.96, .95), (.03, .04), (.66, .8)
    for f, (a, b) in ((0, (.08, .1)), (30, (.08, .1)), (50, soft), (64, wide), (88, wide), (91, shut), (95, wide), (168, wide), (172, (.3, .4)), (175, wide), (180, (.4, .5)), (192, (.5, .5)), (206, shut), (330, shut), (336, (.3, .3)), (348, shut), (422, shut), (432, soft), (450, (.5, .66)), (526, (.5, .66)), (542, (.2, .3)), (640, shut), (662, (1, 1)), (706, wide), (720, soft), (762, soft), (770, wide), (806, wide), (858, (.6, .9)), (886, (.6, .9)), (896, (1, 1)), (1046, wide), (1050, shut), (1054, wide), (1204, wide), (1212, soft), (1300, soft), (1310, wide), (1388, wide), (1392, shut), (1396, wide), (1440, (.8, .8)), (1500, wide), (1552, wide), (1556, shut), (1560, wide), (END, wide)): r.lids(a, b, f)
    for s in "lr":
        for f, c in ((0, .35), (150, .35), (156, .1), (178, .5), (204, .25), (440, .25), (842, .25), (850, .7), (900, .7), (910, .3), (1410, .3), (1416, .1), (1440, .35), (1536, .35), (1544, .62), (1690, .62), (1692, .4)): r.hand(s, c, f)
    for f, c, q in ((440, .25, False), (449, .85, True), (524, .85, True), (538, .3, False), (724, .3, False), (734, .42, False), (753, .42, False), (766, .2, False), (780, .3, False), (1198, .3, False), (1210, .9, True), (1302, .9, True), (1314, .3, False)): r.hand("r", c, f, q)
    # Its eye, and what colour history has made it.
    r.shine((0, 0), (28, 0), (31, 5), (33, .6), (39, 8), (42, 3), (54, 16), (168, 16), (171, 2), (174, 14), (178, 2), (184, 8), (190, 1), (196, 4), (206, 0), (330, 0), (336, 2), (350, 0), (420, 0), (426, 5), (440, 16), (528, 14), (544, 3), (560, 0), (634, 0), (646, 5), (664, 26), (900, 20), (934, 26), (END, 20)); e = r.glow.node_tree.nodes["Principled BSDF"].inputs["Emission Color"]
    for f, c in ((0, (1, .32, .05)), (400, (1, .32, .05)), (418, (.25, .5, 1)), (556, (.25, .5, 1)), (600, (.42, 1, .10)), (704, (.42, 1, .10)), (740, (.3, .75, 1)), (800, (.3, .75, 1)), (860, (1, .72, .30)), (912, (1, .72, .30)), (934, (.75, .95, 1)), (1180, (.75, .95, 1)), (1210, (1, .42, .10)), (END, (1, .40, .09))): e.default_value = (*[v ** 1.9 for v in c], 1); e.keyframe_insert("default_value", frame=f)
    return r


# --- the places --------------------------------------------------------------
@place(0, 450)
def show(car, r):
    with group():
        box((15, 9.5, .2), mat("stage", (.14, .055, .022), .3, dirt=.5, scale=1.4, coat=.25), (0, -.6, -.125), bevel=.02); C = mat("curtain", (.34, .012, .014), .72, scale=3, dirt=.4); n = 420; pts = []
        for i in range(n + 1): x = (i / n - .5) * 15; y = 3.4 + .16 * math.sin(i * .42) + .06 * math.sin(i * .91); pts += [(x, y, 0), (x, y - .03, 7)]
        me = bpy.data.meshes.new("curtain"); me.from_pydata(pts, [], [(i * 2, i * 2 + 2, i * 2 + 3, i * 2 + 1) for i in range(n)]); give(me, C); g = mat("gilt", (.40, .25, .08), .4, .8, dirt=.6)
        for x in (-7.4, 7.4): box((.5, .6, 7), g, (x, 3.1, 3.4), bevel=.05)
        box((15.4, .7, .6), g, (0, 3.1, 6.6), bevel=.05); text("U.S. NAVY PRESENTS", glow("neon", (.35, .6, 1), 7), .30, (0, 3.0, 4.35), deep=.02, font=FONT)
        for i, (w, x) in enumerate(zip(LETTERS, (-2.75, -.95, .70, 2.52))):
            f, o = 66 + i * 11, 176 + i * 8; sign(w, (x, 2.9, 3.55), .66, [(0, 0), (f, 0), (f + 2, 5), (f + 5, 2.2), (o, 2.2), (o + 1, .3), (o + 3, 1.2), (o + 5, 0)]); l = lamp('AREA', (x, 2.5, 3.6), (x, .3, .8), 0, (1, .6, .25), 1.2); key(l.data, "energy", (0, 0), (f, 0), (f + 3, 70), (o, 70), (o + 5, 0))
        for x in (-3.4, 3.4):
            s, p_ = shaft((x * 1.3, -2.4, 6.6), (0, -.1, .7), 1.0, WARM, 0); l = lamp('SPOT', (x * 1.3, -2.4, 6.6), (0, -.2, 1.2), 0, (1, .88, .70), .15, 20, .25); key(l.data, "energy", (0, 0), (46, 0), (54, 1300), (188, 1300), (206, 150), (222, 0))
            for f, v in ((0, 0), (46, 0), (54, .32), (188, .32), (206, .06), (222, 0)): p_.default_value = v; p_.keyframe_insert("default_value", frame=f)
        l = lamp('AREA', (0, 2.8, 6), (0, 0, 1), 200, (1, .4, .3), 3); key(l.data, "energy", (0, 10), (50, 10), (70, 190), (196, 190), (216, 14)); H = mat("people", (.012, .010, .012), .85); R = random.Random(8)
        for row in range(5):
            for i in range(17):
                x = (i - 8) * .68 + R.uniform(-.1, .1) + (row % 2) * .3; y = -3.0 - row * .8
                if abs(x) < .75: continue
                k = R.uniform(-.07, .07); ball(.115, H, (x, y, 1.42 + k), squash=(1, 1, 1.22)); ball(.24, H, (x, y, 1.08 + k), squash=(1, .6, .95)); box((.36, .2, 1), H, (x, y, .5), bevel=.05); R.random() < .4 and lathe([(.19, .0), (.19, .012), (.115, .02), (.105, .12), (0, .13)], H, (x, y, 1.49 + k), sides=24)
        bits(140, lambda R: (R.uniform(-3, 3), R.uniform(-1.3, 2), R.uniform(.4, 5)), .006, glow("mote", WARM, 3), sway=.10, frames=300)
        smoke((.18, -.42, 1.35), 46, 9, 170, (1, .5, .15), 2.2, .010); mat("spark", (1, .5, .1))
    l = lamp('POINT', (.2, -.6, 1.3), power=0, colour=(1, .6, .25), size=.04); key(l.data, "energy", (0, 0), (169, 0), (171, 60), (174, 4), (176, 30), (184, 0))

PINE = lambda R, h: [p for t in range(7) for p in ((h * .21 * (1 - t / 7) ** .8 * R.uniform(.85, 1.1), h * (.08 + t * .125)), (h * .07 * (1 - t / 7.5), h * (.23 + t * .118)))] + [(0, h)]
@place(200, 660)
def snow(car, r):
    a, b = X(238) + 4, X(425); S = mat("snow", (.72, .80, .92), .75, bump=.25, scale=1.1); ground(S, a, b + 4, -26, 40, -.02, .55); R = random.Random(2); P = mat("pine", (.012, .02, .024), .9); Wt = mat("pinesnow", (.55, .63, .76), .8); kinds = [lathe(PINE(R, 5), P, (0, 0, -90), sides=13) for _ in range(4)]
    for i in range(260):
        x, y = R.uniform(a + 3, b), R.choice((R.uniform(5, 34), R.uniform(6, 12), R.uniform(-24, -13))); k = R.uniform(.6, 1.7); o = copy(R.choice(kinds), (x, y, -.1), (k, k, k)); o.rotation_euler.z = R.uniform(0, 6)
    for w, f, y, z, t in zip(LETTERS, (276, 300, 326, 352), (3.1, 3.6, 3.0, 3.4), (.45, .30, .38, .26), ((84, 12, 12), (74, -16, -14), (62, 10, 18), (70, 9, -20))): sign(w, (X(f), y, z), 1.05, [(0, 0)], t, True)
    for i in range(4): x = a + 6 + i * 11; lathe([(.07, 0), (.05, 6)], mat("pole", (.03, .035, .04), .5), (x, 3.9 + (i % 2) * .2, 0)); [(box((.07, 1.5, .09), mat('pole'), (x, 3.9 + (i % 2) * .2, z), bevel=0), [ball(.045, mat('pole'), (x, 3.9 + (i % 2) * .2 + q * .32, z + .1)) for q in (-2, -1, 1, 2)]) for z in (5.1, 5.6)]
    lamp('SUN', (6, 10, 8), (0, 0, 0), .9, (.50, .66, 1), 6); fog(.020, (b - a - 4, 62, 12), ((a + b) / 2 + 6, 6, 4.5), (.75, .85, 1), .2)
    bits(1500, lambda R: (R.uniform(-9, 9), R.uniform(-6, 8), R.uniform(0, 7) + 2), .013, mat("flake", (.9, .95, 1), .6, glow=.35), fall=(-1.2, 0, -.55), sway=.25, frames=END) if 0 else None
    # The snow is carried with us, or there would have to be a county of it.
    me = bpy.data.meshes.new("flake"); bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=1, radius=1); bm.to_mesh(me); bm.free(); me.materials.append(mat("flake", (.9, .95, 1), .6, glow=.35)); R = random.Random(3); f0, f1 = 214, 432
    for _ in range(1500):
        o = bpy.data.objects.new("flake", me); bpy.context.collection.objects.link(o); y, z, s, g0 = R.uniform(-7.5, 8), R.uniform(0, 7), .013 * R.uniform(.5, 1.5), R.uniform(0, 50); x, vz = R.uniform(0, 22), R.uniform(.5, .9)
        life = 60
        for n in range(5): # fall for a while, then start again at the top
            s0 = f0 + int(g0) - 50 + n * life; e = s0 + life - 1; px = X(max(0, s0 + 26)) - 9 + (x * (n + 1) * 1.7) % 20
            for q, t in ((s0, 0), (e, life / FPS)): o.location = (px - .5 * t, y, z + 1.2 - vz * t); o.keyframe_insert("location", frame=q); 
            for q, k in ((s0, 0), (s0 + 5, s), (e - 5, s), (e, 0)): k = k if f0 + 12 < q < f1 else 0; o.scale = (k, k, k); o.keyframe_insert("scale", frame=q)
        for c in curves_of(o):
            for k in c.keyframe_points: k.interpolation = 'LINEAR'
    for j, at, sq in ((r.J["shl"], (0, 0, .105), (1, .9, .34)), (r.J["shr"], (0, 0, .105), (1, .9, .34)), (r.J["head"], (0, .0, .325), (1.7, 1.3, .42)), (car, (.82, .22, DECK + .35), (3.0, 2.8, .7)), (car, (-.5, .75, DECK + .01), (5, 4.6, .8)), (car, (-3, .45, DECK + .0), (9.5, 7, 1.0)), (car, (-6, .45, DECK + .0), (9.5, 7, .9))):
        o = ball(.105, S, at, j); 
        for f, k in ((0, 0), (252, .01), (380, 1), (432, 1), (446, .5 if j is car else 0), (470, 0)): o.scale = [v * k for v in sq]; o.keyframe_insert("scale", frame=f)

KNOCK = [(452 + i * 9) for i in range(8)]
@place(200, 690)
def chess_(car, r):
    a, b = X(398), X(548); A, B = mat("sqa", (.55, .55, .56), .10, coat=.6, dirt=.12, scale=.6), mat("sqb", (.012, .013, .016), .07, coat=.6); S = 1.7; R = random.Random(5); la, lb = [], []
    for i in range(int((a - 6) / S), int((b + 6) / S)):
        for j in range(-8, 16):
            x, y = i * S, .45 + j * S; edge = min(x - a, b - x) + R.uniform(-3, 3)
            if edge < 0: continue
            (la if (i + j) % 2 else lb).append(((S - .012, S - .012, .1), (x, y, -.075 - .2 * (1 - smooth(0, 5, edge)))))
    many("", A, la); many("", B, lb); Wh, Bl = mat("ivory", (.62, .55, .43), .16, coat=.7, dirt=.2, scale=1.2), mat("ebony", (.010, .010, .012), .10, coat=.8)
    # A line of them, each knocking down the next, keeping up with the train.
    v = 9 * along(SPEED, 490) / FPS
    for i, f in enumerate(KNOCK):
        king = i == 7; k = 2.5 if king else 1.75 + .06 * i; x = X(KNOCK[0]) + 1.3 + i * v; h = empty((x + .42 * k, 3.7, -.02)); piece("king" if king else ("pawn", "rook")[i % 2], Wh, (-.42 * k, 0, 0), k, h); down = 86 if king else 58; t = [(0, 0), (f, 0), (f + 5, 9), (f + 10, 26), (f + 15, 47), (f + 18, down), (f + 21, down - 4), (f + 24, down)]
        if king: t = [(0, 0), (f, 0), (f + 8, 5), (f + 16, 18), (f + 24, 44), (f + 30, 82), (f + 33, 78), (f + 36, 82)]
        for q, d in t: h.rotation_euler.y = rad(d); h.keyframe_insert("rotation_euler", frame=q)
    x = X(KNOCK[7]) + 6; smoke((x, 3.4, .05), 150, 3, KNOCK[7] + 30, (.7, .68, .62), 4, .025); R = random.Random(4)
    for i in range(26): x, y = R.uniform(a + 2, b - 2), R.choice((R.uniform(9, 24), R.uniform(-13, -9))); piece(R.choice(("pawn", "rook", "king")), R.choice((Wh, Bl)), (x, y, -.02), R.uniform(1.5, 2.4))
    logo("ibm", glow("ibm", (.05, .22, 1), 2.0), 12, (X(492) - 2, 19, 6.4), (90, 0, 0), deep=.4)
    for f in (425, 470, 515): lamp('AREA', (X(f), 13, 7), (X(f), 2, .5), 1900, (.16, .40, 1), 7, tall=3); lamp('SPOT', (X(f), -5, 9), (X(f) + 1, 3.2, 1.6), 1900, (1, .92, .82), .4, 50, .7)

@place(200, 720)
def tunnel(car, r):
    a, b = X(552), X(652); L = mat("lining", (.055, .052, .05), .7, dirt=.8, scale=.9, bump=.4); n = 26; R0 = 3.1; pts, faces = [], []; xs = [a + (b - a) * i / 40 for i in range(41)]; arc = [(R0 * math.cos(rad(-14 + 208 * j / n)) + .45, R0 * math.sin(rad(-14 + 208 * j / n)) + .75) for j in range(n + 1)]
    for x in xs: pts += [(x, y, z) for y, z in arc]
    m = n + 1; me = bpy.data.meshes.new("bore"); me.from_pydata(pts, [], [(i * m + j, (i + 1) * m + j, (i + 1) * m + j + 1, i * m + j + 1) for i in range(40) for j in range(n)]); give(me, L)
    for i in range(int((b - a) / 2.4) + 1): # ribs
        x = a + i * 2.4; o = tube([(x, y * .985 + .007, z * .985) for y, z in arc], .07, mat("iron"))
        if i % 3 == 1: box((.5, .08, .10), glow("tl", (1, .62, .30), 9), (x + 1.2, 3.05, 2.55), bevel=.01); dull(lamp('AREA', (x + 1.2, 2.85, 2.5), (x + 1.2, .2, 1.1), 46, (1, .62, .32), .5), .1)
        if i % 3 == 2: dull(lamp('AREA', (x + 1.2, -2.1, 2.4), (x + 1.2, .2, 1.2), 26, (.45, .60, 1), .5), .1)
    Bk = mat("brick", (.09, .05, .035), .8, dirt=.6, scale=2.4, bump=.3)
    for x in (a, b): # the two mouths, in a hillside
        q = [(x + s, y, z) for s in (-.3, .3) for y, z in arc] + [(x + s, y * 1.0 + (y - .45) * 5, .75 + (z - .75) * (1.6 if z > .75 else 1) + (5 if z > .75 else 0)) for s in (-.3, .3) for y, z in arc]; me = bpy.data.meshes.new("mouth"); me.from_pydata(q, [], [(k * m + j, k * m + j + 1, (k + 2) * m + j + 1, (k + 2) * m + j) for k in (0, 1) for j in range(n)] + [(j, j + 1, m + j + 1, m + j) for j in range(n)]); give(me, Bk)
    box((b - a, 6, .1), mat("bed", (.03, .028, .026), .8, dirt=.6), ((a + b) / 2, .45, -.09), bevel=0)
    # The two cards come down the tunnel after it, and go in.
CARDS = ((.24, 599, -1), (.48, 615, 1))
def cards(r):
    for z, f, s in CARDS:
        h = card((0, 0, 0), r.J["waist"]); h.rotation_euler = (0, 0, math.pi); h.scale = (.9, .9, .9); key(h, "location", (0, (-5.2, 1.6 + s * .4, z + 1.2)), (f - 44, (-5.2, 1.6 + s * .4, z + 1.2)), (f - 14, (s * .10, 1.35, z + .10)), (f - 7, (0, 1.05, z)), (f, (0, .40, z))); seen([h, *h.children_recursive], f - 44, END + 90)

def towers(x0, x1, y, z, tall, n, seed, name):
    R = random.Random(seed); solid, lights = [], [[], [], []]
    for i in range(n):
        w, h = R.uniform(1.6, 4), R.uniform(.25, 1) ** 1.6 * tall + 2; x = x0 + (x1 - x0) * i / n + R.uniform(-.8, .8); yy = y + R.uniform(0, 16); solid.append(((w, w, h), (x, yy, z + h / 2)))
        for _ in range(int(h * w * 1.7)): R.choice(lights).append(((.18, .03, .28), (x + R.uniform(-.45, .45) * w, yy - w / 2 - .015, z + R.uniform(.03, .97) * h)))
    many("", mat("bld", (.018, .022, .035), .35, .2), solid, name); [many("", glow(f"w{i}", c, p), q) for i, (c, p, q) in enumerate(((((1, .72, .38), 5, lights[0]), ((.65, .82, 1), 4, lights[1]), ((1, .5, .25), 3, lights[2]))))]
def stone(car, r):
    # 2016: a board on the crate, and one stone.
    with group((.80, .22, DECK + .34), parent=car) as g:
        s = .030; box((s * 19.6, s * 19.6, .06), mat("kaya", (.52, .30, .11), .34, dirt=.35, scale=1.4, coat=.35, bump=.06), (0, 0, .03), bevel=.006); L = mat("lineb", (.02, .012, .006), .7); many("", L, [((.0014, s * 18, .0008), ((i - 9) * s, 0, .0602)) for i in range(19)] + [((s * 18, .0014, .0008), (0, (i - 9) * s, .0602)) for i in range(19)]); Wh, Bl = mat("shell", (.80, .78, .72), .14, coat=.8), mat("slate", (.010, .010, .012), .22, coat=.4); disc = [(.0142 * math.cos(q), .0065 * math.sin(q)) for q in [rad(-90 + i * 15) for i in range(13)]]
        for i, j, w in [(3, 3, 1), (15, 3, 0), (3, 15, 0), (16, 15, 1), (15, 16, 0), (13, 16, 1), (2, 12, 1), (5, 16, 0), (2, 9, 0), (3, 5, 1), (5, 2, 0), (12, 2, 1), (16, 5, 0), (16, 8, 1), (13, 15, 0), (12, 15, 1), (9, 16, 0), (15, 11, 0), (16, 12, 1), (17, 13, 0), (14, 13, 1), (7, 5, 0), (6, 6, 1), (4, 10, 0), (6, 12, 1), (12, 7, 1), (13, 5, 0)]: lathe(disc, Wh if w else Bl, ((i - 9) * s, (j - 9) * s, .0665), sides=28)
        st = lathe(disc, Bl, (0, -.20, .0665), sides=40); P = V((0, -.20, .0665))
    seen(g.all, 640, END + 90)
    # In its fingers until it is on the board.
    for f, u in ((0, .20), (734, .20), (746, .12), (753, 0)): st.location = P + V((0, -.05 * u, u)); st.keyframe_insert("location", frame=f)
    seen([st], 730, END + 90)
    for i in range(3): # what the move does to everybody else
        g_ = bpy.data.materials.new("wave"); g_.use_nodes = True; q = g_.node_tree.nodes["Principled BSDF"]; q.inputs["Base Color"].default_value = (0, 0, 0, 1); q.inputs["Emission Color"].default_value = (.12, .42, 1, 1); e = q.inputs["Emission Strength"]; w = lathe([(.985, 0), (1, .002), (1.015, 0)], g_, (.80, .02, DECK + .402), parent=car, sides=128, caps=False); f0 = 753 + i * 6
        for f, k, v in ((0, .001, 0), (f0, .01, 9), (f0 + 10, .6, 7), (f0 + 44, 46, 0)): w.scale = (k, k, 1); w.keyframe_insert("scale", frame=f); e.default_value = v; e.keyframe_insert("default_value", frame=f)

@place(562, 1400)
def city(car, r):
    """A long bridge at dusk, with Toronto across the water: AlexNet's city."""
    a, b = X(652) - 1, X(920); D, S = mat("girder", (.035, .036, .042), .45, .7, dirt=.5), mat("deckb", (.05, .048, .05), .6, dirt=.6)
    box((b - a + 14, 4.2, .3), S, ((a + b) / 2, .45, -.20), bevel=0); box((420, 320, .1), mat("water", (.006, .010, .022), .07, coat=.3, bump=.04, scale=.5), ((a + b) / 2, 90, -9), bevel=0); many("", D, [((b - a + 14, .08, .08), ((a + b) / 2, y, z)) for y in (2.45, -1.65) for z in (.35, .02)]); many("", D, [((.07, .07, .7), (a + i * 1.6, y, .05)) for i in range(int((b - a) / 1.6) + 6) for y in (2.45, -1.65)])
    for i in range(int((b - a) / 11) + 1): x = a + 5 + i * 11; box((1.1, 2.4, 10), D, (x, .45, -5.3), bevel=.05); lathe([(.05, 0), (.035, 3.6)], D, (x, 2.5, 0)); ball(.075, glow("bl", (1, .72, .42), 30), (x, 2.3, 3.6)); lamp('POINT', (x, 2.2, 3.5), power=55, colour=(1, .70, .42), size=.08)
    towers(a - 60, b + 90, 44, -9, 25, 120, 7, "city"); T = mat("cn", (.16, .17, .19), .5); x = X(690) + 1
    with group((x, 46, -9)):
        lathe([(1.3, 0), (.55, 9), (.40, 19), (.40, 20.6), (1.5, 21.4), (1.75, 22.2), (1.5, 23), (.6, 23.6), (.34, 24.2), (.26, 27.5), (.48, 28), (.2, 28.4), (.08, 36)], T, sides=24); lathe([(1.78, 22), (1.78, 22.4)], glow("cnr", (1, .12, .10), 16), sides=24); lathe([(.43, 12), (.43, 19)], glow("cnb", (.5, .25, 1), 3), sides=24)
    l = lamp('POINT', (.80, .0, DECK + .48), power=0, colour=(.2, .5, 1), size=.03, ); l.parent = car; key(l.data, "energy", (0, 0), (752, 0), (755, 9), (790, 0)); x = X(772); logo("deepmind", glow("dm", (.06, .26, 1), 2.0), 5, (x + 1, 34, 11), deep=.3)

@place(562, 1100)
def paper(car, r):
    """2017. Eight lit windows, eight people, and what blows out of them."""
    x0 = X(846) + 2.5; B, W = mat("gblock", (.05, .052, .065), .6, dirt=.4), wood()
    with group((x0, 9.5, 0)):
        box((15, 5, 15), B, (0, 3.2, -1.2), bevel=.1); text("Google", glow("goog", (1, .96, .9), 2.6), 2.2, (0, .6, 7.6), deep=.12, font="/System/Library/Fonts/Supplemental/Arial Bold.ttf")
        for i in range(8):
            x, z = (i % 4 - 1.5) * 3.3, 1.2 + (i // 4) * 2.7; box((2.5, .06, 1.8), glow("room", (1, .50, .20), .75), (x, .67, z + .4), bevel=0); [box((.07, .14, 1.9), mat("girder", (.035, .036, .042), .45, .7), (x + q * 1.25, .62, z + .4), bevel=0) for q in (-1, 0, 1)]; k = (-1) ** i * .5; ball(.17, mat("people", (.012, .010, .012), .85), (x + k, .52, z + .52)); ball(.36, mat("people"), (x + k, .52, z + .0), squash=(1, .4, 1)); box((1.5, .1, .06), mat("people"), (x, .50, z - .26), bevel=0); box((.5, .04, .34), glow("scr", (.55, .72, 1), 3), (x - k * .8, .50, z + .02), bevel=0)
    for dx in (-5, 0, 5): lamp('AREA', (x0 + dx, 9.2, 3), (x0 + dx, 0, 1.3), 420, (1, .72, .42), 3)
    pw = mat("paperw", (.86, .84, .80), .75); ink = mat("ink", (.02, .02, .03), .6); R = random.Random(6); sheet = box((.42, .002, .56), pw, (0, 0, -90), bevel=0)
    for i in range(70):
        o = copy(sheet, (0, 0, 0)); f0 = 798 + int(R.uniform(0, 78)); y1, z1 = R.uniform(-2.2, 3.4), R.uniform(1.3, 4.4); T = R.uniform(44, 70); sx = x0 + R.uniform(-6, 6); 
        for q in range(0, 11): t = q / 10; f = f0 + t * T; o.location = (lerp(sx, X(f0 + T) - R.uniform(4, 9) if q == 10 else lerp(sx, X(f) - 1, t), t), lerp(9.6, y1, min(1, t * 1.5)) + .5 * math.sin(t * 9 + i), lerp(R.uniform(1.5, 5) if q == 0 else z1 + 1, z1, t) + .4 * math.sin(t * 7 + i * 2)); o.rotation_euler = (t * 7 + i, t * 4 + i * 2, t * 5); o.keyframe_insert("location", frame=f); o.keyframe_insert("rotation_euler", frame=f)
        seen([o], f0, int(f0 + T))
    # The one that matters.
    g = empty(parent=car, name="sheet"); box((.56, .003, .66), pw, parent=g, bevel=0)
    for back in (0, 1):
        q = empty((0, 0, 0), g); q.rotation_euler.z = math.pi * back; text("Attention Is\nAll You Need", ink, .074, (0, -.003, .19), parent=q, deep=0, font="/System/Library/Fonts/Supplemental/Times New Roman Bold.ttf"); [box((.38 * k, .001, .006), mat("grey", (.25, .23, .2), .8), (0, -.002, .08 - i * .022), parent=q, bevel=0) for i, k in enumerate((.5, .8, .6, 1, 1, .96, 1, 1, .9, 1, 1, .98, 1, .5))]
    H = V((0, -.70, 1.06))
    for f, p, t in ((800, (4, 7, 4), (200, 80, 200)), (818, (3.2, 2.2, 3.1), (120, 20, 150)), (834, (1.3, -1.2, 2.4), (30, -30, 60)), (846, (.2, -.95, 1.45), (-6, 10, 8)), (853, H, (-24, 0, 0)), (898, H, (-24, 0, 0)), (908, H + V((-.5, -.2, .55)), (30, 40, 30)), (924, (-5, -.8, 3.4), (190, 120, 90))): g.location = p; g.rotation_euler = [rad(v) for v in t]; g.keyframe_insert("location", frame=f); g.keyframe_insert("rotation_euler", frame=f)
    seen([g, *g.children_recursive], 800, 926); words = "attention is all you need query key value encoder decoder token head layer softmax embed translate sequence learn model context".split(); hot = glow("words", (1, .55, .16), 7)
    for i in range(40):
        o = text(words[i % len(words)], hot, R.uniform(.026, .046), deep=0, font=TYPE, parent=car); a = H + V((R.uniform(-.2, .2), .06 + R.uniform(-.05, .05), -.04 + R.uniform(-.25, .2))); f0 = 858 + i * .8; mid = a + V((R.uniform(-1, 1) * .75, -.42 - R.random() * .3, .30 + R.random() * .35)); end = V((0, -.42, 1.70))
        for f, p, k in ((0, a, 0), (f0, a, 0), (f0 + 4, a.lerp(mid, .3), 1), (f0 + 12, mid, 1.1), (f0 + 22, end, .12), (f0 + 23, end, 0)): o.location = p; o.scale = (k, k, k); o.keyframe_insert("location", frame=f); o.keyframe_insert("scale", frame=f)

def voice(r):
    k = bpy.data.materials.new("oa"); k.use_nodes = True; b = k.node_tree.nodes["Principled BSDF"]; b.inputs["Emission Color"].default_value = (.85, .97, 1, 1); e = b.inputs["Emission Strength"]; h = logo("openai", k, .150, (0, 0, .018), (0, 0, 0), r.plate, .010, .001); seen([h, *h.children_recursive], 920, 1190)
    for f, v in [(0, 0), (924, .1), (931, 1.6), (938, .7)] + [(944 + i * 8, 1.6 if i % 2 else .8) for i in range(12)] + [(1050, 1), (END, 1)]: e.default_value = v; e.keyframe_insert("default_value", frame=f)
@place(720, 1300)
def crowd(car, r):
    a, b = X(912) - 2, X(1056); ground(mat("ground", (.014, .016, .024), .5, dirt=.3), a - 16, b + 26, -70, 90, -.03, 0, cell=3); H = mat("people", (.012, .010, .012), .85); R = random.Random(12); body = ball(.22, H, (0, 50, -80), squash=(1, .62, 1.5)); head = ball(.115, H, (0, 50, -80)); leg = box((.34, .2, .9), H, (0, 50, -80)); ph = [glow(f"ph{i}", c, 16) for i, c in enumerate(((.75, .9, 1), (1, .86, .66), (.6, .8, 1)))]; phone = [box((.075, .012, .14), m, (0, 50, -80), bevel=0) for m in ph]
    for i in range(11000):
        side = -1 if i % 9 < 2 else 1; d = 2.6 + 60 * R.random() ** 1.9; x, y = R.uniform(a, b), .45 + side * d; near = d < 15; R.random(); z = R.uniform(-.1, .1); f = 930 + (abs(x - X(935)) * 1.4 + d * .6) + R.uniform(0, 10); 
        if (side < 0 and d < 4.2) or (near and i % 3): continue
        if near: copy(body, (x, y, 1.12 + z)); copy(head, (x, y, 1.58 + z)); copy(leg, (x, y, .45))
        if R.random() < (0 if side < 0 and d < 14 else .75 if near else .42):
            k = 1 + max(0, d - 15) * .02; o = copy(R.choice(phone), (x + .18, y - side * .12, 1.75 + z + R.uniform(0, .5)), (k, k, k)); top = o.location.z + .12
            if near: # they put them up as it speaks
                for q, s in ((0, 0), (f, 0), (f + 5, 1)): o.scale = (s, s, s); o.location.z = 1.1 + (top - 1.1) * s; o.keyframe_insert("scale", frame=q); o.keyframe_insert("location", frame=q)
            else: seen([o], int(f), END + 90)
    x = X(1002)
    for dx, col in ((-16, (.35, .6, 1)), (16, (.35, .6, 1)), (-7, (.7, .85, 1)), (7, (.7, .85, 1))): shaft((x + dx * 1.7, 18, 30), (x + dx * .3, 3, 1), 2.2, col, .24)
    logo("openai", glow("oab", (.62, .82, 1), 2.4), 8.5, (x, 26, 8.6), deep=.5); lamp('AREA', (x, 17, 9), (x, -5, 0), 8000, (.35, .6, 1), 9)
    for i in range(4):
        g = bpy.data.materials.new("wave"); g.use_nodes = True; q = g.node_tree.nodes["Principled BSDF"]; q.inputs["Base Color"].default_value = (0, 0, 0, 1); q.inputs["Emission Color"].default_value = (.45, .8, 1, 1); s_ = q.inputs["Emission Strength"]; w = lathe([(.992, 0), (1, .0), (1, .01), (.992, .01)], g, (0, -.15, 1.36), parent=car, sides=128, caps=False); f0 = 931 + i * 18
        for f, z, v in ((0, .01, 0), (f0, .2, 3), (f0 + 44, 50, 0)): w.scale = (z, z, 1 + z * .3); w.keyframe_insert("scale", frame=f); s_.default_value = v; s_.keyframe_insert("default_value", frame=f)

# Llama, Claude, Qwen, Mistral, Gemini, DeepSeek: when each draws level, and where it settles.
SLOTS = ((3.6, 2.6), (3.6, -2.9), (6.6, 4.4), (6.6, -.6), (9.6, 1.6), (9.6, 10.2)); LEVEL = [1076 + i * 16 for i in range(6)]
@place(990, 1860)
def rivals(car, r):
    a, b = X(1046), X(1225); ground(mat("wetp", (.012, .013, .018), .14, dirt=.35, scale=.5, coat=.5), a - 40, b + 60, -40, 60, -.04, 0, cell=4)
    for y in (3.6, 6.6, 9.6): track(a - 40, b + 60, y + .0)
    for (name, paint, light), (y, x1), f in zip(TEAM, SLOTS, LEVEL):
        i = LEVEL.index(f); h = empty(parent=car, name="rival")
        for q, x in ((0, -34), (f - 40, -34), (f - 14, -9), (f, x1 - 1.4), (f + 14, x1 + .5), (f + 30, x1), (1196, x1 + 1), (1262, x1 + 70)): h.location = (x, y - .45, 0); h.keyframe_insert("location", frame=q)
        with group(parent=h) as g:
            D, G = mat("iron"), glow("strip" + name, light, 5); box((2.4, 1.3, .16), mat("hull" + name, paint, .25, .3, coat=.6, dirt=.1), (0, .45, DECK - .08), bevel=.05); box((2.3, .02, .03), G, (0, -.21, DECK - .10), bevel=0); box((2.0, 1.0, .2), D, (0, .45, DECK - .26), bevel=.03); [lathe([(0, -.04), (.22, -.04), (.22, .04), (0, .04)], mat("steel"), (q, w, .29), (90, 0, 0), sides=30) for q in (-.75, .75) for w in (-.17, 1.07)]
            r2 = Robot("new", (0, .1, DECK + .0), 0, 1, eye=light, paint=paint, second=tuple(.35 * v + .4 for v in light), tag=name, power=20); logo(name, neon("lg" + name, light), .150, (0, 0, .018), (0, 0, 0), r2.plate, .012, .001); r2.lids(.8, .85)
            stance = [dict(shl=(6, 26, 0), shr=(6, -26, 0), ell=(-34, 0, 0), elr=(-34, 0, 0), hpl=(0, 9, 0), hpr=(0, -9, 0)), dict(shl=(-24, 14, 0), shr=(-24, -14, 0), ell=(-100, 0, 40), elr=(-100, 0, -40)), dict(shl=(4, 22, 0), shr=(-10, -128, 0), ell=(-40, 0, 0), elr=(-30, 0, 0))][i % 3]
            r2.pose(f - 40, dict(yaw=60, waist=(16, 0, 0), head=(-10, 0, 0), knl=(24, 0, 0), knr=(24, 0, 0), hpl=(-14, 6, 0), hpr=(-14, -6, 0), shl=(20, 20, 0), shr=(20, -20, 0), ell=(-40, 0, 0), elr=(-40, 0, 0))); r2.pose(f - 8, dict(yaw=60, waist=(16, 0, 0), knl=(24, 0, 0), knr=(24, 0, 0), hpl=(-14, 6, 0), hpr=(-14, -6, 0))); r2.pose(f + 8, dict(yaw=8, waist=(0, 0, 0), head=(-3, 0, 8), knl=(2, 0, 0), knr=(2, 0, 0), hpl=(0, 5, 0), hpr=(0, -5, 0), shl=(4, 20, 0), shr=(4, -20, 0))); r2.pose(f + 20, stance)
            lamp('AREA', (.8, -1.6, 2.7), (0, .1, 1.7), 75, tuple(.45 + .55 * v for v in light), .8); lamp('AREA', (-.6, 1.7, 2.8), (0, .1, 1.6), 150, light, .8)
        seen(g.all, f - 41, 1260)
    R = random.Random(4); many("", glow("far", (.8, .5, .3), 5), [((.25, .05, .12), (R.uniform(a - 80, X(1385) + 140), R.uniform(70, 110), R.uniform(0, 1.6))) for _ in range(500)])

LINE = "> build me an app     import SwiftUI   @main struct NewApp: App { var body: some Scene { WindowGroup { ContentView() } } }   Build succeeded."
@place(1100, 1560)
def write(car, r):
    """It holds out a finger and the train does the rest: words, left on the air behind it."""
    ground(mat("wetp", (.012, .013, .018), .14, dirt=.35, scale=.5, coat=.5), X(1190) - 60, X(1385) + 60, -40, 60, -.055, 0, cell=4); size = .36; w = .160; x0, hot = X(1212) + .52, [glow("ink" + str(i), c, 4) for i, c in enumerate(((1, .95, .85), (1, .50, .16), (.45, .72, 1)))]; n = 0
    for i, ch in enumerate(LINE):
        x = x0 + i * w; f = next((q for q in range(1212, 1340) if X(q) + .52 >= x), None)
        if f is None or f > 1302: break
        if ch == " ": continue
        o = text(ch, hot[0 if i < 18 else (2 if ch in "{}()@:." else 1)], size, (x, -.70, 1.14), deep=.012, font=TYPE); seen([o], 1200, 1400)
        for q, k in ((0, 0), (f - 1, 0), (f + 1, 1.35), (f + 5, 1)): o.scale = (k, k, k); o.keyframe_insert("scale", frame=q)
    l = lamp('POINT', (.52, -.84, 1.18), power=0, colour=(1, .55, .2), size=.05); l.parent = car; key(l.data, "energy", (0, 0), (1210, 0), (1214, 9), (1300, 9), (1306, 0))
    s = ball(.016, glow("nib", (1, .7, .35), 60), (.52, -.70, 1.12), car); seen([s], 1210, 1303)

@place(1040, 1870)
def halt(car, r):
    """The end of the line: my desk."""
    x = X(1385)
    with group((x, 0, 0)) as all_:
        F = mat("flw", (.13, .07, .036), .38, dirt=.5, coat=.2); [box((.38, 7.4, .08), F, (-3.6 + i * .39, -4.35, -.045), bevel=.006) for i in range(20)]; box((7.8, .16, 3.6), mat("wallm", (.055, .06, .085), .85, dirt=.4, scale=.9), (0, -6.6, 1.7), bevel=.01); box((.16, 3.6, 3.6), mat("wallm"), (3.95, -4.9, 1.7), bevel=.01)
        ground(mat("grassy", (.012, .017, .016), .95, bump=.5, scale=5), -60, 60, -50, 60, -.26, .12, cell=1.2)
        with group((-.30, -4.05, 0)):
            W = wood(); box((2.4, .95, .06), W, (0, -.62, .72), bevel=.012); [box((.07, .07, .70), W, (q * 1.1, -.62 + s * .38, .35), bevel=.005) for q in (-1, 1) for s in (-1, 1)]; box((1.5, .06, 1.1), glow("night", (.030, .055, .16), 1.2), (1.05, -2.44, 2.0), bevel=0); K = mat("frame", (.12, .11, .10), .5); [box((1.62, .10, .06), K, (1.05, -2.40, z), bevel=.008) for z in (1.44, 2.0, 2.56)]; [box((.06, .10, 1.15), K, (q, -2.40, 2.0), bevel=.008) for q in (.28, 1.05, 1.82)]
            lt = empty((-.08, -.62, .755)); lt.rotation_euler.z = rad(180); A = mat("alu", (.55, .56, .58), .3, 1.0); box((.36, .25, .016), A, (0, 0, .008), parent=lt, bevel=.006); lid = empty((0, .125, .016), lt); lid.rotation_euler.x = rad(-14); box((.36, .010, .24), A, (0, .006, .12), parent=lid, bevel=.004)
            s = screen((0, -.001, .123), (0, 0, 0), .345, .222, ["> i don't know swift.", "> can you help me build", "  an app?", "", "Yes. Let's start small.", "What should it do?"], 0, 0, parent=lid, size=.030)
            for i, o in enumerate([o for o in s.children if o.type == 'FONT']):
                o.animation_data_clear(); a_ = (1470, 1484, 1496, 1510, 1544, 1556)[i]
                for f, k in ((0, 0), (a_, 0), (a_ + 1, 1)): o.scale = (k, k, k); o.keyframe_insert("scale", frame=f)
            me_ = person((-.08, .02, 0), 0); box((.44, .44, .05), mat("dark"), (-.08, .10, .38), bevel=.02); lathe([(.03, 0), (.03, .38)], mat("dark"), (-.08, .10, 0)); desk_lamp((-.72, -.78, .75), (-.15, -.52, .76), 34); lamp('AREA', (-.08, -.66, .95), (-.08, .1, 1.15), 9, (.55, .75, 1), .3); lathe([(0, 0), (.036, 0), (.040, .01), (.040, .09), (.034, .09), (.034, .02), (0, .02)], mat("mug", (.62, .16, .06), .3, coat=.5), (-.42, -.42, .75)); [box((.15, .21, .025), mat(f"bk{i}", c_, .6), (.62, -.88, .765 + i * .026), (0, 0, 6 * i - 8), bevel=.003) for i, c_ in enumerate(((.5, .12, .04), (.06, .12, .2), (.4, .36, .26)))]
        seen([me_, *me_.children_recursive], 1200, 1692)
        lamp('AREA', (2.6, -1.6, 3.0), (.2, -2.2, 1.0), 95, (1, .72, .45), 1.2); lamp('AREA', (-3.2, -2.0, 3.0), (0, -3, 1.1), 70, (.42, .56, 1), 1.2); lamp('AREA', (2.6, -5.6, 2.6), (.4, -3.9, 1.3), 50, (.38, .52, 1), 1)
        # What we made: out of the laptop, over our heads and on to the train.
        for i, (name, col) in enumerate(ICONS):
            land = 1608 + i * 24; t = tile(name, (0, 0, 0), 1.85); f_ = [o for o in t.children if o.name.startswith("face")][0]; b_ = copy(f_, (0, 0, 0)); b_.parent = t; b_.rotation_euler.z = math.pi; end = V((-GAP * (i + 1), .45, DECK)); src = V((-.38, -4.72, .95)); p0 = land - 34
            for q in range(0, 35, 2): u = q / 34; k = smooth(0, .8, u); t.location = src.lerp(end, u ** 1.15) + V((0, 0, 3.0 * math.sin(math.pi * u ** .9) * (1 - u * .15))); t.scale = [lerp(.02, 1, k)] * 3; t.rotation_euler = (rad(60 * math.sin(math.pi * u)), 0, rad(lerp(180, 0, smooth(0, .85, u)))); [t.keyframe_insert(c, frame=p0 + q) for c in ("location", "scale", "rotation_euler")]
            for q, z in ((land + 3, .07), (land + 6, 0)): t.location = end + V((0, 0, z)); t.keyframe_insert("location", frame=q)
            seen([t, *t.children_recursive], p0, 1716); l = lamp('AREA', (-GAP * (i + 1), -2.6, 2.9), (-GAP * (i + 1), .4, 1.4), 0, (.92, .95, 1), 1.2); dull(l, .06); key(l.data, "energy", (0, 0), (land - 4, 0), (land + 1, 120), (land + 9, 70)); smoke((-GAP * (i + 1), .1, DECK + .02), 40, 20 + i, land, (.5, .45, .4), 2.4, .014)
    R = random.Random(2); [copy(q, (x + dx, y, -.2), (k, k, k)) for q in [lathe(PINE(R, 5), mat("pine", (.012, .02, .024), .9), (0, 0, -90), sides=13)] for dx, y, k in [(R.uniform(-45, 45), R.uniform(9, 40), R.uniform(.8, 1.9)) for _ in range(90)]]

@place(1690, END)
def away(car, r):
    """Up, to where the site begins."""
    with group(parent=car) as g:
        for i, (name, col) in enumerate(ICONS):
            t = tile(name, (-GAP * (i + 1), .45, DECK), 1.85); f_ = [o for o in t.children if o.name.startswith("face")][0]; b_ = copy(f_, (0, 0, 0)); b_.parent = t; b_.rotation_euler.z = math.pi; l = lamp('AREA', (-GAP * (i + 1) + .4, 3.2, 2.9), (-GAP * (i + 1), .4, 1.4), 0, (.92, .95, 1), 1.2); dull(l, .06); key(l.data, "energy", (0, 0), (1712, 0), (1745, 62))
        h = person((-.78, .06, DECK - .33), 0)
    seen([o for o in g.all if not o.name.startswith("light")], 1716, END + 90); fire(car); track(X(1716) - 20, X(1800) + 10)
    s = many("", glow("strp", (1, .62, .3), 7), [((2.4, .02, .03), (-GAP * i, 1.34, DECK - .10)) for i in range(6)]); s.parent = car; seen([s], 1716, END + 90)
def stars(car):
    R = random.Random(8); st = []
    for _ in range(1500): a = R.uniform(0, math.tau); e = math.asin(R.uniform(-.9, .95)); s = R.random() ** 6 * 2 + .45; st.append(((s, s, s), (700 * math.cos(a) * math.cos(e), 700 * math.sin(a) * math.cos(e), 700 * math.sin(e))))
    o = many("", glow("star", (.9, .95, 1), 14), st); o.parent = car; seen([o], 1040, END + 90)
def fire(car):
    """The black hole: a disc of fire, and the far side of it bent up over the top."""
    g = bpy.data.materials.new("disc"); g.use_nodes = True; t = g.node_tree; b = t.nodes["Principled BSDF"]; add = lambda k: t.nodes.new("ShaderNode" + k); co, ln, nz, ra, mu, un, sx, cb, m9, fall, dop, al = [add(k) for k in ("TexCoord", "VectorMath", "TexNoise", "ValToRGB", "Math", "VectorMath", "SeparateXYZ", "CombineXYZ", "Math", "MapRange", "MapRange", "MapRange")]; J = t.links.new
    ln.operation, un.operation, m9.operation, mu.operation = 'LENGTH', 'NORMALIZE', 'MULTIPLY', 'MULTIPLY'; nz.inputs["Detail"].default_value = 8; nz.inputs["Scale"].default_value = 1; m9.inputs[1].default_value = 11; J(co.outputs["Object"], ln.inputs[0]); J(co.outputs["Object"], un.inputs[0]); J(un.outputs[0], sx.inputs[0]); J(ln.outputs["Value"], m9.inputs[0]); J(m9.outputs[0], cb.inputs[0]); J(sx.outputs[0], cb.inputs[1]); J(sx.outputs[1], cb.inputs[2]); J(cb.outputs[0], nz.inputs["Vector"]); J(nz.outputs[0], ra.inputs[0]); J(ra.outputs[0], b.inputs["Emission Color"])
    el = ra.color_ramp.elements; el[0].position, el[0].color = .33, (.10, .012, .002, 1); el[1].position, el[1].color = .72, (1, .36, .09, 1); b.inputs["Base Color"].default_value = (0, 0, 0, 1); b.inputs["Specular IOR Level"].default_value = 0; fall.interpolation_type = "SMOOTHERSTEP"; g.surface_render_method = 'BLENDED'
    def span(n, a, z, lo, hi): n.inputs["From Min"].default_value, n.inputs["From Max"].default_value, n.inputs["To Min"].default_value, n.inputs["To Max"].default_value = a, z, lo, hi
    span(fall, 1.05, 2.45, 11, 0); span(dop, -1, 1, .35, 1.7); span(al, 1.5, 2.45, 1, 0); J(ln.outputs["Value"], fall.inputs["Value"]); J(sx.outputs[0], dop.inputs["Value"]); J(fall.outputs[0], mu.inputs[0]); J(dop.outputs[0], mu.inputs[1]); J(mu.outputs[0], b.inputs["Emission Strength"]); J(ln.outputs["Value"], al.inputs["Value"]); J(al.outputs[0], b.inputs["Alpha"])
    bent = g.copy(); N = bent.node_tree.nodes; span(N["Map Range"], 1.0, 1.55, 9, 0); span(N["Map Range.001"], -1, 1, .55, 1.4); span(N["Map Range.002"], 1.03, 1.62, 1, 0); C = (-2.4, -270, 31)
    with group(parent=car) as all_:
        hub = empty(C); hub.rotation_euler = (rad(6), rad(-3), 0); d = lathe([(1.06, 0), (2.5, .0)], g, parent=hub, sides=160, caps=False); d.scale = (46, 46, 46); m = mat("hole", (0, 0, 0), 1.0); m.node_tree.nodes["Principled BSDF"].inputs["Specular IOR Level"].default_value = 0; ball(38, m, C); h = lathe([(1.0, 0), (1.65, 0)], bent, (C[0], C[1] - 6, C[2] + .4), (90, 14, 0), sides=160, caps=False); h.scale = (39.6, 39.6, 39.6)
        lamp('AREA', (-2, -14, 6), (-1, 0, 1.2), 2600, (1, .55, .25), 9)
    seen([o for o in all_.all if o.type == 'MESH'], 1716, END + 90)


# --- light, sky and the camera -------------------------------------------------
SKY = [(0, (.02, .01, .01), (.02, .01, .01)), (206, (.02, .01, .01), (.02, .01, .01)), (262, (.05, .075, .13), (.07, .10, .16)), (400, (.05, .075, .13), (.07, .10, .16)), (440, (.002, .004, .012), (.004, .008, .02)), (640, (.002, .004, .012), (.004, .008, .02)), (656, (.010, .014, .050), (.22, .085, .11)), (895, (.008, .011, .042), (.16, .06, .10)), (935, (.007, .010, .036), (.012, .020, .06)), (1050, (.006, .009, .030), (.03, .035, .09)), (1300, (.006, .009, .030), (.05, .035, .08)), (1385, (.006, .009, .028), (.022, .024, .06)), (1700, (.006, .009, .028), (.022, .024, .06)), (1800, (.003, .004, .012), (.003, .004, .012)), (END, (.002, .003, .010), (.002, .003, .010))]
def heavens():
    t = bpy.context.scene.world.node_tree; n = t.nodes["Background"]; co, sep, ra = t.nodes.new("ShaderNodeTexCoord"), t.nodes.new("ShaderNodeSeparateXYZ"), t.nodes.new("ShaderNodeValToRGB"); t.links.new(co.outputs["Generated"], sep.inputs[0]); t.links.new(sep.outputs[2], ra.inputs[0]); t.links.new(ra.outputs[0], n.inputs[0]); e = ra.color_ramp.elements; e[0].position, e[1].position = 0, .40; m = e.new(.12)
    for f, hi, lo in SKY:
        for q, c in ((0, lo), (1, [a * .35 + b * .65 for a, b in zip(lo, hi)]), (2, hi)): e[q].color = (*c, 1); e[q].keyframe_insert("color", frame=f)
    n.inputs[1].default_value = .8
CAMERA = [ # frame, where, looking at (both from the wagon), lens
    (0, (.05, -.92, 1.70), (0, -.34, 1.68), 46), (40, (.05, -1.05, 1.71), (0, -.3, 1.68), 43), (70, (.1, -2.3, 1.72), (0, -.1, 1.75), 34), (104, (.15, -5.4, 1.80), (0, 0, 2.05), 27), (146, (.1, -5.2, 1.78), (0, 0, 2.0), 27), (172, (.35, -3.1, 1.5), (0, -.1, 1.65), 31), (204, (.7, -2.3, 1.35), (0, -.1, 1.35), 35), (244, (1.7, -2.9, 1.35), (0, 0, 1.35), 33),
    (300, (3.4, -5.2, 1.9), (-.9, .2, 1.25), 31), (350, (2.4, -8.6, 3.5), (-1.2, .4, 1.4), 30), (396, (2.6, -5.0, 1.7), (-.2, .2, 1.5), 31), (436, (1.9, -2.8, 1.35), (.2, 0, 1.75), 30), (468, (-1.6, -4.6, 1.15), (1.3, 1.6, 2.0), 25), (520, (-2.7, -5.2, 1.2), (2.0, 2.2, 2.1), 24), (541, (1.2, -1.55, 1.55), (-.5, .3, 1.65), 26),
    (570, (2.5, -.6, 1.85), (-.2, .3, 1.45), 26), (592, (2.0, 2.0, 1.95), (-.2, .3, 1.4), 27), (616, (.9, 2.35, 1.85), (0, .3, 1.45), 30), (634, (2.0, 1.2, 1.95), (0, 0, 1.6), 30), (650, (1.45, -1.0, 1.78), (0, -.2, 1.70), 34), (668, (.35, -1.55, 1.70), (0, -.2, 1.74), 32), (696, (-1.2, -3.3, 1.45), (.3, .4, 1.85), 27),
    (724, (.35, -1.75, 1.62), (.55, -.1, 1.2), 32), (752, (.42, -.95, 1.42), (.74, .02, 1.04), 34), (764, (.40, -1.15, 1.50), (.68, .05, 1.10), 32), (792, (-.6, -4.2, 1.9), (.7, .8, 2.3), 26), (822, (-1.0, -4.0, 1.7), (.9, .8, 2.3), 26), (854, (-.5, -2.35, 1.78), (0, -.3, 1.45), 34), (890, (.35, -1.95, 1.84), (0, -.2, 1.55), 36),
    (930, (.05, -1.75, 1.52), (0, -.2, 1.45), 35), (948, (0, -2.2, 1.6), (0, -.1, 1.5), 33), (990, (-1.6, -7.2, 3.1), (0, 1, 2.6), 26), (1030, (.8, -9.6, 4.4), (.6, 2, 3.0), 26), (1062, (3.2, -5.6, 2.1), (-1.0, 1.6, 1.5), 28), (1110, (4.2, -5.0, 1.8), (.0, 2.4, 1.5), 28), (1150, (1.0, -5.8, 1.9), (1.2, 2.6, 1.6), 27), (1184, (-2.4, -7.0, 2.7), (1.6, 2.6, 1.4), 27),
    (1214, (1.7, -2.7, 1.75), (.15, -.4, 1.6), 33), (1246, (.6, -3.3, 1.75), (-.3, -.6, 1.58), 32), (1292, (-2.4, -4.6, 2.0), (-1.3, -.6, 1.5), 29), (1330, (-.6, -4.0, 1.7), (.3, -.2, 1.4), 30), (1366, (1.7, -2.8, 1.4), (.1, -.2, 1.35), 32), (1400, (1.75, -2.3, 1.25), (0, -.25, 1.35), 32),
    (1440, (2.0, -2.5, 1.2), (0, -.6, 1.25), 29), (1474, (3.2, -2.5, 1.45), (.15, -1.75, 1.12), 25), (1500, (2.9, -.5, 1.75), (.15, -3.0, 1.12), 25), (1524, (.1, -.75, 1.85), (.1, -4.0, 1.15), 26), (1548, (-1.55, -2.0, 1.78), (.02, -4.2, 1.20), 27), (1578, (-1.45, -2.4, 1.70), (-.12, -4.35, 1.14), 29),
    (1592, (-2.5, -3.2, 1.68), (.3, -2.7, 1.8), 27), (1600, (-3.0, -4.0, 1.6), (-1.0, -.4, 1.9), 26), (1610, (-3.3, -4.6, 1.5), (-3.3, .4, 1.6), 26), (1632, (-4.2, -4.6, 1.45), (-5.6, .4, 1.55), 27), (1656, (-7.2, -4.7, 1.4), (-8.6, .4, 1.55), 27), (1680, (-10.4, -4.6, 1.4), (-11.8, .4, 1.55), 27), (1704, (-14.6, -4.2, 1.5), (-14.6, .4, 1.55), 27), (1730, (-19.4, -1.6, 2.0), (-14.0, .4, 1.6), 27), (1756, (-18.6, 4.0, 2.5), (-11, .4, 1.8), 27),
    (1796, (-8.0, 6.0, 2.6), (-2.6, -.6, 1.7), 28), (1832, (-.6, 4.4, 1.9), (-.4, -1.0, 1.75), 28), (1876, (-.7, 5.6, 1.9), (-.8, -2, 2.4), 28), (END, (-.9, 9.6, 1.9), (-1.0, -3, 2.15), 28)]
def glide(f):
    """Through every key without stopping at any: a cubic with the slopes limited, so it never overshoots."""
    K = CAMERA; i = max(0, min(len(K) - 2, next((j for j in range(len(K) - 1) if f <= K[j + 1][0]), len(K) - 2))); flat = lambda k: [*k[1], *k[2], k[3]]; h = lambda j: K[j + 1][0] - K[j][0]
    def slope(j, c):
        if j in (0, len(K) - 1): return 0
        a, b = [(flat(K[q + 1])[c] - flat(K[q])[c]) / h(q) for q in (j - 1, j)]; return 0 if a * b <= 0 else 3 * (h(j - 1) + h(j)) / ((2 * h(j) + h(j - 1)) / a + (h(j) + 2 * h(j - 1)) / b)
    t = (f - K[i][0]) / h(i); H = h(i); p, q = flat(K[i]), flat(K[i + 1]); return [(2*t**3 - 3*t*t + 1) * p[c] + (t**3 - 2*t*t + t) * H * slope(i, c) + (-2*t**3 + 3*t*t) * q[c] + (t**3 - t*t) * H * slope(i + 1, c) for c in range(7)]
HITS = [(177, .03), (KNOCK[7] + 30, .10), (599, .02), (615, .025)] + [(1608 + i * 24, .05) for i in range(5)]
def film_it(a, b):
    c = camera(30, 4); focus = c.data.dof.focus_object; c.rotation_mode = 'QUATERNION'; last = None; R = random.Random(4)
    for f in range(max(0, a - 2), b + 3):
        # Averaged over a third of a second: a heavy camera, on a crane.
        g = [sum(v) / 9 for v in zip(*[glide(min(END, max(0, f + d))) for d in range(-4, 5)])]; base = V((X(f), 0, RISE(f))); j = V([noise.noise(V((f * .04, 1, q))) for q in (0, 5, 9)]) * (.022 if f > 210 else .008)
        for h, k in HITS:
            if h <= f < h + 14: j += V((R.uniform(-1, 1), 0, R.uniform(-1, 1))) * k * math.exp(-(f - h) / 4)
        c.location = base + V(g[:3]) + j; to = base + V(g[3:6]) + j * .3; q = (to - c.location).to_track_quat('-Z', 'Y'); q = q if last is None or last.dot(q) >= 0 else -q; last = q; c.rotation_quaternion = q; c.data.lens = g[6]; focus.location = to; c.data.dof.aperture_fstop = 2.8 if (to - c.location).length < 2.6 else 5
        c.keyframe_insert("location", frame=f); c.keyframe_insert("rotation_quaternion", frame=f); c.data.keyframe_insert("lens", frame=f); focus.keyframe_insert("location", frame=f)

def ride(a=0, b=END - 1):
    heavens(); car = train(a, b); r = machine(car, a >= 1192 or "NEW" in os.environ); car_track = [(0, 652), (1040, 1800)]; near = lambda p, q: a <= q + 4 and b >= p - 4
    track(X(max(0, a - 60)) - 40, X(min(1800, b + 80)) + 60)
    if a > 545 - 60: cards(r)
    if b > 900: voice(r)
    if b > 560: stone(car, r)
    if b > 1040: stars(car)
    for p, q, fn in PLACES:
        if near(p, q): fn(car, r)
    along_light(car, 'AREA', (-1.9, -2.4, 2.9), (0, -.1, 1.3), 1.0, (0, 1, (1, .7, .4)), (48, 4, (1, .7, .4)), (60, 40, (1, .8, .6)), (188, 40, (1, .8, .6)), (210, 26, (.55, .66, 1)), (400, 40, (.55, .68, 1)), (450, 62, (.8, .88, 1)), (545, 40, (.7, .8, 1)), (580, 12, (.6, .7, 1)), (650, 22, (1, .7, .55)), (670, 60, (1, .74, .55)), (900, 62, (1, .78, .6)), (930, 50, (.8, .92, 1)), (1050, 60, (.75, .84, 1)), (1300, 60, (1, .86, .72)), (1385, 44, (1, .80, .6)), (1500, 20, (1, .8, .6)), (1700, 10, (1, .8, .6)), (END, 0, (1, .8, .6)))
    along_light(car, 'AREA', (1.7, 2.0, 2.9), (0, 0, 1.4), .8, (0, 34, (.45, .6, 1)), (60, 70, (1, .5, .3)), (200, 40, (1, .5, .3)), (225, 80, (.45, .62, 1)), (400, 90, (.45, .62, 1)), (440, 160, (.3, .5, 1)), (545, 110, (.3, .5, 1)), (580, 30, (.5, .7, 1)), (650, 60, (.6, .6, 1)), (910, 110, (.55, .65, 1)), (930, 170, (.45, .7, 1)), (1200, 150, (.45, .6, 1)), (1385, 90, (.45, .58, 1)), (1700, 60, (.45, .58, 1)), (1800, 70, (.5, .62, 1)), (END, 70, (.5, .62, 1)))
    l = lamp('POINT', (0, -.62, 1.62), power=0, colour=(.5, 1, .2), size=.12); l.parent = car; key(l.data, "energy", (0, 0), (640, 0), (664, 5), (704, 0)); film_it(a, b); bpy.context.scene.frame_end = b; return END
