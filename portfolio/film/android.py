"""The robot, built to look real: painted shells over black machinery, one glass eye.
Same joints as film/robot.py, so the same poses work. Made for Cycles."""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *
from robot import Robot

HERE = os.environ["LAB"] # where the downloads and the frames are; see render.sh


# --- materials: what a camera sees on real things ---------------------------
class Net:
    """Shorthand for wiring a material."""
    def __init__(self, name):
        self.m = bpy.data.materials.new(name); self.m.use_nodes = True; self.t = self.m.node_tree; self.b = self.t.nodes["Principled BSDF"]
        co = self.add("TexCoord"); self.at = co.outputs["Object"]
    def add(self, kind, **kw):
        n = self.t.nodes.new("ShaderNode" + kind)
        for k, v in kw.items(): setattr(n, k, v)
        return n
    def put(self, sock, v):
        if isinstance(v, bpy.types.NodeSocket): self.t.links.new(v, sock)
        elif isinstance(v, tuple) and len(v) == 3 and sock.type == 'RGBA': sock.default_value = (*v, 1)
        else: sock.default_value = v
    def set(self, **kw):
        for k, v in kw.items(): self.put(self.b.inputs[k.replace("_", " ")], v)
    def noise(self, scale, detail=6, rough=.6, stretch=None, seed=0):
        n = self.add("TexNoise"); mp = self.add("Mapping"); self.put(mp.inputs["Vector"], self.at); mp.inputs["Location"].default_value = (seed * 3.1, seed * 1.7, seed * 2.3)
        if stretch: mp.inputs["Scale"].default_value = stretch
        self.put(n.inputs["Vector"], mp.outputs[0]); n.inputs["Scale"].default_value = scale; n.inputs["Detail"].default_value = detail; n.inputs["Roughness"].default_value = rough; return n.outputs[0]
    def ramp(self, v, a, z, lo=0., hi=1.):
        r = self.add("MapRange", interpolation_type='SMOOTHSTEP'); self.put(r.inputs["Value"], v)
        for k, x in (("From Min", a), ("From Max", z), ("To Min", lo), ("To Max", hi)): self.put(r.inputs[k], x)
        return r.outputs[0]
    def math(self, op, a, b=0.):
        n = self.add("Math", operation=op, use_clamp=op in ("ADD", "SUBTRACT")); self.put(n.inputs[0], a); self.put(n.inputs[1], b); return n.outputs[0]
    def mix(self, k, a, z):
        x = self.add("Mix", data_type='RGBA'); s = [i for i in x.inputs if i.enabled]
        for q, v in zip(s, (k, a, z)): self.put(q, v)
        return next(o for o in x.outputs if o.enabled)
    def edges(self, r=.004):
        """1 on sharp corners: where paint goes first."""
        bv = self.add("Bevel", samples=6); bv.inputs["Radius"].default_value = r; g = self.add("NewGeometry"); d = self.add("VectorMath", operation='DOT_PRODUCT'); self.put(d.inputs[0], bv.outputs[0]); self.put(d.inputs[1], g.outputs["Normal"]); return self.math("SUBTRACT", 1., d.outputs["Value"])
    def hollows(self, dist=.05):
        ao = self.add("AmbientOcclusion", samples=6); ao.inputs["Distance"].default_value = dist; return self.math("SUBTRACT", 1., ao.outputs["AO"])
    def bump(self, h, strength=.2, dist=.001, bevel=.0012):
        b = self.add("Bump"); b.inputs["Strength"].default_value = strength; b.inputs["Distance"].default_value = dist; self.put(b.inputs["Height"], h)
        if bevel: bv = self.add("Bevel", samples=4); bv.inputs["Radius"].default_value = bevel; self.put(b.inputs["Normal"], bv.outputs[0])
        self.put(self.b.inputs["Normal"], b.outputs[0])


