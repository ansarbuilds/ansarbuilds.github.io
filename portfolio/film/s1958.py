"""1958, a station at night. It is promised to walk, talk, see and write. It can't, and the train takes it away."""
from pathlib import Path; import sys; sys.path.insert(0, str(Path(__file__).parent))
from world import *
END = 300; GO = 205
s = fresh(); real("snowy_forest_path_01", 200, .012, 64); s.view_settings.exposure = .3
X = lambda f: 0 if f < GO else .5 * .0021 * (f - GO) ** 2      # how far the train has gone
# The train stays put; the world moves.
world = empty((0, 0, 0)); s_ = [(f, -X(f)) for f in range(GO, END + 1, 3)]; key(world, "location", (0, 0), *s_, ease='LINEAR', index=0)
cam = crane([(0, (.10, -2.12, 2.42), (.02, -.75, 2.47), 72, (.0, -1.0, 2.45)), (40, (.10, -2.30, 2.42), (.02, -.75, 2.50), 62, (0, -1.0, 2.46)), (96, (-2.2, -7.3, 2.45), (1.1, -.6, 3.04), 25, (0, -.9, 2.2)), (108, (-2.2, -7.0, 2.46), (1.1, -.6, 2.95), 26, (0, -.9, 2.2)), (129, (-.40, -3.55, 2.42), (.20, -.9, 2.33), 46, (.25, -1.05, 2.3)), (146, (-.36, -3.35, 2.40), (.20, -.9, 2.33), 47, (.25, -1.05, 2.3)), (168, (-.60, -3.3, 2.30), (.06, -.8, 2.33), 42, (0, -.95, 2.3)), (GO, (-.80, -3.6, 2.32), (.1, -.8, 2.27), 38, (0, -.95, 2.3)), (250, (-2.7, -3.3, 2.55), (1.5, -.7, 2.0), 34, (0, -.95, 2.2)), (END, (-3.4, -2.7, 2.75), (4.5, -.4, 2.0), 32, (.0, -.9, 2.2))], END)

# --- the platform -----------------------------------------------------------
pl = photo("brick_pavement_02", 2.2, (.62, .56, .52), wet=.9, snow=.30); P0 = 1.02
box((90, 9, 1.0), pl, (10, -6.65, P0 - .5), parent=world, bevel=.02); box((90, .42, .06), photo("snow_02", 2., (.8, .84, .92)), (10, -2.28, P0 + .015), parent=world, bevel=.02)
iron = metal("iron", (.09, .09, .095), .42, .7); green = paint("green", (.05, .10, .07), .5, .7, .4); lampglass = mat("gas", (1, .8, .5), glow=22, tint=(1, .60, .26))
for i, x in enumerate((-9, -4.2, 4.6, 9.6, 14.6, 19.6, 24.6)):
    y = -4.9; lathe([(.16, 0), (.16, .22), (.10, .30), (.07, .42), (.062, 2.6), (.085, 2.64), (.085, 2.7), (.05, 2.76), (.05, 3.35)], green, (x, y, P0), parent=world, sides=24)
    for q in (-1, 1): tube([(x, y, P0 + 2.7), (x, y + q * .30, P0 + 2.74), (x, y + q * .62, P0 + 3.05), (x, y + q * .7, P0 + 3.3)], .028, green, world)
    lathe([(.0, 0), (.09, .01), (.13, .12), (.10, .20), (0, .22)], lampglass, (x + .0, y + .9, P0 + 2.62), parent=world, sides=20); lathe([(.02, .32), (.10, .26), (.24, .18), (.25, .165), (0, .20)], green, (x, y + .9, P0 + 2.68), parent=world, sides=28); l = lamp('SPOT', (x, y + .9, P0 + 2.60), (x, y + .9, 0), 330, (1, .62, .30), .10, 130, .6); l.parent = world
