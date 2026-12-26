import { BASICS, KIT, WALK } from "./worlds";

/* The craft that leads the way. It is a solid worked out per pixel like the
   worlds, but in its own pass: its armour reflects the picture of whatever
   world it is flying through (uA, blurred by how rough each plate is), so it
   always belongs to the shot. Nose is +z, and the camera chases it. */
export const SHIP = `#version 300 es
precision highp float; uniform vec2 uRes, uJit; uniform float uT, uBoost, uSize; uniform vec3 uAt, uTurn, uKey, uLamp, uFire; uniform sampler2D uA; out vec4 o;
${BASICS}${KIT}
const vec3 POD = vec3(.40, -.035, -.72);
// Swept slab: a line it stays inside of, given a point on it and the way out.
float edge(vec2 p, vec2 a, vec2 n){ return dot(p - a, normalize(n)); }
float hull(vec3 q){ float k = smoothstep(1.75, -.7, q.z), w = mix(.02, .27, k), h = mix(.012, .155, k); vec3 b = q; b.y += .05 * smoothstep(.2, 1.7, q.z);
  float d = max(max(b.x * .80 + abs(b.y) * .62 - w * .92, abs(b.y) - h), max(q.z - 1.72, -1.02 - q.z)); d = max(d, -box(q - vec3(.215, .0, .10), vec3(.05, .035, .34))); return max(d, -box(q - vec3(0., .165, -.62), vec3(.055, .05, .30))); }
float wing(vec3 q){ vec3 g = q; g.y += max(g.x - .25, 0.) * .26; float th = mix(.058, .014, clamp(g.x / 1.45, 0., 1.)); float lead = edge(g.xz, vec2(.2, .50), vec2(.92, 1.)), tail = edge(g.xz, vec2(.2, -.86), vec2(-.14, -1.));
  float d = max(max(lead, tail), max(abs(g.y) - th, g.x - 1.42)); d = max(d, -box(g - vec3(.86, 0., -.62), vec3(.20, .2, .045))); d = max(d, -max(abs(edge(g.xz, vec2(.2, .34), vec2(.92, 1.))) - .012, .018 - abs(g.y)));
  vec3 t = g - vec3(1.42, .12, -.84); t.x -= t.y * .35; t.z += t.y * .9; return min(d, max(box(t, vec3(.016, .23, .23)), edge(t.zy, vec2(.10, .23), vec2(1., .8)))); }
float pods(vec3 q){ vec3 e = q - POD; float r = length(e.xy), flare = .135 + .025 * smoothstep(.0, -.42, e.z) - .05 * smoothstep(.15, .52, e.z); float d = max(r - flare, abs(e.z) - .50); d = max(d, -max(r - .098, e.z + .30)); d = max(d, -(abs(abs(e.z - .02) - .11) - .010 + smoothstep(.0, .03, .112 - r)));
  vec3 a = e; float an = atan(a.y, a.x), w = PI / 5.; an = mod(an + w * .5, w) - w * .5; a.xy = r * vec2(cos(an), sin(an)); d = min(d, box(a - vec3(.150, 0., -.40), vec3(.013, .020, .15))); return d; }
float gear(vec3 q){ vec3 s = q - vec3(0., .175, -.30); s.y += max(s.z, 0.) * .30; float d = box(s, vec3(.050, .045, .42)); vec3 f = q - vec3(.13, .28, -.86); f.x -= f.y * .45; f.z += f.y * .85; d = min(d, max(box(f, vec3(.011, .20, .19)), edge(f.zy, vec2(.06, .20), vec2(1., .75))));
  vec3 c = q - vec3(.17, -.03, 1.02); c.y += c.x * .1; d = min(d, max(box(c, vec3(.17, .008, .10)), edge(c.xz, vec2(.0, .10), vec2(.6, 1.)))); d = min(d, max(length(q.xy - vec2(.70, -.165)) - .020, abs(q.z - .0) - .34)); d = min(d, max(length(q.xy - vec2(.70, -.165)) - .033, abs(q.z + .16) - .20)); return min(d, box(q - vec3(.0, -.15, -.25), vec3(.10, .035, .46))); }
// The small machinery that gives it scale: ribs and pipes down the back, plates
// standing off the wing, flap drives, a mast. Only worked out close to the skin.
float works(vec3 q){ float d = 1e3; vec3 r = q - vec3(0., .150, .02); r.y += max(q.z, 0.) * .10; vec3 k = r; k.z = mod(k.z, .085) - .0425; d = max(box(k, vec3(.085, .020, .020)), abs(q.z - .08) - .26); d = min(d, max(length(vec2(q.x - .098, r.y - .004)) - .011, abs(q.z - .02) - .40));
  vec3 g = q; g.y += max(g.x - .25, 0.) * .26; float top = mix(.058, .014, clamp(g.x / 1.45, 0., 1.)); vec3 c = g; float id = floor(c.x / .19); c.x = mod(c.x, .19) - .095; float w = .055 + .03 * h1(id + 2.), at = -.40 + .22 * h1(id + 5.) - max(g.x - .4, 0.) * .18; d = min(d, max(box(c - vec3(0., top + .004, at), vec3(w, .012, .10 + .08 * h1(id + 8.))), abs(g.x - .86) - .46));
  d = min(d, max(box(c - vec3(.03, -top - .012, -.62), vec3(.014, .020, .13)), abs(g.x - .86) - .46)); vec3 m = g - vec3(1.10, -.028, .02); d = min(d, max(length(m.xy) - .012, abs(m.z) - .46)); d = min(d, max(length(m.xy) - .021, abs(m.z + .12) - .16));
  d = min(d, box(q - vec3(.245, .062, .30), vec3(.030, .028, .16))); return min(d, max(length(q.xz - vec2(.05, -.18)) - .005 - .010 * step(q.y, .24), abs(q.y - .24) - .13)); }
float map(vec3 p){ vec3 q = vec3(abs(p.x), p.yz); float d = min(min(hull(q), wing(q)), min(pods(q), gear(q))); if (d < .10) d = min(d, works(q)); return d * .82; }
${WALK}
vec3 turned(vec3 v){ v.xz = rot(uTurn.x) * v.xz; v.yz = rot(uTurn.y) * v.yz; v.xy = rot(uTurn.z) * v.xy; return v; }
vec3 back(vec3 v){ v.xy = rot(-uTurn.z) * v.xy; v.yz = rot(-uTurn.y) * v.yz; v.xz = rot(-uTurn.x) * v.xz; return v; }
// The world around it, read from the picture: ahead is the middle of the frame.
vec3 around_(vec3 r, float rough){ vec2 m = r.xy / (1.15 + abs(r.z)); return textureLod(uA, .5 + .5 * m, 1. + rough * 6.).rgb; }
void main(){ vec2 p = (2. * (gl_FragCoord.xy + uJit) - uRes) / uRes.y; vec3 rd = normalize(vec3(p * .72, 1.)), a = turned(-uAt) / uSize, b = turned(rd), c = vec3(0); float al = 0., T = 1e3;
  vec2 s = ball(a, b, vec3(0.), 1.95); if (s.y > 0.) { float t = walk(a, b, max(s.x, .02), s.y, 76); if (t > 0.) { T = t; al = 1.;
    vec3 q = a + b * t, m = vec3(abs(q.x), q.yz), n = facing(q); float dh = hull(m), dw = wing(m), dp = pods(m), dg = gear(m), lo = min(min(dh, dw), min(dp, dg)); bool pod = dp == lo, kit = dg == lo;
    vec3 k = plates(vec3(m.x, q.y, q.z) + 4., n, 3.6), kk = plates(vec3(m.x, q.y, q.z) + 9., n, 11.), k3 = plates(vec3(m.x, q.y, q.z) + 2., n, 27.); float dk = works(m); bool part = dk < lo; float rivet = smoothstep(.10, .05, length(fract(vec2(abs(n.x) > .6 ? q.z : m.x, abs(n.y) > .6 ? q.z : q.y) * 30.) - .5)) * step(k.x, .999) ; float wear = fbm3(q * vec3(9., 9., 3.));
    // Ceramic armour over dark metal, with a stripe of the maker's orange.
    float armour = pod || kit ? 0. : step(.26, k.y); vec3 base = mix(vec3(.085,.09,.105), vec3(.60,.61,.64) * (.82 + .25 * k.y), armour) * (.80 + .35 * wear) * mix(.30, 1., k.x) * mix(.72, 1., kk.x) * mix(.88, 1., k3.x) * (.90 + .16 * kk.y); base *= 1. - .30 * rivet * armour; if (part) { base = mix(vec3(.10,.105,.12), vec3(.42,.36,.30), step(.6, kk.y)); armour = 0.; } float soot = smoothstep(-.25, -1.05, q.z) * (.35 + .65 * wear), chip = smoothstep(.60, .72, fbm3(q * vec3(34., 34., 13.))) * smoothstep(.55, .75, wear + .25 * (1. - k.x)); base *= 1. - .55 * soot; base = mix(base, vec3(.30,.31,.33), chip * armour * .8);
    float stripe = step(abs(edge(m.xz, vec2(.2, .20), vec2(.92, 1.))), .030) * step(.34, m.x) + step(abs(m.x - .075), .018) * step(.35, q.z) * step(.0, n.y); base = mix(base, vec3(.95,.17,.045), stripe * step(.5, armour + .5) * step(abs(q.y + .1), .4));
    float glass = smoothstep(.012, .0, abs(dh - lo)) * step(.36, q.z) * step(q.z, .92) * step(.0, n.y) * smoothstep(.115, .105, m.x + .10 * (q.z - .36)); float met = mix(.85, .10, armour), rough = clamp(mix(mix(.20, .42, k.y), .26 + .22 * wear, armour) + .12 * (k3.y - .5), .12, .8); met = max(met, chip * .9); if (glass > .5) { base = vec3(.012); met = 1.; rough = .04; }
    vec3 l = turned(normalize(uKey)), h = normalize(l - b); float nv = max(dot(n, -b), .04), nl = max(dot(n, l), 0.), nh = max(dot(n, h), 0.), a2 = pow(max(rough, .14), 4.), D = a2 / (PI * pow(nh * nh * (a2 - 1.) + 1., 2.)), sh = nl > 0. ? soft(q + n * .012, l, 1.6) : 0., ao = open_(q, n, .055);
    vec3 F0 = mix(vec3(.05), base + .12, met), F = F0 + (1. - F0) * pow(1. - nv, 5.); vec3 r = back(reflect(b, n)), wn = back(n);
    c = base * (1. - met) * (uLamp * nl * sh * .32 + around_(wn, 1.) * .9 + uLamp * .030) * ao; c += uLamp * F * min(D, 14.) * nl * sh * .20; c += around_(r, rough) * F * mix(.35, 1., ao) * 1.25; c += uLamp * pow(1. - nv, 4.) * .10 * ao;
    if (glass > .5) c += vec3(1.,.34,.08) * .10 * smoothstep(.95, .3, q.z);
    // Its own lights: the reactor along the spine, vents, wing lines, nozzles.
    float pulse = .8 + .2 * sin(uT * 5.); c += uFire * 3.4 * pulse * step(m.x, .052) * step(abs(q.z + .62), .29) * step(.105, q.y) * step(q.y, .16) * step(.25, fract(q.z * 14.)); c += uFire * 1.6 * step(abs(m.x - .185), .035) * step(abs(q.z - .10), .32) * step(abs(q.y), .028);
    float slot = smoothstep(.016, .006, abs(edge(m.xz, vec2(.2, .34), vec2(.92, 1.)))) * step(.34, m.x) * step(m.x, 1.38); c += uFire * slot * 1.5; if (pod) { vec3 e = m - POD; float in_ = length(e.xy); c += uFire * step(in_, .104) * step(e.z, -.2) * (1.5 + 9. * smoothstep(-.52, -.30, e.z)) * (.7 + .6 * uBoost); c += uFire * .9 * step(abs(abs(e.z - .02) - .11), .013); }
    c += vec3(1.,.06,.04) * 7. * step(1.38, m.x) * step(q.x, 0.) * step(abs(q.z + 1.16), .03) * step(.5, fract(uT * .8)) + vec3(.1,1.,.4) * 5. * step(1.38, q.x) * step(abs(q.z + 1.16), .03) * step(.5, fract(uT * .8)); } }
  // Exhaust: heat close to the line behind each engine.
  for (int i = 0; i < 2; i++) { vec3 e = POD * vec3(i == 0 ? 1. : -1., 1., 1.) - vec3(0., 0., .44), w = a - e; float L = 1.0 + 2.2 * uBoost, bz = b.z, den = 1. - bz * bz, along = clamp(den < 1e-4 ? 0. : (w.z - bz * dot(w, b)) / den, -L, 0.), t = dot(e + vec3(0., 0., along) - a, b); if (t > T + .06) continue; if (t < .05) { t = .05; along = clamp(a.z + b.z * t - e.z, -L, 0.); }
    float dist = length(a + b * t - e - vec3(0., 0., along)), z = clamp(-along / L, 0., .9999), wide = .070 * (1. - z * .75) + .008; float g = exp(-dist * dist / (wide * wide)) * pow(1. - z, 1.4), ring = .75 + .45 * sin(along * 26.) * (1. - z); c += (uFire * g * ring * (2.4 + 3.6 * uBoost) + vec3(1.) * g * g * (1. - z) * 3.0 + uFire * .012 / (dist * dist + .02) * (1. - z) * (.5 + uBoost)); }
  o = vec4(min(max(c, 0.), 30.), al); }`;
