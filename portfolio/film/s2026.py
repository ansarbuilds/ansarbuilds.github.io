"""Now. A desk by a window, at night. The two of them build one, then another, and the room leaves the ground.
Every app on a screen is real: RepTrack, Haloscript, Hermione, saywhen, Sirius."""
from pathlib import Path; import sys; sys.path.insert(0, str(Path(__file__).parent))
from world import *
import android; worn = android.paint; android.paint = lambda n, c, w=.5, g=.5, r=.38: worn(n, c, -.8, .12, r - .06)
PART = os.environ.get("PART", "desk") # "desk" is the first app, "apps" is a slow look at all of them, "launch" is the way out
T0 = time.time(); END = 432; s = fresh(); real("night_bridge", 0, .05, 64); ASK, ONE, TWO, GO, OUT = 136, 230, 270, 300, 358
if PART == "apps": END, ASK, ONE, TWO, GO, OUT = 400, -300, -60, -80, 1000, 1058
for f, v in ((0, 5.2), (14, 1.15), (GO + 40, 1.15), (GO + 62, .5), (418, .5), (END, -9)) if PART != 'apps' else ((0, 1.0), (END, 1.0)): s.view_settings.exposure = v; s.view_settings.keyframe_insert("exposure", frame=f)
bgn = s.world.node_tree.nodes['Background']; [s.world.node_tree.links.remove(l_) for l_ in list(bgn.inputs[0].links)]; bgn.inputs[0].default_value = (.10, .16, .36, 1)
for f, v in ((0, .16), (GO + 8, .16), (GO + 48, 0)): b = bgn.inputs[1]; b.default_value = v; b.keyframe_insert("default_value", frame=f)
SHOTS_ = [(0, (.30, .74, 1.17), (.41, 1.36, 1.10), 31, (.42, 1.34, 1.10)), (78, (.33, .80, 1.15), (.415, 1.36, 1.10), 33, (.42, 1.34, 1.10)),
    (112, (-.62, .72, 1.04), (-.84, 1.27, .872), 42, (-.86, 1.25, .87)), (166, (-.66, .76, 1.02), (-.85, 1.27, .872), 43, (-.86, 1.25, .87)),
    (200, (-.03, .82, 1.50), (0, 1.5, 1.497), 40, (0, 1.49, 1.5)), (236, (.0, .86, 1.50), (0, 1.5, 1.497), 41, (0, 1.49, 1.5)),
    (266, (.60, .78, .97), (.85, 1.20, .868), 42, (.86, 1.20, .87)), (300, (.62, .81, .96), (.855, 1.20, .866), 43, (.86, 1.20, .87)),
    (334, (-.28, .52, 1.18), (-.39, 1.36, 1.095), 36, (-.40, 1.33, 1.1)), (END, (-.32, .58, 1.16), (-.395, 1.36, 1.095), 37, (-.40, 1.33, 1.1))]
crane(SHOTS_ if PART == "apps" else [(0, (-.02, .02, 1.36), (-.40, 1.36, 1.10), 36, (-.38, 1.33, 1.1)), (60, (-.06, .10, 1.33), (-.39, 1.36, 1.09), 38, (-.38, 1.33, 1.1)), (132, (-.10, .20, 1.30), (-.39, 1.36, 1.09), 40, (-.38, 1.33, 1.1)), (154, (-.08, .18, 1.31), (-.36, 1.36, 1.09), 39, (-.38, 1.33, 1.1)), (190, (.12, -1.20, 1.50), (.06, 1.2, 1.12), 27, (0, .6, 1.2)), (222, (.10, -.10, 1.34), (.05, 1.14, .92), 34, (.05, 1.08, .86)), (248, (.05, .50, 1.08), (.045, 1.12, .865), 38, (.05, 1.08, .86)), (274, (-.02, .34, 1.32), (.38, 1.36, 1.10), 31, (.40, 1.33, 1.1)), (284, (-.02, .32, 1.33), (.37, 1.36, 1.11), 31, (.40, 1.33, 1.1)),
       (GO, (.04, -1.10, 1.56), (.02, 1.6, 1.26), 26, (0, 1.3, 1.15)), (328, (.0, -1.34, 1.58), (.0, 2.0, 1.34), 26, (0, 4, 1.3)), (345, (.02, .20, 1.72), (.0, 3.4, 1.66), 25, (0, 10, 1.6)), (OUT, (.12, 2.10, 1.76), (.1, 6.0, 1.50), 25, (0, 30, 2)), (366, (1.7, 5.6, 2.1), (-1.6, 7.6, 1.95), 24, (0, 30, 1.4)), (376, (4.0, 9.8, 2.5), (.6, 6.2, 1.75), 24, (0, 2, 1.4)), (394, (6.2, 13.0, 3.1), (.2, -.6, .7), 27, (0, 2, 1.4)), (END, (9.4, 21.5, 4.8), (.0, -2.0, .2), 32, (0, 2, 1.4))], END, .005, 2.6)