def paint(name, colour, wear=.5, grime=.5, rough=.38):
    n = Net(name); big, mid, fine = n.noise(3, 8, .65), n.noise(22, 8, .7, seed=1), n.noise(260, 3, .6, seed=2)
    edge = n.math("MULTIPLY", n.edges(.005), n.ramp(mid, .30, .62, 0, 14 * wear)); chip = n.ramp(n.math("ADD", edge, n.ramp(n.math("MULTIPLY", mid, n.ramp(big, .4 - max(0, wear - .6) * .25, .7 - max(0, wear - .6) * .3)), .50 - wear * .14, .53 - wear * .14)), .45, .55)
    scr = n.ramp(n.noise(9, 2, .5, (60, 1.2, 60), 3), .70, .74); scr2 = n.ramp(n.noise(7, 2, .5, (1.5, 50, 40), 4), .71, .75); scratch = n.math("MULTIPLY", n.math("ADD", scr, scr2), n.ramp(big, .40, .60, 0, .8 * wear + .1))
    dirt = n.math("MULTIPLY", n.math("ADD", n.ramp(n.hollows(.07), .12, .62), n.math('ADD', n.ramp(big, .46, .74, 0, .55), n.ramp(n.noise(5, 7, .7, (7, 7, .9), 6), .52, .72, 0, .55))), grime)
    fade = n.mix(n.ramp(mid, .3, .7, 0, .22), colour, tuple(min(1, c * .72 + .03) for c in colour)); c = n.mix(dirt, fade, (.035, .028, .020)); c = n.mix(scratch, c, tuple(min(1, c * .6 + .25) for c in colour)); c = n.mix(chip, c, n.mix(n.ramp(fine, .4, .6), (.20, .185, .165), (.36, .34, .31)) if wear < .8 else n.mix(n.ramp(mid, .42, .60), (.10, .035, .012), (.24, .20, .16)))
    r = n.math("ADD", n.ramp(mid, .25, .75, rough - .10, rough + .14), n.math("MULTIPLY", dirt, .35)); n.set(Base_Color=c, Metallic=chip if wear < .8 else n.math('MULTIPLY', chip, .45), Roughness=n.math("ADD", r, n.math("MULTIPLY", chip, -.05)), Coat_Weight=.12, Coat_Roughness=.18)
    h = n.math("SUBTRACT", n.math("MULTIPLY", fine, .10), n.math("ADD", chip, n.math("MULTIPLY", scratch, .3))); n.bump(h, .35, .0006); return n.m
def metal(name, colour=(.50, .48, .45), rough=.24, grime=.4, brushed=False):
    n = Net(name); mid, fine = n.noise(18, 8, .7), n.noise(160, 3, .6, (1, 1, 18) if brushed else None, 1); dirt = n.math("MULTIPLY", n.math("ADD", n.ramp(n.hollows(.03), .25, .8), n.ramp(mid, .52, .75, 0, .5)), grime)
    n.set(Base_Color=n.mix(dirt, colour, (.03, .025, .02)), Metallic=n.ramp(dirt, 0, 1, 1., .4), Roughness=n.math("ADD", n.ramp(mid, .3, .7, rough - .08, rough + .16), n.math("MULTIPLY", dirt, .4))); n.bump(fine, .10 if not brushed else .16, .0004); return n.m
def rubber(name, colour=(.012, .012, .013), rough=.62):
    n = Net(name); mid = n.noise(30, 6, .6); dust = n.ramp(n.noise(6, 8, .7, seed=5), .5, .8, 0, .35); n.set(Base_Color=n.mix(dust, colour, (.10, .09, .075)), Roughness=n.ramp(mid, .3, .7, rough - .1, rough + .15)); n.bump(n.noise(400, 2), .12, .0004); return n.m
def glass(name, colour=(1, 1, 1), rough=0.):
    n = Net(name); n.set(Base_Color=colour, Transmission_Weight=1., Roughness=rough, IOR=1.5); return n.m


_box = box
def box(size, m, at=(0, 0, 0), turn=(0, 0, 0), parent=None, bevel=.01, **k):
    o = _box(size, m, at, turn, parent, bevel, **k)
    if not bevel:
        for f in o.data.polygons: f.use_smooth = False
    return o
def pane_(name, tint=(.8, .88, .88), shine=.035):
    """A window: see straight through it, with a reflection on top."""
    m = bpy.data.materials.new(name); m.use_nodes = True; t = m.node_tree; add = lambda k: t.nodes.new("ShaderNode" + k); g, c, x, f = add("BsdfGlossy"), add("BsdfTransparent"), add("MixShader"), add("Fresnel"); f.inputs[0].default_value = 1.35; g.inputs["Roughness"].default_value = shine; c.inputs[0].default_value = (*tint, 1)
    t.links.new(f.outputs[0], x.inputs[0]); t.links.new(c.outputs[0], x.inputs[1]); t.links.new(g.outputs[0], x.inputs[2]); t.links.new(x.outputs[0], t.nodes["Material Output"].inputs[0]); return m


