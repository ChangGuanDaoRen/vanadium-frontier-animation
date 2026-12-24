#!/usr/bin/env node
// render-film.mjs — render index.html frames with headless Chrome and encode the final MP4.
// Differences from the skill's render.mjs (kept for reference):
//  - frames are transferred as PNG (lossless) so the H.264 stream is true yuv420p (tv range, bt709),
//    not yuvj420p from the JPEG pipe;
//  - audio is muxed from the verified 48 kHz mono WAV master (AAC 48 kHz mono, +faststart).
// Usage: node tools/render-film.mjs [--out dist/vanadium-frontier-animation.mp4]
//                                   [--audio dist/audio/vanadium_voiceover_48k_mono.wav]
//                                   [--frames N]  (debug: render only the first N frames, no audio)
import { chromium } from 'playwright-core';
import { spawn, execFileSync } from 'node:child_process';
import { writeFileSync, mkdirSync, existsSync } from 'node:fs';
import { resolve, dirname } from 'node:path';
import { fileURLToPath } from 'node:url';

const ROOT = resolve(dirname(fileURLToPath(import.meta.url)), '..');
const arg = (n, d) => { const i = process.argv.indexOf(n); return i < 0 ? d : process.argv[i + 1]; };
const outPath = resolve(ROOT, arg('--out', 'dist/vanadium-frontier-animation.mp4'));
const audioPath = resolve(ROOT, arg('--audio', 'dist/audio/vanadium_voiceover_48k_mono.wav'));
const maxFrames = Number(arg('--frames', '0')) || 0;

mkdirSync(dirname(outPath), { recursive: true });
const tmpDir = resolve(ROOT, 'temp/m7');
mkdirSync(tmpDir, { recursive: true });
const videoOnly = resolve(tmpDir, 'video_only.mp4');

const browser = await chromium.launch({ channel: 'chrome' });
const page = await browser.newPage();
const errors = [];
page.on('pageerror', e => errors.push(e.message));
await page.goto('file:///' + resolve(ROOT, 'index.html').replace(/\\/g, '/') + '?render');
const info = await page.evaluate(() => ({ FRAMES: window.FRAMES, FPS: window.FPS, w: document.querySelector('canvas').width, h: document.querySelector('canvas').height }));
if (!info.FRAMES || info.FPS !== 30) { console.error('bad page info', info); process.exit(1); }
const total = maxFrames ? Math.min(maxFrames, info.FRAMES) : info.FRAMES;

const grabPng = f => page.evaluate(f => { window.draw(f); return document.querySelector('canvas').toDataURL('image/png').split(',')[1]; }, f);

const ff = spawn('ffmpeg', [
  '-y', '-loglevel', 'error',
  '-f', 'image2pipe', '-framerate', String(info.FPS), '-c:v', 'png', '-i', '-',
  '-vf', 'format=yuv420p',
  '-c:v', 'libx264', '-preset', 'medium', '-crf', '18', '-pix_fmt', 'yuv420p',
  '-color_range', 'tv', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709',
  '-movflags', '+faststart', videoOnly,
], { stdio: ['pipe', 'inherit', 'inherit'] });
let ffDone = false, ffCode = null;
const closed = new Promise(r => ff.on('close', c => { ffDone = true; ffCode = c; r(); }));
ff.stdin.on('error', () => {});
for (let f = 0; f < total; f++) {
  if (ffDone) break;
  const buf = Buffer.from(await grabPng(f), 'base64');
  if (!ff.stdin.write(buf)) await Promise.race([new Promise(r => ff.stdin.once('drain', r)), closed]);
  if (f % 300 === 0) console.log(`frame ${f}/${total}`);
}
ff.stdin.end();
await closed;
await browser.close();
if (ffCode !== 0) { console.error('ffmpeg video encode failed', ffCode); process.exit(1); }
console.log(`video encoded: ${total} frames @ ${info.FPS} fps -> ${videoOnly}`);
if (maxFrames) { console.log('debug frame-limited render, audio mux skipped'); process.exit(0); }

if (!existsSync(audioPath)) { console.error('missing audio', audioPath); process.exit(1); }
execFileSync('ffmpeg', [
  '-y', '-loglevel', 'error',
  '-i', videoOnly, '-i', audioPath,
  '-map', '0:v:0', '-map', '1:a:0',
  '-c:v', 'copy',
  '-c:a', 'aac', '-ar', '48000', '-ac', '1', '-b:a', '192k',
  '-movflags', '+faststart', outPath,
]);
console.log('muxed ->', outPath);
if (errors.length) console.warn('page errors:', errors);