j_ = s.camera; sh = empty((0, 0, 0), name="quake") # the room shakes as it leaves
for f in range(0, END + 1): a = .011 * ease_(GO - 14, GO + 14, f) * (1 - ease_(GO + 34, OUT - 8, f)); sh.location = V([noise.noise(V((f * .9, 3, q))) for q in (0, 4, 8)]) * a; sh.keyframe_insert("location", frame=f)
j_.parent = sh

# --- the room ---------------------------------------------------------------
wall_ = mat("wall", (.10, .11, .13), .8, bump=.02, scale=40); dark = mat("dark", (.022, .023, .026), .45); alu = mat("alu_", (.55, .56, .58), .28, 1.); black = rubber("seal"); wood = photo("oak_veneer_01", 1.2, (.62, .44, .30), rough=-.05, bump=.25); floor_ = photo("old_wooden_floor_01", 2., (.40, .33, .28)); warm = mat("warm", (1, .7, .4), glow=9, tint=(1, .56, .24)); pane = pane_("pane", (.94, .97, .98), .01); [setattr(n_.inputs[0], "default_value", 1.12) for n_ in pane.node_tree.nodes if n_.type == "FRESNEL"]
YG = 2.0; inside = []; B = lambda *a, **k: inside.append(box(*a, **k)) or inside[-1]
B((4.4, 4.6, .08), floor_, (0, -.2, -.04), bevel=0); B((4.4, 4.6, .08), wall_, (0, -.2, 2.56), bevel=0); [B((.08, 4.6, 2.6), wall_, (q * 2.2, -.2, 1.26), bevel=0) for q in (-1, 1)]; B((4.4, .08, 2.6), wall_, (0, -2.5, 1.26), bevel=0)
B((4.4, .14, .92), wall_, (0, YG, .42), bevel=.01); B((4.4, .14, .26), wall_, (0, YG, 2.44), bevel=.01); [B((.45, .14, 1.5), wall_, (q * 1.98, YG, 1.6), bevel=.01) for q in (-1, 1)]
[B((3.56, .16, .05), dark, (0, YG, z), bevel=.012) for z in (.895, 2.30)]; [B((.05, .16, 1.42), dark, (q * 1.755, YG, 1.6), bevel=.012) for q in (-1, 1)]; glass_ = box((3.5, .004, 1.4), pane, (0, YG + .02, 1.6), bevel=0)
B((3.5, .04, .02), warm, (0, YG - .11, 2.325), bevel=.005)
shelf = [B((.30, 1.6, .03), wood, (2.0, .2, z), bevel=.004) for z in (1.25, 1.65)]; R = random.Random(12); y = -.5
while y < .8: w = R.uniform(.018, .045); h = R.uniform(.17, .25); B((.16, w, h), mat(f"book{int(R.random() * 7)}", (R.uniform(.05, .5), R.uniform(.05, .3), R.uniform(.05, .35)), .7), (1.98, y, 1.265 + h / 2), bevel=.003); y += w + .002
B((1.95, .78, .036), wood, (0, 1.12, .722), bevel=.006); [B((.05, .70, .70), dark, (q * .90, 1.12, .35), bevel=.008) for q in (-1, 1)]; B((1.9, .02, .012), warm, (0, 1.50, .748), bevel=.003)
# two chairs, from behind
def chair(x):
    h = empty((x, .38, 0)); m = photo("denim_fabric", .3, (.10, .11, .13)); loft([(-.02, .19, .035, 4), (.03, .225, .05, 4), (.32, .235, .045, 4, 0, .015), (.50, .20, .035, 4, 0, 0), (.53, .13, .015, 4)], m, (0, -.26, .50), (8, 0, 0), h, thick=0); loft([(-.23, .21, .04, 5), (.2, .23, .045, 5), (.24, .18, .02, 5)], m, (0, 0, .44), (-90, 0, 0), h, thick=0); lathe([(.028, .1), (.028, .42)], alu, parent=h); box((.06, .02, .3), dark, (0, -.31, .42), (8, 0, 0), h, .006); [box((.28, .045, .03), dark, (.14 * math.cos(a), .14 * math.sin(a), .09), (0, 0, math.degrees(a)), h, .008) for a in [i / 5 * math.tau + .3 for i in range(5)]]
