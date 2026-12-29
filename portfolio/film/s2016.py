"""2016 and 2017, a bullet train in daylight. One surprising move, then one paper.
On the board: game 2, Seoul, 10 March 2016, as it stood when AlphaGo (black) played its 37th move."""
from pathlib import Path; import sys; sys.path.insert(0, str(Path(__file__).parent))
from world import *
from hands import *
from grip import *
import android; worn = android.paint; android.paint = lambda n, c, w=.5, g=.5, r=.38: worn(n, c, -.8, .12, r - .06) # by now it is nearly new
T0 = time.time(); END = 216; s = fresh(); real("kloofendal_48d_partly_cloudy_puresky", 150, .55, 64); SWAP = 112 # behind the partition, a year goes by
for f, v in ((0, 5.5), (7, 3.2), (20, .0), (END, .0)): s.view_settings.exposure = v; s.view_settings.keyframe_insert("exposure", frame=f)
Y = .92; TZ = .72; BX = 2.20
crane([(0, (.28, -.62, 1.34), (-.12, 1.3, 1.12), 27, (-.5, .9, 1.2)), (22, (.30, -.55, 1.30), (-.14, 1.0, 1.02), 28, (-.4, .9, 1.1)), (46, (.27, .28, 1.09), (-.02, .83, .77), 34, (0, .81, .76)), (62, (.25, .30, 1.08), (.0, .83, .78), 35, (0, .81, .76)), (82, (.02, -.12, 1.17), (.66, .92, 1.13), 40, (.62, .85, 1.18)), (98, (.12, -.24, 1.18), (.66, .92, 1.12), 38, (.62, .85, 1.18)),
       (SWAP, (.84, -.48, 1.20), (.90, .9, 1.08), 35, (1.1, .3, 1.1)), (128, (1.74, -.56, 1.26), (1.78, .92, 1.0), 30, (1.7, .9, 1.1)), (148, (2.10, .10, 1.42), (2.08, .92, .84), 30, (2.1, .9, .80)), (162, (2.20, .50, 1.34), (2.20, .93, .74), 32, (2.2, .92, .74)), (178, (2.20, .52, 1.32), (2.20, .94, .75), 33, (2.2, .93, .74)), (198, (2.14, .02, 1.22), (2.16, 1.4, 1.24), 27, (2.4, 6, 1.6)), (END, (2.22, .52, 1.22), (2.50, 1.6, 1.38), 30, (3, 12, 3))], END, .005, 3.2)

# --- the carriage -----------------------------------------------------------
white = mat("panel", (.72, .73, .73), .32, coat=.25); warmw = mat("panel2", (.60, .57, .52), .42); grey = mat("trim", (.13, .14, .15), .42); alu = mat("alu_", (.70, .71, .72), .24, 1.); cloth = photo("denim_fabric", .22, (.30, .42, .80), bump=.5); cloth2 = mat("cover", (.74, .74, .71), .9); black = rubber("seal"); pane = pane_("pane", (.94, .97, .97), .01); strip = mat("strip", (1, 1, 1), glow=3.5, tint=(1, .97, .92)); carpet = photo("denim_fabric", .5, (.35, .36, .40)); oak = photo("oak_veneer_01", .9, (1.0, .86, .66), rough=-.12, bump=.15)
W = Y + .43; L = 9.; CX = 1.1; box((L, 3.4, .06), carpet, (CX, 0, -.03), bevel=0)
def wall(x0, x1, holes): # a flat panel with rounded windows cut out
    m_ = box((x1 - x0, .05, 2.2), white, ((x0 + x1) / 2, W + .025, 1.1), bevel=0)
    for x, w in holes:
        c = box((w, .4, .74), None, (x, W, 1.27), bevel=.11, name="cut"); c.hide_render = True; b = m_.modifiers.new("c", 'BOOLEAN'); b.object = c; b.solver = 'EXACT'; c.modifiers["b"].segments = 10
