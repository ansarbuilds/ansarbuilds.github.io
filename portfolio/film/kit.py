"""The kit the opening film is built with: shapes, materials, light and camera.
Metres, z up; the robot faces -y, towards the camera."""
import math, os, random
import bpy, bmesh
from mathutils import Vector as V, Matrix, Euler, noise

HERE = os.path.dirname(os.path.abspath(__file__)); FPS = 24
rad = math.radians


def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s = bpy.context.scene; s.render.fps = FPS; s.unit_settings.system = 'METRIC'
    s.view_settings.view_transform = 'AgX'; s.view_settings.look = 'AgX - Medium High Contrast'
    w = bpy.data.worlds.new("w"); s.world = w; w.use_nodes = True
    return s


def sky(colour=(.01, .013, .02), power=1.0, low=None):
    """One colour, or `low` along the horizon climbing into it."""
    t = bpy.context.scene.world.node_tree; n = t.nodes.get("Background"); n.inputs[0].default_value = (*colour, 1); n.inputs[1].default_value = power
    if low:
        co, sep, ra = t.nodes.new("ShaderNodeTexCoord"), t.nodes.new("ShaderNodeSeparateXYZ"), t.nodes.new("ShaderNodeValToRGB"); t.links.new(co.outputs["Generated"], sep.inputs[0]); t.links.new(sep.outputs[2], ra.inputs[0]); t.links.new(ra.outputs[0], n.inputs[0])
        e = ra.color_ramp.elements; e[0].position, e[0].color = .0, (*low, 1); e[1].position, e[1].color = .42, (*colour, 1); m = e.new(.13); m.color = (*[a * .35 + b * .65 for a, b in zip(low, colour)], 1)


# --- materials -------------------------------------------------------------
MATS = {}
def mat(name, colour=(.5, .5, .5), rough=.5, metal=0.0, wear=0.0, bare=(.45, .42, .38), glow=0.0, coat=0.0, scale=6.0, dirt=0.0, glass=0.0, bump=0.0, tint=None):
    """Paint that has lived: worn to bare metal in patches, grimy, uneven."""
    if name in MATS: return MATS[name]
    m = bpy.data.materials.new(name); m.use_nodes = True; t = m.node_tree; b = t.nodes.get("Principled BSDF"); add = lambda k: t.nodes.new("ShaderNode" + k)
    b.inputs["Base Color"].default_value = (*colour, 1); b.inputs["Roughness"].default_value = rough; b.inputs["Metallic"].default_value = metal; b.inputs["Coat Weight"].default_value = coat
    if glow: b.inputs["Emission Color"].default_value = (*(tint or colour), 1); b.inputs["Emission Strength"].default_value = glow
    if glass: b.inputs["Transmission Weight"].default_value = glass; b.inputs["IOR"].default_value = 1.45
    if wear or dirt or bump:
        co = add("TexCoord"); n = add("TexNoise"); n.inputs["Scale"].default_value = scale; n.inputs["Detail"].default_value = 9; n.inputs["Roughness"].default_value = .68; t.links.new(co.outputs["Object"], n.inputs["Vector"])
        fine = add("TexNoise"); fine.inputs["Scale"].default_value = scale * 9; fine.inputs["Detail"].default_value = 5; t.links.new(co.outputs["Object"], fine.inputs["Vector"])
        def ramp(src, a, z, lo, hi):
            r = add("MapRange"); r.interpolation_type = 'SMOOTHSTEP'; t.links.new(src, r.inputs["Value"]); r.inputs["From Min"].default_value = a; r.inputs["From Max"].default_value = z; r.inputs["To Min"].default_value = lo; r.inputs["To Max"].default_value = hi; return r.outputs[0]
        def blend(k, a, z):
            x = add("Mix"); x.data_type = 'RGBA'; s = [i for i in x.inputs if i.enabled]
            for sock, v in zip(s, (k, a, z)):
                if isinstance(v, bpy.types.NodeSocket): t.links.new(v, sock)
                elif isinstance(v, tuple): sock.default_value = (*v, 1)
                else: sock.default_value = v
            return next(o for o in x.outputs if o.enabled)
        c = colour
        if dirt: c = blend(ramp(n.outputs[0], .42, .70, 0, dirt), c, tuple(v * .22 for v in colour))
        if wear:
            k = ramp(n.outputs[0], .66 - wear * .22, .67 - wear * .22 + .015, 1, 0); inv = add("Math"); inv.operation = 'SUBTRACT'; inv.inputs[0].default_value = 1; t.links.new(k, inv.inputs[1]); w = inv.outputs[0]
            c = blend(w, c, bare); t.links.new(w, b.inputs["Metallic"])
        if not isinstance(c, tuple): t.links.new(c, b.inputs["Base Color"])
        t.links.new(ramp(fine.outputs[0], .3, .7, max(.05, rough - .14), min(1, rough + .18)), b.inputs["Roughness"])
        bm = add("Bump"); bm.inputs["Strength"].default_value = .12 + bump; bm.inputs["Distance"].default_value = .01; t.links.new((n if bump else fine).outputs[0], bm.inputs["Height"]); t.links.new(bm.outputs[0], b.inputs["Normal"])
    MATS[name] = m; return m


