"""What every scene shares: photographed surfaces, scanned props, smoke, snow, camera and render."""
from people import *
import time

def fresh():
    s = bpy.context.scene; [bpy.data.objects.remove(o) for o in list(bpy.data.objects)]; s.render.fps = 24; s.view_settings.view_transform = 'AgX'; s.world = s.world or bpy.data.worlds.new("w"); s.world.use_nodes = True; return s
def photo(name, tile=1., tint=None, rough=0., bump=1., wet=0., turn=0, snow=0., up=False):
    """A photographed surface, laid on from every side. `tile` is how many metres one picture covers."""
    d = f"{HERE}/assets/tex/{name}"; n = Net(name + str(random.random())); mp = n.add("Mapping"); n.put(mp.inputs["Vector"], n.at); mp.inputs["Scale"].default_value = (1 / tile,) * 3; mp.inputs["Rotation"].default_value = (0, rad(90 if up else 0), rad(turn))
    def pic(k, data=True):
        f = next(p for p in os.listdir(d) if p.startswith(k + ".")); t = n.add("TexImage", projection='BOX', projection_blend=.15); t.image = bpy.data.images.load(f"{d}/{f}", check_existing=True); t.image.colorspace_settings.name = 'Non-Color' if data else 'sRGB'; n.put(t.inputs[0], mp.outputs[0]); return t.outputs[0]
    c = pic("col", False); r = pic("rough"); r = n.math("ADD", r, rough) if rough >= 0 else n.math("SUBTRACT", r, -rough)
    if tint: m = n.add("Mix", data_type='RGBA', blend_type='MULTIPLY'); s = [i for i in m.inputs if i.enabled]; s[0].default_value = 1; n.put(s[1], c); s[2].default_value = (*tint, 1); c = next(o for o in m.outputs if o.enabled)
    if wet: k = n.ramp(n.noise(.9, 6, .6), .42, .60, 0, wet); r = n.math("MULTIPLY", r, n.math("SUBTRACT", 1., n.math("MULTIPLY", k, .85))); c = n.mix(n.math("MULTIPLY", k, .55), c, (.01, .01, .012))
    h = n.math("MULTIPLY", pic("disp"), bump)
    if snow: g = n.add("NewGeometry"); z = n.add("SeparateXYZ"); n.put(z.inputs[0], g.outputs["Normal"]); k = n.math("MULTIPLY", n.ramp(z.outputs[2], .55, .85), n.ramp(n.noise(1.6, 9, .7), .62 - snow * .4, .70 - snow * .4)); c = n.mix(k, c, (.62, .66, .72)); r = n.math("ADD", n.math("MULTIPLY", r, n.math("SUBTRACT", 1., k)), n.math("MULTIPLY", k, .75)); h = n.math("ADD", h, k)
    n.set(Base_Color=c, Roughness=r); n.bump(h, .7 * bump, .012, 0); return n.m
def prop(name, at=(0, 0, 0), turn=0, size=1., parent=None):
    """A scanned thing from Poly Haven. The second one shares the first one's mesh."""
    p = f"{HERE}/assets/{name}/{name}.blend"
    with bpy.data.libraries.load(p) as (a, b): b.objects = a.objects
    h = empty(at, parent, name); h.rotation_euler.z = rad(turn); h.scale = (size,) * 3; obs = [o for o in b.objects if o]
    for o in obs:
        if o.type not in ('MESH', 'EMPTY', 'CURVE'): continue
        bpy.context.collection.objects.link(o)
        if o.parent not in obs: o.parent = h
    return h
def twin(h, at, turn=0, size=1., parent=None):
    q = empty(at, parent, h.name); q.rotation_euler.z = rad(turn); q.scale = (size,) * 3; made = {}
    kids = [o for o in h.children_recursive]
    for o in kids: c = o.copy(); bpy.context.collection.objects.link(c); made[o] = c
    for o, c in made.items(): c.parent = made.get(o.parent, q); c.matrix_parent_inverse = o.matrix_parent_inverse.copy()
    return q
