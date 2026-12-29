"""People's hands that really hold things. The fingertips and thumb are solved on to opposite faces of the object,
then the arm is solved so that the hand stays there, and `sunk` measures how far any skin has gone into it."""
from people import *
import numpy as np
def rot(v):
    a = float(np.linalg.norm(v)); return np.eye(3) if a < 1e-9 else np.array(Matrix.Rotation(a, 3, V([float(x) / a for x in v])))
def fit(miss, q, n=60):
    q = np.array(q, float); lam = 1e-2; r = miss(q); c = r @ r
    for _ in range(n):
        J = np.array([(miss(q + d) - r) / 1e-4 for d in np.eye(len(q)) * 1e-4]).T; A = J.T @ J; good = False
        for _ in range(8):
            step = np.linalg.solve(A + lam * np.diag(np.diag(A) + 1e-6), -J.T @ r); step *= min(1, .35 / (np.abs(step).max() + 1e-12)); w = miss(q + step); k = w @ w
            if k < c: good = c - k > 1e-9 * c; q, r, c, lam = q + step, w, k, max(lam / 4, 1e-7); break
            lam *= 5
        if not good: break
    return q, c
def T(R, p): m = np.eye(4); m[:3, :3] = R; m[:3, 3] = p; return m

class Grip:
    def __init__(self, rig, side):
        self.rig, self.s = rig, "." + side; pb = rig.pose.bones; self.pb = pb; bpy.context.view_layer.update()
        self.arm = [n + self.s for n in ("upperarm01", "upperarm02", "lowerarm01", "lowerarm02", "wrist")]; self.root = pb[self.arm[0]].parent.name
        self.step = {}; self.rest = {}
        def learn(b):
            self.step[b.name] = np.array(b.parent.bone.matrix_local.inverted() @ b.bone.matrix_local); self.rest[b.name] = np.array(b.matrix_basis)
        [learn(pb[n]) for n in self.arm]; self.chain = {}
        for i in range(1, 6):
            c = []; b = pb[f"finger{i}-3{self.s}"]
            while b.name != self.arm[-1]: c.insert(0, b.name); learn(b); b = b.parent
            self.chain[i] = c
        self.home = {n: m.copy() for n, m in self.rest.items()}
        W = np.linalg.inv(np.array(pb[self.arm[-1]].matrix)); at = lambda n, end="head": (W @ np.array([*getattr(pb[n], end), 1]))[:3]
        self.ahead = at(f"finger3-1{self.s}"); self.ahead /= np.linalg.norm(self.ahead); a = at(f"finger2-1{self.s}") - at(f"finger5-1{self.s}"); a -= self.ahead * (a @ self.ahead); self.thumbward = a / np.linalg.norm(a)
        self.palm = np.cross(self.thumbward, self.ahead) * (1 if side == "R" else -1); tt = at(f"finger1-3{self.s}", "tail") - at(f"finger2-1{self.s}")
        curl = at(f"finger3-3{self.s}", "tail") - at(f"finger3-1{self.s}"); print("FRAME palm agrees with the curl of the fingers:", round(float(curl @ self.palm), 4))
        if curl @ self.palm < 0: self.palm = -self.palm
        self.axis = {} # the way each joint folds
        for i, c in self.chain.items():
            for n in c[-3:]:
                M = self.finger(i, {}, upto=n); x = M[:3, :3].T @ (np.cross(self.ahead, self.palm) if i > 1 else np.cross(self.ahead * .6 + self.thumbward * .8, -self.thumbward * .55 + self.palm * .5)); self.axis[n] = x / np.linalg.norm(x)
    def finger(self, i, turn, upto=None):
        M = np.eye(4)
        for n in self.chain[i]:
            M = M @ self.step[n] @ self.home[n]
            if n in turn: M = M @ T(turn[n], (0, 0, 0))
            if n == upto: break
        return M
    def shape(self, faces, ahead, palm, pads=(.0075, .0095), loose=0., report=True, box=None, thick=.0100):
        """`faces` is {finger: (point on the object, outward direction)}, in the object's own frame. Gives the wrist in that frame and the joints."""
        ahead, palm = [np.array(v, float) / np.linalg.norm(v) for v in (ahead, palm)]; palm -= ahead * (palm @ ahead); palm /= np.linalg.norm(palm)
        mine = np.stack([self.ahead, self.palm, np.cross(self.ahead, self.palm)], 1); want = np.stack([ahead, palm, np.cross(ahead, palm)], 1); R0 = want @ mine.T
        mid = np.mean([np.array(p) for p, _ in faces.values()], 0); p0 = mid - ahead * .13 - palm * .05; js = [(i, n) for i in self.chain for n in self.chain[i][-3:]]
        def read(q):
            W = T(rot(q[3:6]) @ R0, p0 + q[:3]); turn = {}
            for k, (i, n) in enumerate(js): a = q[6 + 2 * k:8 + 2 * k]; ax = self.axis[n]; side = np.cross(ax, (0, 1, 0)); side /= np.linalg.norm(side) + 1e-9; turn[n] = rot(ax * a[0]) @ rot(side * a[1])
            return W, turn
        ln = {i: self.pb[self.chain[i][-1]].length for i in self.chain}
        def miss(q):
            W, turn = read(q); out = list(q[:3] * 1.5) + list(q[3:6] * .9)
            for k, (i, n) in enumerate(js):
                bend_, side = q[6 + 2 * k:8 + 2 * k]; j = int(n.split("-")[1][0]); out += [(bend_ - (.12 if i > 1 else 0)) * .35, side * (1.6 if j == 1 else 9)] + [max(0, -.5 - bend_) * 8, max(0, bend_ - 1.3) * 8]
            for i in self.chain:
                if i not in faces: continue
                M = W @ self.finger(i, turn); d = M[:3, 1]; tip = M[:3, 3] + d * (ln[i] - .008); p, nrm = faces[i]; nrm = np.array(nrm, float); pad = np.cross(M[:3, :3] @ self.axis[self.chain[i][-1]], d); out += list((tip - np.array(p) - nrm * (pads[i == 1] + loose)) * 420) + [max(0, .55 + pad @ nrm) * 1.5, max(0, d @ nrm + .1) * 3]
            if box: # every part of every finger stays outside the thing, by its own thickness
                lo, hi = np.array(box[0]), np.array(box[1])
                for i in self.chain:
                    M = W
                    for n in self.chain[i]:
                        M = M @ self.step[n] @ self.home[n] @ (T(turn[n], (0, 0, 0)) if n in turn else np.eye(4)); tipmost = n == self.chain[i][-1]
                        for u in ((.0, .35) if tipmost else (0., .33, .66)):
                            c = M[:3, 3] + M[:3, 1] * self.pb[n].length * u; o = np.maximum(lo - c, c - hi); sd = np.linalg.norm(np.maximum(o, 0)) + min(0, o.max()); out.append(max(0, thick * (1.0 if n in turn else 1.5) - sd) * 260)
            m = [q[6 + 2 * k] for k, (i, n) in enumerate(js) if i == 5]; m4 = [q[6 + 2 * k] for k, (i, n) in enumerate(js) if i == 4]; out += [(a - b) * 1.2 for a, b in zip(m, m4)] if 5 not in faces else []
            return np.array(out)
        q, c = fit(miss, np.zeros(6 + 2 * len(js))); W, turn = read(q)
        if report: print("FRAME grip: fingertips off by", [round(1000 * float(np.linalg.norm((lambda M: M[:3, 3] + M[:3, 1] * (ln[i] - .008))(W @ self.finger(i, turn)) - np.array(p) - np.array(n) * (pads[i == 1] + loose))), 2) for i, (p, n) in faces.items()], "mm, cost", round(c, 2), "wrist", W[:3, 3].round(3))
        return W, {n: self.home[n] @ T(t, (0, 0, 0)) for n, t in turn.items()}
    def reach(self, wrist, start=None, around=()):
        """The arm's joints, so that the wrist is at `wrist` in the world. The shoulder is wherever it is on this frame."""
        root = np.array(self.rig.matrix_world @ self.pb[self.root].matrix); fr = [self.home[n] for n in self.arm]; pull = np.array([.10, .10, .10, .05, .5, .5, .5, .25, .16, .16, .16])
        def read(q): return {self.arm[0]: fr[0] @ T(rot(q[:3]), (0, 0, 0)), self.arm[1]: fr[1], self.arm[2]: fr[2] @ T(rot(q[3:6]), (0, 0, 0)), self.arm[3]: fr[3] @ T(rot((0, q[6] * .5 + q[7], 0)), (0, 0, 0)), self.arm[4]: fr[4] @ T(rot(q[8:11]), (0, 0, 0))}
        def miss(q):
            M = root; b = read(q); at = []
            for n in self.arm: M = M @ self.step[n] @ b[n]; at.append(M[:3, 3])
            clear = [] # `around` is (from, to, radius): things the arm has to go round
            if around:
                pts = [at[0] + (at[2] - at[0]) * u for u in (.4, .6, .8)] + [at[2] + (at[4] - at[2]) * u for u in (0., .15, .3, .45, .6, .75, .9)]
                for a_, b_, rad_ in around:
                    d_ = b_ - a_; clear += [max(0, rad_ - float(np.linalg.norm(p - a_ - d_ * np.clip((p - a_) @ d_ / (d_ @ d_), 0, 1)))) * 120 for p in pts]
            return np.concatenate([clear, (M[:3, 3] - wrist[:3, 3]) * 400, (M[:3, :3] - wrist[:3, :3]).ravel() * 9, q * pull * .6, (q - start) * .12 if start is not None else [], np.maximum(0, np.abs(q[8:11]) - 1.0) * 6])
        best = min((fit(miss, s, 80) for s in ([start] if start is not None else [np.zeros(11), np.array([.4, 0, 0, .6, 0, 0, 0, 0, 0, 0, 0]), np.array([0, 0, .5, 0, 0, .6, 0, 0, 0, 0, 0]), np.array([-.4, 0, -.4, -.6, 0, -.4, 0, 0, 0, 0, 0])])), key=lambda a: a[1]); q = best[0]; M = root; b = read(q)
        for n in self.arm: M = M @ self.step[n] @ b[n]
        return b, q, 1000 * float(np.linalg.norm(M[:3, 3] - wrist[:3, 3])), float(np.degrees(np.arccos(np.clip((np.trace(M[:3, :3].T @ wrist[:3, :3]) - 1) / 2, -1, 1))))
    def write(self, joints, f):
        for n, m in joints.items():
            b = self.pb[n]; b.rotation_mode = 'QUATERNION'; q = Matrix(m.tolist()).to_quaternion()
            if hasattr(self, "last") and n in self.last and self.last[n].dot(q) < 0: q.negate()
            self.last = getattr(self, "last", {}); self.last[n] = q.copy(); b.rotation_quaternion = q; b.keyframe_insert("rotation_quaternion", frame=f)
