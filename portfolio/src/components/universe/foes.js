import { BASICS, KIT, WALK } from "./worlds";

/* Everything the ship is up against, each a pass laid over the world like the
   ship itself (ship.js), in the same camera space: x right, y up, z ahead.

   TITAN   someone else's machine: a city of black racks around one red eye.
           60 long at uSize 1. uBreak pulls it into two halves.
   HUNTER  what it sends out. Three claws around an eye.
   BLAST   a ball of burning gas, uAge 0 to 1, with its sparks.
   BOLTS   shots, already put on the screen by engine.js. */
const HEAD = `#version 300 es
precision highp float; uniform vec2 uRes, uJit; uniform float uT, uSize, uBreak, uAge, uHeat; uniform vec3 uAt, uTurn, uKey, uLamp, uFire; uniform sampler2D uA; out vec4 o;
`;
const POSE = `
vec3 turned(vec3 v){ v.xz = rot(uTurn.x) * v.xz; v.yz = rot(uTurn.y) * v.yz; v.xy = rot(uTurn.z) * v.xy; return v; }
vec3 back(vec3 v){ v.xy = rot(-uTurn.z) * v.xy; v.yz = rot(-uTurn.y) * v.yz; v.xz = rot(-uTurn.x) * v.xz; return v; }
vec3 around_(vec3 r, float rough){ vec2 m = r.xy / (1.15 + abs(r.z)); return textureLod(uA, .5 + .5 * m, 1. + rough * 6.).rgb; }
vec3 ray(){ vec2 p = (2. * (gl_FragCoord.xy + uJit) - uRes) / uRes.y; return normalize(vec3(p * .72, 1.)); }
`;

