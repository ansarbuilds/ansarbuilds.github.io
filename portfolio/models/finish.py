"""Paint, wear and baking for the film's crafts, and studio stills to judge them by."""
import math, os, time
import bpy
from mathutils import Vector
from forge import *

HERE = os.path.dirname(os.path.abspath(__file__))


class Paint:
    """Small helper so a material reads as sums rather than as a web of nodes."""
    def __init__(self, m):
        m.use_nodes = True; self.t = m.node_tree; self.t.nodes.clear(); self.m = m
    def add(self, kind, **inputs):
        props = inputs.pop("_", {}); n = self.t.nodes.new("ShaderNode" + kind)
        for k, v in props.items(): setattr(n, k, v)
        for k, v in inputs.items(): self.put(n.inputs[int(k[1:]) if k[0] == "i" and k[1:].isdigit() else k.replace("_", " ")], v)
        return n
    def put(self, socket, v):
        if isinstance(v, bpy.types.NodeSocket): self.t.links.new(v, socket)
        elif isinstance(v, (tuple, list)) and len(v) == 3 and len(socket.default_value) == 4: socket.default_value = (*v, 1)
        else: socket.default_value = v
    def do(self, op, a, b=0.0, c=0.0, clamp=False): return self.add("Math", _={"operation": op, "use_clamp": clamp}, i0=a, i1=b, i2=c).outputs[0]
    def mul(self, *v):
        a = v[0]
        for b in v[1:]: a = self.do("MULTIPLY", a, b)
        return a
    def step(self, v, a, b, lo=0.0, hi=1.0): return self.add("MapRange", _={"interpolation_type": "SMOOTHSTEP"}, Value=v, From_Min=a, From_Max=b, To_Min=lo, To_Max=hi).outputs[0]
    def mix(self, k, a, b): # colours
        n = self.t.nodes.new("ShaderNodeMix"); n.data_type = 'RGBA'; s = [i for i in n.inputs if i.enabled]
        for socket, v in zip(s, (k, a, b)): self.put(socket, v)
        return next(o for o in n.outputs if o.enabled)
    def lerp(self, k, a, b): return self.do("ADD", self.mul(k, b), self.mul(self.do("SUBTRACT", 1.0, k), a))
    def noise(self, scale, detail=5.0, stretch=(1, 1, 1), rough=.6): return self.add("TexNoise", Vector=self.add("VectorMath", _={"operation": 'MULTIPLY'}, i0=self.where, i1=stretch).outputs[0], Scale=scale, Detail=detail, Roughness=rough).outputs[0]


