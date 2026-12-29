"""1997, the back of a New York cab in the rain. It has learned chess. Nothing but chess.
On the board: the last game of the May 1997 match, as it stood when the champion gave up. The robot plays c4."""
from pathlib import Path; import sys; sys.path.insert(0, str(Path(__file__).parent))
from world import *
from hands import *
from grip import *
T0 = time.time(); END = 204; s = fresh(); real("modern_buildings_night", 90, .10, 64); s.view_settings.exposure = .35; YB = .74; ZB = .665; XB = .035; K = .62
kx = lambda f, r: (XB - (.203 - .058 * r) * K, YB + (.203 - .058 * f) * K, ZB + .017 * K) # a square, as (file, rank) from 0
crane([(0, (.44, -.02, .98), (-.27, .85, .97), 27, (-.45, .85, 1.12)), (12, (.43, .02, .97), (-.25, .84, .95), 28, (-.35, .84, 1.05)), (40, (.30, .16, .95), (-.03, .78, .76), 40, (.0, .77, .72)), (50, (.28, .13, .97), (-.06, .80, .80), 39, (.0, .77, .74)), (84, (.04, -.22, 1.13), (-.40, .95, 1.17), 38, (-.50, .82, 1.14)), (124, (.08, -.58, 1.17), (.02, .95, .955), 24.5, (.2, .80, .95)), (164, (.06, -.54, 1.15), (.0, .95, .96), 25.5, (-.1, .80, .9)), (END, (-.08, -.30, 1.12), (-.34, .95, 1.14), 34, (-.50, .82, 1.14))], END, .007)

# --- the cab ----------------------------------------------------------------
hide = photo("brown_leather", .55, (.42, .36, .36), rough=-.08); trim = rubber("trim", (.020, .020, .022), .5); lining = paint("lining", (.20, .19, .17), 0, .6, .85); chrome = metal("chr", (.6, .6, .6), .14, .3); yellow = paint("cab", (.72, .34, .012), .15, .4, .3); pane = pane_("pane", shine=.05); W = .99
def pad(x, w, y, z, h, t, tilt, m=hide): loft([(-h / 2, w / 2 * .94, t * .35, 5), (-h / 2 + .03, w / 2, t * .5, 5), (h / 2 - .05, w / 2, t * .5, 5), (h / 2 - .012, w / 2 * .97, t * .4, 5), (h / 2, w / 2 * .88, t * .2, 5)], m, (x, y, z), (tilt, 0, 0), thick=0)
for x in (-.66, 0, .66): pad(x, .65, .80, .34, .66, .17, 86); pad(x, .65, 1.17, .66, .66, .16, -14)
for x in (-.33, .33): tube([(x, .50, .425), (x, .80, .43), (x, 1.04, .44), (x, 1.12, .60), (x, 1.17, .92)], .006, trim)
for x in (-.5, .5): pad(x, .80, -.20, .55, .62, .16, -10); pad(x, .28, -.17, .96, .16, .09, -10)
box((.40, .46, .20), hide, (0, .80, .53), bevel=.045); box((2.1, 2.6, .05), trim, (0, .5, .03), bevel=0); box((2 * W, .46, .03), lining, (0, 1.42, .955), bevel=.01); box((2.1, 2.6, .05), lining, (0, .5, 1.515), bevel=0)
for q in (-1, 1):
    x = q * W; box((.07, 2.6, .80), trim, (x, .4, .44), bevel=.02); pad_ = box((.04, .92, .26), hide, (x - q * .045, .48, .60), bevel=.018); box((.09, .46, .05), trim, (x - q * .07, .52, .70), bevel=.02); box((.05, .14, .022), chrome, (x - q * .05, .20, .72), bevel=.008)
    box((.05, 2.6, .035), yellow, (x + q * .012, .4, .855), bevel=.01); box((.03, 2.6, .025), trim, (x - q * .012, .4, .865), bevel=.008); box((.07, 2.6, .09), lining, (x, .4, 1.47), bevel=.02); box((.03, 2.6, .02), trim, (x - q * .01, .4, 1.42), bevel=.006)
    box((.07, .12, .64), lining, (x, 1.13, 1.16), (-14, 0, 0), bevel=.02); box((.06, .10, .64), lining, (x, -.12, 1.16), (4, 0, 0), bevel=.02); box((.20, .10, .60), lining, (q * .90, 1.62, 1.2), (0, q * 14, q * 20), bevel=.02); box((.003, 1.9, .60), pane, (x, .4, 1.15), bevel=0)
    tube([(x - q * .07, .42, 1.43), (x - q * .10, .50, 1.40), (x - q * .10, .62, 1.40), (x - q * .07, .70, 1.43)], .010, trim)
    lathe([(0, .02), (.028, .018), (.034, 0)], chrome, (x - q * .05, .92, .52), (0, -q * 90, 0))