box((44, 4.6, .10), photo("weathered_brown_planks", 2.4, (.35, .33, .30)), (9, -5.6, P0 + 3.42), (4, 0, 0), world, .02); [box((.10, 4.6, .16), green, (x, -5.6, P0 + 3.30), (4, 0, 0), world, .01) for x in range(-12, 31, 2)]
box((60, .3, 4.6), photo("worn_brick_wall", 2.4, (.5, .42, .38)), (8, -9.4, P0 + 2.0), parent=world, bevel=0)
for h, x, y, t, z in (("vintage_suitcase", 2.5, -3.1, 20, 1.1), ("wooden_crate_01", 3.3, -3.7, -14, 1.), ("wooden_barrels_01", -5.6, -3.9, 40, 1.)): prop(h, (x, y, P0), t, z, world)
track_y = .15; steel_ = metal("rail", (.30, .29, .28), .22, .5); sleeper = photo("weathered_brown_planks", 1.5, (.35, .32, .30), snow=.3)
for q in (-1, 1): box((140, .07, .14), steel_, (10, track_y + q * .72, .07), bevel=.015)
for i in range(120): box((.24, 2.5, .15), sleeper, (-26 + i * .62, track_y, -.07), parent=world, bevel=.02)
box((160, 60, .1), photo("snow_02", 3.5, (.62, .68, .80)), (10, 28.3, -.16), parent=world, bevel=0); box((160, 4, .1), photo("snow_02", 2.5, (.32, .33, .36)), (10, 0, -.17), parent=world, bevel=0)
R = random.Random(5); needles = mat("needles", (.010, .016, .014), .95)
for i in range(46):
    h = R.uniform(5, 10); w = h * .20; prof = [(.08, 0), (.08, h * .10)]
    for k in range(9): u = k / 9; prof += [(w * (1 - u) * R.uniform(.85, 1.1), h * (.10 + u * .9)), (w * (1 - u) * .45, h * (.10 + u * .9 + .085))]
    lathe(prof + [(0, h)], needles, (-26 + i * 1.9 + R.uniform(-1, 1), R.uniform(7, 22), -.2), parent=world, sides=9)
lamp('AREA', (4, 26, 14), (2, 0, 2), 5200, (.32, .48, .95), 12)

# --- the baggage car --------------------------------------------------------
F = 1.20; red = photo("weathered_brown_planks", 1.7, (.62, .17, .09), bump=1.4, up=True); inside = photo("old_wooden_floor_01", 1.8, (.75, .62, .5)); H = 2.45; y0, y1 = -1.30, 1.60; D = 1.42
for a, b in ((-6.4, -D), (D, 6.4)):
    n = round((b - a) / .145)
    for i in range(n): w = (b - a) / n; box((w - .007, .05, H + .16), red, (a + (i + .5) * w, y0, F + H / 2 - .05), (0, 0, R.uniform(-.5, .5)), bevel=.004)
    for x in (a + .06, b - .06): box((.10, .10, H + .2), iron, (x, y0 - .02, F + H / 2), bevel=.012); [bolt((x + q, y0 - .073, F + .1 + z * .33), (90, 0, 0), None, iron, .013) for q in (-.027, .027) for z in range(8)]
box((12.8, .05, H), inside, (0, y1, F + H / 2), bevel=0); box((12.8, 2.95, .12), inside, (0, .15, F - .06), bevel=.01); box((12.8, 3.1, .10), red, (0, .15, F + H + .10), bevel=.02); box((12.8, 3.2, .04), photo("snow_02", 2., (.8, .85, .95)), (0, .15, F + H + .17), bevel=.02)
for x in (-6.4, 6.4): box((.06, 2.9, H), inside, (x, .15, F + H / 2), bevel=0)
for x in range(-6, 7): box((.09, .09, H), inside, (x, y1 - .06, F + H / 2), bevel=.01)
box((12.8, .10, .26), iron, (0, y0 - .02, F - .16), bevel=.012); box((6.6, .05, .09), iron, (1.4, y0 - .07, F + H + .02), bevel=.01); box((2 * D, .12, .02), steel_, (0, y0 + .02, F + .008), bevel=.004)
dr = [box((2.7 / 18 - .006, .045, H - .05), red, (D + .12 + (i + .5) * .15, y0 - .085, F + H / 2 - .02), bevel=.004) for i in range(18)]; [box((2.7, .02, .10), iron, (D + 1.47, y0 - .115, z), bevel=.006) for z in (F + .3, F + H - .35)]
text("UNITED STATES RAILWAY EXPRESS", mat("lettering", (.62, .56, .40), .6), .20, (-3.9, y0 - .032, F + H - .42), deep=.001, font="/System/Library/Fonts/Supplemental/Rockwell.ttc")
def truck(x):
    for w in (-.85, .85):
        ax = empty((x + w, track_y, .46)); ax.name = "axle"; [(lathe([(.30, -.02), (.30, .02), (.42, .035), (.46, .05), (.46, -.05), (.42, -.035)], iron, (0, q * .72, 0), (90, 0, 0), ax, 40), lathe([(.485, -.02), (.485, .0), (.46, .0)], steel_, (0, q * .66, 0), (90, 0, 0), ax, 40)) for q in (-1, 1)]; lathe([(.07, -.85), (.07, .85)], iron, turn=(90, 0, 0), parent=ax); axles.append((ax, .46))
    [box((2.3, .10, .22), iron, (x, track_y + q * .95, .50), bevel=.03) for q in (-1, 1)]
