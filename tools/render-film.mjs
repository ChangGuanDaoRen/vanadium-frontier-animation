#!/usr/bin/env node
// render-film.mjs — render index.html frames with headless Chrome and encode the final MP4 (M9 hardened).
//
// Guarantees:
//  - pre-flight contract checks: page loads, window.draw exists, FRAMES == data/timeline.json total_frames,
//    FPS == 30, canvas is 1920x1080, zero page errors;
//  - any pageerror (at load or during rendering) aborts with non-zero exit and leaves no final MP4;
//  - PNG frames -> libx264 yuv420p (tv range, bt709) -> mux 48 kHz mono AAC -> +faststart;
//  - post-encode ffprobe verification (codec, size, fps, pix_fmt, audio format, duration, faststart).
//
// Usage: node tools/render-film.mjs [--out dist/vanadium-frontier-animation.mp4]
//                                   [--audio dist/audio/vanadium_voiceover_48k_mono.wav]
//                                   [--frames N]   (debug: render only the first N frames, no audio, no final checks)
import { chromium } from 'playwright-core';
import { spawn, execFileSync } from 'node:child_process';
import { mkdirSync, readFileSync, existsSync, renameSync, rmSync } from 'node:fs';
import { resolve, dirname } from 'node:path';
import { fileURLToPath } from 'node:url';

const ROOT = resolve(dirname(fileURLToPath(import.meta.url)), '..');
const arg = (n, d) => { const i = process.argv.indexOf(n); return i < 0 ? d : process.argv[i + 1]; };
const outPath = resolve(ROOT, arg('--out', 'dist/vanadium-frontier-animation.mp4'));
const audioPath = resolve(ROOT, arg('--audio', 'dist/audio/vanadium_voiceover_48k_mono.wav'));
const maxFrames = Number(arg('--frames', '0')) || 0;
const timeline = JSON.parse(readFileSync(resolve(ROOT, 'data/timeline.json'), 'utf8'));

mkdirSync(dirname(outPath), { recursive: true });
const tmpDir = resolve(ROOT, 'temp/m7');
mkdirSync(tmpDir, { recursive: true });
const videoOnly = resolve(tmpDir, 'video_only.mp4');
const finalTmp = resolve(dirname(outPath), '.render_tmp.mp4');

function fail(msg) { console.error('RENDER FAIL:', msg); process.exit(1); }

const browser = await chromium.launch({ channel: 'chrome' });
const page = await browser.newPage();
const errors = [];
page.on('pageerror', e => errors.push(String((e && e.message) || e)));

const url = 'file:///' + resolve(ROOT, 'index.html').replace(/\\/g, '/') + '?render';
await page.goto(url).catch(e => fail('page load failed: ' + e.message));
if (errors.length) fail('pageerror on load: ' + errors.join(' | '));

const info = await page.evaluate(() => {
  const c = document.querySelector('canvas');
  return {
    FRAMES: window.FRAMES, FPS: window.FPS, hasDraw: typeof window.draw === 'function',
    w: c ? c.width : 0, h: c ? c.height : 0, cues: Array.isArray(window.CUES) ? window.CUES.length : -1,
  };
}).catch(e => fail('contract evaluation failed: ' + e.message));

if (!info.hasDraw) fail('window.draw is missing');
if (!info.FRAMES || info.FPS !== 30) fail(`bad FRAMES/FPS: ${JSON.stringify(info)}`);
if (info.FRAMES !== timeline.total_frames) fail(`window.FRAMES ${info.FRAMES} != timeline.total_frames ${timeline.total_frames}`);
if (info.w !== 1920 || info.h !== 1080) fail(`canvas is ${info.w}x${info.h}, expected 1920x1080`);
if (info.cues !== timeline.lines.length - 1) fail(`window.CUES has ${info.cues} entries, expected ${timeline.lines.length - 1}`);
console.log(`preflight ok: FRAMES=${info.FRAMES} FPS=${info.FPS} canvas=${info.w}x${info.h} cues=${info.cues}`);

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
  if (errors.length) { await browser.close(); fail('pageerror during render at frame ' + f + ': ' + errors.join(' | ')); }
  if (ffDone) break;
  let buf;
  try { buf = Buffer.from(await grabPng(f), 'base64'); }
  catch (e) { await browser.close(); fail('frame grab failed at frame ' + f + ': ' + e.message); }
  if (!ff.stdin.write(buf)) await Promise.race([new Promise(r => ff.stdin.once('drain', r)), closed]);
  if (f % 300 === 0) console.log(`frame ${f}/${total}`);
}
ff.stdin.end();
await closed;
await browser.close();
if (errors.length) fail('pageerror during render: ' + errors.join(' | '));
if (ffCode !== 0) fail('ffmpeg video encode failed with code ' + ffCode);
console.log(`video encoded: ${total} frames @ ${info.FPS} fps -> ${videoOnly}`);

