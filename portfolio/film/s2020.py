"""2020, under the sea. A chain of 139 links finds the one shape it belongs in.
The shape is real: PDB 6Y4F, the tip of a bacterial hook, one of the targets AlphaFold got right at CASP14."""
from pathlib import Path; import sys; sys.path.insert(0, str(Path(__file__).parent))
from world import *
from hands import *
import android; worn = android.paint; android.paint = lambda n, c, w=.5, g=.5, r=.38: worn(n, c, -.8, .12, r - .06)
import numpy as np
T0 = time.time(); END = 250; s = fresh(); real("studio_small_08", 0, .012, 64); A0, A1 = 66, 168 # when it folds
for f, v in ((0, -5), (12, .35), (END, .35)): s.view_settings.exposure = v; s.view_settings.keyframe_insert("exposure", frame=f)
C = V((0, .44, 1.15)) # where the two hands meet
crane([(0, (.62, -1.55, 1.42), (.02, .8, 1.22), 30, C), (70, (.30, -1.05, 1.32), (.0, .7, 1.20), 36, C), (130, (-.10, -.66, 1.26), (0, .6, 1.17), 46, C), (182, (-.24, -.50, 1.24), (.0, .6, 1.175), 46, C), (END, (-.40, -1.30, 1.36), (.02, .85, 1.26), 34, C)], END, .005, 2.6)

# --- the cabin: a steel ball with one big window -----------------------------
hull = paint("hull", (.075, .085, .095), .15, .5, .42); rib = metal("rib", (.22, .23, .24), .34, .5); brass = metal("brass", (.52, .36, .16), .22, .35); dark = mat("dark", (.018, .020, .024), .5); black = rubber("seal"); WY, WZ, WR = 2.15, 1.36, .92
wall = lathe([(WR + .02, 0), (1.7, -.02), (2.1, -.42), (2.35, -1.2), (2.4, -2.6), (2.2, -4.4)], hull, (0, WY, WZ), (-90, 0, 0), sides=128, caps=False); t = wall.modifiers.new("t", 'SOLIDIFY'); t.thickness = .05
for rr, z, m in ((WR + .10, -.015, rib), (1.86, -.24, rib)): lathe([(rr - .07, z - .05), (rr - .07, z - .085), (rr + .07, z - .085), (rr + .07, z - .02)], m, (0, WY, WZ), (-90, 0, 0), sides=128, caps=False)
lathe([(WR - .005, .06), (WR - .005, -.075), (WR + .03, -.10), (WR + .055, -.075), (WR + .055, .0)], brass, (0, WY, WZ), (-90, 0, 0), sides=128, caps=False); [bolt(((WR + .10) * math.cos(i / 28 * math.tau), WY - .088, WZ + (WR + .10) * math.sin(i / 28 * math.tau)), (90, 0, 0), None, brass, .021) for i in range(28)]
glass_ = lathe([(0, 0), (WR, 0)], pane_("port", (.80, .93, .97), .01), (0, WY + .03, WZ), (-90, 0, 0), sides=128)
for y in (.9, -.4): lathe([(2.24, -.05), (2.18, -.05), (2.18, .05), (2.24, .05)], rib, (0, y, WZ), (90, 0, 0), sides=128, caps=False)
box((4.4, 5, .06), dark, (0, 0, .02), bevel=0)
def dial(x, y, z, yaw, r_, lit_, tilt=0): # gauges, faintly lit
    h = empty((x, y, z)); h.rotation_euler = (rad(90 + tilt), 0, rad(yaw)); lathe([(r_, -.03), (r_, .012), (r_ * .88, .014), (r_ * .86, .0), (0, 0)], brass, parent=h, sides=48); lathe([(0, .001), (r_ * .84, .001)], lit_, parent=h, sides=48); a = R.uniform(-2, 2); box((.004, r_ * .72, .002), dark, (-math.sin(a) * r_ * .3, math.cos(a) * r_ * .3, .003), (0, 0, math.degrees(a)), h, bevel=0); [box((.0025, r_ * .12, .001), dark, (r_ * .74 * math.cos(b), r_ * .74 * math.sin(b), .0025), (0, 0, math.degrees(b) - 90), h, bevel=0) for b in [i / 11 * 4.4 - .6 for i in range(12)]]