wins = [(-1.55, 1.36), (0, 1.36), (2.20, 1.36), (3.75, 1.36)]; wall(CX - L / 2, CX + L / 2, wins)
def ring_(x, w, h, z, y, r, m, t): # the frame round a window
    p = []; a_ = w / 2 - r; c_ = h / 2 - r
    for q, (u, v) in enumerate(((a_, c_), (-a_, c_), (-a_, -c_), (a_, -c_))): p += [(x + u + r * math.cos(rad(q * 90 + k * 15)), y, z + v + r * math.sin(rad(q * 90 + k * 15))) for k in range(7)]
    tube(p, t, m, cyclic=True)
for x, w in wins: ring_(x, w, .74, 1.27, W - .004, .11, alu, .013); ring_(x, w - .05, .69, 1.27, W + .03, .09, black, .014); box((w + .06, .002, .80), pane, (x, W + .045, 1.27), bevel=0); box((w - .06, .018, .05), warmw, (x, W + .012, 1.60), bevel=.008); box((w * .16, .010, .012), alu, (x, W - .006, 1.578), bevel=.004)
box((L, .16, .035), warmw, (CX, W - .06, .80), bevel=.014); box((L, .05, .10), grey, (CX, W - .02, .10), bevel=.02)
loft([(-L / 2, .30, .030, 6), (L / 2, .30, .030, 6)], white, (CX, W - .28, 1.90), (0, 90, 0), thick=0, sub=0).rotation_euler = (rad(82), 0, rad(90)); box((L, .46, .03), white, (CX, W - .22, 1.86), (6, 0, 0), bevel=.012); box((L, .03, .05), alu, (CX, W - .45, 1.845), bevel=.012); box((L, .05, .006), strip, (CX, W - .30, 1.842), (6, 0, 0), bevel=0); box((L, 3.4, .05), white, (CX, 0, 2.28), bevel=0)
for q in (-.35,): box((L, .22, .012), strip, (CX, q, 2.25), bevel=0)
part = box((.05, W + .10, 2.3), white, (1.13, W / 2 - .05, 1.15), bevel=.02); box((.056, .012, 2.2), alu, (1.13, -.105, 1.12), bevel=.004)
def seat(x, face): # face 1 looks to +x
    h = empty((x, Y, 0)); h.rotation_euler.z = rad(-90 if face > 0 else 90) ; w = .50 # local: ahead is +y
    loft([(-.25, .22, .045, 5), (-.23, .245, .065, 5), (.16, .245, .070, 5), (.25, .235, .055, 5, 0, .01), (.275, .20, .025, 5, 0, .012)], cloth, (0, .02, .40), (-88, 0, 0), h, thick=0)
    loft([(-.02, .22, .05, 5), (.02, .245, .065, 5), (.30, .245, .060, 5, 0, .012), (.52, .24, .055, 5), (.64, .22, .055, 5, 0, -.004), (.68, .17, .028, 5)], cloth, (0, -.24, .40), (11, 0, 0), h, thick=0); loft([(.52, .19, .062, 5, 0, .012), (.60, .19, .064, 5, 0, .010), (.70, .16, .040, 5)], cloth2, (0, -.24, .40), (11, 0, 0), h, thick=0)
    box((.42, .36, .22), grey, (0, 0, .20), parent=h, bevel=.03)
    for q in (-1, 1): box((.055, .40, .035), grey, (q * .275, .0, .61), parent=h, bevel=.016); box((.04, .34, .26), warmw, (q * .275, -.02, .48), parent=h, bevel=.02)
for x, f in ((-.86, 1), (.80, -1), (1.46, 1), (2.98, -1)): seat(x, f)
def table(x):
    box((.56, .62, .022), white, (x, Y + .06, TZ - .011), bevel=.010); box((.568, .628, .008), alu, (x, Y + .06, TZ - .012), bevel=.003); lathe([(.035, 0), (.035, .68)], alu, (x, Y + .15, .01)); lathe([(0, .02), (.15, .015), (.16, 0)], alu, (x, Y + .15, 0))
table(0); table(BX)
led = mat("led", (1, .35, .03), glow=5, tint=(1, .32, .03)); MONO = "/System/Library/Fonts/Menlo.ttc"
for x, w in ((0, "SEOUL  10 MAR 2016"), (BX, "12 JUN 2017")): box((.94, .03, .115), black, (x, W - .012, 1.735), bevel=.01); text(w, led, .082, (x, W - .029, 1.735), (90, 0, 0), deep=.0002, font=MONO)

