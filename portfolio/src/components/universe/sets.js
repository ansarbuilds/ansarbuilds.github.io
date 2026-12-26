/* Where the modelled stations stand in each world. Every world in worlds.js has
   a camera of its own, written in its shader; the same one is worked out here,
   so that real geometry lands exactly where the world was drawn round it.

   A piece is { kind, at, back, size, frame, off, sun, lamp, ... }: `back` turns
   the model into the camera's space, and a point s = xy / z there is drawn at
   p = frame * s + off, p being the picture's own -1 to 1 up its height. */
const turn = (a, i, j) => (v) => { const w = [...v], c = Math.cos(a), s = Math.sin(a); w[i] = c * v[i] + s * v[j]; w[j] = -s * v[i] + c * v[j]; return w; };
const chain = (...steps) => (v) => steps.reduce((w, f) => f(w), v);
// Columns of a turning, and its undoing (rows and columns swapped).
const matrix = (f) => [...f([1, 0, 0]), ...f([0, 1, 0]), ...f([0, 0, 1])];
const undo = (m) => [m[0], m[3], m[6], m[1], m[4], m[7], m[2], m[5], m[8]];
const times = (m, v) => [0, 1, 2].map((i) => m[i] * v[0] + m[i + 3] * v[1] + m[i + 6] * v[2]);
const join = (a, b) => [...times(a, b.slice(0, 3)), ...times(a, b.slice(3, 6)), ...times(a, b.slice(6, 9))];
const flat = (k, [x, y] = [0, 0], a = 0) => ({ frame: [Math.cos(a) / k, -Math.sin(a) / k, Math.sin(a) / k, Math.cos(a) / k], off: [x, y] });
const ring = (R, back, at, more) => ({ kind: "ring", size: R / 20, back, at, sun: at, hide: 0, glow: [1, 1, 1], day: [0, 0, 0], dayAt: [0, 1, 0], ...more });

// The city, ten model units to a block: five towers, then the rest by number.
const TRACK = 5, CAR = 6, CAB = 7, FREIGHTER = 8, chance = (x, y, k) => { const v = Math.sin(x * 127.1 + y * 311.7 + k * 74.7) * 43758.5453; return v - Math.floor(v); };
export const ROWS = { small: 13, full: 27 };