# --- shells ------------------------------------------------------------------
def loft(rings, m, at=(0, 0, 0), turn=(0, 0, 0), parent=None, n=64, thick=.006, cuts=(), sub=2, open_=None, name="shell"):
    """A body of rounded sections: (z, half width, half depth, squareness, x, y).
    `open_` leaves only the part of each ring between two angles, for a plate."""
    pts, faces = [], []; full = open_ is None; a0, a1 = (0, math.tau) if full else [rad(v) for v in open_]; cols = n if full else n + 1
    for z, w, d, p, *o in rings:
        ox, oy = (o + [0, 0])[:2]
        for i in range(cols): a = a0 + (a1 - a0) * i / n; c, s = math.cos(a), math.sin(a); e = 2 / p; pts.append((ox + w * math.copysign(abs(c) ** e, c), oy + d * math.copysign(abs(s) ** e, s), z))
    for k in range(len(rings) - 1):
        for i in range(n): j = (i + 1) % n if full else i + 1; faces.append((k * cols + i, k * cols + j, (k + 1) * cols + j, (k + 1) * cols + i))
    me = bpy.data.meshes.new(name); me.from_pydata(pts, [], faces); bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(me); bm.free()
    ob = give(me, m, name, parent, at, turn)
    if sub: s = ob.modifiers.new("s", 'SUBSURF'); s.levels = s.render_levels = sub
    if thick: t = ob.modifiers.new("t", 'SOLIDIFY'); t.thickness = thick; t.offset = -1; t.use_even_offset = True
    for size, p, r in cuts:
        c = box(size, None, p, r, None, bevel=0, name="cut"); c.parent = ob; c.hide_render = True; c.display_type = 'WIRE'; b = ob.modifiers.new("c", 'BOOLEAN'); b.object = c; b.operation = 'DIFFERENCE'; b.solver = 'EXACT'
    b = ob.modifiers.new("b", 'BEVEL'); b.width = min(.0016, (thick or .01) * .3); b.segments = 2; b.limit_method = 'ANGLE'; b.angle_limit = rad(40); w = ob.modifiers.new("w", 'WEIGHTED_NORMAL'); w.keep_sharp = True
    return ob
def bolt(p, turn, parent, m, r=.006):
    o = lathe([(0, .0035), (r * .45, .0035), (r * .5, .0005), (r * .52, .0005), (r * .56, .004), (r * .92, .004), (r, .003), (r, -.004)], m, p, turn, parent, sides=20, name="bolt"); return o
def motor(m, dark, parent, r=.055, w=.10, at=(0, 0, 0), turn=(0, 90, 0), bolts=8):
    """A joint motor: a finned drum with a bolted cap at each end."""
    hold = empty(at, parent, "motor"); hold.rotation_euler = [rad(v) for v in turn]; h = w / 2; prof = [(r * .55, -h), (r * .9, -h), (r, -h + .006), (r, -h + .018)]
    for i in range(5): z = -h + .024 + i * (w - .048) / 5; g = (w - .048) / 5; prof += [(r * .86, z), (r * .86, z + g * .45), (r * .98, z + g * .5), (r * .98, z + g)]
    lathe(prof + [(r, h - .018), (r, h - .006), (r * .9, h), (r * .55, h)], dark, parent=hold, sides=56)
    for s in (-1, 1):
        lathe([(0, s * (h + .004)), (r * .30, s * (h + .004)), (r * .34, s * (h - .001)), (r * .56, s * (h - .001)), (r * .58, s * (h + .006)), (r * .80, s * (h + .006)), (r * .84, s * h)], m, parent=hold, sides=56)
        for i in range(bolts): a = i / bolts * math.tau; bolt((r * .69 * math.cos(a), r * .69 * math.sin(a), s * (h + .006)), (0 if s > 0 else 180, 0, 0), hold, dark, r * .085)
    return hold
def ram(a, z, parent, m, dark, r=.011):
    """A hydraulic ram from a to z."""
    a, z = V(a), V(z); h = empty(a, parent, "ram"); h.rotation_mode = 'QUATERNION'; h.rotation_quaternion = (z - a).to_track_quat('Z', 'Y'); L = (z - a).length
    lathe([(0, 0), (r * 1.25, 0), (r * 1.25, .012), (r, .016), (r, L * .55), (r * 1.2, L * .555), (r * 1.2, L * .60), (r * .6, L * .61)], dark, parent=h, sides=28); lathe([(r * .52, L * .5), (r * .52, L * .97)], m, parent=h, sides=24); ball(r * 1.05, m, (0, 0, L), h); ball(r * 1.05, m, (0, 0, 0), h)
def wires(path, m, parent, count=4, r=.0045, spread=.010, seed=1):
    R = random.Random(seed)
    for _ in range(count): off = V([R.uniform(-1, 1) * spread for _ in range(3)]); tube([tuple(V(p) + off * (1 if 0 < i < len(path) - 1 else .5) + V([R.uniform(-1, 1) * spread * .4 for _ in range(3)])) for i, p in enumerate(path)], r * R.uniform(.7, 1.2), m, parent)