# --- the country going by: one piece of land, 3 metres a frame ---------------
land = empty((0, 0, 0)); key(land, "location", (0, (250, 0, -3.2)), (END, (250 - 3 * END, 0, -3.2)), ease='LINEAR'); g_ = photo("grass_ground", 9, (.42, .72, .30)); box((2600, 600, .1), g_, (0, 302, 0), parent=land, bevel=0); R = random.Random(3)
def crop(c, i): m = mat(f"crop{i}", c, .9); return m
crops = [crop(c, i) for i, c in enumerate(((.10, .17, .035), (.20, .20, .05), (.06, .12, .03), (.16, .11, .06)))]
for i in range(60): box((R.uniform(30, 90), R.uniform(14, 34), .06), R.choice(crops), (R.uniform(-1100, 1100), R.uniform(24, 260), .06), (0, 0, R.uniform(-6, 6)), land, bevel=0)
leaf = [mat(f"leaf{i}", c, .85) for i, c in enumerate(((.035, .075, .02), (.055, .10, .025), (.09, .10, .03)))]; bark = mat("bark", (.06, .045, .03), .9); shapes = []
for i in range(5): # a tree is a heap of lumps
    bm = bmesh.new()
    for k in range(26): a = R.uniform(0, math.tau); h_ = R.uniform(0, 1); r = R.uniform(.3, 2.0) * (1 - h_ * .75); bmesh.ops.create_icosphere(bm, subdivisions=3, radius=R.uniform(.45, .95), matrix=Matrix.Translation((r * math.cos(a), r * math.sin(a), 1.8 + h_ * 4.4)))
    for v in bm.verts: v.co += v.normal * (.45 * noise.noise(v.co * 1.3) + .34 * noise.noise(v.co * 4))
    me = bpy.data.meshes.new("tree"); bm.to_mesh(me); bm.free(); me.materials.append(leaf[i % 3]); me.polygons.foreach_set("use_smooth", [True] * len(me.polygons)); shapes.append(me)
def plant(x, y, k): o = bpy.data.objects.new("tree", R.choice(shapes)); bpy.context.collection.objects.link(o); o.parent = land; o.location = (x, y, -.6 * k); o.scale = (k, k, k * R.uniform(.8, 1.3)); o.rotation_euler.z = R.uniform(0, 6)
for _ in range(46): # copses
    x, y = R.uniform(-1000, 1000), R.uniform(45, 330); [plant(x + R.gauss(0, 16), max(34, y + R.gauss(0, 7)), R.uniform(.9, 1.9)) for _ in range(R.randint(4, 14))]
wl, rf = [mat(f"wall{i}", c, .8) for i, c in enumerate(((.62, .60, .55), (.45, .40, .34), (.55, .58, .60)))], [mat(f"roof{i}", c, .6) for i, c in enumerate(((.05, .07, .11), (.16, .05, .035), (.08, .08, .085)))]
for _ in range(70):
    x, y, w, d, h = R.uniform(-1000, 1000), R.uniform(70, 260), R.uniform(8, 15), R.uniform(7, 10), R.uniform(3.5, 6.5); box((w, d, h), R.choice(wl), (x, y, h / 2), parent=land, bevel=0); m = R.choice(rf); [box((w + 1, d * .62, .25), m, (x, y + q * d * .26, h + d * .15), (-q * 33, 0, 0), land, bevel=0) for q in (-1, 1)]
