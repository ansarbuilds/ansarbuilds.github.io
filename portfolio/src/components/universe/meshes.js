import { BASICS, DISC, KIT, TUNNEL } from "./worlds";

// Every file the models are kept in, by name: [kind].bin and its paint.
const URLS = import.meta.glob("./models/*.{bin,webp}", { eager: true, query: "?url", import: "default" });
const url = (name) => URLS[`./models/${name}`];

/* The crafts modelled in Blender (portfolio/models), drawn as real triangles
   with their own shadows. Each file is half a craft, drawn twice. They pose
   exactly like the crafts in ship.js and foes.js, which stand in until these
   have arrived, and stay if they can't.

   A corner is 16 bytes: position and material, normal, place in the paint. */
// How far each one reaches from its middle, for the size of its shadow.
const REACH = { ship: 2.05, titan: 48, hunter: 1.8, ring: 28, city: 60, tunnel: 60 };

const POSE = `#version 300 es
precision highp float; layout(location = 1) in vec4 aAt; layout(location = 2) in vec3 aOut; layout(location = 3) in vec2 aPaint;
uniform vec2 uRes, uJit; uniform vec3 uAt; uniform mat3 uBack, uSun; uniform float uSize, uBig, uSide, uBreak; uniform vec4 uTile;
mat2 rot(float a){ float c = cos(a), s = sin(a); return mat2(c, -s, s, c); }
// The colossus breaks across the middle: each corner knows its half (+8).
void tear(inout vec3 p, inout vec3 n, float half_){ if (uBreak > 0.) { float s = half_ > 7. ? 1. : -1.; mat2 a = rot(-s * uBreak * .10), b = rot(-s * uBreak * .16); p.xy = a * p.xy; n.xy = a * n.xy; p.yz = b * p.yz; n.yz = b * n.yz; p.z += s * uBreak * 7.; } }
`;
// A flat view from the sun, one square of the shadow sheet for each craft.
const DARK_V = `${POSE}void main(){ vec3 p = aAt.xyz * uBig, n = aOut; p.x *= uSide; tear(p, n, aAt.w * 32767.); p = uSun * p; gl_Position = vec4(p.xy * uTile.z + uTile.xy, p.z * uTile.w, 1.); }`;
const DARK_F = `#version 300 es
precision highp float; void main(){}`;
const SKIN_V = (kind) => `${POSE}out vec3 vAt, vOut, vHere, vPosed, vFull; out vec2 vPaint; flat out int kind;
${kind === "ring" ? "uniform vec4 uFrame; uniform vec2 uOff; uniform float uLens;" : kind === "city" ? "uniform vec4 uFrame, uMany[128]; uniform vec2 uOff; uniform vec3 uDayAt; uniform float uFar, uFlip; uniform highp int uGroup; out vec3 vLook; flat out vec2 vSeed; uniform float uShown;" : kind === "tunnel" ? "uniform vec4 uFrame, uMany[128]; uniform vec2 uOff; uniform vec3 uDayAt; uniform float uShown; flat out vec2 vSeed; vec2 way(float z){ return vec2(sin(z * .085), cos(z * .067)) * 1.5; }" : ""}
void main(){ vec3 p = aAt.xyz * uBig, n = aOut; p.x *= uSide; n.x *= uSide; ${kind === "ring" ? "mat2 sixth = rot(float(gl_InstanceID) * 1.0471976); p.xz = sixth * p.xz; n.xz = sixth * n.xz;" : ""} vHere = p; vFull = n; float w = aAt.w * 32767. + .5; kind = int(w) % 8; tear(p, n, w); vPosed = p; vOut = uBack * n; vPaint = aPaint; vAt = uBack * p * uSize + uAt;
  ${kind === "city" ? `vec4 m = uMany[gl_InstanceID]; mat2 quarter = rot(floor(m.w) * 1.5707963); p.xz = quarter * p.xz; n.xz = quarter * n.xz; vOut = uBack * n; 
  // Towers grow where they come into sight. (Nothing here may be cut away pixel
  // by pixel: that would make the chip shade every hidden wall as well.)
  float up = uGroup < 5 ? min(uShown, clamp((uFar - m.z) / 2.5, 0., 1.)) : uShown; p.y *= up * up * (3. - 2. * min(up, 1.)); vec3 there = p * uSize + m.xyz; vLook = there + transpose(uBack) * uAt; if (uFlip > .5) { there.y = -there.y - 2. * uDayAt.y; vLook.y += 2. * uDayAt.y; } vAt = uBack * there + uAt; vLook.xz = transpose(quarter) * vLook.xz; vSeed = vec2(fract(m.w), 1.); vec2 s = mat2(uFrame) * vAt.xy + uOff * vAt.z; gl_Position = vec4(s.x * uRes.y / uRes.x - uJit.x * 2. / uRes.x * vAt.z, s.y - uJit.y * 2. / uRes.y * vAt.z, vAt.z * 1.0004 - .10002, vAt.z); }` : ""}
${kind === "tunnel" ? `
  // Turned to its place round the way, then bent to follow it. It closes in from outside.
  vec4 m = uMany[gl_InstanceID]; mat2 a = rot(m.y); p.xy = a * p.xy; n.xy = a * n.xy; vHere = p; vSeed = vec2(m.z, 1.); vec3 w3 = p * uSize; w3.z += m.x + uDayAt.z; w3.xy = w3.xy * (1. + .5 * max(1. - uShown, 0.)) + way(w3.z); vOut = uBack * n; vAt = uBack * (w3 - uDayAt);
  vec2 s = mat2(uFrame) * vAt.xy + uOff * vAt.z; gl_Position = vec4(s.x * uRes.y / uRes.x - uJit.x * 2. / uRes.x * vAt.z, s.y - uJit.y * 2. / uRes.y * vAt.z, vAt.z * 1.0004 - .10002, vAt.z); }` : kind === "city" ? "" : kind === "ring" ? `
  // Light from behind the black hole reaches us bent round it, so whatever is
  // there is seen further out than it is.
  vec3 q = vAt; if (uLens > 0. && q.z > uLens) { float far = q.z - uLens, off = length(q.xy) / q.z; q.xy *= .5 * (1. + sqrt(1. + 9.6 * far / (uLens * q.z * max(off * off, 1e-4)))); vAt = q; }
  vec2 s = mat2(uFrame) * (q.xy / q.z) + uOff; gl_Position = vec4((vec2(s.x * uRes.y / uRes.x, s.y) - uJit * 2. / uRes) * q.z, q.z * 1.0004 - .10002, q.z); }` : `  gl_Position = vec4(vAt.x / .72 * uRes.y / uRes.x - uJit.x * 2. / uRes.x * vAt.z, vAt.y / .72 - uJit.y * 2. / uRes.y * vAt.z, vAt.z * 1.0004 - .10002, vAt.z); }`}`;