axles = []; truck(-4.6); truck(4.6)
lan = prop("Lantern_01", (-.98, -.55, F + H - .78), 30, 1.5); lathe([(.006, 0), (.006, .4)], iron, (-.98, -.55, F + H - .40)); l1 = lamp('POINT', (-.98, -.62, F + H - .62), power=75, colour=(1, .56, .22), size=.06)
prop("wooden_crate_02", (1.7, .8, F), 12, 1.); prop("wooden_crate_01", (-2.2, .7, F), -20, 1.); prop("vintage_suitcase", (1.18, -.1, F), -35, 1.)
seat_ = box((.78, .56, .46), photo("weathered_brown_planks", .9, (.85, .68, .50)), (0, -.62, F + .23), (0, 0, 4), bevel=.012); [box((.80, .58, .07), photo("weathered_brown_planks", .9, (.6, .46, .34)), (0, -.62, F + z), (0, 0, 4), bevel=.008) for z in (.05, .42)]

# --- the sign ---------------------------------------------------------------
board = box((2.62, .05, .62), paint("board", (.60, .54, .40), .4, .5, .5), (0, y0 - .06, F + H + .52), bevel=.01); ink = mat("ink", (.05, .015, .01), .6); FT = "/System/Library/Fonts/Supplemental/Rockwell.ttc"
text("U.S. NAVY PRESENTS", ink, .13, (0, y0 - .087, F + H + .70), deep=.001, font=FT); text("IT WILL  WALK  TALK  SEE  WRITE", ink, .165, (0, y0 - .087, F + H + .42), deep=.001, font=FT); [lamp('SPOT', (q, y0 - .9, F + H + 1.1), (q * .5, y0, F + H + .5), 45, (1, .74, .44), .04, 80) for q in (-.8, .8)]

# --- the engine, a long way up the train -------------------------------------
black = paint("black", (.016, .017, .019), .35, .6, .36); g = empty((14.6, track_y, 0)); O = dict(parent=g)
box((6.4, 2.9, 1.9), black, (-6, 0, 2.0), bevel=.05, **O); [bolt((-9.1 + i * .16, -1.452, z), (90, 0, 0), g, iron, .016) for i in range(39) for z in (1.14, 2.02, 2.84)]; [box((.05, .03, 1.9), iron, (x, -1.455, 2.0), bevel=.008, **O) for x in (-9.1, -7.5, -5.9, -4.3, -2.9)]; text('1958', mat('lettering2', (.55, .46, .26), .5), .62, (-6.7, -1.46, 2.42), deep=.002, font='/System/Library/Fonts/Supplemental/Rockwell.ttc', parent=g); box((6.6, 3.0, .16), iron, (-6, 0, .98), bevel=.02, **O)
lathe([(0, 0), (.86, 0), (.9, .05), (.9, 5.4), (.82, 5.5), (.82, 6.6), (.78, 6.68), (.4, 6.74), (0, 6.76)], black, (0, 0, 2.55), (0, 90, 0), g, 72); [lathe([(.915, -.03), (.925, 0), (.915, .03)], metal("brass", (.55, .34, .10), .2, .4), (x, 0, 2.55), (0, 90, 0), g, 72) for x in (.4, 1.5, 2.7, 3.9, 5.1)]
lathe([(.26, 0), (.24, .1), (.22, .62), (.31, .74), (.31, .80), (.24, .80)], black, (6.1, 0, 3.32), parent=g); lathe([(.36, 0), (.33, .3), (.2, .46), (0, .5)], black, (3.2, 0, 3.38), parent=g); lathe([(.30, 0), (.28, .26), (.16, .40), (0, .43)], metal("brass2", (.55, .34, .10), .2, .4), (1.6, 0, 3.38), parent=g)
box((1.9, 2.8, 2.0), black, (-1.1, 0, 3.0), bevel=.05, **O); box((2.3, 3.1, .10), black, (-1.1, 0, 4.05), bevel=.04, **O); box((8.6, 2.7, .09), iron, (2.9, 0, 1.72), bevel=.01, **O); [box((.6, .02, .55), mat("cabglow", (1, .5, .2), glow=6, tint=(1, .45, .15)), (-1.3 + q, -1.405, 3.35), bevel=.01, **O) for q in (0,)]
for x in (.6, 2.3, 4.0):
    ax = empty((x, 0, .82), g); axles.append((ax, .82)); [lathe([(.80, -.06), (.82, .06), (.74, .06), (.72, .0), (.74, -.06)], iron, (0, q * .74, 0), (90, 0, 0), ax, 56) for q in (-1, 1)]; [box((.05, .05, 1.5), iron, (0, q * .74, 0), (0, a * 22.5, 0), ax, .01) for q in (-1, 1) for a in range(8)]; lathe([(.14, -.86), (.14, .86)], iron, turn=(90, 0, 0), parent=ax); box((.3, .1, .2), steel_, (.18, -.86, 0), parent=ax, bevel=.02)
