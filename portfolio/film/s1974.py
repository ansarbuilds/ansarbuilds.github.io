"""The long winter. The same car, on a siding, under years of snow. Then somebody comes with a lantern.
After 1974 the money for this kind of work dried up, twice; a few people carried on."""
from pathlib import Path; import sys; sys.path.insert(0, str(Path(__file__).parent))
from world import *
from hands import *
END = 250; s = fresh(); real("snowy_forest_path_01", 200, .05, 64); s.view_settings.exposure = .55; COME = 74
for f, v in ((0, -7), (16, .55), (END - 12, .55), (END, -6)): s.view_settings.exposure = v; s.view_settings.keyframe_insert("exposure", frame=f)
crane([(0, (-6.4, -11.4, 3.1), (.6, -.2, 2.35), 32, (0, -.9, 2.2)), (90, (-3.6, -8.2, 2.75), (.5, -.4, 2.35), 33, (0, -.9, 2.2)), (165, (-1.5, -4.9, 2.5), (.35, -.7, 2.36), 38, (0, -.9, 2.3)), (END, (-.55, -3.25, 2.42), (.10, -.8, 2.40), 46, (0, -1.0, 2.42))], END, .006, 2.4)
world = empty((0, 0, 0)); set_ = (Path(__file__).parent / "s1958.py").read_text(); iron = metal("iron", (.09, .09, .095), .42, .7); P0 = 1.02; GO = 10 ** 6; X = lambda f: 0
snow_ = photo("snow_02", 2.6, (.66, .72, .84)); track_y = .15; steel_ = metal("rail", (.20, .15, .12), .5, .8); R = random.Random(5)
def snowed(m, k): # it lies on whatever faces up
    t = m.node_tree; b = next(n for n in t.nodes if n.type == 'BSDF_PRINCIPLED'); L = t.links; add = lambda q: t.nodes.new("ShaderNode" + q); g, x, a, n, u, c, mx = add("NewGeometry"), add("SeparateXYZ"), add("MapRange"), add("TexNoise"), add("Math"), add("TexCoord"), add("Mix")
    L.new(g.outputs["Normal"], x.inputs[0]); L.new(c.outputs["Object"], n.inputs["Vector"]); n.inputs["Scale"].default_value = 26; n.inputs["Detail"].default_value = 6; u.operation = 'ADD'; L.new(x.outputs[2], u.inputs[0]); L.new(n.outputs[0], u.inputs[1]); a.interpolation_type = 'SMOOTHSTEP'; a.inputs["From Min"].default_value = 1.12 - k; a.inputs["From Max"].default_value = 1.22 - k; L.new(u.outputs[0], a.inputs["Value"])
    mx.data_type = 'RGBA'; s_ = [i for i in mx.inputs if i.enabled]; old = b.inputs["Base Color"]; L.new(a.outputs[0], s_[0]); L.new(old.links[0].from_socket, s_[1]) if old.links else setattr(s_[1], "default_value", old.default_value); s_[2].default_value = (.70, .76, .86, 1); L.new(next(o for o in mx.outputs if o.enabled), old)
def drift(x0, x1, y0, y1, z, high, seed, step=.16): # a lie of snow, deeper where the wind left it
    nx, ny = int((x1 - x0) / step), int((y1 - y0) / step); vs = [(x0 + i * step, y0 + j * step, z + high * (.5 + .5 * noise.noise(V((i * step * .35, j * step * .5, seed)))) + .03 * noise.noise(V((i * step * 2.2, j * step * 2.2, seed)))) for j in range(ny) for i in range(nx)]
    me = bpy.data.meshes.new("drift"); me.from_pydata(vs, [], [(j * nx + i, j * nx + i + 1, (j + 1) * nx + i + 1, (j + 1) * nx + i) for j in range(ny - 1) for i in range(nx - 1)]); return give(me, snow_, "drift")