UX, RX = -.42, .46; chair(UX)
print("FRAME room", round(time.time() - T0), flush=True)

# --- screens ----------------------------------------------------------------
APPS = HERE + "/assets/apps/"
def lit(name, pic=None, c=(1, 1, 1), on=0, g=1.6, crop=None):
    m = bpy.data.materials.new(name); m.use_nodes = True; t = m.node_tree; b = t.nodes["Principled BSDF"]; b.inputs["Base Color"].default_value = (.004, .004, .005, 1); b.inputs["Roughness"].default_value = .25; e = b.inputs["Emission Strength"]
    if pic: i = t.nodes.new("ShaderNodeTexImage"); i.image = bpy.data.images.load(APPS + pic + ".png"); t.links.new(i.outputs[0], b.inputs["Emission Color"])
    else: b.inputs["Emission Color"].default_value = (*c, 1)
    if on > 0: [(setattr(e, "default_value", v), e.keyframe_insert("default_value", frame=f)) for f, v in ((0, 0), (on, 0), (on + 2, g * 1.5), (on + 7, g))]
    else: e.default_value = g
    return m
def show(m, w, h, parent, at=(0, 0, 0)): # a flat picture, the right way up for someone at -y
    me = bpy.data.meshes.new("show"); me.from_pydata([(-w / 2, 0, -h / 2), (w / 2, 0, -h / 2), (w / 2, 0, h / 2), (-w / 2, 0, h / 2)], [], [(0, 1, 2, 3)]); u = me.uv_layers.new(); [setattr(u.data[i], "uv", v) for i, v in enumerate(((0, 0), (1, 0), (1, 1), (0, 1)))]; return give(me, m, "show", parent, at, smooth=False)
def monitor(x, y, w, h, yaw, z=1.10):
    e = empty((x, y, z)); e.rotation_euler.z = rad(yaw); box((w + .016, .022, h + .016), dark, (0, .013, 0), parent=e, bevel=.005); box((w * .5, .03, h * .5), dark, (0, .034, 0), parent=e, bevel=.01); box((.05, .02, z - .76), alu, (0, .05, -(z - .74) / 2), parent=e, bevel=.004); box((.22, .16, .010), alu, (0, .03, .745 - z), parent=e, bevel=.003); return e
m1 = monitor(-.40, 1.36, .62, .37, 7); m2 = monitor(.42, 1.36, .62, .39, -9); show(lit("term", None, (.010, .013, .020), 0, 1.), .62, .37, m1, (0, .0005, 0))
MONO = "/System/Library/Fonts/Menlo.ttc"; TX, CC, KW, ST, OR = [lit(k, None, c, 0, 1.5) for k, c in (("tx", (.80, .83, .88)), ("cc", (.35, .40, .47)), ("kw", (.95, .30, .55)), ("st", (.35, .85, .50)), ("or", (1, .42, .16)))]
def say(w, z, x, y, m, f0, f1=END + 1, p=m1):
    o = text(w, m, z, (x, -.0009, y), (90, 0, 0), p, .0001, MONO, 'LEFT'); o.visible_shadow = False
    for f, h in ((0, f0 > 0), (max(1, f0), False), (f1, True)): o.hide_render = h; o.keyframe_insert("hide_render", frame=f)
PART != 'apps' and (logo("claude", OR, .020, (-.285, -.001, .155), (90, 0, 0), m1, .0002, 0), say("claude code", .0165, -.265, .155, TX, 0)); PART == 'apps' and say("Hedwig", .0165, -.285, .155, TX, 0); [box((.60, .0004, .0010), CC, (0, -.0008, z), parent=m1, bevel=0) for z in (.135, .066)]
# before he asks, it is already writing: lines of an app go up the screen
CODE = (("struct", " Workout: Identifiable {"), ("    let", " id = UUID()"), ("    var", " exercise: String"), ("    var", " sets: [SetEntry]"), ("}", ""), ("struct", " LogView: View {"), ("    @State", " private var today = Workout()"), ("    var", " body: some View {"), ("        List", "(today.sets) { set in"), ("            SetRow", "(set)"), ("        }", ""), ("    }", ""), ("}", ""))
def listing(f0, step, f1=END + 1, top=.040):
    for i, (a, b_) in enumerate(CODE):
        f = f0 + i * step; say(a, .0145, -.290, top - i * .0178, KW if a.strip() not in ("}",) else TX, f, f1); b_ and say(b_, .0145, -.290 + len(a) * .00640, top - i * .0178, TX, f, f1)