def sunk(body, thing, lo, hi, side="R", near=.25):
    """How deep the skin goes into a box from `lo` to `hi` in the thing's own frame, in mm, and how near it comes."""
    d = bpy.context.evaluated_depsgraph_get(); e = body.evaluated_get(d); m = e.to_mesh(); co = np.empty(len(m.vertices) * 3); m.vertices.foreach_get("co", co); e.to_mesh_clear(); A = np.array(thing.evaluated_get(d).matrix_world.inverted() @ body.matrix_world)
    p = co.reshape(-1, 3) @ A[:3, :3].T + A[:3, 3]; lo, hi = np.array(lo), np.array(hi); out = np.maximum(lo - p, p - hi); o = out.max(1); return round(-1000 * float(min(0, o.min())), 2), round(1000 * float(np.linalg.norm(np.maximum(out, 0), axis=1).min()), 2)
def whose(body, thing, lo, hi):
    """Which part of the hand the deepest skin belongs to."""
    d = bpy.context.evaluated_depsgraph_get(); e = body.evaluated_get(d); m = e.to_mesh(); A = thing.evaluated_get(d).matrix_world.inverted() @ body.matrix_world; out = {}
    for v in m.vertices:
        p = A @ v.co; k = min(min(a - l, h - a) for a, l, h in zip(p, lo, hi))
        if k > .0004 and v.groups: g = body.vertex_groups[max(v.groups, key=lambda g: g.weight).group].name; out[g] = max(out.get(g, (0,)), (round(k * 1000, 1), [round(c, 3) for c in p]))
    e.to_mesh_clear(); print("FRAME whose", out)
