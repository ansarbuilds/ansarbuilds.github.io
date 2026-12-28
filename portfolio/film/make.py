"""blender -b --python film/make.py -- SHOT still 48,80 [width]   a look at some frames
   blender -b --python film/make.py -- SHOT film [from] [to]      every frame, skipping those there"""
import sys, os, time, subprocess; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *; import ride
def low(): # on a battery that is nearly gone: wait to be plugged in
    b = subprocess.run(["pmset", "-g", "batt"], capture_output=True, text=True).stdout; return "Battery Power" in b and int(b.split("%")[0].split()[-1]) < 9
name, mode, *rest = sys.argv[sys.argv.index("--") + 1:]; out = os.environ["SHOTS"]; s = reset(); s.view_settings.exposure = .4; n = ride.END; span = [int(v) for v in rest[0].split(",")] if mode == "still" else (int(rest[0]), int(rest[1]) - 1) if len(rest) > 1 else (0, n - 1); ride.ride(min(span), max(span)); s.frame_start, s.frame_end = 0, n - 1
W = int(rest[1]) if mode == "still" and len(rest) > 1 else 1600; s.render.resolution_x, s.render.resolution_y = W, W * 9 // 16
s.render.engine = 'BLENDER_EEVEE'; e = s.eevee; e.taa_render_samples = 24 if mode == "still" else 28; e.use_raytracing = True; e.ray_tracing_options.resolution_scale = '2'; e.volumetric_tile_size = '4'; e.volumetric_end = 80; e.use_volumetric_shadows = True; e.shadow_pool_size = '1024'; e.shadow_resolution_scale = .6; s.render.use_motion_blur = mode == "film"; s.render.motion_blur_shutter = .5
s.render.image_settings.file_format = 'PNG' if mode == "still" else 'JPEG'; s.render.image_settings.quality = 95; t0 = time.time()
if mode == "still":
    for f in rest[0].split(","): s.frame_set(int(f)); t = time.time(); s.render.filepath = f"{out}/{name}-{int(f):03d}.png"; bpy.ops.render.render(write_still=True); print("FRAME", name, f, round(time.time() - t, 1), "s")
else:
    os.makedirs(f"{out}/{name}", exist_ok=True); a, b = (int(rest[0]), int(rest[1])) if len(rest) > 1 else (0, n)
    for f in range(a, min(b, n)):
        p = f"{out}/{name}/{f:04d}.jpg"
        if os.path.exists(p): continue
        while f % 5 == 0 and low(): time.sleep(30)
        s.frame_set(f); s.render.filepath = p + ".part.jpg"; bpy.ops.render.render(write_still=True); os.replace(p + ".part.jpg", p)
print("DONE", name, n, round(time.time() - t0), "s")