PART != 'apps' and listing(16, 5, ASK - 8); ask = "build me an app"; PART != "apps" and (say(">", .0225, -.290, .100, OR, 0), say("_", .0225, -.262, .100, TX, 0, ASK - 6))
[say(ask[:i + 1], .0225, -.262, .100, TX, ASK - 6 + i * 2, ASK - 6 + (i + 1) * 2 if i < len(ask) - 1 else END + 1) for i in range(len(ask)) if PART != 'apps']; PART != 'apps' and listing(ASK + 32, 3)
if PART == "apps":
    import json, re
    run = json.loads(re.search(r"RUN = (\[.*\]);", (Path(__file__).resolve().parent.parent / "src/data/hedwigRun.js").read_text()).group(1)); words, x, y = [w[0] for w in run], -.285, .028; amb = lit("amb", None, (1, .78, .42), 0, 1.4)
    say("hedwig  13.8M parameters, trained from scratch on a laptop", .0135, -.285, .100, CC, 0); f = 326
    for w in words:
        if w == "\n": break
        t = w.strip()
        if x > -.285 and w.startswith(" "): x += .0106
        if x + len(t) * .0106 > .285: x, y = -.285, y - .036
        say(t, .0240, x, y, amb, round(f)); x += len(t) * .0106; f += 1.55
    ASK_ = None
show(lit("halo", "shots-haloscript-hero_home_mac", on=TWO, g=.55), .62, .388, m2, (0, .0005, 0)); say("I don't know Swift.", .020, -.17, .0, TX, 172, TWO - 1, m2)
lap = empty((-.86, 1.24, .745)); lap.rotation_euler.z = rad(30); box((.33, .23, .014), alu, (0, -.10, .004), parent=lap, bevel=.004); ls = empty((0, .012, .012), lap); ls.rotation_euler.x = rad(-14); box((.33, .007, .22), alu, (0, .005, .11), parent=ls, bevel=.004); show(lit("herm", "shots-hermione-board-dark", on=TWO + 14, g=2.2), .318, .205, ls, (0, .0008, .112))
tab = empty((.86, 1.20, .86)); tab.rotation_euler = (rad(-14), 0, rad(-30)); box((.27, .008, .205), dark, (0, .005, 0), parent=tab, bevel=.004); show(lit("sirius", "shots-sirius-drifting-dark", on=TWO + 22, g=2.2), .252, .192, tab, (0, .0004, 0)); box((.10, .09, .01), alu, (.88, 1.24, .745), bevel=.003)
m3 = monitor(1.18, 1.42, .30, .21, -34, 1.32) if 0 else None
top_ = empty((0.0, 1.50, 1.50)); box((.40, .018, .285), dark, (0, .011, 0), parent=top_, bevel=.005); box((.03, .02, .56), alu, (0, .03, -.38), parent=top_, bevel=.004); show(lit("say", "p-saywhen-app-dark", on=TWO + 30, g=1.7), .386, .269, top_, (0, .0008, 0))
ph = empty((.045, 1.085, .842)); ph.rotation_euler = (rad(-16), 0, 0); box((.079, .008, .164), alu, (0, .005, 0), parent=ph, bevel=.0035); show(lit("phone0", None, (.012, .013, .016), 0, 1.), .073, .157, ph, (0, .0004, 0)); show(lit("rep", "shots-reptrack-icon", on=ONE, g=1.3), .060, .060, ph, (0, .0002, .022)); box((.05, .05, .02), alu, (.045, 1.11, .752), bevel=.004); rl = lit("replbl", None, (.9, .92, .95), ONE, 1.5); text("RepTrack", rl, .0125, (0, .0001, -.024), (90, 0, 0), ph, .0001, "/System/Library/Fonts/Supplemental/Arial Bold.ttf")
kb = empty((-.42, .99, .742)); box((.36, .12, .012), alu, (0, 0, .004), parent=kb, bevel=.004); [box((.0205, .0185, .004), dark, (-.161 + c * .0230, .042 - r_ * .0212, .011), parent=kb, bevel=.0015) for r_ in range(5) for c in range(15)]
for x, y, z, tx, p_, c in ((-.40, 1.10, 1.12, (-.42, .4, 1.15), 2.2, (.65, .78, 1)), (.42, 1.10, 1.12, (.46, .4, 1.2), 0, (1, .93, .88))):
    l = lamp('AREA', (x, y, z), tx, p_, c, .5, tall=.3); l.visible_glossy = False; l.visible_camera = False
    if not p_: key(l.data, "energy", (0, .3), (TWO, .3), (TWO + 4, 3.2)) if TWO > 0 else setattr(l.data, "energy", 3.2)
