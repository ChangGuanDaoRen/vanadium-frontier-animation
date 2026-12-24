// main.js — animation entry, camera, preview UI (draw(frame) is a pure function)
'use strict';

(function () {
  const TL = window.__TIMELINE__;
  const SB = window.__STORYBOARD__;
  const FPS = TL.fps;
  const FRAMES = TL.total_frames;
  const DUR = FRAMES / FPS;
  const SHOTS = SB.shots;
  const RENDER = new URLSearchParams(location.search).has('render');

  const cv = document.getElementById('c');
  cv.width = W; cv.height = H;
  const g = cv.getContext('2d');
  setCtx(g);
  const paperCanvas = makePaper();

  function camAt(shot, frame) {
    const f0 = shot.start_frame, f1 = shot.end_frame;
    const p = clamp((frame - f0) / Math.max(1, f1 - f0 - 1));
    const e = easeInOut(p);
    const a = shot.camera.from, b = shot.camera.to;
    return { cx: lerp(a.cx, b.cx, e), cy: lerp(a.cy, b.cy, e), k: lerp(a.k, b.k, e) };
  }

  function draw(frame) {
    frame = Math.max(0, Math.min(FRAMES - 1, Math.round(Number(frame) || 0)));
    resetLayout();
    g.setTransform(1, 0, 0, 1, 0, 0);
    g.globalAlpha = 1; g.filter = 'none';
    g.drawImage(paperCanvas, 0, 0);
    let idx = SHOTS.findIndex(s => frame >= s.start_frame && frame < s.end_frame);
    if (idx < 0) idx = SHOTS.length - 1;
    const shot = SHOTS[idx];
    const t = frame / FPS - shot.start_sec;
    const dur = shot.end_sec - shot.start_sec;
    const cam = camAt(shot, frame);
    withCamera(cam, () => { SCENES[idx](t, dur, shot); });
    window.LAYOUT = getLayout();
    if (!RENDER) updateSubtitle(frame);
    return window.LAYOUT;
  }

  window.draw = draw;
  window.FRAMES = FRAMES;
  window.FPS = FPS;
  window.CUES = SHOTS.slice(1).map(s => s.start_sec);

  // ---------- preview UI (not part of draw) ----------
  if (RENDER) return;

  const subEl = document.getElementById('subtitle');
  const timeEl = document.getElementById('time');
  const rangeEl = document.getElementById('seek');
  const playBtn = document.getElementById('play');
  const subChk = document.getElementById('subToggle');
  const fsBtn = document.getElementById('fs');
  const metaEl = document.getElementById('meta');

  let playing = true;
  let curFrame = 0;
  let baseFrame = 0;
  let baseTime = performance.now();

  function lineOfShot(idx) {
    const lid = SHOTS[idx].line_ids[0];
    return TL.lines.find(l => l.line_id === lid);
  }
  function updateSubtitle(frame) {
    if (!subEl) return;
    if (!subChk || !subChk.checked) { subEl.style.display = 'none'; return; }
    // show subtitle only while the current frame is inside a line's real speech interval
    const line = TL.lines.find(l => frame >= l.start_frame && frame < l.end_frame);
    if (!line) { subEl.style.display = 'none'; subEl.textContent = ''; return; }
    const script = window.__SCRIPT__;
    const sl = script.lines.find(l => l.line_id === line.line_id);
    subEl.textContent = sl ? sl.subtitle_text : '';
    subEl.style.display = subEl.textContent ? 'block' : 'none';
  }
  function fmt(s) {
    const m = Math.floor(s / 60), ss = Math.floor(s % 60);
    return String(m).padStart(2, '0') + ':' + String(ss).padStart(2, '0');
  }
  function refreshUI(f) {
    curFrame = f;
    if (timeEl) timeEl.textContent = fmt(f / FPS) + ' / ' + fmt(DUR);
    if (rangeEl) rangeEl.value = String(f);
  }
  function setPlaying(v) {
    playing = v;
    if (playBtn) playBtn.textContent = playing ? '暂停' : '播放';
    if (playing) { baseFrame = curFrame; baseTime = performance.now(); }
  }
  function seekTo(f) {
    baseFrame = f; baseTime = performance.now();
    draw(f); refreshUI(f);
  }
  function startPlaying() {
    if (curFrame >= FRAMES - 1) seekTo(0);   // restart from the top when the film has ended
    baseFrame = curFrame; baseTime = performance.now();
    setPlaying(true);
  }
  function tick(now) {
    if (playing) {
      let f = baseFrame + ((now - baseTime) / 1000) * FPS;
      if (f >= FRAMES - 1) {                 // stop on the last frame (no wrap-around loop)
        refreshUI(FRAMES - 1); draw(FRAMES - 1);
        playing = false;
        if (playBtn) playBtn.textContent = '播放';
        if (rangeEl) rangeEl.value = String(FRAMES - 1);
        requestAnimationFrame(tick);
        return;
      }
      const fi = Math.floor(f);
      draw(fi); refreshUI(fi);
    }
    requestAnimationFrame(tick);
  }

  if (rangeEl) {
    rangeEl.min = '0'; rangeEl.max = String(FRAMES - 1); rangeEl.step = '1';
    rangeEl.addEventListener('input', () => { setPlaying(false); seekTo(Number(rangeEl.value)); });
  }
  if (playBtn) playBtn.addEventListener('click', () => {
    if (playing) setPlaying(false); else startPlaying();
  });
  if (subChk) subChk.addEventListener('change', () => { draw(curFrame); });
  if (fsBtn) fsBtn.addEventListener('click', () => {
    const el = document.getElementById('stage');
    if (document.fullscreenElement) document.exitFullscreen(); else if (el && el.requestFullscreen) el.requestFullscreen();
  });
  addEventListener('keydown', (e) => {
    if (e.code === 'Space') {
      e.preventDefault();
      if (playing) setPlaying(false); else startPlaying();
    }
    else if (e.code === 'ArrowRight') { e.preventDefault(); setPlaying(false); seekTo(Math.min(FRAMES - 1, curFrame + 1)); }
    else if (e.code === 'ArrowLeft') { e.preventDefault(); setPlaying(false); seekTo(Math.max(0, curFrame - 1)); }
    else if (e.code === 'Home') { e.preventDefault(); setPlaying(false); seekTo(0); }
  });
  if (metaEl) metaEl.textContent = FRAMES + ' 帧 @ ' + FPS + ' fps · ' + DUR.toFixed(2) + ' s · 总字数 ' + window.__SCRIPT__.lines.reduce((a, l) => a + l.char_count, 0);

  draw(0); refreshUI(0);
  requestAnimationFrame(tick);
})();
