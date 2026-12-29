"""30 November 2022, a night flight. It talked back, a million people tried it in five days, and then it had company."""
from pathlib import Path; import sys; sys.path.insert(0, str(Path(__file__).parent))
from world import *
import android; worn = android.paint; android.paint = lambda n, c, w=.5, g=.5, r=.38: worn(n, c, -.8, .12, r - .06)
T0 = time.time(); END = 276; s = fresh(); real("qwantani_sunset_puresky", 200, .75, 64); OUT = 206
for f, v in ((0, 4.5), (12, .55), (180, .55), (OUT, .1), (260, .1), (END, 4.2)): s.view_settings.exposure = v; s.view_settings.keyframe_insert("exposure", frame=f)
P = .90; RY = lambda k: k * P + (.10 if k > 0 else 0); WX, AX = -1.32, -.84; ZW = 1.22; YW = .36 # row pitch, seat places, window height, the window we leave by
crane([(0, (-.42, .72, 1.30), (-1.36, .02, 1.20), 34, (-1.3, .1, 1.2)), (40, (-.30, .66, 1.32), (-1.22, .06, 1.17), 33, (-1.2, .1, 1.2)), (62, (.08, .10, 1.40), (-.98, .34, 1.02), 34, (-.85, .4, .95)), (80, (-.52, .02, 1.17), (-.84, .50, .845), 36, (-.84, .47, .84)), (100, (-.54, .03, 1.15), (-.84, .50, .845), 38, (-.84, .47, .84)), (130, (.0, -.95, 1.72), (-.10, 2.6, 1.10), 27, (-.4, 1.9, 1.0)), (166, (.0, -.45, 1.76), (-.14, 3.2, 1.05), 27, (-.4, 2.5, 1.0)),
       (188, (-.46, .20, 1.36), (-1.9, .44, 1.24), 25, (-1.75, .4, 1.2)), (OUT, (-1.55, YW, ZW), (-6, 2.6, ZW), 24, (-30, 30, 1)), (226, (-3.6, 1.2, 1.6), (-20, 13.5, 1.6), 24, (-50, 40, 2)), (258, (-6.5, 3.2, 1.8), (-25, 15.0, 1.9), 24, (-55, 40, 2)), (END, (-9.5, 5.6, .4), (-25, 19, -6.0), 26, (-55, 40, 0))], END, .005, 2.8)

# --- the cabin --------------------------------------------------------------
white = mat("panel", (.68, .69, .70), .36, coat=.15); grey = mat("trim", (.10, .11, .12), .45); black = rubber("seal"); cloth = photo("denim_fabric", .22, (.10, .13, .24), bump=.5); cover = mat("cover", (.05, .30, .36), .8); alu = mat("alu_", (.62, .63, .64), .28, 1.); carpet = photo("denim_fabric", .5, (.12, .13, .18)); pane = pane_("pane", (.95, .97, .98), .01); [setattr(n_.inputs[0], "default_value", 1.06) for n_ in pane.node_tree.nodes if n_.type == "FRESNEL"]; mood = mat("mood", (.4, .55, 1), glow=2.2, tint=(.32, .46, 1)); Y0, Y1 = -3.2, 11.
box((3.6, Y1 - Y0, .06), carpet, (0, (Y0 + Y1) / 2, -.03), bevel=0)
def skin(side, holes): # the curved wall
    prof = [(1.70 * side, .0), (1.80 * side, .5), (1.83 * side, .95), (1.79 * side, 1.40), (1.68 * side, 1.72)]; vs = [(x, y, z) for y in (Y0, Y1) for x, z in prof]; n = len(prof); me = bpy.data.meshes.new("skin"); me.from_pydata(vs, [], [(i, i + 1, n + i + 1, n + i) for i in range(n - 1)]); o = give(me, white, "skin"); t = o.modifiers.new("t", 'SOLIDIFY'); t.thickness = .05; t.offset = 0
    for y in holes: c = box((.5, .255, .385), None, (1.8 * side, y, ZW), (0, 0, 0), bevel=.10, name="cut"); c.modifiers["b"].segments = 8; c.hide_render = True; b = o.modifiers.new("c", 'BOOLEAN'); b.object = c; b.solver = 'EXACT'
    return o