def alps(wide=5200, deep=1700, step=11, high=760):
    """The far mountains: broken rock, with snow lying wherever it is flat enough to stay."""
    nx, ny = wide // step, deep // step; vs = []
    for j in range(ny):
        for i in range(nx):
            x, y = (i - nx / 2) * step, j * step; bend_ = noise.noise(V((x / 700, y / 700, 3))) * 160; q = V(((x + bend_) / 620, (y + bend_) / 620, 5.3)); v = j / ny; e = min(1, v / .62) ** 1.25
            r_ = noise.ridged_multi_fractal(q, .95, 2.15, 8, 1.0, 2.0) / 2.6; vs.append((x, 1350 + y, max(-5, high * e * (.22 + .78 * r_) + 26 * e * noise.fractal(V((x / 60, y / 60, 9)), 1, 2, 4))))
    me = bpy.data.meshes.new("alps"); me.from_pydata(vs, [], [(j * nx + i, j * nx + i + 1, (j + 1) * nx + i + 1, (j + 1) * nx + i) for j in range(ny - 1) for i in range(nx - 1)]); me.update(); at = me.color_attributes.new("ground", 'FLOAT_COLOR', 'POINT')
    for k_, vert in enumerate(me.vertices):
        n_ = noise.noise(vert.co / 45) * .10 + noise.noise(vert.co / 14) * .07; f = max(0, min(1, (vert.normal.z + n_ - .50) / .14)) * max(0, min(1, (vert.co.z + 300 * n_ - 210) / 110)); rock = V((.105, .120, .145)) * (1 + 2.2 * n_); at.data[k_].color = (*(rock * (1 - f) + V((.66, .71, .79)) * f).lerp(V((.30, .38, .50)), .30), 1)
    m = Net("alps"); c = m.add("VertexColor"); c.layer_name = "ground"; m.set(Base_Color=c.outputs[0], Roughness=.95); give(me, m.m, "alps", land)
def ridge(y, high, colour, snow, seed, step=14):
    n, k = 190, 34; vs = []
    for j in range(k):
        for i in range(n): x = (i - n / 2) * step; v = j / (k - 1); e = math.sin(v * math.pi) ** 1.15; a = noise.hetero_terrain(V((x / 420, y / 300 + v * 1.7, seed)), .75, 2.1, 7, .75) * .5 + .2; vs.append((x, y + v * high * 3.2, max(-2, high * e * max(.10, a))))
    me = bpy.data.meshes.new("ridge"); me.from_pydata(vs, [], [(j * n + i, j * n + i + 1, (j + 1) * n + i + 1, (j + 1) * n + i) for j in range(k - 1) for i in range(n - 1)]); m = Net(f"ridge{seed}"); g = m.add("SeparateXYZ"); m.put(g.inputs[0], m.at); nz = m.noise(.02, 9, .65); h = m.math("ADD", m.math("DIVIDE", g.outputs[2], high * 1.4), m.math("MULTIPLY", nz, .35)); c = m.mix(m.ramp(nz, .35, .65), colour, tuple(v * .6 for v in colour)); c = m.mix(m.ramp(h, .62, .72), c, (.62, .68, .78)) if snow else c; m.set(Base_Color=c, Roughness=.95); give(me, m.m, "ridge", land)
ridge(480, 42, (.06, .10, .045), False, 2.2); ridge(900, 190, (.11, .16, .17), False, 7.7, 22); alps()
pole = metal("mast", (.40, .41, .42), .45, .4)
for i in range(-9, 22): box((.28, .28, 9), pole, (i * 48 - 330, 5.2, 4.5), parent=land, bevel=0)
sun = lamp('SUN', (3, 9, 7), (0, 0, 0), 4.2, (1, .93, .82), 1.2); sun.rotation_euler = (V((0, 0, .5)) - V((2.2, 4.2, 3.7))).to_track_quat('-Z', 'Y').to_euler()
fill = lamp('AREA', (.8, -1.3, 1.9), (.8, .9, 1.0), 26, (1, .96, .90), 2.6, tall=1.); fill.visible_glossy = False
for x in (0, BX): l = lamp('AREA', (x, W + .10, 1.3), (x, 0, .9), 20, (.84, .92, 1), 1.3, tall=.7); l.visible_glossy = False
print("FRAME place", round(time.time() - T0), flush=True)