from mathutils.bvhtree import BVHTree
def skin(body, A):
    """The skin as it is on this frame, in the frame `A`."""
    d = bpy.context.evaluated_depsgraph_get(); e = body.evaluated_get(d); m = e.to_mesh(); B = A.inverted() @ body.matrix_world; vs = [B @ v.co for v in m.vertices]; fs = [tuple(p.vertices) for p in m.polygons]
    nm = [g.name for g in body.vertex_groups]; hs = {i for i, n in enumerate(nm) if n.startswith(('finger', 'metacarpal', 'wrist'))}; gs = [next((g.group for g in v.groups if g.group in hs and g.weight > .4), -1) for v in m.vertices]; e.to_mesh_clear(); return vs, fs, gs
def head_frame(rig): b = rig.pose.bones["head"]; return rig.matrix_world @ b.matrix @ b.bone.matrix_local.inverted()
def to_chin(rig, body, side, tg, f0, f1, end, ahead=(.30, .30, .90), palm=(.62, .74, -.10)):
    """From wherever the arm is at `f0`, brings the hand up to hold the chin at `f1`, and keeps it there however the head turns."""
    sc = bpy.context.scene; was = (sc.render.use_simplify, sc.render.simplify_subdivision); sc.render.use_simplify = True; sc.render.simplify_subdivision = 0; hid = [o for o in sc.objects if o.type == 'MESH' and o != body and not o.hide_viewport]; [setattr(o, 'hide_viewport', True) for o in hid]; k = 1 if side == "R" else -1; G = Grip(rig, side); pb = rig.pose.bones; con = [c for c in pb["lowerarm02." + side].constraints if c.type == 'IK'][0]; baked = {}
    for f in list(range(0, f0, 2)) + [f0]:
        sc.frame_set(f); pose = {n: np.array(pb[n].matrix) for n in [G.root] + G.arm}; ch = [G.root] + G.arm; baked[f] = {n: np.linalg.inv(pose[p] @ G.step[n]) @ pose[n] for p, n in zip(ch, ch[1:])}
    con.mute = True; [G.write({n: T(np.array(Matrix(m.tolist()).to_quaternion().to_matrix()), (0, 0, 0)) for n, m in j.items()}, f) for f, j in baked.items()]; G.write({n: G.home[n] for i in G.chain for n in G.chain[i][-3:]}, f0)
    sc.frame_set(f1); A = head_frame(rig); vs, fs, _ = skin(body, A); tree = BVHTree.FromPolygons(vs, fs); hz = rig.pose.bones["head"].bone.head_local
    mid = [v for v in vs if abs(v.x - hz.x) < .012 and hz.z - .06 < v.z < hz.z + .10 and v.y < hz.y - .05]; c = max(mid, key=lambda v: -v.y - .9 * v.z); hit = lambda o, d: tree.ray_cast(c + V(o), V(d).normalized())[:2]
    pt, nt = hit((-k * .10, .012, .004), (k, 0, 0)); pi_, ni = hit((k * .040, -.10, .012), (-k * .25, 1, 0)); print("FRAME chin", [round(x, 3) for x in c], "thumb", [round(x, 3) for x in pt - c], [round(x, 2) for x in nt], "finger", [round(x, 3) for x in pi_ - c], [round(x, 2) for x in ni])
    W, closed = G.shape({1: (tuple(pt), tuple(nt)), 2: (tuple(pi_), tuple(ni))}, (k * ahead[0], *ahead[1:]), (k * palm[0], *palm[1:])); q = None; worst = (0, 0, 0)
    for f in list(range(f1, end, 3)) + [end]:
        sc.frame_set(f); j, q, mm, dg = G.reach(np.array(head_frame(rig)) @ W, q); worst = max(worst, (round(mm, 2), round(dg, 1), f)); G.write(j, f)
    G.write(closed, f1); sc.frame_set(end); vs, fs, gs = skin(body, head_frame(rig)); names = [g.name for g in body.vertex_groups]; c0 = V(c)
    hand = [i for i, g in enumerate(gs) if g >= 0 and names[g].startswith(("finger", "metacarpal", "wrist")) and names[g].endswith(side)]; hs = set(hand); face = BVHTree.FromPolygons(vs, [p for p in fs if not hs & set(p)]); deep = 0; near = 9; inside = 0
    for i in hand:
        p, n, _, d = face.find_nearest(vs[i])
        if p is None: continue
        near = min(near, d)
        if (vs[i] - p).dot(n) < 0 and d < .05: deep = max(deep, d); inside += d > .003
    print("FRAME chin: arm worst miss", worst, "| hand vertices", len(hand), "nearest %.1f mm, deepest %.1f mm, %d deeper than 3 mm" % (near * 1000, deep * 1000, inside)); [setattr(o, 'hide_viewport', False) for o in hid]; sc.render.use_simplify, sc.render.simplify_subdivision = was; sc.frame_set(0)

def tree_of(objs):
    d = bpy.context.evaluated_depsgraph_get(); vs, fs = [], []
    for o in objs:
        e = o.evaluated_get(d); m = e.to_mesh()
        if m: k = len(vs); vs += [e.matrix_world @ v.co for v in m.vertices]; fs += [tuple(i + k for i in p.vertices) for p in m.polygons]
        e.to_mesh_clear()
    return BVHTree.FromPolygons(vs, fs)
