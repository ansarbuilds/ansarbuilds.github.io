import { flight, wingmen } from "./flight.js";
import { PALETTES } from "./palettes.js";

/* What happens in the live film. The ship flies through the apps' worlds with hunters after it
   (a fight), each app's own ship joins, and together they bring down a colossus
   (the ending, at the foot of the page). Each function says where everything is
   at one moment, so any frame can be drawn on its own. Space and turns are as in
   flight.js; `kind` is a model from foes.js. */

export const BREAK = 5.2;
const RED = [2.4, 0.16, 0.07];
const clamp = (v, a = 0, b = 1) => Math.min(b, Math.max(a, v));
const smooth = (a, b, v) => { const t = clamp((v - a) / (b - a)); return t * t * (3 - 2 * t); };
const mix = (a, b, t) => a + (b - a) * t;
const mix3 = (a, b, t) => a.map((v, i) => mix(v, b[i], t));
const add = (a, b, k = 1) => a.map((v, i) => v + b[i] * k);
const hash = (n) => { const v = Math.sin(n * 127.1) * 43758.5453; return v - Math.floor(v); };
// The turn that points a nose along `d`.
const facing = ([x, y, z], roll = 0) => [Math.atan2(-x, z), Math.atan2(-y, Math.hypot(x, z)), roll];
// A turn for something on `path` at t, that is also flying ahead at `speed`.
const along = (path, t, speed, roll = 0) => { const a = path(t - 0.03), b = path(t + 0.03), d = b.map((v, i) => (v - a[i]) / 0.06); return facing([d[0], d[1], d[2] + speed], roll - clamp(d[0] * 0.12, -0.9, 0.9)); };
const lit = (world) => { const { lamp, fire } = PALETTES[world]; return { uLamp: lamp, uFire: fire, uKey: world === "home" ? [-0.75, 0.25, 0.75] : [0.4, 0.75, 0.35] }; };
const foe = (world, kind, uAt, uTurn, uSize, more) => ({ kind, ...lit(world), uFire: RED, uAt, uTurn, uSize, uHeat: 1, uBreak: 0, ...more });
const ship = (world, uAt, uTurn, uBoost = 1, uSize = 0.78) => ({ ...lit(world), uAt, uTurn, uBoost, uSize });
const blast = (uAt, born, t, uSize = 1, life = 1.9) => { const uAge = (t - born) / life; return uAge > 0 && uAge < 1 ? [{ kind: "blast", uAt, uTurn: [0, 0, 0], uSize, uAge }] : []; };
// A stream of shots: one every `gap` seconds, each `takes` to cover the way.
const volley = (from, to, t, tint, { gap = 0.24, takes = 0.32, wide = 0.035, miss = 0.5 } = {}) => {
  const out = [];
  for (let n = Math.floor(t / gap), k = (t - n * gap) / takes; k < 1; n--, k += gap / takes) {
    const end = add(to, [hash(n) - 0.5, hash(n + 9) - 0.5, 0], miss * 2);
    out.push({ from: mix3(from, end, clamp(k * 1.2 - 0.2)), to: mix3(from, end, clamp(k * 1.2)), tint, wide });
  }
  return out;
};
const ours = (world) => PALETTES[world].fire.map((v) => v * 1.1);
const deep = (list) => list.sort((a, b) => b.uAt[2] - a.uAt[2]);
const rattle = (t, force) => [Math.sin(t * 61) * 0.6 + Math.sin(t * 97 + 1) * 0.4, Math.sin(t * 73 + 2) * 0.6 + Math.sin(t * 109) * 0.4].map((v) => v * force);

/* A FIGHT. Two hunters come over the visitor's shoulder a few seconds into each
   world, and more every ROUND after. The wing deals with them unless the visitor
   does it first: `dead` holds when each one is hit, `shot` the last click. */
