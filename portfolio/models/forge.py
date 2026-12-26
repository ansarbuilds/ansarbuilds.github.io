"""The modelling kit the film's crafts are built with, run inside Blender.

Everything is written in the film's own axes (x right, y up, z forwards) and
only the half with x >= 0 is made: the engine draws it twice, once mirrored.
Shapes are surfaces S(u, v), so armour can be laid over them plate by plate.
"""
import gzip, math, os, random, struct
from order import order
import bpy, bmesh
from mathutils import Vector as V, Matrix

ARMOUR, DARK, METAL, GLASS, GLOW, RUBBER = range(6)
out = lambda p: V((p[0], -p[2], p[1]))        # film -> Blender
home = lambda p: (p[0], p[2], -p[1])          # Blender -> film
lerp = lambda a, b, t: a + (b - a) * t


def curve(*keys):
    """A smooth line through (at, value) pairs."""
    keys = sorted(keys)
    def f(x):
        if x <= keys[0][0]: return keys[0][1]
        for i, ((a, p), (b, q)) in enumerate(zip(keys, keys[1:])):
            if x <= b:
                h = b - a; t = (x - a) / h
                m0 = (q - keys[i - 1][1]) / (b - keys[i - 1][0]) if i else (q - p) / h
                m1 = (keys[i + 2][1] - p) / (keys[i + 2][0] - a) if i + 2 < len(keys) else (q - p) / h
                return (2*t**3 - 3*t*t + 1) * p + (t**3 - 2*t*t + t) * h * m0 + (3*t*t - 2*t**3) * q + (t**3 - t*t) * h * m1
        return keys[-1][1]
    return f


