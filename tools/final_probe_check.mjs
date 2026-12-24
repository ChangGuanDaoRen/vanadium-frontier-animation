// final_probe_check.mjs (M12) — shared final-MP4 pre-promotion validation for render-film.mjs and tests.
//
// Enforces the full delivery contract BEFORE the candidate MP4 replaces the official file:
//   H.264 / 1920x1080 / 30 fps / yuv420p / color_range tv / color_space bt709 /
//   color_primaries bt709 / color_transfer bt709 / nb_frames == timeline.total_frames /
//   AAC 48 kHz mono + duration + faststart (moov before mdat).
// On any failure the candidate temp file is deleted and the existing official MP4 is left untouched.
import { readFileSync, renameSync, rmSync } from 'node:fs';

export const PROBE_FIELDS = [
  'codec_type', 'codec_name', 'width', 'height', 'r_frame_rate', 'pix_fmt',
  'sample_rate', 'channels', 'nb_frames', 'duration',
  'color_range', 'color_space', 'color_primaries', 'color_transfer',
].join(',');

export const REQUIRED_COLOR = {
  color_range: 'tv',
  color_space: 'bt709',
  color_primaries: 'bt709',
  color_transfer: 'bt709',
};

export function validateFinalProbe(j, timeline, opts = {}) {
  const problems = [];
  const wantW = opts.width ?? 1920, wantH = opts.height ?? 1080;
  const streams = (j && j.streams) || [];
  const v = streams.find(s => s.codec_type === 'video');
  const a = streams.find(s => s.codec_type === 'audio');
  if (!v) problems.push('no video stream');
  else {
    if (v.codec_name !== 'h264') problems.push('video codec ' + v.codec_name);
    if (Number(v.width) !== wantW || Number(v.height) !== wantH) problems.push(`size ${v.width}x${v.height}`);
    if (v.pix_fmt !== 'yuv420p') problems.push('pix_fmt ' + v.pix_fmt);
    if (v.r_frame_rate !== '30/1') problems.push('fps ' + v.r_frame_rate);
    for (const [k, want] of Object.entries(REQUIRED_COLOR)) {
      if (v[k] !== want) problems.push(`${k} ${v[k]} != ${want}`);
    }
    if (timeline && timeline.total_frames != null && Number(v.nb_frames) !== Number(timeline.total_frames)) {
      problems.push(`frames ${v.nb_frames} != ${timeline.total_frames}`);
    }
  }
  if (!a) problems.push('no audio stream');
  else {
    if (a.codec_name !== 'aac') problems.push('audio codec ' + a.codec_name);
    if (Number(a.sample_rate) !== 48000) problems.push('audio rate ' + a.sample_rate);
    if (Number(a.channels) !== 1) problems.push('audio channels ' + a.channels);
    if (timeline && timeline.video_sec != null && Math.abs(Number(a.duration) - timeline.video_sec) > 0.05) {
      problems.push(`audio duration ${a.duration} != ${timeline.video_sec}`);
    }
  }
  if (timeline && timeline.video_sec != null && Math.abs(Number(j.format && j.format.duration) - timeline.video_sec) > 0.05) {
    problems.push(`mp4 duration ${j.format && j.format.duration} != ${timeline.video_sec}`);
  }
  return problems;
}

export function promoteFinal(tmpPath, outPath, probeFn, timeline, opts = {}) {
  let j;
  try {
    j = probeFn(tmpPath);
  } catch (e) {
    try { rmSync(tmpPath, { force: true }); } catch {}
    return { ok: false, problems: ['probe failed: ' + (e && e.message)], probe: null };
  }
  const problems = validateFinalProbe(j, timeline, opts);
  let head;
  try { head = readFileSync(tmpPath).subarray(0, 4_000_000); } catch { head = Buffer.alloc(0); }
  const mo = head.indexOf('moov'), md = head.indexOf('mdat');
  if (!(mo >= 0 && md > mo)) problems.push('faststart: moov not before mdat');
  if (problems.length) {
    try { rmSync(tmpPath, { force: true }); } catch {}
    return { ok: false, problems, probe: j };
  }
  renameSync(tmpPath, outPath);
  return { ok: true, problems: [], probe: j };
}
