/* The worlds that play behind the site. Each is one GLSL function,
   `vec3 world(vec2 p)`, given the pixel (p.y from -1 to 1) and returning light
   with no upper limit; engine.js adds glow, tone and the portals between them.
   uT is travel time: it always runs, and scrolling hurries it. uIn falls from
   1 to 0 as the camera arrives, and uGo is how far the section has scrolled
   past, -1 to 1. Each world also leaves in Z how far off the thing it hit is;
   engine.js focuses by it, and keeps it as 1/Z so that 0 means far away. */

const COMMON = `#version 300 es
precision highp float;
uniform vec2 uRes, uLook, uJit; // uBare leaves out what is modelled instead (sets.js).
uniform float uT, uIn, uGo, uBare, uFar; out vec4 o; float Z = 99.;
`;
export const BASICS = `
#define PI 3.14159265
mat2 rot(float a){ float c = cos(a), s = sin(a); return mat2(c, -s, s, c); }
float h1(float n){ return fract(sin(n * 127.1) * 43758.5453); }
float h2(vec2 p){ p = fract(p * vec2(123.34, 456.21)); p += dot(p, p + 45.32); return fract(p.x * p.y); }
float h3(vec3 p){ p = fract(p * .1031); p += dot(p, p.zyx + 31.32); return fract((p.x + p.y) * p.z); }
float n2(vec2 p){ vec2 i = floor(p), f = p - i; f = f*f*(3. - 2.*f);
  return mix(mix(h2(i), h2(i + vec2(1,0)), f.x), mix(h2(i + vec2(0,1)), h2(i + vec2(1,1)), f.x), f.y); }
float n3(vec3 p){ vec3 i = floor(p), f = p - i; f = f*f*(3. - 2.*f);
  return mix(mix(mix(h3(i), h3(i + vec3(1,0,0)), f.x), mix(h3(i + vec3(0,1,0)), h3(i + vec3(1,1,0)), f.x), f.y),
             mix(mix(h3(i + vec3(0,0,1)), h3(i + vec3(1,0,1)), f.x), mix(h3(i + vec3(0,1,1)), h3(i + vec3(1,1,1)), f.x), f.y), f.z); }
float fbm(vec2 p){ float a = .5, s = 0.; for (int i = 0; i < 5; i++) { s += a * n2(p); p = rot(.6) * p * 2.03 + 7.1; a *= .5; } return s; }
float fbm3(vec3 p){ float a = .5, s = 0.; for (int i = 0; i < 4; i++) { s += a * n3(p); p = p * 2.03 + 3.1; a *= .5; } return s; }
vec3 stars(vec3 d){ vec3 c = vec3(0);
  for (int i = 0; i < 3; i++) { vec3 q = d * (38. + 34. * float(i)), id = floor(q), f = fract(q) - .5; float h = h3(id + float(i) * 17.);
    vec3 off = (vec3(h3(id + 1.7), h3(id + 5.2), h3(id + 9.4)) - .5) * .6; float s = smoothstep(.13, 0., length(f - off)) * step(.93, h);
    c += s * mix(vec3(.6,.75,1.), vec3(1.,.8,.6), h3(id + 2.2)) * (.5 + 3. * pow(h3(id + 7.7), 6.)) * (.7 + .3 * sin(uT * 2. + h * 90.)); }
  return c; }
`;
// Hard surfaces: solids as distance functions, plated metal, and thin shells.
export const KIT = `
float box(vec3 p, vec3 b){ vec3 q = abs(p) - b; return length(max(q, 0.)) + min(max(q.x, max(q.y, q.z)), 0.); }
float hoop(vec3 p, float R, vec2 b){ vec2 q = abs(vec2(length(p.xz) - R, p.y)) - b; return length(max(q, 0.)) + min(max(q.x, q.y), 0.); }
vec3 around(vec3 p, float n){ float a = atan(p.z, p.x), w = 2. * PI / n; a = mod(a + w * .5, w) - w * .5; return vec3(cos(a) * length(p.xz), p.y, sin(a) * length(p.xz)); }
// Plating: x is the seam between plates, y a tone for each, z a lit window.
vec3 plates(vec3 p, vec3 n, float s){ vec3 a = abs(n); vec2 uv = (a.x > a.y && a.x > a.z ? p.zy : a.y > a.z ? p.xz : p.xy) * s; float row = floor(uv.y); uv.x = uv.x * (.5 + h1(row)) + h1(row + 4.) * 9.;
  vec2 id = floor(uv), f = fract(uv); float seam = smoothstep(.0, .05, min(min(f.x, 1. - f.x), min(f.y, 1. - f.y))), h = h2(id + 2.); vec2 w = fract(uv * vec2(9., 4.)); float win = step(.82, h) * step(.25, w.x) * step(w.x, .75) * step(.3, w.y) * step(w.y, .7) * step(.45, h2(floor(uv * vec2(9., 4.)))); return vec3(seam, h, win); }
vec3 metal(vec3 p, vec3 n, vec3 rd, vec3 l, vec3 lamp, vec3 rim, float s, vec3 glow){ vec3 k = plates(p, n, s), kk = plates(p + 3., n, s * 3.7), h = normalize(l - rd), r = reflect(rd, n); float nl = max(dot(n, l), 0.), nv = max(dot(n, -rd), .05), nh = max(dot(n, h), 0.), a = pow(mix(.24, .50, k.y), 2.), D = a * a / (PI * pow(nh * nh * (a * a - 1.) + 1., 2.)), fr = pow(1. - nv, 5.);
  vec3 base = vec3(.40,.42,.48) * (.35 + .75 * k.y) * (.7 + .5 * kk.y), room = rim * (.10 + .55 * smoothstep(-.4, .9, r.y)) + lamp * .10 * pow(max(dot(r, l), 0.), 3.);
  return (base * lamp * nl * .30 + base * room * 1.1 + (base + fr) * lamp * nl * min(D, 9.) * .16 + (rim * .8 + lamp * .10) * fr) * mix(.18, 1., k.x) * mix(.62, 1., kk.x) + glow * k.z * 1.6; }
vec2 ball(vec3 ro, vec3 rd, vec3 c, float r){ vec3 q = ro - c; float b = dot(q, rd), h = b * b - dot(q, q) + r * r; if (h < 0.) return vec2(-1.); h = sqrt(h); return vec2(-b - h, -b + h); }
// One wall of a hollow, half-built sphere, at the point q on it. Lit from inside.
vec4 shell(vec3 q, float n, float open, vec3 hot, bool inner){ float v = asin(clamp(q.y, -1., 1.)) / PI + .5, row = floor(v * n), cols = max(floor(n * 2. * cos((row + .5) / n * PI - PI * .5)), 3.), u = (atan(q.z, q.x) / (2. * PI) + .5) * cols + .5 * mod(row, 2.);
  vec2 f = vec2(fract(u), fract(v * n)); float id = h2(vec2(mod(floor(u), cols), row) + n), e = min(min(f.x, 1. - f.x), min(f.y, 1. - f.y)), big = h2(floor(vec2(mod(floor(u), cols) / 3., row / 2.)) + n * 1.7), plate = step(open, big) * step(.07, id), solid = max(plate * smoothstep(.05, .07, e), smoothstep(.035, .02, e) * .9);
  vec2 g = abs(f - .5); float line = smoothstep(.03, 0., abs(max(g.x, g.y) - .30)) * plate, dot_ = step(.8, h1(id * 91.)) * smoothstep(.12, .04, length(f - .5));
  vec3 c = inner ? hot * (.020 + .07 * id * id) * mix(.5, 1., smoothstep(.02, .16, e)) : vec3(.022,.024,.034) * (.4 + 1.2 * id) + hot * (line * .10 * step(.6, id) + dot_ * .9); c += hot * smoothstep(.13, .05, e) * (inner ? .05 : .07 + .5 * step(big, open + .10)); return vec4(c, solid); }
`;
// Walks a ray through map() and finds the way its surface faces.
export const WALK = `
vec3 facing(vec3 p){ vec2 e = vec2(.004, -.004); return normalize(e.xyy * map(p + e.xyy) + e.yyx * map(p + e.yyx) + e.yxy * map(p + e.yxy) + e.xxx * map(p + e.xxx)); }
float walk(vec3 ro, vec3 rd, float t, float end, int n){ for (int i = 0; i < n; i++) { float d = map(ro + rd * t); if (d < .0012 * t) return t; t += d * .92; if (t > end) break; } return -1.; }
// How much light reaches p from l, soft at the edges, and how open the place is.
float soft(vec3 p, vec3 l, float end){ float s = 1., t = .03; for (int i = 0; i < 18; i++) { float d = map(p + l * t); s = min(s, .5 + 9. * d / t); if (s < .02 || t > end) break; t += clamp(d, .02, end * .12); } return smoothstep(0., 1., clamp(s, 0., 1.)); }
float open_(vec3 p, vec3 n, float r){ float o_ = 0., w = 1.; for (int i = 1; i < 5; i++) { float h = r * float(i); o_ += w * max(h - map(p + n * h), 0.) / r; w *= .6; } return clamp(1. - .55 * o_, .08, 1.); }
`;
// (Never test for NaN in here: it makes the compiler give up fast arithmetic for
// the whole world, four times slower. engine.js catches them as it settles.)
const MAIN = `
void main(){ vec2 p = (2. * (gl_FragCoord.xy + uJit) - uRes) / uRes.y; o = vec4(min(max(world(p), 0.), 60.), 1. / max(Z, .25)); }`;