rod = box((3.8, .06, .13), steel_, (2.3, -.93, .82), bevel=.02, **O)
box((1.3, .55, .62), black, (5.9, -1.12, 1.02), bevel=.06, **O); lathe([(.05, 0), (.05, 1.5)], steel_, (4.0, -1.12, 1.0), (0, 90, 0), g)
hl = lamp('SPOT', (22.6, track_y, 3.5), (60, track_y, 1), 6000, (1, .82, .55), .1, 30); box((.5, .45, .45), black, (7.0, 0, 3.4), bevel=.05, **O)
for ax, r in axles: key(ax, "rotation_euler", *[(f, X(f) / r) for f in range(GO, END + 1, 2)], ease='LINEAR', index=1)
for f in range(GO, END + 1, 2): a = X(f) / .82; rod.location = (2.3 + .3 * math.cos(a), -.93, .82 - .3 * math.sin(a)); rod.keyframe_insert("location", frame=f)

for x, y, z, to, pw, c, sz in ((13.5, -4.6, 4.1, (15, 0, 2.4), 130, (1, .66, .36), 1.6), (19.5, -4.6, 4.1, (20, 0, 2.6), 480, (1, .66, .36), 1.6), (17, 7.5, 6.5, (17, 0, 3), 1500, (.42, .60, 1), 3.), (24.5, 4.5, 3.2, (18, -1, 2.5), 900, (.55, .70, 1), 1.5)): lamp('AREA', (x, y, z), to, pw, c, sz)
# --- the robot --------------------------------------------------------------
r = Android(at=(0, -.70, F - .33), yaw=0, age=1., colour=(.36, .315, .22), second=(.24, .05, .015)); r.root.scale = (.92,) * 3; r.back.hide_render = True
SIT = dict(hpl=(-86, 0, -6), hpr=(-86, 0, 6), knl=(80, 0, 0), knr=(80, 0, 0)); REST = dict(shl=(-20, 7, 0), shr=(-20, -7, 0), ell=(-46, 0, -10), elr=(-46, 0, 10), wrl=(-12, 0, 180), wrr=(-12, 0, 180)); r.pose(0, SIT, keyed=False); p = r.pose
for f, d in ((0, dict(head=(20, 0, 0), waist=(9, 0, 0), **REST)), (30, dict(head=(20, 0, 0), waist=(9, 0, 0))), (46, dict(head=(-3, 0, 0), waist=(1, 0, 0))), (60, dict(head=(-2, 0, -20))), (72, dict(head=(-2, 0, -20))), (84, dict(head=(-3, 0, 16))), (94, dict(head=(-3, 0, 14), **REST)), (112, dict(head=(-6, 6, 4), shr=(-30, -26, 0), elr=(-84, 0, 0), wrr=(-14, 0, 180))), (120, dict(shr=(-33, -30, 0), elr=(-98, 6, 0), wrr=(-18, 0, 168))), (124, dict(elr=(-91, 2, 0))), (128, dict(elr=(-99, 6, 0))), (131, dict(elr=(-92, 2, 0), head=(-4, 12, 8))), (134, dict(elr=(-100, 5, 0), head=(-2, 8, 12))), (138, dict(shr=(-33, -30, 0), elr=(-96, 4, 0), head=(4, 14, 10))), (147, dict(shr=(-10, -10, 0), elr=(-22, 0, 0), wrr=(0, 0, 180), waist=(6, 3, 0), head=(16, 9, 4))), (156, dict(shr=(-14, -11, 0), elr=(-30, 0, 0), waist=(9, 3, 0), head=(23, 8, 2))), (180, dict(head=(24, 7, 0), waist=(10, 3, 0))), (GO - 3, dict(head=(24, 7, 0))), (GO + 4, dict(head=(20, 5, 0), waist=(7, 1, 0))), (GO + 14, dict(head=(25, 7, 0), waist=(11, 3, 0))), (250, dict(head=(8, 2, -26), waist=(9, 2, -4))), (END, dict(head=(12, 2, -34), waist=(10, 2, -5)))): p(f, d)
for f, k in ((0, 0), (32, 0), (42, .55), (45, .15), (54, .85), (100, .85), (103, 0), (106, .85), (138, .9), (156, .35), (200, .35), (GO + 20, .25), (250, .5), (END, .45)): r.lids(k, k, f)
r.shine((0, 0), (22, 0), (24, 1.2), (26, .1), (30, .2), (33, 2.4), (100, 3), (134, 3), (136, .2), (138, 3.4), (141, .3), (144, 2.2), (147, .4), (156, .8), (END, .7)); [r.hand(q, -.1, 0) for q in "lr"]; r.hand("r", .15, 116); r.hand("r", .5, 150)
hot = mat("spark", (1, .7, .3), glow=60, tint=(1, .55, .18)); Q = random.Random(8); bpy.context.scene.frame_set(136); bpy.context.view_layer.update(); elbow = r.J['elr'].matrix_world.translation.copy() + V((.05, -.03, 0)); print('FRAME elbow', elbow, 'was', V((.44, -1.02, F + 1.02))); bpy.context.scene.frame_set(0)
for i in range(46):
    o = ball(Q.uniform(.0025, .006), hot, elbow); b0 = Q.choice((134, 135, 138, 141)); v = V((Q.uniform(-1.2, 1.6), Q.uniform(-1.8, .4), Q.uniform(-.2, 2.4)))
    for k in range(0, 26, 2): t = k / 24; o.location = elbow + v * t + V((0, 0, -4.9 * t * t)); o.keyframe_insert("location", frame=b0 + k)
    for f, h in ((0, True), (b0, False), (b0 + Q.randint(8, 24), True)): o.hide_render = h; o.keyframe_insert("hide_render", frame=f)