def paint(slot, m, look):
    p = Paint(m); s = look["scale"]; p.where = p.add("TexCoord").outputs["Object"]
    geo = p.add("NewGeometry"); sep = p.add("SeparateXYZ", Vector=p.where).outputs; X, Z, Y = sep[0], p.do("MULTIPLY", sep[1], -1.0), sep[2]
    ao = p.add("AmbientOcclusion", _={"samples": 24}, Distance=.22 * s).outputs["AO"]; near = p.add("AmbientOcclusion", _={"samples": 16}, Distance=.035 * s).outputs["AO"]
    round_ = p.add("Bevel", _={"samples": 12}, Radius=.007 * s).outputs[0]
    edge = p.do("SUBTRACT", 1.0, p.add("VectorMath", _={"operation": 'DOT_PRODUCT'}, i0=round_, i1=geo.outputs["True Normal"]).outputs["Value"])
    big, mid, fine = p.noise(1.6 / s), p.noise(9 / s, 6), p.noise(70 / s, 4); streak = p.noise(9 / s, 5, (3.2, .35, 3.2))
    # Bare edges only where something has rubbed; dirt where nothing has.
    worn = p.mul(p.step(edge, .02, .16), p.step(near, .45, .8), p.step(p.do("ADD", mid, p.mul(fine, .35)),   .52, .66)); dirt = p.mul(p.step(near, .97, .45), p.step(mid, .15, .55))
    # Seams and rivets, cut in lines across every plate.
    def seam(v, step, w): f = p.do("PINGPONG", p.do("ADD", v, 37 * step * .137), step); return p.step(f, w, w * .4)
    bump = p.mul(fine, .05); lines = 0.0
    if slot in (ARMOUR, METAL):
        c = look["seam"]; lines = p.do("MAXIMUM", seam(Z, c, .0016 * s), p.mul(seam(X, c * .71, .0016 * s), p.step(p.do("ABSOLUTE", p.add("SeparateXYZ", Vector=geo.outputs["Normal"]).outputs[0]), .7, .5)))
        lines = p.mul(lines, p.step(Y, look.get("plain", .2) + .02 * s, look.get("plain", .2))); bump = p.do("ADD", bump, p.mul(lines, -.9))
    if slot == ARMOUR:
        tone = p.add("Attribute", _={"attribute_name": "tone"}).outputs["Fac"]; base = p.mix(tone, look["paint"][0], look["paint"][1])
        for test, colour in look["marks"](p, X, Y, Z): base = p.mix(p.mul(test, p.step(p.do("ADD", mid, p.mul(fine, .3)), .74, .66)), base, colour)
        base = p.mix(p.mul(p.step(streak, .40, .68), .60), base, look["dust"]); base = p.mix(p.mul(p.step(big, .42, .66), .45), base, look["dust"])
        base = p.mix(p.mul(p.step(p.do("ADD", Z, p.mul(mid, .5 * s)), *look["soot"]), .72), base, (.018, .016, .015))
        rough, metal = p.do("ADD", p.lerp(streak, .24, .60), p.mul(p.do("SUBTRACT", tone, .5), .16)), 0.0; bare = (.36, .36, .38)
    elif slot == METAL:
        base = p.mix(p.step(streak, .3, .75), (.30, .295, .30), (.13, .125, .13)); base = p.mix(p.mul(p.step(p.do("ADD", Z, p.mul(mid, .3 * s)), *look["burn"]), .8), base, p.mix(p.step(mid, .4, .62), (.20, .105, .055), (.075, .085, .14)))
        rough, metal = p.lerp(streak, .22, .50), 1.0; bare = (.62, .61, .60)
    elif slot == GLASS: base, rough, metal, bare, bump, worn, dirt = (.006, .007, .009), p.lerp(p.step(mid, .5, .8), .03, .12), 0.0, (.01, .01, .01), 0.0, 0.0, 0.0
    elif slot == GLOW: base, rough, metal, bare = (.5, .5, .5), .5, 0.0, (.5, .5, .5)
    elif slot == RUBBER: base, rough, metal, bare = (.018, .018, .02), .62, 0.0, (.10, .10, .11)
    else: base, rough, metal, bare = p.mix(p.step(mid, .35, .7), (.050, .053, .060), (.095, .098, .108)), p.lerp(mid, .30, .62), .75, (.42, .41, .40)
    if slot not in (GLASS, GLOW):
        base = p.mix(p.mul(lines, .75) if lines else 0.0, base, (.012, .012, .014)); base = p.mix(p.mul(dirt, .92), base, look["grime"]); base = p.mix(worn, base, bare)
        rough = p.lerp(p.mul(dirt, .7), rough, .85); rough = p.lerp(worn, rough, .30); metal = p.do("MAXIMUM", metal, worn)
    normal = p.add("Bump", Strength=.55, Distance=.004 * s, Height=bump, Normal=round_).outputs[0] if bump else round_
    solid = p.add("BsdfPrincipled", Base_Color=base, Roughness=rough, Metallic=metal, Normal=normal)
    if slot == GLOW: p.put(solid.inputs["Emission Color"], look["glow"]); p.put(solid.inputs["Emission Strength"], 9.0)
    rgb = lambda r, g, b: p.add("CombineColor", Red=r, Green=g, Blue=b).outputs[0]
    end = p.add("OutputMaterial"); show = {"solid": solid, "colour": p.add("Emission", Color=base), "stuff": p.add("Emission", Color=rgb(ao, rough, metal))}
    def use(which): p.t.links.new(show[which].outputs[0], end.inputs[0])
    use("solid"); p.use = use; image = p.add("TexImage"); p.t.nodes.active = image; p.image = image
    return p