# --- the board --------------------------------------------------------------
SQ = .0222; T = TZ + .032; ink = mat("line", (.012, .010, .008), .6); at = lambda p: V(((9 - (ord(p[1]) - 97)) * SQ, Y + (9 - (ord(p[0]) - 97)) * SQ, T))
box((.455, .455, .032), oak, (0, Y, TZ + .016), bevel=.004); [(box((18 * SQ, .0009, .0003), ink, (0, Y + i * SQ, T + .0001), bevel=0), box((.0009, 18 * SQ, .0003), ink, (i * SQ, Y, T + .0001), bevel=0)) for i in range(-9, 10)]
[lathe([(0, .0003), (.0021, .0003), (.0021, 0)], ink, (x * 6 * SQ, Y + y * 6 * SQ, T + .0001), sides=16) for x in (-1, 0, 1) for y in (-1, 0, 1)]
slate, shell_ = mat("slate", (.010, .010, .012), .26), mat("shell", (.78, .77, .72), .16, coat=.4); RS = .0106; prof = [(RS * math.sin(i / 16 * math.pi) ** .8, .0044 - .0044 * math.cos(i / 16 * math.pi)) for i in range(17)]; one = {}
for c, m in (("B", slate), ("W", shell_)): o = lathe(prof, m, sides=40); o.hide_render = True; one[c] = o.data
def stone(c, p): o = bpy.data.objects.new("stone", one[c]); bpy.context.collection.objects.link(o); o.location = p; return o
GAME = "Bpd Wdp Bcd Wqp Bop Woq Bnq Wpq Bcn Wfq Bmp Wqn Bic Wdj Bpo Wqo Bcp Wcq Bbq Wco Bbp Wbo Bdo Wbn Bdq Wep Bdr Wcm Bjp Wcg Bed Wqf Bqe Wpf Bnd Wpi".split(); P37 = at("oj")
for m in GAME: stone(m[0], at(m[1:]) + V((R.uniform(-.0006, .0006), R.uniform(-.0006, .0006), .0002)))
s37 = stone("B", P37)
def bowl(x, y, c): lathe([(0, .004), (.034, .004), (.046, .018), (.048, .034), (.040, .046), (.037, .046), (.043, .033), (.041, .019), (.03, .010), (0, .010)], oak, (x, y, TZ)); [stone(c, (x + r * math.cos(a), y + r * math.sin(a), TZ + z)) for r, a, z in [(R.uniform(0, .028), R.uniform(0, 6.3), R.uniform(.020, .036)) for _ in range(34)]]
bowl(-.19, Y + .285, "B"); bowl(.19, Y + .285, "W")
plate = empty((.0, Y - .240, TZ + .0005)); pr = mat("print", (.03, .035, .045), .5); box((.17, .006, .034), white, (0, .000, .017), (-14, 0, 0), plate, .002); dm = mat("dm", (.03, .22, .85), .35); logo("deepmind", dm, .022, (-.062, -.0036, .017), (76, 0, 0), plate, .0004, 0); text("AlphaGo", pr, .023, (.014, -.0036, .0165), (76, 0, 0), plate, .0002, "/System/Library/Fonts/Avenir Next.ttc")

# --- the robot --------------------------------------------------------------
AX = -.70; r = Android(at=(AX, Y, -.345), yaw=90, age=.25, colour=(.66, .67, .67), second=(.03, .13, .52), eye=(.10, .55, 1)); r.root.scale = (.90,) * 3; p = r.pose
p(0, dict(hpl=(-86, 0, -5), hpr=(-86, 0, 5), knl=(84, 0, 0), knr=(84, 0, 0), waist=(6, 0, 0), shl=(-24, 5, 0), shr=(-24, -5, 0), ell=(-42, 0, -10), elr=(-42, 0, 10), wrl=(-14, 0, 180), wrr=(-14, 0, 180)), keyed=False); r.hand("l", -.1); r.hand("r", -.1)
H = Hand(r, "l"); bpy.context.view_layer.update(); g = V((0, 0, .0125)); up = V((0, 0, .07)); D_ = .0212 # a stone, held by its edge
lapw = V((-.30, Y - .10, TZ + .16))
kn = H.path([(0, P37 + V((-.20, -.05, .17))), (14, P37 + V((-.17, -.04, .15))), (32, P37 + g + up), (45, P37 + g), (50, P37 + g), (62, P37 + g + up), (80, lapw), (SWAP - 1, lapw)], [(0, D_), (46, D_), (50, .036), (62, .036), (78, .022), (SWAP - 1, .022)], elbow=.80, across=(.25, 1, 0))
carry(s37, kn, 0, 46, -g + V((0, 0, .0002))); s37.location = P37; s37.keyframe_insert("location", frame=47)
def put_(x, f): r.root.location.x = x; r.root.keyframe_insert("location", index=0, frame=f)
put_(AX, 0); put_(AX, SWAP - 1); put_(BX + AX + .03, SWAP); r.root.location.x = BX + AX + .03; bpy.context.view_layer.update()
for c in curves_of(r.root):
    for k in c.keyframe_points: k.interpolation = 'CONSTANT'