box((1.9, .003, .62), pane, (0, 1.68, 1.2), (8, 0, 0), bevel=0); box((1.9, .04, .04), trim, (0, 1.66, .97), bevel=.01); [box((1.7, .001, .0016), trim, (0, 1.672, 1.0 + i * .045), (8, 0, 0), bevel=0) for i in range(9)]
# Rain on the glass: one mesh of small lenses for each window.
R = random.Random(4); water = glass("water", (.95, .98, 1))
def rain(n, spot, seed):
    Q = random.Random(seed); U, H = 10, 5; vs, fs = [], []
    for _ in range(n):
        r = .0016 + .0075 * Q.random() ** 3; p, turn = spot(Q); m = Matrix.Translation(p) @ turn @ Matrix.Diagonal((r, r * .45, r * Q.uniform(1, 1.7), 1)); b = len(vs)
        vs += [m @ V((0, 0, 1)), m @ V((0, 0, -1))] + [m @ V((math.sin(math.pi * k / H) * math.cos(math.tau * i / U), math.sin(math.pi * k / H) * math.sin(math.tau * i / U), math.cos(math.pi * k / H))) for k in range(1, H) for i in range(U)]
        g = lambda k, i: b + 2 + (k - 1) * U + i % U
        for i in range(U): fs += [(b, g(1, i), g(1, i + 1)), (b + 1, g(H - 1, i + 1), g(H - 1, i))] + [(g(k, i), g(k + 1, i), g(k + 1, i + 1), g(k, i + 1)) for k in range(1, H - 1)]
    me = bpy.data.meshes.new("rain"); me.from_pydata(vs, [], fs); me.polygons.foreach_set("use_smooth", [True] * len(fs)); o = bpy.data.objects.new("rain", me); bpy.context.collection.objects.link(o); me.materials.append(water); o.visible_shadow = False
turn = Matrix.Rotation(rad(90), 4, 'Z')
for q in (-1, 1): rain(1500, lambda Q: (V((q * (W + .003), Q.uniform(-.1, 1.1), Q.uniform(.87, 1.42))), turn), q + 5)
rain(1700, lambda Q: (lambda x, z: (V((x, 1.684 - (z - 1.2) * .14, z)), Matrix.Identity(4)))(Q.uniform(-.8, .8), Q.uniform(.98, 1.42)), 9)
for i in range(26): # and some of it runs
    q = R.choice((-1, 1)); y, z = R.uniform(0, 1.05), R.uniform(1.2, 1.42); o = ball(R.uniform(.003, .005), water, (q * (W + .004), y, z), squash=(.5, 1, 1.7)); o.visible_shadow = False; t = R.randint(-20, 150)
    for k in range(9): o.location = (q * (W + .004), y + k * .016 + R.uniform(-.004, .004), z - .33 * (k / 8) ** 1.6); o.keyframe_insert("location", frame=t + k * 8)

print('FRAME glass', round(time.time() - T0), flush=True)
# --- the city going by ------------------------------------------------------
TUN = 176; road = photo("asphalt_02", 3., (.12, .12, .14), wet=1.); box((60, 90, .1), road, (0, 10, -.45), bevel=0)
hues = [((1, .55, .20), 26), ((1, .70, .42), 22), ((.45, .70, 1), 20), ((1, .10, .05), 20), ((.10, .9, .55), 14), ((1, .60, .04), 26), ((.9, .25, .75), 14)]; M_ = [mat(f"city{i}", c, glow=g * .55, tint=c) for i, (c, g) in enumerate(hues)]
SP = .16; span = 44 # metres a frame; the street repeats
for i in range(230):
    q = R.choice((-1, 1)); far = R.random(); x = q * (3.2 + 9 * far); y0 = R.uniform(-14, 30); z = R.uniform(.1, 1.2) if R.random() < .3 else R.uniform(.6, 1.6 + 6 * far); m = R.choice(M_); wd = R.uniform(.03, .16); o = box((.03, wd, R.uniform(.03, .3) if R.random() < .7 else .6), m, (x, y0, z), bevel=0); sp = SP * (1 - .25 * far)
    f = 0; y = y0
    while f <= TUN + 12: # out of the back, in at the front
        o.location.y = y; o.keyframe_insert("location", frame=f, index=1); n = int((30 - y) / sp)
        if f + n >= TUN + 12: o.location.y = y + sp * (TUN + 40 - f); o.keyframe_insert("location", frame=TUN + 40, index=1); break
        f += n; o.location.y = 30; o.keyframe_insert("location", frame=f, index=1); f += 1; y = -14
    for c in curves_of(o):
        for k in c.keyframe_points: k.interpolation = 'LINEAR'
    o.hide_render = False; o.keyframe_insert("hide_render", frame=0); o.hide_render = True; o.keyframe_insert("hide_render", frame=TUN + int((y0 + 14) / 44 * 12))