// Light bent around a black hole. Each ray is walked through curved space, so
// the far side of the disc really is seen over the top.
export const DISC = `
vec4 disc(vec3 q, vec3 dir){ float r = length(q.xz); if (r < 2.5 || r > 10.5) return vec4(0);
  float a = atan(q.z, q.x) - uT * .22 + 5. / r;
  float n = fbm3(vec3(r * 3.2, cos(a) * 2.4, sin(a) * 2.4)), fine = n3(vec3(r * 17., cos(a) * 5., sin(a) * 5.));
  float gap = smoothstep(2.5, 3.1, r) * smoothstep(10.5, 5., r), dens = gap * smoothstep(.2, .75, n * .85 + fine * .3);
  float hot = pow(2.9 / r, 1.7); vec3 c = mix(vec3(.66,.17,.045), vec3(1.,.57,.25), smoothstep(.12, .5, hot)); c = mix(c, vec3(1.,.88,.72), smoothstep(.55, 1.1, hot));
  float beam = 1. + .46 * dot(normalize(vec3(-q.z, 0., q.x)), -dir); beam = beam * beam * beam;
  return vec4(c * dens * hot * beam * 5.2, clamp(dens * 1.05, 0., .94)); }`;
const HOLE = `
vec3 dock(vec3 x){ x.xy = rot(.42) * x.xy; x.yz = rot(-.34) * x.yz; x.xz = rot(uT * .035) * x.xz; return x; }
float map(vec3 x){ x = dock(x); float d = hoop(x, 6.9, vec2(.10, .30)); vec3 q = around(x, 18.) - vec3(6.9, 0., 0.);
  d = min(d, box(q, vec3(.24, .40, .34))); d = min(d, box(q - vec3(-.42, 0., 0.), vec3(.30, .05, .07))); d = max(d, -box(q - vec3(.26, 0., 0.), vec3(.08, .28, .22)));
  vec3 g = around(x, 72.) - vec3(6.9, 0., 0.); d = min(d, box(g - vec3(0., .33, 0.), vec3(.13, .035, .10))); d = min(d, box(g + vec3(0., .33, 0.), vec3(.13, .035, .10))); d = min(d, hoop(x, 7.45, vec2(.035, .05)));
  vec3 a = around(x, 6.) - vec3(7.5, 0., 0.); d = min(d, box(a, vec3(.42, .10, .10))); return min(d, box(a - vec3(.45, 0., 0.), vec3(.10, .75, .16))); }
`+WALK+`
`+DISC+`
vec3 world(vec2 p){
  // Upright screens see it smaller and lower, clear of the words.
  if (uRes.x < uRes.y) p = p * 1.5 + vec2(0., .62); else p.y += .36; float yaw = .12 * sin(uT * .05) + uLook.x * .16, pitch = -.115 + uLook.y * .05;
  float k0 = uIn * uIn; yaw += k0 * 1.5 + uGo * .35; pitch -= k0 * .16 + uGo * .10; vec3 ro = vec3(0, 0, -13.6 + k0 * 7.2 + uGo * 2.5), rd = normalize(vec3(p * .72, 1.));
  ro.yz *= rot(pitch); rd.yz *= rot(pitch); ro.xz *= rot(yaw); rd.xz *= rot(yaw);
  rd.xy = rot(.16) * rd.xy; ro.xy = rot(.16) * ro.xy;
  vec3 x = ro, v = rd, c = vec3(0); float k = 1., h = dot(cross(x, v), cross(x, v)); bool fell = false, hull = false;
  for (int i = 0; i < 190; i++) { float r = length(x); if (r < 1.) { fell = true; break; } if (r > 17. && dot(x, v) > 0.) break;
    float dt = clamp(r * .11, .04, 1.2); if (abs(x.y) < .7 && r < 11.) dt = min(dt, .35);
    if (uBare < .5 && r > 5.6 && r < 9.2) { float m = map(x); if (m < .012) { hull = true; break; } dt = min(dt, max(m * .85, .012)); }
    v -= 1.5 * h * x / pow(r, 5.) * dt; vec3 y = x + v * dt;
    if (x.y * y.y < 0.) { vec4 s = disc(mix(x, y, x.y / (x.y - y.y)), normalize(v)); c += k * s.rgb; k *= 1. - s.a; if (k < .02) break; }
    // The thin glow of gas above and below the disc.
    float R = length(x.xz); c += k * dt * .035 * vec3(1.,.48,.20) * exp(-abs(x.y) * 5.) * smoothstep(2.4, 3.4, R) * smoothstep(11., 5., R);
    x = y; }
  if (hull) { float r = length(x); vec3 n = facing(x), l = -x / r, q = dock(x), w = normalize(v); Z = length(x - ro); float ao = open_(x, n, .09) * (.35 + .65 * soft(x + n * .03, l, 1.8)), lane = smoothstep(.05, .02, abs(q.y)) * step(6.92, length(q.xz)); c += k * (metal(q, normalize(dock(n)), normalize(dock(w)), normalize(dock(l)), vec3(8.5,4.0,1.5) * (30. / (r * r)), vec3(.32,.44,.62), 3.2, vec3(1.,.75,.45)) * ao + vec3(.62,.84,1.) * lane * 1.8); fell = true; }
  if (!fell) { vec3 d = normalize(v); float neb = fbm3(d * 3.2 + 4.), dust = fbm3(d * 7. - 2.);
    vec3 sky = stars(d) * 1.4 + vec3(.045,.10,.17) * pow(neb, 2.) * 1.6 + vec3(.26,.12,.055) * pow(neb * dust, 2.) * 3.; c += k * sky; }
  return c; }`;