export const ROUND = 19;
const STARTS = [3.4, 4.5];
export const DEAD = [8.2, 10.4];
const tail = (world, i, round, upright) => (c) => {
  // At the top of the page the words are in the middle, so they keep low.
  const side = (i + round) % 2 ? 1 : -1, near = clamp((c - STARTS[i]) / 2.3), wide = upright ? 0.4 : 1;
  const post = [side * (1.5 + i * 0.7 + Math.sin(c * 1.3 + i * 2) * 0.55), (world === "home" ? (upright ? -2.1 : -1.25) : -0.15) + i * 0.4 + Math.sin(c * 1.7 + i) * 0.35, 6.8 + i * 1.8 + Math.sin(c * 0.9) * 0.8];
  const at = mix3([side * 3.4, 1.3, -2.5], post, 1 - (1 - near) ** 2.4); return [at[0] * wide, at[1], at[2]];
};
export const living = (c, dead) => STARTS.map((from, i) => i).filter((i) => c > STARTS[i] && c < dead[i]);
export function fight(world, { clock, dead = DEAD, shot = -9, lead, upright = false }) {
  const round = Math.floor(clock / ROUND), c = clock - round * ROUND, cast = [], bolts = [], nose = add(lead.uAt, [0, 0, 0.8]);
  let force = 0;
  for (const i of [0, 1]) {
    const path = tail(world, i, round, upright), since = c - dead[i];
    if (c > STARTS[i] && since < 0) {
      const at = path(c), turn = along(path, c, 5, Math.sin(c * 2 + i) * 0.5); cast.push(foe(world, "hunter", at, turn, 0.62));
      if (c > STARTS[i] + 0.4 && c < STARTS[i] + 2.2) bolts.push(...volley(at, add(lead.uAt, [0, 0.3, 7]), c + i * 0.1, RED, { gap: 0.3 }));
      if (since > -0.55) bolts.push(...volley(nose, at, c, ours(world), { miss: 0.12, gap: 0.12, takes: 0.2 }));
    }
    cast.push(...blast(path(dead[i]), dead[i], c, world === "home" ? 1 : 1.5));
    if (since > 0) force += 0.006 * Math.exp(-since * 5);
  }
  const fired = clock - shot;
  if (fired >= 0 && fired < 0.42 && !bolts.some((b) => b.from[2] < nose[2] + 1)) for (const x of [-0.5, 0.5]) bolts.push(...volley(add(nose, [x, 0, 0]), [x * 0.6, 0.6, 40], fired, ours(world), { miss: 0.4, gap: 0.14, takes: 0.3 }));
  return { cast, bolts, shake: rattle(clock, force) };
}

/* THE FLEET. Every app has a ship of its own. It launches out of the app's
   emblem, joins the wing, and stays for the rest of the page. Each keeps the
   engine colour of the world it came from. */
export const JOIN = 2.7;
// Where they hold in the ending: spread across the sky beside the words.
const LINE = [[2.0, 1.5, 9], [5.4, 3.0, 11.5], [8.8, 1.9, 13], [4.4, -2.3, 9], [8.2, -1.6, 11.5]];
const SLOTS = [[3.6, 1.15, 7.5], [-3.3, 1.0, 6.4], [1.0, 1.95, 10], [-5.4, 1.9, 11.5], [6.2, 2.3, 13]];
export function fleet(world, crew, lead, { upright = false, since = 99, time: t = 0, leave = 0, end = null }) {
  const wide = upright ? 0.45 : 1, last = crew.length - 1;
  return crew.map((from, i) => {
    const [x, y, z] = SLOTS[i % SLOTS.length], sway = [Math.sin(t * 0.5 + i * 1.7) * 0.3, Math.sin(t * 0.7 + i * 2.3) * 0.16, Math.sin(t * 0.37 + i) * 0.5];
    const slot = end === null ? add(add(lead.uAt, [x * wide, y, z]), sway) : add(LINE[i % LINE.length].map((v, n) => (n || !upright ? v : (v - 5) * 0.45)), sway, 1.4);
    let at = slot, turn = [lead.uTurn[0] * 0.7, lead.uTurn[1], lead.uTurn[2] * 0.6 + sway[0] * 0.5], uBoost = 0.4 + leave * 1.4;
    // The newest one, on its way out of the emblem.
    if (end === null && i === last && since < 2.4) { const path = (s) => { const k = clamp(s / 2.4), out = 1 - (1 - k) ** 3; return add(mix3([0, 0, 3.4], slot, out), [Math.sign(x) * 1.5 * wide, 2.0, 0], Math.sin(Math.min(1, k * 1.25) * Math.PI)); }; at = path(since); turn = along(path, since, 3, (1 - clamp(since / 2)) * Math.PI * 2); uBoost = 1.4 - since * 0.4; }
    if (end !== null) {
      // They come in over the visitor's shoulders, make a run at it, and form up.
      const path = (s) => { const k = 1 - (1 - clamp((s - 0.2 - i * 0.42) / 2.0)) ** 3, run = smooth(1.6, 3.6, s) * (1 - smooth(BREAK + 0.4, BREAK + 3.6, s)); return add(mix3([Math.sign(x) * 5.5 * wide, 2.4 - i * 1.1, -2.5], slot, k), [0, 1.6, 9 + i * 1.5], run); };
      at = path(end); turn = along(path, end, 7, Math.sin(end * 1.6 + i) * 0.35); uBoost = 0.5 + 0.9 * smooth(1.2, 2.4, end) * (1 - smooth(BREAK, BREAK + 2, end));
    }
    return { ...ship(world, at, turn, uBoost, end === null ? 0.72 : 1.05), uFire: PALETTES[from].fire };
  });
}

