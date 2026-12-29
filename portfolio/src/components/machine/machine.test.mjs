import { test } from 'node:test';
import assert from 'node:assert/strict';
import { CLIP } from './hedwigClip.js';
import { RUN } from '../../data/hedwigRun.js';
import { SCENES } from './scenes.js';
import { WORLDS } from '../universe/worlds.js';

test("Hedwig's clip on the laptop is the start of the recorded run", () => {
  assert.deepEqual(CLIP, RUN.slice(0, CLIP.length));
});

const luminance = (hex) => { const [r, g, b] = hex.match(/\w\w/g).map((h) => { const c = parseInt(h, 16) / 255; return c <= 0.03928 ? c / 12.92 : ((c + 0.055) / 1.055) ** 2.4; }); return 0.2126 * r + 0.7152 * g + 0.0722 * b; };
test('text reads at AA on every scene colour', () => {
  for (const { slug, bg, ink } of SCENES) {
    const [hi, lo] = [luminance(bg), luminance(ink)].sort((a, b) => b - a);
    assert.ok((hi + 0.05) / (lo + 0.05) >= 4.5, slug);
  }
});

test('every scene has its own world', () => {
  for (const { slug } of SCENES) assert.ok(WORLDS[slug]?.includes('vec3 world(vec2 p)'), slug);
});

test('the ship has a flight path in every world, from entrance to portal', async () => {
  const { flight, wingmen } = await import('../universe/flight.js');
  for (const world of ['home', 'offline', ...SCENES.map((s) => s.slug)]) {
    for (const at of [{ arrive: 1 }, {}, { go: 1 }, { go: -1 }, { leave: 1 }, { upright: true }]) {
      assert.ok(Object.values(flight(world, { time: 30, ...at })).flat().every(Number.isFinite), world);
    }
    for (const it of wingmen(world, { time: 30 })) assert.ok(it.uAt[2] > flight(world, { time: 30 }).uAt[2], `${world}: wingmen stay behind the lead in the picture`);
    // It starts out of shot (behind, off to one side, or far off) and leaves far ahead.
    const [x, , z] = flight(world, { time: 30, arrive: 1 }).uAt;
    assert.ok((z < 0 || Math.abs(x) > 5 || z > 20) && flight(world, { time: 30, leave: 1 }).uAt[2] > 25, world);
  }
});

test('every world has a palette its accent can be read on', async () => {
  const { PALETTES } = await import('../universe/palettes.js');
  assert.deepEqual(Object.keys(PALETTES).sort(), Object.keys(WORLDS).sort());
  for (const [name, { bg, accent }] of Object.entries(PALETTES)) assert.ok((luminance(accent) + 0.05) / (luminance(bg) + 0.05) > 7, name);
});

test('the opening film has its words at the right moments', async () => {
  const { cue, LENGTH, SHOTS } = await import('../universe/cues.js');
  assert.equal(Math.round(LENGTH * 24), 3354); // as many frames as film/ renders
  const said = SHOTS.filter((s) => s.say);
  assert.equal(said.length, 26);
  assert.ok(SHOTS.every((s) => s.frames > 0) && said.every((s) => s.frames >= 24), 'no line is gone before it can be read');
  assert.deepEqual([0.5, 5, 21, 33, 51, 72, 88, 136].map((t) => cue(t).say?.split(' ')[0]), [undefined, 'In', 'For', 'It', 'And', 'It', 'Within', 'Come']);
  assert.deepEqual([5, 21, 33, 51, 60, 67, 72, 88, 120].map((t) => cue(t).year), [1958, 1974, 1997, 2012, 2016, 2017, 2020, 2022, undefined]);
});

test('the story can be drawn at any moment', async () => {
  const { DEAD, living, ROUND, scene } = await import('../universe/story.js');
  const sound = ({ cast, bolts, shake }) => {
    for (const { kind, ...it } of cast) assert.ok(Object.values(it).flat().every(Number.isFinite), kind);
    for (const { from, to } of bolts) assert.ok([...from, ...to].every(Number.isFinite));
    assert.ok(shake.every((v) => Math.abs(v) < 0.03));
    assert.ok(cast.every((it, i) => !i || it.uAt[2] <= cast[i - 1].uAt[2]), 'furthest first');
  };
  for (const upright of [false, true]) for (let c = 0; c < ROUND * 2; c += 0.25) { sound(scene('hermione', { time: 20 + c, upright }, { war: { clock: c } })); sound(scene('home', { time: 20 + c, upright }, { end: c })); }
  // Each app's ship joins and stays; all of them are there at the end, and what the machine kept is let go.
  const crew = SCENES.map((s) => s.slug), count = (more, pose) => scene('home', { time: 30, ...pose }, more).cast.filter((it) => !it.kind).length;
  assert.equal(count({ crew }) - count({}), crew.length);
  for (let since = 0; since < 3; since += 0.1) sound(scene('sirius', { time: 30 }, { crew, since, war: { clock: 3 + since } }));
  for (let c = 0; c < 20; c += 0.25) sound(scene('home', { time: 30 + c }, { end: c, crew }));
  assert.equal(scene('home', { time: 30 }, { end: 3, crew }).motes, null);
  assert.ok(scene('home', { time: 30 }, { end: 9, crew }).motes.uAge > 0);
  // Hunters come, and a hit takes one away at once.
  assert.deepEqual(living(6, DEAD), [0, 1]);
  assert.deepEqual(living(6, [5.9, DEAD[1]]), [1]);
});
