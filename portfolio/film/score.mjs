// node film/score.mjs OUT.wav : renders score.js in Chrome, which has the synthesiser.
import { readFile, writeFile } from 'node:fs/promises';
import { chromium } from '@playwright/test';
import { LENGTH } from '../src/components/universe/cues.js';
const source = (await readFile(new URL('score.js', import.meta.url), 'utf8')).replace('export function', 'function');
const browser = await chromium.launch({ channel: 'chrome' }), page = await browser.newPage();
const data = await page.evaluate(async ([code, seconds]) => {
  const ctx = new OfflineAudioContext(2, Math.ceil(48000 * seconds), 48000);
  new Function(`${code}; return score`)()(ctx);
  const b = await ctx.startRendering(), l = b.getChannelData(0), r = b.getChannelData(1), out = new Int16Array(l.length * 2); let peak = 0;
  for (let i = 0; i < l.length; i++) peak = Math.max(peak, Math.abs(l[i]), Math.abs(r[i]));
  const k = 0.93 / peak; for (let i = 0; i < l.length; i++) { out[2 * i] = l[i] * k * 32767; out[2 * i + 1] = r[i] * k * 32767; }
  let text = ''; const u = new Uint8Array(out.buffer); for (let i = 0; i < u.length; i += 32768) text += String.fromCharCode(...u.subarray(i, i + 32768)); return btoa(text);
}, [source, LENGTH]);
await browser.close();
const pcm = Buffer.from(data, 'base64'), head = Buffer.alloc(44);
head.write('RIFF', 0); head.writeUInt32LE(36 + pcm.length, 4); head.write('WAVEfmt ', 8); head.writeUInt32LE(16, 16); head.writeUInt16LE(1, 20); head.writeUInt16LE(2, 22); head.writeUInt32LE(48000, 24); head.writeUInt32LE(192000, 28); head.writeUInt16LE(4, 32); head.writeUInt16LE(16, 34); head.write('data', 36); head.writeUInt32LE(pcm.length, 40);
await writeFile(process.argv[2], Buffer.concat([head, pcm]));