// What each kind gives off itself.
const LIGHTS = {
  ship: `  // Its own fire lights whatever is close to the engines.
  vec3 at = vec3(abs(vHere.x), vHere.yz), e = vec3(.40, -.035, -1.12) - at; float d = dot(e, e); vec3 to = e * vec3(vHere.x < 0. ? -1. : 1., 1., 1.) / sqrt(d); c += uFire * base * (.10 + .16 * uBoost) * max(dot(transpose(uBack) * n, to) * .7 + .3, 0.) * ao / (d + .025);
  if (kind == 3) c += vec3(1.,.40,.12) * .05 * smoothstep(.09, .0, vHere.y - .10) + around_(r, .1) * .06;
  if (kind == 4) { float in_ = length(at.xy - vec2(.40, -.035)), throat = step(in_, .13) * step(at.z, -.85); c = uFire * mix(2.6 + .5 * sin(uT * 5. + at.z * 9.), (2.2 + 5. * smoothstep(.09, .0, in_)) * (.7 + .6 * uBoost), throat); }
  if (at.x > 1.40 && at.z < -.98 && at.z > -1.075 && abs(at.y + .31) < .05) c += (vHere.x < 0. ? vec3(1.,.06,.04) : vec3(.1,1.,.4)) * 6. * step(.5, fract(uT * .8));
`,
  hunter: `  if (kind == 4) c = uFire * (vHere.z > .3 ? 2.5 + 9. * smoothstep(.15, .0, length(vHere.xy)) : vHere.z < -.5 ? 6. : 2.6 + sin(uT * 6. + vHere.y * 4.));
  { vec3 e = vec3(0., 0., .62) - vHere; float d = dot(e, e); c += uFire * base * .16 * max(dot(normalize(vFull), e / sqrt(d)) * .6 + .4, 0.) * ao / (d + .04); }
`,
  ring: `  vec3 q = vHere, flat3 = normalize(vFull); float blurred = length(fwidth(q)), near = smoothstep(.16, .03, blurred);
  { float dl = max(dot(n, uDayAt), 0.); c += base * uDay * dl * (1. - met) + uDay * F0 * pow(max(dot(n, normalize(uDayAt - b)), 0.), 40.) * dl * 2.; }
  if (kind == 0) { vec3 w = plates(q * 1. + 31., flat3, 2.1); c += mix(vec3(1.,.74,.44), uGlow, step(.93, w.y)) * mix(.014, w.z * 1.3, near) * step(abs(dot(flat3.xz, normalize(q.xz))), .9); }
  if (kind == 4) c = uGlow * (length(q.xz) < 19.5 ? 1.2 : 2.6 + .8 * sin(atan(q.z, q.x) * 6. - uT * 2.));
  c += uGlow * base * .5 * smoothstep(.9, .1, abs(q.y)) * smoothstep(20.6, 21., length(q.xz)) * smoothstep(24., 21.5, length(q.xz)) * ao;
  // The burning disc passes in front of part of it.
  if (uLens > 0.) { vec3 to = uDisc * b, eye = uDisc * vec3(0., 0., -uLens); float cross_ = -eye.y / to.y; if (cross_ > 0. && cross_ < length(vAt)) { vec4 d = disc(eye + to * cross_, to); c = c * (1. - d.a) + d.rgb; } }
`,
  city: `  // A street at night. Everything here is in the tower's own space, but for wp and wn.
  vec3 q = vHere, L = normalize(vLook), fn = normalize(vFull), wd = uDisc * b, wp = uDisc * vAt + uDayAt, wn = uDisc * n; wp.y = abs(wp.y); float T = length(vAt), seed = vSeed.x, fine = length(fwidth(q)); bool tower = uGroup < 5;
  vec3 neon = seed < .34 ? vec3(1.,.17,.09) : seed < .68 ? vec3(1.,.50,.17) : seed < .86 ? vec3(.12,.74,1.) : vec3(.72,.86,1.), orange = vec3(1.,.50,.18);
  if (kind < 3) { if (tower) { vec3 w = plates(q + seed * 40., fn, .8); c *= mix(.75, 1.1, w.y) * (.55 + .45 * n2(vec2(dot(q.xz, vec2(1.)) * 3.1, q.y * .16 + seed * 9.))); }
    // Sodium light off the street, its neighbours' windows, and what sky there is.
    c += base * (vec3(1.,.40,.15) * (1.5 * exp(-max(wp.y, 0.) * .95) * (.65 - .35 * wn.y) + .10 * (.5 + .5 * dot(wn.xz, normalize(vec2(-wp.x, -.4))))) + vec3(.10,.17,.38) * (.55 + .45 * wn.y)) * ao; }
  if (uGroup == 7 || uGroup == 6) { // The trains: dark below, bright above, with a black face.
    float line = mod(floor(seed * 4.), 2.); vec3 lamp = line < .5 ? orange : vec3(1.,.15,.08); if (kind == 0) c *= mix(.30, .85, smoothstep(1.02, 1.08, q.y)) * (.75 + .25 * smoothstep(.012, .03, abs(fract(q.z / 3.1) - .5)));
    if (uGroup == 7 && q.z > 4.2 && kind != 4) { bool lead = seed > .5; float up = q.y, slope = smoothstep(4.6, 5.2, q.z), eye = length(vec2(abs(q.x) - .62, (up - .92) * 1.6));
      float pane = smoothstep(1.42, 1.48, up) * smoothstep(2.42, 2.36, up) * smoothstep(5.9, 6.1, q.z); vec3 glass_ = vec3(.006,.008,.014) + around_(r, .06) * (.25 + .75 * pow(1. - nv, 3.)) + (line < .5 ? vec3(1.,.78,.5) : vec3(.55,.85,1.)) * .05; c = mix(c, glass_, pane);
      c += lamp * 2.6 * smoothstep(.035, .015, abs(up - 1.20)) * slope; if (q.z > 7.2) c = mix(c, (lead ? vec3(1.,.95,.85) * 14. : vec3(1.,.05,.04) * 7.), smoothstep(.20, .15, eye)); } }
  vec3 tn = normalize(vec3(-fn.z, 1e-4, fn.x)); float along = uGroup == 4 && abs(length(q.xz) - 3.5) < .3 ? atan(q.z, q.x) * 3.55 : dot(q, tn);
  if (kind == 3 && tower && fn.y < .5) { // Rooms behind the glass: the ray goes in and finds a wall.
    vec2 S = q.y < 3.4 ? vec2(1.7, 2.1) : vec2(1.45, .95), g = vec2(along, q.y) / S, id = floor(g), f = (g - id) * S, own = id + seed * 71. + (uGroup == 4 ? 0. : floor(fn.x * 2.5) * 5. + floor(fn.z * 2.5) * 17.);
    vec3 r_ = vec3(dot(L, tn), L.y, max(-dot(L, fn), .03)), k = vec3((r_.x > 0. ? S.x - f.x : f.x) / max(abs(r_.x), 1e-4), (r_.y > 0. ? S.y - f.y : f.y) / max(abs(r_.y), 1e-4), 1.7 / r_.z), e = vec3(f, 0.) + r_ * min(k.x, min(k.y, k.z));
    float h = h2(own), on = max(step(h, .34), step(.86, h2(vec2(id.y, seed * 50.)))), v; if (q.y < 3.4) on = 1.;
    if (k.z < k.x && k.z < k.y) v = .30 + .55 * h2(floor(e.xy * vec2(3.4, 4.2)) + own) * step(e.y, S.y * .62); else if (k.y < k.x) v = r_.y > 0. ? .45 + 3.2 * step(abs(fract(e.z * 1.2) - .5), .13) * step(abs(e.x / S.x - .5), .34) : .14; else v = .34;
    v *= 1.15 - .4 * e.z; if (h2(own + 9.) > .66) v = mix(v, .34 + .10 * step(.5, fract(f.y * 9.)), .8);
    vec3 warm = mix(vec3(1.,.60,.27), vec3(.60,.80,1.), step(.62, h2(own + 3.) * .55 + h2(vec2(seed * 31., 2.)) * .45)); float near = smoothstep(.55, .16, fine);
    c = c * .8 + (vec3(.030,.055,.15) + neon * .02) * (.35 + 1.3 * pow(1. - nv, 2.)) + warm * mix(.19, on * v * (.35 + .9 * h2(own + 5.)) + .006, near) * 1.15 * (1. - .8 * pow(1. - nv, 4.)); }
  if (kind == 5) { // Screens: writing nobody reads, over slow colour.
    vec2 u = vec2(along, q.y), g = u * 1.25, id = floor(g), f = floor(fract(g) * 7.); float pick = h2(vec2(floor(id.y / 5.), seed * 40.) + floor(uT * .16 + seed * 5.)), glyph = step(.5, h2(vec2(abs(f.x - 3.), f.y) + id * 7.1 + 3.)) * step(.5, f.x) * step(f.x, 5.5) * step(.5, f.y) * step(f.y, 5.5), wave_ = .5 + .5 * sin(u.x * 1.7 + 2. * sin(u.y * .9 + uT * .5) + uT * .35);
    vec3 two = seed < .68 ? vec3(.10,.55,1.) : vec3(1.,.30,.10), back_ = mix(neon, two, smoothstep(.2, .8, wave_)) * (.22 + .5 * pow(wave_, 3.)); float ink = mix(.35, glyph, smoothstep(.22, .07, fine));
    c = (pick > .45 ? neon * .10 + mix(neon, vec3(1.), .45) * ink * 1.7 : back_ * 1.5 + vec3(1.) * ink * .55 * step(.6, h2(id.yy + 2.))) * (1. - .22 * smoothstep(.10, .04, fine) * step(.5, fract(q.y * 9.))) * 1.25; }
  if (kind == 4) { if (tower) c = neon * 3.4; else if (uGroup == 5) c = abs(abs(q.x) - 5.) > 1.6 ? vec3(1.,.66,.34) * 7. : q.y > 13. ? (q.x < 0. ? orange : vec3(1.,.14,.07)) * 2.6 : vec3(1.,.5,.2) * 2.;
    else if (uGroup == 8) c = q.z < -30. ? vec3(.15,.62,1.) * 9. : q.y > 10. ? vec3(1.,.06,.04) * 6. * (.5 + .5 * sin(uT * 2.)) : abs(q.x) > 7. ? vec3(.2,.7,1.) * 3. : abs(q.x) > 5. ? vec3(1.,.55,.2) * 2.2 : vec3(1.,.86,.62) * 5.;
    else { float code = floor(seed * 4.), line = mod(code, 2.); bool lead = code > 1.; vec3 lamp = line < .5 ? vec3(1.,.78,.5) : vec3(.55,.85,1.); c = uGroup == 7 && q.z > 7.9 ? (lead ? vec3(1.,.95,.85) * 11. : vec3(1.,.04,.05) * 5.) : q.y < 1. ? (line < .5 ? orange : vec3(1.,.15,.08)) * 3.2 : lamp * (.8 + .9 * h2(vec2(floor(q.z / 1.55), seed * 9.))) * (.55 + .45 * smoothstep(1.25, 1.8, q.y)); } }
  // The freighter's engines on its own stern.
  if (uGroup == 8 && kind < 3) c += base * vec3(.15,.62,1.) * 1.6 * smoothstep(-22., -44., q.z) * (.3 + .7 * ao);
  { vec3 F = vec3(.030,.042,.130); float hz = 1. - exp(-T * .05); c = mix(F * (.5 + 1.6 * exp(-max(wd.y, 0.) * 5.)) + vec3(.36,.12,.055) * exp(-abs(wd.y - .02) * 9.) * .5, c, exp(-T * (uGroup == 8 ? .035 : .062))); c += (vec3(.26,.105,.040) * exp(-max(wp.y, 0.) * .55) + vec3(.02,.07,.20)) * hz * .42; }
`,
  tunnel: `  vec3 q = vHere, wd = uDisc * b, wp = uDisc * vAt + uDayAt, wn = uDisc * n; float T = length(vAt), seed = vSeed.x, R = length(q.xy); vec2 m_ = wp.xy - way(wp.z);
  if (kind == 5 && R > 29.9) { float gz = abs(wp.z - GAP * floor(wp.z / GAP + .5)); c = script(atan(m_.y, m_.x) / (2. * PI) + .5, wp.z, T) * 2.1 * (.35 + .65 * ao) + vec3(0.0046,0.016,0.0115) + vec3(0.023,0.2,0.1152) * .5 * exp(-gz * 1.6) * ao; }
  else if (kind != 4) { // Every gate is a ring of light, and lights what is near it.
    c *= .20 * ao; float g = floor(wp.z / GAP) * GAP; for (int i = 0; i < 2; i++) { vec3 l_ = vec3(normalize(m_) * 1.95, g + float(i) * GAP) - vec3(m_, wp.z); float d = dot(l_, l_); l_ /= sqrt(d); c += (base * (1. - met * .5) * max(dot(wn, l_) * .75 + .25, 0.) + F0 * .5 * pow(max(dot(wn, normalize(l_ - wd)), 0.), 24.)) * vec3(1.1,2.5,2.0) * ao * ao / (d * (1. + d * .8) + .30); }
    
    // The lamps along the girders, on whatever faces them.
    if (uGroup < 2) { float s = PI / 4., an = atan(q.x, q.y); an = mod(an + s * .5, s) - s * .5; vec2 to = vec2(-sin(an) * R, 25.6 - cos(an) * R) * .1; float d = dot(to, to), up = dot(q.xy, wn.xy) / R; c += base * (uGroup == 0 ? vec3(1.6,2.6,2.2) : vec3(.6,1.,.85)) * .08 * ao * ao * (.35 - .65 * up) / (d + .03) * step(up, .5); }
    c += base * vec3(.010,.070,.055) * ao; if (uGroup == 2) c += base * vec3(1.,.36,.07) * 1.6 * exp(-abs(abs(q.z) - 4.) * 1.4) * smoothstep(3., 1., abs(R - 27.6)) * ao; }
  else if (uGroup < 2) { float led = h2(floor(q.xy * 1.3) + floor(q.z * 1.1) + seed * 31.); c = R < 26.9 ? vec3(.62,1.,.84) * (.9 + 3.2 * pow(.5 + .5 * sin(wp.z * .55 - uT * 4.), 6.)) : R < 28.6 && uGroup == 1 && abs(q.x) + abs(q.y) > 0. ? vec3(.12,1.,.58) * 2.2 : (led > .82 ? vec3(1.,.45,.10) : led > .7 ? vec3(.75,1.,1.) : vec3(.10,1.,.55)) * (1.2 + 1.4 * smoothstep(-.3, .3, sin(uT * (.6 + led * 1.6) + led * 40.))); }
  else c = uGroup == 2 ? vec3(1.,.38,.08) * 3.2 : uGroup == 3 ? (R < 20. ? vec3(.7,1.,.95) * 4.2 : vec3(.12,1.,.58) * 3.) : vec3(.5,1.,.8) * 3.4;
  // What rushes past the lens is dimmer, or it would flicker there.
  c *= mix(.30, 1., smoothstep(1.6, 4.6, T));
  { float k = pow(max(b.z, 0.), 26.); c = mix(END * (.30 + 1.5 * k), c, exp(-T * .052)) + hung(uDayAt, wd, T) * (.7 + .8 * k); }
`,
  titan: `  vec3 q = vHere, flat3 = normalize(vFull), red = uFire; float R = length(q.xy), blurred = length(fwidth(q));
  // Thousands of small windows are what make it big. Too far to tell apart, they are a haze.
  if (kind < 2) { vec3 w = plates(q + 31., flat3, 1.9), v = plates(q + 11., flat3, 3.4); float near = smoothstep(.20, .05, blurred), hull = smoothstep(-27.5, -26.5, q.z); vec3 warm = mix(vec3(1.,.72,.42), red * .8, step(.93, w.y)); c += warm * mix(.018, w.z * 1.7 + v.z * step(.5, w.y) * .8, near) * step(abs(flat3.y), .6) * hull * min(uHeat, 1.3); c *= mix(.72, 1., v.x) * (.8 + .35 * v.y); }
  // The furnace between the decks breathes, and lights what is close to it.
  if (kind == 4) { float cell = h2(floor(vec2(q.z + .5, q.y * .87 + .5))); c = red * uHeat * (q.z > 29. ? 3.2 : q.z < -32. ? 1.6 + .5 * sin(uT * 3.) : (.22 + 1.25 * pow(.5 + .5 * sin(q.z * .35 - uT * 2.2), 3.) + .9 * step(.88, cell)) * step(.18, cell)); }
  c += red * base * (3.2 * smoothstep(3.4, 1.2, abs(q.y)) * smoothstep(-31., -28., q.z) * (.45 + .55 * pow(.5 + .5 * sin(q.z * .35 - uT * 2.2), 2.)) + (q.z < -24. ? 1.9 * exp(-abs(R - 4.6) * .7) * exp(-max(q.z + 33., 0.) * .25) : 0.)) * (.35 + .65 * ao) * uHeat;
  if (kind == 3 && q.z < -29.) { float an = atan(q.y, q.x), rays = .35 + .65 * n2(vec2(an * 14., R * .9 - uT * .5)), rings = .55 + .45 * smoothstep(.2, .3, abs(fract(R * 1.6) - .5)); c = (red * (smoothstep(4.6, .3, R) * rays * rings * 1.5 + .12) * (.85 + .15 * sin(uT * 3.)) + vec3(1.,.60,.38) * smoothstep(1.5, .4, R) * 6.) * uHeat; }
  // Torn metal, still hot.
  if (uBreak > 0.) c += mix(vec3(1.3,.17,.03), vec3(1.,.62,.28), pow(n2(q.xy * 1.7 + uT * .2), 2.)) * (.25 + 4.5 * pow(n2(q.xy * 3.1 - uT * .3 + q.z), 2.)) * uHeat * smoothstep(1.5, .0, abs(q.z));
  // Air between it and us: nothing small has any.
  c = mix(c, around_(b, .9) * .8 + red * .006, 1. - exp(-length(vAt) * .0052));
`,
};
// A station is behind its star, or under the sea, where the world says so.
const BEFORE = { ring: `  // Right behind the hole there is nowhere left to see it.
  if (uLens > 0. && vAt.z > uLens && dot(vAt.xy, vAt.xy) / (vAt.z * vAt.z) < 2.17 * (vAt.z - uLens) / (uLens * vAt.z)) discard;
  { vec3 d = normalize(vAt); float far = length(vAt), on = dot(uKey, d), miss = dot(uKey, uKey) - on * on; if (uHide > 0. && miss < uHide * uHide && far > on - sqrt(uHide * uHide - miss)) discard;
    if (uSea > 0. && 1. / max(texture(uDeep, gl_FragCoord.xy / uRes).a, .012) < min(far - .25, 60.)) discard; }
` };
const SKIN_F = (kind) => `#version 300 es
precision highp float; precision highp sampler2DShadow; in vec3 vAt, vOut, vHere, vPosed, vFull; in vec2 vPaint; flat in int kind; out vec4 o;
uniform sampler2D uA, uColour, uStuff, uBumps; uniform sampler2DShadow uShade; uniform vec3 uKey, uLamp, uFire; uniform mat3 uBack, uSun; uniform vec4 uTile; uniform float uT, uBoost, uShown, uSize, uHeat, uBreak;
${["titan", "ring", "city", "tunnel"].includes(kind) ? BASICS + KIT : ""}${kind === "tunnel" ? TUNNEL + "uniform vec3 uDayAt; uniform mat3 uDisc; uniform highp int uGroup; flat in vec2 vSeed;" : ""}${kind === "city" ? "uniform vec3 uDayAt; uniform mat3 uDisc; uniform highp int uGroup; in vec3 vLook; flat in vec2 vSeed;" : ""}${kind === "ring" ? `uniform sampler2D uDeep; uniform vec2 uRes; uniform vec3 uGlow, uDay, uDayAt; uniform mat3 uDisc; uniform float uHide, uLens, uSea;` + DISC : ""}
vec3 around_(vec3 r, float rough){ vec2 m = r.xy / (1.15 + abs(r.z)); return textureLod(uA, .5 + .5 * m, 1. + rough * 6.).rgb; }
float noise(vec2 p){ return fract(52.9829189 * fract(dot(p, vec2(.06711056, .00583715)))); }
void main(){ float grit = noise(gl_FragCoord.xy + fract(uT * 7.) * 61.); ${kind === "city" || kind === "tunnel" ? "" : "if (grit > uShown) discard;"}
${BEFORE[kind] || ""}  vec3 b = normalize(vAt), n = normalize(vOut), dx = dFdx(vAt), dy = dFdy(vAt), c; vec2 ux = dFdx(vPaint), uy = dFdy(vPaint);
  vec4 colour = texture(uColour, vPaint), stuff = texture(uStuff, vPaint); vec3 k = texture(uBumps, vPaint).xyz * 2. - 1.;
  vec3 flat_ = cross(dx, dy); float s = dot(flat_, n) < 0. ? -1. : 1.; vec3 py = cross(dy, n) * s, px = cross(n, dx) * s, t = py * ux.x + px * uy.x, u = py * ux.y + px * uy.y; float m = max(dot(t, t), dot(u, u)); if (kind != 3 && m > 1e-24) n = normalize(mat3(t / sqrt(m), u / sqrt(m), n) * k);
  ${kind === "tunnel" ? "if (dot(n, b) > 0.) n = reflect(n, b);" : ""}
  float ao = stuff.r, rough = stuff.g, met = stuff.b; vec3 base = colour.rgb, l = normalize(uKey${kind === "ring" ? " - vAt" : ""}), h = normalize(l - b);
  // Bumps too small to see make it duller, rather than sparkle.
  vec3 wx = dFdx(n), wy = dFdy(n); rough = sqrt(sqrt(clamp(pow(rough, 4.) + min(.6 * (dot(wx, wx) + dot(wy, wy)), .20), .002, 1.)));
  if (kind == 3) { base = vec3(.010); met = 1.; rough = .04; }
  float nv = max(dot(n, -b), .04), nl = max(dot(n, l), 0.), nh = max(dot(n, h), 0.), lh = max(dot(l, h), 0.), sh = 1.;
  if (uTile.z > 0. && nl > 0.) { vec3 q = uSun * (vPosed + normalize(transpose(uBack) * vOut) * ${(REACH[kind] * 0.006).toFixed(4)}); q = vec3(q.xy * uTile.z + uTile.xy, q.z * uTile.w) * .5 + .5; float a = grit * 6.283; sh = 0.; for (int i = 0; i < 6; i++) { a += 2.4; sh += texture(uShade, vec3(q.xy + vec2(cos(a), sin(a)) * sqrt((float(i) + .5) / 6.) * .0011, q.z - .0012)); } sh /= 6.; }
  float a2 = pow(rough, 4.), D = a2 / (3.14159 * pow(nh * nh * (a2 - 1.) + 1., 2.)), V = .25 / max(lh * lh * (rough + .5), .05);
  vec3 F0 = mix(vec3(.05), base, met), F = F0 + (1. - F0) * pow(1. - lh, 5.), r = reflect(b, n), Fe = F0 + (max(vec3(1. - rough), F0) - F0) * pow(1. - nv, 5.); float so = clamp(pow(nv + ao, exp2(-16. * rough - 1.)) - 1. + ao, 0., 1.);
  c = base * (1. - met) * (uLamp * nl * sh * ${kind === "titan" ? ".20" : ".32"} + around_(n, 1.) * 1.0 * ao + uLamp * .030 * ao) + uLamp * F * min(D * V, 24.) * nl * sh * .32 + around_(r, rough) * Fe * so * 1.35 + uLamp * pow(1. - nv, 4.) * .07 * ao;
${LIGHTS[kind]}  o = vec4(min(max(c, 0.), 30.), 0.); }`;
// Exhaust: heat close to the line behind an engine, at its own depth so that
// whatever is in front of it hides it.
const FLAME_F = `#version 300 es
precision highp float; out vec4 o; uniform vec2 uRes, uJit; uniform vec3 uAt, uFire; uniform mat3 uBack; uniform float uSize, uBoost, uSide, uShown;
void main(){ vec2 p = (2. * (gl_FragCoord.xy + uJit) - uRes) / uRes.y; mat3 to = transpose(uBack); vec3 ray = normalize(vec3(p * .72, 1.)), a = to * -uAt / uSize, b = to * ray, e = vec3(.40 * uSide, -.035, -1.0), w = a - e;
  float L = 1.0 + 2.2 * uBoost, bz = b.z, den = 1. - bz * bz, along = clamp(den < 1e-4 ? 0. : (w.z - bz * dot(w, b)) / den, -L, 0.), t = dot(e + vec3(0., 0., along) - a, b); if (t < .05) { t = .05; along = clamp(a.z + b.z * t - e.z, -L, 0.); }
  float far = ray.z * t * uSize; gl_FragDepth = clamp(.5 + .5 * (far * 1.0004 - .10002) / max(far, .01), 0., 1.);
  float dist = length(a + b * t - e - vec3(0., 0., along)), z = clamp(-along / L, 0., .9999), wide = .066 * (1. - z * .75) + .008, g = exp(-dist * dist / (wide * wide)) * pow(1. - z, 1.4), ring = .75 + .45 * sin(along * 26.) * (1. - z);
  o = vec4(min((uFire * g * ring * (2.4 + 3.6 * uBoost) + vec3(1.) * g * g * (1. - z) * 3. + uFire * .012 / (dist * dist + .02) * (1. - z) * (.5 + uBoost)) * uShown, 30.), 0.); }`;

