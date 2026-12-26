/* An app's emblem built out of grains, 128 x 128 x 6 of them, each knowing its
   place in the icon. They fly in, lock together, and later blow away. All of
   it is worked out in the vertex shader from the grain's number. */
export const SIDE = 128;
export const GRAINS = SIDE * SIDE * 6;

export const EMBLEM_VERTEX = `#version 300 es
precision highp float; uniform sampler2D uA; uniform vec2 uRes, uLook; uniform float uT, uForm, uGone; out vec4 tint; flat out float chip;
float h(float n){ return fract(sin(n * 12.9898) * 43758.5453); }
mat2 rot(float a){ float c = cos(a), s = sin(a); return mat2(c, -s, s, c); }
void main(){
  int n = gl_VertexID; ivec2 at = ivec2(n % ${SIDE}, (n / ${SIDE}) % ${SIDE}); float k = 5. - float(n / ${SIDE * SIDE}), id = float(n % 65521) + k * 7.3; vec4 px = texelFetch(uA, ivec2(at.x, ${SIDE - 1} - at.y), 0); float l = dot(px.rgb, vec3(.3, .6, .1));
  vec2 uv = (vec2(at) + .5) / ${SIDE}. * 2. - 1.; vec3 home = vec3(uv * .44, (k - 2.5) * .032 - (k == 0. ? l * .06 : 0.)); float r1 = h(id), r2 = h(id + 3.1), r3 = h(id + 7.7);
  // In: a storm of grains spirals down, the middle locking first.
  float t = clamp(uForm * 2.1 - r1 * .55 - length(uv) * .45, 0., 1.); t = 1. - pow(1. - t, 4.); float a = r2 * 6.283, far = 1.4 + 2.6 * r3; vec3 from = vec3(cos(a) * far, (r1 - .5) * 3.2, sin(a) * far); from.xz = rot((1. - t) * 5.) * from.xz; vec3 p = mix(from, home, t);
  p += .0012 * sin(uT * 3. + vec3(r1, r2, r3) * 40.) * (1. + 60. * (1. - t)); p.z -= .05 * exp(-pow((length(uv) - mod(uT * .55, 3.)) * 7., 2.)) * t;
  p.xz = rot(.55 * sin(uT * .7) + uLook.x * .9) * p.xz; p.yz = rot(.14 * sin(uT * .5) - uLook.y * .5) * p.yz;
  // Out: it crumbles from one side, on the wind.
  float g = clamp(uGone * 1.9 - (uv.x * .5 + .5) * .5 - r2 * .35, 0., 1.); p += g * g * vec3(1.6 + r1 * 1.8, .5 + (r3 - .35) * 1.7, -.9 * r2) + g * .16 * sin(p.yzx * 9. + uT * 4. + r1 * 6.);
  chip = step(.995, t) * step(g, .001);
  float z = p.z + 3., s = 3. / max(z, .3); vec2 q = p.xy * s; if (uRes.x < uRes.y) q *= .66; bool on = px.a > .5; gl_Position = on ? vec4(q.x * uRes.y / uRes.x, q.y + .02, 0., 1.) : vec4(3., 3., 0., 1.);
  float upright = uRes.x < uRes.y ? .66 : 1.; gl_PointSize = max(1.2, uRes.y * .44 / 128. * upright * s * mix(.55, 1.04, t) * (1. - .55 * g));
  // Lit from the front, with a bright line sweeping across as it locks.
  float sweep = exp(-pow((uv.x + uv.y * .5 - mod(uT * .9, 5.) + 1.8) * 5., 2.)), rim = smoothstep(-.075, -.03, length(max(abs(uv) - .58, 0.)) - .42), spark = (1. - t) + g * 1.4; vec3 c = pow(px.rgb, vec3(1.9)) * (k == 0. ? .95 : .22);
  c += (px.rgb + .12) * (k == 0. ? sweep * 1.1 : .0) + mix(px.rgb, vec3(.6,.8,1.), .5) * rim * .7 + (px.rgb * 1.6 + .35) * spark; c *= .82 + .36 * h(id + floor(uT * 5.) * step(.9, r2)); tint = vec4(c, .95) * smoothstep(0., .10, t) * (1. - g);
}`;
export const EMBLEM_FRAGMENT = `#version 300 es
precision highp float; in vec4 tint; flat in float chip; out vec4 o; void main(){ vec2 f = gl_PointCoord - .5; if (chip > .5) { float e = max(abs(f.x), abs(f.y)); o = vec4(tint.rgb * (1.15 - .5 * (f.x + f.y)) * mix(.45, 1., smoothstep(.5, .36, e)), tint.a); } else o = tint * smoothstep(.5, .36, length(f)); }`;
/* Once the grains have locked they fuse into this: the same emblem as one solid
   slab under glass, its picture raised, reflecting the world (uB) around it. It
   moves exactly as the grains do, and gives way to them when they crumble. */