drift(-22, 26, -16, -1.62, P0 - .16, .34, 3.3); drift(-30, 40, -1.7, 34, -.10, .5, 8.1, .3); box((60, .4, 1.4), snow_, (8, -1.72, .42), bevel=.12)
fir = prop("fir_tree_01", (13.5, 9, -.2), 20, 1.); tall = max((o.matrix_world @ V(c)).z for o in fir.children_recursive if o.type == 'MESH' for c in o.bound_box); print("FRAME fir", round(tall, 1), len(fir.children_recursive))
for i in range(26): twin(fir, (-26 + i * 1.9 + R.uniform(-.8, .8), R.uniform(7, 17), -.2), R.uniform(0, 360), R.uniform(.8, 1.35) * 8 / max(tall, 1))
[snowed(m, .10) for m in {ms.material for o in fir.children_recursive if o.type == 'MESH' for ms in o.material_slots if ms.material}]
# the car itself, exactly as it was
car = set_[set_.index("# --- the baggage car"):set_.index("# --- the sign")]; car = car.replace("lan = prop(", "lan0 = prop(").replace("power=75", "power=0").replace(".62, .17, .09", ".40, .13, .08"); exec(car)
lamp('AREA', (4, 24, 15), (2, 0, 2), 5600, (.34, .50, 1), 14); lamp('AREA', (-9, -13, 11), (0, -1, 2), 1500, (.36, .50, .95), 7); lamp('AREA', (1.7, .9, F + 2.2), (0, -.7, 2.2), 16, (.42, .60, 1), .7)
drift(-1.42, 1.42, -1.34, -.55, F - .02, .16, 5.5, .05); [ball(r_, snow_, p_, squash=(1.5, 1, .42)) for r_, p_ in ((.34, (-1.1, -.95, F)), (.26, (1.05, -1.1, F)), (.22, (.62, -.75, F)))]
box((12.9, 3.3, .22), snow_, (0, .15, F + H + .24), bevel=.09); [lathe([(.022, 0), (.012, -.12), (.003, -R.uniform(.2, .55)), (0, -.56)], glass("ice", (.86, .94, 1)) if not i else bpy.data.materials["ice"], (-5.8 + i * .29 + R.uniform(-.1, .1), y0 - .10, F + H + .08), sides=10) for i in range(40)]

# --- the robot, snowed on ---------------------------------------------------
r = Android(at=(0, -.70, F - .33), yaw=0, age=1., colour=(.34, .30, .22), second=(.22, .05, .015)); r.root.scale = (.92,) * 3; r.back.hide_render = True
[snowed(m, k) for m, k in ((r.mats["P"], .16), (r.mats["A"], .16), (r.mats["D"], .02), (r.mats["M"], .0))]
def cap(joint, at, size, seed): # and where it is deep
    bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=4, radius=1)
    for v in bm.verts: v.co = V((v.co.x * size[0], v.co.y * size[1], max(-.12, v.co.z) * size[2])) * (1 + .16 * noise.noise(v.co * 2.1 + V((seed, 0, 0))) + .05 * noise.noise(v.co * 7))
    me = bpy.data.meshes.new("cap"); bm.to_mesh(me); bm.free(); return give(me, snow_, "cap", r.J[joint], at)
cap("head", (0, .015, .262), (.118, .125, .075), 1); cap("shl", (-.012, 0, .066), (.066, .078, .050), 2); cap("shr", (.012, 0, .066), (.066, .078, .050), 3)
r.pose(0, dict(hpl=(-86, 0, -6), hpr=(-86, 0, 6), knl=(80, 0, 0), knr=(80, 0, 0), shl=(-14, -4, 0), shr=(-14, 4, 0), ell=(-34, 0, -10), elr=(-34, 0, 10), wrl=(-6, 0, 180), wrr=(-6, 0, 180)), keyed=False); [Hand(r, q).shape(.03, None, "rest") for q in "lr"]
for f, d in ((0, dict(head=(27, 7, 0), waist=(13, 3, 0))), (196, dict(head=(27, 7, 0), waist=(13, 3, 0))), (222, dict(head=(13, 4, 24), waist=(10, 2, 2))), (END, dict(head=(8, 3, 30), waist=(9, 2, 3)))): r.pose(f, d)
for f, k in ((0, .10), (186, .10), (194, .3), (198, .12), (212, .55), (END, .62)): r.lids(k, k, f)
r.shine((0, 0), (182, 0), (185, .7), (187, .05), (192, 1.2), (195, .2), (204, 2.2), (END, 3))

