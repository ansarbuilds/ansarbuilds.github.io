import { PALETTES } from "./palettes.js";

/* Where it is, in the camera's space (x right, y up, z ahead), and how it is
   turned. It makes its entrance, holds station, drifts ahead as the section
   scrolls away, and dives into the next portal. The visitor flies it: `look` is
   where the pointer is, `helm` how fast it is moving, and `trick` falls from 1
   to 0 after a click, for a boost and a roll. */
const mix = (a, b, t) => a + (b - a) * t;
const ease = (t) => t * t * (3 - 2 * t);
// Station: x, y, z; then where the light on it comes from. Colours: palettes.js.
const SHOTS = {
  home: [[1.75, -1.0, 4.1], [-0.75, 0.25, 0.75]],
  offline: [[0.25, -0.86, 3.8], [0.1, 0.5, 0.7]],
  hermione: [[0.55, -0.80, 3.9], [0.5, 0.8, 0.2]],
  saywhen: [[-0.95, -0.84, 4.0], [0.2, 0.45, 0.85]],
  haloscript: [[1.0, -0.72, 4.1], [-0.9, 0.35, 0.2]],
  sirius: [[-0.75, -0.86, 3.9], [0.9, 0.7, 0.3]],
  hedwig: [[0.95, -0.90, 4.0], [-0.25, 0.7, 0.75]],
};
// How it enters: "over" the camera from behind, "head" on and then round again,
// or "side", crossing close to the lens.
const ENTER = { home: "over", offline: "head", hermione: "over", saywhen: "side", haloscript: "head", sirius: "side", hedwig: "over" };
const FAR = { home: 4, offline: 9, hermione: 13, saywhen: 14, haloscript: 14, sirius: 14, hedwig: 12 };

export function flight(world, { time: t, arrive = 0, go = 0, leave = 0, rush = 0, look = [0, 0], helm = [0, 0], trick = 0, upright = false }) {
  const [post, key] = SHOTS[world], { lamp, fire } = PALETTES[world];
  const away = ease(Math.max(0, go)), dive = leave * leave;
  const side = post[0] > 0 ? -1 : 1, enter = ENTER[world], colours = { uKey: key, uLamp: lamp, uFire: fire, uSize: 0.78 };
  if (enter === "head" && arrive > 0.5) {
    // Straight at the lens, and past it. It is out of sight when this ends.
    const k = (1 - arrive) / 0.5;
    return { ...colours, uAt: [side * (1.5 - 1.1 * k), mix(0.9, 0.42, k), mix(24, -2.6, k ** 0.78)], uTurn: [Math.PI + side * 0.14 * (1 - k), 0.10, side * (0.9 - 2.6 * k)], uBoost: 1.3 };
  }
  // Over the shoulder with one full roll, or across the lens; then on station.
  const e = Math.max(0, enter === "head" ? arrive / 0.5 : arrive) ** 1.9, cross = enter === "side" ? e : 0, over = e - cross;
  // Lower at the top of the page, where the headline is.
  const high = world === "home" ? -0.7 : 0.95;
  const sway = [Math.sin(t * 0.43) * 0.42 + Math.sin(t * 0.91) * 0.1, Math.sin(t * 0.57 + 1) * 0.16 + Math.sin(t * 1.3) * 0.03];
  let x = (upright ? post[0] * 0.25 : post[0]) + sway[0] * (upright ? 0.4 : 1) + look[0] * (upright ? 0.8 : 2.4), y = post[1] + sway[1] + look[1] * 1.3 - (upright ? 0.5 : 0), z = post[2] + (upright ? 2 : 0) + Math.sin(t * 0.31) * 0.4;
  x = mix(mix(x, side * 1.7, over), side * (upright ? 3.2 : 5.5), cross);
  y = mix(mix(y, high, over) + Math.sin(over * Math.PI) * (high > 0 ? 0.25 : 0), 0.1, cross);
  z = mix(z, -2.2, over) - Math.sin(cross * Math.PI) * 1.5 - cross * 0.6;
  z += away * FAR[world]; y += away * (upright ? 1.4 : 1.15); x *= 1 + away * 0.5;
  x = mix(x, 0, ease(leave)); y = mix(y, 0, ease(leave)); z += dive * 30 + Math.sin(trick * Math.PI) * 1.5;
  const bank = side * 0.24 - Math.cos(t * 0.43) * 0.20 - Math.cos(t * 0.91) * 0.10 + side * -0.5 * Math.sin(over * Math.PI) + over * over * Math.PI * 1.6 * side + cross * side * 0.9 - Math.max(-0.9, Math.min(0.9, helm[0] * 0.9)) - ease(trick) * Math.PI * 2 * side;
  const yaw = (0.42 * -side + Math.cos(t * 0.43) * 0.20 + 0.18 * Math.sin(t * 0.21)) * (1 - ease(leave)) - side * over * 0.55, pitch = (0.36 + 0.07 * Math.sin(t * 0.57)) * (1 - 0.7 * leave) - e * 0.3;
  return { ...colours, uAt: [x, y, z], uTurn: [mix(yaw, side * 1.4, cross) - helm[0] * 0.35, pitch - helm[1] * 0.3, bank * (1 - 0.6 * away)], uBoost: Math.min(1.9, 0.25 + rush * 0.4 + e * 1.2 + leave * 1.6 + trick * 1.5) };
}

/* Two more hold formation behind the lead, a beat late, so the lead always
   moves first. They follow it in from the other shoulder. Furthest first. */
export function wingmen(world, at) {
  const lead = flight(world, at), side = SHOTS[world][0][0] > 0 ? -1 : 1, wide = at.upright ? 0.55 : 1;
  return [[2.5, 0.62, 4.6, 0.55], [-1.7, 0.30, 2.7, 0.3]].map(([x, y, z, late]) => {
    const it = flight(world, { ...at, time: at.time - late * 1.6, arrive: Math.min(1, (at.arrive || 0) * (1 + late * 0.35)) }), e = Math.max(0, at.arrive || 0), hold = 1 - Math.min(1, at.leave || 0) * 0.75;
    const [ax, ay, az] = it.uAt;
    return { ...it, uAt: [ax + x * -side * wide * hold - x * side * e, ay + y * hold, Math.max(az, lead.uAt[2] - 1) + z * hold], uTurn: [it.uTurn[0], it.uTurn[1], it.uTurn[2] + 0.1 * Math.sign(x)], uSize: lead.uSize * 0.92 };
  });
}

/* How hard the camera shakes, as a share of the picture's height: a ship going
   past the lens, and the pull of a portal. */
export const shake = (ship, leave, t, trick = 0) => {
  const force = 0.011 * Math.exp(-((ship.uAt[2] / 1.3) ** 2)) + 0.006 * Math.sin(Math.min(1, leave) * Math.PI) + 0.004 * trick * trick;
  return [Math.sin(t * 61) * 0.6 + Math.sin(t * 97 + 1) * 0.4, Math.sin(t * 73 + 2) * 0.6 + Math.sin(t * 109) * 0.4].map((v) => v * force);
};
