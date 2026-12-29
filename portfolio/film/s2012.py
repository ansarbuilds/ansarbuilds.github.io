"""2012, the subway. Someone gives it two gaming cards, and it learns to see.
The network that won ImageNet that year was trained on two GeForce GTX 580s, in its author's bedroom."""
from pathlib import Path; import sys; sys.path.insert(0, str(Path(__file__).parent))
from world import *
from grip import *
END = 204; s = fresh(); real("metro_vijzelgracht", 0, .16, 64); s.view_settings.exposure = .4; OUT = 176 # the tunnel ends here
crane([(0, (-.66, -.30, 1.20), (.05, .72, .96), 40, (.0, .56, .98)), (44, (-.60, -.12, 1.14), (.0, .85, .92), 46, (0, .72, .92)), (60, (-.52, -.10, 1.16), (0, .85, 1.0), 46, (0, .78, .98)), (84, (-.30, -.35, 1.28), (.0, .9, 1.28), 52, (0, .72, 1.28)), (100, (-.22, -.42, 1.28), (.0, .9, 1.26), 50, (0, .72, 1.28)), (134, (-.42, -1.22, 1.38), (.02, .95, 1.10), 24, (0, .85, 1.2)), (170, (-.22, -1.10, 1.34), (.02, .95, 1.14), 25, (0, .85, 1.2)), (END, (.0, -.55, 1.30), (0, .9, 1.27), 40, (0, .75, 1.28))], END, .008)
steel = metal("panel", (.42, .43, .44), .30, .35, True); cream = paint("cream", (.42, .41, .37), .12, .45, .42); seat = paint("seat", (.42, .10, .015), .15, .5, .34); seat2 = paint("seat2", (.50, .30, .03), .15, .5, .34); floor_ = paint("lino", (.10, .10, .105), .1, .7, .45); black = rubber("seal"); chrome = metal("pole", (.6, .6, .6), .16, .25); L = 9
pane = pane_("pane"); tube_ = mat("tube", (1, 1, 1), glow=5, tint=(.90, 1, .92))
box((L, 3.2, .1), floor_, (0, 0, -.05), bevel=0); box((L, 3.2, .08), cream, (0, 0, 2.26), bevel=0); Y = 1.30
box((L, .06, 1.0), steel, (0, Y + .03, .50), bevel=0); box((L, .06, .42), cream, (0, Y + .03, 2.02), bevel=0)
xs = [-3.9, -2.3, -.7, .9, 2.5, 4.1]
for x in xs: box((.30, .07, .82), steel, (x, Y + .03, 1.41), bevel=.01); [bolt((x + a, Y - .008, z), (90, 0, 0), None, chrome, .007) for a in (-.12, .12) for z in (1.06, 1.76)]
for a, b_ in zip(xs, xs[1:]):
    m_ = (a + b_) / 2; w = b_ - a - .30; _p = box((w, .002, .82), pane, (m_, Y + .05, 1.41), bevel=0)
    for z in (1.02, 1.80): box((w + .04, .03, .035), black, (m_, Y + .005, z), bevel=.012)
    for q in (-1, 1): box((.035, .03, .82), black, (m_ + q * w / 2, Y + .005, 1.41), bevel=.012)
for q in (-1, 1): box((L, .34, .03), cream, (0, q * .98, 2.08), (q * 38, 0, 0), bevel=.01); box((L, .10, .012), tube_, (0, q * .62, 2.205), bevel=0); box((L, .16, .02), steel, (0, q * .62, 2.215), bevel=.004)
for i in range(-9, 10): # moulded seats
    x = i * .46; m_ = seat if i % 3 else seat2; loft([(-.21, .205, .02, 5, 0, 0), (-.12, .215, .022, 5, 0, .012), (.10, .215, .022, 5, 0, .014), (.20, .205, .018, 5, 0, 0), (.225, .19, .010, 5, 0, -.010)], m_, (x, 1.00, .455), (96, 0, 0), thick=0); loft([(.0, .20, .016, 5, 0, .02), (.12, .215, .02, 5, 0, .012), (.34, .21, .02, 5, 0, .008), (.42, .18, .012, 5)], m_, (x, 1.21, .47), (-8, 0, 0), thick=0)
