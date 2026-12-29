"""Hands that really hold things. Two fingertips meet on the thing itself, the arm is solved so that they get
there, and `check` looks at every frame for a finger that has gone into something it shouldn't."""
from android import *
from mathutils.bvhtree import BVHTree
PAD = .0085                                     # how thick a fingertip is
CENTRE = V((-.036, -.052, -.160))                # between thumb and first finger, from the wrist (right hand)
DOWN = V((0, -.36, -1)).normalized()             # which way a hand points when it picks something up

def matrix(o):
    m = Matrix.Identity(4)
    while o: m = Matrix.LocRotScale(o.location, o.rotation_euler, o.scale) @ m; o = o.parent
    return m
def world_x(o): return matrix(o).translation.x
def smooth(keys, f):
    """A value through (frame, value) keys that never overshoots; numbers or points."""
    if f <= keys[0][0]: return keys[0][1]
    for (a, p), (b, z) in zip(keys, keys[1:]):
        if f <= b: t = (f - a) / (b - a); t = t * t * t * (t * (6 * t - 15) + 10); return p + (z - p) * t
    return keys[-1][1]

class Hand:
    def __init__(self, robot, side):
        self.r, self.s, self.J = robot, side, robot.J; self.k = 1 if side == "r" else -1; self.names = ["sh" + side, "el" + side, "wr" + side]
        self.first = 0 if side == "r" else 2; self.scale = robot.root.scale[0]; self.q = [-40, -10 * self.k, 0, -60, 0, 0, 180]; self.log = []
    def tip(self, f, to, bulge=(0, 1, 0)):
        """Bends finger `f` so that the middle of its tip is at `to`, measured from the wrist."""
        b, g = self.J[f"f{self.s}{f}"], self.J[f"g{self.s}{f}"]; a, c = (.064, .046) if f == 3 else (.058, .044); d = V(to) - b.location; L = min(max(d.length, abs(a - c) + .001), a + c - .0004); d.normalize(); n = V(bulge); n = (n - d * n.dot(d)).normalized()
        k = max(-1, min(1, (a * a + L * L - c * c) / (2 * a * L))); one = d * k + n * math.sqrt(1 - k * k); turn = math.acos(max(-1, min(1, (L * L - a * a - c * c) / (2 * a * c)))); x = d.cross(n).normalized(); z = -one; y = z.cross(x)
        b.rotation_euler = Matrix((x, y, z)).transposed().to_euler('XYZ', b.rotation_euler); g.rotation_euler = (-turn, 0, 0)
    def shape(self, gap, frame=None, how="pinch"):
        """`gap` is how far apart the pads are. "pinch" folds the others in; "point" is one finger out."""
        k = self.k; c = V((CENTRE.x * k, CENTRE.y, CENTRE.z)); h = gap / 2 / self.scale + PAD
        if how == "pinch": self.tip(self.first, c + V((k * h, 0, 0)), (k * .15, 1, 0)); self.tip(3, c - V((k * h, 0, 0)), (-k * .8, 1, 0)); rest = [(f, V((0, -.045, .018 - .006 * abs(f - self.first)))) for f in range(3) if f != self.first]
        elif how == "point": self.tip(self.first, self.J[f"f{self.s}{self.first}"].location + V((0, -.030, -.094)), (0, 1, 0)); self.tip(3, V((-k * .020, -.062, -.112)), (-k, .4, 0)); rest = [(f, V((0, -.045, .018))) for f in range(3) if f != self.first]
        elif how == "rest": self.tip(3, V((-k * .062, -.040, -.128)), (-k, .3, 0)); rest = [(f, V((0, -.034 - .006 * abs(f - self.first), -.088 + .004 * abs(f - self.first)))) for f in range(3)]
        for f, o in rest: self.tip(f, self.J[f"f{self.s}{f}"].location + o, (0, 1, 0) if how == 'rest' else (0, 0, -1))
        if frame is not None:
            for f in range(4): [self.J[n + self.s + str(f)].keyframe_insert("rotation_euler", frame=frame) for n in "fg"]
    def set(self, q): self.J[self.names[0]].rotation_euler = [rad(a) for a in q[:3]]; self.J[self.names[1]].rotation_euler = (rad(q[3]), 0, 0); self.J[self.names[2]].rotation_euler = [rad(a) for a in q[4:]]
    def where(self, how="pinch"):
        """The point that touches, and the way the hand points."""
        w = matrix(self.J[self.names[2]]); k = self.k
        if how == "point": g = matrix(self.J[f"g{self.s}{self.first}"]); return g @ V((0, 0, -.044)), (w.to_3x3() @ V((0, -.30, -.95))).normalized(), w
        return w @ V((CENTRE.x * k, CENTRE.y, CENTRE.z)), (w.to_3x3() @ DOWN).normalized(), w
    def solve(self, to, how="pinch", aim=(0, 0, -1), across=None, first=False, elbow=None, firm=1.):
        """Turns the arm so that the grip is at `to`, pointing along `aim`, with thumb and finger lying along `across`."""
        import numpy as np
        to, aim = V(to), V(aim).normalized(); lim = [(-125, 60), (-75, 75), (-90, 90), (-140, -4), (-75, 75), (-75, 75), (60, 300)]
        def miss(q, home, pull):
            self.set(q); p, d, w = self.where(how); e = matrix(self.J[self.names[1]]).translation; out = list((p - to) * 500) + list((d - aim) * 2.2 * firm); a = (w.to_3x3() @ V((1, 0, 0))).normalized()
            out += [(1 - abs(a.dot(V(across).normalized()))) * 2.2] if across else []; out += [max(0, elbow - e.z) * 60] if elbow is not None else []
            return np.array(out + [(x - y) * pull for x, y in zip(q, home)] + [max(0, l - x, x - h) * .5 for x, (l, h) in zip(q, lim)])
        def run(q, pull, n):
            q = np.array(q, float); home = q.copy(); lam = 1e-3; r = miss(q, home, pull); c = r @ r
            for _ in range(n):
                J = np.array([(miss(q + np.eye(7)[i] * .05, home, pull) - r) / .05 for i in range(7)]).T; A = J.T @ J; step = np.linalg.solve(A + lam * np.diag(np.diag(A) + 1e-6), -J.T @ r); step *= min(1, 25 / (np.abs(step).max() + 1e-9)); new = miss(q + step, home, pull); k = new @ new
                if k < c:
                    done = c - k < 1e-7; q, r, c, lam = q + step, new, k, max(lam / 4, 1e-7)
                    if done: break
                else:
                    lam *= 6
                    if lam > 1e6: break
            return list(q), c
        if first:
            R = random.Random(1); tries = [run([x + R.uniform(-28, 28) * (i > 0) for x in self.q], .006, 40) for i in range(14)]; self.q = min(tries, key=lambda t: t[1])[0]
        self.q = run(self.q, .012, 25)[0]; self.set(self.q); p, d, _ = self.where(how); self.log.append(((p - to).length, d.dot(aim))); return p
    def path(self, keys, gaps, how="pinch", step=2, lean=None, **kw):
        """Keys of (frame, point): the arm follows them exactly, not just at the keys. `gaps` opens and shuts the grip."""
        kn = [(f, V(p)) for f, p in keys]; a, b = keys[0][0], keys[-1][0]; fs = sorted({*range(a, b + 1, step), b, *[f for f, _ in keys]}); self.log = []
        for i, f in enumerate(fs):
            lean and [setattr(self.J['waist'], 'rotation_euler', (rad(smooth(lean, f)), 0, 0)), self.J['waist'].keyframe_insert('rotation_euler', frame=f)]
            self.shape(smooth(gaps, f), f, how); k = {n: (smooth(v, f) if isinstance(v, list) else v) for n, v in kw.items()}; self.solve(smooth(kn, f), how, first=not i and self.q[3] == -60, **k); self.keep(f)
        print(f"FRAME hand {self.s}: {len(fs)} poses, worst miss {max(m for m, _ in self.log) * 1000:.2f} mm at {fs[max(range(len(fs)), key=lambda i: self.log[i][0])]}, least upright {min(d for _, d in self.log):.2f}", flush=True); return kn
    def keep(self, f): [self.J[n].keyframe_insert("rotation_euler", frame=f) for n in self.names]
    def meshes(self):
        w = self.J[self.names[2]]; return [o for o in w.children_recursive if o.type == 'MESH' and not o.hide_render]

