/* The film's sound, made live like its picture: no recordings are loaded. Each
   world has a low chord and its own air (rain, sea, the hum of a machine), the
   ship's engines follow how near and how hard it is flying, and portals and
   emblems have a hit each. Nothing plays until the visitor turns it on. */
// Chord in hertz, how bright it is, then the air: loudness, pitch, sharpness.
const PLACES = {
  home: [[36.7, 55, 73.4, 110], 260, 0.05, 180, 0.6],
  offline: [[41.2, 61.7, 82.4, 123.5], 620, 0.05, 1400, 3],
  hermione: [[43.7, 65.4, 87.3, 130.8, 155.6], 520, 0.16, 5200, 0.4],
  saywhen: [[36.7, 73.4, 92.5, 110], 700, 0.09, 420, 0.7],
  haloscript: [[49, 73.4, 98, 123.5, 146.8], 480, 0.17, 700, 0.4],
  sirius: [[32.7, 65.4, 98, 130.8, 164.8], 760, 0.04, 2600, 1],
  hedwig: [[38.9, 58.3, 77.8, 116.5, 138.6], 560, 0.05, 900, 4],
};

export function createSound(ctx = new AudioContext()) {
  const rate = ctx.sampleRate, node = (type, set = {}) => { const n = ctx[`create${type}`](); for (const [k, v] of Object.entries(set)) if (n[k] instanceof AudioParam) n[k].value = v; else n[k] = v; return n; };
  const chain = (...nodes) => { nodes.reduce((a, b) => (a.connect(b), b)); return nodes[0]; };
  const fill = (seconds, make) => { const b = ctx.createBuffer(2, rate * seconds, rate); for (let c = 0; c < 2; c++) { const d = b.getChannelData(c); for (let i = 0; i < d.length; i++) d[i] = make(i / rate); } return b; };
  const hiss = fill(3, () => Math.random() * 2 - 1);
  const noise = () => { const n = node("BufferSource", { buffer: hiss, loop: true }); n.start(0, Math.random() * 2); return n; };

  const master = node("Gain", { gain: 0 }), limit = node("DynamicsCompressor", { threshold: -16, ratio: 8, attack: 0.004, release: 0.25 });
  const hall = node("Convolver", { buffer: fill(3.4, (t) => (Math.random() * 2 - 1) * Math.exp(-t * 1.7)) }), wet = node("Gain", { gain: 0.4 }), dry = node("Gain", { gain: 1 });
  chain(dry, limit, master, ctx.destination); chain(dry, hall, wet, limit);

  const beds = {};
  const bed = (name) => {
    const [chord, bright, loud, pitch, q] = PLACES[name], out = node("Gain", { gain: 0 }), tone = node("BiquadFilter", { type: "lowpass", frequency: bright, Q: 0.8 }), air = node("BiquadFilter", { type: "bandpass", frequency: pitch, Q: q });
    const parts = [noise()];
    chain(tone, node("Gain", { gain: 0.09 }), out, dry); chain(parts[0], air, node("Gain", { gain: loud }), out);
    chord.forEach((f, i) => { for (const off of [-4, 5]) { const o = node("Oscillator", { type: i ? "sawtooth" : "sine", frequency: f, detune: off }); chain(o, node("Gain", { gain: i ? 0.5 / i : 1.4 }), tone); o.start(); parts.push(o); } });
    // It breathes.
    const slow = node("Oscillator", { frequency: 0.07 }); chain(slow, node("Gain", { gain: bright * 0.4 }), tone.frequency); slow.start(); parts.push(slow);
    return { out, stop() { for (const p of parts) p.stop(ctx.currentTime + 4); } };
  };
  let place = null;

  const roar = node("BiquadFilter", { type: "lowpass", frequency: 200 }), thrust = node("Gain", { gain: 0 }), side = node("StereoPanner");
  chain(noise(), roar, thrust, side, dry);
  for (const f of [46, 69.5]) { const o = node("Oscillator", { type: "sawtooth", frequency: f }); chain(o, node("Gain", { gain: 0.16 }), roar); o.start(); }

  // One hit: `make` is a source, `shape` its loudness over time.
  const hit = (source, filter, shape, at = ctx.currentTime, to = dry) => { const g = node("Gain", { gain: 0 }); g.gain.setValueAtTime(0.0001, at); let t = at; for (const [level, after] of shape) { t += after; g.gain.exponentialRampToValueAtTime(level, t); } if (filter) chain(source, filter, g, to); else chain(source, g, to); source.start(at); source.stop(t + 0.05); };
  const boom = (from, to, loud, length, at = ctx.currentTime, bus = dry) => { const o = node("Oscillator", { type: "sine" }); o.frequency.setValueAtTime(from, at); o.frequency.exponentialRampToValueAtTime(to, at + length * 0.6); hit(o, null, [[loud, 0.012], [0.0001, length]], at, bus); };
  // An explosion: a crack, a low thump, and the rumble after.
  const burst = (at, size, to = dry) => { const f = node("BiquadFilter", { type: "lowpass" }); f.frequency.setValueAtTime(3800, at); f.frequency.exponentialRampToValueAtTime(90, at + 0.9 + size * 0.5); hit(node("BufferSource", { buffer: hiss, loop: true }), f, [[Math.min(0.75, 0.42 * size), 0.008], [0.14 * size, 0.25], [0.0001, 0.9 + size * 0.7]], at, to); boom(88, 25, Math.min(0.8, 0.5 * size), 0.9 + size * 0.5, at, to); };
  let band = null;

  return {
    world(name) {
      if (place === name || !PLACES[name]) return;
      const now = ctx.currentTime, old = beds[place];
      if (old) { old.out.gain.setTargetAtTime(0, now, 0.7); old.stop(); delete beds[place]; }
      place = name; beds[name] = bed(name); beds[name].out.gain.setTargetAtTime(1, now, 0.9);
    },
    // Every frame: the ship's place and throttle (flight.js).
    engine({ uAt: [x, y, z], uBoost }) {
      const near = 1 / (1 + (x * x + y * y + z * z) * 0.09), now = ctx.currentTime;
      thrust.gain.setTargetAtTime(near * (0.1 + uBoost * 0.34), now, 0.08);
      roar.frequency.setTargetAtTime(110 + uBoost * 620 * near + 160 * near, now, 0.08);
      side.pan.setTargetAtTime(Math.max(-0.9, Math.min(0.9, (x / Math.max(1, Math.abs(z))) * 0.8)), now, 0.08);
    },
    portal() {
      const now = ctx.currentTime, band = node("BiquadFilter", { type: "bandpass", Q: 1.1 });
      band.frequency.setValueAtTime(180, now); band.frequency.exponentialRampToValueAtTime(3800, now + 0.75); band.frequency.exponentialRampToValueAtTime(140, now + 2);
      hit(node("BufferSource", { buffer: hiss }), band, [[0.6, 0.7], [0.0001, 1.4]]); boom(92, 27, 0.6, 1.8, now + 0.55);
    },
    boost() {
      const now = ctx.currentTime, low = node("BiquadFilter", { type: "lowpass", Q: 2 });
      low.frequency.setValueAtTime(240, now); low.frequency.exponentialRampToValueAtTime(2400, now + 0.25); low.frequency.exponentialRampToValueAtTime(160, now + 1.2);
      hit(node("BufferSource", { buffer: hiss }), low, [[0.4, 0.12], [0.0001, 1.1]]); boom(74, 34, 0.35, 0.9);
    },
    shot() { const now = ctx.currentTime, o = node("Oscillator", { type: "sawtooth" }), f = node("BiquadFilter", { type: "bandpass", frequency: 900, Q: 1.5 }); o.frequency.setValueAtTime(1100, now); o.frequency.exponentialRampToValueAtTime(130, now + 0.16); hit(o, f, [[0.12, 0.006], [0.0001, 0.2]]); },
    blast: (size = 1) => burst(ctx.currentTime, size),
    /* The opening's score, from `from` seconds in. 0.4 s to a beat, and every
       cut (story.js) lands on one: a low swell, brass on the reveal, strings
       and drums for the chase, silence before the leap, then a major chord. */
    score(shots, from = 0) {
      this.hush();
      const out = node("Gain", { gain: 0.9 }), zero = ctx.currentTime + 0.06 - from, cues = {}; let sum = 0; for (const s of shots) { cues[s.name] = sum; sum += s.long; }
      chain(out, dry); band = out;
      const when = (t, play) => { if (t >= from - 0.02) play(Math.max(ctx.currentTime, zero + t)); };
      const note = (at, freq, loud, length, { type = "sawtooth", bright = 900, attack = 0.02, spread = 7 } = {}) => {
        const f = node("BiquadFilter", { type: "lowpass", Q: 0.9 }), g = node("Gain", { gain: 0 });
        f.frequency.setValueAtTime(bright * 0.35, at); f.frequency.linearRampToValueAtTime(bright, at + attack + length * 0.15); f.frequency.exponentialRampToValueAtTime(Math.max(60, bright * 0.25), at + length);
        g.gain.setValueAtTime(0.0001, at); g.gain.exponentialRampToValueAtTime(loud, at + attack); g.gain.exponentialRampToValueAtTime(0.0001, at + length);
        for (const off of [-spread, spread]) { const o = node("Oscillator", { type, frequency: freq, detune: off }); o.connect(f); o.start(at); o.stop(at + length + 0.05); } chain(f, g, out);
      };
      const drum = (at, loud = 0.5, pitch = 95) => { boom(pitch, 38, loud, 0.5, at, out); const f = node("BiquadFilter", { type: "lowpass", frequency: 700 }); hit(node("BufferSource", { buffer: hiss }), f, [[loud * 0.25, 0.004], [0.0001, 0.12]], at, out); };
      // Brass: a stack of low fifths that opens like a door.
      const brass = (at, root, length = 2.2, loud = 0.16) => { for (const [k, v] of [[1, 1], [1.5, 0.6], [2, 0.7], [3, 0.3], [4, 0.2]]) note(at, root * k, loud * v, length, { bright: 1500, attack: 0.05, spread: 11 }); boom(80, 26, 0.7, 2.2, at, out); };
      const swell = (at, length, loud = 0.3) => { const f = node("BiquadFilter", { type: "bandpass", Q: 1.4 }); f.frequency.setValueAtTime(160, at); f.frequency.exponentialRampToValueAtTime(4200, at + length); hit(node("BufferSource", { buffer: hiss, loop: true }), f, [[loud, length], [0.0001, 0.08]], at, out); };
      const D = 36.71;
      when(0, (at) => { note(at, D, 0.3, 4.6, { bright: 240, attack: 2.4 }); note(at, D * 1.5, 0.14, 4.6, { bright: 300, attack: 3 }); });
      for (const b of [0, 1.6, 3.2]) when(b, (at) => drum(at, 0.28, 70));
      when(1.2, (at) => note(at, D * 8, 0.035, 3.2, { type: "triangle", bright: 1600, attack: 1.4 }));
      when(3.2, (at) => swell(at, 1.15, 0.22));
      if ("eye" in cues) { when(cues.eye, (at) => brass(at, D, 2.4, 0.2)); when(cues.eye + 1.2, (at) => { swell(at, 1.15, 0.2); drum(at, 0.4); }); }
      // The chase: strings on every half beat, a new root at every cut.
      const roots = { tunnel: 1, city: 0.794, sun: 0.891 }, tune = [4, 6, 4, 8, 4, 6, 9.514, 8];
      for (const [name, root] of Object.entries(roots)) if (name in cues) {
        const { long } = shots.find((s) => s.name === name), start = cues[name];
        when(start, (at) => brass(at, D * root, 1.5, 0.15));
        for (let i = 0; i < Math.round(long / 0.2); i++) when(start + i * 0.2, (at) => { note(at, D * root * tune[i % 8], 0.085, 0.24, { bright: 2300, attack: 0.008 }); if (i % 2 === 0) note(at, D * root * 2, 0.13, 0.3, { bright: 520, attack: 0.008 }); if ([0, 3, 4, 6, 7].includes(i % 8)) drum(at, i % 4 === 0 ? 0.55 : 0.3, i % 4 === 0 ? 100 : 130); });
      }
      if ("city" in cues) when(cues.city + 1.45, (at) => burst(at, 1.1, out));
      if ("sun" in cues) when(cues.sun + 0.55, (at) => burst(at, 1.3, out));
      if ("leap" in cues) {
        when(cues.leap, (at) => { boom(66, 24, 0.55, 1.6, at, out); note(at, D * 8, 0.04, 2.6, { type: "triangle", bright: 1500, attack: 0.8 }); });
        when(cues.leap + 1.3, (at) => swell(at, 1.45, 0.42));
      }
      when("name" in cues ? cues.name : sum, (at) => { boom(110, 24, 0.85, 3, at, out); for (const [k, v] of [[1, 1], [2, 0.8], [3, 0.5], [4, 0.5], [5, 0.34], [6, 0.26], [8, 0.16], [9, 0.10]]) note(at, D * k, 0.13 * v, 6.5, { bright: 1900, attack: 0.09, spread: 6 }); });
    },
    hush() { if (band) { const old = band; band = null; old.gain.setTargetAtTime(0, ctx.currentTime, 0.12); setTimeout(() => old.disconnect(), 1200); } },
    // The last chord: what it kept is let go.
    home() { const at = ctx.currentTime; for (const [i, k] of [2, 3, 4, 5, 6, 8, 10, 12].entries()) hit(node("Oscillator", { type: i < 3 ? "sawtooth" : "sine", frequency: 36.71 * k }), node("BiquadFilter", { type: "lowpass", frequency: 900 + i * 260 }), [[0.075 / (1 + i * 0.22), 0.5 + i * 0.14], [0.0001, 6]], at + i * 0.1); },
    lock() { boom(120, 38, 0.5, 1.3); for (const [i, f] of [587.3, 880, 1174.7].entries()) hit(node("Oscillator", { type: "sine", frequency: f }), null, [[0.035 / (i + 1), 0.02], [0.0001, 2.2]], ctx.currentTime + i * 0.05); },
    on() { ctx.resume?.(); master.gain.setTargetAtTime(0.7, ctx.currentTime, 0.4); },
    off() { master.gain.setTargetAtTime(0, ctx.currentTime, 0.12); setTimeout(() => { if (master.gain.value < 0.02 && ctx.state === "running") ctx.suspend(); }, 900); },
    free: () => ctx.close?.(),
  };
}