def puff(name="steam", colour=(.75, .78, .82), dense=.5):
    """Steam, as a soft card that always has a different shape."""
    m = bpy.data.materials.new(name); m.use_nodes = True; t = m.node_tree; add = lambda k: t.nodes.new("ShaderNode" + k); L = t.links.new; t.nodes.remove(t.nodes["Principled BSDF"])
    co, info, vm, nz, gr, r1, mu, d, tr, x = [add(k) for k in ("TexCoord", "ObjectInfo", "VectorMath", "TexNoise", "TexGradient", "MapRange", "Math", "BsdfTranslucent", "BsdfTransparent", "MixShader")]
    gr.gradient_type = 'SPHERICAL'; vm.operation = 'ADD'; L(co.outputs["Object"], vm.inputs[0]); L(info.outputs["Location"], vm.inputs[1]); nz.noise_dimensions = '4D'; L(vm.outputs[0], nz.inputs["Vector"]); nz.inputs["Scale"].default_value = 1.6; nz.inputs["Detail"].default_value = 7; nz.inputs["Roughness"].default_value = .58; L(co.outputs["Object"], gr.inputs[0])
    r1.inputs["From Min"].default_value = .40; r1.inputs["From Max"].default_value = .72; L(nz.outputs[0], r1.inputs["Value"]); mu.operation = 'MULTIPLY'; L(r1.outputs[0], mu.inputs[0]); sm = add("MapRange"); sm.interpolation_type = 'SMOOTHSTEP'; sm.inputs["From Max"].default_value = .8; L(gr.outputs["Fac"], sm.inputs["Value"]); L(sm.outputs[0], mu.inputs[1])
    a = add("Math"); a.operation = 'MULTIPLY'; L(mu.outputs[0], a.inputs[0]); ob = add("Attribute"); ob.attribute_type = 'OBJECT'; ob.attribute_name = "thick"; L(ob.outputs["Fac"], a.inputs[1]); d.inputs[0].default_value = (*colour, 1); df = add("BsdfDiffuse"); df.inputs[0].default_value = (*colour, 1); ad = add("MixShader"); L(d.outputs[0], ad.inputs[1]); L(df.outputs[0], ad.inputs[2])
    L(a.outputs[0], x.inputs[0]); L(tr.outputs[0], x.inputs[1]); L(ad.outputs[0], x.inputs[2]); L(x.outputs[0], t.nodes["Material Output"].inputs[0])
    for f, v in ((0, 0), (480, 6)): nz.inputs["W"].default_value = v; nz.inputs["W"].keyframe_insert("default_value", frame=f)
    for q in curves_of(t):
        for k in q.keyframe_points: k.interpolation = 'LINEAR'
    return m
def steam(where, birth, life, m, size=(.4, 2.6), drift=(0, 0, 1.4), thick=.5, parent=None, wide=.4, seed=1):
    """One breath of it: a card that grows, drifts and thins out."""
    R = random.Random(seed); me = bpy.data.meshes.get("card") or bpy.data.meshes.new("card")
    if not me.vertices: me.from_pydata([(-1, -1, 0), (1, -1, 0), (1, 1, 0), (-1, 1, 0)], [], [(0, 1, 2, 3)])
    o = bpy.data.objects.new("puff", me.copy()); bpy.context.collection.objects.link(o); o.data.materials.append(m); o.parent = parent; cam = bpy.context.scene.camera
    c = o.constraints.new('COPY_ROTATION'); c.target = cam; o["thick"] = 0.; p = V(where); d = V(drift); o.visible_shadow = False
    for k in range(9):
        u = k / 8; f = birth + life * u; o.location = p + d * (life / 24) * (u ** .8) + V([R.uniform(-1, 1) * wide * u for _ in range(3)]); z = lerp_(size[0], size[1], u ** .7); o.scale = (z, z, z); o["thick"] = float(thick * min(1, u * 8) * (1 - u) ** 1.3)
        o.keyframe_insert("location", frame=f); o.keyframe_insert("scale", frame=f); o.keyframe_insert('["thick"]', frame=f)
    for f, h in ((birth - 1, True), (birth, False), (birth + life, True)): o.hide_render = h; o.keyframe_insert("hide_render", frame=f) # gone means gone: light has to cross every card
    return o
def lerp_(a, b, t): return a + (b - a) * t
def ease_(a, b, f): t = max(0, min(1, (f - a) / (b - a))); return t * t * (3 - 2 * t)
def snowfall(n, lo, hi, fall=(-.5, .1, -1.1), frames=300, size=.006, seed=2):
    m = mat("flake", (.8, .85, .95), .6); return bits(n, lambda R: [R.uniform(a, b) for a, b in zip(lo, hi)], size, m, seed, fall, .25, frames)