// Flying down the inside of a machine, its walls running with code.
// The tunnel's course, what is written on its wall, and the light that hangs
// round its gates: shared with the model of it (meshes.js).
export const TUNNEL = `
const float GAP = 6.5;
vec2 way(float z){ return vec2(sin(z * .085), cos(z * .067)) * 1.5; }
float glyph(vec2 f, float id){ vec2 g = floor(f * vec2(5., 7.)); if (g.x > 3. || g.y > 5.) return 0.; vec2 m = vec2(min(g.x, 3. - g.x), g.y);
  float on = step(.42, h2(vec2(id * 1.7 + m.x * 3.1, m.y * 5.3 + id * .37))); vec2 e = fract(f * vec2(5., 7.)) - .5; return on * smoothstep(.5, .3, max(abs(e.x), abs(e.y))); }
// The wall itself: columns of characters running towards the light.
vec3 script(float a, float z, float t){ float cols = 104., col = floor(a * cols), depth = z * 5.2, row = floor(depth), sp = h1(col), run = fract(row * .023 * (.5 + sp) - uT * (.12 + .20 * sp) + sp * 9.), head = pow(run, 7.);
  float id = floor(h2(vec2(col, row)) * 90. + step(.86, h2(vec2(row, col))) * floor(uT * 7.)), g = mix(.24, glyph(vec2(fract(a * cols), fract(depth)), id), smoothstep(15., 8., t)); vec3 ink = mix(vec3(0.023,0.55,0.2688), vec3(0.115,0.95,0.512), run); ink = mix(ink, vec3(.85,1.,1.), smoothstep(.93, 1., run)); return ink * g * (head * 3.6 + .06); }
const vec3 END = vec3(0.414,0.95,0.6272);
vec3 hung(vec3 ro, vec3 rd, float t){ float z = ro.z + rd.z * t, first = floor(ro.z / GAP + .5), a = 0.; for (int i = 0; i < 8; i++) { float g = (first + float(i)) * GAP, at = max(g - ro.z, 0.) / max(rd.z, .1); a += smoothstep(-.6, .6, z - g) * (1. - smoothstep(-.6, .6, ro.z - g)) * exp(-at * .05); } return vec3(0.0575,0.62,0.352) * a * .034 / max(rd.z, .3); }
`;
const STREAM = `
void camera(vec2 p, out vec3 ro, out vec3 rd, out vec3 f){ float k0 = uIn * uIn, z0 = uT * 3.1 - k0 * 5.; ro = vec3(way(z0) * .92, z0); vec3 to = vec3(way(z0 + 7.) - ro.xy, 7.); to.xy += vec2(sin(uT * .21), cos(uT * .17)) * .5 + uLook * 1.2; f = normalize(to); vec3 u = normalize(cross(f, vec3(0,1,0))); rd = normalize(f * 1.15 + (-u * p.x + cross(u, f) * p.y)); rd.xy = rot(sin(uT * .1) * .3 + k0 * 1.4 + uGo * .25) * rd.xy; }
vec3 data(vec2 p){ vec3 c = vec3(0);
  // Loose data, streaming past.
  for (int i = 0; i < 3; i++) { float k = 5. + 6. * float(i); vec3 q = vec3(atan(p.y, p.x) * k, 1.2 / (length(p) + .06) + uT * (1.6 + float(i)), float(i)); vec2 id = floor(q.xy); float s = h2(id + float(i) * 7.); c += vec3(0.575,1,0.608) * step(.93, s) * smoothstep(.10, .0, abs(fract(q.x) - .5)) * smoothstep(.0, .5, fract(q.y)) * smoothstep(.7, .5, fract(q.y)) * smoothstep(.15, .8, length(p)) * .9; }
  return c; }
`;
const CODE = TUNNEL + STREAM + `
vec3 fold(float L, float a, float y, float n){ float w = 2. * PI / n; a = mod(a + w * .5, w) - w * .5; return vec3(cos(a) * L, y, sin(a) * L); }
float map(vec3 p){ p.xy -= way(p.z); float L = length(p.xy), a = atan(p.y, p.x); vec3 b = fold(L, a, p.z, 8.); float id = floor(p.z / GAP + .5), z = p.z - GAP * id;
  // Beams along the wall, pipes beside them, ribs between the gates.
  float d = max(abs(b.x - 2.86) - .16, abs(b.z) - .13); d = min(d, length(vec2(b.x - 2.88, abs(b.z) - .34)) - .055); d = min(d, max(abs(L - 2.98) - .10, abs(mod(p.z, GAP / 4.) - GAP / 8.) - .06));
  vec3 c = b; c.y = mod(c.y + .8, 1.6) - .8; d = min(d, box(c - vec3(2.82, 0., 0.), vec3(.20, .16, .21)));
  // The gates: a ring, its jaws, its fins.
  float off = abs(z) - .56; if (off > .25) return min(d, off) * .85; a += id * 1.7 + uT * (.10 + .14 * h1(id)) * (mod(id, 2.) * 2. - 1.);
  float gate = max(abs(L - 2.42) - .16, abs(z) - .24); vec3 j = fold(L, a, z, 6.) - vec3(2.16, 0., 0.); gate = min(gate, box(j, vec3(.20, .17, .52))); gate = max(gate, -box(j - vec3(-.20, 0., 0.), vec3(.07, .07, .40))); gate = min(gate, box(j - vec3(-.10, 0., 0.), vec3(.24, .06, .10)));
  gate = min(gate, box(fold(L, a, z, 36.) - vec3(2.46, 0., 0.), vec3(.20, .32, .045))); return min(d, gate) * .85; }
`+WALK+`
vec3 world(vec2 p){
  vec3 ro, rd, f; camera(p, ro, rd, f);
  // Modelled (sets.js), all that is left is the light at the end.
  if (uBare > .5) { Z = 60.; float k = pow(max(dot(rd, normalize(vec3(way(ro.z + 30.) - ro.xy, 30.))), 0.), 26.); return END * (.30 + 1.5 * k) + hung(ro, rd, 46.) * (.7 + .8 * k); }
  float t = .15, far = 46., d = 0.; bool wall = false, hit = false; vec3 air = vec3(0);
  for (int i = 0; i < 80; i++) { vec3 q = ro + rd * t; vec2 m = q.xy - way(q.z); float W = (3.02 - length(m)) * .85; d = min(map(q), W); if (d < .0016 * t + .0006) { hit = true; wall = W < d + .002; break; } float st = min(d, 1.2); t += st; float gz = abs(q.z - GAP * floor(q.z / GAP + .5)); air += vec3(0.0575,0.62,0.352) * st * exp(-gz * 3.4) * .055 * exp(-t * .05); if (t > far) break; }
  vec3 c = vec3(0), lamp = vec3(1.725,5.6,3.328); if (hit) { Z = t; vec3 q = ro + rd * t; vec2 m = q.xy - way(q.z); float gid = floor(q.z / GAP + .5), gz = q.z - GAP * gid, r = length(m); vec3 l = normalize(vec3(way(q.z + 5.), q.z + 5.) - q);
    if (wall) { vec3 n = normalize(vec3(-m, 0.)); float a = atan(m.y, m.x) / (2. * PI) + .5; c = script(a, q.z, t) * 1.15 + vec3(0.0046,0.016,0.0115); float o_ = open_(q, n, .10); c = c * (.4 + .6 * o_) + vec3(0.023,0.2,0.1152) * exp(-abs(gz) * 1.6) * o_; }
    else { vec3 n = facing(q); float ao = open_(q, n, .07), sh = soft(q + n * .02, l, 1.5); vec3 w = vec3(m.x, m.y, q.z); c = metal(w, n, rd, l, lamp * 1.3 * sh, vec3(0.0575,0.42,0.2944), 2.4, vec3(0.46,1,0.608)) * ao;
      float an = (atan(m.y, m.x) + gid * 1.7 + uT * (.10 + .14 * h1(gid)) * (mod(gid, 2.) * 2. - 1.)) / (2. * PI) * 6.; if (abs(gz) < .40) { c += vec3(0.115,1,0.576) * 3.2 * step(abs(gz), .028) * step(2.2, r) * step(r, 2.45) * step(.2, abs(fract(an) - .5) * 2.); c += vec3(.7,1.,1.) * 4.5 * step(r, 2.10) * step(abs(gz), .065) * step(.5, dot(-n.xy, m / r) + .5) * step(.32, abs(fract(an) - .5)); c += vec3(1.,.38,.08) * 3. * step(.24, abs(gz)) * step(abs(r - 2.42), .012) * step(.6, h2(vec2(floor(an * 8.), gid))); } } }
  vec3 end = vec3(0.414,0.95,0.6272); float toEnd = pow(max(dot(rd, f), 0.), 26.); c = mix(end * (.30 + 1.5 * toEnd), c, hit ? exp(-t * .052) : 0.) + air * (.7 + .8 * toEnd);
  if (uBare < .1) c += data(p);
  return c; }`;