R = random.Random(4); amber, teal = mat("dialA", (1, .7, .4), glow=.28, tint=(1, .50, .18)), mat("dialT", (.5, .9, 1), glow=.22, tint=(.20, .70, 1))
for q in (-1, 1):
    for i in range(3):
        for j in range(3): dial(q * (1.40 + j * .17 + (i % 2) * .03), 1.62 - j * .20, .98 + i * .30, q * -38, R.choice((.052, .062, .072)), amber if (i + j) % 3 else teal)
    for k in range(4): tube([(q * (1.18 + k * .05), 1.98, .1), (q * (1.24 + k * .05), 1.92, .6), (q * (1.30 + k * .05), 1.86, .85)], .014, brass if k % 2 else rib); tube([(q * (1.2 + k * .06), 1.90, 2.05), (q * (.6 + k * .05), 1.85, 2.42 + k * .03), (0, 1.8, 2.52 + k * .03)], .014, rib)
plate = empty((0, WY - .16, .345)); plate.rotation_euler.x = rad(-8); box((.40, .014, .085), dark, (0, 0, 0), parent=plate, bevel=.004); pr = mat("print", (.8, .85, .9), glow=.7, tint=(.75, .85, 1)); logo("deepmind", mat("dm", (.1, .4, 1), glow=1.6, tint=(.10, .38, 1)), .046, (-.135, -.008, 0), (90, 0, 0), plate, .0004, 0); text("AlphaFold", pr, .046, (.035, -.008, -.001), (90, 0, 0), plate, .0004, "/System/Library/Fonts/Avenir Next.ttc")

# --- the sea -----------------------------------------------------------------
W_ = Net("sea"); g = W_.add("SeparateXYZ"); W_.put(g.inputs[0], W_.at); h = W_.ramp(g.outputs[2], -7, 12); W_.set(Base_Color=(0, 0, 0), Emission_Color=W_.mix(h, (.000, .010, .030), (.010, .22, .34)), Emission_Strength=W_.ramp(g.outputs[2], -8, 12, .15, 1.6), Roughness=1.); box((70, .1, 44), W_.m, (0, 26, 2), bevel=0)
ray = puff("ray", (.25, .75, .95)); beam = bpy.data.materials.new("beam"); beam.use_nodes = True; bt = beam.node_tree; bt.nodes.remove(bt.nodes["Principled BSDF"]); nd = lambda k: bt.nodes.new("ShaderNode" + k); e_, tr, ad, gr, co, pw = nd("Emission"), nd("BsdfTransparent"), nd("AddShader"), nd("TexGradient"), nd("TexCoord"), nd("Math"); gr.gradient_type = 'SPHERICAL'; bt.links.new(co.outputs["Object"], gr.inputs[0]); pw.operation = 'MULTIPLY'; bt.links.new(gr.outputs["Fac"], pw.inputs[0]); pw.inputs[1].default_value = .16; bt.links.new(pw.outputs[0], e_.inputs[1]); e_.inputs[0].default_value = (.25, .78, 1, 1); bt.links.new(e_.outputs[0], ad.inputs[0]); bt.links.new(tr.outputs[0], ad.inputs[1]); bt.links.new(ad.outputs[0], bt.nodes["Material Output"].inputs[0])
for i in range(9): # light coming down through the water
    me = bpy.data.meshes.new("beam"); me.from_pydata([(-1, 0, -1), (1, 0, -1), (1, 0, 1), (-1, 0, 1)], [], [(0, 1, 2, 3)]); o = give(me, beam, "beam", at=(-8 + i * 2.1 + R.uniform(-.6, .6), 13 + R.uniform(0, 5), 6), smooth=False); o.scale = (R.uniform(.25, .9), 1, 11); o.rotation_euler.y = rad(16 + R.uniform(-3, 3)); x = o.location.x; key(o, "location", (0, x), (END, x + R.uniform(-.9, .9)), index=0)
rock = photo("rock_face_03", 5, (.16, .24, .28))
def seabed(): # a slope with stones on it
    n = 90; vs = [(-22 + i * .5, 4.5 + j * .28, -3.4 + j * .035 + 1.5 * noise.hetero_terrain(V((i * .11, j * .07, 2.2)), .9, 2, 6, .6)) for j in range(n) for i in range(n)]; me = bpy.data.meshes.new("bed"); me.from_pydata(vs, [], [(j * n + i, j * n + i + 1, (j + 1) * n + i + 1, (j + 1) * n + i) for j in range(n - 1) for i in range(n - 1)]); give(me, rock, "bed")