def crane(keys, frames, shake=.006, stop=2.2, seed=1):
    """A camera through (frame, where, looking at, lens, focus) keys: a smooth path, held by a person."""
    c = camera(35, stop); fo = c.data.dof.focus_object; c.rotation_mode = 'QUATERNION'; last = None
    flat = [(k[0], [*k[1], *k[2], k[3], *(k[4] if len(k) > 4 else k[2])]) for k in keys]
    def at(f, i):
        if f <= flat[0][0]: return flat[0][1][i]
        for q in range(len(flat) - 1):
            (a, p), (b, z) = flat[q], flat[q + 1]
            if f <= b:
                def sl(j):
                    if j in (0, len(flat) - 1): return 0
                    u, v = [(flat[w + 1][1][i] - flat[w][1][i]) / (flat[w + 1][0] - flat[w][0]) for w in (j - 1, j)]; return 0 if u * v <= 0 else 2 * u * v / (u + v)
                h = b - a; t = (f - a) / h; return (2*t**3-3*t*t+1)*p[i] + (t**3-2*t*t+t)*h*sl(q) + (-2*t**3+3*t*t)*z[i] + (t**3-t*t)*h*sl(q+1)
        return flat[-1][1][i]
    for f in range(frames + 1):
        g = [sum(at(f + d, i) for d in (-4, -2, 0, 2, 4)) / 5 for i in range(10)]; j = V([noise.noise(V((f * .045, seed, q))) + .35 * noise.noise(V((f * .16, seed, q))) for q in (0, 5, 9)]) * shake
        c.location = V(g[:3]) + j; to = V(g[3:6]) + j * .5; q = (to - c.location).to_track_quat('-Z', 'Y'); q = -q if last is not None and last.dot(q) < 0 else q; last = q; c.rotation_quaternion = q; c.data.lens = g[6]; fo.location = g[7:]
        c.keyframe_insert("location", frame=f); c.keyframe_insert("rotation_quaternion", frame=f); c.data.keyframe_insert("lens", frame=f); fo.keyframe_insert("location", frame=f)
    return c
def settle():
    """Work out every rigid shape once. Left alone, Blender redoes the cuts and the smoothing on each frame that something moves."""
    t = time.time(); dg = bpy.context.evaluated_depsgraph_get(); todo = [o for o in bpy.data.objects if o.type == 'MESH' and o.modifiers and not any(m.type == 'ARMATURE' for m in o.modifiers) and not (o.data.shape_keys)]; new = [(o, bpy.data.meshes.new_from_object(o.evaluated_get(dg), preserve_all_data_layers=True, depsgraph=dg)) for o in todo]
    for o, me in new: o.modifiers.clear(); o.data = me
    print("FRAME settled", len(new), round(time.time() - t, 1), "s", flush=True)
def warp_(w, f):
    """Screen time to scene time: smooth, and never backwards."""
    n = len(w); d = [(w[i + 1][1] - w[i][1]) / (w[i + 1][0] - w[i][0]) for i in range(n - 1)]; m = [d[0]] + [2 * a * b / (a + b) if a * b > 0 else 0 for a, b in zip(d, d[1:])] + [d[-1]]
    for i in range(n - 1):
        (a, p), (b, z) = w[i], w[i + 1]
        if f <= b or i == n - 2: h = b - a; t = (f - a) / h; return (2*t**3-3*t*t+1)*p + (t**3-2*t*t+t)*h*m[i] + (-2*t**3+3*t*t)*z + (t**3-t*t)*h*m[i+1]
def shoot(name, frames, warp=None):
    """-- WIDTH SAMPLES still 10,40   or   -- WIDTH SAMPLES film FROM TO STEP. `warp` is (screen frame, scene frame) pairs: where to take its time."""
    a = sys.argv[sys.argv.index("--") + 1:]; W, n, mode = int(a[0]), int(a[1]), a[2]; s = bpy.context.scene; os.environ.get("CHECK") and sys.exit(); settle(); s.render.use_simplify = True; s.render.simplify_subdivision_render = 1 if W < 1000 else 2; s.cycles.texture_limit_render = '1024' if W < 1000 else '2048' if W < 1600 else 'OFF'; s.render.resolution_x, s.render.resolution_y = W, round(W / 2.2 / 2) * 2; s.cycles.samples = n; s.cycles.adaptive_threshold = .02 if n > 64 else .06; s.render.use_motion_blur = True; s.render.motion_blur_shutter = .4; s.frame_end = frames
    fs = [int(v) for v in a[3].split(",")] if mode == "still" else range(int(a[3]), int(a[4]), int(a[5]) if len(a) > 5 else 1); d = f"{HERE}/out/{name}" + ("" if mode == "still" else f"-{W}"); os.makedirs(d, exist_ok=True)
    for f in fs:
        p = f"{d}/{f:04d}" + (".png" if mode == "still" else ".jpg"); s.render.image_settings.file_format = 'PNG' if mode == "still" else 'JPEG'; s.render.image_settings.quality = 95
        if mode != "still" and os.path.exists(p): continue
        t = time.time(); u = max(0, warp_(warp, f)) if warp else f; s.frame_set(int(u), subframe=u % 1); s.render.filepath = p + ".part" + p[-4:]; bpy.ops.render.render(write_still=True); os.replace(p + ".part" + p[-4:], p); print("FRAME", name, f, round(time.time() - t, 1), "s", flush=True)