hw = mat("head", (1, .93, .8), glow=70, tint=(1, .9, .74)); cars = empty((0, 0, 0)); [ball(.10, hw, (x + d, 12 + y, .25), cars) for x, y in ((-.4, 0), (3.6, 6)) for d in (-.65, .65)]; key(cars, "location", (0, (0, 0, 0)), (90, (.35, -2.4, 0)), (160, (-.1, -1.2, 0)), (END, (.2, 1, 0)))
def sweep(f0, n, x, z, power, colour): # a lamp passes over
    l = lamp('AREA', (x, -4, z), (0, .8, .8), power, colour, .5); c = l.constraints.new('TRACK_TO'); t = empty((0, .85, .85)); c.target = t; c.track_axis = 'TRACK_NEGATIVE_Z'; c.up_axis = 'UP_Y'; key(l, "location", (f0, (x, -5, z)), (f0 + n, (x, 6, z)), ease='LINEAR'); key(l.data, "energy", (f0 - 1, 0), (f0 + n * .25, power * .5), (f0 + n * .5, power), (f0 + n * .75, power * .4), (f0 + n, 0))
for i in range(6): sweep(-8 + i * 31, 40, -2.6 if i % 2 else 2.7, 2.7, 330, (1, .60, .28) if i % 3 else (.75, .85, 1))
tl = mat("tunnel", (1, .6, .25), glow=16, tint=(1, .55, .2))
for q in (-1, 1): # then a tunnel: tiles, and lamps in a row
    w_ = box((.1, 60, 5), paint("tiles", (.16, .15, .13), .1, .8, .4), (q * 3.4, -60, 1.6), bevel=0); key(w_, "location", (0, (q * 3.4, -90, 1.6)), (TUN - 14, (q * 3.4, -44, 1.6)), (TUN + 14, (q * 3.4, -14, 1.6)), (END, (q * 3.4, -2, 1.6)), ease='LINEAR')
    for i in range(9): b = box((.06, 1.1, .10), tl, (.0, -26 + i * 6.5, .55), parent=w_, bevel=.01); b.location.x = -q * .1
lamp('AREA', (0, .35, 1.47), (0, .85, .5), 7, (1, .74, .46), .30); lamp('AREA', (.1, -.45, 1.42), (0, .9, .95), 11, (.48, .62, 1), .7); lamp('AREA', (0, 1.50, 1.42), (0, .8, 1.0), 5, (.60, .74, 1), 1.2, tall=.2)

print('FRAME city', round(time.time() - T0), flush=True)
# --- the board --------------------------------------------------------------
with bpy.data.libraries.load(f"{HERE}/assets/chess_set/chess_set.blend") as (a, b): b.objects = a.objects
got = {o.name.split(".")[0]: o for o in b.objects}; bd = got["board"]; bpy.context.collection.objects.link(bd); bd.scale = (K,) * 3; bd.location = (XB, YB, ZB); bd.rotation_euler.z = rad(90) # a light square at each right hand
def put(n, sq):
    o = got["piece_" + n]; bpy.context.collection.objects.link(o); o.scale = (K,) * 3; o.location = kx("abcdefgh".index(sq[0]), int(sq[1]) - 1); o.rotation_euler.z = rad(90); return o
