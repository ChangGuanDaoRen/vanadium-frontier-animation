#!/usr/bin/env node
// build-html.mjs — assemble the single-file Canvas 2D animation master (index.html)
// from src/ modules + data/timeline.json + data/storyboard.json + data/script.json.
// Usage: node tools/build-html.mjs
import { readFileSync, writeFileSync } from 'node:fs';
import { resolve, dirname } from 'node:path';
import { fileURLToPath } from 'node:url';

const ROOT = resolve(dirname(fileURLToPath(import.meta.url)), '..');
const read = p => readFileSync(resolve(ROOT, p), 'utf8');

const timelineFull = JSON.parse(read('data/timeline.json'));
const storyboardFull = JSON.parse(read('data/storyboard.json'));
const script = JSON.parse(read('data/script.json'));

// Runtime payload: keep only what draw()/UI needs. Strip any file-path-like strings
// (audio file names, doc paths) so the single-file HTML stays asset-free.
const timeline = {
  script_version: timelineFull.script_version,
  fps: timelineFull.fps,
  total_frames: timelineFull.total_frames,
  total_sec: timelineFull.total_sec,
  video_sec: timelineFull.video_sec,
  speech_total_sec: timelineFull.speech_total_sec,
  lines: timelineFull.lines.map(l => ({
    line_id: l.line_id, start_sec: l.start_sec, end_sec: l.end_sec,
    duration_sec: l.duration_sec, start_frame: l.start_frame, end_frame: l.end_frame,
  })),
};
const storyboard = {
  storyboard_version: storyboardFull.storyboard_version,
  script_version: storyboardFull.script_version,
  fps: storyboardFull.fps,
  total_frames: storyboardFull.total_frames,
  colors: storyboardFull.colors,
  shots: storyboardFull.shots.map(s => ({
    shot_id: s.shot_id, line_ids: s.line_ids, start_frame: s.start_frame, end_frame: s.end_frame,
    start_sec: s.start_sec, end_sec: s.end_sec, speech_start_sec: s.speech_start_sec, camera: s.camera,
  })),
};

const css = read('src/style.css');
const core = read('src/core.js');
const scenes = read('src/scenes.js');
const main = read('src/main.js');
const tpl = read('src/page.template.html');

const data = [
  'window.__TIMELINE__ = ' + JSON.stringify(timeline) + ';',
  'window.__STORYBOARD__ = ' + JSON.stringify(storyboard) + ';',
  'window.__SCRIPT__ = ' + JSON.stringify({ script_version: script.script_version, lines: script.lines.map(l => ({ line_id: l.line_id, char_count: l.char_count, subtitle_text: l.subtitle_text, tts_text: l.tts_text })) }) + ';',
].join('\n');

const html = tpl
  .replace('/*__CSS__*/', () => css)
  .replace('/*__DATA__*/', () => data)
  .replace('/*__CORE__*/', () => core)
  .replace('/*__SCENES__*/', () => scenes)
  .replace('/*__MAIN__*/', () => main);

writeFileSync(resolve(ROOT, 'index.html'), html, 'utf8');
console.log(`built index.html (${(Buffer.byteLength(html) / 1024).toFixed(1)} KB) frames=${timeline.total_frames} fps=${timeline.fps} shots=${storyboard.shots.length}`);