// A city at night: trains, traffic in the air, rain on the street.
// The city's camera, and what hangs in its air: drawn last, over the towers,
// so all of it keeps to the avenue where no tower can hide it.
const AIR = `
void camera(vec2 p, out vec3 ro, out vec3 rd){
  ro = vec3(.02 + .10 * sin(uT * .13), 1.98 + .12 * sin(uT * .11), uT * 1.25); rd = normalize(vec3(p.x * .82, p.y * .82 - .02, 1.));
  rd.xy = rot(.05 * sin(uT * .13)) * rd.xy; rd.xz = rot(-.10 * sin(uT * .09) - uLook.x * .3) * rd.xz; rd.yz = rot(uLook.y * .10) * rd.yz;
  float k0 = uIn * uIn; ro.y += k0 * 5.5 + max(-uGo, 0.) * .8; ro.z -= k0 * 9.; rd.yz = rot(-k0 * .75) * rd.yz; rd.xz = rot(uGo * .22) * rd.xz;
}
vec3 air(vec3 ro, vec3 rd, vec2 p, float T){ vec3 c = vec3(0);
  for (int j = 0; j < 7; j++) { float fj = float(j), d = mod(fj, 2.) * 2. - 1.; vec2 l = vec2((h1(fj + 2.) - .5) * 1.7, 2.7 + fj * .42) - ro.xy; float t = dot(l, rd.xy) / (dot(rd.xy, rd.xy) + 1e-5); if (t < .2 || t > T) continue;
    float dist = length(rd.xy * t - l), z = (ro.z + rd.z * t) * .55 + d * uT * (1.5 + h1(fj) * 1.8), f = fract(z); float car = step(.45, h2(vec2(floor(z), fj))) * smoothstep(.0, .08, d > 0. ? f : 1. - f) * exp(-(d > 0. ? f : 1. - f) * 7.);
    c += (d * rd.z > 0. ? vec3(1.,.93,.8) : vec3(1.,.10,.08)) * car * .0011 / (dist * dist + .00035 + t * .00003) * exp(-t * .07) * .5; }
  // A hologram, turning above the avenue.
  vec3 G = vec3(.0, 3.35, ro.z + 12.); vec2 gb = ball(ro, rd, G, .92); if (gb.x > 0. && gb.x < T) for (int i = 0; i < 2; i++) { vec3 q = (ro + rd * (i == 0 ? gb.x : gb.y) - G) / .92; q.xz = rot(uT * .4) * q.xz; float la = abs(fract(q.y * 5.) - .5), lo = abs(fract(atan(q.z, q.x) / PI * 6.) - .5), land = smoothstep(.50, .56, fbm3(q * 2.2 + 5.)), scan = .65 + .35 * sin(q.y * 90. - uT * 9.); c += vec3(.10,.85,1.) * scan * (smoothstep(.44, .5, la) * .5 + smoothstep(.46, .5, lo) * .5 + land * .55 + .05) * (i == 0 ? 1. : .4) * (.85 + .15 * sin(uT * 31.)); }
  // The freighter's searchlight, once it is a model.
  if (uBare > .1) { float past = mod(uT * .95 + 4., 52.), z = past - 5.; if (rd.z > .01 && z > .3) { float tt = z / rd.z; vec3 q = ro + rd * tt; vec2 m = q.xy - vec2(-.35, 4.35 + uIn * uIn * 5.5 + past * .02), w = normalize(vec2(sin(uT * .5) * .22 + .12, -1.)); float along = dot(m, w), off = abs(dot(m, vec2(-w.y, w.x))); c += vec3(.55,.75,1.) * .20 * smoothstep(.10 + along * .10, 0., off) * step(0., along) * step(0., q.y) * exp(-along * .22) * smoothstep(1.05, .8, abs(q.x)) * exp(-tt * .04); } }
  // Rain.
  for (int i = 0; i < 3; i++) { float fi = float(i); vec2 q = p * vec2(16. + fi * 12., 1.3 + fi * .5); q.x += q.y * .4; q.y += uT * (3.2 + fi); float s = h2(vec2(floor(q.x), floor(q.y) + fi * 9.)); c += vec3(.35,.45,.8) * .055 * step(.86, s) * smoothstep(.12, 0., abs(fract(q.x) - .5)) * smoothstep(0., .5, fract(q.y)) * step(fract(q.y), .55); }
  return c; }
`;
const CITY = AIR + `
uniform sampler2D uA;
// A cruiser, about ten city blocks long.
float map(vec3 p){ float w = mix(.32, 1.25, smoothstep(4.6, -3.6, p.z)); vec3 q = vec3(abs(p.x), p.y, p.z); float d = box(q, vec3(w, .20 + .10 * smoothstep(3., -3., p.z), 4.6)) * .8; d = max(d, (q.x + p.y * 1.4 - w * .95) * .7); d = max(d, (q.x - p.y * 1.4 - w * .95) * .7);
  d = min(d, box(p - vec3(0., .38, -1.6), vec3(.34, .22, 1.9))); d = min(d, box(p - vec3(0., .72, -2.6), vec3(.55, .10, .34))); d = min(d, box(q - vec3(1.35, -.02, -2.6), vec3(.26, .20, 1.7)));
  vec3 r = vec3(q.x, p.y, mod(p.z + .35, .7) - .35); d = min(d, max(box(r - vec3(.0, -.32, 0.), vec3(w * .55, .10, .20)), abs(p.z) - 3.8)); d = max(d, -box(p - vec3(0., -.36, .3), vec3(.20, .16, 2.4))); return d; }
`+WALK+`
const vec3 FOG = vec3(.030,.042,.130);
float tall(vec2 c){ float h = h2(c + 3.3), away = min(abs(c.x + .5) * .22, 1.6); return .7 + 6.4 * h * h * h + away * h * 1.6 + step(.94, h) * 3.5; }
vec2 slab(vec3 ro, vec3 inv, vec3 c, vec3 b){ vec3 n = (c - ro) * inv, k = abs(inv) * b; vec3 a = n - k, d = n + k; return vec2(max(max(a.x, a.y), a.z), min(min(d.x, d.y), d.z)); }
vec3 face(vec2 cell, vec3 q, vec3 n, float t, float top){
  float s = h2(cell + 8.1); vec2 uv = n.x != 0. ? vec2(q.z, q.y) : vec2(q.x, q.y); vec2 den = vec2(11. + floor(s * 8.), 9. + floor(s * 7.)), g = uv * den, id = floor(g), f = fract(g);
  vec3 warm = mix(vec3(1.,.62,.28), vec3(.62,.80,1.), step(.55, h2(cell + 1.9))); float on = step(.64 - .2 * s, h2(id + cell * 7.3 + n.xz * 3.)), pane = step(.16, f.x) * step(f.x, .84) * step(.22, f.y) * step(f.y, .78);
  vec3 neon = mix(vec3(1.,.17,.09), vec3(1.,.52,.18), step(.5, h2(cell + 4.4))); if (h2(cell + 6.1) > .8) neon = vec3(.72,.86,1.);
  float near = smoothstep(17., 5., t); vec3 c = vec3(.010,.011,.026) + warm * mix(.09, on * pane * (.25 + .9 * h2(id * 1.3 + cell)), near) * .75;
  // Rooms behind the glass, floor slabs and mullions in front of it.
  float room = smoothstep(.1, .8, f.y) * (.55 + .45 * h2(floor(uv * den * vec2(3., 1.)) + 5.)); c = mix(c, c * (.45 + .9 * room), near); c += (vec3(.05,.03,.11) + neon * .05) * (1. - step(.10, f.y)) * near * (.6 + .4 * abs(n.x)); c += FOG * .55 * exp(-q.y * .55);
  float edge = min(abs(fract(uv.x) - .14), abs(fract(uv.x) - .86)); c += neon * step(.62, s) * smoothstep(.022 + t * .0012, 0., edge) * 2.4;
  c += neon * smoothstep(.06, 0., abs(q.y - top + .05)) * 1.8 * step(.35, s);
  // Screens on the avenue side.
  if (s > .45 && s < .85 && n.x != 0. && abs(cell.x + .5) < 2.) { vec2 b = (vec2(fract(q.z) - .5, q.y - 1.3 - s)) / vec2(.26, .42); if (abs(b.x) < 1. && abs(b.y) < 1.) c = mix(neon, neon.yxz, .5 + .5 * sin(b.y * 3. + uT + s * 40.)) * (.35 + 1.5 * step(.52, h2(floor(b * vec2(1.5 + 2. * h2(vec2(floor(b.y * 9.), s)), 9.)) + floor(uT * 1.2 + s * 9.)))) * (.75 + .25 * sin(q.y * 220.)); }
  return c; }
vec3 trace(vec3 ro, vec3 rd, int steps, out float T){
  // Once the city is modelled (sets.js), looking straight at it finds only what is further off.
  bool bare = uBare > .5 && steps > 30; float grit = fract(52.9829189 * fract(dot(gl_FragCoord.xy + fract(uT * 7.) * 61., vec2(.06711056, .00583715))));
  vec3 inv = 1. / (rd + vec3(1e-5)); T = 60.; vec3 c = vec3(0); bool hit = false;
  vec2 cell = floor(ro.xz), st = sign(rd.xz), dl = abs(inv.xz), sd = (st * (cell - ro.xz) + st * .5 + .5) * dl;
  for (int i = 0; i < steps; i++) { bool ave = cell.x == -1. || cell.x == 0.; float top = ave ? 1.36 : tall(cell);
    bool gone = bare && (ave || cell.x > -4. && cell.x < 3. && grit > (cell.y + .5 - ro.z - uFar + 5.) / 2.5);
    if (!gone && (!ave || mod(cell.y, 3.) == 0.)) { float w = ave ? .035 : .36 + .10 * h2(cell), full = top; vec2 k = vec2(1e5, -1.); vec3 b = vec3(w), m = vec3(0);
      // A tower is a base, a shaft set back from it, a crown and a mast.
      for (int j = 0; j < (ave ? 1 : steps > 30 ? 5 : 2); j++) { float s0 = h2(cell + 11.7), hi = ave ? full : j == 0 ? full * mix(.42, .75, s0) : j == 1 ? full * .90 : j == 2 ? full : j == 3 ? full + .5 + s0 * .9 : full * mix(.42, .75, s0) + .09, wj = ave ? w : j == 0 ? w : j == 1 ? w * mix(.70, .86, s0) : j == 2 ? w * .52 : j == 3 ? .012 : w * .22; vec3 bj = vec3(wj, hi * .5, wj), mj = vec3(cell.x + .5, hi * .5, cell.y + .5); if (j == 4) mj.xz += w * vec2(.72, -.70); vec2 kj = slab(ro, inv, mj, bj); if (kj.x < kj.y && kj.x > 0. && kj.x < k.x) { k = kj; b = bj; m = mj; top = hi; } }
      if (k.x < k.y && k.y > 0. && k.x > 0.) { T = k.x; vec3 q = ro + rd * T, n = (q - m) / b, an = abs(n); n = an.y > an.x && an.y > an.z ? vec3(0,1,0) : an.x > an.z ? vec3(sign(n.x),0,0) : vec3(0,0,sign(n.z));
        c = ave ? vec3(.02,.02,.04) : n.y > .5 ? vec3(.012,.012,.03) : face(cell, q, n, T, top); if (!ave && n.y > .5) c += vec3(1.,.05,.05) * 3. * smoothstep(.05, 0., length(fract(q.xz) - .5)) * step(full, top) * step(.0, sin(uT * 3. + h2(cell) * 20.)); if (!ave && b.x < .02) c = vec3(.02) + vec3(1.,.05,.05) * 6. * step(top - .03, q.y); hit = true; break; } }
    if (sd.x < sd.y) { sd.x += dl.x; cell.x += st.x; } else { sd.y += dl.y; cell.y += st.y; } }
  // Track beams, then the trains on them.
  if (!bare) for (int s = 0; s < 2; s++) { float x = s == 0 ? -.5 : .5, dir = s == 0 ? 1. : -1.; vec2 k = slab(ro, inv, vec3(x, 1.38, ro.z), vec3(.10, .035, 60.));
    if (k.x < k.y && k.x > 0. && k.x < T) { T = k.x; vec3 q = ro + rd * T; c = vec3(.025,.025,.05) + (s == 0 ? vec3(1.,.50,.18) : vec3(1.,.15,.08)) * smoothstep(.02, 0., abs(q.y - 1.38)) * 1.1; }
    float shift = uT * (s == 0 ? 7.5 : 5.), base = floor((ro.z - dir * shift) / 19.);
    for (int j = -1; j < 4; j++) { float z = (base + float(j)) * 19. + dir * shift + 9.; vec3 b = vec3(.15, .15, 5.2), m = vec3(x, 1.59, z); k = slab(ro, inv, m, b);
      if (k.x < k.y && k.x > 0. && k.x < T) { T = k.x; vec3 q = ro + rd * T - m, a = abs(q) / b; vec3 lamp = s == 0 ? vec3(1.,.78,.5) : vec3(.55,.85,1.);
        if (a.z > .999) { bool front = q.z * dir > 0.; c = front ? vec3(1.,.95,.85) * (.3 + 7. * smoothstep(.05, .02, length(vec2(abs(q.x) - .085, q.y + .06)))) + lamp * step(abs(q.y - .05), .045) : vec3(1.,.04,.08) * (.15 + 5. * smoothstep(.05, .02, length(vec2(abs(q.x) - .09, q.y + .05)))); }
        else if (a.x > .999) { float car = fract(q.z / 1.73), win = step(.06, fract(q.z * 5.)) * step(fract(q.z * 5.), .82) * step(abs(q.y - .035), .05) * step(.05, car); c = vec3(.05,.055,.08) + lamp * win * 3.2 + (s == 0 ? vec3(1.,.50,.18) : vec3(1.,.15,.08)) * step(abs(q.y + .09), .012) * 3.; }
        else c = vec3(.03,.035,.06); hit = true; } } }
  c = mix(FOG * (.5 + 1.6 * exp(-max(rd.y, 0.) * 5.)) + vec3(.36,.12,.055) * exp(-abs(rd.y - .02) * 9.) * .5, c, T > 59. ? 0. : exp(-T * .062));
  if (T > 59.) c += stars(rd) * smoothstep(.2, .6, rd.y) * .5;
  return c; }
vec3 world(vec2 p){
  vec3 ro, rd; camera(p, ro, rd);
  // Low between the towers the avenue has no gaps: a model stands here.
  if (uBare > .5 && abs(rd.x) < 1.9 * rd.z) { float side = rd.x > 0. ? 1. : -1., near = (side * 1.17 - ro.x) / rd.x, away = (side * 1.83 - ro.x) / rd.x; vec2 y = ro.y + rd.y * vec2(near, away); if (min(y.x, y.y) > .02 && max(y.x, y.y) < 2.4 && away * rd.z < uFar - 6.) { Z = near; return vec3(.045,.040,.085); } }
  float T; vec3 c = trace(ro, rd, 54, T);
  // The cruiser, sliding over the rooftops.
  float past = mod(uT * .95 + 4., 52.); vec3 S = vec3(-.35, 4.7 + uIn * uIn * 5.5 + .1 * sin(uT * .3) + past * .02, ro.z - 7. + past); mat2 bank = rot(.10 * sin(uT * .21)); vec2 hull = ball(ro, rd, S, 5.2);
  if (uBare < .5 && hull.y > 0.) { vec3 a = ro - S, b = rd; a.xy = bank * a.xy; b.xy = bank * b.xy; float t = walk(a, b, max(hull.x, .05), min(hull.y, T), 70);
    if (t > 0.) { T = t; vec3 q = a + b * t, n = facing(q); c = open_(q, n, .06) * metal(q, n, b, normalize(vec3(.3, -1., .2)), vec3(1.0,.46,.22) * 3., vec3(.16,.50,1.), 2.6, vec3(1.,.82,.55) * 1.5); c += vec3(.15,.75,1.) * 7. * step(q.z, -4.2) * step(abs(q.y), .17) * step(.3, fract(q.x * 2.4)); c += vec3(.1,.8,1.) * 2.2 * step(abs(abs(q.x) - .19), .012) * step(q.y, -.2) * step(abs(q.z - .3), 2.4); c = mix(FOG * 1.4, c, exp(-t * .035)); }
    vec3 e = vec3(0., 0., -4.8); float te = max(dot(e - a, b), 0.); if (te < T) { vec3 m = a + b * te - e; c += vec3(.12,.55,1.) * .10 / (dot(m * vec3(.35, 1., .5), m * vec3(.35, 1., .5)) + .035) * exp(-te * .05); }
    // Its searchlight.
    if (b.z != 0.) { vec3 L = vec3(0., -.3, 2.8); vec2 w = vec2(sin(uT * .5) * .35, -1.); float tt = (L.z - a.z) / b.z; if (tt > 0. && tt < T) { vec2 m = (a + b * tt).xy - L.xy; float along = dot(m, normalize(w)), off = abs(dot(m, normalize(vec2(-w.y, w.x)))); c += vec3(.55,.75,1.) * .22 * smoothstep(.10 + along * .10, 0., off) * step(0., along) * exp(-along * .22) * abs(b.z); } } }
  if (rd.y < 0.) { float g = -ro.y / rd.y; if (g < T && (uBare < .5 || abs(ro.x + rd.x * g) < 1.25)) { vec3 q = ro + rd * g; vec2 rip = vec2(n2(q.xz * 9. + uT), n2(q.xz * 9. + 40. - uT)) - .5; float wet = smoothstep(.35, .6, fbm(q.xz * .8)); vec3 rr = normalize(vec3(rd.x, -rd.y, rd.z) + vec3(rip.x, 0., rip.y) * (.05 + .10 * (1. - wet)));
    float T2; vec3 m = vec3(0); if (uBare < .5) m = trace(vec3(q.x, .002, q.z), rr, 20, T2);
    else { vec2 at = gl_FragCoord.xy / uRes + vec2(rip.x * .030, rip.y * .075) * (1.3 - wet) / (1. + g * .15); for (int i = 0; i < 7; i++) m += min(texture(uA, at + vec2(0., (float(i) - 3.) * .009 * (1.25 - wet))).rgb, 6.) / 7.; m *= 1.5; } vec3 road = vec3(.010,.010,.022) + m * (.20 + .55 * wet) * (.35 + .65 * pow(1. - abs(rd.y), 3.)); if (uBare > .5) { vec2 l = vec2(abs(q.x) - .80, abs(mod(q.z + 1., 3.) - 1.5) - .9); road = road * 1.7 + vec3(1.,.50,.18) * (.06 + .24 * wet) * exp(-dot(l, l) * 6.); } c = mix(FOG * 1.0, road, exp(-g * .05)); } }
  // Haze lit by the street, and light hanging in it.
  Z = min(T, 60.); float hz = 1. - exp(-Z * .05); c += (vec3(.26,.105,.040) * exp(-max(ro.y + rd.y * min(Z, 16.), 0.) * .55) + vec3(.02,.07,.20)) * hz * .42;
  if (uBare < .1) c += air(ro, rd, p, T);
  return c; }`;