seabed(); hl = lamp('SPOT', (-1.6, 2.7, 1.9), (-2.4, 12, -2.0), 2600, (.62, .90, 1), .1, 46, .8); hl2 = lamp('SPOT', (1.6, 2.7, 1.9), (3.2, 13, -1.6), 2600, (.62, .90, 1), .1, 46, .8); lamp('AREA', (0, 14, 14), (0, 9, -2), 2400, (.18, .60, .85), 14)
fishm = mat("fish", (.10, .16, .20), .3, .6); fm = loft([(-.5, .004, .06, 2), (-.42, .012, .012, 2), (-.2, .05, .10, 2), (.1, .07, .14, 2), (.36, .045, .09, 2), (.5, .008, .02, 2)], fishm, thick=0, sub=1); fm.hide_render = True
for i in range(34): # and something swimming past
    o = bpy.data.objects.new("fish", fm.data); bpy.context.collection.objects.link(o); [setattr(o.modifiers.new("s", 'SUBSURF'), "render_levels", 1)]; o.scale = (.34,) * 3; o.rotation_euler = (0, rad(90), 0); y, z, x0 = R.uniform(6.5, 9.5), R.gauss(1.9, .42), -9 - R.gauss(0, 1.1); sp = .036
    for f in range(0, END + 1, 10): o.location = (x0 + 2.6 + f * sp, y, z + .15 * math.sin(f * .05 + i)); o.rotation_euler = (0, rad(90), rad(8 * math.sin(f * .5 + i * 2))); o.keyframe_insert("location", frame=f); o.keyframe_insert("rotation_euler", frame=f)
bub = glass("bubble", (.9, .98, 1)); bm_ = ball(1, bub); bm_.hide_render = True
for i in range(70):
    o = bpy.data.objects.new("bubble", bm_.data); bpy.context.collection.objects.link(o); q = R.uniform(.006, .026); o.scale = (q, q, q * .85); x, y, z = R.choice((-1, 1)) * R.uniform(.25, .95), R.uniform(2.5, 4), R.uniform(-3.0, 2.4); [(setattr(o, "location", (x + .03 * math.sin(f * .25 + i), y, z + f * (.010 + q * .35))), o.keyframe_insert("location", frame=f)) for f in range(0, END + 1, 8)]
drops = bits(260, lambda R: [R.uniform(-3, 3), R.uniform(2.6, 7), R.uniform(-1.5, 4)], .006, mat("motes", (.5, .8, .9), glow=.35, tint=(.4, .8, 1)), 5, (.05, 0, -.03), .1, END)
print("FRAME place", round(time.time() - T0), flush=True)

# --- the robot ---------------------------------------------------------------
r = Android(at=(0, 1.02, -.33), yaw=0, age=.12, colour=(.40, .43, .47), second=(.02, .16, .42), eye=(.12, .70, 1)); r.root.scale = (.92,) * 3; p = r.pose; box((.55, .5, .42), dark, (0, 1.12, .24), bevel=.05); box((.55, .10, .75), dark, (0, 1.42, .75), (-8, 0, 0), bevel=.05)
p(0, dict(hpl=(-86, 0, -7), hpr=(-86, 0, 7), knl=(84, 0, 0), knr=(84, 0, 0), waist=(6, 0, 0)), keyed=False); bpy.context.view_layer.update()
for f, h in ((0, (18, 0, 6)), (60, (20, 0, 4)), (120, (22, 4, 0)), (176, (22, -3, -4)), (206, (16, 0, -2)), (226, (0, 0, 6)), (END, (-2, 0, 8))): p(f, dict(head=h))
for f, k in ((0, .85), (50, .85), (53, 0), (57, .9), (150, .95), (176, .95), (180, 0), (184, 1), (END, 1)): r.lids(k, k, f)
r.shine((0, 4), (A1, 4), (A1 + 14, 7), (END, 6))

# --- the chain ----------------------------------------------------------------
pdb = open(f"{HERE}/assets/pdb/6Y4F.pdb").read().splitlines(); seen = {}
for l in pdb:
    if l.startswith("ATOM") and l[12:16].strip() == "CA" and l[21] == "A" and l[16] in " A": seen.setdefault(int(l[22:26]), [float(l[i:i + 8]) for i in (30, 38, 46)])
kind = {}
for l in pdb:
    if l.startswith("HELIX") and l[19] == "A": kind.update({i: "h" for i in range(int(l[21:25]), int(l[33:37]) + 1)})
    if l.startswith("SHEET") and l[21] == "A": kind.update({i: "s" for i in range(int(l[22:26]), int(l[33:37]) + 1)})