export const TITAN = `${HEAD}${BASICS}${KIT}${POSE}
const float EYE = -31.;
// Which half this is, and where it would be if the hull were whole.
vec3 whole(vec3 p, out float cut){ float s = p.z < 0. ? -1. : 1.; cut = -1e3; if (uBreak > 0.) { p.z -= s * uBreak * 7.; p.yz = rot(s * uBreak * .16) * p.yz; p.xy = rot(s * uBreak * .10) * p.xy; cut = -s * p.z + 1.6 * n2(p.xy * .9) + .5 * h2(floor(p.xy * 1.4)); } return p; }
float map(vec3 p){ float cut; p = whole(p, cut); float x = abs(p.x), y = abs(p.y), w = mix(6.2, 9.6, smoothstep(-30., 14., p.z));
  // Two decks, chamfered, with the furnace between them.
  vec3 q = vec3(x, y - 3.5, p.z); float d = max(box(q, vec3(w, 1.75, 30.)), (x + max(q.y, 0.) * 1.6 - w - .3) * .53);
  if (d < 1.) { d -= .42 * floor(h2(floor(p.xz * .62)) * 3.) / 3. * step(1., q.y) + .13 * h2(floor(p.xz * 2.7 + 3.)); d = max(d, -max(abs(fract(p.z * .125) - .5) * 8. - .35, abs(q.y) - .5 - 4. * step(w - .9, x))); }
  d = min(d, box(vec3(x, p.y, p.z), vec3(w - 2.2, 1.9, 28.5))); d = min(d, box(vec3(x - w - .2, y - 3.4, abs(p.z - 4.) - 9.), vec3(1.5, .75, 5.5))); d = min(d, box(vec3(x, y - 6., p.z - 19.), vec3(4.6, 1.6, 7.))); d = min(d, box(vec3(x, y - 8.2, p.z - 21.), vec3(2.9, 1.6, 3.6)));
  // Ribs holding the decks apart, and towers above and below.
  float z = mod(p.z, 5.) - 2.5, id = floor(p.z / 5.); d = min(d, box(vec3(x - w + 1.1, p.y, z), vec3(.45, 2.1, .55)));
  float tall = 1.2 + 4.6 * pow(h1(id + 3.), 1.6) + 2. * smoothstep(4., 18., p.z), off = 1.4 + 2.6 * h1(id + 9.); vec3 t = vec3(x - off, y - 5.2, z); float tower = min(box(t, vec3(.95, tall, 1.35)), box(t - vec3(.2, tall * .5, .2), vec3(.45, tall, .5))); tower = min(tower, box(t - vec3(0., tall + .3, 0.), vec3(.10, 1.5, .10))); d = min(d, max(tower, abs(p.z) - 27.));
  // The eye: a heavy ring at the front, and the blades of its iris.
  vec3 e = p - vec3(0., 0., EYE); float r = length(e.xy); d = min(d, max(abs(r - 5.0) - .8, abs(e.z) - 1.7)); float a = atan(e.y, e.x), k = PI / 6.; a = mod(a, k * 2.) - k; d = min(d, box(vec3(cos(a) * r - 5.9, sin(a) * r, e.z), vec3(.8, .55, 1.1))); d = min(d, max(max(abs(r - 3.6) - .7, abs(e.z + .2) - .18), .10 - abs(sin(a * 3. + r * .5)) * .6)); d = min(d, max(r - 4.4, abs(e.z - .9) - .3));
  return max(d, cut) * .72; }
float reach(vec3 p, vec3 l){ float s = 1., t = .25; for (int i = 0; i < 12; i++) { float d = map(p + l * t); s = min(s, .5 + 7. * d / t); if (s < .02 || t > 16.) break; t += clamp(d, .25, 3.); } return clamp(s, 0., 1.); }
void main(){ vec3 rd = ray(), a = turned(-uAt) / uSize, b = turned(rd), c = vec3(0); o = vec4(0);
  // Only the box it lives in is walked.
  vec3 size = vec3(12., 14.5, 36. + uBreak * 9.), m = 1. / (sign(b) * max(abs(b), 1e-5)), n0 = m * a, k0 = abs(m) * size, lo = -n0 - k0, hi = -n0 + k0; float t = max(max(max(lo.x, lo.y), lo.z), .02), end = min(min(hi.x, hi.y), hi.z); bool inside = t < end;
  bool hit = false; if (inside) for (int i = 0; i < 110; i++) { float d = map(a + b * t); if (d < .0011 * t + .002) { hit = true; break; } t += d; if (t > end) break; }
  vec3 eye = vec3(0., 0., EYE - 1.); vec3 red = uFire;
  if (hit) { vec3 p = a + b * t; vec2 e = vec2(1., -1.) * (.006 + .0009 * t); vec3 n = normalize(e.xyy * map(p + e.xyy) + e.yyx * map(p + e.yyx) + e.yxy * map(p + e.yxy) + e.xxx * map(p + e.xxx)); float cut; vec3 q = whole(p, cut);
    vec3 l = turned(normalize(uKey)), h = normalize(l - b), k = plates(q + 7., n, .85), kk = plates(q + 2., n, 3.6); float nl = max(dot(n, l), 0.), nv = max(dot(n, -b), .05), nh = max(dot(n, h), 0.), sh = nl > 0. ? reach(p + n * .06, l) : 0., ao = 1., s_ = 1.; for (int i = 1; i < 4; i++) { float g = .45 * float(i); ao -= .30 * s_ * max(g - map(p + n * g) * 1.38, 0.) / .45 / float(i); s_ *= .8; } ao = clamp(ao, .12, 1.);
    float rough = mix(.30, .60, k.y), fr = pow(1. - nv, 5.), a2 = pow(rough, 4.), D = a2 / (PI * pow(nh * nh * (a2 - 1.) + 1., 2.)); vec3 base = vec3(.075,.080,.095) * (.55 + .9 * k.y) * mix(.45, 1., k.x) * mix(.7, 1., kk.x);
    c = base * (uLamp * nl * sh * .95 + around_(back(n), 1.) * 2.2) * ao + uLamp * (.05 + fr) * min(D, 8.) * nl * sh * .16 + around_(back(reflect(b, n)), rough) * (.05 + .7 * fr) * ao;
    // Thousands of small windows are what make it big.
    vec3 w = plates(q + 31., n, 1.9); c += mix(vec3(1.,.72,.42), red, step(.93, w.y)) * w.z * (.9 + .5 * h2(floor(q.xz * 9.))) * step(.5, h2(floor(q.zx * .5) + 4.)) * 1.3;
    // The furnace shows between the decks, and lights what is close to it.
    float in_ = smoothstep(2.0, 1.2, abs(q.y)), lane = step(.30, fract(q.z * .8)) * step(.12, fract(q.y * 2.6)); float cell = h2(floor(vec2(q.z * .8, q.y * 2.6))); c += red * in_ * lane * step(abs(n.y), .5) * step(.35, cell) * (.10 + .75 * pow(.5 + .5 * sin(q.z * .35 - uT * 2.2), 3.) + .5 * step(.93, cell)) * uHeat; c += red * base * 1.7 * smoothstep(3.6, 1.6, abs(q.y)) * ao * uHeat;
    float r = length(q.xy); if (q.z < EYE + 1.5) { float iris = smoothstep(4.3, .4, r); float an = atan(q.y, q.x), rays = .35 + .65 * n2(vec2(an * 14., r * .7 - uT * .5)), rings = .6 + .4 * smoothstep(.2, .3, abs(fract(r * 1.6) - .5)); c += red * (iris * rays * rings * .95 + 1.3 * smoothstep(.14, .02, abs(r - 4.25)) + .8 * smoothstep(.07, .01, abs(r - 5.6)) * step(.3, fract(an * 9.55))) * uHeat * (.85 + .15 * sin(uT * 3.)) + vec3(1.,.62,.40) * smoothstep(1.35, .5, r) * 5. * uHeat; c += red * base * 1.8 * exp(-abs(r - 5.) * .5) * ao * uHeat; }
    if (cut > -.5) c += mix(vec3(1.2,.16,.03), vec3(1.,.62,.28), pow(n2(q.xy * 1.7 + uT * .2), 2.)) * (.2 + 3.4 * pow(n2(q.xy * 3.3 - uT * .3), 2.)) * uHeat * smoothstep(-.5, .1, cut);
    // Air between it and us: nothing small has any.
    float far = t * uSize; c = mix(c, around_(b, .9) * .8 + red * .006, 1. - exp(-far * .0065)); o = vec4(min(c, 24.), 1.); }
  // The eye glows through the haze whether or not a ray lands on it.
  if (uBreak == 0.) { float on = dot(eye - a, b); if (on > 0. && (!hit || on < t + 3.) && b.z > 0.) { float d = length(a + b * on - eye); o.rgb += red * uHeat * (.16 / (1. + d * d * .16) + .10 * exp(-abs(b.y * on + a.y - eye.y) * 1.4) * exp(-d * .07)) * smoothstep(.0, .5, b.z); } }
  o.rgb = max(o.rgb, 0.); }`;

