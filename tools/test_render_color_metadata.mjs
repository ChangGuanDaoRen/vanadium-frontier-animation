// test_render_color_metadata.mjs (M12.6) — BT.709 / final-promotion checks for tools/render-film.mjs.
//
// Creates tiny real H.264+AAC test videos with FFmpeg in an isolated temp dir and verifies
// tools/final_probe_check.mjs: correct tags pass; missing primaries / missing transfer / wrong range fail;
// a failing candidate NEVER replaces the existing official MP4 (candidate deleted, old file intact).
//
// Usage: node tools/test_render_color_metadata.mjs
import { execFileSync } from 'node:child_process';
import { existsSync, mkdtempSync, readFileSync, rmSync, writeFileSync, copyFileSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import { PROBE_FIELDS, validateFinalProbe, promoteFinal } from './final_probe_check.mjs';

const tmp = mkdtempSync(join(tmpdir(), 'vf-color-'));
const failures = [];
const ok = (cond, msg) => { if (cond) console.log('ok  :', msg); else { failures.push(msg); console.error('FAIL:', msg); } };

function makeVideo(out, flags) {
  const args = ['-y', '-loglevel', 'error',
    '-f', 'lavfi', '-i', 'testsrc2=size=1920x1080:rate=30',
    '-f', 'lavfi', '-i', 'sine=frequency=440:sample_rate=48000:duration=0.2',
    '-frames:v', '6', '-c:v', 'libx264', '-preset', 'ultrafast', '-pix_fmt', 'yuv420p',
    ...flags,
    '-c:a', 'aac', '-ar', '48000', '-ac', '1', '-b:a', '64k', '-movflags', '+faststart', out];
  execFileSync('ffmpeg', args, { stdio: 'pipe' });
  return out;
}

function probe(p) {
  const out = execFileSync('ffprobe', ['-v', 'error', '-show_entries', 'format=duration,size',
    '-show_entries', `stream=${PROBE_FIELDS}`, '-of', 'json', p], { encoding: 'utf8', stdio: ['ignore', 'pipe', 'pipe'] });
  return JSON.parse(out);
}

try {
  const x264 = ['-x264-params', 'colorprim=bt709:transfer=bt709:colormatrix=bt709'];
  const goodFlags = [...x264, '-color_range', 'tv', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709'];
  const good = makeVideo(join(tmp, 'good.mp4'), goodFlags);
  const jGood = probe(good);
  const vG = jGood.streams.find(s => s.codec_type === 'video');
  const timeline = { total_frames: Number(vG.nb_frames), video_sec: Number(jGood.format.duration) };

  ok(vG.color_range === 'tv' && vG.color_space === 'bt709' && vG.color_primaries === 'bt709' && vG.color_transfer === 'bt709',
    `fixture carries all four colour tags (${vG.color_range}/${vG.color_space}/${vG.color_primaries}/${vG.color_transfer})`);
  const pGood = validateFinalProbe(jGood, timeline);
  ok(pGood.length === 0, `all four tags correct -> probe passes (${JSON.stringify(pGood)})`);

  const cases = [
    ['missing primaries', ['-x264-params', 'transfer=bt709:colormatrix=bt709', '-color_range', 'tv', '-colorspace', 'bt709', '-color_trc', 'bt709'], 'color_primaries'],
    ['missing transfer', ['-x264-params', 'colorprim=bt709:colormatrix=bt709', '-color_range', 'tv', '-colorspace', 'bt709', '-color_primaries', 'bt709'], 'color_transfer'],
    ['wrong range', [...x264, '-color_range', 'pc', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709'], 'color_range'],
  ];
  for (const [name, flags, field] of cases) {
    const bad = makeVideo(join(tmp, name.replace(/\s+/g, '_') + '.mp4'), flags);
    const jBad = probe(bad);
    const probs = validateFinalProbe(jBad, timeline);
    ok(probs.some(p => p.includes(field)), `${name} -> rejected with ${field} problem (${probs.join('; ')})`);

    // promotion must fail and leave the official file untouched
    const official = join(tmp, 'official-' + name.replace(/\s+/g, '_') + '.mp4');
    writeFileSync(official, 'OFFICIAL-UNTOUCHED');
    const candidate = join(tmp, 'candidate-' + name.replace(/\s+/g, '_') + '.mp4');
    copyFileSync(bad, candidate);
    const r = promoteFinal(candidate, official, probe, timeline);
    ok(!r.ok && r.problems.some(p => p.includes(field)), `${name}: promoteFinal refuses candidate`);
    ok(readFileSync(official, 'utf8') === 'OFFICIAL-UNTOUCHED', `${name}: official MP4 not replaced`);
    ok(!existsSync(candidate), `${name}: failed candidate deleted`);
  }

  // mux failure: candidate file missing / probe throws
  const officialMux = join(tmp, 'official-mux.mp4');
  writeFileSync(officialMux, 'OFFICIAL-MUX');
  const rMux = promoteFinal(join(tmp, 'does-not-exist.mp4'), officialMux, probe, timeline);
  ok(!rMux.ok && rMux.problems.some(p => p.startsWith('probe failed')), `mux failure (missing candidate) -> rejected (${rMux.problems.join('; ')})`);
  ok(readFileSync(officialMux, 'utf8') === 'OFFICIAL-MUX', 'mux failure: official MP4 not replaced');

  // good promotion replaces official
  const officialGood = join(tmp, 'official-good.mp4');
  writeFileSync(officialGood, 'OLD-OFFICIAL');
  const candGood = join(tmp, 'candidate-good.mp4');
  copyFileSync(good, candGood);
  const rGood = promoteFinal(candGood, officialGood, probe, timeline);
  ok(rGood.ok && !existsSync(candGood) && readFileSync(officialGood).equals(readFileSync(good)), 'valid candidate is promoted over the official MP4');

  // frame-count mismatch is also rejected by the probe validator
  const probsFrames = validateFinalProbe(jGood, { ...timeline, total_frames: timeline.total_frames + 1 });
  ok(probsFrames.some(p => p.startsWith('frames ')), `frame-count mismatch rejected (${probsFrames.join('; ')})`);
} catch (e) {
  failures.push('exception: ' + (e && e.stack || e));
} finally {
  try { rmSync(tmp, { recursive: true, force: true }); } catch {}
}

if (failures.length) {
  console.error(`\nCOLOR METADATA TEST: FAIL (${failures.length} failures)`);
  process.exit(1);
}
console.log('\nCOLOR METADATA TEST: PASS');