ids = sorted(seen); CA = np.array([seen[i] for i in ids]); KD = [kind.get(i, "l") for i in ids]; CA -= CA.mean(0); u, _, vt = np.linalg.svd(CA, full_matrices=False); vt[2] *= np.sign(np.linalg.det(vt)); CA = CA @ vt.T; CA = CA[:, [0, 1, 2]] * .0064; NR = len(ids); print("FRAME links", NR, KD.count("s"), KD.count("h"), "size", np.ptp(CA, axis=0).round(3))
SUB = 7; N = (NR - 1) * SUB + 1; idx = np.arange(N) / SUB
def spline(P):
    Q = np.vstack([2 * P[0] - P[1], P, 2 * P[-1] - P[-2]]); i = np.minimum(idx.astype(int), NR - 2); t = (idx - i)[:, None]; a, b, c, d = Q[i], Q[i + 1], Q[i + 2], Q[i + 3]; return .5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t ** 2 + (3 * b - a - 3 * c + d) * t ** 3)
flat = CA.copy() # a sheet is smoother than its zigzag
for k in range(1, NR - 1):
    if KD[k] == "s": flat[k] = (CA[k - 1] + 2 * CA[k] + CA[k + 1]) / 4
wide = np.zeros((NR, 3)) # which way the ribbon lies
for k in range(1, NR - 1): v = np.cross(CA[k] - CA[k - 1], CA[k + 1] - CA[k]); v /= np.linalg.norm(v) + 1e-9; wide[k] = v if KD[k] != "s" else np.cross(v, CA[k + 1] - CA[k - 1]) / (np.linalg.norm(np.cross(v, CA[k + 1] - CA[k - 1])) + 1e-9)
wide[0], wide[-1] = wide[1], wide[-2]
for k in range(1, NR): wide[k] *= 1 if wide[k] @ wide[k - 1] >= 0 else -1
for _ in range(3): wide[1:-1] = (wide[:-2] + 2 * wide[1:-1] + wide[2:]) / 4
target, lie = spline(flat), spline(wide); half = {"l": (.0027, .0027), "s": (.0135, .0022), "h": (.0098, .0022)}; hw = np.array([half[k] for k in KD]); hw = np.array([np.interp(idx, range(NR), hw[:, q]) for q in (0, 1)]).T
for k in range(1, NR): # an arrowhead where a sheet ends
    if KD[k - 1] == "s" and KD[k] != "s": e = k * SUB - 3; w_ = 13; hw[e - w_:e, 0] = np.linspace(.0235, .0030, w_)
HALFSPAN = .30; SPAN = lambda f: smooth([(0, HALFSPAN), (A0 - 8, HALFSPAN), (A1 - 22, .115), (A1 + 2, .16), (END, .17)], f)
def chain(f): # where every point of it is on a frame
    x = np.linspace(-1, 1, N); q = f / 24; loose = np.stack([x * SPAN(f), .012 * np.sin(x * 7 + q * 1.1) * (1 - x ** 2), -.075 * (1 - x ** 2) * min(1, SPAN(f) / .22) + .010 * np.sin(x * 19 + q * 1.7) * (1 - x ** 2)], 1); jig = np.stack([.006 * np.sin(idx * 1.9 + c) for c in (0, 2, 4)], 1) * (1 - x[:, None] ** 2); loose += jig
    lag = .5 * np.abs(np.sin(idx * .11)) ** 1.0; t = np.clip(((f - A0) / (A1 - A0) * 1.5 - lag), 0, 1)[:, None]; t = t * t * (3 - 2 * t); w = np.exp(-(((1 - np.abs(x)) / .09) ** 2))[:, None]; t = t * (1 - w) + ease_(A1 - 20, A1 + 14, f) * w; a = .012 * max(0, f - A0); rot = np.array([[math.cos(a), -math.sin(a), 0], [math.sin(a), math.cos(a), 0], [0, 0, 1]]); fold = target @ rot.T + np.array([0, 0, .012]); sway = .035 * np.sin(np.pi * t) * np.stack([np.sin(idx * .23), np.cos(idx * .31), np.sin(idx * .17 + 1)], 1)
    return loose * (1 - t) + fold * t + sway, np.tile([0., 0, 1], (N, 1)) * (1 - t) + (lie @ rot.T) * t, t[:, 0]
SIDES = 10; ang = np.arange(SIDES) / SIDES * math.tau
def skin_(f):
    P, W, t = chain(f); T = np.gradient(P, axis=0); T /= np.linalg.norm(T, axis=1)[:, None] + 1e-9; W = W - T * (W * T).sum(1)[:, None]; W /= np.linalg.norm(W, axis=1)[:, None] + 1e-9; B = np.cross(T, W); k = .0021 + (hw - .0021) * (np.clip(t * 1.6 - .6, 0, 1) ** 2)[:, None]; return (P[:, None] + W[:, None] * (np.cos(ang)[None, :, None] * k[:, :1, None]) + B[:, None] * (np.sin(ang)[None, :, None] * k[:, 1:, None])).reshape(-1, 3)