box((L, .36, .10), steel, (0, 1.08, .36), bevel=.02); box((L, .04, .32), steel, (0, 1.22, .16), bevel=0)
for x in (-1.62, 1.15, 3.6): lathe([(.017, 0), (.017, 2.25)], chrome, (x, .55, 0)); lathe([(.034, 0), (.030, .02), (.018, .03)], chrome, (x, .55, 0))
tube([(-L / 2, .55, 1.93), (0, .55, 1.93), (L / 2, .55, 1.93)], .016, chrome)
for i, x in enumerate((-1.2, -.35, .45, 1.7)): tube([(x, .55, 1.92), (x + .01, .53, 1.80), (x + .055, .53, 1.72), (x, .53, 1.66), (x - .055, .53, 1.72), (x - .01, .53, 1.80), (x, .55, 1.92)], .009, black)

# --- the tunnel, and then the day -------------------------------------------
warm, cool = mat("w0", (1, .6, .3), glow=22, tint=(1, .62, .30)), mat("w1", (.6, .8, 1), glow=16, tint=(.6, .8, 1)); walls = box((90, .1, 6), photo("worn_brick_wall", 2.6, (.20, .19, .18)), (-20, 3.0, 1), bevel=0); key(walls, "location", (0, (-30, 3.0, 1)), (OUT, (-0, 3.0, 1)), (OUT + 6, (62, 3.0, 1)), ease='LINEAR')
for i in range(7): # lamps, one each half second or so
    f = 2 + i * 26; b_ = box((.75, .03, .07), cool if i % 2 else warm, (-6, 2.85, 1.55 + (i % 2) * .16), bevel=.02); key(b_, "location", (f, (-6, 2.85, b_.location.z)), (f + 12, (6, 2.85, b_.location.z)), ease='LINEAR'); b_.hide_render = True
    for q, h in ((f, False), (f + 13, True)): b_.hide_render = h; b_.keyframe_insert("hide_render", frame=q)
