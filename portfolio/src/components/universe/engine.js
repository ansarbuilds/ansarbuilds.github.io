import { VEILS, WORLDS } from "./worlds";
import { PALETTES } from "./palettes";
import { SHIP } from "./ship";
import { BLAST, BOLT_COUNT, BOLTS, HUNTER, MOTE_COUNT, MOTES, MOTES_VERTEX, TITAN } from "./foes";
import { createMeshes, MESH_SHADERS } from "./meshes";
import { pieces, ROWS, setOf } from "./sets";
import { BADGE_FRAGMENT, EMBLEM_FRAGMENT, EMBLEM_VERTEX, GRAINS, SIDE } from "./emblem";

/* Draws one world at a time, or two while a portal is open between them, into
   a floating-point picture, then adds the glow, the portal's burning edge,
   film tone and grain. Nothing here is a recording: the visitor's own graphics
   chip works out every frame. */

const VERTEX = `#version 300 es
in vec2 aPos; void main(){ gl_Position = vec4(aPos, 0., 1.); }`;
const HEAD = `#version 300 es
precision highp float; out vec4 o; uniform vec2 uRes; uniform sampler2D uA, uB, uGlow, uFlare, uRays, uSoft; uniform float uMix, uT, uGain, uRush, uKeep, uFocus, uExpose;
`;
// Four soft taps, used on the way down and on the way up.
const DOWN = `${HEAD}void main(){ vec2 uv = gl_FragCoord.xy / uRes, e = .5 / uRes; vec3 c = texture(uA, uv).rgb * 4.;
  c += texture(uA, uv + e).rgb + texture(uA, uv - e).rgb + texture(uA, uv + vec2(e.x, -e.y)).rgb + texture(uA, uv + vec2(-e.x, e.y)).rgb; c /= 8.;
  if (uGain > 0.) { float l = max(c.r, max(c.g, c.b)); c *= smoothstep(.45, 1.6, l); c = min(c, 9.); } o = vec4(c, 1.); }`;
const UP = `${HEAD}void main(){ vec2 uv = gl_FragCoord.xy / uRes, e = 1. / uRes; vec3 c = vec3(0);
  c += texture(uA, uv + vec2(-e.x * 2., 0.)).rgb + texture(uA, uv + vec2(e.x * 2., 0.)).rgb + texture(uA, uv + vec2(0., e.y * 2.)).rgb + texture(uA, uv - vec2(0., e.y * 2.)).rgb;
  c += 2. * (texture(uA, uv + e).rgb + texture(uA, uv - e).rgb + texture(uA, uv + vec2(e.x, -e.y)).rgb + texture(uA, uv + vec2(-e.x, e.y)).rgb); o = vec4(c / 12. * .85 + texture(uB, uv).rgb, 1.); }`;
// Each frame is taken from a slightly different spot inside the pixel and laid
// over the ones before, which smooths edges and gives motion a real shutter.
// The past is only trusted where it looks like the present.
const SETTLE = `${HEAD}vec3 tame(vec3 c){ return c / (1. + max(c.r, max(c.g, c.b))); } vec3 free(vec3 c){ return c / max(1. - max(c.r, max(c.g, c.b)), .012); }
void main(){ ivec2 at = ivec2(gl_FragCoord.xy), top = ivec2(uRes) - 1; vec4 now = texelFetch(uA, at, 0); if (any(isnan(now.rgb))) now.rgb = vec3(0); vec3 c = tame(now.rgb), m = vec3(0), s = vec3(0);
  m = c; s = c * c; for (int i = 0; i < 4; i++) { vec3 k = tame(texelFetch(uA, clamp(at + ivec2(i < 2 ? i * 2 - 1 : 0, i < 2 ? 0 : i * 2 - 5), ivec2(0), top), 0).rgb); if (any(isnan(k))) k = c; m += k; s += k * k; } m /= 5.; s = sqrt(max(s / 5. - m * m, 0.)) * 1.3;
  vec3 was = tame(texelFetch(uB, at, 0).rgb); if (any(isnan(was))) was = c; if (uKeep < 2.) was = clamp(was, m - s, m + s); else c = clamp(c, 0., 1.); o = vec4(free(mix(c, was, uKeep < 2. ? uKeep : uKeep - 2.)), now.a); }`;