wy = [YW + i * .52 for i in range(-5, 19)]; skin(-1, wy); skin(1, wy)
panes = []
for q in (-1, 1):
    for y in wy:
        p = [(q * (1.775 - (v * .10 if v > 0 else -v * -.02)), y + u, ZW + v) for u, v in [(sx * .035 + .105 * math.cos(rad(a)), sz * .095 + .105 * math.sin(rad(a))) for sx, sz, a0 in ((1, 1, 0), (-1, 1, 90), (-1, -1, 180), (1, -1, 270)) for a in range(a0, a0 + 91, 15)]]; tube(p, .011, white, cyclic=True); w_ = box((.002, .30, .43), pane, (q * 1.835, y, ZW), bevel=0); panes.append(w_) if y == YW and q < 0 else None
for q in (-1, 1): # lockers, light, and reading lamps
    loft([(Y0, .30, .19, 4), (Y1, .30, .19, 4)], white, (q * 1.28, 0, 1.86), (-90, 0, 0), thick=0, sub=0); box((.03, Y1 - Y0, .03), alu, (q * .985, (Y0 + Y1) / 2, 1.74), bevel=.01); box((.05, Y1 - Y0, .02), mood, (q * 1.62, (Y0 + Y1) / 2, 1.70), bevel=0); box((.05, Y1 - Y0, .02), mood, (q * .92, (Y0 + Y1) / 2, 2.05), bevel=0)
    for i in range(12): y = -1.8 + i * P; box((.004, .34, .34), grey, (q * .977, y + .4, 1.9), bevel=0) if 0 else None; box((.20, .26, .012), grey, (q * 1.12, y + .15, 1.668), bevel=.004)
box((2.4, Y1 - Y0, .05), white, (0, (Y0 + Y1) / 2, 2.16), bevel=0); box((3.6, .05, 2.4), white, (0, Y1, 1.1), bevel=0); box((.70, .02, 1.9), cover, (0, Y1 - .04, .95), bevel=0)
def seat():
    h = empty((0, 0, 0), name="seat"); loft([(-.25, .20, .045, 5), (-.23, .222, .060, 5), (.16, .222, .062, 5), (.24, .215, .050, 5, 0, .01), (.265, .18, .022, 5, 0, .012)], cloth, (0, .02, .42), (-88, 0, 0), h, thick=0)
    loft([(-.02, .20, .045, 5), (.02, .222, .055, 5), (.30, .222, .050, 5, 0, .012), (.52, .218, .048, 5), (.66, .20, .048, 5, 0, -.004), (.71, .15, .024, 5)], cloth, (0, -.24, .42), (9, 0, 0), h, thick=0); loft([(.50, .17, .054, 5, 0, .010), (.60, .172, .056, 5, 0, .008), (.735, .14, .032, 5), (.748, .09, .014, 4), (.750, .004, .002, 4)], cover, (0, -.24, .42), (9, 0, 0), h, thick=0)
    b = empty((0, -.24, .42), h, "back"); b.rotation_euler.x = rad(9); loft([(.0, .19, .030, 5, 0, -.045), (.35, .205, .034, 5, 0, -.040), (.62, .19, .030, 5, 0, -.036)], grey, parent=b, thick=0); box((.262, .012, .170), black, (0, -.072, .51), parent=b, bevel=.006)
    for q in (-1, 1): box((.045, .36, .035), grey, (q * .245, .0, .62), parent=h, bevel=.014); box((.03, .30, .20), grey, (q * .245, -.02, .5), parent=h, bevel=.012); box((.03, .05, .40), alu, (q * .15, .1, .2), parent=h, bevel=.01)
    return h
one = seat(); settle(); XS = (WX, AX, -AX, -WX); rows = range(-1, 10); one.location = (WX, -P, 0)
for k in rows:
    for x in XS:
        if (k, x) != (-1, WX): twin(one, (x, RY(k), 0))
print("FRAME cabin", round(time.time() - T0), flush=True)

# --- the million: a screen in every seat ------------------------------------
def glow_(name, c, tint, on, g=2.4): # a colour that comes on at a frame
    m = bpy.data.materials.new(name); m.use_nodes = True; b = m.node_tree.nodes["Principled BSDF"]; b.inputs["Base Color"].default_value = (*[v * .1 for v in c], 1); b.inputs["Emission Color"].default_value = (*tint, 1); e = b.inputs["Emission Strength"]
    for f, v in ((0, 0), (on, 0), (on + 3, g)): e.default_value = v; e.keyframe_insert("default_value", frame=f)
    return m