export const HUNTER = `${HEAD}${BASICS}${KIT}
float map(vec3 p){ float r = length(p.xy), a = atan(p.y, p.x) + PI * .5, w = 2. * PI / 3.; a = mod(a + w * .5, w) - w * .5; vec3 q = vec3(cos(a) * r, sin(a) * r, p.z);
  float body = max(length(p * vec3(1., 1., .62)) - .30, -(length(p - vec3(0., 0., .52)) - .20)); body = max(body, -max(abs(abs(p.z + .12) - .10) - .018, .25 - r));
  // A claw: up and away from the body, then hooked forward to a point.
  vec3 c = q; float bend = c.z * .55 - .25; c.x -= .62 - bend * bend * .55; float th = mix(.085, .012, smoothstep(-.7, 1.5, c.z)); float claw = max(max(abs(c.x) - th, abs(c.y) - th * 2.2 + abs(c.x) * .8), abs(c.z - .35) - 1.15);
  float arm = box(q - vec3(.40, 0., -.20), vec3(.22, .028, .10)); float fin = max(box(q - vec3(.86, 0., -.62), vec3(.30, .012, .22)), (q.x - .7) + (q.z + .5) * .9); return min(min(body, claw), min(arm, fin)) * .74; }
${WALK}${POSE}
void main(){ vec3 rd = ray(), a = turned(-uAt) / uSize, b = turned(rd), c = vec3(0); float al = 0.; vec2 s = ball(a, b, vec3(0.), 1.75); float T = 1e3;
  if (s.y > 0.) { float t = walk(a, b, max(s.x, .02), s.y, 72); if (t > 0.) { T = t; al = 1.; vec3 q = a + b * t, n = facing(q), l = turned(normalize(uKey)), h = normalize(l - b), k = plates(q + 4., n, 5.); float nl = max(dot(n, l), 0.), nv = max(dot(n, -b), .05), nh = max(dot(n, h), 0.), sh = nl > 0. ? soft(q + n * .015, l, 1.4) : 0., ao = open_(q, n, .05), fr = pow(1. - nv, 5.);
    vec3 base = vec3(.05,.052,.062) * (.6 + .9 * k.y) * mix(.4, 1., k.x); c = base * (uLamp * nl * sh * .5 + around_(back(n), 1.)) * ao + uLamp * (.10 + fr) * pow(nh, 46.) * 1.5 * nl * sh + around_(back(reflect(b, n)), .22) * (.22 + .78 * fr) * ao;
    float eye = length(q.xy); c += uFire * smoothstep(.20, .02, eye) * step(.18, q.z) * step(q.z, .6) * 9.; c += uFire * 3.5 * step(abs(abs(q.z + .12) - .10), .03) * step(eye, .30) + uFire * 1.4 * smoothstep(.4, 1.4, q.z) * step(.3, eye); } }
  // Its engine, and the eye seen through the dark.
  for (int i = 0; i < 2; i++) { vec3 e = vec3(0., 0., i == 0 ? -.55 : .42), w = e - a; float on = dot(w, b); if (on < .05 || on > T + .3) continue; float d = length(w - b * on); c += uFire * (i == 0 ? .030 : .020) / (d * d + .010) * smoothstep(1.6, .2, d) * smoothstep(.4, 3.2, on) * (i == 0 ? 1. : max(-b.z, 0.) + .15); }
  // It never fills the lens, even if it flies through it.
  float clear = smoothstep(.9, 2., length(a)); o = vec4(min(max(c, 0.), 30.), al) * clear; }`;