// An ocean made of sound: every line on it is a voice.
const SOUND = `
vec3 dusk(vec3 rd){ vec3 c = mix(vec3(.30,.042,.050), vec3(.022,.005,.036), smoothstep(-.02, .5, rd.y)); vec2 s = rd.xy / max(rd.z, .05) - vec2(0., .13); float r = length(s); c += vec3(1.,.42,.20) * smoothstep(.24, .17, r) * 2.4 + vec3(1.,.20,.22) * .020 / (r * r + .05); return c + vec3(.42,.08,.13) * pow(n2(rd.xy * 5. / max(rd.z, .2) + 4.), 3.) * .5; }
// Three rings turning around the source, like a gyroscope.
float map(vec3 p){ float d = 1e3; for (int i = 0; i < 3; i++) { float f = float(i), R = 3.55 + f * .82; p.xy = rot(uT * (.17 + .06 * f) + f) * p.xy; p.yz = rot(uT * (.23 - .05 * f) + 1.1 * f) * p.yz; d = min(d, hoop(p, R, vec2(.07, .17)));
    vec3 q = around(p, 12. + 4. * f) - vec3(R, 0., 0.); d = min(d, box(q, vec3(.13, .25, .20))); vec3 g = around(p, 60.) - vec3(R, 0., 0.); d = min(d, box(g, vec3(.10, .11, .045))); vec3 a = around(p, 2.) - vec3(R + .36, 0., 0.); d = min(d, box(a, vec3(.36, .10, .10))); } return d; }
`+WALK+`
float swell(vec2 q){ float talk = .55 + .45 * sin(uT * .9) * sin(uT * .37 + 1.), d = length(q - vec2(0., uT * 1.1 + 9.)); float w = sin(d * 1.5 - uT * 3.4) * exp(-d * .10) * (.4 + talk);
  return w * .42 + (n2(q * .55 + vec2(0., uT * .15)) - .5) * 1.5 + (n2(q * 1.7 - uT * .2) - .5) * .35 * talk; }
vec3 world(vec2 p){
  vec3 ro = vec3(sin(uT * .1) * .8, 2.15, uT * 1.1), rd = normalize(vec3(p * .8 + vec2(0., -.12), 1.)); rd.xz = rot(-uLook.x * .25) * rd.xz; rd.xy = rot(sin(uT * .12) * .05) * rd.xy;
  float k0 = uIn * uIn; ro.y += k0 * 4.; rd.yz = rot(-k0 * .35) * rd.yz; rd.xz = rot(uGo * .16) * rd.xz; ro.y += max(uGo, 0.) * .8;
  float t = .5, d = 0.; bool hit = false; for (int i = 0; i < 72; i++) { vec3 q = ro + rd * t; d = q.y - swell(q.xz); if (d < .004 * t) { hit = true; break; } t += d * .55; if (t > 34.) break; }
  // The source of the sound, low over the water.
  vec2 s = rd.xy / rd.z - vec2(.0, .13); vec3 core = vec3(s, 0.); float r = length(s), a = atan(s.y, s.x), voice = n2(vec2(abs(a) * 3. + 9., uT * 2.2)) * .5 + n2(vec2(abs(a) * 9., uT * 4.)) * .35;
  vec3 sky = mix(vec3(.23,.034,.030), vec3(.024,.005,.040), smoothstep(-.04, .45, rd.y)); float neb = fbm(rd.xy * 3. / rd.z + vec2(uT * .02, 4.)); sky += vec3(.22,.05,.16) * pow(neb, 3.) * 1.1 + stars(rd) * .8;
  for (int i = 0; i < 2; i++) { float fi = float(i), R = .235 + fi * .36 + voice * (.05 + .035 * fi); sky += mix(vec3(1.,.50,.12), vec3(1.,.22,.14), fi / 3.) * .0016 / (abs(r - R) + .0014) * (1. - fi * .2); }
  sky += vec3(1.,.42,.20) * smoothstep(.215, .20, r) * (1.2 + .6 * sin(s.y * 150. + uT * 3.) * smoothstep(.05, -.2, s.y)) + vec3(1.,.20,.22) * .016 / (r * r + .06);
  float land = hit ? t : 60.; vec3 C = ro + vec3(0., .13, 1.) * 15.; vec2 gy = ball(ro, rd, C, 5.75); vec3 ring = vec3(-1.);
  if (uBare < .5 && gy.y > 0. && gy.x < land) { float g = walk(ro - C, rd, max(gy.x, .1), min(gy.y, land), 64); if (g > 0.) { vec3 q = ro - C + rd * g, n = facing(q), l = normalize(-q); ring = open_(q, n, .06) * metal(q, n, rd, l, vec3(9.,3.6,2.0), vec3(1.,.28,.26), 2.4, vec3(1.,.6,.3)); ring += vec3(1.,.40,.20) * smoothstep(.7, 1., dot(n, l)) * 1.1; if (length(q) > 2.9 || q.z < 0.) { land = g; Z = g; } else ring = vec3(-1.); } }
  if (ring.x >= 0.) return ring;
  if (!hit) return sky;
  Z = t;
  vec3 q = ro + rd * t; float e = .03, h = swell(q.xz); vec3 n = normalize(vec3(h - swell(q.xz + vec2(e, 0.)), e, h - swell(q.xz + vec2(0., e))));
  float w = .018 * t + .02, line = smoothstep(w, 0., abs(fract(q.z * 3.2) - .5) / 3.2), grid = smoothstep(w * .7, 0., abs(fract(q.x * 1.6) - .5) / 1.6);
  vec3 ink = mix(vec3(.82,.07,.13), vec3(1.,.58,.15), smoothstep(-.4, .9, h)); vec3 c = vec3(.024,.006,.026); float fr = pow(1. - max(dot(n, -rd), 0.), 4.);
  float still_ = smoothstep(26., 6., t); vec3 mir = reflect(rd, n); mir.y = abs(mir.y); c += dusk(mir) * (.20 + .80 * fr) * mix(.45, 1., still_) + vec3(1.,.55,.3) * pow(max(dot(reflect(rd, n), normalize(vec3(0., .17, 1.))), 0.), 24.) * 1.6; c += ink * (line * (.10 + 1.5 * smoothstep(.0, .9, h)) + grid * .05);
  vec2 g = floor(q.xz * vec2(5., 5.)); c += ink * 5. * step(.985, h2(g)) * smoothstep(.35, 0., length(fract(q.xz * 5.) - .5)) * (.5 + .5 * sin(uT * 4. + h2(g + 3.) * 30.));
  return mix(sky, c, exp(-t * .062)); }`;