// A light seen through the dark, whether or not a ray lands on it.
const HALO_F = `#version 300 es
precision highp float; out vec4 o; uniform vec2 uRes, uJit; uniform vec3 uAt, uFire; uniform float uSize, uSide, uShown;
void main(){ vec2 p = (2. * (gl_FragCoord.xy + uJit) - uRes) / uRes.y; vec3 b = normalize(vec3(p * .72, 1.)), e = b * dot(uAt, b) - uAt; if (uAt.z < .1) discard; float d = length(e) / uSize, z = uAt.z - .25 * uSize * (uSide > 0. ? 8. : 1.); gl_FragDepth = clamp(.5 + .5 * (z * 1.0004 - .10002) / max(z, .06), 0., 1.);
  o = vec4(uFire * uShown * (uSide > 0. ? .16 / (1. + d * d * .16) + .10 * exp(-abs(e.y) / uSize * 1.4) * exp(-d * .07) : smoothstep(1.6, .2, d) / (d * d + .010)), 0.); }`;

export const MESH_SHADERS = { dark: [DARK_F, DARK_V], flame: [FLAME_F], halo: [HALO_F], ...Object.fromEntries(Object.keys(REACH).map((k) => [`${k}Skin`, [SKIN_F(k), SKIN_V(k)]])) };
const SHEET = 2048, NAMES = ["uRes", "uJit", "uAt", "uBack", "uSun", "uSize", "uBig", "uSide", "uTile", "uA", "uColour", "uStuff", "uBumps", "uShade", "uKey", "uLamp", "uFire", "uT", "uBoost", "uShown", "uHeat", "uBreak", "uFrame", "uOff", "uLens", "uDeep", "uGlow", "uDay", "uDayAt", "uDisc", "uHide", "uSea", "uMany", "uFar", "uGroup", "uFlip"];
// The turn in ship.js's back(), as a matrix: roll, then pitch, then yaw.
export const turnOf = ([yaw, pitch, roll]) => {
  const spin = (a, i, j) => (v) => { const w = [...v], c = Math.cos(a), s = Math.sin(a); w[i] = c * v[i] + s * v[j]; w[j] = -s * v[i] + c * v[j]; return w; };
  const back = (v) => spin(-yaw, 0, 2)(spin(-pitch, 1, 2)(spin(-roll, 0, 1)(v)));
  return [...back([1, 0, 0]), ...back([0, 1, 0]), ...back([0, 0, 1])];
};
// Axes across, up and towards the sun, as rows, in the craft's own space.
const sunOf = (key, back) => {
  const long = Math.hypot(...key), l = [0, 1, 2].map((i) => (back[i * 3] * key[0] + back[i * 3 + 1] * key[1] + back[i * 3 + 2] * key[2]) / long);
  const a = Math.abs(l[1]) < 0.9 ? [0, 1, 0] : [1, 0, 0], cross = (p, q) => [p[1] * q[2] - p[2] * q[1], p[2] * q[0] - p[0] * q[2], p[0] * q[1] - p[1] * q[0]];
  const x = cross(a, l), k = Math.hypot(...x), X = x.map((v) => v / k), Y = cross(l, X);
  return [X[0], Y[0], -l[0], X[1], Y[1], -l[1], X[2], Y[2], -l[2]];
};