class Android(Robot):
    def __init__(self, at=(0, 0, 0), yaw=0, age=0., power=5., eye=(1, .22, .025), colour=(.50, .48, .43), second=(.55, .085, .012)):
        """`age` 1 is the wreck of 1958, 0 is new."""
        k = f"{age:.1f}"; P = paint("shell" + k, colour, .25 + age * .7, .25 + age * .6, .32 + age * .16); A = paint("accent" + k, second, .3 + age * .7, .3 + age * .5, .34 + age * .1)
        M = metal("alu" + k, grime=.35 + age * .4); C = metal("chrome", (.62, .61, .60), .10, .25); D = metal("cast" + k, (.055, .056, .06), .42, .5); R = rubber("rubber"); B = rubber("cable", (.015, .015, .016), .42); W = rubber("cable2", (.28, .05, .012), .45); self.mats = dict(P=P, A=A, M=M, D=D, R=R); self.J = J = {}
        E = self.glow = bpy.data.materials.new("eye"); E.use_nodes = True; b = E.node_tree.nodes["Principled BSDF"]; b.inputs["Base Color"].default_value = (.01, .01, .01, 1); b.inputs["Emission Color"].default_value = (*eye, 1); self.light = b.inputs["Emission Strength"]; self.light.default_value = power
        root = self.root = empty(at, name="robot"); root.rotation_euler.z = rad(yaw)
        def joint(name, parent, p): J[name] = empty(p, parent, name); return J[name]
        hips = joint("hips", root, (0, 0, .98)); waist = joint("waist", hips, (0, 0, .06)); neck = joint("neck", waist, (0, 0, .59)); head = joint("head", neck, (0, 0, .045))

        # Hips: a cast block between two shells.
        loft([(-.07, .10, .085, 3), (-.03, .145, .10, 3.4), (.05, .15, .10, 3.4), (.07, .12, .085, 3)], D, parent=hips, thick=0); lathe([(0, .07), (.12, .07)], D, parent=hips)
        loft([(-.10, .075, .04, 3, 0, -.075), (-.03, .125, .06, 3, 0, -.075), (.055, .165, .062, 3, 0, -.068), (.075, .160, .058, 3, 0, -.062)], P, parent=hips, open_=(180, 360), thick=.007, cuts=[((.004, .2, .3), (.05, -.1, 0), (0, 14, 0)), ((.004, .2, .3), (-.05, -.1, 0), (0, -14, 0))])
        for s in (-1, 1): motor(M, D, hips, .066, .07, (s * .125, 0, -.05), (90, 0, 0)); [bolt((s * x, -.137, .035), (90, 0, 0), hips, D, .006) for x in (.03, .085)]
        # Waist: a stack of rings, rams each side, a loom up the back.
        for i in range(5): lathe([(.070, -.010), (.088, -.007), (.092, 0), (.088, .007), (.070, .010)], D if i % 2 else R, (0, 0, .085 + i * .021), parent=hips)
        for s in (-1, 1): ram((s * .105, -.045, .05), (s * .125, -.055, .20), hips, C, D, .012); ram((s * .10, .06, .05), (s * .11, .07, .20), hips, C, D, .012)
        wires([(-.03, .09, .02), (-.05, .14, .10), (-.03, .13, .2), (-.02, .10, .27)], B, hips, 5); wires([(.04, .09, .02), (.06, .13, .10), (.04, .12, .2), (.03, .10, .27)], W, hips, 2, .004)

        # Chest: a machine, and four plates hung on it.
        loft([(.12, .105, .085, 3), (.20, .15, .105, 3), (.34, .20, .12, 3), (.47, .21, .115, 3), (.53, .12, .085, 3)], D, parent=waist, thick=0); lathe([(0, .53), (.10, .53)], D, parent=waist)
        body = [(.17, .135, .120, 2.7, 0, .004), (.23, .175, .150, 2.7), (.32, .215, .172, 2.7), (.42, .235, .176, 2.8), (.50, .225, .155, 2.9, 0, .004), (.555, .165, .115, 2.8, 0, .012), (.575, .125, .090, 2.6, 0, .016)]
        seams = [((.0035, .6, .24), (0, -.1, .50), (0, 0, 0)), ((.7, .5, .0035), (0, -.1, .285), (0, 0, 0))] + [((.0035, .5, .40), (s * .150, -.12, .42), (0, s * -16, 0)) for s in (-1, 1)]
        hole = [((.0, 0, 0), (0, 0, 0), (0, 0, 0))][:0]; front = loft(body, P, parent=waist, open_=(188, 352), thick=.008, cuts=seams); loft(body, P, parent=waist, open_=(12, 168), thick=.008, cuts=[((.0035, .6, .6), (0, .1, .4), (0, 0, 0)), ((.7, .5, .0035), (0, .1, .36), (0, 0, 0))])
        c = lathe([(.066, -.2), (.066, .2)], None, (0, -.16, .40), (90, 0, 0), waist, name="cut"); c.hide_render = True; b = front.modifiers.new("h", 'BOOLEAN'); b.object = c; b.solver = 'EXACT'; front.modifiers.move(len(front.modifiers) - 1, 2)
        self.plate = ring = J["chest"] = empty((0, -.160, .40), waist, "chest"); ring.rotation_euler.x = rad(90)
        lathe([(.066, -.03), (.066, .014), (.061, .019), (.054, .019), (.050, .012), (.050, -.03)], M, parent=ring, sides=72, caps=False); lathe([(0, -.012), (.050, -.012)], D, parent=ring); [bolt((.058 * math.cos(i / 10 * math.tau), .058 * math.sin(i / 10 * math.tau), .016), (0, 0, 0), ring, D, .0042) for i in range(10)]
        for i in range(7): box((.082 if abs(i - 3) < 2 else .06, .0045, .008), D, (0, (i - 3) * .012, -.006), (35, 0, 0), ring, .0012)
        for s in (-1, 1):
            [bolt((s * x, y, z), (90, 0, s * t), waist, D, .0055) for x, y, z, t in ((.175, -.128, .47, 28), (.185, -.128, .34, 26), (.135, -.128, .235, 22), (.035, -.153, .235, 4))]
            loft([(-.055, .016, .008, 4), (.055, .016, .008, 4)], A, (s * .105, -.171, .47), (6, 90, s * -10), waist, thick=0, sub=0)
        for i in range(6): box((.10, .012, .006), D, (0, .168, .25 + i * .016), (28, 0, 0), waist, .002)
        self.back = J["back"] = empty((0, .20, .40), waist, "back"); box((.24, .06, .26), D, (0, .175, .43), parent=waist, bevel=.02)

        # Neck: a column, four rams, cables.
        lathe([(.050, -.07), (.042, -.02), (.042, .09)], M, parent=neck); [lathe([(.044, -.006), (.054, -.003), (.054, .003), (.044, .006)], R, (0, 0, -.045 + i * .018), parent=neck) for i in range(8)]
        for s in (-1, 1): ram((s * .085, -.03, -.055), (s * .055, -.055, .085), neck, C, D, .009); ram((s * .075, .06, -.055), (s * .05, .055, .085), neck, C, D, .009); wires([(s * .05, .08, -.08), (s * .09, .10, -.01), (s * .07, .09, .07), (s * .05, .05, .12)], B if s > 0 else W, neck, 3, .004, .007, 3)

        # Head: a helmet cut open for the eye.
        skull = [(.005, .085, .085, 2.5, 0, .012), (.03, .128, .128, 2.6, 0, .008), (.08, .158, .158, 2.7), (.15, .168, .172, 2.7), (.21, .160, .166, 2.6, 0, .003), (.255, .130, .138, 2.4, 0, .008), (.285, .080, .088, 2.2, 0, .012), (.296, .025, .03, 2, 0, .014)]
        s_ = loft(skull, P, parent=head, thick=.009, n=96, cuts=[((.0035, .5, .30), (0, .22, .22), (0, 0, 0)), ((.5, .34, .0035), (0, .16, .085), (0, 0, 0)), ((.0035, .3, .2), (.085, -.05, .28), (0, 0, 0)), ((.0035, .3, .2), (-.085, -.05, .28), (0, 0, 0))])
        c = lathe([(.122, -.12), (.122, .10)], None, (0, -.14, .155), (90, 0, 0), head, name="cut"); c.hide_render = True; b = s_.modifiers.new("h", 'BOOLEAN'); b.object = c; b.solver = 'EXACT'; s_.modifiers.move(len(s_.modifiers) - 1, 2)
        loft([(.02, .10, .10, 2.6), (.15, .15, .15, 2.6), (.27, .09, .09, 2.4)], D, (0, .008, 0), parent=head, thick=0)
        loft([(-.10, .012, .005, 4), (.09, .012, .005, 4)], A, (0, .02, .295), (90, 0, 0), head, thick=0, sub=0)
        for s in (-1, 1):
            motor(M, D, head, .052, .03, (s * .168, .012, .15), (0, 90, 0)); lathe([(.062, -.012), (.070, -.008), (.070, .006), (.064, .010), (.056, .010)], A, (s * .165, .012, .15), (0, s * 90, 0), head, sides=64, caps=False)
            lathe([(0, .004), (.009, .004), (.011, .001), (.011, -.02)], C, (s * .118, -.137, .245), (90, 0, s * 38), head, sides=24)
        lathe([(.010, 0), (.010, .012), (.004, .018), (.0032, .15), (0, .15)], M, (.105, .06, .245), (0, 10, 0), head, sides=16); self.tip = ball(.007, E, (.133, .06, .400), head)
        # The eye: real glass over a lit iris, at the bottom of a machined barrel.
        eye = J["eye"] = empty((0, -.140, .155), head, "eye"); eye.rotation_euler.x = rad(90)
        lathe([(.121, -.05), (.121, .030), (.117, .036), (.108, .036), (.104, .030), (.101, .012), (.094, .010), (.091, .002), (.084, .0), (.081, -.03)], M, parent=eye, sides=96, caps=False); lathe([(.1045, .031), (.1045, .034), (.1015, .034), (.1015, .012)], A, parent=eye, sides=96, caps=False)
        for i in range(60): a = i / 60 * math.tau; box((.002, .005, .010), D, (.1125 * math.cos(a), .1125 * math.sin(a), .033), (0, 0, math.degrees(a) + 90), eye, 0)
        lathe([(0, -.030), (.082, -.030)], D, parent=eye); iris = J["iris"] = empty((0, 0, -.012), eye, "iris")
        for i in range(12):
            a = i / 12 * math.tau; o = loft([(-.028, .010, .0008, 3), (.028, .020, .0008, 3)], M if i % 2 else D, parent=iris, thick=0, sub=0); o.location = (.060 * math.cos(a), .060 * math.sin(a), i % 2 * .0015); o.rotation_euler = (rad(90), rad(24), 0); o.rotation_euler = Euler((rad(-90), 0, a + math.pi / 2 + .4)).to_matrix().to_euler()
        lathe([(.036, .0), (.039, .004), (.043, .004), (.045, .0)], E, parent=iris, sides=64, caps=False); lathe([(0, .002), (.014, .002), (.016, -.003)], E, parent=iris, sides=48); lathe([(.016, -.004), (.018, .004), (.034, .004), (.036, -.004)], M, parent=iris, sides=64, caps=False)
        G = glass("lens", (.97, .98, 1)); lathe([(0, .040), (.03, .0375), (.055, .031), (.075, .022), (.090, .011), (.090, .006), (.06, .012), (.03, .016), (0, .017)], G, parent=eye, sides=96)
        for name, up in (("lidt", 1), ("lidb", -1)):
            lid = joint(name, eye, (0, 0, -.006)); n = 40; m_ = 12; pts = []
            for i in range(n + 1):
                for j in range(m_ + 1): a, c = i / n * math.pi, j / m_ * math.pi / 2; pts.append((.100 * math.cos(a), up * .100 * math.sin(a) * math.cos(c), .100 * math.sin(a) * math.sin(c) * .62 + .006))
            me = bpy.data.meshes.new("lid"); me.from_pydata(pts, [], [(i * (m_ + 1) + j, i * (m_ + 1) + j + 1, (i + 1) * (m_ + 1) + j + 1, (i + 1) * (m_ + 1) + j) for i in range(n) for j in range(m_)]); o = give(me, P, "lid", lid); so = o.modifiers.new("t", 'SOLIDIFY'); so.thickness = .004

        for s, side in ((-1, "l"), (1, "r")):
            # Arm.
            sh = joint("sh" + side, waist, (s * .300, 0, .475)); motor(M, D, sh, .062, .12); motor(M, D, sh, .050, .10, (0, 0, -.045), (90, 0, 0))
            loft([(-.075, .070, .088, 2.6, s * .034), (-.03, .086, .100, 2.6, s * .026), (.03, .088, .098, 2.5, s * .012), (.07, .066, .076, 2.4, s * -.002), (.092, .030, .036, 2.2, s * -.010), (.097, .008, .01, 2, s * -.012)], P, parent=sh, thick=.007, cuts=[((.12, .4, .10), (s * -.075, 0, -.055), (0, 0, 0)), ((.4, .0035, .3), (0, -.052, .0), (0, 0, 0)), ((.4, .0035, .3), (0, .052, 0), (0, 0, 0))])
            loft([(-.072, .072, .040, 3, s * .036), (-.055, .080, .044, 3, s * .034)], A, (0, 0, 0), parent=sh, thick=.004, open_=(-60, 60) if s > 0 else (120, 240)); lathe([(.034, -.06), (.034, -.30)], M, parent=sh)
            loft([(-.095, .045, .050, 2.8), (-.13, .054, .060, 2.8), (-.20, .055, .062, 2.8), (-.255, .046, .052, 2.8), (-.275, .042, .046, 2.8)], P, parent=sh, thick=.006, cuts=[((.0035, .3, .4), (0, -.1, -.2), (0, 0, 0)), ((.3, .3, .0035), (0, 0, -.232), (0, 0, 0)), ((.03, .2, .07), (s * -.06, 0, -.17), (0, 0, 0))])
            [bolt((s * .0545, y, z), (0, s * 90, 0), sh, D, .005) for y in (-.022, .022) for z in (-.145, -.215)]
            el = joint("el" + side, sh, (0, 0, -.33)); motor(M, D, el, .046, .094); ram((0, .045, -.02), (0, .052, -.16), el, C, D, .010); wires([(s * .02, .045, .08), (s * .03, .085, .01), (s * .02, .07, -.08), (0, .04, -.13)], B, el, 3, .004, .006, 5)
            loft([(-.045, .036, .044, 2.8), (-.075, .050, .060, 2.8), (-.13, .056, .064, 2.8, 0, .003), (-.20, .047, .053, 2.8, 0, .002), (-.262, .037, .041, 2.8), (-.275, .035, .038, 2.8)], P, parent=el, thick=.006, cuts=[((.0035, .3, .5), (s * .012, -.1, -.2), (0, 0, 0)), ((.3, .3, .0035), (0, 0, -.225), (0, 0, 0)), ((.05, .012, .07), (0, .06, -.14), (0, 0, 0))])
            loft([(-.235, .0445, .050, 2.8, 0, .001), (-.250, .0415, .0465, 2.8)], A, parent=el, thick=.003); [bolt((s * .0545, y, -.11), (0, s * 90, 0), el, D, .005) for y in (-.02, .026)]; lathe([(.028, -.05), (.028, -.30)], M, parent=el)
            # Hand: a palm, three fingers and a thumb, each a chain of links on pins.
            wr = joint("wr" + side, el, (0, 0, -.31)); motor(M, D, wr, .024, .058, bolts=6); loft([(.0, .026, .018, 3), (-.03, .040, .020, 3.4), (-.085, .046, .019, 3.6), (-.105, .042, .015, 3.4)], D, parent=wr, thick=0); lathe([(0, -.105), (.02, -.105)], D, parent=wr); loft([(-.022, .034, .010, 3.4), (-.05, .040, .011, 3.6), (-.092, .042, .010, 3.6)], P, (0, .014, 0), parent=wr, thick=.004); [bolt((x, .026, -.075), (-90, 0, 0), wr, D, .004) for x in (-.024, .024)]
            for f in range(4):
                th = f == 3; b = joint(f"f{side}{f}", wr, (-s * .040, -.013, -.068) if th else ((f - 1) * .030, 0, -.108)); b.rotation_euler = (0, rad(s * 42) if th else 0, 0); l1, l2 = (.056, .046) if th else (.050, .044); r = .0105
                lathe([(r * .9, -.012), (r * 1.05, -.010), (r * 1.05, .010), (r * .9, .012)], M, turn=(0, 90, 0), parent=b, sides=28); loft([(-.006, .0095, .0095, 3), (-l1 * .5, .0115, .0115, 3), (-l1 - .001, .0090, .0095, 3)], P, parent=b, thick=0, n=28); c = joint(f"g{side}{f}", b, (0, 0, -l1 - .008))
                lathe([(r * .8, -.011), (r * .95, -.009), (r * .95, .009), (r * .8, .011)], M, turn=(0, 90, 0), parent=c, sides=28); loft([(-.005, .0085, .0085, 3), (-l2 * .5, .0100, .0100, 3), (-l2, .0080, .0085, 2.6)], D, parent=c, thick=0, n=28); loft([(-l2 * .45, .0098, .0098, 2.6, 0, -.0012), (-l2 * .9, .0092, .0096, 2.4, 0, -.0012), (-l2 - .006, .0055, .006, 2, 0, -.001), (-l2 - .009, .001, .001, 2)], R, parent=c, thick=0, n=28)
            # Leg.
            hp = joint("hp" + side, hips, (s * .125, 0, -.05)); motor(M, D, hp, .058, .11); lathe([(.038, -.05), (.038, -.36)], M, parent=hp)
            loft([(-.060, .056, .064, 2.8), (-.10, .072, .084, 2.8), (-.18, .075, .088, 2.8, 0, -.003), (-.27, .063, .073, 2.8), (-.315, .054, .061, 2.8)], P, parent=hp, thick=.007, cuts=[((.3, .0035, .5), (0, .018, -.2), (0, 0, 0)), ((.3, .3, .0035), (0, 0, -.285), (0, 0, 0)), ((.02, .06, .12), (s * .072, .045, -.18), (0, 0, 0))])
            loft([(-.105, .034, .010, 3.6, 0, -.084), (-.235, .028, .010, 3.6, 0, -.075)], A, parent=hp, thick=0, sub=0); [bolt((x, -.085, z), (90, 0, 0), hp, D, .0055) for x in (-.045, .045) for z in (-.13, -.215)]; ram((0, .062, -.08), (0, .055, -.33), hp, C, D, .013)
            kn = joint("kn" + side, hp, (0, 0, -.38)); motor(M, D, kn, .056, .115); loft([(.045, .036, .018, 3, 0, -.052), (0, .046, .024, 3, 0, -.056), (-.045, .038, .018, 3, 0, -.054)], P, parent=kn, thick=.006, open_=(180, 360)); lathe([(.032, -.05), (.032, -.42)], M, parent=kn)
            loft([(-.062, .048, .052, 2.8), (-.11, .063, .076, 2.8, 0, .006), (-.19, .066, .084, 2.8, 0, .010), (-.29, .052, .062, 2.8, 0, .004), (-.36, .041, .046, 2.8), (-.375, .038, .042, 2.8)], P, parent=kn, thick=.007, cuts=[((.3, .0035, .5), (0, .012, -.2), (0, 0, 0)), ((.3, .3, .0035), (0, 0, -.325), (0, 0, 0)), ((.05, .08, .10), (0, .10, -.20), (0, 0, 0))])
            loft([(-.335, .0475, .053, 2.8, 0, .002), (-.352, .0440, .050, 2.8, 0, .001)], A, parent=kn, thick=.003); [bolt((x, -.064, z), (90, 0, 0), kn, D, .0055) for x in (-.036, .036) for z in (-.13, -.26)]; wires([(s * .02, .055, .09), (s * .035, .10, 0), (s * .02, .10, -.08), (0, .07, -.14)], B, kn, 4, .0045, .007, 7); ram((s * .03, .06, -.27), (s * .03, .055, -.41), kn, C, D, .010)
            an = joint("an" + side, kn, (0, 0, -.43)); motor(M, D, an, .040, .086); loft([(-.020, .046, .062, 3, 0, .002), (-.05, .060, .110, 3.2, 0, -.035), (-.085, .068, .140, 3.4, 0, -.050), (-.098, .068, .142, 3.4, 0, -.050)], P, parent=an, thick=.007, cuts=[((.4, .0035, .3), (0, -.10, -.05), (0, 0, 0)), ((.4, .0035, .3), (0, .035, -.05), (0, 0, 0))])
            loft([(-.096, .069, .145, 3.4, 0, -.050), (-.122, .071, .148, 3.4, 0, -.050)], R, parent=an, thick=0, sub=0); lathe([(0, -.121), (.06, -.121)], R, parent=an, squash=(1, 2)); [box((.145, .006, .01), D, (0, -.18 + i * .022, -.120), parent=an, bevel=.001) for i in range(12)]
        self.stand()