/* THE ENDING. The colossus is hit along its whole length, and it breaks. */
export function ending(c, { lead, upright = false, wing = [] }) {
  const x = upright ? 2 : 24, at = [x + Math.min(c, 60) * 0.03, upright ? 24 : 15, 112 - 10 * (1 - Math.exp(-c * 0.3))], since = c - BREAK, cast = [], bolts = [], yaw = 0.92 + Math.min(c, 90) * 0.002;
  const uBreak = since > 0 ? 1.5 * (1 - Math.exp(-since * 0.30)) + 0.004 * Math.min(since, 90) : 0;
  const uHeat = since > 0 ? 0.16 + 2.2 * Math.exp(-since * 0.8) : 1 + 0.9 * smooth(2.5, BREAK, c);
  cast.push(foe("home", "titan", at, [yaw, 0.15, 0.07], upright ? 1.5 : 1.9, { uHeat, uBreak }));
  // Along the hull: its own axis, as seen from here.
  const axis = [-Math.sin(yaw), 0.1, Math.cos(yaw)];
  for (let i = 0; i < 6; i++) { const born = 1.7 + i * 0.56, spot = add(add(at, axis, (hash(i + 2) - 0.5) * 84), [0, (hash(i + 5) - 0.5) * 9, -17]); cast.push(...blast(spot, born, c, 5 + hash(i) * 3, 2.2)); if (c > born - 0.5 && c < born) { const by = wing[i % (wing.length || 1)] || lead; bolts.push(...volley(add(by.uAt, [0, 0, 1]), spot, c, by.uFire.map((v) => v * 1.2), { miss: 0.5, gap: 0.12, takes: 0.4, wide: 0.05 })); } }
  cast.push(...blast(add(at, [0, 0, -19]), BREAK - 0.1, c, 21, 4.2));
  for (let i = 0; i < 4; i++) cast.push(...blast(add(add(at, axis, (i - 1.5) * 24), [0, 3, -18]), BREAK + 0.7 + i * 0.6, c, 6 + 2 * hash(i + 7), 2.6));
  const motes = since > 0.5 ? { uAt: add(at, [0, 0, -14]), uAge: since - 0.5 } : null;
  return { cast, bolts, motes, shake: rattle(c, 0.013 * Math.exp(-Math.abs(since) * 1.6) * (since > -0.1 ? 1 : 0) + 0.0015 * smooth(1.5, 2, c) * (since < 0 ? 1 : 0)) };
}

/* Everything in one world at one moment, furthest first. */
export function scene(world, pose, { alone = false, war = null, end = null, crew = [], since = 99 } = {}) {
  const lead = flight(world, pose), wing = alone || pose.arrive > 0.5 ? [] : fleet(world, crew, lead, { ...pose, since, end }).filter((it) => it.uAt[2] > 0.3), extra = end !== null ? ending(end, { lead, wing, upright: pose.upright }) : war ? fight(world, { ...war, lead, upright: pose.upright }) : { cast: [], bolts: [], shake: [0, 0] };
  return { lead, bolts: extra.bolts, motes: extra.motes, shake: extra.shake, cast: deep([...extra.cast, ...(alone || end !== null ? [] : wingmen(world, pose)), ...wing, lead]) };
}