# what they kept from the journey
with bpy.data.libraries.load(f"{HERE}/assets/chess_set/chess_set.blend") as (a, b): b.objects = ["piece_king_black"]
k_ = b.objects[0]; bpy.context.collection.objects.link(k_); k_.scale = (.62,) * 3; k_.location = (-.70, 1.00, .742); lathe([(.0106 * math.sin(i / 16 * math.pi) ** .8, .0044 - .0044 * math.cos(i / 16 * math.pi)) for i in range(17)], mat("slate", (.010, .010, .012), .26), (-.655, .965, .7405), sides=40)
h = empty((.27, 1.00, .741)); h.rotation_euler.z = rad(12); lathe([(0, .002), (.027, .002), (.028, 0), (.0375, .092), (.0385, .094), (.0365, .094), (.0345, .080), (0, .080)], mat("cup", (.80, .79, .76), .5), parent=h); lathe([(0, .083), (.0352, .083)], mat("coffee", (.025, .011, .005), .12), parent=h); logo("google", mat("G", (.04, .20, .80), .5), .024, (0, -.0352, .049), (96, 0, 0), h, .0006, 0)
print("FRAME desk", round(time.time() - T0), flush=True)

# --- the two of them, from behind -------------------------------------------
def turns(rig, keys, bone="head"):
    pb = rig.pose.bones[bone]; bpy.context.view_layer.update(); m = pb.matrix_basis.copy()
    for f, x, z in keys: pb.matrix_basis = m.copy(); bend(rig, bone, x); bend(rig, bone, z, (0, 0, 1)); pb.keyframe_insert('rotation_quaternion' if pb.rotation_mode == 'QUATERNION' else 'rotation_euler', frame=f)
me_, bd_, _ = person("middleage_asian_male", age=.5, race=(0, .3, .7), hair="short04", brows="eyebrow002", wears=("male_casualsuit02", "shoes04"), weight=.5, height=.5, seed=21); sit(me_, 6); me_.rotation_euler.z = rad(180); bpy.context.view_layer.update(); hip = me_.matrix_world @ me_.pose.bones["upperleg01.L"].head; me_.location = (UX - (me_.matrix_world @ me_.pose.bones["head"].head).x, .40 - hip.y, .56 - hip.z); bpy.context.view_layer.update()
for s_ in "LR":
    q = 1 if (me_.matrix_world @ me_.pose.bones["wrist." + s_].head).x > UX else -1; tg = empty((UX + q * .10, .84, .79)); ik = me_.pose.bones["lowerarm02." + s_].constraints.new('IK'); ik.target = tg; ik.chain_count = 4; typing = [f for f in range(0, GO, 3)]
    key(tg, "location", *[(f, (UX + q * .10 + .014 * math.sin(f * 1.3 + q), .84 + .009 * math.sin(f * .9), .79 + .007 * math.sin(f * 2.1 + q))) for f in typing if ASK - 10 < f < ASK + 26 or 162 < f < 218 or 252 < f < 272] + [(0, (UX + q * .10, .84, .787))])
    for i in range(2, 6): [bend(me_, f"finger{i}-{j}.{s_}", d) for j, d in ((1, 6), (2, 14), (3, 10))]