// Another world: a ringed giant over a still sea.
const PLANET = `
// A gate someone else left standing in the sea.
const vec3 GATE = vec3(-2.7, .75, 12.5), SUN_ = vec3(-.72, .22, .46);
float map(vec3 p){ p = p.xzy; p.xy = rot(-.38) * p.xy; float d = hoop(p, 2.75, vec2(.17, .24)); vec3 q = around(p, 14.) - vec3(2.75, 0., 0.); d = min(d, box(q, vec3(.30, .34, .22))); d = max(d, -box(q - vec3(.30, 0., 0.), vec3(.10, .22, .13))); vec3 g = around(p, 56.) - vec3(2.75, 0., 0.); d = min(d, box(g, vec3(.21, .28, .035)));
  vec3 s = around(p, 7.) - vec3(3.28, 0., 0.); d = min(d, box(s, vec3(.34, .09, .10))); return min(d, box(s - vec3(-1.02, 0., 0.), vec3(.14, .07, .07))); }
`+WALK+`
vec4 gate(vec3 ro, vec3 rd, int n){ vec2 b = ball(ro, rd, GATE, 3.75); if (b.y < 0.) return vec4(0); vec3 a = ro - GATE; float t = uBare > .5 && n > 40 ? -1. : walk(a, rd, max(b.x, .05), b.y, n); vec3 c = vec3(0); float al = 0.;
  if (t > 0.) { vec3 q = a + rd * t, f = facing(q), l = normalize(-vec3(q.xy, q.z + .8)); vec3 sun = normalize(SUN_); float sh = n > 40 ? soft(q + f * .03, sun, 2.) : 1.; Z = t; c = (n > 40 ? open_(q, f, .09) : 1.) * metal(q, f, rd, l, vec3(1.,5.2,5.0), vec3(1.,.70,.45),  2.2, vec3(.4,1.,.95)) + vec3(1.,.62,.36) * max(dot(f, sun), 0.) * sh * .35 * (.5 + plates(q, f, 2.2).y); al = 1.; }
  // The film of light across it.
  vec3 q = a; q.xz = rot(-.38) * q.xz; vec3 d = rd; d.xz = rot(-.38) * d.xz; float tm = -q.z / d.z; if (tm > 0. && (t < 0. || tm < t)) { vec2 m = (q + d * tm).xy; float r = length(m); if (r < 2.66) { float w = sin(r * 9. - uT * 3.) * .5 + .5, k = fbm(m * 1.7 + vec2(uT * .2, -uT * .13)); vec3 e = vec3(.12,.95,.90) * (.10 + pow(k, 3.) * 2.8 + w * .06 + pow(r / 2.66, 9.) * 1.5) + vec3(.8,1.,1.) * pow(k, 7.) * 9.; c += e; al = max(al, .55); } }
  return vec4(c, al); }
const vec3 SUN = vec3(-.72, .22, .46);
vec3 heaven(vec3 d){
  vec3 C = vec3(5.2, 5.0, 15.), c = mix(vec3(.10,.30,.36), vec3(.006,.018,.05), pow(clamp(d.y * 1.5, 0., 1.), .5)); vec3 sun = normalize(SUN); float sd = max(dot(d, sun), 0.);
  c += vec3(1.,.50,.32) * (pow(sd, 6.) * .22 + pow(sd, 60.) * .5 + smoothstep(.9994, .9997, sd) * 14.); c += stars(d) * smoothstep(.05, .5, d.y); c += vec3(.10,.42,.40) * pow(fbm3(d * 3. + vec3(0., 0., 7.)), 3.) * 1.1;
  float b = dot(d, C), q = b * b - dot(C, C) + 5.6 * 5.6, td = 1e5; vec3 light = normalize(vec3(-.8, .32, -.35)), up = normalize(vec3(.38, .86, -.34));
  float miss = length(cross(d, C)); c += vec3(.18,.78,.68) * exp(-max(miss - 5.6, 0.) * 2.6) * .30 * step(0., b) * (q > 0. ? 0. : 1.);
  if (q > 0.) { td = b - sqrt(q); vec3 n = normalize(d * td - C); float lat = dot(n, up), wob = fbm3(n * vec3(2.) * 2.5 + vec3(uT * .03, 0., 0.)); float band = fbm(vec2(lat * 9. + wob * 1.5, 3.)), thin = n2(vec2(lat * 46. + wob * 5., 1.));
    vec3 s = mix(vec3(.07,.33,.31), vec3(.88,.66,.50), smoothstep(.3, .65, band)); s = mix(s, vec3(.95,.90,.78), smoothstep(.6, .95, band * .7 + thin * .35) * .7); s *= .75 + .4 * thin;
    float l = dot(n, light), dayl = smoothstep(-.12, .6, l); vec3 hp = d * td - C; float sh = -dot(hp, up) / dot(light, up); float rr = length(hp + light * sh); dayl *= 1. - .65 * step(0., sh) * smoothstep(7., 7.3, rr) * smoothstep(12.4, 12., rr);
    float rim = pow(1. - max(dot(n, -d), 0.), 3.); c = s * dayl * 1.25 + vec3(.24,.88,.76) * rim * (.12 + dayl * 1.1) + vec3(.004,.012,.02); }
  float tr = dot(C, up) / dot(d, up); if (tr > 0. && tr < td) { vec3 q3 = d * tr - C; float r = length(q3); float ring = smoothstep(6.9, 7.2, r) * smoothstep(12.6, 12.2, r); float gr = .35 + .65 * n2(vec2(r * 5.5, 2.)); gr *= .55 + .45 * n2(vec2(r * 28., 5.)); gr *= 1. - .92 * smoothstep(.18, .08, abs(r - 10.1));
    float along = dot(q3, light), off = length(q3 - light * along); float shade = along < 0. && off < 5.6 ? .05 : 1.; float a = ring * gr; c = mix(c, vec3(1.,.86,.66) * shade * .95, a * .86); }
  // Two small moons.
  for (int i = 0; i < 2; i++) { vec3 m = i == 0 ? normalize(vec3(-.40, .60, 1.)) : normalize(vec3(-.02, .30, 1.)); float R = i == 0 ? .050 : .019; vec3 e = d - m * dot(d, m); float dd = length(e); if (dd < R && dot(d, m) > 0.) { vec3 n = normalize(e / R - m * sqrt(max(1. - dd * dd / (R * R), 0.))); c = vec3(.8,.83,.8) * (.7 + .3 * fbm3(n * 4.)) * smoothstep(-.05, .7, dot(n, light)) + vec3(.01,.03,.04); } }
  // Peaks along the horizon.
  float az = d.x / d.z; for (int i = 0; i < 3; i++) { float k = float(i), h = 0., am = .5, x = az * (2.2 + k * 1.3) + k * 13. + uT * .004 * (k + 1.); for (int j = 0; j < 5; j++) { h += am * (1. - abs(2. * n2(vec2(x, k)) - 1.)); x = x * 2.1 + 3.; am *= .48; } h = (h - .42) * (.26 - k * .06) * smoothstep(.0, .5, abs(az + .15) + .12);
    float y = d.y / d.z; if (y < h) { vec3 m = mix(vec3(.09,.26,.31), vec3(.008,.03,.045), (k + 1.) / 3.); c = mix(c, mix(m, vec3(.16,.38,.42), exp(-y * 26.) * .55), smoothstep(0., .003, h - y)); } }
  return c; }
vec3 world(vec2 p){
  vec3 rd = normalize(vec3(p * .72 + vec2(0., .22), 1.)); rd.xz = rot(-uLook.x * .14 - .05 * sin(uT * .06)) * rd.xz; rd.xy = rot(.012 * sin(uT * .2)) * rd.xy;
  float k0 = uIn * uIn; vec3 eye = vec3(uGo * 1.6 + k0 * 3., 1. + k0 * 2.5 + max(-uGo, 0.) * .6, k0 * 5. + max(uGo, 0.) * 2.); rd.xz = rot(k0 * .55 + uGo * .10) * rd.xz;
  if (rd.y > 0.) { vec4 g = gate(eye, rd, 64); return heaven(rd) * (1. - g.a) + g.rgb; }
  float t = eye.y / -rd.y; vec4 front = gate(eye, rd, 48); vec3 at = eye + rd * t; Z = t; if (front.a > .9 && at.z > GATE.z - .3) return front.rgb; vec2 q = at.xz + vec2(0., uT * .9); float fade = exp(-t * .035); vec2 e = vec2(n2(q * 1.6 + uT * .3) - .5, n2(q * 1.6 + 30. - uT * .25) - .5) * .7 + vec2(n2(q * 6. + uT * .6) - .5, n2(q * 6. + 9. - uT * .5) - .5) * .35;
  vec3 n = normalize(vec3(e.x * .10 * fade, 1., e.y * .28 * fade)), r = reflect(rd, n); r.y = abs(r.y); float fr = .10 + .90 * pow(1. - max(dot(n, -rd), 0.), 3.);
  vec4 gr = gate(vec3(at.x, 0., at.z), r, 40); Z = t; vec3 c = (heaven(r) * (1. - gr.a) + gr.rgb) * fr + vec3(.003,.028,.038) * (1. - fr); vec2 g = floor(q * 7.); float glow = step(.992, h2(g)) * smoothstep(.4, 0., length(fract(q * 7.) - .5)) * (.5 + .5 * sin(uT * 2. + h2(g + 1.) * 40.)); c += vec3(.15,1.,.85) * glow * 2.2 * exp(-t * .10);
  return mix(c, vec3(.13,.33,.37), 1. - exp(-t * .012)); }`;

