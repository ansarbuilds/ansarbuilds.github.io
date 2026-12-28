"""What the places in the film are furnished with: signs, screens, people, the app icons."""
from kit import *
from robot import Robot

WARM, COOL, BLUE, GREEN = (1, .70, .42), (.42, .60, 1), (.12, .32, 1), (.35, 1, .05)
FONT = "/System/Library/Fonts/Supplemental/Arial Black.ttf"; TYPE = "/System/Library/Fonts/Supplemental/Courier New Bold.ttf"
wood = lambda: mat("wood", (.16, .075, .032), .42, wear=0, dirt=.8, scale=2.2, bump=.1, coat=.15)
def glow(name, c, p):
    m = mat(name, (0, 0, 0), .5, glow=p, tint=c); m.node_tree.nodes["Principled BSDF"].inputs["Specular IOR Level"].default_value = 0; return m
neon = lambda name, c: mat(name, tuple(v * .5 for v in c), .4, glow=1.5, tint=c)

def dull(l, k=0): l.data.specular_factor = k; return l # lights without leaving its shape in the floor
def floor(m, size=60, z=0): return box((size, size, .2), m, (0, 0, z - .1), bevel=0)
def desk_lamp(at, to, power=60, parent=None):
    M = mat("lampm", (.05, .12, .09), .3, dirt=.4, coat=.4); S = mat("steel", (.52, .50, .47), .27, 1.0, dirt=.6); x, y, z = at; lathe([(.0, .03), (.085, .025), (.095, 0), (0, 0)], M, at)
    tube([(x, y, z + .02), (x + .02, y + .02, z + .2), (x - .06, y + .02, z + .42), (x - .02, y - .05, z + .56)], .009, S); head = lathe([(.03, .09), (.045, .07), (.10, 0), (.115, -.035), (.108, -.035), (.04, .06), (0, .06)], M, (x - .02, y - .06, z + .56)); d = (V(to) - head.location).normalized(); head.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()
    ball(.032, glow("bulb", WARM, 60), head.location + d * .0); return lamp('SPOT', head.location + d * .05, to, power, WARM, .04, 115, .7)
def shaft(at, to, r, colour, power=.5):
    """A cone of light in dusty air."""
    d = V(at) - V(to); m = bpy.data.materials.new("shaft"); m.use_nodes = True; m.surface_render_method = 'BLENDED'; t = m.node_tree; t.nodes.clear(); add = lambda k: t.nodes.new("ShaderNode" + k); e, tr, mx, o, co, g, lw = add("Emission"), add("BsdfTransparent"), add("AddShader"), add("OutputMaterial"), add("TexCoord"), add("SeparateXYZ"), add("LayerWeight")
    e.inputs[0].default_value = (*colour, 1); mu, pw, m2 = add("Math"), add("Math"), add("Math"); mu.operation = m2.operation = 'MULTIPLY'; pw.operation = 'POWER'; t.links.new(co.outputs["Generated"], g.inputs[0]); t.links.new(g.outputs[2], pw.inputs[0]); pw.inputs[1].default_value = 2.2; inv = add("Math"); inv.operation = 'SUBTRACT'; inv.inputs[0].default_value = 1; lw.inputs[0].default_value = .35; t.links.new(lw.outputs["Facing"], inv.inputs[1]); p2 = add("Math"); p2.operation = 'POWER'; t.links.new(inv.outputs[0], p2.inputs[0]); p2.inputs[1].default_value = 1.6
    t.links.new(pw.outputs[0], mu.inputs[0]); t.links.new(p2.outputs[0], mu.inputs[1]); t.links.new(mu.outputs[0], m2.inputs[0]); m2.inputs[1].default_value = power; t.links.new(m2.outputs[0], e.inputs[1]); t.links.new(e.outputs[0], mx.inputs[0]); t.links.new(tr.outputs[0], mx.inputs[1]); t.links.new(mx.outputs[0], o.inputs[0])
    n = 48; pts = [(r * math.cos(i / n * math.tau), r * math.sin(i / n * math.tau), 0) for i in range(n)] + [(.06 * r * math.cos(i / n * math.tau), .06 * r * math.sin(i / n * math.tau), d.length) for i in range(n)]; me = bpy.data.meshes.new("shaft"); me.from_pydata(pts, [], [(i, (i + 1) % n, (i + 1) % n + n, i + n) for i in range(n)]); ob = give(me, m, "shaft", at=to); ob.rotation_euler = d.to_track_quat('Z', 'Y').to_euler(); ob.visible_shadow = False; return ob, m2.inputs[1]