sl = lamp('POINT', tuple(elbow + V((.05, -.1, .05))), power=0, colour=(1, .6, .25), size=.03); key(sl.data, "energy", (0, 0), (133, 0), (134, 60), (136, 6), (138, 45), (142, 0))

# --- the men ----------------------------------------------------------------
SUIT = ("male_elegantsuit01", "shoes04"); WHO = [ # x, y, yaw, skin, age, race, hat, hair
    (-1.55, -3.55, 200, "middleage_caucasian_male", .70, (0, 1, 0), "fedora01", None), (.95, -3.35, 163, "old_caucasian_male", .86, (0, 1, 0), "fedora_cocked", None), (1.95, -2.75, 138, "middleage_african_male", .66, (1, 0, 0), "fedora01", None), (-2.6, -2.75, 224, "young_caucasian_male", .52, (0, 1, 0), None, "short02"), (-3.5, -4.0, 208, "old_asian_male", .80, (0, 0, 1), "fedora01", None)]
for i, (x, y, yaw, skin, age, race, hat, hair) in enumerate(WHO):
    rig, b, _ = person(skin, (0, 0, 0), 0, age=age, race=race, hair=hair, wears=SUIT + ((hat,) if hat else ()), weight=(.55, .62, .5, .45, .52)[i], height=(.55, .5, .58, .5, .42)[i], seed=i); arms(rig, 46, 8 + 5 * i, 0, 4); rig.location = (x, y, P0); rig.parent = world; rig.rotation_euler = (0, 0, rad(yaw)); bpy.context.view_layer.update()
    for q, f in enumerate((0, 60, 110, 150, 166 + i * 5, 190 + i * 5, END)): # they lose interest, one by one
        away = q >= 5; rig.rotation_euler.z = rad(yaw + (0, 3, -3, 0, 0)[q] if q < 5 else yaw + (150 if x > 0 else -150) * (.55 if i in (1,) else 1)); rig.keyframe_insert("rotation_euler", frame=f)
    hd = rig.pose.bones["head"]; hd.rotation_mode = 'XYZ'
    for f, v in ((0, (0, 0, 0)), (70 + i * 7, (0, .10 * (-1) ** i, 0)), (118 + i * 2, (-.05, 0, 0)), (150 + i * 3, (.12, 0, 0)), (156 + i * 3, (.12, .16, 0)), (162 + i * 3, (.12, -.16, 0)), (170 + i * 3, (.18, 0, 0))): base = V(hd.rotation_euler) if f == 0 else base; hd.rotation_euler = base + V(v); hd.keyframe_insert("rotation_euler", frame=f)
    if i != 1: # and go
        for k in range(0, 12): t = k / 11; rig.location = (x + (1 if x > 0 else -1) * 1.9 * t, y - 1.5 * t, P0 + .012 * abs(math.sin(k * 1.57))); rig.keyframe_insert("location", frame=186 + i * 5 + k * 9)
        for sd, ph in ((".L", 0), (".R", math.pi)):
            for bn, amp, off in (("upperleg01", .40, 0), ("lowerleg01", .42, 1.2)):
                pb = rig.pose.bones[bn + sd]; pb.rotation_mode = 'XYZ'; e0 = V(pb.rotation_euler); pb.keyframe_insert("rotation_euler", frame=182 + i * 5)
                for k in range(0, 40): a = k * .52 + ph; pb.rotation_euler = e0 + V(((math.sin(a) * -amp) if bn[0] == "u" else max(0, math.sin(a - off)) * amp * 1.6, 0, 0)); pb.keyframe_insert("rotation_euler", frame=186 + i * 5 + k * 3)