// A spiral galaxy, flown over, with its brightest star close by.
const GALAXY = `
float map(vec3 p){ p.xy = rot(.5) * p.xy; p.yz = rot(.55) * p.yz; vec3 a = p; a.xz = rot(uT * .10) * a.xz; float d = hoop(a, 1.62, vec2(.035, .085)); vec3 q = around(a, 16.) - vec3(1.62, 0., 0.); d = min(d, box(q, vec3(.07, .12, .10))); d = min(d, box(q - vec3(.16, 0., 0.), vec3(.12, .012, .012)));
  vec3 b = p; b.xy = rot(1.15) * b.xy; b.xz = rot(-uT * .14) * b.xz; d = min(d, hoop(b, 1.92, vec2(.022, .05))); vec3 g = around(b, 8.) - vec3(1.92, 0., 0.); d = min(d, box(g, vec3(.06, .16, .06))); return min(d, box(g - vec3(0., .30, 0.), vec3(.012, .17, .10))); }
`+WALK+`
// The brightest star, close enough to see it boil, with a machine around it.
void sirius(vec2 p, inout vec3 c){ vec3 rd = normalize(vec3(p, 1.)), C = vec3(0., 0., 6.3), hot = vec3(.50,.72,1.); float R = 1.12, edge_ = R / sqrt(dot(C, C) - R * R), r = length(p), a = atan(p.y, p.x), out_ = r / edge_;
  if (out_ > 7.) return; vec2 b = ball(vec3(0), rd, C, R);
  // Corona: streamers of gas pulled out along its magnetic lines.
  vec2 ring = vec2(cos(a), sin(a)); float s1 = fbm(ring * 2.6 + vec2(uT * .05, -uT * .03)), s2 = n2(ring * 13. + vec2(out_ * .8 - uT * .35, s1 * 3.)), reach = .25 + 1.7 * pow(s1, 2.) * (.55 + .7 * s2), h = max(out_ - 1., 0.); c *= mix(.35, 1., smoothstep(.0, 1.6, h));
  c += hot * (exp(-h / (reach * .42)) * .85 + .085 / (h * h * 3. + .12) * exp(-h * .7)) * step(0., out_ - .985); c += vec3(.75,.88,1.) * .0011 / (abs(p.y) + .0016) * exp(-abs(p.x) * 2.6);
  // Prominences: arcs of plasma standing on the edge.
  for (int i = 0; i < 3; i++) { float f = float(i), at = f * 2.3 + .5 + uT * .012, size = .16 + .10 * h1(f + 3.); vec2 q = p / edge_ - vec2(cos(at), sin(at)) * .99; float d = abs(length(q) - size - .02 * sin(atan(q.y, q.x) * 5. + uT)), k = n2(vec2(atan(q.y, q.x) * 5. - uT * .9, f * 7.)); c += vec3(.55,.45,1.) * .010 * (.3 + k) / (d + .012) * smoothstep(.985, 1.03, out_) * smoothstep(.0, .1, size * 1.5 - abs(length(q) - size)); }
  if (b.x > 0.) { vec3 n = (rd * b.x - C) / R, q = n; q.xz = rot(uT * .035) * q.xz; float mu = max(dot(n, -rd), 0.); vec3 w = q * 3.4 + .7 * vec3(n3(q * 4. + uT * .10), n3(q * 4. + 7. - uT * .08), n3(q * 4. + 13.)); float big = fbm3(w), cell = abs(2. * n3(q * 24. + big * 3. + uT * .15) - 1.), fil = pow(1. - abs(2. * n3(w * 2.4 + uT * .05) - 1.), 7.), spot = smoothstep(.60, .74, n3(q * 2.3 + 5.));
    vec3 s = mix(vec3(.05,.17,.72), vec3(.42,.70,1.), smoothstep(.28, .62, big)) * (.55 + .75 * cell); s += vec3(.8,.93,1.) * fil * 1.9; s *= 1. - .72 * spot; s *= .55 + .75 * mu; s += hot * pow(1. - mu, 2.6) * 2.0; c = s * vec3(.42,.50,.62); }
  vec2 g = ball(vec3(0), rd, C, 2.45); if (uBare < .5 && g.x > 0.) { float t = walk(-C, rd, g.x, g.y, 60); if (t > 0. && (b.x < 0. || t < b.x)) { vec3 q = rd * t - C, n = facing(q); c = open_(q, n, .03) * metal(q, n, rd, normalize(-q), hot * 12., vec3(.22,.36,1.), 7., vec3(1.,.85,.6)); } } }
vec3 world(vec2 p){
  float k0 = uIn * uIn, yaw = uT * .022 + uLook.x * .22 + k0 * .9 + uGo * .4, tilt = .56 + .05 * sin(uT * .07) + uLook.y * .08; vec3 ro = vec3(0., 0., -2.75 - k0 * 2.), rd = normalize(vec3(p * .78 + vec2(.0, .16), 1.)); rd.xy = rot(-.36) * rd.xy; vec3 sky = rd;
  ro.yz = rot(-tilt) * ro.yz; rd.yz = rot(-tilt) * rd.yz; ro.xz = rot(yaw) * ro.xz; rd.xz = rot(yaw) * rd.xz; vec3 c = vec3(0); float k = 1.;
  float H = .20, a = (H - ro.y) / rd.y, b = (-H - ro.y) / rd.y, t0 = max(min(a, b), 0.), t1 = min(max(a, b), 8.); float j = h2(gl_FragCoord.xy + fract(uT) * 7.);
  // Dust and gas are thin, so their pattern is read once, on the plane.
  float tp = -ro.y / rd.y; vec3 P = ro + rd * tp; float R = length(P.xz), A = atan(P.z, P.x), wind = 2.5 * log(R + .14); vec2 w = rot(2.1 * log(R + .14)) * P.xz;
  float gas = fbm(w * 5.5), fine = fbm(w * 15. + 4.), arm = .5 + .5 * cos(2. * (A - wind) + (gas - .5) * 2.2), arm2 = .5 + .5 * cos(4. * (A - wind) + 1.4 + (fine - .5) * 2.), lane = .5 + .5 * cos(2. * (A - wind) + 1.15 + (gas - .5) * 2.6);
  float body = pow(arm, 2.4) * 1.7 + pow(arm2, 3.) * .5 + .12, birth = smoothstep(.56, .74, fbm(w * 9. + 20.)) * pow(arm, 2.); vec3 blue = mix(vec3(1.,.74,.56), vec3(.13,.36,1.), smoothstep(.12, 1.1, R));
  vec3 tint = blue * body * (.35 + 1.5 * smoothstep(.25, .75, gas * .6 + fine * .5)) * 8. + vec3(1.,.36,.20) * birth * 9.; float murk = smoothstep(.42, .75, fine * .55 + gas * .5) * pow(lane, 2.) * exp(-R * .55);
  if (t1 > t0) for (int i = 0; i < 22; i++) { float t = mix(t0, t1, (float(i) + j) / 22.), dt = (t1 - t0) / 22.; vec3 q = ro + rd * t; float r = length(q.xz); if (r > 3.6) continue;
    float slab = exp(-abs(q.y) / (.03 + .10 * exp(-r * 2.6))), d = slab * exp(-r * .85) * smoothstep(3.6, 1.6, r); vec3 e = q * vec3(1., 1.8, 1.);
    c += k * dt * (tint * d + vec3(1.,.76,.46) * exp(-dot(e, e) * 19.) * 20.); k *= exp(-dt * slab * murk * 16.); }
  // Its suns.
  if (tp > 0. && R < 3.4) for (int i = 0; i < 3; i++) { vec2 g = P.xz * (30. + 34. * float(i)), id = floor(g); float h = h2(id + float(i) * 9.); vec2 f = fract(g) - .5 - (vec2(h2(id + 3.), h2(id + 6.)) - .5) * .5; float l = length(f);
    c += k * mix(blue, vec3(1), .5) * step(.80 - .25 * arm, h) * smoothstep(.20, 0., l) * exp(-R * .5) * (.25 + 1.6 * pow(h2(id + 1.), 5.)) * smoothstep(3.4, 2.2, R) * (.75 + .25 * sin(uT * 2. + h * 80.)); }
  c += k * (stars(sky) + vec3(.02,.03,.10) * fbm3(sky * 3.));
  vec2 D = (p - (uRes.x < uRes.y ? vec2(0., .30) : vec2(.78, .36)) + uLook * .06) * (uRes.x < uRes.y ? 1.05 : .80) * (1. - k0 * .55 - uGo * .12); sirius(rot(-.06) * D, c);
  return c; }`;