def carry(o, kn, a, b, off=(0, 0, 0)):
    """While it is held, a thing is where the grip is."""
    for f in range(a, b + 1): o.location = smooth(kn, f) + V(off); o.keyframe_insert("location", frame=f)
    for c in curves_of(o):
        for k in c.keyframe_points: k.interpolation = 'LINEAR'
def tree(o, dg):
    e = o.evaluated_get(dg); me = e.to_mesh(); t = BVHTree.FromPolygons([e.matrix_world @ v.co for v in me.vertices], [p.vertices for p in me.polygons]); e.to_mesh_clear(); return t
def check(hand, things, frames, may=()):
    """Is any part of the hand inside any of `things`? `may` are (thing, from, to) it is allowed to be holding. Stops the film if so."""
    bad = {}; s = bpy.context.scene; still = {}; vl = bpy.context.view_layer; shown = [(o, o.hide_viewport) for o in bpy.data.objects if o.type == 'MESH']; keep = {*things, *hand.meshes()}
    for o, _ in shown: o.hide_viewport = o not in keep # only the hand and what it might touch: this has to be quick
    for f in frames:
        s.frame_set(f); dg = bpy.context.evaluated_depsgraph_get(); hs = [(o, tree(o, dg)) for o in hand.meshes()]
        for t in things:
            if any(t is o and a <= f <= b for o, a, b in may): continue
            tt = still.get(t) or tree(t, dg)
            if not t.animation_data: still[t] = tt
            n = sum(len(h.overlap(tt)) for _, h in hs)
            if n: bad.setdefault(t.name, []).append(f)
    for o, v in shown: o.hide_viewport = v
    print("FRAME check", "clear on every frame" if not bad else f"TOUCHES {bad}", flush=True); return not bad