def finish(F, mode, look, folder=None):
    folder = folder or os.path.join(HERE, "..", "src", "components", "universe", "models"); os.makedirs(folder, exist_ok=True)
    shots = os.environ.get("SHOTS", "/tmp"); scene = bpy.context.scene; ob = F.ob; started = time.time()
    scene.render.engine = 'CYCLES'; prefs = bpy.context.preferences.addons['cycles'].preferences; prefs.compute_device_type = 'METAL'; prefs.get_devices()
    for d in prefs.devices: d.use = d.type == 'METAL'
    scene.cycles.device = 'GPU'
    # Every plate its own shade: loose pieces get a random tone.
    me = ob.data; group = list(range(len(me.vertices)))
    def root(i):
        while group[i] != i: group[i] = group[group[i]]; i = group[i]
        return i
    for a, b in (e.vertices for e in me.edges): group[root(a)] = root(b)
    tone, layer = {}, me.attributes.new("tone", 'FLOAT', 'POINT')
    for i in range(len(group)): layer.data[i].value = tone.setdefault(root(i), F.rnd.random() ** 1.0)
    paints = [paint(i, m, look) for i, m in enumerate(ob.data.materials)]
    twin = bpy.data.objects.new("twin", me); twin.scale = (-1, 1, 1); bpy.context.collection.objects.link(twin)
    if mode == "look":
        scene.world = scene.world or bpy.data.worlds.new("w"); scene.world.use_nodes = True; w = scene.world.node_tree; w.nodes.clear()
        bg, end = w.nodes.new("ShaderNodeBackground"), w.nodes.new("ShaderNodeOutputWorld"); bg.inputs[0].default_value = (.035, .05, .08, 1); w.links.new(bg.outputs[0], end.inputs[0])
        s = look["size"]
        for at, size, power, colour in (((3, 4, 2), 1.5, 420, (1, .86, .70)), ((-4, 1.5, -3), 2.5, 260, (.40, .62, 1)), ((0, 5, -2), 4, 160, (.8, .9, 1)), ((1, -4, 0), 4, 50, (1, .55, .3))):
            light = bpy.data.lights.new("l", 'AREA'); light.size = size * s; light.energy = power * s * s; light.color = colour; it = bpy.data.objects.new("l", light); it.location = out([c * s for c in at]); it.rotation_euler = (-it.location).to_track_quat('-Z', 'Y').to_euler(); bpy.context.collection.objects.link(it)
        cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam")); bpy.context.collection.objects.link(cam); scene.camera = cam
        scene.render.resolution_x, scene.render.resolution_y = 1280, 800; scene.cycles.samples = 24; scene.cycles.use_denoising = True; scene.view_settings.view_transform = 'AgX'
        for name, at, to, lens in [v for v in look["views"] if v[0] in os.environ.get("VIEWS", v[0]).split(",")]:
            cam.location = out(at); cam.rotation_euler = (out(to) - cam.location).to_track_quat('-Z', 'Y').to_euler(); cam.data.lens = lens; scene.render.filepath = f"{shots}/{F.name}-{name}.png"; bpy.ops.render.render(write_still=True)
    else:
        side = look["texture"]; F.unwrap(side); F.save(folder)
        bake = scene.render.bake; bake.margin = 12; bake.use_clear = True
        for name, kind, use, samples, space in (("colour", 'EMIT', "colour", 20, 'sRGB'), ("stuff", 'EMIT', "stuff", 40, 'Non-Color'), ("normal", 'NORMAL', "solid", 16, 'Non-Color')):
            image = bpy.data.images.new(name, side, side, alpha=False); image.colorspace_settings.name = space
            for p in paints: p.use(use); p.image.image = image; p.t.nodes.active = p.image
            scene.cycles.samples = samples; bpy.ops.object.select_all(action='DESELECT'); ob.select_set(True); bpy.context.view_layer.objects.active = ob
            bpy.ops.object.bake(type=kind); image.filepath_raw = f"{shots}/{F.name}-{name}.png"; image.file_format = 'PNG'; image.save(); print("baked", name, round(time.time() - started), "s")
    print("done", mode, round(time.time() - started), "s")