def forget(): MATS.clear()


# --- shapes ----------------------------------------------------------------
def give(me, m, name="part", parent=None, at=(0, 0, 0), turn=(0, 0, 0), smooth=True, bevel=0.0, seg=3, sub=0):
    ob = bpy.data.objects.new(name, me); bpy.context.collection.objects.link(ob); ob.location = at; ob.rotation_euler = [rad(v) for v in turn]
    if m: me.materials.append(m)
    if parent: ob.parent = parent
    if smooth:
        for f in me.polygons: f.use_smooth = True
    if bevel: b = ob.modifiers.new("b", 'BEVEL'); b.width = bevel; b.segments = seg; b.limit_method = 'ANGLE'; b.angle_limit = rad(30); w = ob.modifiers.new("w", 'WEIGHTED_NORMAL'); w.keep_sharp = True
    if sub: s = ob.modifiers.new("s", 'SUBSURF'); s.levels = s.render_levels = sub
    return ob


def box(size, m, at=(0, 0, 0), turn=(0, 0, 0), parent=None, bevel=.01, taper=1.0, seg=3, name="box"):
    x, y, z = (s / 2 for s in size); k = taper; pts = [(-x, -y, -z), (x, -y, -z), (x, y, -z), (-x, y, -z), (-x*k, -y*k, z), (x*k, -y*k, z), (x*k, y*k, z), (-x*k, y*k, z)]
    me = bpy.data.meshes.new(name); me.from_pydata(pts, [], [(3, 2, 1, 0), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)])
    return give(me, m, name, parent, at, turn, bevel=min(bevel, min(size) * .45), seg=seg)


def lathe(profile, m, at=(0, 0, 0), turn=(0, 0, 0), parent=None, sides=48, bevel=0.0, name="lathe", squash=(1, 1), caps=True):
    """(radius, height) pairs turned round z. A sharp corner stays sharp."""
    pts, faces, n = [], [], sides
    for r, z in profile: pts += [(r * squash[0] * math.cos(i / n * math.tau), r * squash[1] * math.sin(i / n * math.tau), z) for i in range(n)]
    for k in range(len(profile) - 1): faces += [(k*n + i, k*n + (i+1) % n, (k+1)*n + (i+1) % n, (k+1)*n + i) for i in range(n)]
    me = bpy.data.meshes.new(name); me.from_pydata(pts, [], faces); bm = bmesh.new(); bm.from_mesh(me)
    for r_ in (0, len(profile) - 1):
        if caps and profile[r_][0] > 1e-4: bm.verts.ensure_lookup_table(); bm.faces.new([bm.verts[r_ * n + i] for i in range(n)])
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5); bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    for e in bm.edges:
        if len(e.link_faces) == 2 and e.calc_face_angle(0) > rad(38): e.smooth = False
    bm.to_mesh(me); bm.free()
    return give(me, m, name, parent, at, turn, bevel=bevel)


def ball(r, m, at=(0, 0, 0), parent=None, squash=(1, 1, 1), name="ball"):
    ob = lathe([(r * math.sin(i / 24 * math.pi), -r * math.cos(i / 24 * math.pi)) for i in range(25)], m, at, parent=parent, sides=48, name=name); ob.scale = squash
    for e in ob.data.edges: e.use_edge_sharp = False
    return ob