turns(me_, ((0, 8, 0), (168, 8, 0), (182, 4, -34), (198, 4, -34), (218, 16, -14), (254, 16, -12), (274, 4, -26), (GO, 4, -26), (GO + 14, -6, -30), (GO + 26, -6, -30), (GO + 40, -12, 0), (END + (0 if END > GO else 2000), -12, 0)))
r = Android(at=(RX, .44, -.335), yaw=180, age=.05, colour=(.72, .71, .69), second=(.62, .16, .03), eye=(1, .36, .06)); r.root.scale = (.90,) * 3
box((.40, .40, .06), dark, (RX, .42, .40), bevel=.02); lathe([(.028, .1), (.028, .38)], alu, (RX, .42, 0)); lathe([(0, .09), (.22, .06), (.23, .04)], dark, (RX, .42, 0))
r.pose(0, dict(hpl=(-86, 0, 4), hpr=(-86, 0, -4), knl=(86, 0, 0), knr=(86, 0, 0), waist=(4, 0, 0), shl=(-34, 6, 0), shr=(-34, -6, 0), ell=(-52, 0, -10), elr=(-52, 0, 10), wrl=(-6, 0, 180), wrr=(-6, 0, 180)), keyed=False); r.hand("l", .0); r.hand("r", .0)
for f, h_ in ((0, (10, 0, 34)), (162, (10, 0, 34)), (174, (6, 0, 48)), (184, (16, 0, 48)), (192, (4, 0, 48)), (214, (24, 0, 26)), (254, (24, 0, 24)), (272, (6, 0, 4)), (GO - 4, (4, 0, 6)), (GO + 12, (0, 0, 50)), (GO + 26, (0, 0, 50)), (GO + 42, (-12, 0, 0)), (END, (-12, 0, 0))): r.pose(f, dict(head=h_))
r.lids(1, 1, 0); r.shine((0, 5), (END, 5)); print("FRAME people", round(time.time() - T0), flush=True)
wm = lamp('AREA', (0, -1.4, 2.35), (0, .6, 1.1), 16, (1, .62, .36), .9); wm.visible_glossy = False; key(wm.data, 'energy', (0, 16), (GO + 50, 16), (OUT + 8, 95)); lamp('AREA', (-1.6, -.6, 2.2), (-.3, .6, 1.1), 8, (.45, .60, 1), .7).visible_glossy = False
wl = lamp('AREA', (0, YG + .35, 1.9), (0, .5, 1.1), 5, (.40, .55, 1), 3., tall=1.); wl.visible_glossy = wl.visible_camera = False; key(wl.data, "energy", (0, 5), (GO, 5), (GO + 44, 26), (END, 26))

# --- the city, which falls away ---------------------------------------------
land = empty((0, 0, 0)); [(setattr(land.location, "z", -70 - .11 * max(0, f - GO) ** 2.5), land.keyframe_insert("location", index=2, frame=f)) for f in [0, GO - 2] + list(range(GO, GO + 74, 3))]
W_ = Net("tower"); tc = W_.add("SeparateXYZ"); W_.put(tc.inputs[0], W_.at); gx = W_.math("ADD", tc.outputs[0], tc.outputs[1])
cell = lambda v, k: W_.math("FLOOR", W_.math("MULTIPLY", v, k)); fr = lambda v, k: W_.math("FRACT", W_.math("MULTIPLY", v, k)); wn = W_.add("TexWhiteNoise", noise_dimensions='3D'); cb = W_.add("CombineXYZ"); inf = W_.add("ObjectInfo"); W_.put(cb.inputs[0], cell(gx, .34)); W_.put(cb.inputs[1], cell(tc.outputs[2], .31)); W_.put(cb.inputs[2], inf.outputs["Random"]); W_.put(wn.inputs["Vector"], cb.outputs[0]); on_ = W_.math("GREATER_THAN", wn.outputs["Value"], .62); box_ = W_.math("MULTIPLY", W_.math("GREATER_THAN", fr(gx, .34), .30), W_.math("GREATER_THAN", fr(tc.outputs[2], .31), .42))
W_.set(Base_Color=(.012, .014, .020), Roughness=.35, Emission_Color=W_.mix(W_.math("GREATER_THAN", wn.outputs["Value"], .86), (1, .58, .26), (.60, .78, 1)), Emission_Strength=W_.math("MULTIPLY", W_.math("MULTIPLY", on_, box_), 2.4))
cm = bpy.data.meshes.new("block"); bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1); bm.to_mesh(cm); bm.free(); cm.materials.append(W_.m)
blocks = {}
for i in range(26): # real metres, so that the windows are all one size
    w, d, h = R.uniform(14, 34), R.uniform(14, 30), R.choice((R.uniform(20, 50), R.uniform(40, 125))); bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1); [setattr(v, "co", V((v.co.x * w, v.co.y * d, (v.co.z + .5) * h))) for v in bm.verts]; m = bpy.data.meshes.new("tower"); bm.to_mesh(m); bm.free(); m.materials.append(W_.m); blocks[i] = m