// The worlds are worked out small, each frame from slightly different spots
// (uJit), then laid out at full size here with a sharp cubic; SETTLE adds the
// frames up, so detail finer than any one of them comes back.
const TAME = `${HEAD}void main(){ vec4 c = texelFetch(uA, ivec2(gl_FragCoord.xy), 0); if (any(isnan(c.rgb))) c.rgb = vec3(0); o = vec4(c.rgb / (1. + max(c.r, max(c.g, c.b))), c.a); }`;
const GROW = `${HEAD}uniform vec2 uJit, uLow; void main(){ vec2 at = gl_FragCoord.xy / uRes * uLow - uJit, i = floor(at - .5) + .5, f = at - i, w0 = f * (-.5 + f * (1. - .5 * f)), w1 = 1. + f * f * (-2.5 + 1.5 * f), w3 = f * f * (-.5 + .5 * f), w2 = 1. - w0 - w1 - w3, w12 = w1 + w2, p0 = (i - 1.) / uLow, p3 = (i + 2.) / uLow, p12 = (i + w2 / w12) / uLow;
  vec4 mid = texture(uA, p12); vec3 c = mid.rgb * w12.x * w12.y; float w = w12.x * w12.y; c += texture(uA, vec2(p12.x, p0.y)).rgb * w12.x * w0.y + texture(uA, vec2(p0.x, p12.y)).rgb * w0.x * w12.y + texture(uA, vec2(p3.x, p12.y)).rgb * w3.x * w12.y + texture(uA, vec2(p12.x, p3.y)).rgb * w12.x * w3.y; w += w12.x * (w0.y + w3.y) + w12.y * (w0.x + w3.x); c /= w;
  ivec2 q = ivec2(i), top = ivec2(uLow) - 1; vec3 k0 = texelFetch(uA, clamp(q, ivec2(0), top), 0).rgb, k1 = texelFetch(uA, clamp(q + ivec2(1, 0), ivec2(0), top), 0).rgb, k2 = texelFetch(uA, clamp(q + ivec2(0, 1), ivec2(0), top), 0).rgb, k3 = texelFetch(uA, clamp(q + 1, ivec2(0), top), 0).rgb;
  c = clamp(c, min(min(k0, k1), min(k2, k3)), max(max(k0, k1), max(k2, k3))); o = vec4(c / max(1. - max(c.r, max(c.g, c.b)), .012), mid.a); }`;
// Something soft drawn small, over the full-size picture.
const LAY = `${HEAD}uniform vec2 uJit, uLow; void main(){ o = texture(uA, gl_FragCoord.xy / uRes - uJit / uLow); }`;
// Bright lights smear sideways, as they do through a cinema lens.
const SMEAR = `${HEAD}void main(){ vec2 uv = gl_FragCoord.xy / uRes; vec3 c = vec3(0); for (int i = -14; i <= 14; i++) { float x = float(i) * .66; c += max(texture(uA, uv + vec2(x * .030, 0.)).rgb - .55, 0.) * exp(-abs(x) * .30) * .66; } o = vec4(c, 1.); }`;
// Depth of field: whatever is much nearer than the subject melts into discs.
const LENS = `${HEAD}float blur(float near){ return clamp((near - 1. / uFocus) * 2.1 - .16, 0., 1.); }
void main(){ vec2 uv = gl_FragCoord.xy / uRes; vec4 c = texture(uA, uv); float R = uRes.y * .017, own = blur(c.a), w = 1.; vec3 s = c.rgb; float a = 0.;
  for (int i = 1; i < 23; i++) { a += 2.39996; float r = sqrt(float(i) / 22.); vec4 k = texture(uA, uv + vec2(cos(a), sin(a)) * r * R / uRes); float g = smoothstep(r - .12, r + .12, max(blur(k.a), 0.)) * step(.02, blur(k.a)); g *= 1. + min(dot(k.rgb, vec3(.33)), 4.) * .5; s += k.rgb * g; w += g; } o = vec4(s / w, max(own, clamp((w - 1.) / 9., 0., 1.))); }`;
