/* The opening film's sound, all of it synthesised: score, train, chess and the
   machine's own voice. Four notes stand for WALK, TALK, SEE and WRITE. They are
   played in 1958, go out one by one, are heard in the snow out of tune, and come
   back as the machine is given each, until all four are played over the last
   chord. score.mjs renders this to a file. Times are frames of the film. */
export function score(ctx) {
  const at = (frame) => frame / 24, D = 36.708, rate = ctx.sampleRate, HALF = 2 ** (1 / 12), up = (n) => D * HALF ** n;
  const node = (type, set = {}) => { const n = ctx[`create${type}`](); for (const [k, v] of Object.entries(set)) if (n[k] instanceof AudioParam) n[k].value = v; else n[k] = v; return n; };
  const chain = (...nodes) => { nodes.reduce((a, b) => (a.connect(b), b)); return nodes[0]; };
  let seed = 7; const rnd = () => (seed = (seed * 16807) % 2147483647) / 2147483647;
  const fill = (s, make) => { const b = ctx.createBuffer(2, Math.round(rate * s), rate); for (let c = 0; c < 2; c++) { const d = b.getChannelData(c); for (let i = 0; i < d.length; i++) d[i] = make(i / rate); } return b; };
  const hiss = fill(4, () => rnd() * 2 - 1);
  const master = node("Gain", { gain: 0.8 }), limit = node("DynamicsCompressor", { threshold: -14, ratio: 6, attack: 0.004, release: 0.22 });
  const dry = node("Gain"), wet = node("Gain", { gain: 0.42 }), hall = node("Convolver", { buffer: fill(3.6, (t) => (rnd() * 2 - 1) * Math.exp(-t * 1.6)) });
  chain(dry, limit, master, ctx.destination); chain(dry, hall, wet, limit);
  const pan = (v) => { const p = node("StereoPanner", { pan: v }); p.connect(dry); return p; };
  // Loudness over time: [level, seconds after the last one].
  const shape = (t, steps) => { const g = node("Gain", { gain: 0 }); g.gain.setValueAtTime(0.0001, t); let q = t; for (const [v, after] of steps) { q += after; g.gain.exponentialRampToValueAtTime(Math.max(v, 0.0001), q); } return [g, q]; };
  const air = (t, type, f0, f1, Q, steps, to = dry) => { const f = node("BiquadFilter", { type, Q }), [g, end] = shape(t, steps), n = node("BufferSource", { buffer: hiss, loop: true }); f.frequency.setValueAtTime(f0, t); f.frequency.exponentialRampToValueAtTime(f1, end); chain(n, f, g, to); n.start(t, rnd() * 3); n.stop(end + 0.05); };
  const tone = (t, type, f0, f1, steps, to = dry) => { const [g, end] = shape(t, steps), o = node("Oscillator", { type }); o.frequency.setValueAtTime(f0, t); o.frequency.exponentialRampToValueAtTime(f1, end); chain(o, g, to); o.start(t); o.stop(end + 0.05); };
  const boom = (t, loud = 0.7, length = 1.8, from = 92, to = 27) => tone(t, "sine", from, to, [[loud, 0.01], [0.0001, length]]);
  const bell = (t, n, loud = 0.09, length = 2.6, to = dry) => { for (const [k, v] of [[1, 1], [2, 0.35], [3.01, 0.13], [4.2, 0.05]]) tone(t, "sine", up(n) * k, up(n) * k, [[loud * v, 0.006], [0.0001, length / k]], to); };
  // A section of strings or brass on one note.
  const play = (t, n, loud, length, { bright = 900, attack = 0.03, spread = 8, type = "sawtooth", to = dry } = {}) => {
    const f = node("BiquadFilter", { type: "lowpass", Q: 0.8 }), g = node("Gain", { gain: 0 });
    f.frequency.setValueAtTime(bright * 0.35, t); f.frequency.linearRampToValueAtTime(bright, t + attack + length * 0.2); f.frequency.exponentialRampToValueAtTime(Math.max(70, bright * 0.3), t + length);
    g.gain.setValueAtTime(0.0001, t); g.gain.exponentialRampToValueAtTime(loud, t + attack); g.gain.setValueAtTime(loud, t + Math.max(attack, length * 0.55)); g.gain.exponentialRampToValueAtTime(0.0001, t + length);
    for (const off of [-spread, 0, spread]) { const o = node("Oscillator", { type, frequency: up(n), detune: off }); o.connect(f); o.start(t); o.stop(t + length + 0.05); } chain(f, g, to);
  };
  const chord = (t, notes, loud, length, set) => notes.forEach((n, i) => play(t, n, loud / (1 + i * 0.18), length, { ...set, to: pan((i % 2 ? 0.35 : -0.35) * Math.min(1, i / 2)) }));
  const drum = (t, loud = 0.5, pitch = 100) => { boom(t, loud, 0.5, pitch, 38); air(t, "lowpass", 900, 300, 0.7, [[loud * 0.3, 0.004], [0.0001, 0.12]]); };
  const clunk = (t, loud = 0.4) => { air(t, "bandpass", 1900, 500, 2.5, [[loud, 0.002], [0.0001, 0.09]]); tone(t, "triangle", 210, 90, [[loud * 0.7, 0.003], [0.0001, 0.16]]); };
  const swell = (t, length, loud = 0.3) => air(t, "bandpass", 170, 4600, 1.3, [[loud, length], [0.0001, 0.07]]);
  // The machine: a small voice made of slides.
  const speak = (t, notes, loud = 0.10) => { let q = t; for (const [n, m, s] of notes) { tone(q, "triangle", up(n), up(m), [[loud, 0.015], [loud, Math.max(0.01, s - 0.04)], [0.0001, 0.03]]); tone(q, "square", up(n), up(m), [[loud * 0.12, 0.015], [0.0001, s]]); q += s; } };
  const motor = (t, s, from, to, loud = 0.05) => { const f = node("BiquadFilter", { type: "lowpass", frequency: 900 }); f.connect(dry); tone(t, "sawtooth", from, to, [[loud, 0.05], [loud, Math.max(0.02, s - 0.13)], [0.0001, 0.08]], f); };
  const [WALK, TALK, SEE, WRITE] = [36, 43, 41, 40]; // D A G F-sharp

  // The train, under everything: a rumble that follows its speed, and the joints
  // in the rails. The same numbers as SPEED in ride.py.
  const SPEED = [[0, 0], [205, 0], [262, 5], [400, 6], [640, 7], [700, 4.5], [790, 4.5], [910, 5], [1040, 5], [1080, 8], [1185, 8], [1212, 4.2], [1300, 4.2], [1385, 0], [1716, 0], [1765, 5], [1930, 14]];
  const speed = (f) => { for (let i = 1; i < SPEED.length; i++) { const [a, p] = SPEED[i - 1], [b, q] = SPEED[i]; if (f <= b) return p + (q - p) * (f - a) / (b - a); } return 14; };
  for (const [from, to, k] of [[205, 1392, 1], [1716, 1800, 0.8]]) {
    const n = node("BufferSource", { buffer: hiss, loop: true }), f = node("BiquadFilter", { type: "lowpass", Q: 0.7 }), g = node("Gain", { gain: 0 }); chain(n, f, g, dry); n.start(at(from)); n.stop(at(to) + 0.1);
    for (let q = from; q <= to; q += 6) { const v = speed(q), tunnel = q > 552 && q < 655 ? 1.7 : 1; f.frequency.linearRampToValueAtTime(70 + v * 34 * tunnel, at(q)); g.gain.linearRampToValueAtTime(k * Math.min(1, v / 5) * 0.34 * tunnel, at(q)); }
    let gone = 0; for (let q = from; q < to; q++) { gone += speed(q) / 24; if (gone > 3.4) { gone -= 3.4; const l = Math.min(1, speed(q) / 5) * k * (q > 552 && q < 655 ? 0.42 : 0.24); for (const d of [0, 0.085]) { air(at(q) + d, "bandpass", 520, 260, 2, [[l, 0.003], [0.0001, 0.07]]); tone(at(q) + d, "sine", 118, 70, [[l * 0.8, 0.004], [0.0001, 0.09]]); } } }
  }
  const lead = (f, n, length, loud = 0.11) => { play(at(f), n, loud, length, { bright: 2900, attack: 0.03 }); play(at(f), n - 12, loud * 0.9, length, { bright: 1700 }); bell(at(f), n + 12, loud * 0.6); };
  // Strings that start when it opens its eye and run until the end of the line.
  const run = (from, to, root, k, notes = [0, 7, 12, 7, 15, 12, 7, 12]) => { for (let f = from, i = 0; f < to; f += 4, i++) { const t = at(f); play(t, root + 12 + notes[i % 8], 0.042 * k, 0.26, { bright: 1000 + k * 700, attack: 0.008, to: pan(i % 2 ? 0.3 : -0.3) }); if (i % 2 === 0) play(t, root, 0.07 * k, 0.32, { bright: 440, attack: 0.008 }); if (i % 4 === 0) drum(t, 0.2 * k, i % 8 ? 125 : 96); } };

  // 1950. The dark, and a valve warming up.
  play(at(0), 0, 0.16, 4.4, { bright: 240, attack: 1 }); for (const [f, n] of [[8, 36], [20, 39], [32, 34]]) bell(at(f), n, 0.07);
  for (const [f, s] of [[30, 0.10], [38, 0.14], [46, 0.4]]) { const g = node("BiquadFilter", { type: "bandpass", frequency: 1400, Q: 1 }); g.connect(dry); tone(at(f), "sawtooth", 120, 118, [[0.16, 0.004], [0.10, s * 0.7], [0.0001, 0.05]], g); clunk(at(f), 0.12); }
  motor(at(40), 0.8, 60, 190); speak(at(58), [[48, 53, 0.13], [53, 51, 0.10], [51, 58, 0.22]], 0.07);
  // 1958. Four switches, four notes, and the house loves it.
  [WALK, TALK, SEE, WRITE].forEach((n, i) => { clunk(at(66 + i * 11), 0.5); lead(66 + i * 11, n, 1, 0.09); }); chord(at(62), [0, 12, 19], 0.09, 2.6, { bright: 700, attack: 0.3 }); chord(at(104), [0, 12, 19, 24, 28], 0.10, 2.6, { bright: 1700, attack: 0.05 }); boom(at(104), 0.55);
  air(at(104), "bandpass", 1500, 1900, 0.5, [[0.13, 0.4], [0.15, 1.2], [0.0001, 0.7]]); for (let i = 0; i < 190; i++) air(at(104) + rnd() * 2, "bandpass", 900 + rnd() * 1400, 900, 2, [[0.05 + rnd() * 0.06, 0.002], [0.0001, 0.03]], pan(rnd() * 1.6 - 0.8));
  // It tries to stand. It can't, and the lamps go out one by one.
  motor(at(150), 0.85, 50, 170, 0.09); for (const f of [169, 173, 176]) air(at(f), "highpass", 2600, 5200, 1, [[0.5, 0.002], [0.0001, 0.12]]); clunk(at(178), 0.9); boom(at(178), 0.7, 1.2); motor(at(182), 1, 150, 34, 0.08); speak(at(190), [[46, 41, 0.4]], 0.05);
  [WRITE, SEE, TALK, WALK].forEach((n, i) => { clunk(at(176 + i * 8), 0.35); bell(at(178 + i * 8), n - 0.2 * i, 0.07 - i * 0.012, 1.6); }); air(at(206), "bandpass", 300, 180, 2, [[0.5, 0.03], [0.0001, 0.5]]); for (const f of [207, 211, 216]) clunk(at(f), 0.6);
  // 1974. Wind, and the four notes, slow and out of tune.
  air(at(228), "bandpass", 380, 760, 2.4, [[0.6, 1], [0.4, 2], [0.65, 2], [0.25, 1.4], [0.0001, 1.2]]); [WALK, TALK, SEE, WRITE - 1].forEach((n, i) => bell(at(262 + i * 24), n - 0.18 * i, 0.10 - i * 0.012, 3)); play(at(240), 3, 0.07, 7, { bright: 260, attack: 1.5 }); speak(at(336), [[41, 44, 0.2], [44, 39, 0.3]], 0.03);
  // 1997. One finger, and a row of them goes over.
  chord(at(412), [0, 7, 12], 0.09, 3, { bright: 500, attack: 0.3 }); speak(at(428), [[43, 50, 0.16]], 0.06); motor(at(440), 0.4, 90, 170);
  for (let i = 0; i < 8; i++) { const f = 452 + i * 9; drum(at(f), 0.3 + i * 0.04, 80 + i * 3); play(at(f), 12 + [0, 1, 3, 4, 6, 7, 9, 10][i], 0.11, 0.42, { bright: 600 + i * 130, attack: 0.008 }); air(at(f + 17), "lowpass", 2400, 160, 0.7, [[0.35, 0.004], [0.0001, 0.3]]); boom(at(f + 17), 0.35, 0.7); }
  air(at(518), "lowpass", 160, 520, 1, [[0.45, 0.5], [0.5, 0.35], [0.0001, 0.2]]); boom(at(543), 1, 2.4, 100, 24); air(at(543), "lowpass", 3400, 110, 0.7, [[0.8, 0.005], [0.0001, 1.2]]);
  // 2012. A tunnel, two cards, and then the city.
  play(at(556), 0, 0.10, 4, { bright: 220, attack: 1 }); for (const [f, n] of [[599, 180], [615, 240]]) { air(at(f - 16), "bandpass", 300, 1800, 2, [[0.16, 0.6], [0.0001, 0.05]]); clunk(at(f), 0.9); boom(at(f), 0.6, 0.8); tone(at(f) + 0.05, "sine", n, n * 2.6, [[0.06, 0.4], [0.0001, 0.4]]); }
  swell(at(626), 1.35, 0.3); { const t = at(660); boom(t, 0.9, 2.4); lead(660, SEE, 2.2, 0.13); chord(t, [5, 12, 17, 21, 24], 0.11, 2.6, { bright: 1800 }); } speak(at(676), [[48, 55, 0.12], [55, 60, 0.18]], 0.06); run(660, 744, 5, 0.75);
  // 2016. One stone.
  for (let i = 0; i < 3; i++) bell(at(712 + i * 13), 24 + [0, 7, 3][i], 0.05, 1.2); { const t = at(753); air(t, "bandpass", 3200, 2400, 5, [[1, 0.001], [0.0001, 0.05]]); tone(t, "sine", 1500, 1300, [[0.4, 0.001], [0.0001, 0.09]]); boom(t, 0.9, 2); chord(t, [3, 15, 22, 27, 34], 0.10, 2, { bright: 1500, attack: 0.02 }); } run(764, 852, 3, 0.9);
  // 2017. Paper.
  chord(at(796), [-4, 8, 15, 20], 0.07, 4, { bright: 800, attack: 0.5 }); for (let i = 0; i < 40; i++) air(at(800 + i * 2.4), "bandpass", 1600 + rnd() * 1800, 900, 1.5, [[0.10, 0.04], [0.0001, 0.12]], pan(rnd() * 1.6 - 0.8)); air(at(852), "bandpass", 2600, 1200, 1, [[0.4, 0.004], [0.0001, 0.12]]);
  run(852, 908, -4, 1); for (let i = 0; i < 40; i++) if (i % 3 === 0) bell(at(860 + i), 48 + [0, 3, 7, 10, 12, 15][(i / 3) % 6], 0.02, 0.5, pan(rnd() - 0.5)); swell(at(898), 1.3, 0.28);
  // 2022. It opens its mouth.
  { const t = at(931); boom(t, 1, 2.6); lead(931, TALK, 2.4, 0.13); chord(t, [-2, 10, 17, 22, 26, 29], 0.12, 4.6, { bright: 2100, attack: 0.03 }); speak(t, [[41, 46, 0.16], [46, 44, 0.12], [44, 53, 0.2], [51, 48, 0.12], [48, 58, 0.3]], 0.10); speak(at(966), [[46, 51, 0.14], [51, 49, 0.12], [49, 58, 0.26]], 0.07);
    air(t + 0.6, "bandpass", 700, 1500, 0.45, [[0.22, 1.2], [0.30, 2], [0.0001, 1.6]]); for (let f = 943; f < 1060; f += 12) drum(at(f), 0.45, 95); run(980, 1068, -2, 1); }
  // Then everyone has one. Each goes by, a step up.
  for (let i = 0; i < 6; i++) { const f = 1076 + i * 16, n = [0, 2, 3, 5, 7, 10][i]; air(at(f - 14), "bandpass", 260, 1700, 1.4, [[0.34, 0.5], [0.0001, 0.35]], pan(i % 2 ? 0.5 : -0.5)); drum(at(f), 0.65, 110); chord(at(f), [n, n + 12, n + 19, n + 24], 0.085 + i * 0.008, 0.66, { bright: 1500 + i * 220, attack: 0.012 }); drum(at(f + 8), 0.25, 135); }
  { const t = at(1172); boom(t, 0.9, 1.8); chord(t, [0, 12, 19, 24, 31], 0.13, 1.4, { bright: 2300, attack: 0.02 }); }
  // 2025. It writes: a tick to a letter.
  boom(at(1204), 0.6); lead(1204, WRITE, 1.8, 0.12); for (let f = 1212; f < 1302; f += 1) air(at(f + rnd() * 0.6), "bandpass", 1900 + rnd() * 1600, 1300, 3, [[0.12 + rnd() * 0.12, 0.002], [0.0001, 0.035]], pan(0.2)); run(1208, 1304, 2, 1.05, [0, 12, 7, 16, 12, 19, 7, 12]); speak(at(1240), [[53, 56, 0.1], [56, 53, 0.1], [53, 60, 0.16]], 0.05);
  // The brakes, and then only the room.
  air(at(1322), "bandpass", 2300, 1500, 14, [[0.10, 0.9], [0.13, 1.2], [0.0001, 0.45]]); air(at(1387), "highpass", 1800, 900, 0.6, [[0.30, 0.03], [0.0001, 0.9]]); clunk(at(1385), 0.7); play(at(1330), 0, 0.11, 7, { bright: 260, attack: 1.4 }); chord(at(1392), [12, 19, 28], 0.030, 6, { bright: 900, attack: 1.4, type: "triangle" });
  speak(at(1392), [[51, 48, 0.12], [48, 55, 0.2]], 0.05); motor(at(1412), 1.1, 60, 200, 0.07); clunk(at(1440), 0.5); bell(at(1440), WALK, 0.10, 3.4);
  // Five and a half steps. Each one surer.
  for (let i = 0; i < 6; i++) { const f = 1458 + i * 11.3; clunk(at(f), 0.34); boom(at(f), 0.4, 0.4, 120, 50); motor(at(f - 6), 0.22, 90, 140, 0.03); bell(at(f), [36, 43, 41, 40, 48, 52][i], 0.05 + i * 0.008, 2.2); play(at(f), [0, 0, 5, 5, 7, 7][i], 0.05 + i * 0.012, 0.6, { bright: 500 + i * 160, attack: 0.02 }); }
  play(at(1520), 0, 0.10, 3, { bright: 420, attack: 0.3 }); [[1524, WALK], [1534, TALK], [1546, SEE], [1558, WRITE]].forEach(([f, n]) => bell(at(f), n, 0.08, 3)); for (let f = 1510; f < 1564; f += 1.7) air(at(f + rnd()), "bandpass", 2400 + rnd() * 900, 1800, 3, [[0.09, 0.002], [0.0001, 0.03]]); speak(at(1548), [[51, 55, 0.11], [55, 53, 0.09], [53, 60, 0.2]], 0.07); swell(at(1570), 1.5, 0.36);
  // An app to a wagon.
  for (let i = 0; i < 5; i++) {
    const n = [0, 5, 7, 9, 10][i], t = at(1608 + i * 24); air(at(1590 + i * 24), "bandpass", 1400, 300, 1.2, [[0.25, 0.3], [0.0001, 0.45]]); boom(t, 0.95, 1.4, 105, 26); air(t, "lowpass", 4200, 140, 0.7, [[0.55, 0.005], [0.0001, 0.6]]); clunk(t, 0.5); chord(t, [n, n + 12, n + 16, n + 19, n + 24], 0.12, 1, { bright: 2300, attack: 0.015 }); bell(t, n + 36, 0.06, 1.6);
    for (let k = 0; k < 8; k++) { const q = t + k * 0.125; play(q, n + 24 + [0, 7, 12, 16, 12, 7, 12, 19][k], 0.05, 0.18, { bright: 2900, attack: 0.008, to: pan(k % 2 ? 0.35 : -0.35) }); if (k % 2) drum(q, 0.24, 135); if (k === 4) drum(q, 0.42, 100); }
  }
  // Away. The rails run out, and all four notes are played over the whole orchestra.
  tone(at(1716), "triangle", 620, 616, [[0.10, 0.03], [0.10, 0.3], [0.0001, 0.3]]); tone(at(1716), "triangle", 780, 776, [[0.08, 0.03], [0.08, 0.3], [0.0001, 0.3]]); run(1728, 1816, 0, 1.05, [0, 7, 12, 16, 19, 16, 12, 7]); chord(at(1728), [0, 12, 19, 28], 0.08, 4, { bright: 1300, attack: 1 }); swell(at(1784), 1.5, 0.4);
  { const t = at(1822); boom(t, 1, 3.4, 110, 24); air(t, "lowpass", 260, 1500, 0.6, [[0.35, 0.3], [0.2, 1.6], [0.0001, 2.4]]); chord(t, [0, 12, 19, 24, 28, 31, 36], 0.14, 4.4, { bright: 2300, attack: 0.05 }); [WALK, TALK, SEE, WRITE].forEach((n, i) => { lead(1830 + i * 13, n, i === 3 ? 2.6 : 0.8, 0.13); drum(at(1830 + i * 13), 0.6, 100); }); play(at(1880), 48, 0.05, 2, { bright: 3000, attack: 0.3 }); }
}