fl = lamp('POINT', (-1.9, -4.4, 2.9), power=0, colour=(.85, .92, 1), size=.08); key(fl.data, "energy", (0, 0), (87, 0), (88, 900), (90, 260), (95, 0)); fl.parent = world
lamp('SPOT', (-1.5, -3.6, 4.25), (0, -.8, 2.1), 420, (1, .78, .52), .20, 40, .7); _q = lamp('AREA', (.4, -2.5, 4.3), (-.6, -3.7, 1.6), 260, (1, .74, .48), 1.4, tall=4.); _q.parent = world; _q = lamp('AREA', (-4.8, -6.6, 3.9), (-1, -3.2, 1.9), 210, (.42, .58, 1), 1.6); _q.parent = world; lamp('AREA', (1.7, .9, F + 2.2), (0, -.7, 2.2), 26, (.45, .62, 1), .7)

# --- the air ----------------------------------------------------------------
st = puff(); R = random.Random(9)
for f in range(-50, END, 7): steam((8.4 + R.uniform(-.5, 5), -1.6, .5), f, 90, st, (.4, 2.6), (-.45 if f < GO else -1.9, -.35, .55), .42, None, .6, f)
for f in range(-60, END, 9): steam((21.6, track_y, 4.2), f, 120, st, (.4, 3.6), (-.9 if f < GO else -3.4, -.1, 1.7), .62, None, .7, f + 7)
for f in range(-60, END, 12): steam((R.uniform(-3, 3), -1.75, .55), f, 100, st, (.3, 1.5), (-.25, -.25, .42), .22, None, .5, f + 3)
for f in range(GO - 2, GO + 40, 4): steam((R.uniform(-1, 5), -1.8, .7), f, 80, st, (.4, 2.4), (-1.5, -.5, .7), .5, None, .6, f + 4)
snowfall(700, (-7, -6.5, .8), (15, 6, 9), frames=END, fall=(-.35, .1, -1.0)); shoot("s1958", END, [(0, 0), (91, 50), (197, 112), (295, 148), (341, 180), (370, 205), (456, 299)])
