"""Made-up people, from MakeHuman's public-domain parts. No one real."""
from android import *
import importlib
bpy.ops.preferences.addon_enable(module="bl_ext.user_default.mpfb") if "bl_ext.user_default.mpfb" not in bpy.context.preferences.addons else None
S = importlib.import_module("bl_ext.user_default.mpfb.services"); HS, TS = S.HumanService, S.TargetService
MH = os.path.join(HERE, "mh")

def person(skin, at=(0, 0, 0), yaw=0, age=.5, man=1., weight=.5, muscle=.5, height=.5, race=(0, 1, 0), hair="short02", brows="eyebrow001", wears=("male_elegantsuit01", "shoes01"), face=(), shades=None, seed=1):
    """`face` is (target, amount) pairs: what makes this one themselves. `age` .5 is 25 years, 1 is 90."""
    d = TS.get_default_macro_info_dict(); d.update(gender=man, age=age, weight=weight, muscle=muscle, height=height, proportions=.6); d["race"] = dict(zip(("african", "caucasian", "asian"), race))
    b = HS.create_human(macro_detail_dict=d, scale=.1); R = random.Random(seed); T = os.path.join(os.path.dirname(S.__file__), "..", "data", "targets")
    for t, w in face: TS.load_target(b, os.path.join(T, t + ".target.gz"), weight=w)
    rig = HS.add_builtin_rig(b, "default_no_toes"); mods = b.modifiers.new("Sub", 'SUBSURF'); mods.levels = 1; mods.render_levels = 2
    HS.set_character_skin(f"{MH}/skins/{skin}/{skin}.mhmat", b, skin_type="ENHANCED_SSS")
    parts = [("Eyes", "eyes/high-poly/high-poly"), ("Eyebrows", f"eyebrows/{brows}/{brows}"), ("Eyelashes", "eyelashes/eyelashes02/eyelashes02"), ("Teeth", "teeth/teeth_base/teeth_base"), ("Tongue", "tongue/tongue01/tongue01")] + ([("Hair", f"hair/{hair}/{hair}")] if hair else []) + [("Clothes", f"clothes/{w}/{w.replace('fedora_cocked', 'fedora_cocked')}") for w in wears]
    out = {}
    for kind, p in parts:
        if os.path.exists(f"{MH}/{p}.mhclo"): out[p.split("/")[-1]] = HS.add_mhclo_asset(f"{MH}/{p}.mhclo", b, asset_type=kind, subdiv_levels=2, material_type="MAKESKIN")
        else: print("missing", p)
    rig.location = at; rig.rotation_euler.z = rad(yaw); return rig, b, out

def bend(rig, bone, deg, axis=(1, 0, 0)):
    """Turns a bone about a direction of the person's own: x is to their left, -y is ahead."""
    bpy.context.view_layer.update(); pb = rig.pose.bones[bone]; h = pb.head.copy(); pb.matrix = Matrix.Translation(h) @ Matrix.Rotation(rad(deg), 4, V(axis)) @ Matrix.Translation(-h) @ pb.matrix; bpy.context.view_layer.update()
def arms(rig, down=38, elbow=0, inward=0, ahead=0):
    for s, k in ((".L", 1), (".R", -1)):
        bend(rig, "upperarm01" + s, k * down, (0, 1, 0)); ahead and bend(rig, "upperarm01" + s, -ahead); elbow and bend(rig, "lowerarm01" + s, -elbow); inward and bend(rig, "lowerarm01" + s, -k * inward, (0, 0, 1))
def sit(rig, knees=4, lean=0, lap=True):
    for s, k in ((".L", 1), (".R", -1)): bend(rig, "upperleg01" + s, -84); bend(rig, "upperleg01" + s, k * knees, (0, 0, 1)); bend(rig, "lowerleg01" + s, 84)
    lean and bend(rig, "spine05", -lean); arms(rig, 47, 20 if lap else 0, 10 if lap else 0, 24)
    if lap:
        for s, k in ((".L", 1), (".R", -1)):
            bpy.context.view_layer.update(); f = rig.pose.bones["lowerarm02" + s]; bend(rig, "lowerarm02" + s, k * 62, tuple(f.y_axis)); bend(rig, "wrist" + s, 22)
            for i in range(2, 6):
                for j, d in ((1, 16), (2, 24), (3, 16)): bend(rig, f"finger{i}-{j}{s}", d)
def fist(rig, side, deg=(55, 70, 45), thumb=30):
    """Closes a hand. Works out for itself which way each finger folds: whichever brings its tip to the palm."""
    pb = rig.pose.bones; up = bpy.context.view_layer.update; up(); wrist = pb["wrist" + side].head.copy()
    for i in range(2, 6):
        js = [pb[f"finger{i}-{j}{side}"] for j in (1, 2, 3)]; old = [b.matrix_basis.copy() for b in js]; best = None
        for ax in ('X', 'Z'):
            for sg in (1, -1):
                for b, m, d in zip(js, old, deg): b.matrix_basis = m @ Matrix.Rotation(rad(sg * d), 4, ax)
                up(); q = (js[2].tail - wrist).length; best = min(best or (9, 'X', 1), (q, ax, sg))
        for b, m, d in zip(js, old, deg): b.matrix_basis = m @ Matrix.Rotation(rad(best[2] * d), 4, best[1])
    js = [pb[f"finger1-{j}{side}"] for j in (1, 2, 3)]; old = [b.matrix_basis.copy() for b in js]; goal = pb["finger2-2" + side].head.copy(); best = None # and the thumb over the top
    for ax in ('X', 'Z'):
        for sg in (1, -1):
            for b, m, d in zip(js, old, (.5, 1, 1)): b.matrix_basis = m @ Matrix.Rotation(rad(sg * d * thumb), 4, ax)
            up(); q = (js[2].tail - goal).length; best = min(best or (9, 'X', 1), (q, ax, sg))
    for b, m, d in zip(js, old, (.5, 1, 1)): b.matrix_basis = m @ Matrix.Rotation(rad(best[2] * d * thumb), 4, best[1])
    up()
def skin_detail(b):
    """Pores, and an uneven shine."""
    for m in b.data.materials:
        if not m or not m.use_nodes: continue
        t = m.node_tree; P = [n for n in t.nodes if n.type == 'BSDF_PRINCIPLED']
        print("SKIN", m.name, [n.type for n in t.nodes], [(i.name, i.default_value) for n in P for i in n.inputs if i.name in ("Roughness", "Subsurface Weight", "Subsurface Scale")])