export function createMeshes(gl, start, small, changed) {
  const kinds = {}, later = gl.getExtension("KHR_parallel_shader_compile"), grip = gl.getExtension("EXT_texture_filter_anisotropic");
  let sheet = null, tools = null;
  const picture = async (src, main) => {
    const blob = await (await fetch(src)).blob(), options = { imageOrientation: "flipY", premultiplyAlpha: "none", colorSpaceConversion: "none" };
    const image = await createImageBitmap(blob, options), tex = gl.createTexture();
    if (gl.isContextLost()) throw new Error("lost");
    gl.activeTexture(gl.TEXTURE0); gl.bindTexture(gl.TEXTURE_2D, tex); gl.texImage2D(gl.TEXTURE_2D, 0, main ? gl.SRGB8_ALPHA8 : gl.RGBA8, gl.RGBA, gl.UNSIGNED_BYTE, image); image.close();
    gl.generateMipmap(gl.TEXTURE_2D); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, gl.LINEAR_MIPMAP_LINEAR); if (grip) gl.texParameteri(gl.TEXTURE_2D, grip.TEXTURE_MAX_ANISOTROPY_EXT, 4);
    return tex;
  };
  const load = async (kind) => {
    const packed = (await fetch(url(`${kind}.bin`))).body.pipeThrough(new DecompressionStream("gzip"));
    const [data, ...skins] = await Promise.all([new Response(packed).arrayBuffer(), ...["colour", "stuff", "normal"].map((name, i) => picture(url(`${kind}-${name}${small ? "-small" : ""}.webp`), i === 0))]), head = new DataView(data), corners = head.getUint32(0, true), count = head.getUint32(4, true), big = head.getFloat32(8, true);
    const vao = gl.createVertexArray(); gl.bindVertexArray(vao);
    gl.bindBuffer(gl.ARRAY_BUFFER, gl.createBuffer()); gl.bufferData(gl.ARRAY_BUFFER, new Uint8Array(data, 16, corners * 16), gl.STATIC_DRAW);
    for (const [at, size, type, from] of [[1, 4, gl.SHORT, 0], [2, 3, gl.BYTE, 8], [3, 2, gl.UNSIGNED_SHORT, 12]]) { gl.enableVertexAttribArray(at); gl.vertexAttribPointer(at, size, type, true, 16, from); }
    gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER, gl.createBuffer()); gl.bufferData(gl.ELEMENT_ARRAY_BUFFER, new Uint8Array(data, 16 + corners * 16, count * 4), gl.STATIC_DRAW);
    gl.bindVertexArray(null);
    // Several models in one file: where the corners of each begin, how
    // many there are, and how many are enough from far off (models/order.py).
    const table = new DataView(data, 16 + corners * 16 + count * 4), groups = Array.from({ length: head.getUint32(12, true) }, (_, i) => [0, 4, 8].map((k) => table.getUint32(i * 12 + k, true)));
    kinds[kind] = { groups, vao, count, big, reach: REACH[kind], skins, shown: 0 };
  };
  const prepare = () => {
    if (tools) return tools.ok;
    const names = Object.keys(MESH_SHADERS), made = names.map((n) => start[n]?.program); if (made.includes(undefined)) return false;
    if (later && made.some((it) => !gl.getProgramParameter(it, later.COMPLETION_STATUS_KHR))) return false;
    tools = { ok: made.every((it, i) => gl.getProgramParameter(it, gl.LINK_STATUS) || console.warn("universe: mesh", i, gl.getProgramInfoLog(it), gl.getAttachedShaders(it).map((s) => gl.getShaderInfoLog(s)).join())) };
    names.forEach((n, i) => { tools[n] = { program: made[i], at: Object.fromEntries(NAMES.map((u) => [u, gl.getUniformLocation(made[i], u)])) }; });
    const tex = gl.createTexture(), fbo = gl.createFramebuffer(); gl.activeTexture(gl.TEXTURE0); gl.bindTexture(gl.TEXTURE_2D, tex);
    gl.texStorage2D(gl.TEXTURE_2D, 1, gl.DEPTH_COMPONENT24, SHEET, SHEET);
    for (const [key, value] of [[gl.TEXTURE_MIN_FILTER, gl.LINEAR], [gl.TEXTURE_MAG_FILTER, gl.LINEAR], [gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE], [gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE], [gl.TEXTURE_COMPARE_MODE, gl.COMPARE_REF_TO_TEXTURE], [gl.TEXTURE_COMPARE_FUNC, gl.LEQUAL]]) gl.texParameteri(gl.TEXTURE_2D, key, value);
    gl.bindFramebuffer(gl.FRAMEBUFFER, fbo); gl.framebufferTexture2D(gl.FRAMEBUFFER, gl.DEPTH_ATTACHMENT, gl.TEXTURE_2D, tex, 0); sheet = { tex, fbo };
    return tools.ok;
  };
  const both = (at, it, times = 1, [first, count] = [0, it.count]) => { gl.bindVertexArray(it.vao); for (const side of [1, -1]) { gl.uniform1f(at.uSide, side); gl.frontFace(side > 0 ? gl.CW : gl.CCW); gl.drawElementsInstanced(gl.TRIANGLES, count, gl.UNSIGNED_INT, first * 4, times); } };
  const bind = (at, list) => list.forEach(([name, tex], i) => { gl.activeTexture(gl.TEXTURE0 + i); gl.bindTexture(gl.TEXTURE_2D, tex); gl.uniform1i(at[name], i); });

  return {
    fetch(kind) { if (!REACH[kind] || kind in kinds) return; kinds[kind] = null; load(kind).then(changed).catch((why) => { kinds[kind] = false; if (!gl.isContextLost()) console.warn(`universe: ${kind} stays simple`, why); }); },
    // How much of it is there to be drawn: it fades in over its stand-in.
    has: (kind) => (kinds[kind] && prepare() ? kinds[kind].shown : 0),
    settled: (kind) => kinds[kind] === false || tools?.ok === false || Boolean(kinds[kind] && prepare()),
    step(dt, now) { for (const it of Object.values(kinds)) if (it) it.shown = now ? 1.01 : Math.min(1.01, it.shown + dt); },
    // Works out all their shadows at once, before anything is drawn.
    plan(crafts) {
      const list = crafts.filter((it) => kinds[it.kind || "ship"] && prepare()); if (!list.length) return;
      for (const it of list) { it.back = turnOf(it.uTurn); it.sun = sunOf(it.uKey, it.back); it.tile = [0, 0, 0, 0]; }
      const near = [...list].sort((a, b) => a.uAt[2] / a.uSize - b.uAt[2] / b.uSize).slice(0, 4), { program, at } = tools.dark, half = 1 / 2;
      gl.useProgram(program); gl.bindFramebuffer(gl.FRAMEBUFFER, sheet.fbo); gl.viewport(0, 0, SHEET, SHEET); gl.enable(gl.DEPTH_TEST); gl.depthMask(true); gl.clear(gl.DEPTH_BUFFER_BIT);
      near.forEach((it, i) => { const mesh = kinds[it.kind || "ship"]; it.tile = [(i % 2) - half, (i >> 1) - half, half / mesh.reach, 1 / mesh.reach]; gl.uniformMatrix3fv(at.uSun, false, it.sun); gl.uniform1f(at.uBig, mesh.big); gl.uniform4fv(at.uTile, it.tile); gl.uniform1f(at.uBreak, it.uBreak || 0); both(at, mesh); });
      gl.disable(gl.DEPTH_TEST); gl.bindVertexArray(null);
    },
    // Gives a picture a depth buffer of its own size.
    depth(to) { to.deep ||= gl.createRenderbuffer(); gl.bindFramebuffer(gl.FRAMEBUFFER, to.fbo); gl.bindRenderbuffer(gl.RENDERBUFFER, to.deep); gl.renderbufferStorage(gl.RENDERBUFFER, gl.DEPTH_COMPONENT24, to.w, to.h); gl.framebufferRenderbuffer(gl.FRAMEBUFFER, gl.DEPTH_ATTACHMENT, gl.RENDERBUFFER, to.deep); },
    clear(to) {
      if (!to.deep) this.depth(to);
      gl.bindFramebuffer(gl.FRAMEBUFFER, to.fbo);
      gl.disable(gl.SCISSOR_TEST); gl.depthMask(true); gl.clear(gl.DEPTH_BUFFER_BIT);
    },
    // The stations and the city (sets.js), straight onto the world they belong to.
    build(to, set, room, deep, { uT, uJit, flip = false }) {
      const kind = set[0]?.kind, mesh = kinds[kind]; if (!mesh || !prepare()) return;
      this.clear(to); gl.viewport(0, 0, to.w, to.h); gl.enable(gl.DEPTH_TEST); gl.disable(gl.BLEND); if (kind === "city" && !flip) gl.enable(gl.CULL_FACE);
      const { program, at } = tools[`${kind}Skin`]; gl.useProgram(program); bind(at, [["uA", room.tex], ["uColour", mesh.skins[0]], ["uStuff", mesh.skins[1]], ["uBumps", mesh.skins[2]], ["uShade", sheet.tex], ["uDeep", deep?.tex || null]]);
      gl.uniform2f(at.uRes, to.w, to.h); gl.uniform2f(at.uJit, ...uJit); gl.uniform1f(at.uBig, mesh.big); gl.uniform1f(at.uT, uT); gl.uniform1f(at.uShown, mesh.shown); gl.uniform4f(at.uTile, 0, 0, 0, 0);
      for (const it of set) {
        gl.uniform3f(at.uAt, ...it.at); gl.uniformMatrix3fv(at.uBack, false, it.back); gl.uniform1f(at.uSize, it.size); gl.uniform4f(at.uFrame, ...it.frame); gl.uniform2f(at.uOff, ...it.off); gl.uniform1f(at.uLens, it.lens || 0); gl.uniform1f(at.uHide, it.hide); gl.uniform1f(at.uSea, it.sea || 0);
        for (const [name, v] of [["uKey", it.sun], ["uLamp", it.lamp], ["uGlow", it.glow], ["uDay", it.day], ["uDayAt", it.dayAt]]) gl.uniform3f(at[name], ...v);
        gl.uniformMatrix3fv(at.uDisc, false, it.disc || it.back);
        if (it.many) { const n = Math.min(it.many.length / 4, 128); gl.uniform4fv(at.uMany, it.many, 0, n * 4); gl.uniform1i(at.uGroup, it.group); gl.uniform1f(at.uFar, it.far); gl.uniform1f(at.uFlip, flip ? 1 : 0); const [first, all, big] = mesh.groups[it.group]; both(at, mesh, n, [first, it.away || flip ? big : all]); } else both(at, mesh, 6);
      }
      gl.bindVertexArray(null); gl.disable(gl.CULL_FACE); gl.frontFace(gl.CCW); gl.disable(gl.DEPTH_TEST); gl.activeTexture(gl.TEXTURE0);
    },
    draw(to, it, room, { uT, uJit }) {
      const kind = it.kind || "ship", mesh = kinds[kind], heat = it.uHeat ?? 1, a = it.back;
      // It never fills the lens, even if it flies through it.
      const near = kind === "hunter" ? Math.min(1.01, Math.max(0, Math.hypot(...it.uAt) / it.uSize - 0.9) / 1.1) : 1.01, shown = Math.min(mesh.shown, near); if (shown <= 0) return;
      gl.bindFramebuffer(gl.FRAMEBUFFER, to.fbo); gl.viewport(0, 0, to.w, to.h); gl.enable(gl.DEPTH_TEST);
      const take = ({ program, at }) => { gl.useProgram(program); gl.uniform2f(at.uRes, to.w, to.h); gl.uniform2f(at.uJit, ...uJit); gl.uniform3f(at.uAt, ...it.uAt); gl.uniform3f(at.uFire, ...it.uFire); gl.uniformMatrix3fv(at.uBack, false, it.back); gl.uniform1f(at.uSize, it.uSize); gl.uniform1f(at.uBoost, it.uBoost || 0); gl.uniform1f(at.uShown, shown); gl.uniform1f(at.uHeat, heat); gl.uniform1f(at.uBreak, it.uBreak || 0); return at; };
      let at = take(tools[`${kind}Skin`]); gl.disable(gl.BLEND);
      bind(at, [["uA", room.tex], ["uColour", mesh.skins[0]], ["uStuff", mesh.skins[1]], ["uBumps", mesh.skins[2]], ["uShade", sheet.tex]]);
      gl.uniform3f(at.uKey, ...it.uKey); gl.uniform3f(at.uLamp, ...it.uLamp); gl.uniformMatrix3fv(at.uSun, false, it.sun); gl.uniform1f(at.uBig, mesh.big); gl.uniform4fv(at.uTile, it.tile); gl.uniform1f(at.uT, uT);
      both(at, mesh); gl.bindVertexArray(null);
      gl.enable(gl.BLEND); gl.blendFunc(gl.ONE, gl.ONE); gl.depthMask(false);
      if (kind === "ship") { at = take(tools.flame); for (const side of [1, -1]) { gl.uniform1f(at.uSide, side); gl.drawArrays(gl.TRIANGLES, 0, 3); } }
      else if (!it.uBreak) for (const [z, power] of kind === "titan" ? [[-32, heat]] : [[-0.72, 0.03], [0.5, 0.02 * (Math.max(0, -a[8]) + 0.15)]]) { at = take(tools.halo); gl.uniform3f(at.uAt, ...it.uAt.map((v, i) => v + a[6 + i] * z * it.uSize)); gl.uniform1f(at.uSide, kind === "titan" ? 1 : -1); gl.uniform1f(at.uShown, power * shown); gl.drawArrays(gl.TRIANGLES, 0, 3); }
      gl.depthMask(true);
      gl.disable(gl.DEPTH_TEST); gl.activeTexture(gl.TEXTURE0);
    },
  };
}