def picture(name, path, power=0.0):
    m = bpy.data.materials.new(name); m.use_nodes = True; t = m.node_tree; b = t.nodes["Principled BSDF"]; i = t.nodes.new("ShaderNodeTexImage"); i.image = bpy.data.images.load(path); t.links.new(i.outputs[0], b.inputs["Base Color"]); b.inputs["Roughness"].default_value = .22; b.inputs["Coat Weight"].default_value = .5
    if power: t.links.new(i.outputs[0], b.inputs["Emission Color"]); b.inputs["Emission Strength"].default_value = power
    return m
def smoke(at, n, seed, f0, colour=(.5, .5, .5), spread=2.0, size=.02):
    R = random.Random(seed); m = mat("grit", colour, .9)
    me = bpy.data.meshes.new("grit"); bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=1, radius=1); bm.to_mesh(me); bm.free(); me.materials.append(m)
    for _ in range(n):
        ob = bpy.data.objects.new("grit", me); bpy.context.collection.objects.link(ob); a, s = R.uniform(0, math.tau), size * R.uniform(.3, 1.3); v = V((math.cos(a), math.sin(a), R.uniform(.2, 1.3))) * spread * R.uniform(.3, 1); ob.scale = (0, 0, 0); ob.keyframe_insert("scale", frame=max(0, f0 - 1)); ob.scale = (s, s, s); ob.keyframe_insert("scale", frame=f0)
        for k in range(0, 30, 3): t = k / FPS; p = V(at) + v * (1 - math.exp(-t * 2.2)) / 1.4 + V((0, 0, -2.6 * t * t)); p.z = max(p.z, .01); ob.location = p; ob.keyframe_insert("location", frame=f0 + k)

LETTERS = ("WALK", "TALK", "SEE", "WRITE")
def sign(word, at, size, on, turn=(90, 0, 0), dead=False):
    """Fairground letters, edged with bulbs."""
    hold = empty(at); hold.rotation_euler = [rad(v) for v in turn]; red = mat("signred", (.45, .035, .02), .35, wear=.5 if dead else .15, dirt=.5, coat=.2); face = bpy.data.materials.new("face"); face.use_nodes = True; b = face.node_tree.nodes["Principled BSDF"]; b.inputs["Base Color"].default_value = (.7, .55, .32, 1); b.inputs["Emission Color"].default_value = (1, .60, .22, 1); e = b.inputs["Emission Strength"]; e.default_value = 0
    text(word, red, size, (0, 0, 0), (0, 0, 0), hold, size * .14, FONT, bevel=size * .02); text(word, face, size, (0, 0, size * .165), (0, 0, 0), hold, .0, FONT)
    for f, v in on: e.default_value = v; e.keyframe_insert("default_value", frame=f)
    return hold

KING = [(0, 0), (.44, 0), (.46, .10), (.42, .16), (.38, .18), (.40, .22), (.38, .28), (.29, .34), (.24, .42), (.19, .60), (.155, .85), (.15, 1.05), (.17, 1.22), (.27, 1.26), (.28, 1.30), (.27, 1.34), (.18, 1.36), (.19, 1.42), (.24, 1.58), (.29, 1.72), (.27, 1.76), (.12, 1.82), (.10, 1.84), (0, 1.86)]
def piece(kind, m, at, k=1.0, parent=None):
    p = [(r * k, z * k) for r, z in KING]
    if kind == "pawn": p = [(r * k * .8, z * k * .62) for r, z in KING[:13]] + [(r * k, z * k) for r, z in ((.2, .80), (.13, .84), (.19, .93), (.215, 1.02), (.19, 1.11), (.11, 1.19), (0, 1.21))]
    if kind == "rook": p = [(r * k * .95, z * k * .8) for r, z in KING[:13]] + [(r * k, z * k) for r, z in ((.27, 1.02), (.29, 1.06), (.29, 1.30), (.21, 1.30), (.21, 1.20), (0, 1.20))]
    o = lathe(p, m, at, parent=parent, sides=72)
    if kind == "king": box((.07 * k, .07 * k, .30 * k), m, (0, 0, 1.98 * k), parent=o, bevel=.012 * k); box((.22 * k, .07 * k, .07 * k), m, (0, 0, 2.02 * k), parent=o, bevel=.012 * k)
    return o