PG = Matrix.Translation((BX, Y - .035, TZ + .003)) @ Matrix.Rotation(rad(-3), 4, 'Z'); on = lambda x, y, z=0: PG @ V((x, y, .0112 + z)) # on the page; the paper is laid below
p(0, dict(waist=(6, 0, 0))); p(SWAP - 1, dict(waist=(6, 0, 0)))
H.q = [-40, 10, 0, -60, 0, 0, 180]
H.path([(SWAP, on(-.13, .070, .03)), (140, on(-.105, .082, .012)), (146, on(-.098, .098)), (153, on(-.090, .098)), (164, on(-.115, .080, .035)), (180, on(-.15, .0, .09)), (END, on(-.14, -.03, .11))], [(SWAP, 0), (END, 0)], "point", aim=(.62, .22, -.75), elbow=.80, firm=.6, lean=[(SWAP, 18), (150, 18), (180, 8), (END, 4)])
for f, h in ((0, (22, 0, -8)), (52, (24, 0, -10)), (70, (2, 0, -4)), (84, (-2, -5, 0)), (SWAP - 1, (-2, -3, 0)), (SWAP, (24, 0, -4)), (140, (26, 0, -6)), (156, (28, 0, 6)), (178, (28, 0, 4)), (196, (-6, 0, 52)), (END, (-12, 0, 54))): p(f, dict(head=h))
for f, k in ((0, .75), (54, .75), (57, 0), (60, .9), (SWAP, .75), (134, .75), (137, 0), (140, .85), (180, .85), (183, 0), (187, 1), (END, 1)): r.lids(k, k, f)
r.shine((0, 5), (END, 5)); print("FRAME robot", round(time.time() - T0), flush=True)

# --- the woman across the board ---------------------------------------------
w_, body, _ = person("old_asian_female", age=.72, man=0., race=(0, 0, 1), hair="bob02", brows="eyebrow005", wears=("female_elegantsuit01", "shoes03"), weight=.45, height=.5, seed=6); w_.rotation_euler.z = 0; sit(w_, 4); w_.rotation_euler.z = rad(-90); bpy.context.view_layer.update(); hip = w_.matrix_world @ w_.pose.bones["upperleg01.L"].head; w_.location = (.80 - hip.x, Y - (hip.y - .09) - 0, .55 - hip.z); bpy.context.view_layer.update()
mid = (w_.matrix_world @ w_.pose.bones["head"].head).y; w_.location.y += Y - mid; bpy.context.view_layer.update()
rest = w_.matrix_world @ w_.pose.bones["wrist.L"].head; hd0 = w_.matrix_world @ w_.pose.bones["head"].head; print("FRAME head", [round(v, 2) for v in hd0], "wrist L", [round(v, 2) for v in rest])
near = "L" if (w_.matrix_world @ w_.pose.bones["wrist.L"].head).y > (w_.matrix_world @ w_.pose.bones["wrist.R"].head).y else "R"; print("FRAME window hand", near); rest = w_.matrix_world @ w_.pose.bones["wrist." + near].head
tg = empty(rest); ik = w_.pose.bones["lowerarm02." + near].constraints.new('IK'); ik.target = tg; ik.chain_count = 4
for i in range(2, 6): [bend(w_, f'finger{i}-{j}.{near}', d) for j, d in ((1, 20), (2, 26), (3, 16))]
chin = hd0 + V((-.055, .05, -.185)); key(tg, "location", (0, rest), (54, rest))
def turns(rig, keys, bone="head"):
    pb = rig.pose.bones[bone]; bpy.context.view_layer.update(); m = pb.matrix_basis.copy()
    for f, x, z in keys: pb.matrix_basis = m.copy(); bend(rig, bone, x); bend(rig, bone, z, (0, 0, 1)); pb.keyframe_insert('rotation_quaternion' if pb.rotation_mode == 'QUATERNION' else 'rotation_euler', frame=f)