class Forge:
    def __init__(self, name, seed=7):
        for block in (bpy.data.objects, bpy.data.meshes, bpy.data.materials, bpy.data.lights, bpy.data.cameras):
            for it in list(block): block.remove(it)
        self.name, self.rnd, self.parts, self.crisp = name, random.Random(seed), [], False; self.splits = False; self.groups = []

    # --- raw shapes -------------------------------------------------------
    def mesh(self, points, faces, mat, bevel=0.0, seg=1, angle=35):
        me = bpy.data.meshes.new("part"); me.from_pydata([out(p) for p in points], [], faces)
        bm = bmesh.new(); bm.from_mesh(me)
        bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5)
        bmesh.ops.dissolve_degenerate(bm, edges=bm.edges, dist=1e-6)
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        if bevel:
            edges = [e for e in bm.edges if len(e.link_faces) == 2 and e.calc_face_angle(0) > math.radians(angle)]
            if edges: bmesh.ops.bevel(bm, geom=edges, offset=bevel, segments=seg, profile=0.5, affect='EDGES', clamp_overlap=True)
        for f in bm.faces: f.smooth = bool(bevel) or len(faces) > 6; f.material_index = mat
        bm.to_mesh(me); bm.free()
        ob = bpy.data.objects.new("part", me); bpy.context.collection.objects.link(ob); self.parts.append(ob)
        return ob

    def box(self, at, size, mat=DARK, bevel=0.004, frame=None, taper=1.0, seg=1):
        x, y, z = (s / 2 for s in size); pts = []
        for sy in (-1, 1):
            k = taper if sy > 0 else 1
            pts += [(-x*k, sy*y, -z*k), (x*k, sy*y, -z*k), (x*k, sy*y, z*k), (-x*k, sy*y, z*k)]
        r, up, f = frame or (V((1, 0, 0)), V((0, 1, 0)), V((0, 0, 1)))
        pts = [V(at) + r*p[0] + up*p[1] + f*p[2] for p in pts]
        return self.mesh(pts, [(0,1,2,3), (7,6,5,4), (0,4,5,1), (1,5,6,2), (2,6,7,3), (3,7,4,0)], mat, 0 if self.crisp and max(size) < 1.2 or min(size) < .001 else min(bevel, min(size) * .3), seg)

    def loft(self, rings, mat, bevel=0.0, caps=True, closed=True, seg=1, angle=35):
        n = len(rings[0]); pts = [p for r in rings for p in r]; faces = []
        for i in range(len(rings) - 1):
            for j in range(n if closed else n - 1):
                k = (j + 1) % n; faces.append((i*n + j, i*n + k, (i+1)*n + k, (i+1)*n + j))
        if caps: faces += [tuple(range(n)), tuple(range((len(rings)-1)*n, len(rings)*n))]
        return self.mesh(pts, faces, mat, bevel, seg, angle)

    def lathe(self, at, profile, mat, sides=28, axis='z', bevel=0.0, start=0, sweep=1.0, loop=False):
        """Turns (radius, along) pairs round an axis."""
        rings = []
        for r, d in profile:
            ring = []
            for j in range(sides + (0 if sweep == 1 else 1)):
                a = (start + sweep * j / sides) * math.tau; c, s = r * math.cos(a), r * math.sin(a)
                ring.append(V(at) + V({'z': (c, s, d), 'x': (d, c, s), 'y': (c, d, s)}[axis]))
            rings.append(ring)
        if loop: rings.append(rings[0])
        return self.loft(rings, mat, bevel, caps=not loop and profile[0][0] > 1e-4, closed=sweep == 1)

    def tube(self, path, r, mat=METAL, sides=8):
        path = [V(p) for p in path]; rings = []
        for i, p in enumerate(path):
            d = (path[min(i+1, len(path)-1)] - path[max(i-1, 0)]).normalized()
            a = d.cross(V((0, 1, 0)) if abs(d.y) < .9 else V((1, 0, 0))).normalized(); b = d.cross(a)
            rings.append([p + (a * math.cos(t * math.tau / sides) + b * math.sin(t * math.tau / sides)) * r for t in range(sides)])
        return self.loft(rings, mat)

    APART = 400.0
    def group(self, name):
        """Ends one model of several in a file: moves it out of the others' way."""
        done = sum(n for _, n in self.groups); k = len(self.groups)
        for ob in self.parts[done:]: ob.location = out((0, 0, k * self.APART))
        self.groups.append((name, len(self.parts) - done))

    # --- laid over a surface ----------------------------------------------
    def frame(self, S, u, v, flip=1):
        e = 1e-3; p = V(S(u, v)); du = (V(S(min(u+e, 1), v)) - V(S(max(u-e, 0), v))); dv = (V(S(u, min(v+e, 1))) - V(S(u, max(v-e, 0))))
        if du.length < 1e-9 or dv.length < 1e-9: return p, None
        n = du.cross(dv).normalized() * flip; f = du.normalized(); r = f.cross(n).normalized() * -1
        return p, (r, n, f)

    def sheet(self, S, mat, nu=40, nv=24):
        pts = [S(i / nu, j / nv) for i in range(nu + 1) for j in range(nv + 1)]; m = nv + 1
        return self.mesh(pts, [(i*m+j, i*m+j+1, (i+1)*m+j+1, (i+1)*m+j) for i in range(nu) for j in range(nv)], mat)

    def plate(self, S, corners, lift, thick, mat=ARMOUR, flip=1, nu=6, nv=5, bevel=0.0028, seg=1):
        """One armour plate: four (u, v) corners, floating `lift` off the skin."""
        a, b, c, d = corners; top, low = [], []
        for i in range(nu + 1):
            for j in range(nv + 1):
                s, t = i / nu, j / nv
                u = lerp(lerp(a[0], b[0], s), lerp(d[0], c[0], s), t); v = lerp(lerp(a[1], b[1], s), lerp(d[1], c[1], s), t)
                p, fr = self.frame(S, u, v, flip); n = fr[1] if fr else V((0, 0, 1))
                top.append(p + n * (lift + thick)); low.append(p + n * (lift - .010))
        m = nv + 1; N = len(top); q = lambda i, j: i * m + j
        faces = [(q(i,j), q(i,j+1), q(i+1,j+1), q(i+1,j)) for i in range(nu) for j in range(nv)]
        rim = [q(i, 0) for i in range(nu)] + [q(nu, j) for j in range(nv)] + [q(i, nv) for i in range(nu, 0, -1)] + [q(0, j) for j in range(nv, 0, -1)]
        faces += [(x, y, y + N, x + N) for x, y in zip(rim, rim[1:] + rim[:1])]
        return self.mesh(top + low, faces, mat, min(bevel, thick * .45), seg, 40)

    def tiles(self, S, us, vs, gap, lift, thick, mat=ARMOUR, flip=1, skip=(), jitter=.35, split=.0, **kw):
        """Armour over a whole patch: a grid of plates with uneven heights."""
        for i, (u0, u1) in enumerate(zip(us, us[1:])):
            for j, (v0, v1) in enumerate(zip(vs, vs[1:])):
                if (i, j) in skip: continue
                gu, gv = gap; t = thick * (1 + jitter * (self.rnd.random() - .5) * 2); cells = [(u0, u1, v0, v1)]
                if self.rnd.random() < split:
                    m = lerp(u0, u1, self.rnd.uniform(.35, .65)); cells = [(u0, m, v0, v1), (m, u1, v0, v1)]
                for a, b, c, d in cells: self.plate(S, [(a+gu, c+gv), (b-gu, c+gv), (b-gu, d-gv), (a+gu, d-gv)], lift, t, mat, flip, **kw)

    def clutter(self, S, urange, vrange, count, size, flip=1, lift=0.0, mats=(DARK, METAL, DARK, RUBBER)):
        """Small machinery: boxes, cans, ribbed blocks and pipes on the skin."""
        R = self.rnd
        for _ in range(count):
            u, v = R.uniform(*urange), R.uniform(*vrange); p, fr = self.frame(S, u, v, flip)
            if not fr: continue
            r, n, f = fr; s = size * R.uniform(.5, 1.5); mat = R.choice(mats); kind = R.random(); p = p + n * lift
            if kind < .45: self.box(p + n * s * .15, (s * R.uniform(.4, 1.1), s * R.uniform(.3, .7), s * R.uniform(.5, 1.8)), mat, s * .07, fr, R.uniform(.7, 1))
            elif kind < .65:
                k = R.randint(3, 4 if self.crisp else 6)
                for i in range(k): self.box(p + f * (i - k/2) * s * .30 + n * s * .15, (s * .9, s * .4, s * .13), mat, s * .03, fr)
            elif kind < .82: self.tube([p - f * s * .9 + n * s * .18, p + f * s * .9 + n * s * .18], s * .16, mat, 4 if self.crisp else 6); self.tube([p - f * s * .35 + n * s * .18, p + f * s * .35 + n * s * .18], s * .24, METAL, 5 if self.crisp else 6)
            else: self.tube([p - f * s + r * s * .3, p - f * s * .8 + r * s * .3 + n * s * .3, p + f * s * .6 + r * s * .3 + n * s * .3, p + f * s * .8 - r * s * .2 + n * s * .3, p + f * s * 1.4 - r * s * .2], s * .08, METAL, 3 if self.crisp else 5)

    # --- finishing --------------------------------------------------------
    def join(self):
        bpy.ops.object.select_all(action='DESELECT')
        for i in range(6):
            if len(bpy.data.materials) <= i: bpy.data.materials.new(f"m{i}")
        mats = list(bpy.data.materials)[:6]
        for ob in self.parts:
            for m in mats: ob.data.materials.append(m)
            ob.select_set(True)
        bpy.context.view_layer.objects.active = self.parts[0]; bpy.ops.object.join(); ob = bpy.context.object; bpy.ops.object.transform_apply(location=True, rotation=False, scale=False); ob.name = self.name
        # Nothing past the middle: the other half is this one mirrored.
        bm = bmesh.new(); bm.from_mesh(ob.data)
        bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=(0, 0, 0), plane_no=(-1, 0, 0), clear_outer=True, dist=1e-6)
        bmesh.ops.triangulate(bm, faces=bm.faces); bm.to_mesh(ob.data); bm.free()
        w = ob.modifiers.new("w", 'WEIGHTED_NORMAL'); w.keep_sharp = True; w.weight = 80
        bpy.ops.object.modifier_apply(modifier="w")
        self.ob = ob; print(self.name, "triangles", len(ob.data.polygons)); return ob

    def unwrap(self, size):
        bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT')
        bpy.ops.uv.smart_project(angle_limit=math.radians(60), island_margin=0.0, correct_aspect=False, scale_to_bounds=False)
        bpy.ops.uv.select_all(action='SELECT'); bpy.ops.uv.average_islands_scale()
        bpy.ops.uv.pack_islands(rotate=True, margin_method='FRACTION', margin=1.6 / size)
        bpy.ops.object.mode_set(mode='OBJECT')

    def save(self, folder):
        """Positions, normals and UVs in 16 bytes a corner, gzipped."""
        me = self.ob.data; uv = me.uv_layers.active.data; seen, verts, index = {}, [], []
        shift = lambda z: self.APART * round(z / self.APART) if self.groups else 0
        co = [home(v.co) for v in me.vertices]; co = [(x, y, z - shift(z)) for x, y, z in co]; big = max(max(abs(c) for c in p) for p in co); normals = me.corner_normals
        mat = [0] * len(me.loops)
        for f in me.polygons:
            for l in f.loop_indices: mat[l] = f.material_index + (8 if self.splits and home(f.center)[2] > 0 else 0)
        for loop in me.loops:
            n = home(normals[loop.index].vector); t = uv[loop.index].uv
            key = (*(round(c / big * 32767) for c in co[loop.vertex_index]), mat[loop.index], *(round(max(-1, min(1, c)) * 127) for c in n), 0, round(max(0, min(1, t.x)) * 65535), round(max(0, min(1, t.y)) * 65535))
            if key not in seen: seen[key] = len(verts); verts.append(key)
            index.append(seen[key])
        # Drawn in the order the graphics chip likes: neighbours together.
        table = []
        if self.groups:
            sets = [[] for _ in self.groups]
            for n, f in enumerate(me.polygons): sets[round(home(f.center)[2] / self.APART)] += index[n * 3:n * 3 + 3]
            index = []
            for (name, _), s in zip(self.groups, sets): table += [len(index), len(s)]; index += s; print(name, len(s) // 3)
            index, table = order([v[:3] for v in verts], index, list(zip(table[::2], table[1::2])), 1.7 / big * 32767)
        raw = struct.pack("<IIfI", len(verts), len(index), big, len(table) // 3) + b"".join(struct.pack("<4h4b2H", *v) for v in verts) + struct.pack(f"<{len(index)}I", *index) + struct.pack(f"<{len(table)}I", *table)
        path = os.path.join(folder, f"{self.name}.bin"); open(path, "wb").write(gzip.compress(raw, 9, mtime=0))
        print(self.name, "corners", len(verts), "indices", len(index), "kB", os.path.getsize(path) // 1000)