// Shafts of light. The corner shader finds the middle of the brightest part of
// the picture, and every pixel then looks towards it for light in the way.
const SUN = `#version 300 es
in vec2 aPos; uniform sampler2D uB; flat out vec3 sun; void main(){ vec3 s = vec3(0); for (int y = 0; y < 9; y++) for (int x = 0; x < 15; x++) { vec2 u = (vec2(x, y) + .5) / vec2(15., 9.); vec3 c = min(textureLod(uB, u, 0.).rgb, 4.); float l = dot(c, vec3(.33)); l *= l; s += vec3(u, 1.) * l; } sun = vec3(s.xy / max(s.z, 1e-4), clamp(s.z * .12, 0., 1.)); gl_Position = vec4(aPos, 0., 1.); }`;
const RAYS = `${HEAD}flat in vec3 sun; void main(){ vec2 uv = gl_FragCoord.xy / uRes, d = (sun.xy - uv) * .80 / 28.; vec3 c = vec3(0); float k = 1., j = fract(52.9829189 * fract(dot(gl_FragCoord.xy, vec2(.06711056, .00583715)))); uv += d * j; for (int i = 0; i < 28; i++) { c += min(texture(uA, uv).rgb, 3.) * k; k *= .945; uv += d; } o = vec4(c / 28. * sun.z, 1.); }`;
const FINISH = `${HEAD}uniform vec3 uShade, uGlint, uStreak; uniform float uDepth;
float h(vec2 p){ p = fract(p * vec2(123.34, 456.21)); p += dot(p, p + 45.32); return fract(p.x * p.y); }
float n(vec2 p){ vec2 i = floor(p), f = p - i; f = f*f*(3. - 2.*f); return mix(mix(h(i), h(i + vec2(1,0)), f.x), mix(h(i + vec2(0,1)), h(i + vec2(1,1)), f.x), f.y); }
vec3 film(vec3 x){ return clamp((x * (2.51 * x + .03)) / (x * (2.43 * x + .59) + .14), 0., 1.); }
void main(){ vec2 uv = gl_FragCoord.xy / uRes, p = (uv - .5) * vec2(uRes.x / uRes.y, 1.); vec3 c; float r = length(p), fr = .0016 * dot(p, p); vec2 off = (uv - .5) * fr * 1.6;
  if (uMix > 0.) { float a = atan(p.y, p.x), wob = (n(vec2(a * 3. + 20., uT * 3.)) - .5) * .05 + (n(vec2(a * 11. + 60., uT * 6.)) - .5) * .022, R = uMix * uMix * 1.35, d = r + wob * smoothstep(0., .2, R) - R;
    vec2 pull = normalize(p + 1e-4) / vec2(uRes.x / uRes.y, 1.) * .09 * exp(-abs(d) * 9.); vec3 A = texture(uA, .5 + (uv - .5) * (1. - uMix * .35) - pull).rgb, B = texture(uB, .5 + (uv - .5) * (1.35 - .35 * uMix) + pull * .7).rgb; c = d < 0. ? B : A;
    float spark = pow(n(vec2(a * 70., r * 20. - uT * 15.)), 13.) * 60. * exp(-abs(d - .03) * 20.); vec3 fire = vec3(1.,.50,.16);
    c += (fire * .010 / (abs(d) + .004) + mix(fire, vec3(1.,.9,.7), .4) * spark) * smoothstep(0., .08, uMix) * smoothstep(1., .72, uMix) * 1.5; }
  else c = vec3(texture(uA, uv + off).r, texture(uA, uv).g, texture(uA, uv - off).b);
  if (uMix == 0.) { vec4 soft = texture(uSoft, uv); c = mix(c, soft.rgb, smoothstep(.04, .30, soft.a)); }
  // Speed pulls the picture outwards.
  if (uRush > .04 && uMix == 0.) { for (int i = 1; i < 8; i++) c += texture(uA, uv - (uv - .5) * uRush * .05 * float(i) / 7. * smoothstep(.05, .6, r)).rgb; c /= 8.; }
  c += texture(uFlare, uv).rgb * uStreak * .075;
  c += texture(uGlow, uv).rgb * .27 + texture(uRays, uv).rgb * .85 / (1. + 2. * uRush); c *= 1. - .34 * smoothstep(.35, 1.1, r); c = pow(film(c * .92 * uExpose), vec3(.90));
  // The grade: shadows and highlights each lean towards the world's palette.
  float lum = dot(c, vec3(.2126, .7152, .0722)); c = clamp(mix(vec3(lum), c, uDepth) * mix(uShade, uGlint, smoothstep(.04, .62, lum)), 0., 1.); c += (h(gl_FragCoord.xy + fract(uT) * 91.) - .5) * .034; o = vec4(c, 1.); }`;

const LEVELS = 5;
// Worlds that cost the most are worked out a little smaller.
const HEAVY = { hedwig: 0.86 };
// Where inside the pixel each frame is taken from: 8 evenly spread spots.
const SPOTS = [[0, -0.17], [-0.25, 0.17], [0.25, -0.39], [-0.38, -0.06], [0.13, 0.28], [-0.13, -0.28], [0.38, 0.06], [-0.44, 0.39]];
const set = (gl, at, values) => { for (const [key, value] of Object.entries(values)) if (!Array.isArray(value)) gl.uniform1f(at[key], value); else if (value.length === 3) gl.uniform3f(at[key], ...value); else gl.uniform2f(at[key], ...value); };
const UNIFORMS = ["uRes", "uLow", "uLook", "uJit", "uKeep", "uFocus", "uRays", "uSoft", "uAt", "uTurn", "uKey", "uLamp", "uFire", "uBare", "uFar", "uBoost", "uSize", "uShade", "uGlint", "uStreak", "uDepth", "uT", "uIn", "uGo", "uA", "uB", "uGlow", "uFlare", "uRush", "uExpose", "uBreak", "uAge", "uHeat", "uCount", "uLine", "uTint", "uWide", "uForm", "uGone", "uMix", "uGain"];