if (maxFrames) { console.log('debug frame-limited render, audio mux and final checks skipped'); process.exit(0); }

if (!existsSync(audioPath)) fail('missing audio ' + audioPath);
try { rmSync(finalTmp, { force: true }); } catch {}
execFileSync('ffmpeg', [
  '-y', '-loglevel', 'error',
  '-i', videoOnly, '-i', audioPath,
  '-map', '0:v:0', '-map', '1:a:0',
  '-c:v', 'copy',
  // M11: keep BT.709 colour tags on the final container (stream copy otherwise drops primaries/transfer)
  '-color_range', 'tv', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709',
  '-c:a', 'aac', '-ar', '48000', '-ac', '1', '-b:a', '192k',
  '-movflags', '+faststart', finalTmp,
], { stdio: ['ignore', 'inherit', 'inherit'] });

// ---------- post-encode verification ----------
const probe = p => JSON.parse(execFileSync('ffprobe', ['-v', 'error', '-show_entries',
  'format=duration,size', '-show_entries',
  'stream=codec_type,codec_name,width,height,r_frame_rate,pix_fmt,sample_rate,channels,nb_frames,duration',
  '-of', 'json', p], { encoding: 'utf8' }));
const j = probe(finalTmp);
const v = j.streams.find(s => s.codec_type === 'video');
const a = j.streams.find(s => s.codec_type === 'audio');
const problems = [];
if (!v) problems.push('no video stream');
else {
  if (v.codec_name !== 'h264') problems.push('video codec ' + v.codec_name);
  if (v.width !== 1920 || v.height !== 1080) problems.push(`size ${v.width}x${v.height}`);
  if (v.pix_fmt !== 'yuv420p') problems.push('pix_fmt ' + v.pix_fmt);
  if (v.r_frame_rate !== '30/1') problems.push('fps ' + v.r_frame_rate);
  if (Number(v.nb_frames) !== timeline.total_frames) problems.push(`frames ${v.nb_frames} != ${timeline.total_frames}`);
}
if (!a) problems.push('no audio stream');
else {
  if (a.codec_name !== 'aac') problems.push('audio codec ' + a.codec_name);
  if (Number(a.sample_rate) !== 48000) problems.push('audio rate ' + a.sample_rate);
  if (a.channels !== 1) problems.push('audio channels ' + a.channels);
  if (Math.abs(Number(a.duration) - timeline.video_sec) > 0.05) problems.push(`audio duration ${a.duration} != ${timeline.video_sec}`);
}
if (Math.abs(Number(j.format.duration) - timeline.video_sec) > 0.05) problems.push(`mp4 duration ${j.format.duration} != ${timeline.video_sec}`);
const head = readFileSync(finalTmp).subarray(0, 4_000_000);
const mo = head.indexOf('moov'), md = head.indexOf('mdat');
if (!(mo >= 0 && md > mo)) problems.push('faststart: moov not before mdat');
if (problems.length) { try { rmSync(finalTmp, { force: true }); } catch {} fail('post-encode checks: ' + problems.join('; ')); }

renameSync(finalTmp, outPath);
if (!existsSync(outPath)) fail('final mp4 missing after rename');
console.log(`RENDER OK: ${outPath} frames=${v.nb_frames} duration=${j.format.duration}s size=${(Number(j.format.size) / 1048576).toFixed(2)}MB`);