for n, sq in (("king_white", "g1"), ("queen_white", "d3"), ("rook_white_01", "a1"), ("bishop_white_01", "g3"), ("knight_white_01", "f3"), ("pawn_white_01", "b2"), ("pawn_white_02", "d4"), ("pawn_white_03", "f2"), ("pawn_white_04", "g2"), ("pawn_white_05", "h2"), ("rook_black_01", "a8"), ("rook_black_02", "h8"), ("bishop_black_01", "c6"), ("bishop_black_02", "e7"), ("knight_black_01", "d7"), ("knight_black_02", "d5"), ("pawn_black_01", "a7"), ("pawn_black_02", "b5"), ("pawn_black_03", "f5"), ("pawn_black_04", "g7"), ("pawn_black_05", "h6")): put(n, sq)
pawn = put("pawn_white_06", "c2"); king = put("king_black", "c8"); c2, c4, c8 = V(kx(2, 1)), V(kx(2, 3)), V(kx(2, 7)); up = V((0, 0, .055))
fall = king.rotation_euler.copy(); king.rotation_mode = 'XYZ'; low = c8 + V((.0, 0, .013))
for f, a, p in ((118, 0, c8), (122, 12, c8), (128, 84, low), (131, 78, low), (134, 86, low), (162, 86, low), (171, 0, c8 + up * .8), (177, 0, c8)): king.rotation_euler = (rad(a), 0, rad(170)); king.location = p; king.keyframe_insert("rotation_euler", frame=f); king.keyframe_insert("location", frame=f)

# --- the robot --------------------------------------------------------------
r = Android(at=(-.57, 1.0, -.31), yaw=4, age=.8, colour=(.40, .37, .30), second=(.06, .11, .22), eye=(1, .22, .025)); r.root.scale = (.86,) * 3; p = r.pose
p(0, dict(hpl=(-84, 0, -3), hpr=(-84, 0, 5), knl=(80, 0, 0), knr=(80, 0, 0), shl=(-24, 5, 0), ell=(-42, 0, -10), wrl=(-14, 0, 180)), keyed=False); r.hand("l", -.1); r.hand("r", .35)
H = Hand(r, "r"); bpy.context.view_layer.update(); grip = V((0, 0, .030)); rest_ = V((-.17, YB - .02, ZB + .15)); el = .72
KH = .046; KG = {}
for f in range(162, 179, 2): s.frame_set(f); KG[f] = matrix(king) @ V((0, 0, KH / K))
W1, W2 = .0135, .017 # how thick the pawn's neck is, and the king's
kn = H.path([(0, c2 + grip + up * 1.1), (12, c2 + grip), (16, c2 + grip), (27, c2 + grip + up), (38, c4 + grip + up), (48, c4 + grip), (52, c4 + grip), (60, c4 + grip + up * 1.2), (76, rest_), (134, rest_), (150, KG[162] + V((0, 0, .07))), (158, KG[162]), *sorted(KG.items()), (181, KG[178]), (187, c8 + V((0, 0, .12))), (202, rest_), (END, rest_)],
    [(0, .036), (10, .036), (14, W1), (49, W1), (53, .0185), (58, .0185), (66, .022), (140, .020), (150, .040), (158, .040), (161, W2), (177, W2), (181, .036), (200, .020)], elbow=el, across=(1, .08, 0))
carry(pawn, kn, 14, 49, -grip); [setattr(pawn, "location", c4), pawn.keyframe_insert("location", frame=50)]; pawn.location = c2; pawn.keyframe_insert("location", frame=0)
for f, h, w in ((0, (22, 0, 30), (6, 0, 4)), (44, (22, 0, 30), (6, 0, 4)), (62, (20, 0, 28), (5, 0, 3)), (76, (4, 0, 8), (2, 0, 0)), (100, (4, 0, 14), (2, 0, 0)), (114, (3, 6, 42), (3, 0, 4)), (134, (18, 0, 36), (5, 0, 5)), (176, (20, 0, 34), (7, 0, 6)), (196, (6, 0, 6), (3, 0, 0)), (END, (6, 0, 6), (3, 0, 0))): p(f, dict(head=h))
for f, k in ((0, .7), (66, .7), (70, 0), (73, .8), (128, .85), (131, 0), (134, .8), (186, .75), (189, 0), (192, .85), (END, .85)): r.lids(k, k, f)
r.shine((0, 3), (END, 3))