// `changed` hears when a modelled craft has arrived (meshes.js).
export function createUniverse(canvas, changed) {
  const gl = canvas.getContext("webgl2", { antialias: false, alpha: false, depth: false, powerPreference: "high-performance" });
  if (!gl) return null;
  const deep = gl.getExtension("EXT_color_buffer_float") || gl.getExtension("EXT_color_buffer_half_float");
  const later = gl.getExtension("KHR_parallel_shader_compile");
  const info = gl.getExtension("WEBGL_debug_renderer_info");
  const chip = String(gl.getParameter(info ? info.UNMASKED_RENDERER_WEBGL : gl.RENDERER)), phone = window.matchMedia("(max-width: 700px)").matches;
  const programs = {};

  const start = (name, source, vertex = VERTEX) => {
    const program = gl.createProgram();
    const shaders = [[gl.VERTEX_SHADER, vertex], [gl.FRAGMENT_SHADER, source]].map(([type, text]) => {
      const shader = gl.createShader(type);
      gl.shaderSource(shader, text); gl.compileShader(shader); gl.attachShader(program, shader);
      return shader;
    });
    gl.bindAttribLocation(program, 0, "aPos");
    gl.linkProgram(program);
    programs[name] = { program, shaders, ready: false };
  };
  // Compiling is slow, so it runs off the main thread where the browser can.
  const ready = (name, wait) => {
    const it = programs[name];
    if (it.ready || it.failed) return it.ready;
    if (!wait && later && !gl.getProgramParameter(it.program, later.COMPLETION_STATUS_KHR)) return false;
    if (!gl.getProgramParameter(it.program, gl.LINK_STATUS)) { console.warn(`universe: ${name}`, gl.getShaderInfoLog(it.shaders[1])); it.failed = true; return false; }
    it.at = Object.fromEntries(UNIFORMS.map((u) => [u, gl.getUniformLocation(it.program, u)]));
    it.ready = true;
    return true;
  };

  gl.bindBuffer(gl.ARRAY_BUFFER, gl.createBuffer());
  gl.bufferData(gl.ARRAY_BUFFER, new Float32Array([-1, -1, 3, -1, -1, 3]), gl.STATIC_DRAW);
  gl.enableVertexAttribArray(0); gl.vertexAttribPointer(0, 2, gl.FLOAT, false, 0, 0);

  const target = () => ({ tex: gl.createTexture(), fbo: gl.createFramebuffer(), w: 0, h: 0 });
  const fit = (t, w, h) => {
    if (t.w === w && t.h === h) return;
    Object.assign(t, { w, h });
    gl.bindTexture(gl.TEXTURE_2D, t.tex);
    if (deep) gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA16F, w, h, 0, gl.RGBA, gl.HALF_FLOAT, null);
    else gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA8, w, h, 0, gl.RGBA, gl.UNSIGNED_BYTE, null);
    for (const [key, value] of [[gl.TEXTURE_MIN_FILTER, gl.LINEAR], [gl.TEXTURE_MAG_FILTER, gl.LINEAR], [gl.TEXTURE_WRAP_S, gl.MIRRORED_REPEAT], [gl.TEXTURE_WRAP_T, gl.MIRRORED_REPEAT]]) gl.texParameteri(gl.TEXTURE_2D, key, value);
    gl.bindFramebuffer(gl.FRAMEBUFFER, t.fbo);
    gl.framebufferTexture2D(gl.FRAMEBUFFER, gl.COLOR_ATTACHMENT0, gl.TEXTURE_2D, t.tex, 0);
    if (t.deep) meshes.depth(t);
  };
  const wet = target(), sceneA = target(), sceneB = target(), large = target(), tamed = target(), smear = target(), shafts = target(), room = target(), clean = target(), soft = target(), rays = target(), past = [target(), target()];
  const plain = /swiftshader|llvmpipe|software|basic render/i.test(chip), meshes = plain || !window.DecompressionStream || navigator.connection?.saveData ? null : createMeshes(gl, programs, phone, changed), rows = phone ? ROWS.small : ROWS.full;
  let part = 1, turn = 0, count = 0, fresh = true;
  const down = Array.from({ length: LEVELS }, target), up = Array.from({ length: LEVELS - 1 }, target);

  const pass = (name, to, values, textures = {}) => {
    const { program, at } = programs[name];
    gl.useProgram(program);
    const w = to ? to.w : canvas.width, h = to ? to.h : canvas.height;
    gl.bindFramebuffer(gl.FRAMEBUFFER, to ? to.fbo : null); gl.viewport(0, 0, w, h);
    gl.uniform2f(at.uRes, w, h);
    Object.entries(textures).forEach(([key, t], i) => { gl.activeTexture(gl.TEXTURE0 + i); gl.bindTexture(gl.TEXTURE_2D, t.tex); gl.uniform1i(at[key], i); });
    set(gl, at, values);
    gl.drawArrays(gl.TRIANGLES, 0, 3);
  };

  for (const [name, source] of [["down", DOWN], ["up", UP], ["finish", FINISH], ["settle", SETTLE], ["lens", LENS], ["tame", TAME], ["grow", GROW], ["smear", SMEAR], ["lay", LAY]]) start(name, source);
  start("rays", RAYS, SUN); start("ship", SHIP);
  start("emblem", EMBLEM_FRAGMENT, EMBLEM_VERTEX); start("badge", BADGE_FRAGMENT);
  const emblems = {};
  let seen = 0;
  // Lays something over the picture. Alpha holds 1/depth, and whatever is laid
  // on top is what the camera focuses on, so it goes to 0.
  const over = () => { gl.enable(gl.BLEND); gl.blendFuncSeparate(gl.ONE, gl.ONE_MINUS_SRC_ALPHA, gl.ZERO, gl.ONE_MINUS_SRC_ALPHA); };
  // What polished things reflect: the picture so far, small, with every blur of it.
  const mirror = (from) => {
    gl.activeTexture(gl.TEXTURE0); fit(room, 256, 128); pass("down", room, { uGain: 0 }, { uA: from });
    gl.bindTexture(gl.TEXTURE_2D, room.tex); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, gl.LINEAR_MIPMAP_LINEAR); gl.generateMipmap(gl.TEXTURE_2D);
  };
  // The part of the picture a craft can touch: its hull, and its exhaust.
  const trim = (to, { kind, uAt: [x, y, z], uTurn: [yaw, pitch], uSize, uBoost = 0 }, jit) => {
    if (kind === "titan") return true;
    const tail = kind === "hunter" ? 0.6 : 1.5 + 2.2 * uBoost, ahead = [-Math.sin(yaw) * Math.cos(pitch), -Math.sin(pitch), Math.cos(yaw) * Math.cos(pitch)], box = [9, 9, -9, -9];
    for (let i = 0; i < (kind === "blast" ? 1 : 9); i++) {
      const k = i ? -(0.5 + tail * (i / 8)) * uSize : 0, R = (kind === "blast" ? 3.7 : i ? 0.75 : 2) * uSize, at = [x + ahead[0] * k, y + ahead[1] * k, z + ahead[2] * k], near = at[2] - R;
      if (near < 0.25) { if (at[2] + R < 0) continue; return true; }
      for (const n of [0, 1]) { const v = at[n], lo = (v - R) / (v - R < 0 ? near : at[2] + R) / 0.72, hi = (v + R) / (v + R > 0 ? near : at[2] + R) / 0.72; box[n] = Math.min(box[n], lo); box[n + 2] = Math.max(box[n + 2], hi); }
    }
    const px = (v, n) => (v * to.h + (n ? to.h : to.w)) / 2 - jit[n], l = Math.max(0, Math.floor(px(box[0], 0)) - 2), b = Math.max(0, Math.floor(px(box[1], 1)) - 2), r = Math.min(to.w, Math.ceil(px(box[2], 0)) + 2), t = Math.min(to.h, Math.ceil(px(box[3], 1)) + 2);
    if (r <= l || t <= b) return false;
    gl.enable(gl.SCISSOR_TEST); gl.scissor(l, b, r - l, t - b); return true;
  };
  const craft = (to, ships, shared) => {
    if (!ships?.length) return;
    mirror(to);
    const cast = ships.map((it) => ({ ...it })); let deepened = false;
    meshes?.plan(cast);
    for (const it of cast) {
      const { kind = "ship", ...pose } = it, model = it.back && meshes.has(kind);
      if (!trim(to, it, shared.uJit)) continue;
      // The stand-in, until the modelled one is all there.
      if (!(model >= 1) && programs[kind] && ready(kind)) { over(); pass(kind, to, { ...shared, ...pose }, { uA: room }); }
      gl.disable(gl.SCISSOR_TEST);
      if (model) { if (!deepened) { meshes.clear(to); deepened = true; } trim(to, it, shared.uJit); meshes.draw(to, it, room, shared); gl.disable(gl.SCISSOR_TEST); }
    }
    gl.disable(gl.BLEND);
  };
  // Shots: { from, to, tint, wide } in the camera's space, cut off at the lens.
  const fire = (to, bolts) => {
    if (!bolts?.length || !programs.bolts || !ready("bolts")) return;
    const { program, at } = programs.bolts, line = [], tint = [], wide = [];
    for (const { from, to: end, tint: [r, g, b], wide: w = 0.03, power = 1 } of bolts) {
      if (from[2] < 0.2 && end[2] < 0.2) continue;
      const clip = (a, b_) => { if (a[2] >= 0.2) return a; const k = (0.2 - a[2]) / (b_[2] - a[2]); return a.map((v, i) => v + (b_[i] - v) * k); }, ends = [clip(from, end), clip(end, from)];
      if (line.length === BOLT_COUNT * 4) break;
      for (const p of ends) line.push(p[0] / p[2] / 0.72, p[1] / p[2] / 0.72);
      wide.push(...ends.map((p) => w / p[2] / 0.72)); tint.push(r, g, b, power);
    }
    if (!line.length) return;
    gl.useProgram(program); gl.bindFramebuffer(gl.FRAMEBUFFER, to.fbo); gl.viewport(0, 0, to.w, to.h);
    gl.uniform2f(at.uRes, to.w, to.h); gl.uniform1i(at.uCount, line.length / 4); gl.uniform4fv(at.uLine, line); gl.uniform4fv(at.uTint, tint); gl.uniform2fv(at.uWide, wide);
    over(); gl.drawArrays(gl.TRIANGLES, 0, 3); gl.disable(gl.BLEND);
  };

  const lights = (to, motes, uT) => {
    if (!motes || !programs.motes || !ready("motes")) return;
    const { program, at } = programs.motes;
    gl.useProgram(program); gl.bindFramebuffer(gl.FRAMEBUFFER, to.fbo); gl.viewport(0, 0, to.w, to.h);
    gl.uniform2f(at.uRes, to.w, to.h); set(gl, at, { ...motes, uT });
    over(); gl.drawArrays(gl.POINTS, 0, MOTE_COUNT); gl.disable(gl.BLEND);
  };

  const grains = (name, to, values) => {
    if (!emblems[name] || !ready("emblem")) return;
    const { program, at } = programs.emblem;
    gl.useProgram(program); gl.bindFramebuffer(gl.FRAMEBUFFER, to.fbo); gl.viewport(0, 0, to.w, to.h);
    gl.activeTexture(gl.TEXTURE0); gl.bindTexture(gl.TEXTURE_2D, emblems[name].small); gl.uniform1i(at.uA, 0);
    gl.uniform2f(at.uRes, to.w, to.h);
    set(gl, at, values);
    over(); gl.drawArrays(gl.POINTS, 0, GRAINS);
    if (values.uForm > 0.7 && values.uGone < 0.6 && ready("badge")) pass("badge", to, values, { uA: emblems[name].large, uB: room });
    gl.disable(gl.BLEND);
  };

  return {
    // Reads an icon into a small texture the grains look themselves up in.
    emblem(name, [src, zoom]) {
      if (name in emblems) return;
      emblems[name] = null;
      const image = new Image();
      image.onload = () => {
        if (gl.isContextLost()) return;
        // Small for the grains, one pixel each, and large for the slab they become.
        const plate = (side, fine) => {
          const small = Object.assign(document.createElement("canvas"), { width: side, height: side });
          const pen = small.getContext("2d"), pad = side * (zoom - 1) / 2;
          pen.beginPath(); if (!fine) pen.roundRect(0, 0, side, side, side * 0.21); else pen.rect(0, 0, side, side); pen.clip();
          pen.drawImage(image, -pad, -pad, side + pad * 2, side + pad * 2);
          const tex = gl.createTexture();
          gl.activeTexture(gl.TEXTURE0); gl.bindTexture(gl.TEXTURE_2D, tex);
          gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA8, gl.RGBA, gl.UNSIGNED_BYTE, small);
          gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, fine ? gl.LINEAR_MIPMAP_LINEAR : gl.NEAREST); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MAG_FILTER, fine ? gl.LINEAR : gl.NEAREST);
          for (const wrap of [gl.TEXTURE_WRAP_S, gl.TEXTURE_WRAP_T]) gl.texParameteri(gl.TEXTURE_2D, wrap, gl.CLAMP_TO_EDGE);
          if (fine) gl.generateMipmap(gl.TEXTURE_2D);
          return fine ? { tex } : tex;
        };
        emblems[name] = { small: plate(SIDE), large: plate(512, true) };
      };
      image.src = src;
    },
    // The modelled crafts, asked for once there is a picture to put them in.
    dress(...kinds) { if (!meshes) return; for (const [name, [source, vertex]] of Object.entries(MESH_SHADERS)) if (!programs[name]) start(name, source, vertex); kinds.forEach(meshes.fetch); },
    // What these worlds are built of.
    built: (worlds) => [...new Set(worlds.map(setOf).filter(Boolean))],
    dressed: (...kinds) => !meshes || kinds.every(meshes.settled),
    load(name) { if (programs[name]) return; start(name, WORLDS[name]); if (VEILS[name] && meshes) start(`${name}Veil`, VEILS[name]); },
    // The other side (foes.js): asked for only by a page that has a fight in it.
    arm() { for (const [name, source] of [["bolts", BOLTS], ["hunter", HUNTER], ["blast", BLAST], ["titan", TITAN]]) if (!programs[name]) start(name, source); if (!programs.motes) start("motes", MOTES, MOTES_VERTEX); },
    armed: () => ["ship", "bolts", "hunter", "blast", "titan"].every((n) => programs[n] && (ready(n) || programs[n].failed)),
    ready: (name, wait) => ready(name, wait) && ["down", "up", "finish", "settle", "lens", "rays", "tame", "grow", "smear", "lay"].every((n) => ready(n, true)),
    // `w` x `h` is the picture. The worlds, most of the work, are worked out at
    // `share` of that; ships, emblems and lights are drawn at the full size.
    size(w, h, share = 1) { if (canvas.width !== w || canvas.height !== h) { canvas.width = w; canvas.height = h; } part = share; },
    // `ship` holds the crafts in this world and in the next, furthest first
    // (flight.js), and `shake` moves the whole picture by a share of its height.
    // Things in `ship` may also be a `kind` from foes.js. `cut` starts a new shot.
    // `samples` above 1 takes that many exposures of one instant, for a still.
    draw({ world, next, mix, time, look, arrive = [0, 0], go = 0, rush = 0, grain, ship = [], shake = [0, 0], samples = 1, bolts, motes, cut = false, expose = 1 }) {
      const t = performance.now(); meshes?.step(Math.min(t - seen, 60) / 900, cut || next || samples > 1); seen = t;
      const { width: W, height: H } = canvas, share = part * (HEAVY[world] || 1) * (next ? 0.84 : ship[0]?.some((it) => it.kind === "titan") && !(meshes?.has("titan") >= 1) ? 0.9 : 1), w = Math.max(2, Math.round(W * share)), h = Math.max(2, Math.round(H * share));
      // Modelled, the colossus is drawn sharp, with the soft fire laid over it.
      const giant = ship[0]?.some((it) => it.kind === "titan") && meshes?.has("titan") >= 1, far = (it) => it.kind === "titan" || it.kind === "blast", shown = (name) => (setOf(name) && ready(name) && (!VEILS[name] || ready(`${name}Veil`)) && meshes?.has(setOf(name))) || 0, bare = (name) => (shown(name) >= 1 ? 1 : shown(name) > 0 ? 0.25 : 0), world_ = (to, name, uIn, uGo, uJit) => { gl.activeTexture(gl.TEXTURE0); fit(to, w, h); const street = setOf(name) === "city"; if (street) puddle(name, uIn, uGo, uJit); pass(name, to, { uT: time, uLook: look, uIn, uGo, uJit, uBare: bare(name), uFar: rows }, street ? { uA: wet } : {}); };
      // The city upside down and small, for the wet street to mirror.
      const puddle = (name, arrive_, go_, [x, y]) => {
        fit(wet, Math.max(2, w >> 1), Math.max(2, h >> 1)); if (bare(name) < 1) return; gl.bindFramebuffer(gl.FRAMEBUFFER, wet.fbo); gl.clearColor(0.05, 0.035, 0.085, 1); gl.clear(gl.COLOR_BUFFER_BIT);
        meshes.build(wet, pieces(name, { time, look, arrive: arrive_, go: go_, wide: W / H, rows: Math.min(rows, 14) }).filter((it) => it.group < 8), room, null, { uT: time, uJit: [x / 2, y / 2], flip: true });
      };
      // The modelled stations of a world, over the picture of it. `deep` is the
      // world again: its depth says what the sea or a hill hides.
      const stand = (to, name, arrive_, go_, uJit) => { if (!shown(name)) return; const sea = setOf(name) === "ring"; mirror(to); if (sea) { fit(tamed, w, h); if (to !== large) pass("tame", tamed, {}, { uA: to }); }
        meshes.build(to, pieces(name, { time, look, arrive: arrive_, go: go_, wide: W / H, rows }), room, sea ? tamed : null, { uT: time, uJit });
        if (VEILS[name]) { gl.enable(gl.BLEND); gl.blendFunc(gl.ONE, gl.ONE); pass(`${name}Veil`, to, { uT: time, uLook: look, uIn: arrive_, uGo: go_, uJit, uBare: 1 }); gl.disable(gl.BLEND); } };
      const lay = (to, cast, uJit) => craft(to, cast, { uT: time, uJit });
      if (cut || past[0].w !== W || past[0].h !== H) fresh = true;
      let main = sceneA;
      for (let n = 0; n < samples; n++) {
        const at = SPOTS[count++ % SPOTS.length], spot = at.map((v, i) => v + shake[i] * h);
        world_(sceneA, world, arrive[0], next ? 0 : go, spot);
        if (next) {
          // A portal is over in a second, and all of it is moving.
          stand(sceneA, world, arrive[0], 0, spot); lay(sceneA, ship[0], spot); fire(sceneA, bolts); lights(sceneA, motes, time);
          world_(sceneB, next, arrive[1], 0, spot); stand(sceneB, next, arrive[1], 0, spot); lay(sceneB, ship[1], spot);
          if (grain) grains(grain.name, sceneB, { uT: time, uLook: look, uJit: spot, uForm: grain.form, uGone: grain.gone });
          fresh = true; continue;
        }
        // What is huge or soft goes in with the world; the rest is drawn sharp.
        if (!giant) lay(sceneA, ship[0]?.filter(far), spot);
        gl.activeTexture(gl.TEXTURE0); past.forEach((t) => fit(t, W, H)); fit(large, W, H);
        fit(tamed, w, h); pass("tame", tamed, {}, { uA: sceneA });
        pass("grow", large, { uJit: at, uLow: [w, h] }, { uA: tamed });
        const fine = at.map((v, i) => v + shake[i] * H);
        stand(large, world, arrive[0], go, fine);
        if (giant) {
          const fires = ship[0].filter((it) => it.kind === "blast"); lay(large, ship[0].filter((it) => it.kind === "titan"), fine);
          if (fires.length) {
            gl.activeTexture(gl.TEXTURE0); fit(soft, w, h); gl.bindFramebuffer(gl.FRAMEBUFFER, soft.fbo); gl.clearColor(0, 0, 0, 1); gl.clear(gl.COLOR_BUFFER_BIT);
            lay(soft, fires, spot); gl.enable(gl.BLEND); gl.blendFuncSeparate(gl.ONE, gl.SRC_ALPHA, gl.ZERO, gl.SRC_ALPHA); pass("lay", large, { uJit: at, uLow: [w, h] }, { uA: soft }); gl.disable(gl.BLEND);
          }
        }
        lay(large, ship[0]?.filter((it) => !far(it)), fine); fire(large, bolts); lights(large, motes, time);
        if (grain) grains(grain.name, large, { uT: time, uLook: look, uJit: fine, uForm: grain.form, uGone: grain.gone });
        const from = past[turn], to = past[turn = 1 - turn];
        pass("settle", to, { uKeep: samples > 1 ? 2 + n / (n + 1) : fresh ? 0 : 0.86 }, { uA: large, uB: from });
        fresh = false; main = to;
      }
      if (!next) { gl.activeTexture(gl.TEXTURE0); fit(clean, w >> 1, h >> 1); pass("lens", clean, { uFocus: 7 }, { uA: main }); }
      let from = next && mix > 0.55 ? sceneB : main;
      gl.activeTexture(gl.TEXTURE0);
      down.forEach((t, i) => { fit(t, Math.max(2, w >> (i + 1)), Math.max(2, h >> (i + 1))); });
      up.forEach((t, i) => { fit(t, down[i].w, down[i].h); });
      down.forEach((t, i) => { pass("down", t, { uGain: i === 0 ? 1 : 0 }, { uA: from }); from = t; });
      fit(rays, down[1].w, down[1].h); pass("rays", rays, { uT: time }, { uA: down[1], uB: down[3] }); fit(shafts, down[2].w, down[2].h); pass("down", shafts, { uGain: 0 }, { uA: rays });
      fit(smear, down[2].w, down[2].h); pass("smear", smear, {}, { uA: down[2] });
      for (let i = LEVELS - 2; i >= 0; i--) { pass("up", up[i], {}, { uA: from, uB: down[i] }); from = up[i]; }
      const p = PALETTES[world], q = PALETTES[next || world], blend = (key) => (Array.isArray(p[key]) ? p[key].map((v, i) => v + (q[key][i] - v) * (next ? mix : 0)) : p[key] + (q[key] - p[key]) * (next ? mix : 0));
      pass("finish", null, { uShade: blend("shade"), uGlint: blend("glint"), uStreak: blend("streak"), uDepth: blend("depth"), uT: time, uExpose: expose, uRush: rush, uMix: next ? Math.max(mix, 0.0001) : 0 }, { uA: main, uB: next ? sceneB : main, uGlow: from, uFlare: smear, uRays: shafts, uSoft: clean });
    },
    software: plain,
    free: () => gl.getExtension("WEBGL_lose_context")?.loseContext(),
    lost: () => gl.isContextLost(),
  };
}