# --- the ones who kept going ------------------------------------------------
def walker(x0, x1, y, f0, f1, skin, turn_to, **k):
    rig, b, _ = person(skin, (0, 0, 0), 0, **k); arms(rig, 47, 10, 0, 5); rig.rotation_euler = (0, 0, rad(-90)); steps = round((f1 - f0) / 13); bpy.context.view_layer.update()
    for f in range(f0, f1 + 1, 3): t = ease_(f0 - 30, f1, f) * 1.0; t = (f - f0) / (f1 - f0); t = 1.35 * t - .35 * t ** 3 if t < 1 else 1; rig.location = (x0 + (x1 - x0) * min(1, t), y, P0 + .02 + .018 * abs(math.sin((f - f0) / 13 * math.pi))); rig.keyframe_insert("location", frame=f)
    for f, a in ((f0, -90), (f1 - 12, -90), (f1 + 10, turn_to)): rig.rotation_euler.z = rad(a); rig.keyframe_insert("rotation_euler", frame=f)
    for sd, ph in ((".L", 0), (".R", math.pi)):
        for bn, amp, off in (("upperleg01", .42, 0), ("lowerleg01", .44, 1.2)):
            pb = rig.pose.bones[bn + sd]; pb.rotation_mode = 'XYZ'; e0 = V(pb.rotation_euler)
            for f in range(f0, f1 + 1, 2): a = (f - f0) / 13 * math.pi + ph; d = 1 - ease_(f1 - 16, f1, f); pb.rotation_euler = e0 + V(((math.sin(a) * -amp) if bn[0] == "u" else max(0, math.sin(a - off)) * amp * 1.6, 0, 0)) * d; pb.keyframe_insert("rotation_euler", frame=f)
    return rig
a_ = walker(8.6, .98, -2.35, COME - 40, 168, "middleage_caucasian_female" if os.path.exists(f"{MH}/skins/middleage_caucasian_female") else "young_caucasian_female", -150, age=.6, man=0., hair=None, brows="eyebrow005", wears=("male_elegantsuit01", "shoes04", "fedora_cocked"), height=.55, seed=3)
b_ = walker(10.2, 2.05, -2.95, COME - 34, 178, "middleage_african_male", -128, age=.62, race=(1, 0, 0), hair="short02", wears=("male_elegantsuit01", "shoes04", "fedora01"), height=.56, seed=8)
# a lantern, in the first one's hand, lifted to see
wr = "wrist.R"; bpy.context.scene.frame_set(168); bpy.context.view_layer.update(); w0 = a_.matrix_world @ a_.pose.bones[wr].head; ik = a_.pose.bones["lowerarm02.R"].constraints.new('IK'); tg = empty(w0); ik.target = tg; ik.chain_count = 4
for f, v in ((0, 0), (168, 0), (190, 1)): ik.influence = v; ik.keyframe_insert("influence", frame=f)
key(tg, "location", (168, w0), (192, (.70, -1.98, 2.30)), (END, (.70, -1.98, 2.32)))
[fist(a_, q) for q in (".R", ".L")]; fist(b_, ".R", (25, 30, 20)); fist(b_, ".L", (25, 30, 20))
lan = empty((0, 0, 0), name="lantern"); c = lan.constraints.new('COPY_LOCATION'); c.target = a_; c.subtarget = "finger3-2.R"; c.head_tail = .5; h = prop("Lantern_01", (0, 0, 0), 30, 1.15, lan); bpy.context.view_layer.update(); top = max((o.matrix_world @ V(q)).z for o in h.children_recursive if o.type == "MESH" for q in o.bound_box) - lan.matrix_world.translation.z; h.location.z = -top + .008; fl = lamp('POINT', (0, 0, 0), power=62, colour=(1, .56, .22), size=.05); fl.parent = lan; fl.location = (0, -.0, -.24)
for f in range(0, END, 6): fl.data.energy = 62 + 7 * noise.noise(V((f * .21, 0, 0))); fl.data.keyframe_insert("energy", frame=f)
bpy.context.scene.frame_set(200); bpy.context.view_layer.update(); print("FRAME wrist", [round(v, 2) for v in a_.matrix_world @ a_.pose.bones[wr].head], "lantern", [round(v, 2) for v in lan.matrix_world.translation])
for f in range(0, 0): pass
snowfall(1500, (-9, -12, .6), (10, 6, 8.5), frames=END, fall=(-.55, .1, -.75), size=.007); st = puff("blown", (.62, .70, .85)); [steam((R.uniform(-8, 6), R.uniform(-5, -2), 1.2), f, 130, st, (.5, 2.4), (-1.1, 0, .12), .16, None, .5, f) for f in range(-100, END, 16)]
shoot("s1974", END)