for gx_ in range(-16, 17):
    for gy in range(1, 30):
        if R.random() < .12: continue
        o = bpy.data.objects.new("tower", blocks[R.randrange(26)]); bpy.context.collection.objects.link(o); o.parent = land; o.location = (gx_ * 46 + R.uniform(-5, 5), 150 + gy * 46 + R.uniform(-4, 4), 0); o.scale.z = 1
box((2400, 2400, 1), mat("ground", (.010, .011, .014), .8), (0, 700, -.5), parent=land, bevel=0); st = mat("street", (1, .6, .3), glow=5, tint=(1, .50, .20)); [box((1500, 1.6, .2), st, (0, 173 + gy * 46, .4), parent=land, bevel=0) for gy in range(0, 30, 2)]; [box((1.6, 1300, .2), st, (gx_ * 46 + 23, 800, .4), parent=land, bevel=0) for gx_ in range(-14, 15, 2)]
for o in [land] + list(land.children_recursive): o.hide_render = False; o.keyframe_insert("hide_render", frame=0); o.hide_render = True; o.keyframe_insert("hide_render", frame=GO + 66)
mist = puff("cloud", (.55, .62, .80)); [steam((R.uniform(-9, 9), R.uniform(6, 22), 14 + R.uniform(0, 26)), GO + 18 + i, 18, mist, (6, 12), (0, 0, -46), .8, seed=i) for i in range(20)]

# --- and what is above it ---------------------------------------------------
R2 = random.Random(5); vs, fs = [], []
for i in range(5200):
    p = V((R2.gauss(0, 1), R2.gauss(0, 1), R2.gauss(0, 1))).normalized() * 2400; q = p.to_track_quat('Z', 'Y').to_matrix(); r_ = .7 + 2.0 * R2.random() ** 8; k = len(vs); vs += [p + q @ V((r_ * math.cos(a), r_ * math.sin(a), 0)) for a in [j / 6 * math.tau for j in range(6)]]; fs.append(tuple(range(k, k + 6)))
sm = bpy.data.meshes.new("stars"); sm.from_pydata(vs, [], fs); star = mat("star", (1, 1, 1), glow=6, tint=(.85, .92, 1)); so = give(sm, star, "stars", smooth=False); e = star.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"]
for f, v in ((0, 0), (GO + 22, 0), (GO + 58, 7), (END, 7)): e.default_value = v; e.keyframe_insert("default_value", frame=f)
E_ = Net("earth"); n1 = E_.noise(.009, 12, .62); n2 = E_.noise(.016, 12, .66, (1, 1, 2.2), 3); c = E_.mix(E_.ramp(n1, .50, .54), (.006, .030, .11), (.045, .070, .030)); c = E_.mix(E_.ramp(n2, .50, .68), c, (.75, .80, .86)); lw = E_.add("LayerWeight"); lw.inputs[0].default_value = .5; E_.set(Base_Color=c, Roughness=.6, Emission_Color=(.10, .34, 1), Emission_Strength=E_.math("MULTIPLY", E_.math("POWER", lw.outputs["Facing"], 9.), 1.5))
earth = lathe([(1200 * math.sin(i / 180 * math.pi), -1200 * math.cos(i / 180 * math.pi)) for i in range(181)], E_.m, (0, 0, -1236), sides=256, name="earth"); [setattr(v_, "use_edge_sharp", False) for v_ in earth.data.edges]; earth.rotation_euler = (.6, .3, 0); key(earth, "rotation_euler", (0, (.6, .3, 0)), (END, (.52, .3, 0)))
earth.hide_render = True; earth.keyframe_insert("hide_render", frame=0); earth.hide_render = False; earth.keyframe_insert("hide_render", frame=GO + 52)
sun = lamp('SUN', (0, 0, 0), (0, 0, -1), 0, (1, .93, .84), .6); sun.rotation_euler = V((-1.0, -.75, -.42)).to_track_quat('-Z', 'Y').to_euler(); key(sun.data, "energy", (0, 0), (GO + 50, 0), (GO + 66, 3.6))