turns(w_, ((0, 24, 0), (50, 26, 6), (62, 14, 8), (76, 24, 10), (86, 20, 10), (100, 2, 4), (END, 2, 4))); turns(w_, ((0, 8, 0), (50, 9, 0), (66, -4, 0), (100, -3, 0), (END, -3, 0)), "spine03")
bpy.context.scene.frame_set(0); print("FRAME people", round(time.time() - T0), flush=True)

# --- eight people, one paper ------------------------------------------------
sheet = paint("sheet", (.80, .80, .78), 0, .05, .8); PX, PY = BX + .0, Y - .035; pg = empty((PX, PY, TZ + .003)); pg.rotation_euler.z = rad(-3); PW, PH = .235, .300; [box((PW, PH, .0007), sheet, (q * .0015, -q * .001, -q * .0008), (0, 0, q * .9), pg, 0) for q in range(3)]
SERIF = "/System/Library/Fonts/Supplemental/Times New Roman.ttf"; BOLD = "/System/Library/Fonts/Supplemental/Times New Roman Bold.ttf"; iz = .0006; mk = lambda w, z, x, y, f=SERIF, a='CENTER': text(w, ink, z, (x, y, iz), (0, 0, 0), pg, .0001, f, a)
xs_, words = (-.082, -.036, -.0135, .0235, .070), ("Attention", "Is", "All", "You", "Need"); [mk(w, .0215, x, .112, BOLD) for w, x in zip(words, (-.066, -.0165, .0115, .0425, .083))]; wx = (-.066, -.0165, .0115, .0425, .083)
names = ("Ashish Vaswani", "Noam Shazeer", "Niki Parmar", "Jakob Uszkoreit", "Llion Jones", "Aidan N. Gomez", "Łukasz Kaiser", "Illia Polosukhin"); [mk(n, .0076, (i % 4 - 1.5) * .056, .080 - (i // 4) * .016, BOLD) for i, n in enumerate(names)]
mk("Abstract", .009, 0, .042, BOLD); [box((PW * .74 * (1 if i % 8 != 7 else .6), .0013, .0002), ink, (-PW * .13 * (1 if i % 8 == 7 else 0) + 0, .030 - i * .0066, iz), parent=pg, bevel=0) for i in range(23)]
link = mat("link", (.05, .45, 1), glow=7, tint=(.04, .40, 1)); k_ = 0
for a in range(5):
    for b in range(a + 1, 5):
        d = abs(wx[a] - wx[b]); o = tube([(wx[a], .123, .001), (wx[a] * .8 + wx[b] * .2, .124 + d * .10, d * .62), (wx[a] * .2 + wx[b] * .8, .124 + d * .10, d * .62), (wx[b], .123, .001)], .00055 + .0004 * ((a * 3 + b) % 3 == 0), link, pg); f = 158 + k_ * 1.6; k_ += 1; key(o.data, "bevel_factor_end", (0, 0), (f, 0), (f + 7, 1)); o.visible_shadow = False
for x in wx: o = box((.030, .0016, .0004), link, (x, .099, iz), parent=pg, bevel=0); key(o, "scale", (0, (.001, 1, 1)), (152 + wx.index(x) * 1.5, (.001, 1, 1)), (158 + wx.index(x) * 1.5, (1, 1, 1)))
cup, lid, sleeve, coffee = mat("cup", (.80, .79, .76), .5), mat("lid", (.72, .72, .70), .3), mat("sleeve", (.36, .22, .11), .85), mat("coffee", (.025, .011, .005), .12); G4 = [mat(f"G{i}", c, .5) for i, c in enumerate(((.04, .20, .80),))]
spots = [(-.235, .225), (-.140, .262), (-.045, .235), (.050, .268), (.145, .232), (.238, .262), (.225, .130), (.232, .010)]
for i, (x, y) in enumerate(spots):
    h = empty((BX + x, Y + y, TZ)); h.rotation_euler.z = rad(R.uniform(-16, 16)); lathe([(0, .002), (.027, .002), (.028, 0), (.0375, .092), (.0385, .094), (.0365, .094), (.0345, .080), (0, .080)], cup, parent=h); lathe([(0, .083), (.0352, .083)], coffee, parent=h) if i % 3 == 0 else lathe([(0, .098), (.030, .098), (.033, .103), (.036, .103), (.0395, .096), (.0395, .091)], lid, parent=h); lathe([(.0308, .028), (.0352, .070)], sleeve, parent=h, caps=False); logo("google", G4[0], .024, (0, -.0352, .049), (96, 0, 0), h, .0006, 0)
box((.008, .14, .008), mat("pen", (.02, .05, .16), .25), (BX + .148, Y - .10, TZ + .005), (0, 0, -18), bevel=.003)

# --- and outside, the next thing --------------------------------------------
jet = empty((0, 0, 0), name="jet"); jw = mat("jetw", (.82, .84, .86), .3, coat=.4); jb = mat("jetb", (.03, .10, .42), .35); loft([(-19, .15, .15, 2), (-17, 1.1, 1.1, 2), (-10, 1.95, 1.95, 2), (12, 1.95, 1.95, 2), (18, 1.2, 1.5, 2), (20.5, .2, .4, 2)], jw, turn=(0, -90, 0), parent=jet, thick=0)
def wing(pts, z, t, m): me = bpy.data.meshes.new("wing"); n = len(pts); me.from_pydata([(x, y, z + e + q * t / 2) for q in (-1, 1) for x, y, e in pts], [], [tuple(range(n))[::-1], tuple(range(n, 2 * n))] + [(i, (i + 1) % n, (i + 1) % n + n, i + n) for i in range(n)]); give(me, m, "wing", jet, smooth=False)
for q in (-1, 1): wing([(5, 0, 0), (-3, 0, 0), (-7.5, q * 17, 1.4), (-5.2, q * 17, 1.4)], -.9, .35, jw); wing([(-14, 0, 0), (-18, 0, 0), (-20, q * 6.5, .5), (-18.4, q * 6.5, .5)], .8, .22, jw); loft([(-2.3, .7, .7, 2), (-1.8, 1.1, 1.1, 2), (1.6, 1.0, 1.0, 2), (2.6, .5, .5, 2)], jb, (1.2, q * 5.6, -2.0), (0, -90, 0), jet, thick=0)
me = bpy.data.meshes.new("fin"); me.from_pydata([(x, y, z) for y in (-.15, .15) for x, z in ((-13, 1.7), (-18.5, 1.7), (-20.8, 7.6), (-18.6, 7.6))], [], [(3, 2, 1, 0), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]); give(me, jb, "fin", jet, smooth=False)
jet.rotation_euler = (rad(-8), rad(-15), rad(14)); key(jet, "location", (0, (-60, 150, 20)), (178, (-40, 128, 6)), (END, (62, 150, 44)), ease='LINEAR')
for f, h in ((0, True), (170, False)): [(setattr(o, "hide_render", h), o.keyframe_insert("hide_render", frame=f)) for o in jet.children_recursive]
stones = [o for o in bpy.data.objects if o.name.startswith("stone") and o is not s37]; tops = [o for o in bpy.data.objects if o.name.startswith("box") and o.dimensions.x > .2 and o.dimensions.y > .2 and TZ - .05 < o.matrix_world.translation.z < TZ + .04 and abs(o.matrix_world.translation.y - Y) < .12 and o.dimensions.x < .6]
print("FRAME surfaces", [(o.name, [round(v, 3) for v in o.dimensions]) for o in tops]); check(H, stones + tops, range(0, END, 2))
to_chin(w_, body, near, tg, 54, 80, 150)
shoot("s2016", END, [(0, 0), (84, 45), (132, 64), (176, 92), (210, 111), (276, 156), (322, 184), (366, 215)])