step = 3; fs = list(range(0, END + 1, step)); me = bpy.data.meshes.new("chain"); me.from_pydata([tuple(v) for v in skin_(0)], [], [(i * SIDES + j, i * SIDES + (j + 1) % SIDES, (i + 1) * SIDES + (j + 1) % SIDES, (i + 1) * SIDES + j) for i in range(N - 1) for j in range(SIDES)])
ca = me.color_attributes.new("along", 'FLOAT_COLOR', 'POINT'); stops = np.array([(.02, .07, .95), (.01, .32, .95), (.01, .70, .42), (.90, .52, .03), (.95, .13, .02)]); cl = np.array([np.interp(np.linspace(0, 1, N), np.linspace(0, 1, 5), stops[:, q]) for q in range(3)]).T
ca.data.foreach_set("color", np.hstack([np.repeat(cl, SIDES, 0), np.ones((N * SIDES, 1))]).astype(np.float32).ravel())
cm = Net("chain"); at_ = cm.add("Attribute"); at_.attribute_name = "along"; cm.set(Base_Color=at_.outputs[0], Emission_Color=at_.outputs[0], Roughness=.22, Coat_Weight=.6); gl = cm.b.inputs["Emission Strength"]
for f, v in ((0, .9), (A1 - 6, .55), (A1 + 8, 1.3), (A1 + 32, .42), (END, .42)): gl.default_value = v; gl.keyframe_insert("default_value", frame=f)
ch = give(me, cm.m, "chain", at=C); ch.shape_key_add(name="base")
for i, f in enumerate(fs):
    k = ch.shape_key_add(name=f"k{f}", from_mix=False); k.data.foreach_set("co", skin_(f).astype(np.float32).ravel()); k.slider_max = 1
    for g_, v in ((f - step, 0), (f, 1), (f + step, 0)): k.value = v; k.keyframe_insert("value", frame=g_)
for c in curves_of(ch.data.shape_keys):
    for k in c.keyframe_points: k.interpolation = 'LINEAR'
light = lamp('AREA', tuple(C + V((0, .02, .05))), (0, 1.0, 1.35), 1, (.35, .75, 1), .16); light.visible_glossy = False; key(light.data, "energy", (0, 1.4), (A1 - 6, 2.0), (A1 + 6, 6.5), (END, 3.4)); down = lamp('POINT', tuple(C - V((0, .05, .02))), power=1, colour=(.4, .78, 1), size=.08); key(down.data, "energy", (0, .8), (A1 - 6, 1.2), (A1 + 6, 3.4), (END, 2)); down.visible_glossy = down.visible_camera = False
no = bpy.data.collections.new("not the chain"); no.objects.link(ch); no.collection_objects[0].light_linking.link_state = 'EXCLUDE'; light.light_linking.receiver_collection = down.light_linking.receiver_collection = no # its own glow is enough

# --- and the hands that hold its two ends --------------------------------------
for q in "lr":
    k = -1 if q == "l" else 1; k = 1 if world_x(r.J["sh" + q]) > 0 else -1; H = Hand(r, q); H.q = [-45, k * -10, 0, -70, 0, 0, 180]
    ks = [(f, C + V((k * (SPAN(f) + (0 if f < A1 - 14 else .0)), 0, 0)) + (V((0, 0, 0)))) for f in range(0, A1 - 18, 4)]; e = ks[-1][1]; ks += [(A1 - 4, e + V((k * .045, .005, -.02))), (A1 + 24, C + V((k * .185, .02, -.05))), (END, C + V((k * .200, .02, -.06)))]
    H.path(ks, [(0, .0042), (A1 - 22, .0042), (A1 - 8, .030), (END, .040)], aim=(-k * .80, -.50, .10), elbow=.88, firm=.5, first_=True) if 0 else H.path(ks, [(0, .0042), (A1 - 22, .0042), (A1 - 8, .030), (END, .040)], aim=(-k * .80, -.42, -.12), elbow=.86, firm=.55)
for x, y, z, to, pw_, c, z_ in ((-1.7, -.6, 2.3, (-.5, .9, 1.6), 9, (.40, .66, 1), .9), (1.5, .2, 2.2, (.5, .9, 1.6), 6, (1, .66, .38), .5), (0, 1.95, 2.3, (0, 1.0, 1.5), 22, (.25, .75, 1), 1.2)): lamp('AREA', (x, y, z), to, pw_, c, z_).visible_glossy = False
print("FRAME built", round(time.time() - T0), flush=True); shoot("s2020", END)