export const BADGE_FRAGMENT = `#version 300 es
precision highp float; uniform sampler2D uA, uB; uniform vec2 uRes, uLook, uJit; uniform float uT, uForm, uGone; out vec4 o;
float h(vec2 p){ p = fract(p * vec2(123.34, 456.21)); p += dot(p, p + 45.32); return fract(p.x * p.y); }
float n(vec2 p){ vec2 i = floor(p), f = p - i; f = f*f*(3. - 2.*f); return mix(mix(h(i), h(i + vec2(1,0)), f.x), mix(h(i + vec2(0,1)), h(i + vec2(1,1)), f.x), f.y); }
mat2 rot(float a){ float c = cos(a), s = sin(a); return mat2(c, -s, s, c); }
vec3 into(vec3 v){ v.yz = rot(-.14 * sin(uT * .5) + uLook.y * .5) * v.yz; v.xz = rot(-.55 * sin(uT * .7) - uLook.x * .9) * v.xz; return v; }
vec3 outof(vec3 v){ v.xz = rot(.55 * sin(uT * .7) + uLook.x * .9) * v.xz; v.yz = rot(.14 * sin(uT * .5) - uLook.y * .5) * v.yz; return v; }
float map(vec3 p){ p.z += .02; vec2 q = abs(p.xy) - .46 + .19; float d = length(max(q, 0.)) + min(max(q.x, q.y), 0.) - .19; vec2 w = vec2(d, abs(p.z) - .125) + .035; return min(max(w.x, w.y), 0.) + length(max(w, 0.)) - .035; }
vec4 icon(vec2 p, float lod){ return textureLod(uA, vec2(.5 + p.x / .88, .5 - p.y / .88), lod); }
vec3 room(vec3 r, float rough){ return textureLod(uB, .5 + .5 * r.xy / (1.15 + abs(r.z)), 1. + rough * 5.).rgb; }
void main(){ if (uForm < .70) discard; vec2 q = (2. * (gl_FragCoord.xy + uJit) - uRes) / uRes.y; q.y -= .02; if (uRes.x < uRes.y) q /= .66; if (max(abs(q.x), abs(q.y)) > .8) discard;
  vec3 a = into(vec3(0., 0., -3.)), b = into(normalize(vec3(q / 3., 1.))); float t = 2.2; bool hit = false; for (int i = 0; i < 40; i++) { float d = map(a + b * t); if (d < .0006) { hit = true; break; } t += d; if (t > 3.9) break; } if (!hit) discard;
  vec3 p = a + b * t; vec2 e = vec2(.002, -.002); vec3 N = normalize(e.xyy * map(p + e.xyy) + e.yyx * map(p + e.yyx) + e.yxy * map(p + e.yxy) + e.xxx * map(p + e.xxx)); vec2 uv = p.xy / .44;
  // It fuses outwards from the middle, its edge still hot.
  float grow = (uForm - .70) / .30 * 1.9 - length(uv) * .75 - n(p.xy * 60.) * .16; if (grow < 0. || uGone * 1.9 - (uv.x * .5 + .5) * .5 > .0 && uGone > 0.) discard;
  bool front = N.z < -.6; vec3 pic = icon(p.xy, 0.).rgb; pic *= pic; vec3 base = front ? pic : mix(icon(p.xy * .93, 5.).rgb, vec3(.5), .25) * .35;
  // The picture stands out of the slab: its light and dark become relief.
  vec3 M = N; if (front) { float k = .006; vec3 w = vec3(.3, .6, .1); float gx = dot(icon(p.xy + vec2(k, 0.), 1.5).rgb - icon(p.xy - vec2(k, 0.), 1.5).rgb, w), gy = dot(icon(p.xy + vec2(0., k), 1.5).rgb - icon(p.xy - vec2(0., k), 1.5).rgb, w); M = normalize(N + vec3(-gx, -gy, 0.) * .9); }
  vec3 wn = outof(M), wb = normalize(vec3(q / 3., 1.)), l = normalize(vec3(-.45, .75, -.75)), hv = normalize(l - wb); float nl = max(dot(wn, l), 0.), nv = max(dot(wn, -wb), 0.), fr = .045 + .955 * pow(1. - nv, 5.), sp = pow(max(dot(wn, hv), 0.), front ? 180. : 60.);
  vec3 c = base * (.30 + .85 * nl + room(wn, 1.) * .5) * (front ? 1. : 1.4) + room(outof(reflect(b, N)), front ? .10 : .30) * (front ? fr * 1.6 + .05 : .55) + vec3(1.) * sp * (front ? .9 : .7);
  float sweep = exp(-pow((uv.x + uv.y * .5 - mod(uT * .9, 5.) + 1.8) * 5., 2.)); c += (base * .9 + .05) * sweep * (front ? 1. : 2.); c += vec3(1.,.62,.28) * 4. * exp(-grow * 42.) * step(uForm, .999); o = vec4(c, 1.); }`;