for i in range(10): p_ = box((.25, .16, 5), steel, (-8, 2.7, 1.4), bevel=.02); f = 8 + i * 18; key(p_, "location", (f, (-7, 2.7, 1.4)), (f + 9, (7, 2.7, 1.4)), ease='LINEAR')
day = mat("day", (.85, .93, 1), glow=1); dn = next(n for n in day.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'); sky_ = box((60, .05, 9), day, (0, 9, 3), bevel=0); dv = dn.inputs["Emission Strength"]
for f, v in ((0, 0), (OUT - 2, 0), (OUT + 8, 3), (END, 22)): dv.default_value = v; dv.keyframe_insert("default_value", frame=f)
sky_.hide_render = True; sky_.keyframe_insert("hide_render", frame=0); sky_.hide_render = False; sky_.keyframe_insert("hide_render", frame=OUT - 1)
sun = lamp('AREA', (0, 3.4, 2.1), (0, .4, 1), 0, (1, .95, .88), 4, tall=1.4); key(sun.data, "energy", (0, 0), (OUT, 0), (OUT + 12, 260), (END, 900))
for q in (-2.6, 0, 2.6): lamp('AREA', (q, 0, 2.17), (q, .0, 0), 15, (.90, 1, .92), .5, tall=1.6)
kl = lamp('AREA', (-1.6, -1.1, 1.9), (0, .8, 1.1), 18, (1, .80, .6), .8); kl.visible_glossy = False

# --- the robot --------------------------------------------------------------
r = Android(at=(.0, 1.0, -.345), age=.55, colour=(.44, .42, .37), second=(.10, .20, .06), eye=(1, .22, .025)); r.root.scale = (.90,) * 3; w = r.J["waist"]
r.pose(0, dict(hpl=(-86, 0, -5), hpr=(-86, 0, 5), knl=(84, 0, 0), knr=(84, 0, 0), waist=(2, 0, 0), shl=(-24, 5, 0), shr=(-24, -5, 0), ell=(-42, 0, -10), elr=(-42, 0, 10), wrl=(-14, 0, 180), wrr=(-14, 0, 180)), keyed=False); r.hand("l", -.12); r.hand("r", -.12)
for f, h in ((0, (22, 0, 8)), (40, (24, 0, 6)), (52, (24, 0, 6)), (58, (14, 6, 4)), (66, (20, -3, 2)), (84, (0, 0, -4)), (104, (-2, 0, -4)), (118, (3, 0, -40)), (134, (3, 0, -40)), (148, (0, 0, 40)), (160, (0, 0, 40)), (174, (-2, 0, 0)), (END, (-3, 0, 0))): r.pose(f, dict(head=h))
for f, k in ((0, .28), (54, .28), (57, .0), (62, .2), (70, 0), (80, 0), (85, .95), (106, .95), (109, 0), (112, .95), (140, .95), (142, 0), (145, .95), (END, 1)): r.lids(k, k, f)
r.shine((0, .9), (55, .9), (57, .1), (64, .3), (72, .2), (82, .4), (88, 4), (END, 5))
eb = r.glow.node_tree.nodes["Principled BSDF"].inputs["Emission Color"]
for f, c in ((0, (1, .22, .025)), (70, (1, .22, .025)), (84, (.30, 1, .04)), (END, (.30, 1, .04))): eb.default_value = (*c, 1); eb.keyframe_insert("default_value", frame=f)

# --- two cards --------------------------------------------------------------
shroud = mat("shroud", (.012, .012, .013), .32); pcb = paint("pcb", (.012, .028, .016), .1, .2, .5); green = mat("nv", (.18, .60, .0), .4); lit_ = bpy.data.materials.new("run"); lit_.use_nodes = True; lb = lit_.node_tree.nodes["Principled BSDF"]; lb.inputs["Base Color"].default_value = (.02, .05, .0, 1); lb.inputs["Emission Color"].default_value = (.28, 1, .02, 1); ls = lb.inputs["Emission Strength"]
for f, v in ((0, .15), (53, .15), (56, 7), (60, 1.5), (68, 6), (END, 6)): ls.default_value = v; ls.keyframe_insert("default_value", frame=f)
FB = "/System/Library/Fonts/Supplemental/Arial Bold.ttf"
def gpu(x):
    """A GTX 580, standing on edge, its far end first into the slot."""
    g = empty((x, -.15, .275), w, "gpu"); O = dict(parent=g); box((.030, .255, .100), shroud, (0, 0, 0), bevel=.006, **O); box((.003, .260, .106), pcb, (.017, 0, 0), bevel=.001, **O); box((.026, .012, .104), chrome, (0, -.134, 0), bevel=.002, **O)
    [box((.020, .003, .005), black, (0, -.1405, z), bevel=0, **O) for z in [-.04 + i * .010 for i in range(9)]]
    f = empty((-.0155, .055, 0), g, "fan"); lathe([(.040, 0), (.040, .003), (.037, .003), (.036, -.006)], black, turn=(0, -90, 0), parent=f, caps=False); lathe([(0, .002), (.013, .002), (.014, -.004)], shroud, turn=(0, -90, 0), parent=f)
    [box((.0015, .022, .007), black, (.001, .024 * math.cos(a), .024 * math.sin(a)), (math.degrees(a) + 25, 0, 0), f, .0004) for a in [i / 13 * math.tau for i in range(13)]]; key(f, "rotation_euler", (0, 0), (55, 0), (75, 3), (END, 60), ease='LINEAR', index=0)
    box((.0012, .10, .004), lit_, (-.0156, -.055, .040), bevel=0, **O); text("GEFORCE GTX 580", mat("print", (.75, .76, .74), .5), .0105, (-.0157, -.062, .024), (90, 0, -90), g, .0002, FB); logo("nvidia", green, .046, (-.0157, -.062, -.010), (90, 0, -90), g, .0004, 0); box((.004, .20, .006), lit_, (-.004, -.0, .0505), bevel=0, **O); return g
g1, g2 = gpu(-.062), gpu(.062)
for x in (-.062, .062): box((.052, .06, .122), r.mats["D"], (x, -.128, .275), parent=w, bevel=.004); [box((.006, .030, .122), r.mats["M"], (x + q * .026, -.150, .275), parent=w, bevel=.002) for q in (-1, 1)]
key(g2, "location", (0, (.30, -.30, .36)), (12, (.24, -.31, .37)), (30, (.062, -.305, .280)), (36, (.062, -.30, .275)), (50, (.062, -.17, .275)), (53, (.062, -.15, .275))); key(g2, "rotation_euler", (0, rad(62)), (12, rad(50)), (30, rad(3)), (36, 0), index=2)
gl = lamp('POINT', (0, .62, .86), power=0, colour=(.45, 1, .15), size=.05); key(gl.data, "energy", (0, 0), (54, 0), (56, 5), (61, 1), (69, 4), (END, 3))

# --- the people -------------------------------------------------------------
def passenger(x, *a, **k):
    rig, b, p = person(*a, **k); sit(rig, 5); bpy.context.view_layer.update(); hip = rig.matrix_world @ rig.pose.bones["upperleg01.L"].head; foot = min((rig.matrix_world @ rig.pose.bones[n].tail).z for n in ("foot.L", "foot.R")); rig.location = (x, .98 - hip.y, .57 - hip.z); return rig, b, p
m1, b1, _ = passenger(-.80, "old_african_male", age=.84, race=(1, 0, 0), hair=None, wears=("male_casualsuit05", "shoes04", "fedora01"), weight=.6); bend(m1, "neck01", 6)
m2, b2, _ = passenger(.64, "young_asian_female", age=.46, man=0., race=(0, 0, 1), hair="bob01", brows="eyebrow005", wears=("male_casualsuit01", "shoes04"), height=.45); bend(m2, "neck01", 4)
under_ = {g.index for g in b2.vertex_groups if g.name.startswith(("upperarm", "shoulder01", "lowerarm01", "clavicle", "breast", "spine"))}; vg = b2.vertex_groups.new(name="under the shirt"); vg.add([v.index for v in b2.data.vertices if abs(v.co.x) > .075 and sum(g.weight for g in v.groups if g.group in under_) > .8], 1, 'REPLACE') # so no skin comes through the sleeve
mk = b2.modifiers.new("Sleeve", 'MASK'); mk.vertex_group = vg.name; mk.invert_vertex_group = True
def turns(rig, keys, bone="head"):
    pb = rig.pose.bones[bone]; bpy.context.view_layer.update(); m = pb.matrix_basis.copy()
    for f, x, z in keys: pb.matrix_basis = m.copy(); bend(rig, bone, x); bend(rig, bone, z, (0, 0, 1)); pb.keyframe_insert('rotation_quaternion' if pb.rotation_mode == 'QUATERNION' else 'rotation_euler', frame=f)
turns(m1, ((0, 14, 10), (50, 14, 12), (62, 8, 48), (100, 4, 50), (120, 2, 46), (170, 2, 48), (182, 0, 20), (END, 0, 20)))
turns(m2, ((0, 22, -46), (54, 24, -46), (74, 6, -50), (110, 4, -50), (146, 2, -46), (172, 2, -44), (184, 0, -16), (END, 0, -16)))
turns(m2, ((0, 16, -18), (30, 20, -24), (52, 20, -24), (76, 4, -8), (END, 2, -6)), "spine03"); turns(m2, ((0, 8, 0), (24, 23, -6), (40, 22, -6), (54, 22, -6), (66, 18, -5), (88, 0, 0), (END, 0, 0)), "spine05")
G = Grip(m2, "R"); Z = .020
hold, closed = G.shape({1: ((.0185, -.088, Z), (1, 0, 0)), 2: ((-.0166, -.108, Z), (-1, 0, 0)), 3: ((-.0166, -.086, Z - .004), (-1, 0, 0)), 4: ((-.0166, -.064, Z), (-1, 0, 0))}, (-.55, .10, -.83), (.83, 0, -.55), box=((-.0166, -.140, -.053), (.0185, .13, .0535)))
_, opened = G.shape({1: ((.0185, -.088, Z + .012), (1, 0, 0)), 2: ((-.0166, -.108, Z + .012), (-1, 0, 0)), 3: ((-.0166, -.086, Z + .008), (-1, 0, 0)), 4: ((-.0166, -.064, Z + .012), (-1, 0, 0))}, (-.55, .10, -.83), (.83, 0, -.55), loose=.020, report=False, box=((-.0166, -.140, -.053), (.0185, .13, .0535)))
q = None; worst = (0, 0, 0)
for f in list(range(0, 57, 2)) + [59, 62, 65, 69, 73, 77]:
    bpy.context.scene.frame_set(f); lift = max(0, f - 56) / 9; k = T(np.eye(3), (.03 * lift ** 2.6, -.03 * lift, .115 * min(lift, 1.25) ** 1.4)); arm_, q, mm, dg = G.reach(np.array(m2.matrix_world.__class__(g2.matrix_world)) @ k @ hold, q, [(*[np.array(r.J[n].matrix_world.translation) for n in c], .118) for c in (("shr", "elr"), ("elr", "wrr"))] + [(np.array(r.J["waist"].matrix_world.translation), np.array(r.J["chest"].matrix_world.translation) + (0, 0, .25), .205)]); worst = max(worst, (mm, dg, f)); mm > 1 and print("FRAME misses at", f, round(mm), "mm", round(dg), "deg"); G.write(arm_, f)
    if f in (0, 54): G.write(closed, f)
    if f == 59: G.write(opened, f)
print("FRAME arm: worst miss %.2f mm, %.1f degrees, at %d" % worst); G.write({**{n: G.home[n] for n in G.arm}, **{n: G.home[n] for n in closed}}, 92); bpy.context.scene.frame_set(0)
if os.environ.get("LOOK"):
    def under(o, top):
        while o:
            if o == top: return True
            o = o.parent
    left = [o for o in s.objects if o.type == 'MESH' and not o.hide_render and under(o, r.J["shr"])]; card = [o for o in s.objects if o.type == 'MESH' and not o.hide_render and under(o, g2)]; bot = [o for o in s.objects if o.type == 'MESH' and not o.hide_render and under(o, w) and o not in left and o not in card]; them = [o for o in s.objects if o.type == 'MESH' and (o.parent == m2 or o == b2)]
    for f in (0, 12, 24, 36, 46, 53, 56, 59, 62, 65, 70, 76, 82, 88, 94): s.frame_set(f); a = tree_of(them); print("FRAME at", f, "skin in card %.1f mm, nearest %.1f" % sunk(b2, g2, (-.0166, -.140, -.053), (.0185, .13, .0535)), "| crossing robot arm", len(a.overlap(tree_of(left))), "body", len(a.overlap(tree_of(bot))))
    for f in (0, 36, 53, 62, 76):
        s.frame_set(f); T_ = {t.name: tree_of([t]) for t in them}; res = []
        for o in bot + left:
            t = tree_of([o])
            for n, h in T_.items():
                c = h.overlap(t)
                if c: res.append((len(c), n[:22], o.name, o.parent.name if o.parent else "", [round(x, 2) for x in o.evaluated_get(bpy.context.evaluated_depsgraph_get()).matrix_world.translation]))
        print("FRAME who", f, sorted(res, reverse=True)[:9])
    s.frame_set(0)
prop("vintage_suitcase", (-1.62, .95, .0), 86, 1.)

# --- what it sees -----------------------------------------------------------
tagm = bpy.data.materials.new("tag"); tagm.use_nodes = True; tb = tagm.node_tree.nodes["Principled BSDF"]; tb.inputs["Base Color"].default_value = (0, 0, 0, 1); tb.inputs["Emission Color"].default_value = (.35, 1, .06, 1); tb.inputs["Emission Strength"].default_value = 2.2; MONO = "/System/Library/Fonts/Menlo.ttc"; cam = s.camera
def tag(words, at, wd, ht, f0, f1=END + 1):
    h = empty(at, name="tag"); c = h.constraints.new('COPY_ROTATION'); c.target = cam; t = .0022; k = min(wd, ht) * .26
    for x in (-1, 1):
        for y in (-1, 1): box((k, t, t), tagm, (x * (wd - k) / 2, y * ht / 2, 0), parent=h, bevel=0); box((t, k, t), tagm, (x * wd / 2, y * (ht - k) / 2, 0), parent=h, bevel=0)
    text(words, tagm, .058, (-wd / 2, ht / 2 + .040, 0), (0, 0, 0), h, .0002, MONO, 'LEFT')
    key(h, "scale", (f0, (1.5,) * 3), (f0 + 5, (1,) * 3))
    for o in h.children:
        for f, v in ((0, True), (f0, False), (f1, True)): o.hide_render = v; o.keyframe_insert("hide_render", frame=f)
        o.visible_shadow = False
tag("cowboy hat 71%", (-.765, .84, 1.335), .30, .17, 122, 200); tag("trench coat 58%", (-.77, .74, .97), .54, .42, 130, 200)
tag("jersey 64%", (.68, .74, .84), .42, .30, 146, 200); tag("bullet train 88%", (.62, 1.20, 1.56), .62, .20, 156, 200)
shoot("s2012", END, [(0, 0), (160, 84), (214, 122), (300, 203)])