def card(at, parent=None):
    """A graphics card: two fans under a shroud."""
    h = empty(at, parent, "card"); D = mat("shroud", (.018, .019, .021), .38, .3, dirt=.2); box((.46, .06, .19), D, parent=h, bevel=.012); box((.48, .012, .20), mat("pcb", (.01, .05, .02), .4), (0, .038, 0), parent=h, bevel=.002); fans = []
    for x in (-.115, .115):
        lathe([(.086, 0), (.086, .012), (.080, .012), (.080, 0)], mat("steel", (.52, .50, .47), .27, 1.0, dirt=.6), (x, -.030, 0), (90, 0, 0), h); lathe([(0, 0), (.080, 0)], mat("pit", (.006, .006, .008), .3, .5), (x, -.0305, 0), (90, 0, 0), h); f = empty((x, -.036, 0), h, "fan"); f.rotation_euler.x = rad(90); fans.append(f); lathe([(.024, -.002), (.022, .006), (0, .007)], D, parent=f)
        for i in range(9): a = i / 9 * math.tau; b = box((.054, .024, .002), mat("blade", (.05, .052, .056), .3, .2), (.049 * math.cos(a), .049 * math.sin(a), 0), parent=f, bevel=0); b.rotation_euler = (rad(28), 0, a)
        key(f, "rotation_euler", (0, (rad(90), 0, 0)), (108, (rad(90), 0, 60 if x < 0 else -60)), ease='LINEAR')
    for z in (-.088, .088): box((.44, .006, .008), glow("nvg", (.24, 1, .01), 2.6), (0, -.030, z), parent=h, bevel=.001)
    logo("nvidia", neon("nvl", (.22, .75, .01)), .052, (0, -.034, 0), parent=h, deep=.004, bevel=.0004); return h
lerp = lambda a, b, t: a + (b - a) * t
smooth = lambda a, b, v: (lambda t: t * t * (3 - 2 * t))(min(1, max(0, (v - a) / (b - a))))

# 2023 on. Everyone builds one.
TEAM = (("llama", (.02, .10, .42), (.10, .45, 1)), ("claude", (.62, .20, .08), (1, .40, .16)), ("qwen", (.16, .09, .42), (.48, .34, 1)), ("mistral", (.62, .16, .02), (1, .30, .04)), ("gemini", (.10, .16, .40), (.42, .56, 1)), ("deepseek", (.04, .08, .34), (.20, .36, 1)))

def screen(at, turn, w, h, lines, f0, rate, colour=(.55, .9, .75), mark=None, parent=None, size=None):
    g = empty(at, parent); g.rotation_euler = [rad(v) for v in turn]; box((w + .04, .03, h + .04), mat("bez", (.015, .015, .017), .3, .3), (0, .018, 0), parent=g, bevel=.012); box((w, .002, h), glow("scrd", (.010, .022, .040), 1.0), parent=g, bevel=0); s = size or h / (len(lines) + 1.6)
    for i, t in enumerate(lines):
        o = text(t, glow("code" + str(i % 4), [colour, (.95, .62, .32), (.55, .72, 1), (.85, .9, .95)][i % 4] if i else (1, 1, 1), 3.4), s * .72, (-w / 2 + .05, -.004, h / 2 - s * (i + 1.3)), parent=g, deep=0, font=TYPE, align='LEFT'); a = f0 + int(i * rate)
        for f, k in ((0, 0), (a, 0), (a + 1, 1)): o.scale = (k, k, k); o.keyframe_insert("scale", frame=f)
    if mark: logo(mark[0], neon("mk" + mark[0], mark[1]), h * .16, (w / 2 - h * .14, -.004, h / 2 - h * .14), parent=g, deep=.002, bevel=0)
    return g