R = random.Random(8); PAPER, INK = (.93, .94, .95), (.02, .022, .025); inkm = mat("ink", INK, .6); ug = mat("bubble", (.60, .64, .70), .6, glow=.9, tint=(.62, .68, .76))
for k in range(1, 10):
    for x in XS:
        if k == 1 and x == AX: continue
        on = 108 + (k - 1) * 5 + R.uniform(-3, 6); b = empty((x, RY(k) - .24, .42)); b.rotation_euler.x = rad(9); sc = glow_("scr", PAPER, (.80, .90, 1), on, 1.9); box((.236, .002, .146), sc, (0, -.0785, .51), parent=b, bevel=0); g = empty((0, -.0797, .51), b)
        parts = [box((w, .0006, h), ug if u else inkm, (px, 0, pz), parent=g, bevel=0) for px, pz, w, h, u in ((.050, .040, .10, .020, 1), (-.035, .010, .13, .005, 0), (-.030, -.002, .14, .005, 0), (-.045, -.014, .11, .005, 0), (-.030, -.026, .14, .005, 0))]
        if k < 5: parts += logo("openai", inkm, .017, (-.100, -.0004, .058), (90, 0, 0), g, .0002, 0).children
        for i, o in enumerate(parts):
            for f, h in ((0, True), (on + 3 + i * 1.4, False)): o.hide_render = h; o.keyframe_insert("hide_render", frame=f)

# --- the laptop -------------------------------------------------------------
tray = box((.40, .26, .014), grey, (AX, .400, .715), bevel=.006); lp = empty((AX, .385, .726)); lpm = mat("lp", (.30, .31, .33), .32, .9); box((.300, .205, .010), lpm, (0, 0, 0), parent=lp, bevel=.004); [box((.0155, .0135, .0022), black, (-.119 + c * .0183, .064 - r_ * .0165, .0055), parent=lp, bevel=.001) for r_ in range(5) for c in range(14)]; box((.10, .055, .0006), grey, (0, -.060, .0052), parent=lp, bevel=0)
lid = empty((0, .100, .006), lp); lid.rotation_euler.x = rad(-10); box((.300, .006, .195), lpm, (0, .004, .0975), parent=lid, bevel=.003); box((.288, .001, .183), mat("page", PAPER, .4, glow=.95, tint=(.90, .94, 1)), (0, .0004, .0985), parent=lid, bevel=0); AN = "/System/Library/Fonts/Supplemental/Arial.ttf"
def say(w, z, x, y, f0, f1=END + 1, m=inkm, a='LEFT', size=None):
    o = text(w, m, z, (x, -.0009, y), (90, 0, 0), lid, .0001, AN, a)
    for f, h in ((0, f0 > 0), (max(1, f0), False), (f1, True)): o.hide_render = h; o.keyframe_insert("hide_render", frame=f)
logo("openai", inkm, .016, (-.126, -.0009, .172), (90, 0, 0), lid, .0002, 0); say("ChatGPT", .0150, -.113, .172, 0); box((.212, .0005, .033), ug, (.030, -.0004, .134), parent=lid, bevel=0)
ask = "Can machines think?"; [say(ask[:i + 1], .0205, -.072, .1335, 26 + i * 2, 26 + (i + 1) * 2 if i < len(ask) - 1 else END + 1) for i in range(len(ask))]
reply = [("That", 0), ("depends", 0), ("on", 0), ("what", 0), ("you", 0), ("mean", 1), ("by", 1), ("“think”.", 1)]
for i in range(len(reply)): # one word at a time
    f0, f1 = 74 + i * 2, 74 + (i + 1) * 2 if i < len(reply) - 1 else END + 1
    for ln in (0, 1):
        w = " ".join(a for a, b in reply[:i + 1] if b == ln); w and say(w, .0245, -.126, .088 - ln * .034, f0, f1)
ll = lamp('AREA', (AX, .50, .86), (AX, .0, 1.12), 1.6, (.82, .90, 1), .26, tall=.16); ll.visible_glossy = False