// Inside a neural network: signals running along endless living wire.
const MIND = `
float map(vec3 p){ float d = 1e3; for (int i = 0; i < 3; i++) { float f = float(i), R = 1.62 + f * .27; p.xy = rot(uT * (.30 - .09 * f) + f * 1.3) * p.xy; p.yz = rot(uT * (.21 + .07 * f) + f) * p.yz; d = min(d, hoop(p, R, vec2(.028, .075 - .012 * f))); vec3 q = around(p, 6. + 3. * f) - vec3(R, 0., 0.); d = min(d, box(q, vec3(.055, .11, .13))); vec3 g = around(p, 48.) - vec3(R, 0., 0.); d = min(d, box(g, vec3(.042, .05, .022))); } return d; }
`+WALK+`
// The core: shells of armour opening and closing around a light.
void core(vec2 p, inout vec3 c){ vec3 rd = normalize(vec3(p, 1.)), C = vec3(0., 0., 6.2), hot = vec3(1.,.52,.16); float r = length(p), beat = .75 + .25 * sin(uT * 2.2) * sin(uT * .9); vec2 h = ball(vec3(0), rd, C, 2.35); if (h.x < 0.) return;
  c *= mix(.25, 1., smoothstep(.20, .36, r));
  for (int i = 5; i >= 0; i--) { float f = float(i > 2 ? 5 - i : i), R = 1.36 - f * .30; bool back = i > 2; if (i == 2) c += hot * beat * .030 / (r * r + .004) * smoothstep(.37, .12, r) + vec3(1.,.9,.7) * beat * .004 / (r * r + .0008) * smoothstep(.37, .12, r); f = 2. - f; R = .76 + (back ? float(i - 3) : 2. - float(i)) * .30; f = (R - .76) / .30; vec2 b = ball(vec3(0), rd, C, R); if (b.x < 0.) continue;
    vec3 q = (rd * (back ? b.y : b.x) - C) / R, n = q; q.xy = rot(uT * (.12 + .1 * f) + f) * q.xy; q.yz = rot(uT * (.17 - .13 * f)) * q.yz; vec4 s = shell(q, 13. - 3. * f, .36 + .20 * sin(uT * .5 + f * 2.) + .10 * f, hot * (back ? 1.5 : 1.3), back); s.rgb += vec3(.35,.45,.9) * pow(1. - abs(dot(n, rd)), 4.) * .4 * (back ? 0. : 1.); c = mix(c, s.rgb, s.a * .96); }
  float t = uBare > .5 ? -1. : walk(-C, rd, h.x, h.y, 60); vec2 b = ball(vec3(0), rd, C, 1.36); if (t > 0. && (b.x < 0. || t < b.x)) { vec3 q = rd * t - C, n = facing(q); c = open_(q, n, .03) * metal(q, n, rd, normalize(-q), vec3(12.,5.6,2.) * beat, vec3(.36,.50,1.), 8., vec3(1.,.7,.35)); } }
// The network itself: living wire, where two folded sheets cross, with a
// passage cleared through it for the camera and the core.
vec3 drift;
float melt(float a, float b, float k){ float h = max(k - abs(a - b), 0.) / k; return min(a, b) - h * h * k * .25; }
// Bodies where three wires meet, everything bent out of line so no two match.
vec3 lay(vec3 q){ q += .95 * sin(q.yzx * .43 + vec3(0., 2., 4.)) + .42 * sin(q.zxy * .97 + vec3(1., 5., 3.)); return q; }
float mesh(vec3 q, float s, float r){ q = mod(q, s) - s * .5; vec3 a = q * q; float x = sqrt(a.y + a.z), y = sqrt(a.x + a.z), z = sqrt(a.x + a.y), l = sqrt(a.x + a.y + a.z), t = r * (.55 + 1.3 * exp(-l * 2.3 / s * 2.)); return melt(melt(min(x, min(y, z)) - t, max(x, min(y, z)) - t * .2, .05), l - r * 4.2, .34); }
float web(vec3 p){ vec3 q = lay(p + drift); float d = mesh(q, 3.4, .050);
  return max(d, .95 + max(p.z, 0.) * .27 - length(p.xy)) * .62; }
vec3 bend(vec3 p){ vec2 e = vec2(.006, -.006); return normalize(e.xyy * web(p + e.xyy) + e.yyx * web(p + e.yyx) + e.yxy * web(p + e.yxy) + e.xxx * web(p + e.xxx)); }
vec3 world(vec2 p){
  float k0 = uIn * uIn, tall_ = uRes.x < uRes.y ? 1.25 : .62; vec3 rd = normalize(vec3(p * .86, 1.)), ro = vec3(0.), C = vec3(0., .10, 11.); rd.xy = rot(uT * .025 + k0 * 1.2 + uGo * .2) * rd.xy; rd.xy += uLook * .12; rd = normalize(rd); drift = vec3(uT * .05, -uT * .03, uT * .55 - k0 * 6. + uGo * 2.);
  float t = .3 + .2 * h2(gl_FragCoord.xy), d; bool hit = false; vec3 air = vec3(0); for (int i = 0; i < 84; i++) { vec3 q = ro + rd * t; d = web(q); if (d < .0018 * t) { hit = true; break; } float st = min(d, .8); vec3 e = q - C; air += st * vec3(1.,.40,.11) * (.30 / (dot(e, e) + 1.5) + .012 * exp(-d * 9.)); t += st; if (t > 24.) break; }
  vec3 fog = vec3(.040,.014,.014) + vec3(.20,.065,.02) * exp(-dot(p, p) * 1.1), c = fog;
  if (hit) { Z = t; vec3 q = ro + rd * t, n = bend(q), w = q + drift, l = normalize(C - q); float lit = 11. / (dot(C - q, C - q) * .10 + 1.), nl = max(dot(n, l), 0.), fr = pow(1. - max(dot(n, -rd), 0.), 3.), o_ = clamp(web(q + n * .22) / .16, .1, 1.), grain = n3(w * 16.);
    float l0 = length(mod(lay(w), 3.4) - 1.7), node = exp(-l0 * l0 * 7.), s = dot(w, vec3(.9, .7, .8)) * .8 + l0 * 1.6, sig = pow(.5 + .5 * sin(s * 1.5 - uT * 3.2), 26.), sig2 = pow(.5 + .5 * sin(s * 1.1 + uT * 2.3 + 2.), 40.), beat = pow(.5 + .5 * sin(uT * 1.7 + h3(floor(lay(w) / 3.4)) * 40.), 4.);
    c = vec3(.17,.075,.050) * (.6 + .7 * grain) * (nl * lit * vec3(1.,.55,.25) * .55 + vec3(.05,.07,.16)) * o_; c += vec3(1.,.50,.22) * fr * (.10 + .5 * lit * .16) * o_ + vec3(.18,.30,.75) * fr * .22 * smoothstep(-.2, .8, n.y); c += vec3(1.,.75,.45) * pow(max(dot(reflect(rd, n), l), 0.), 22.) * lit * .30;
    c += vec3(1.,.46,.12) * sig * 4.2 + vec3(.32,.62,1.) * sig2 * 3.6 + vec3(1.,.52,.18) * node * (.20 + 2.4 * beat); c = mix(fog, c, exp(-t * .085)); }
  c += air * .55;
  // Sparks thrown off, floating in the passage.
  for (int i = 0; i < 3; i++) { float f = fract(float(i) / 3. + uT * .05), k = mix(9., 1.6, f); vec2 g = rot(float(i) * 2.) * p * k + floor(float(i) / 3. + uT * .05) * 7.3 + float(i) * 3.1, id = floor(g), e = fract(g) - .5 - .3 * vec2(sin(uT * .5 + h2(id) * 40.), cos(uT * .4 + h2(id + 2.) * 40.)); c += vec3(1.,.60,.25) * step(.62, h2(id + 9.)) * .0011 * k * .3 / (dot(e, e) + .0006 * k) * sin(f * PI) * smoothstep(.5, .2, length(e)); }
  float before = Z; core((p - vec2(0., .04) + uLook * .10) * tall_ * (1. - k0 * .75 - uGo * .15), c); if (length(p) * tall_ < .30) Z = max(before, 9.); return c; }`;

// Keyed by where on the site each one plays.
export const WORLDS = Object.fromEntries(Object.entries({ home: HOLE, offline: CODE, hermione: CITY, saywhen: SOUND, haloscript: PLANET, sirius: GALAXY, hedwig: MIND }).map(([name, code]) => [name, COMMON + BASICS + KIT + code + MAIN]));
// Laid over a world after its models.
export const VEILS = { offline: `${COMMON}${BASICS}${TUNNEL}${STREAM}void main(){ vec2 p = (2. * (gl_FragCoord.xy + uJit) - uRes) / uRes.y; o = vec4(min(data(p), 60.), 0.); }`, hermione: `${COMMON}${BASICS}${KIT}${AIR}void main(){ vec2 p = (2. * (gl_FragCoord.xy + uJit) - uRes) / uRes.y; vec3 ro, rd; camera(p, ro, rd); o = vec4(min(max(air(ro, rd, p, 60.), 0.), 60.), 0.); }` };