def real(hdri, turn=0, power=1., samples=96, size=(1600, 900), exposure=0.):
    """Cycles on the GPU, lit by a real place."""
    s = bpy.context.scene; s.render.engine = 'CYCLES'; p = bpy.context.preferences.addons['cycles'].preferences; p.compute_device_type = 'METAL'; p.get_devices()
    for d in p.devices: d.use = d.type == 'METAL'
    c = s.cycles; c.device = 'GPU'; c.samples = samples; c.use_adaptive_sampling = True; c.adaptive_threshold = .02; c.use_denoising = True; c.denoiser = 'OPENIMAGEDENOISE'; c.denoising_use_gpu = True; c.max_bounces = 8; c.transmission_bounces = 6; c.transparent_max_bounces = 96; c.caustics_reflective = c.caustics_refractive = False; c.sample_clamp_indirect = 6
    s.render.resolution_x, s.render.resolution_y = size; s.render.use_persistent_data = True; s.view_settings.exposure = exposure; s.view_settings.look = 'AgX - Punchy' if 0 else 'AgX - Medium High Contrast'
    t = s.world.node_tree; bg = t.nodes["Background"]; e = t.nodes.new("ShaderNodeTexEnvironment"); e.image = bpy.data.images.load(os.path.join(HERE, "assets", "hdri", hdri + ".hdr")); mp = t.nodes.new("ShaderNodeMapping"); co = t.nodes.new("ShaderNodeTexCoord"); mp.inputs["Rotation"].default_value.z = rad(turn); t.links.new(co.outputs["Generated"], mp.inputs[0]); t.links.new(mp.outputs[0], e.inputs[0]); t.links.new(e.outputs[0], bg.inputs[0]); bg.inputs[1].default_value = power; return s