def person(at, yaw=0):
    """Someone in a hoodie with headphones on, seen from behind."""
    h = empty(at, name="person"); h.rotation_euler.z = rad(yaw); C = mat("hoodie", (.05, .085, .17), .92, scale=30, bump=.4, dirt=.35); H = mat("hair", (.016, .011, .009), .55, scale=60, bump=.9); K = mat("skin", (.36, .19, .115), .5)
    mb = bpy.data.metaballs.new("body"); mb.resolution = mb.render_resolution = .018; mb.threshold = .5; o = bpy.data.objects.new("body", mb); bpy.context.collection.objects.link(o); mb.materials.append(C); o.parent = h
    def add(a, b, r1, r2, n):
        for i in range(n + 1): e = mb.elements.new(); e.co = [lerp(p, q, i / n) for p, q in zip(a, b)]; e.radius = lerp(r1, r2, i / n)
    add((0, 0, .42), (0, -.02, .86), .22, .20, 7); [add((s * .09, 0, .44), (s * .13, -.01, .90), .19, .16, 7) for s in (-1, 1)]; [add((s * .10, -.01, .955), (s * .235, -.01, .905), .11, .125, 4) for s in (-1, 1)]
    for s in (-1, 1): add((s * .25, -.02, .89), (s * .335, -.10, .62), .118, .098, 8); add((s * .335, -.11, .61), (s * .12, -.46, .60), .096, .072, 9)
    add((-.085, .055, 1.0), (.085, .055, 1.0), .105, .105, 4); add((-.05, .085, .945), (.05, .085, .945), .10, .10, 3) # the hood, down
    bpy.context.view_layer.update(); me = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); bpy.data.objects.remove(o); me.materials.clear(); give(me, C, "torso", h) # solid from here on
    lathe([(.052, 0), (.050, .14)], K, (0, -.02, 1.0), parent=h); ball(.098, K, (0, -.045, 1.215), h, (.92, 1.05, 1.28)); ball(.108, H, (0, -.022, 1.245), h, (.98, 1.05, 1.16)); R = random.Random(4)
    for i in range(130): a, e = R.uniform(-.2, math.pi + .2), R.uniform(-.5, 1.4); d = V((math.cos(a) * math.cos(e), math.sin(a) * math.cos(e), math.sin(e))); lock = ball(.026, H, V((0, -.022, 1.245)) + V((d.x * .100, d.y * .108, d.z * .118)), h, (.6, .6, 1.3)); lock.rotation_euler = (R.uniform(-.8, .8), R.uniform(-.8, .8), 0)
    P = mat("phones", (.62, .15, .04), .3, coat=.5); tube([(-.112, -.03, 1.22), (-.122, -.03, 1.33), (-.07, -.03, 1.395), (0, -.03, 1.41), (.07, -.03, 1.395), (.122, -.03, 1.33), (.112, -.03, 1.22)], .010, mat("dark", (.035, .036, .04), .42, .85), h)
    for s in (-1, 1): lathe([(.0, .03), (.036, .028), (.046, .012), (.046, -.01), (0, -.01)], P, (s * .104, -.035, 1.205), (0, s * 90, 0), h); ball(.022, K, (s * .098, -.03, 1.19), h)
    return h

ICONS = (("hermione", (.55, .62, 1)), ("saywhen", (1, .45, .25)), ("haloscript", (.40, 1, .85)), ("sirius", (.40, .58, 1)), ("hedwig", (1, .70, .32)))
def tile(name, at, size, turn=0):
    h = empty(at); h.rotation_euler.z = rad(turn); n = 40; k = size / 2; r = size * .225; pts = []
    for cx, cy, a0 in ((k - r, k - r, 0), (-k + r, k - r, 90), (-k + r, -k + r, 180), (k - r, -k + r, 270)): pts += [(cx + r * math.cos(rad(a0 + i * 9)), cy + r * math.sin(rad(a0 + i * 9))) for i in range(11)]
    d = size * .11; m = len(pts); V_ = [(x, -d, y + k) for x, y in pts] + [(x, d, y + k) for x, y in pts]; me = bpy.data.meshes.new("tile"); me.from_pydata(V_, [], [tuple(range(m)), tuple(range(2 * m - 1, m - 1, -1))] + [(i, i + m, (i + 1) % m + m, (i + 1) % m) for i in range(m)]); bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(me); bm.free()
    body = give(me, mat("tileside", (.05, .052, .06), .22, .6, coat=.6), "tile", h, bevel=size * .02, seg=4, smooth=True); f = bpy.data.meshes.new("face"); f.from_pydata([(x * .965, -d - .004, y * .965 + k) for x, y in pts], [], [tuple(range(m))]); uv = f.uv_layers.new(); z_ = 1.22 if name == "hermione" else 1
    for lo in f.loops: x, y = pts[lo.vertex_index]; uv.data[lo.index].uv = (.5 + x * .965 / size / z_, .5 + y * .965 / size / z_)
    give(f, picture("ic" + name, os.path.join(os.path.dirname(os.path.abspath(__file__)), "icons", name + ".png"), .55), "face", h, smooth=False); return h