# --- the ship round the room, seen once we are outside -----------------------
hull, trim_, eng = mat("hull", (.66, .67, .68), .34, coat=.4), mat("hulltrim", (.62, .16, .03), .4), mat("burn", (.4, .7, 1), glow=26, tint=(.35, .62, 1)); ship = empty((0, 0, 0), name="ship"); before = set(bpy.data.objects)
loft([(2.12, 1.78, .74, 9, 0, -1.60), (2.95, 1.86, .80, 7, 0, -1.56), (3.05, 1.98, .92, 6, 0, -1.54), (2.75, 2.34, 1.28, 6, 0, -1.42), (2.1, 2.66, 1.58, 6, 0, -1.33), (.8, 2.92, 1.80, 4.5, 0, -1.26), (-2., 3.0, 1.86, 3.6, 0, -1.22), (-5.5, 2.75, 1.72, 3, 0, -1.25), (-9.0, 1.9, 1.25, 2.6, 0, -1.40), (-11.4, 1.05, .75, 2.4, 0, -1.50), (-11.8, .8, .55, 2.2, 0, -1.5)], hull, turn=(-90, 0, 0), parent=ship, thick=.03, n=96) # lofted along y: its depth runs down, so y is -z
def band(y, w, d, p, c, half, m, e_=.012): loft([(y - half, w + e_ - .01, d + e_ - .01, p, 0, c), (y - half * .8, w + e_, d + e_, p, 0, c), (y + half * .8, w + e_, d + e_, p, 0, c), (y + half, w + e_ - .01, d + e_ - .01, p, 0, c)], m, turn=(-90, 0, 0), parent=ship, thick=0, n=96, sub=0)
band(.8, 2.90, 1.785, 4.5, -1.26, .02, dark); band(-2., 2.985, 1.85, 3.6, -1.22, .02, dark); band(-5.5, 2.735, 1.71, 3, -1.25, .22, trim_, .02); band(-5.9, 2.665, 1.665, 2.96, -1.257, .02, dark, .02)
for q in (-1, 1):
    for i in range(4): lathe([(.0, .02), (.15, .02)], warm, (q * 2.965, -.1 - i * 1.15 + .05, 1.95), (0, q * 90, 0), ship); lathe([(.15, -.05), (.15, .035), (.20, .035), (.215, -.05)], dark, (q * 2.965, -.1 - i * 1.15 + .05, 1.95), (0, q * 90, 0), ship, caps=False)
for q in (-1, 1):
    box((.03, 5.5, .10), trim_, (q * 2.99, -2.6, 1.45), parent=ship, bevel=.01); wing = bpy.data.meshes.new("wing"); wing.from_pydata([(q * x, y, z + e_) for e_ in (-.07, .07) for x, y, z in ((2.4, -1.0, .75), (2.4, -7.4, .75), (7.2, -8.8, .35), (7.2, -7.0, .35))], [], [(3, 2, 1, 0), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]); give(wing, hull, "wing", ship, smooth=False, bevel=.05); box((.16, 2.0, .20), trim_, (q * 7.2, -7.9, .35), parent=ship, bevel=.04)
    loft([(-2.4, .50, .50, 2), (-1.8, .72, .72, 2), (1.2, .78, .78, 2), (2.3, .52, .52, 2)], hull, (q * 3.1, -7.4, .95), (-90, 0, 0), ship, thick=0); lathe([(0, 0), (.44, 0)], eng, (q * 3.1, -9.83, .95), (90, 0, 0), ship); lathe([(.46, 0), (.54, .02), (.54, -.25)], dark, (q * 3.1, -9.84, .95), (90, 0, 0), ship, caps=False); tl = lathe([(.42, 0), (.30, 2.2), (.0, 6.5)], eng, (q * 3.1, -9.9, .95), (90, 0, 0), ship, caps=False)
    ball(.06, mat("nav" + str(q), (1, .1, .05) if q > 0 else (.1, 1, .2), glow=30), (q * 7.25, -7.0, .40), ship)
[box((.9, .008, .16), dark, (q * 1.0, -1.2 - i * 1.7, 3.06), parent=ship, bevel=.004) for q in (-1, 1) for i in range(3)]
for o in set(bpy.data.objects) - before: o.hide_render = True; o.keyframe_insert("hide_render", frame=0); o.hide_render = False; o.keyframe_insert("hide_render", frame=OUT + 3)
for f, h in ((0, False), (OUT - 5, True), (OUT + 6, False)): glass_.hide_render = h; glass_.keyframe_insert("hide_render", frame=f)
print("FRAME built", round(time.time() - T0), flush=True); shoot({"desk": "s2026", "apps": "s2026b", "launch": "s2026c"}[PART], END, {"desk": [(0, 0), (100, 62), (190, 136), (268, 188), (348, 238), (372, 262)], "apps": None, "launch": [(0, 283), (60, 318), (110, 352), (150, 380), (218, 432)]}[PART])
