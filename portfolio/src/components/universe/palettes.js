/* One palette for each world, kept strict the way a film keeps a location: one
   colour rules, one supports it, one small accent cuts across. The ship's
   engines are always the accent, so the eye finds it. The page over the film
   takes `bg`, `glow` and `accent` from here too.

   lamp    the light on the ship        fire    its engines, the accent
   shade   tint of the shadows          glint   tint of the highlights
   streak  smear of a bright light      depth   how much colour is kept */
export const PALETTES = {
  // Ivory fire on steel. Accent: ice.
  home: { bg: "#07080d", glow: "#e8b36a", accent: "#f3d3a0", lamp: [9, 5.0, 2.5], fire: [0.42, 0.78, 1.35], shade: [0.86, 0.98, 1.16], glint: [1.05, 1, 0.92], streak: [1, 0.62, 0.3], depth: 0.94 },
  // Phosphor green on bottle glass. Accent: amber.
  offline: { bg: "#03100b", glow: "#5cf0a4", accent: "#a5f5c8", lamp: [2.8, 6.2, 4.3], fire: [1.7, 0.72, 0.14], shade: [0.84, 1.08, 0.98], glint: [0.98, 1.03, 0.94], streak: [0.4, 1, 0.62], depth: 0.95 },
  // Midnight indigo and sodium light. Accent: coral.
  hermione: { bg: "#080c1f", glow: "#ff7a52", accent: "#ffbfa3", lamp: [7, 4.4, 3.4], fire: [1.75, 0.46, 0.22], shade: [0.84, 0.94, 1.2], glint: [1.07, 0.99, 0.9], streak: [1, 0.46, 0.22], depth: 1 },
  // Burnt orange over plum. Accent: pale gold.
  saywhen: { bg: "#180716", glow: "#ff8b45", accent: "#ffc792", lamp: [9, 4.0, 2.2], fire: [1.5, 1.05, 0.5], shade: [0.98, 0.86, 1.24], glint: [1.05, 1, 0.9], streak: [1, 0.42, 0.18], depth: 1 },
  // Jade and bone. Accent: sunrise coral.
  haloscript: { bg: "#04171a", glow: "#5fdcc0", accent: "#a9efdc", lamp: [8.4, 5.6, 4.0], fire: [1.7, 0.6, 0.34], shade: [0.84, 1.05, 1.04], glint: [1.06, 1, 0.92], streak: [0.3, 1, 0.82], depth: 0.96 },
  // Cobalt and white heat. Accent: rose gold.
  sirius: { bg: "#030719", glow: "#6f9dff", accent: "#b9ceff", lamp: [5.0, 6.4, 9.2], fire: [1.65, 0.8, 0.5], shade: [0.84, 0.96, 1.22], glint: [1, 1.01, 1.03], streak: [0.3, 0.52, 1], depth: 1 },
  // Copper and honey on espresso. Accent: electric blue.
  hedwig: { bg: "#160a05", glow: "#ffb054", accent: "#ffd79a", lamp: [9, 5, 2], fire: [0.3, 0.66, 1.7], shade: [1.1, 0.95, 0.86], glint: [1.05, 1, 0.88], streak: [1, 0.55, 0.2], depth: 0.98 },
};