# --- the robot, and who is beside it ----------------------------------------
r = Android(at=(WX, .0, -.325), yaw=180, age=.05, colour=(.70, .71, .71), second=(.02, .24, .20), eye=(.55, .90, 1)); r.root.scale = (.90,) * 3
r.pose(0, dict(hpl=(-86, 0, 2), hpr=(-86, 0, -2), knl=(86, 0, 0), knr=(86, 0, 0), waist=(-2, 0, 0), shl=(-6, 0, 0), shr=(-6, 0, 0), ell=(-62, 0, 24), elr=(-62, 0, -24), wrl=(-14, 0, 180), wrr=(-14, 0, 180)), keyed=False); r.hand("l", -.12); r.hand("r", -.12)
near = 1 if (lambda: (bpy.context.view_layer.update(), r.J["shl"].matrix_world.translation.x > WX)[1])() else -1
for f, h in ((0, (2, 0, 34)), (16, (2, 0, 34)), (34, (10, 0, -42)), (58, (14, 0, -40)), (66, (12, 6, -40)), (110, (12, 4, -40)), (170, (6, 0, 0)), (186, (0, 0, 36)), (END, (0, 0, 36))): r.pose(f, dict(head=h))
for f, k in ((0, .85), (14, .85), (17, 0), (21, .95), (60, .95), (63, 0), (67, 1), (END, 1)): r.lids(k, k, f)
r.shine((0, 5), (30, 5), (36, 13), (39, 5), (42, 12), (46, 6), (50, 13), (56, 5), (END, 5))
who, b_, _ = person("young_african_female", age=.47, man=0., race=(1, 0, 0), hair="ponytail01", brows="eyebrow004", wears=("female_casualsuit01", "shoes03"), weight=.42, height=.45, seed=11); sit(who, 3); who.rotation_euler.z = rad(180); bpy.context.view_layer.update(); hip = who.matrix_world @ who.pose.bones["upperleg01.L"].head; who.location = (AX - (who.matrix_world @ who.pose.bones["head"].head).x, .03 - hip.y, .57 - hip.z); who.location.x += .085; bpy.context.view_layer.update(); print("FRAME her head", [round(v, 2) for v in who.matrix_world @ who.pose.bones["head"].head])
for o in who.children_recursive: # the ponytail comes blond: darken it
    if o.type != 'MESH' or "ponytail" not in o.name.lower() + " ".join(m.name.lower() for m in o.data.materials if m): continue
    for m in o.data.materials:
        for n_ in [n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED']:
            i_ = n_.inputs["Base Color"]
            if i_.is_linked: src = i_.links[0].from_socket; h_ = m.node_tree.nodes.new("ShaderNodeHueSaturation"); h_.inputs["Saturation"].default_value = .75; h_.inputs["Value"].default_value = .10; m.node_tree.links.new(src, h_.inputs["Color"]); m.node_tree.links.new(h_.outputs["Color"], i_); print("FRAME hair darkened", o.name, m.name)
for s_ in "LR": # hands on the keys
    q = 1 if (who.matrix_world @ who.pose.bones["wrist." + s_].head).x > AX else -1; tg = empty((AX + q * .085, .205, .775)); ik = who.pose.bones["lowerarm02." + s_].constraints.new('IK'); ik.target = tg; ik.chain_count = 4; [key(tg, "location", *[(f, (AX + q * .085 + .012 * math.sin(f * 1.3 + q), .205 + .008 * math.sin(f * .9), .775 + .006 * math.sin(f * 2.1 + q))) for f in range(20, 66, 3)])]
    for i in range(2, 6): [bend(who, f"finger{i}-{j}.{s_}", d) for j, d in ((1, 6), (2, 14), (3, 10))]
def turns(rig, keys, bone="head"):
    pb = rig.pose.bones[bone]; bpy.context.view_layer.update(); m = pb.matrix_basis.copy()
    for f, x, z in keys: pb.matrix_basis = m.copy(); bend(rig, bone, x); bend(rig, bone, z, (0, 0, 1)); pb.keyframe_insert('rotation_quaternion' if pb.rotation_mode == 'QUATERNION' else 'rotation_euler', frame=f)
turns(who, ((0, 20, 0), (64, 22, 0), (92, 12, 0), (120, 8, 0), (END, 8, 0)))

def cast(*a, **k): # someone else on board, asleep to the renderer: one still shape, used for several seats
    rig, b, pt = person(*a, **k); sit(rig, 3); rig.rotation_euler.z = rad(180); bend(rig, "head", k.get("seed", 1) * 5 % 22); bpy.context.view_layer.update(); hp_ = rig.matrix_world @ rig.pose.bones["upperleg01.L"].head; hx = (rig.matrix_world @ rig.pose.bones["head"].head).x; dg = bpy.context.evaluated_depsgraph_get(); h = empty((0, 0, 0), name="cast"); out = []
    for o in [b] + list(pt.values()):
        o = o[0] if isinstance(o, (tuple, list)) else o; me = bpy.data.meshes.new_from_object(o.evaluated_get(dg), preserve_all_data_layers=True, depsgraph=dg); me.transform(Matrix.Translation((-hx, .03 - hp_.y, .57 - hp_.z)) @ o.matrix_world); q = bpy.data.objects.new("cast", me); bpy.context.collection.objects.link(q); q.parent = h
    for o in list(rig.children_recursive) + [rig]: bpy.data.objects.remove(o)
    return h
folk = [cast("middleage_caucasian_male", age=.6, hair="short01", wears=("male_casualsuit04", "shoes04"), seed=2), cast("young_asian_female", age=.45, man=0., race=(0, 0, 1), hair="long01", wears=("male_casualsuit01", "shoes04"), height=.48, seed=3), cast("old_african_male", age=.8, race=(1, 0, 0), hair="short03", wears=("male_casualsuit06", "shoes04"), seed=4), cast("young_caucasian_female", age=.5, man=0., hair="bob01", wears=("female_elegantsuit01", "shoes03"), height=.5, seed=5)]
taken = [(k, x) for k in range(1, 10) for x in XS if not (k == 1 and x < 0) and R.random() < .82]
for i, (k, x) in enumerate(taken):
    f_ = folk[(i * 7 + k) % 4]; twin(f_, (x + R.uniform(-.02, .02), RY(k), R.uniform(-.02, .03)), R.uniform(-7, 7))
for f_ in folk: [setattr(o, "hide_render", True) for o in f_.children_recursive]
print("FRAME people", len(taken), round(time.time() - T0), flush=True)

# --- light ------------------------------------------------------------------
sun = lamp('SUN', (0, 0, 9), (0, 0, 0), 3.4, (1, .55, .28), 1.); sun.rotation_euler = V((3.0, -1.5, -.62)).to_track_quat('-Z', 'Y').to_euler()
for y in (-.4, 2.2, 5., 8.): lamp('AREA', (0, y, 2.1), (0, y, 0), 7, (.55, .66, 1), .8, tall=2.2).visible_glossy = False
rd = lamp('SPOT', (AX + .1, .15, 1.66), (AX, .35, .8), 9, (1, .85, .66), .05, 60)
kf = lamp('AREA', (-.1, 1.2, 1.55), (-1.1, .1, 1.1), 9, (1, .72, .50), .6); kf.visible_glossy = False

# --- above the clouds -------------------------------------------------------
n, st = 330, 9.; vs = []
for j in range(n):
    for i in range(n):
        x, y = -(i - 20) * st, (j - 90) * st; p = V((x / 170, y / 170, 0)); h = 0; a = 1.
        for o in range(5): h += a * abs(noise.noise(p)) ** .8; p = p * 2.0 + V((3.1, 1.7, .9)); a *= .43
        vs.append((x, y, -66 + 40 * h + 22 * noise.noise(V((x / 620, y / 620, 5)))))
me = bpy.data.meshes.new("clouds"); me.from_pydata(vs, [], [(j * n + i, (j + 1) * n + i, (j + 1) * n + i + 1, j * n + i + 1) for j in range(n - 1) for i in range(n - 1)]); cm = Net("cloud"); d = cm.add("CameraData"); far = cm.ramp(d.outputs["View Distance"], 350, 1900); cm.set(Base_Color=cm.mix(far, (.86, .84, .86), (.05, .04, .05)), Roughness=1., Specular_IOR_Level=0., Emission_Color=cm.mix(far, (.50, .42, .62), (1., .60, .40)), Emission_Strength=cm.math("ADD", .30, cm.math("MULTIPLY", far, .75))); cm.bump(cm.noise(.05, 5, .5), .35, 5., 0)
cl = give(me, cm.m, "clouds"); key(cl, "location", (0, (0, 0, 0)), (END, (0, -1.6 * END, 0)), ease='LINEAR'); box((3000, 5000, .1), cm.m, (1560, 1000, -45), bevel=0)
mist = puff("mist", (.95, .86, .84))
for i in range(46): # loose edges on the clouds
    y = R.uniform(-60, 900); x = -R.uniform(60, 1000); o = steam((x, y, -38 + R.uniform(-8, 8)), 0, 10, mist, parent=cl, seed=i); o.animation_data_clear(); z = R.uniform(40, 95); o.location = (x, y, -40 + R.uniform(-8, 10)); o.scale = (z * 1.5, z * .55, z); o["thick"] = .55; o.hide_render = False
def aeroplane(mark, name, tail, logo_c, at, start):
    J = empty(at, name="jet-" + mark); body = mat("jet", (.80, .81, .82), .28, coat=.5); T_ = mat("tail-" + mark, tail, .32, coat=.5); L_ = mat("logo-" + mark, logo_c, .4, glow=.35, tint=logo_c); dark = mat("jetglass", (.012, .014, .02), .12); K = dict(parent=J, thick=0)
    loft([(-19.5, .12, .20, 2, 0, 1.1), (-17, .75, .85, 2, 0, .75), (-10.5, 1.95, 1.95, 2), (12, 1.95, 1.95, 2), (15.5, 1.65, 1.70, 2, 0, -.12), (18, 1.05, 1.10, 2, 0, -.38), (19.5, .25, .30, 2, 0, -.62)], body, turn=(-90, 0, 0), **K)
    def slab(pts, m): k = len(pts) // 2; me = bpy.data.meshes.new("slab"); me.from_pydata(pts, [], [tuple(range(k))[::-1], tuple(range(k, 2 * k))] + [(i, (i + 1) % k, (i + 1) % k + k, i + k) for i in range(k)]); o = give(me, m, "slab", J, smooth=False); b = o.modifiers.new("b", 'BEVEL'); b.width = .06; b.segments = 2; return o
    for q in (-1, 1):
        slab([(q * x, y, z + e) for e in (-.22, .22) for x, y, z in ((1.2, 5.6, -1.0), (1.2, -3., -1.0), (16.8, -7.4, .9), (17., -5.3, .9))], body); slab([(q * (x + e), y, z) for e in (-.07, .07) for x, y, z in ((16.9, -5.2, .9), (16.9, -7.5, .9), (17.6, -8.4, 3.0), (17.6, -7.3, 3.0))], T_)
        slab([(q * x, y, z + e) for e in (-.12, .12) for x, y, z in ((.5, -14.2, .9), (.5, -17.8, .9), (6.6, -19.6, 1.5), (6.6, -18.1, 1.5))], body); loft([(-2.2, .55, .55, 2), (-1.2, 1.0, 1.0, 2), (1.5, 1.12, 1.12, 2), (2.2, .98, .98, 2)], T_, (q * 5.6, 3.6, -2.25), (-90, 0, 0), **K); lathe([(0, 2.0), (.9, 2.0)], dark, (q * 5.6, 3.6, -2.25), (-90, 0, 0), J); box((.18, 2.6, 1.0), body, (q * 5.5, 2.0, -1.25), parent=J, bevel=.05)
    slab([(x, y, z) for x in (-.17, .17) for y, z in ((-12.0, 1.7), (-18.6, 1.7), (-20.9, 8.4), (-17.6, 8.4))], T_)
    vs = []; fs = []
    for i in range(44): y = -10.8 + i * .52; k = len(vs); vs += [(1.935, y, .28), (1.935, y + .24, .28), (1.90, y + .24, .62), (1.90, y, .62)]; fs.append((k, k + 1, k + 2, k + 3))
    me = bpy.data.meshes.new("ports"); me.from_pydata(vs, [], fs); give(me, dark, "ports", J, smooth=False); slab([(x, y, z) for x in (0, 1.18) for y, z in ((16.6, .55), (17.5, .30), (17.3, .62), (16.7, .90))], dark)
    logo(mark, L_, 3.0, (.19, -18.0, 5.2), (90, 0, 90), J, .03, 0); text(name, T_, 2.1, (1.97, -6.7, -.72), (90, 0, 90), J, .03, "/System/Library/Fonts/Avenir Next.ttc")
    ball(.14, mat("strobe", (1, 1, 1), glow=40), (17.7, -8.2, 3.05), J); a = V(at); key(J, "location", (0, a + V((-22, -120, -16))), (start, a + V((-22, -120, -16))), (start + 34, a + V((0, -5, 0))), (END, a + V((0, 2, .5)))); J.rotation_euler = (rad(2), rad(-3), 0); key(J, "rotation_euler", (start, (rad(5), rad(14), 0)), (start + 40, (rad(1.5), rad(-2), 0)))
    for f, h in ((0, True), (start, False)): [(setattr(o, "hide_render", h), o.keyframe_insert("hide_render", frame=f)) for o in J.children_recursive]
def spot(a, d, z): return (-d * math.cos(rad(a)), d * math.sin(rad(a)), z)
for i, (m_, nm, tl, lc, at) in enumerate((("claude", "Claude", (.62, .20, .085), (.95, .90, .82), spot(29, 52, 1.5)), ("gemini", "Gemini", (.05, .16, .62), (.85, .92, 1), spot(50, 70, -7)), ("llama", "Llama", (.01, .13, .55), (.80, .90, 1), spot(41, 104, 13)), ("mistral", "Mistral", (.80, .20, .01), (1, .90, .70), spot(56, 132, 12)), ("deepseek", "DeepSeek", (.05, .09, .60), (.85, .90, 1), spot(17, 118, 15)), ("qwen", "Qwen", (.17, .08, .50), (.90, .86, 1), spot(35, 150, -14)))): aeroplane(m_, nm, tl, lc, at, 186 + i * 4)
# our own aeroplane, from outside, once the camera has left
for f, h in ((0, False), (OUT - 4, True)): panes[0].hide_render = h; panes[0].keyframe_insert("hide_render", frame=f)
print("FRAME built", round(time.time() - T0), flush=True)
under_ = {g.index for g in b_.vertex_groups if g.name.startswith(("shoulder01", "clavicle", "breast", "spine", "upperarm01"))}; vg = b_.vertex_groups.new(name="under the shirt"); vg.add([v.index for v in b_.data.vertices if abs(v.co.x) > .075 and sum(g.weight for g in v.groups if g.group in under_) > .8], 1, 'REPLACE') # so no skin comes through the shirt
mk = b_.modifiers.new("Shirt", 'MASK'); mk.vertex_group = vg.name; mk.invert_vertex_group = True
from grip import tree_of
def in_arm(o):
    while o:
        if o in (r.J["shl"], r.J["shr"]): return True
        o = o.parent
arm_ = tree_of([o for o in bpy.data.objects if o.type == 'MESH' and not o.hide_render and in_arm(o)])
for o in bpy.data.objects: # the armrests either side of it are folded away
    if o.type == 'MESH' and o.parent and o.parent.name.startswith("seat") and (o.matrix_world.translation - r.J["hpl"].matrix_world.translation).length < 1.2 and arm_.overlap(tree_of([o])): o.hide_render = o.hide_viewport = True; print("FRAME folded", o.name, o.parent.name, [round(v, 2) for v in o.dimensions])
if os.environ.get("LOOK"):
    def under(o, top):
        while o:
            if o == top: return True
            o = o.parent
    s = bpy.context.scene; bot = {n: [o for o in s.objects if o.type == 'MESH' and not o.hide_render and under(o, r.J[n])] for n in ("shl", "shr", "ell", "elr", "wrl", "wrr", "hpl", "hpr")}; mine = {o for o in s.objects if under(o, r.root)}
    s.frame_set(60); T_ = {n: tree_of(v) for n, v in bot.items()}; print("FRAME hands", [(n, [round(c, 2) for c in r.J[n].matrix_world.translation]) for n in ("wrl", "wrr", "ell", "elr", "hpl", "knl")])
    for o in s.objects:
        if o.type != 'MESH' or o in mine or o.hide_render or len(o.data.polygons) > 300000: continue
        if (o.matrix_world @ (sum((V(c) for c in o.bound_box), V((0, 0, 0))) / 8) - r.J["hpl"].matrix_world.translation).length > 2.5: continue
        t = tree_of([o]); hits = {n: len(T_[n].overlap(t)) for n in ("ell", "elr", "shl", "shr")}; hits = {k: v for k, v in hits.items() if v}
        if hits: print("FRAME touches", o.name, o.parent.name if o.parent else "", hits)
    for a_, b_ in (("wrl", "hpl"), ("wrr", "hpr"), ("wrl", "wrr"), ("wrl", "hpr"), ("wrr", "hpl")): print("FRAME own", a_, b_, len(T_[a_].overlap(T_[b_])))
    s.frame_set(0)
shoot("s2022", END, [(0, 0), (130, 78), (300, 196), (394, 275)])