def tube(path, r, m, parent=None, name="tube", cyclic=False):
    c = bpy.data.curves.new(name, 'CURVE'); c.dimensions = '3D'; c.bevel_depth = r; c.bevel_resolution = 4; c.resolution_u = 10; s = c.splines.new('NURBS'); s.points.add(len(path) - 1); s.use_endpoint_u = True; s.order_u = 4; s.use_cyclic_u = cyclic
    for p, q in zip(s.points, path): p.co = (*q, 1)
    ob = bpy.data.objects.new(name, c); bpy.context.collection.objects.link(ob); c.materials.append(m); ob.parent = parent; return ob


def rivets(points, m, parent, r=.008, axis='y'):
    for p in points: ball(r, m, p, parent, (1, .5, 1) if axis == 'y' else (1, 1, .5), "rivet")


def text(words, m, size=.1, at=(0, 0, 0), turn=(90, 0, 0), parent=None, deep=.004, font=None, align='CENTER', bevel=0.0, spacing=1.0):
    c = bpy.data.curves.new("text", 'FONT'); c.body = words; c.size = size; c.extrude = deep; c.bevel_depth = bevel; c.align_x = align; c.align_y = 'CENTER'; c.space_line = spacing
    if font: c.font = bpy.data.fonts.load(font, check_existing=True)
    ob = bpy.data.objects.new("text", c); bpy.context.collection.objects.link(ob); ob.location = at; ob.rotation_euler = [rad(v) for v in turn]; c.materials.append(m); ob.parent = parent; return ob


def logo(name, m, size=.2, at=(0, 0, 0), turn=(90, 0, 0), parent=None, deep=.02, bevel=.003):
    """A company's mark, cut out of something solid."""
    before = set(bpy.data.objects); bpy.ops.import_curve.svg(filepath=os.path.join(HERE, "logos", name + ".svg")); new = [o for o in bpy.data.objects if o not in before]
    hold = bpy.data.objects.new("logo-" + name, None); bpy.context.collection.objects.link(hold)
    box_ = [o.matrix_world @ V(c) for o in new for c in o.bound_box]; lo = V([min(p[i] for p in box_) for i in range(3)]); hi = V([max(p[i] for p in box_) for i in range(3)]); mid = (lo + hi) / 2; k = size / max(hi.x - lo.x, hi.y - lo.y)
    for o in new:
        o.data.materials.clear(); o.data.materials.append(m); o.data.dimensions = '2D'; o.data.fill_mode = 'BOTH'; o.data.extrude = deep / k / (o.scale.x or 1) / 2; o.data.bevel_depth = bevel / k / (o.scale.x or 1); o.data.resolution_u = 16
        o.parent = hold; o.location = (o.location - mid)
    hold.scale = (k, k, k); hold.location = at; hold.rotation_euler = [rad(v) for v in turn]; hold.parent = parent; return hold


def empty(at=(0, 0, 0), parent=None, name="joint"):
    ob = bpy.data.objects.new(name, None); bpy.context.collection.objects.link(ob); ob.location = at; ob.parent = parent; return ob


# --- light and camera ------------------------------------------------------
def aim(ob, to): ob.rotation_euler = (V(to) - ob.location).to_track_quat('-Z', 'Y').to_euler()
def lamp(kind, at, to=(0, 0, 0), power=100, colour=(1, 1, 1), size=1.0, angle=45, blend=.4, tall=None):
    l = bpy.data.lights.new("l", kind); l.energy = power; l.color = colour
    if kind == 'AREA': l.size = size; l.shape = 'RECTANGLE' if tall else 'DISK'; l.size_y = tall or size
    elif kind == 'SPOT': l.spot_size = rad(angle); l.spot_blend = blend; l.shadow_soft_size = size
    elif kind == 'SUN': l.angle = rad(size)
    else: l.shadow_soft_size = size
    l.volume_factor = 0 if kind == "AREA" else 1; ob = bpy.data.objects.new("light", l); bpy.context.collection.objects.link(ob); ob.location = at; aim(ob, to); return ob


def key(thing, path, *pairs, ease='BEZIER', index=-1):
    """key(ob, 'location', (0, v), (24, v)): frames and values."""
    for f, v in pairs:
        if index >= 0: getattr(thing, path)[index] = v
        else: setattr(thing, path, v)
        thing.keyframe_insert(path, frame=f, index=index)
    owner = thing if thing.animation_data else thing.id_data
    for c in curves_of(owner):
        if c.data_path.endswith(path.split(".")[-1]):
            for k in c.keyframe_points: k.interpolation = ease