export const BLAST = `${HEAD}${BASICS}${POSE}
// Gas and heat at a point: x is how thick, y how hot.
vec2 gas(vec3 p, float r){ float n = fbm3(p * 1.9 + vec3(0., -uAge * 1.2, 3. + uSize)), f = n3(p * 6.5 - uAge * 2.); float d = r - length(p) + (n - .47) * 1.5 * (.35 + uAge) + (f - .5) * .22; return vec2(smoothstep(.0, .30, d), clamp(d * 1.5 + n * .5 - uAge * .9, 0., 1.)); }
void main(){ vec3 b = ray(), a = -uAt / uSize; o = vec4(0); float mid = -dot(a, b), near = length(a + b * mid); if (mid < 0.) return; float grow = 1. - exp(-uAge * 7.), r = .12 + .80 * grow, thin = smoothstep(1., .35, uAge); vec3 c = vec3(0); float k = 1.;
  // The gas itself, walked from front to back. Its own smoke darkens it.
  if (near < 1.5) { float h = sqrt(2.25 - near * near), st = 2. * h / 22., t = max(mid - h, .02) + st * h2(gl_FragCoord.xy + fract(uT) * 60.); for (int i = 0; i < 22; i++) { vec2 g = gas(a + b * t, r); if (g.x > .01) { float al = 1. - exp(-g.x * st * 7.5 * thin); vec3 hot = mix(vec3(.030,.022,.024), vec3(1.7,.34,.05), smoothstep(.05, .38, g.y)); hot = mix(hot, vec3(4.6,2.3,.85), smoothstep(.36, .72, g.y)); hot = mix(hot, vec3(7.,5.6,4.), smoothstep(.75, 1., g.y)); c += k * al * hot; k *= 1. - al; if (k < .03) break; } t += st; } }
  // The flash, then a thin shell of light running outwards.
  vec3 gleam = vec3(1.,.55,.22) * exp(-uAge * 9.) * .55 / (near * near + .10); float R = .3 + 3.0 * (1. - exp(-uAge * 3.2)); gleam += vec3(1.,.62,.32) * exp(-pow((near - R) * (9. - 4. * uAge), 2.)) * .50 * pow(1. - uAge, 2.5);
  // Pieces of it, thrown clear and cooling.
  vec3 y = normalize(cross(b, vec3(.31,.9,.1))), x = cross(y, b), P = a + b * mid; vec2 q = vec2(dot(P, x), dot(P, y)); float an = atan(q.y, q.x) / (2. * PI) + .5, spark = 0.; for (int i = 0; i < 3; i++) { float N = 17. + 14. * float(i), id = floor(an * N), v = h1(id + float(i) * 31. + floor(uSize * 9.)), at = (.5 + 2.6 * v) * (1. - exp(-uAge * 3.4)), off = (fract(an * N) - .5) / N * 6.283 * near; spark += exp(-pow(off / .014, 2.)) * smoothstep(.34 * (1. - uAge) + .03, 0., abs(near - at)) * step(.35, h1(id * 3.7 + float(i))); }
  gleam += vec3(1.,.50,.16) * spark * 3.4 * pow(1. - uAge, 1.6); gleam *= smoothstep(3.6, 2.5, near); o = vec4(max(c + gleam * k, 0.), 1. - k); }`;