print('FRAME robot', round(time.time() - T0), flush=True)
# --- the man, and the morning paper -----------------------------------------
man, body, _ = person("middleage_caucasian_male", age=.62, hair="short04" if os.path.exists(f"{MH}/hair/short04") else "short02", wears=("male_elegantsuit01", "shoes04"), weight=.52, height=.5, seed=3, face=()); sit(man, 5); bpy.context.view_layer.update(); hip = man.matrix_world @ man.pose.bones["upperleg01.L"].head; man.location = (.56, 1.0 - hip.y, .53 - hip.z); man.rotation_euler.z = rad(-4)
bpy.context.view_layer.update(); rest = man.matrix_world @ man.pose.bones["wrist.R"].head; tg = empty(rest); pb = man.pose.bones["lowerarm02.R"]; ik = pb.constraints.new('IK'); ik.target = tg; ik.chain_count = 4
for i in range(2, 6): [bend(man, f'finger{i}-{j}.R', d) for j, d in ((1, 22), (2, 26), (3, 16))]
bpy.context.view_layer.update(); chin = man.matrix_world @ man.pose.bones["head"].head + V((-.09, -.17, -.21)); print("FRAME chin", [round(v, 2) for v in chin])
key(tg, "location", (0, rest), (100, rest), (114, c8 + V((.13, -.02, .085))), (118, c8 + V((.10, -.02, .085))), (123, c8 + V((.085, -.02, .08))), (134, c8 + V((.17, -.04, .08))), (140, c8 + V((.17, -.04, .08))))
hd = man.pose.bones["head"]; base = {}
def look(f, x, z): # degrees down, and to his own left
    hd.matrix_basis = base["m"].copy(); bend(man, "head", x); bend(man, "head", z, (0, 0, 1)); hd.keyframe_insert("rotation_euler" if hd.rotation_mode != 'QUATERNION' else "rotation_quaternion", frame=f)
bpy.context.view_layer.update(); base["m"] = hd.matrix_basis.copy()
for f, x, z in ((0, 26, -30), (50, 26, -30), (66, 24, -34), (84, 4, -52), (100, 6, -50), (110, 26, -28), (136, 30, -26), (148, 34, -20), (160, 12, -24), (172, 20, -36), (184, 8, -52), (END, 8, -52)): look(f, x, z)
sp = man.pose.bones['spine03']; m0 = sp.matrix_basis.copy()
for f, x in ((0, 6), (60, 7), (84, 2), (108, 9), (126, 9), (146, -5), (162, -4), (END, 1)): sp.matrix_basis = m0.copy(); bend(man, 'spine03', x); sp.keyframe_insert('rotation_quaternion' if sp.rotation_mode == 'QUATERNION' else 'rotation_euler', frame=f)
fa = lamp('AREA', (.12, -.05, 1.38), (.56, .85, 1.18), 9, (1, .76, .52), .22)
paper = photo("fabric_leather_01", .3, (.80, .77, .68), bump=.1) if False else paint("paper", (.62, .60, .54), 0, .35, .85); inkm = mat("ink97", (.02, .02, .022), .8); pg = empty((.50, .42, .715)); pg.rotation_euler = (rad(34), rad(2), rad(-5)); FT = "/System/Library/Fonts/Supplemental/Times New Roman Bold.ttf"
[box((.36, .25, .003), paper, (q * .002, q * .002, -q * .0035), (0, 0, q * .7), pg, .0008) for q in range(3)]; T = lambda w, z, y, x=0: text(w, inkm, z, (x, y, .0022), (0, 0, 0), pg, .0002, FT)
T("MONDAY, MAY 12, 1997", .013, .100); T("COMPUTER BEATS", .040, .052); T("CHESS CHAMPION", .040, .014); [box((.33, .0008, .0004), inkm, (0, y, .0021), parent=pg, bevel=0) for y in (.092, .117)]
[box((.074 - (.02 if (i % 7) == 6 else 0), .0022, .0003), inkm, (-.124 + c * .083, -.012 - i * .0062, .0020), parent=pg, bevel=0) for c in range(4) for i in range(16) if c != 1 or i > 11]; box((.076, .066, .0004), paint("pic", (.10, .10, .10), 0, .9, .8), (-.041, -.045, .0021), parent=pg, bevel=0)
print('FRAME built', round(time.time() - T0), flush=True); bg = s.world.node_tree.nodes["Background"]; key(bg.inputs[1], "default_value", (0, .10), (TUN - 4, .10), (TUN + 8, .012), (END, .006)) if False else None
for f, v in ((0, .10), (TUN - 4, .10), (TUN + 8, .012), (END, .005)): bg.inputs[1].default_value = v; bg.inputs[1].keyframe_insert("default_value", frame=f)
for l in [o for o in bpy.data.objects if o.type == 'LIGHT' and not (o.data.animation_data and o.data.animation_data.action)]: e = l.data.energy; key(l.data, "energy", (0, e), (TUN - 4, e), (TUN + 10, e * .35), (END, e * .15))
names_ = [o for o in bpy.data.objects if o.name.startswith("piece_") and o.users_collection] + [bd]
check(H, names_, range(0, 205, 2), ((pawn, 11, 53), (king, 156, 182)))
to_chin(man, body, "R", tg, 140, 158, END)
shoot("s1997", END, [(0, 0), (29, 11), (106, 53), (180, 96), (245, 142), (324, 203)])