def curves_of(ob):
    a = ob.animation_data.action if ob.animation_data else None
    if not a: return []
    if hasattr(a, "fcurves") and not hasattr(a, "layers"): return a.fcurves
    return [c for layer in a.layers for strip in layer.strips for bag in strip.channelbags for c in bag.fcurves]


def camera(lens=35, stop=2.8, focus=None):
    c = bpy.data.cameras.new("cam"); c.lens = lens; c.sensor_width = 36; c.clip_start = .02; c.clip_end = 3000; ob = bpy.data.objects.new("cam", c); bpy.context.collection.objects.link(ob); bpy.context.scene.camera = ob
    c.dof.use_dof = True; c.dof.aperture_fstop = stop; c.dof.aperture_blades = 7; c.dof.focus_object = focus or empty(name="focus"); return ob


def move(cam, *keys, shake=0.0, seed=1):
    """Every key is (frame, where, looking at, lens). One key a frame, so it moves smoothly with a hand on it."""
    last = keys[-1][0]; focus = cam.data.dof.focus_object; n = len(keys)
    def at(f, i):
        for a, (p, q) in enumerate(zip(keys, keys[1:])):
            if f <= q[0]:
                t = max(0, (f - p[0]) / (q[0] - p[0])); t = t * t * (3 - 2 * t) if n < 4 else t
                if isinstance(p[i], (int, float)): return p[i] + (q[i] - p[i]) * t
                return V(p[i]).lerp(V(q[i]), t)
        return V(keys[-1][i]) if not isinstance(keys[-1][i], (int, float)) else keys[-1][i]
    own = focus.name.startswith("focus")
    for f in range(0, last + 1):
        j = V((noise.noise(V((f * .035, seed, 0))), noise.noise(V((f * .035, seed, 5))), noise.noise(V((f * .035, seed, 9))))) * shake
        cam.location = at(f, 1) + j; to = at(f, 2) + j * .4; cam.rotation_mode = 'QUATERNION'; q = (to - cam.location).to_track_quat('-Z', 'Y'); cam.rotation_quaternion = q; cam.data.lens = at(f, 3)
        cam.keyframe_insert("location", frame=f); cam.keyframe_insert("rotation_quaternion", frame=f); cam.data.keyframe_insert("lens", frame=f)
        if own: focus.location = to; focus.keyframe_insert("location", frame=f)
    bpy.context.scene.frame_start, bpy.context.scene.frame_end = 0, last


def fog(density=.02, size=(40, 40, 20), at=(0, 0, 9), colour=(1, 1, 1), lean=.3):
    m = bpy.data.materials.new("fog"); m.use_nodes = True; t = m.node_tree; t.nodes.clear(); v = t.nodes.new("ShaderNodeVolumeScatter"); o = t.nodes.new("ShaderNodeOutputMaterial"); v.inputs["Density"].default_value = density; v.inputs["Color"].default_value = (*colour, 1); v.inputs["Anisotropy"].default_value = lean; t.links.new(v.outputs[0], o.inputs["Volume"])
    ob = box(size, m, at, bevel=0, name="fog"); return ob


def bits(count, where, size, m, seed=3, fall=(0, 0, 0), sway=.0, frames=100):
    """Snow, dust, sparks: `where(random)` gives each one's place; they drift."""
    R = random.Random(seed); me = bpy.data.meshes.new("bit"); bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=1, radius=1); bm.to_mesh(me); bm.free(); me.materials.append(m); out = []
    for _ in range(count):
        ob = bpy.data.objects.new("bit", me); bpy.context.collection.objects.link(ob); p = V(where(R)); s = size * R.uniform(.4, 1.4); ob.scale = (s, s, s); v = V(fall) * R.uniform(.6, 1.4) + V((R.uniform(-1, 1), R.uniform(-1, 1), R.uniform(-.4, .4))) * sway
        ob.location = p; ob.keyframe_insert("location", frame=0); ob.location = p + v * frames / FPS; ob.keyframe_insert("location", frame=frames); out.append(ob)
        for c in curves_of(ob):
            for k in c.keyframe_points: k.interpolation = 'LINEAR'
    return out