/* What it kept, let go: lights that stream out of the break (uAt) and home past
   the camera, uAge seconds after. Most leave at once; a few keep coming. */
export const MOTE_COUNT = 5200;
export const MOTES_VERTEX = `#version 300 es
precision highp float; uniform vec2 uRes; uniform vec3 uAt; uniform float uAge, uT; out vec4 tint;
float h(float n){ return fract(sin(n * 12.9898) * 43758.5453); }
void main(){ float id = float(gl_VertexID), a = h(id + 1.), b = h(id + 2.7), c = h(id + 5.1), d = h(id + 9.3), life = 4.5 + 4.5 * b, age = uAge - a * 5.; bool more = a < .42; float k = more ? fract(max(age, 0.) / life) : age / life; bool on = age > 0. && k < 1.;
  float up = uRes.x < uRes.y ? .35 : 1.; vec3 from = uAt + (vec3(b, c, d) - .5) * vec3(16., 9., 9.), to = vec3((c * 13. - 1.2) * up, d * 7. - 4.4, -1.5), p = mix(from, to, pow(k, .85)); float bend = k * (1. - k) * 4., w = c * 6.283 + k * 5.; p += vec3(cos(w) * 7. * up, sin(w) * 4. + 5. * (d - .3), 0.) * bend * (.4 + b) * (1. - k * .6);
  float z = max(p.z, .05); vec2 q = p.xy / z / .72; gl_Position = on && p.z > .5 ? vec4(q.x * uRes.y / uRes.x, q.y, 0., 1.) : vec4(3., 3., 0., 1.); gl_PointSize = clamp(uRes.y * (.16 + .5 * step(.93, d)) / z, 2.6, uRes.y * .034);
  vec3 warm = mix(vec3(1.,.70,.34), vec3(.62,.84,1.), step(.72, b)); tint = vec4(warm * (2.6 + 4. * step(.93, d)) * (.75 + .25 * sin(uT * 4. + id)), 1.) * smoothstep(0., .06, k) * smoothstep(.5, 2.5, p.z); }`;
export const MOTES = `#version 300 es
precision highp float; in vec4 tint; out vec4 o; void main(){ float r = length(gl_PointCoord - .5) * 2.; o = vec4(tint.rgb * (exp(-r * r * 5.) - .007) * step(r, 1.), 0.); }`;

export const BOLT_COUNT = 12;
export const BOLTS = `#version 300 es
precision highp float; uniform vec2 uRes; uniform vec4 uLine[${BOLT_COUNT}]; uniform vec4 uTint[${BOLT_COUNT}]; uniform vec2 uWide[${BOLT_COUNT}]; uniform int uCount; out vec4 o;
void main(){ vec2 p = (2. * gl_FragCoord.xy - uRes) / uRes.y; vec3 c = vec3(0); for (int i = 0; i < uCount; i++) { vec2 a = uLine[i].xy, v = uLine[i].zw - a; float k = clamp(dot(p - a, v) / max(dot(v, v), 1e-6), 0., 1.), d = length(p - a - v * k), w = max(mix(uWide[i].x, uWide[i].y, k), 1.6 / uRes.y); float g = exp(-d * d / (w * w)); c += uTint[i].rgb * (g * 2.4 + .10 * w / (d + w) * exp(-d * 5.)) * uTint[i].w + vec3(1.) * g * g * 2.2 * uTint[i].w; } o = vec4(c, 0.); }`;