const GAP = 6.5, way = (z) => [Math.sin(z * 0.085) * 1.5, Math.cos(z * 0.067) * 1.5];
const CAST = {
  // Eight slices of wall to a bay, and in the middle of each a gate of three rings.
  offline(t, look, k0, go, upright, rows) {
    const z0 = t * 3.1 - k0 * 5, [x, y] = way(z0).map((v) => v * 0.92), next = way(z0 + 7), to = [next[0] - x + Math.sin(t * 0.21) * 0.5 + look[0] * 1.2, next[1] - y + Math.cos(t * 0.17) * 0.5 + look[1] * 1.2, 7], long = Math.hypot(...to), f = to.map((v) => v / long), flat_ = Math.hypot(f[0], f[2]);
    const X = [f[2] / flat_, 0, -f[0] / flat_], Y = [f[1] * X[2], f[2] * X[0] - f[0] * X[2], -f[1] * X[0]], roll = turn(Math.sin(t * 0.1) * 0.3 + k0 * 1.4 + go * 0.25, 0, 1), cam = [...roll(X), ...roll(Y), ...roll(f)], many = Array.from({ length: 10 }, () => []);
    for (let bay = Math.round(z0 / GAP), end = bay + (rows === ROWS.full ? 8 : 6); bay < end; bay++) {
      const z = bay * GAP - z0, put = (kind, angle, own) => many[z > 15 ? kind + 5 : kind].push(z, angle, own, 0), spin = bay * 1.7 + t * (0.1 + 0.14 * chance(bay, 0, 1)) * (bay % 2 ? 1 : -1);
      for (let i = 0; i < 8; i++) put((i + bay) % 2 ? 0 : 1, (i / 4) * Math.PI, chance(bay, i, 2));
      for (let i = 0; i < 6; i++) { const a = (i / 3) * Math.PI; put(2, a, chance(bay, i, 3)); put(3, a + spin, chance(bay, i, 4)); put(4, a - spin * 2.3, chance(bay, i, 5)); }
    }
    return many.map((list, i) => ({ kind: "tunnel", group: i % 5, away: i > 4, many: list, size: 0.1, at: [0, 0, 0], back: undo(cam), disc: cam, dayAt: [x, y, z0], ...flat(1 / 1.15), sun: [0, 0, 1], lamp: [1.4, 4.6, 2.8], glow: [1, 1, 1], day: [0, 0, 0], hide: 0, far: 60 })).filter((it) => it.many.length);
  },
  hermione(t, look, k0, go, upright, rows, wide) {
    const cam = matrix(chain(turn(0.05 * Math.sin(t * 0.13), 0, 1), turn(-0.1 * Math.sin(t * 0.09) - look[0] * 0.3, 0, 2), turn(look[1] * 0.1, 1, 2), turn(-k0 * 0.75, 1, 2), turn(go * 0.22, 0, 2))), eye = undo(cam);
    const from = [0.02 + 0.1 * Math.sin(t * 0.13), 1.98 + 0.12 * Math.sin(t * 0.11) + k0 * 5.5 + Math.max(-go, 0) * 0.8, t * 1.25 - k0 * 9], many = Array.from({ length: 18 }, () => []);
    // Each has a place, and in one number its quarter turns and its own chance.
    const put = (kind, x, y, z, quarter, own, reach) => { const at = [x - from[0], y - from[1], z - from[2]], v = times(eye, at); if (v[2] > -reach && Math.abs(v[0]) < Math.max(v[2], 0) * 0.86 * wide + reach * 1.6) many[v[2] > 11 ? kind + 9 : kind].push(...at, quarter + 0.01 + own * 0.98); };
    const first = Math.floor(from[2]) - 1;
    for (let z = first; z < from[2] + rows; z++) {
      for (const x of [-3, -2, 1, 2]) { const h = chance(x, z, 1), side = x === -2 || x === 1; put(h < 0.27 ? 0 : h < 0.5 ? 1 : h < 0.62 ? 2 : h < 0.85 ? 3 : 4, x + 0.5, 0, z + 0.5, side ? 2 * Math.floor(chance(x, z, 2) * 2) : Math.floor(chance(x, z, 2) * 4), chance(x, z, 3), side ? 1 : 1.4); }
    }
    for (let z = Math.floor(first / 3) * 3; z < from[2] + 45; z += 3) put(TRACK, 0, 0, z + 0.5, 0, 0, 2.6);
    [[-0.5, 1, 7.5], [0.5, -1, 5]].forEach(([x, way, speed], line) => {
      const shift = way * t * speed, base = Math.floor((from[2] - shift) / 19);
      for (let j = -1; j < 4; j++) for (let k = 0; k < 6; k++) put(k % 5 ? CAR : CAB, x, 1.385, (base + j) * 19 + shift + 9 + (k - 2.5) * 1.735, k ? 0 : 2, (line + ((k === 5) === (way > 0) ? 2 : 0) + 0.5) / 4, 1.2);
    });
    // It comes down with the camera, which would fly through it otherwise.
    const past = (t * 0.95 + 4) % 52, S = [-0.35, 4.7 + k0 * 5.5 + 0.1 * Math.sin(t * 0.3) + past * 0.02, from[2] - 7 + past].map((v, i) => v - from[i]), all = { kind: "city", size: 0.1, ...flat(0.82, [0, 0.02 / 0.82]), sun: times(eye, [0.35, 0.8, 0.5]), lamp: [0.9, 1.3, 2.4], glow: [1, 1, 1], day: [0, 0, 0], dayAt: from, disc: cam, hide: 0, far: rows };
    return [...many.map((list, i) => ({ ...all, group: i % 9, away: i > 8, many: list, at: [0, 0, 0], back: eye })).filter((it) => it.many.length), { ...all, group: FREIGHTER, many: [0, 0, 0, 0.5], at: times(eye, S), back: join(eye, matrix(turn(-0.1 * Math.sin(t * 0.21), 0, 1))) }];
  },
  home(t, look, k0, go, upright) {
    const yaw = 0.12 * Math.sin(t * 0.05) + look[0] * 0.16 + k0 * 1.5 + go * 0.35, pitch = -0.115 + look[1] * 0.05 - k0 * 0.16 - go * 0.1, D = 13.6 - k0 * 7.2 - go * 2.5;
    const cam = matrix(chain(turn(-pitch, 1, 2), turn(-yaw, 0, 2), turn(0.16, 0, 1))), eye = undo(cam), dock = matrix(chain(turn(0.42, 0, 1), turn(-0.34, 1, 2), turn(t * 0.035, 0, 2)));
    return [ring(6.9, join(eye, undo(dock)), [0, 0, D], { ...flat(upright ? 1.08 : 0.72, upright ? [0, -0.62 / 1.5] : [0, -0.36]), lamp: [5.6, 2.7, 1.05], glow: [0.62, 0.84, 1], lens: D, disc: cam })];
  },
  saywhen(t, look, k0, go) {
    const eye = undo(matrix(chain(turn(-look[0] * 0.25, 0, 2), turn(Math.sin(t * 0.12) * 0.05, 0, 1), turn(-k0 * 0.35, 1, 2), turn(go * 0.16, 0, 2)))), at = times(eye, [0, 1.95, 15]);
    const first = chain(turn(t * 0.17, 0, 1), turn(t * 0.23, 1, 2)), both = chain(first, turn(t * 0.23 + 1, 0, 1), turn(t * 0.18 + 1.1, 1, 2)), more = { ...flat(0.8, [0, 0.15]), lamp: [8, 3.2, 1.8], glow: [1, 0.55, 0.28], hide: 2.9, sea: 1 };
    return [[3.6, first], [5.25, both]].map(([R, f]) => ring(R, join(eye, undo(matrix(f))), at, more));
  },
  haloscript(t, look, k0, go) {
    const eye = undo(matrix(chain(turn(-look[0] * 0.14 - 0.05 * Math.sin(t * 0.06), 0, 2), turn(0.012 * Math.sin(t * 0.2), 0, 1), turn(k0 * 0.55 + go * 0.1, 0, 2)))), from = [go * 1.6 + k0 * 3, 1 + k0 * 2.5 + Math.max(-go, 0) * 0.6, k0 * 5 + Math.max(go, 0) * 2];
    const stand = matrix(chain(([x, y, z]) => [x, z, y], turn(-0.38, 0, 1), turn(t * 0.03, 0, 2)));
    return [ring(2.75, join(eye, undo(stand)), times(eye, [-2.7, 0.75, 12.5].map((v, i) => v - from[i])), { ...flat(0.72, [0, -0.22 / 0.72]), lamp: [0.8, 4.4, 4.2], glow: [0.4, 1, 0.95], day: [1.9, 1.15, 0.65], dayAt: times(eye, [-0.72, 0.22, 0.46]), sea: 1 })];
  },
  sirius(t, look, k0, go, upright) {
    const k = (upright ? 1.05 : 0.8) * (1 - k0 * 0.55 - go * 0.12), centre = upright ? [0, 0.3] : [0.78, 0.36], base = chain(turn(0.5, 0, 1), turn(0.55, 1, 2)), more = { ...flat(k, centre.map((v, i) => v - look[i] * 0.06), 0.06), lamp: [5, 7.2, 10], glow: [0.6, 0.8, 1], hide: 1.14 };
    return [ring(1.55, undo(matrix(chain(base, turn(t * 0.1, 0, 2)))), [0, 0, 6.3], more), ring(2.2, undo(matrix(chain(base, turn(1.15, 0, 1), turn(-t * 0.14, 0, 2)))), [0, 0, 6.3], more)];
  },
  hedwig(t, look, k0, go, upright) {
    const k = (upright ? 1.25 : 0.62) * (1 - k0 * 0.75 - go * 0.15), beat = 0.75 + 0.25 * Math.sin(t * 2.2) * Math.sin(t * 0.9), first = chain(turn(t * 0.3, 0, 1), turn(t * 0.21, 1, 2)), both = chain(first, turn(t * 0.21 + 1.3, 0, 1), turn(t * 0.28 + 1, 1, 2));
    return [[1.62, first], [2.3, both]].map(([R, f]) => ring(R, undo(matrix(f)), [0, 0, 6.2], { ...flat(k, [-look[0] * 0.1, 0.04 - look[1] * 0.1]), lamp: [10 * beat, 4.6 * beat, 1.7 * beat], glow: [1, 0.62, 0.25], hide: 1.36 }));
  },
};
// Which model a world is built of, if any.
export const setOf = (world) => (world === "hermione" ? "city" : world === "offline" ? "tunnel" : world in CAST ? "ring" : null);
export const pieces = (world, { time, look, arrive = 0, go = 0, wide = 1.6, rows = ROWS.full }) => CAST[world]?.(time, look, arrive * arrive, go, wide < 1, rows, wide) || [];
