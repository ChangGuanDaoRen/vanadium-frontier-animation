// scenes.js — 13 shot scenes drawn in local 1920x1080 world coordinates
'use strict';

function rv(t, t0, d = 0.35) { return easeOut(prog(t, t0, t0 + d)); }

function dashedBox(x, y, w, h, col, a, dash = [14, 10], lw = 4) {
  if (a <= 0.005) return;
  ctx.save(); ctx.globalAlpha = a; ctx.strokeStyle = col; ctx.lineWidth = lw; ctx.setLineDash(dash);
  rrectPath(x, y, w, h, 22); ctx.stroke(); ctx.restore();
}

function tank(x, y, w, h, colA, colB, phase, a = 1) {
  if (a <= 0.005) return;
  ctx.save(); ctx.globalAlpha = a;
  rrect(x, y, w, h, 28, { fill: 'rgba(255,255,255,0.55)', stroke: C.ink, lw: 5 });
  ctx.save(); rrectPath(x + 7, y + 7, w - 14, h - 14, 22); ctx.clip();
  const ly = y + h * 0.30;
  const g = ctx.createLinearGradient(x, ly, x, y + h);
  g.addColorStop(0, alpha(colA, 0.72)); g.addColorStop(1, alpha(colB, 0.88));
  ctx.fillStyle = g;
  ctx.beginPath(); ctx.moveTo(x, ly);
  for (let i = 0; i <= w; i += 10) ctx.lineTo(x + i, ly + Math.sin(i * 0.03 + phase) * 5);
  ctx.lineTo(x + w, y + h); ctx.lineTo(x, y + h); ctx.closePath(); ctx.fill();
  // liquid surface highlight
  ctx.strokeStyle = alpha(C.white, 0.55); ctx.lineWidth = 3;
  ctx.beginPath();
  for (let i = 0; i <= w; i += 10) { const yy = ly + Math.sin(i * 0.03 + phase) * 5; if (i === 0) ctx.moveTo(x + i, yy); else ctx.lineTo(x + i, yy); }
  ctx.stroke();
  ctx.restore();
  ctx.restore();
}

function ionField(col, n, x0, y0, x1, y1, phase, seed, r = 11, a = 1, clip = null) {
  if (a <= 0.005) return;
  ctx.save();
  if (clip) { rrectPath(clip[0], clip[1], clip[2], clip[3], clip[4] || 20); ctx.clip(); }
  ctx.globalAlpha = a;
  for (let i = 0; i < n; i++) {
    const bx = hash2(i + seed, 5), by = hash2(i + seed, 17);
    const dx = Math.sin(phase * 0.9 + i * 1.7) * 14;
    const dy = Math.cos(phase * 0.7 + i * 2.3) * 10;
    const x = lerp(x0, x1, (bx + 0.15 * Math.sin(phase * 0.4 + i)) % 1);
    const y = lerp(y0, y1, (by + 0.12 * Math.cos(phase * 0.5 + i * 0.6) + 1) % 1);
    dot(x + dx * 0.4, y + dy * 0.4, r, col, a * (0.75 + 0.25 * hash2(i, seed)));
  }
  ctx.restore();
}

function pipeFlow(pts, t, col, a = 1, w = 5, speed = 1) {
  if (a <= 0.005) return;
  ctx.save(); ctx.globalAlpha = a; ctx.strokeStyle = col; ctx.lineWidth = w; ctx.lineCap = 'round';
  ctx.setLineDash([16, 18]); ctx.lineDashOffset = -((t * 70 * speed) % 34);
  ctx.beginPath(); ctx.moveTo(pts[0][0], pts[0][1]);
  for (let i = 1; i < pts.length; i++) ctx.lineTo(pts[i][0], pts[i][1]);
  ctx.stroke(); ctx.restore();
}

// ============================== S01 系统全景 ==============================
function scene01(t, dur) {
  const a1 = rv(t, 0.10, 0.45), a2 = rv(t, 0.55, 0.45);
  txt('全钒液流电池', 960, 132, { size: 112, alpha: a1, id: 's01-title' });
  txt('能量储存在钒电解液里', 960, 236, { size: 48, weight: 400, alpha: a2, id: 's01-sub' });

  const ga = rv(t, 0.15, 0.6);
  // pipes (behind tanks/stack)
  const pipes = [
    [[216, 800], [216, 958], [760, 958], [760, 760]],
    [[420, 420], [420, 330], [840, 330], [840, 360]],
    [[1708, 800], [1708, 958], [1160, 958], [1160, 760]],
    [[1500, 420], [1500, 330], [1080, 330], [1080, 360]],
  ];
  pipes.forEach((pts, i) => {
    ctx.save(); ctx.globalAlpha = ga;
    ctx.strokeStyle = C.rule; ctx.lineWidth = 14; ctx.lineCap = 'round'; ctx.lineJoin = 'round';
    ctx.beginPath(); ctx.moveTo(pts[0][0], pts[0][1]); for (let k = 1; k < pts.length; k++) ctx.lineTo(pts[k][0], pts[k][1]); ctx.stroke();
    ctx.restore();
    pipeFlow(pts, t, i < 2 ? C.V5 : C.V3, ga, 4, i < 2 ? 1 : 0.9);
  });

  // tanks
  tank(180, 420, 340, 380, C.V5, C.V4, t * 1.6, ga);
  tank(1400, 420, 340, 380, C.V3, C.V2, t * 1.5 + 1.2, ga);
  ctx.save(); ctx.globalAlpha = ga;
  ionField(C.V5, 7, 210, 540, 490, 760, t, 3, 10, 1, [186, 426, 328, 368, 24]);
  ionField(C.V4, 7, 210, 540, 490, 760, t, 9, 10, 1, [186, 426, 328, 368, 24]);
  ionField(C.V3, 7, 1430, 540, 1710, 760, t, 13, 10, 1, [1406, 426, 328, 368, 24]);
  ionField(C.V2, 7, 1430, 540, 1710, 760, t, 19, 10, 1, [1406, 426, 328, 368, 24]);
  ctx.restore();

  // stack
  ctx.save(); ctx.globalAlpha = ga;
  rrect(760, 360, 400, 400, 20, { fill: 'rgba(255,255,255,0.6)', stroke: C.ink, lw: 5 });
  for (let i = 0; i < 9; i++) {
    const x = 790 + i * 40;
    line(x, 384, x, 736, { col: i === 4 ? C.ink : C.rule, w: i === 4 ? 8 : 4, alpha: 0.9 });
  }
  // membrane (center) highlighted subtly
  ctx.strokeStyle = alpha(C.proton, 0.75); ctx.lineWidth = 3; ctx.setLineDash([10, 8]);
  ctx.beginPath(); ctx.moveTo(960, 366); ctx.lineTo(960, 754); ctx.stroke();
  ctx.restore();
  claimBox('s01-stack', 760, 360, 400, 400);
  claimBox('s01-tankL', 180, 420, 340, 380);
  claimBox('s01-tankR', 1400, 420, 340, 380);

  // labels
  txt('正极液', 350, 846, { size: 46, alpha: rv(t, 0.5) , id: 's01-tankL-t' });
  txt('V(V) / V(IV)', 350, 906, { size: 40, weight: 400, alpha: rv(t, 0.6), id: 's01-tankL-f' });
  txt('负极液', 1570, 846, { size: 46, alpha: rv(t, 0.65), id: 's01-tankR-t' });
  txt('V(III) / V(II)', 1570, 906, { size: 40, weight: 400, alpha: rv(t, 0.75), id: 's01-tankR-f' });
  txt('电堆', 960, 826, { size: 46, alpha: rv(t, 0.8), id: 's01-stack-t' });

  txt('示意图，非严格比例', 1830, 1004, { size: 34, weight: 400, align: 'right', color: C.inkSoft, alpha: rv(t, 0.9), id: 's01-note' });
}

// ============================== S02 价态环 ==============================
function scene02(t, dur) {
  const a = rv(t, 0.05, 0.35);
  txt('同一种钒', 960, 120, { size: 96, alpha: a, id: 's02-title' });
  txt('氧化态变化 ↔ 充放电', 960, 218, { size: 48, weight: 400, alpha: rv(t, 0.35), id: 's02-sub' });

  const cx = 960, cy = 585, R = 225;
  const nodes = [
    { ang: -Math.PI / 4, f: 'VO₂⁺', val: '五价', col: C.V5, fg: C.ink },
    { ang: Math.PI / 4, f: 'VO²⁺', val: '四价', col: C.V4, fg: C.white },
    { ang: 3 * Math.PI / 4, f: 'V³⁺', val: '三价', col: C.V3, fg: C.white },
    { ang: -3 * Math.PI / 4, f: 'V²⁺', val: '二价', col: C.V2, fg: C.white },
  ];
  const ga = rv(t, 0.2, 0.5);
  // ring
  ctx.save(); ctx.globalAlpha = ga * 0.9; ctx.strokeStyle = C.rule; ctx.lineWidth = 10;
  ctx.beginPath(); ctx.arc(cx, cy, R, 0, Math.PI * 2); ctx.stroke(); ctx.restore();
  // direction arcs: charge (V(IV)->V(V) right side upward) and discharge (opposite)
  arcArrow(cx, cy, R + 34, Math.PI / 4 - 0.15, -Math.PI / 4 + 0.15, { col: C.ink, w: 6, alpha: ga * 0.75, head: 22 });
  arcArrow(cx, cy, R + 34, -3 * Math.PI / 4 + 0.15, 3 * Math.PI / 4 - 0.15, { col: C.ink, w: 6, alpha: ga * 0.75, head: 22, dash: [12, 10] });

  // electron marker moving along ring
  const eAng = -Math.PI / 4 + (t * 1.1) % (Math.PI * 2);
  dot(cx + Math.cos(eAng) * (R - 46), cy + Math.sin(eAng) * (R - 46), 12, C.cross, ga);
  txt('e⁻', cx + Math.cos(eAng) * (R - 84), cy + Math.sin(eAng) * (R - 84), { size: 34, color: C.cross, alpha: ga, id: 's02-e', box: false });

  nodes.forEach((n, i) => {
    const nx = cx + Math.cos(n.ang) * R, ny = cy + Math.sin(n.ang) * R;
    const na = rv(t, 0.3 + i * 0.18, 0.4);
    if (na <= 0.005) return;
    ctx.save(); ctx.globalAlpha = na;
    ctx.fillStyle = n.col; ctx.beginPath(); ctx.arc(nx, ny, 74, 0, Math.PI * 2); ctx.fill();
    ctx.strokeStyle = C.ink; ctx.lineWidth = 4; ctx.stroke();
    ctx.restore();
    txt(n.f, nx, ny, { size: 48, color: n.fg, alpha: na, id: 's02-f' + i });
    const ly = ny + (n.ang > 0 ? 118 : -118);
    txt(n.val, nx, ly, { size: 44, alpha: na, id: 's02-v' + i });
  });

  // center element symbol
  ctx.save(); ctx.globalAlpha = ga;
  txt('V', cx, cy - 18, { size: 104, alpha: ga, id: 's02-V' });
  txt('钒', cx, cy + 70, { size: 40, weight: 400, alpha: ga, id: 's02-Vzh' });
  ctx.restore();

  txt('放电', 600, cy, { size: 44, alpha: ga, color: C.inkSoft, id: 's02-dis' });
  txt('充电', 1320, cy, { size: 44, alpha: ga, color: C.inkSoft, id: 's02-chg' });
}

// ============================== S03 两罐价态 ==============================
function scene03(t, dur) {
  txt('正极液与负极液', 960, 122, { size: 96, alpha: rv(t, 0.05), id: 's03-title' });
  const ga = rv(t, 0.15, 0.5);

  tank(300, 300, 460, 380, C.V5, C.V4, t * 1.5, ga);
  tank(1160, 300, 460, 380, C.V3, C.V2, t * 1.4 + 0.8, ga);
  ctx.save(); ctx.globalAlpha = ga;
  ionField(C.V5, 9, 320, 420, 740, 650, t, 21, 16, 1, [306, 306, 448, 368, 24]);
  ionField(C.V4, 9, 320, 420, 740, 650, t, 22, 16, 1, [306, 306, 448, 368, 24]);
  ionField(C.V3, 9, 1180, 420, 1600, 650, t, 23, 16, 1, [1166, 306, 448, 368, 24]);
  ionField(C.V2, 9, 1180, 420, 1600, 650, t, 24, 16, 1, [1166, 306, 448, 368, 24]);
  ctx.restore();
  claimBox('s03-tankL', 300, 300, 460, 380);
  claimBox('s03-tankR', 1160, 300, 460, 380);

  txt('正极液', 530, 236, { size: 56, alpha: rv(t, 0.2), id: 's03-lL' });
  txt('负极液', 1390, 236, { size: 56, alpha: rv(t, 0.3), id: 's03-lR' });
  txt('V(V) / V(IV)', 530, 726, { size: 44, alpha: rv(t, 0.35), id: 's03-vL' });
  txt('V(III) / V(II)', 1390, 726, { size: 44, alpha: rv(t, 0.45), id: 's03-vR' });

  // species rows: color dot + formula + Chinese valence
  const rows = [
    { x: 300, y: 826, col: C.V5, f: 'VO₂⁺', zh: '五价', fg: C.ink, t0: 0.5 },
    { x: 300, y: 906, col: C.V4, f: 'VO²⁺', zh: '四价', fg: C.white, t0: 0.7 },
    { x: 1160, y: 826, col: C.V3, f: 'V³⁺', zh: '三价', fg: C.white, t0: 0.9 },
    { x: 1160, y: 906, col: C.V2, f: 'V²⁺', zh: '二价', fg: C.white, t0: 1.1 },
  ];
  rows.forEach((r, i) => {
    const ra = rv(t, r.t0, 0.35);
    if (ra <= 0.005) return;
    ctx.save(); ctx.globalAlpha = ra;
    ctx.fillStyle = r.col; ctx.beginPath(); ctx.roundRect(r.x, r.y - 34, 300, 68, 34); ctx.fill();
    ctx.strokeStyle = C.ink; ctx.lineWidth = 3; ctx.stroke(); ctx.restore();
    txt(r.f, r.x + 78, r.y, { size: 50, color: r.fg, alpha: ra, id: 's03-f' + i });
    txt(r.zh, r.x + 222, r.y, { size: 44, color: r.fg, alpha: ra, id: 's03-z' + i });
  });
  txt('示意图，非严格比例', 1830, 1004, { size: 34, weight: 400, align: 'right', color: C.inkSoft, alpha: rv(t, 1.0), id: 's03-note' });
}

// ============================== S04 膜的功能 ==============================
function scene04(t, dur) {
  txt('隔膜', 960, 122, { size: 96, alpha: rv(t, 0.05), id: 's04-title' });
  const ga = rv(t, 0.15, 0.5);
  // side panels
  rrect(140, 250, 690, 590, 20, { fill: alpha(C.V5, 0.08), stroke: alpha(C.ink, 0.25), lw: 3 });
  rrect(1090, 250, 690, 590, 20, { fill: alpha(C.V3, 0.08), stroke: alpha(C.ink, 0.25), lw: 3 });
  // membrane slab
  const mx = 880, mw = 160;
  rrect(mx, 240, mw, 610, 12, { fill: alpha(C.ink, 0.10), stroke: C.ink, lw: 5 });
  for (let i = 0; i < 9; i++) line(mx + 16 + i * 16, 260, mx + 16 + i * 16, 830, { col: alpha(C.ink, 0.30), w: 3 });
  claimBox('s04-membrane', mx, 240, mw, 610);

  txt('正极液', 485, 210, { size: 44, alpha: rv(t, 0.2), color: C.inkSoft, id: 's04-L' });
  txt('负极液', 1435, 210, { size: 44, alpha: rv(t, 0.2), color: C.inkSoft, id: 's04-R' });
  txt('膜', 960, 210, { size: 48, alpha: rv(t, 0.3), id: 's04-M' });

  // vanadium ions approach the membrane and are turned back (kept outside the membrane slab)
  const leftCols = [C.V5, C.V4, C.V5], rightCols = [C.V3, C.V2, C.V3];
  for (let i = 0; i < 6; i++) {
    const cycle = 3.2, u = ((t + i * 0.55) % cycle) / cycle; // 0..1 approach/return
    const side = i < 3 ? -1 : 1; // left/right approach
    const baseY = 350 + (i % 3) * 150;
    const startX = side < 0 ? 520 : 1400;
    const nearX = side < 0 ? 792 : 1128;
    let x, y;
    if (u < 0.42) { const k = easeOut(u / 0.42); x = lerp(startX, nearX, k); y = baseY; }
    else if (u < 0.62) { const k = (u - 0.42) / 0.2; x = nearX; y = baseY + Math.sin(k * Math.PI) * 18; }
    else { const k = easeInOut((u - 0.62) / 0.38); x = lerp(nearX, startX, k); y = baseY; }
    const col = side < 0 ? leftCols[i % 3] : rightCols[i % 3];
    dot(x, y, 26, col, ga * 0.92);
    if (u >= 0.42 && u < 0.62) {
      arrow(nearX + (side < 0 ? -30 : 30), baseY - 42, nearX + (side < 0 ? -120 : 120), baseY - 74, { col: C.cross, w: 5, alpha: ga * 0.95, head: 15, dash: [8, 6] });
    }
  }
  // protons (small cyan) passing through membrane left->right as streamlines
  for (let j = 0; j < 5; j++) {
    const y = 380 + j * 80;
    const ph = (t * 0.45 + j * 0.17) % 1;
    ctx.save(); ctx.globalAlpha = ga * 0.5; ctx.strokeStyle = C.proton; ctx.lineWidth = 4; ctx.setLineDash([12, 12]);
    ctx.lineDashOffset = -t * 80; ctx.beginPath(); ctx.moveTo(640, y); ctx.lineTo(1280, y); ctx.stroke(); ctx.restore();
    for (let k = 0; k < 4; k++) {
      const x = 640 + ((t * 230 + j * 130 + k * 170) % 640);
      dot(x, y + Math.sin((x + t * 60) * 0.03) * 6, 9, C.proton, ga * 0.95);
    }
  }

  txt('抑制钒离子交叉', 480, 900, { size: 48, alpha: rv(t, 0.5), id: 's04-t1' });
  txt('← 钒离子被挡回', 480, 960, { size: 38, weight: 400, color: C.cross, alpha: rv(t, 0.7), id: 's04-t1b' });
  txt('质子通过', 1440, 900, { size: 48, alpha: rv(t, 0.8), id: 's04-t2' });
  txt('维持电荷平衡', 1440, 960, { size: 38, weight: 400, color: C.proton, alpha: rv(t, 0.95), id: 's04-t3' });
  txt('示意图，非严格比例', 1830, 1004, { size: 34, weight: 400, align: 'right', color: C.inkSoft, alpha: rv(t, 1.0), id: 's04-note' });
}

// ============================== S05 权衡 ==============================
function scene05(t, dur) {
  txt('两种性能，往往难以兼得', 960, 122, { size: 96, alpha: rv(t, 0.05), id: 's05-title' });
  txt('抑制钒离子交叉 ↔ 保持质子传导', 960, 214, { size: 48, weight: 400, alpha: rv(t, 0.35), id: 's05-sub' });

  const ga = rv(t, 0.2, 0.5);
  const dial = (cx, cy, r, label, needleBase, swing, col) => {
    ctx.save(); ctx.globalAlpha = ga;
    ctx.fillStyle = 'rgba(255,255,255,0.6)'; ctx.beginPath(); ctx.arc(cx, cy, r, 0, Math.PI * 2); ctx.fill();
    ctx.strokeStyle = C.ink; ctx.lineWidth = 5; ctx.stroke();
    // ticks
    for (let i = 0; i <= 10; i++) {
      const ang = Math.PI * 0.75 + (i / 10) * Math.PI * 1.5;
      const r0 = r - (i % 5 === 0 ? 30 : 18);
      line(cx + Math.cos(ang) * r0, cy + Math.sin(ang) * r0, cx + Math.cos(ang) * (r - 6), cy + Math.sin(ang) * (r - 6), { col: C.inkSoft, w: i % 5 === 0 ? 5 : 3 });
    }
    // needle
    const ang = needleBase + swing;
    line(cx, cy, cx + Math.cos(ang) * (r - 34), cy + Math.sin(ang) * (r - 34), { col, w: 8 });
    dot(cx, cy, 12, C.ink);
    ctx.restore();
    txt(label, cx, cy - r - 42, { size: 48, alpha: ga, id: 's05-' + label });
  };
  const swing = Math.sin(t * 1.6) * 0.22;
  dial(600, 590, 205, '抑制钒离子交叉', Math.PI * 0.25 - 0.35, swing, C.ink);
  dial(1320, 590, 205, '保持质子传导', Math.PI * 0.75 + 0.35, -swing, C.ink);
  claimBox('s05-dialL', 395, 385, 410, 410);
  claimBox('s05-dialR', 1115, 385, 410, 410);

  const ca = rv(t, 0.6, 0.4);
  txt('往往', 960, 540, { size: 56, alpha: ca, id: 's05-w1' });
  txt('难以兼得', 960, 640, { size: 56, alpha: ca, id: 's05-w2' });
  // opposing dashed arrows between dials
  arrow(830, 496, 1090, 496, { col: C.inkSoft, w: 5, alpha: ca, dash: [12, 10], head: 16 });
  arrow(1090, 704, 830, 704, { col: C.inkSoft, w: 5, alpha: ca, dash: [12, 10], head: 16 });

  txt('趋势示意，不是严格反比例曲线', 960, 980, { size: 36, weight: 400, color: C.inkSoft, alpha: rv(t, 0.9), id: 's05-note' });
}

// ============================== S06 NPBI 材料 ==============================
function scene06(t, dur) {
  txt('2025 · 超薄多孔膜', 960, 122, { size: 96, alpha: rv(t, 0.05), id: 's06-title1' });
  txt('刚性含萘聚苯并咪唑（NPBI）', 960, 236, { size: 96, alpha: rv(t, 0.3), id: 's06-title2', color: C.ink });

  const ga = rv(t, 0.2, 0.6);
  // stack silhouette at left
  ctx.save(); ctx.globalAlpha = ga;
  rrect(120, 470, 260, 330, 18, { fill: 'rgba(255,255,255,0.5)', stroke: alpha(C.ink, 0.55), lw: 4 });
  for (let i = 0; i < 5; i++) line(160 + i * 44, 492, 160 + i * 44, 778, { col: alpha(C.ink, 0.35), w: 4 });
  ctx.restore();
  claimBox('s06-stack', 120, 470, 260, 330);
  txt('电堆', 250, 840, { size: 40, weight: 400, alpha: ga, color: C.inkSoft, id: 's06-stackL' });

  // arrow from stack to film
  arrow(410, 635, 520, 635, { col: C.ink, w: 6, alpha: ga, head: 22 });
  txt('取出', 462, 590, { size: 36, weight: 400, alpha: ga, color: C.inkSoft, id: 's06-take' });

  // film sheet (perspective parallelogram) + pores
  const fa = rv(t, 0.35, 0.6);
  ctx.save(); ctx.globalAlpha = fa;
  const pts = [[560, 470], [1560, 420], [1620, 790], [620, 840]];
  ctx.beginPath(); ctx.moveTo(pts[0][0], pts[0][1]); for (let i = 1; i < 4; i++) ctx.lineTo(pts[i][0], pts[i][1]); ctx.closePath();
  ctx.fillStyle = alpha(C.V5, 0.20); ctx.fill();
  ctx.strokeStyle = C.ink; ctx.lineWidth = 6; ctx.stroke();
  // pores texture: deterministic small ellipses inside parallelogram
  ctx.save(); ctx.clip();
  for (let i = 0; i < 70; i++) {
    const u = hash2(i, 3), v = hash2(i, 7);
    const x = lerp(590, 1600, u) + (v - 0.5) * 40, y = lerp(480, 800, v);
    const rr = 8 + hash2(i, 11) * 14;
    ctx.fillStyle = alpha(C.ink, 0.16);
    ctx.beginPath(); ctx.ellipse(x, y, rr, rr * 0.62, -0.15, 0, Math.PI * 2); ctx.fill();
  }
  ctx.restore();
  ctx.restore();
  claimBox('s06-film', 560, 420, 1060, 420);

  txt('NPBI@HEP', 1090, 650, { size: 64, alpha: rv(t, 0.6), id: 's06-filmL' });
  txt('NPBI 超薄多孔膜', 960, 900, { size: 44, weight: 400, alpha: rv(t, 0.8), color: C.inkSoft, id: 's06-sub2' });
  txt('示意图，非严格比例', 1830, 1004, { size: 34, weight: 400, align: 'right', color: C.inkSoft, alpha: rv(t, 1.0), id: 's06-note' });
}

// ============================== S07 膜结构与 WAXS ==============================
function scene07(t, dur) {
  txt('致密结构 + 蛋形大孔', 960, 122, { size: 96, alpha: rv(t, 0.05), id: 's07-title' });
  const ga = rv(t, 0.15, 0.5);

  // membrane block with egg pores
  ctx.save(); ctx.globalAlpha = ga;
  rrect(140, 270, 800, 560, 24, { fill: alpha(C.V5, 0.12), stroke: C.ink, lw: 5 });
  ctx.save(); ctx.clip();
  const eggs = [[260, 380], [500, 350], [720, 420], [340, 620], [600, 640], [800, 680], [200, 700]];
  eggs.forEach(([ex, ey], i) => {
    ctx.fillStyle = alpha(C.paper, 0.95); ctx.strokeStyle = alpha(C.ink, 0.8); ctx.lineWidth = 4;
    ctx.beginPath(); ctx.ellipse(ex, ey, 92, 58, 0.22 * (i % 2 ? 1 : -1), 0, Math.PI * 2); ctx.fill(); ctx.stroke();
  });
  ctx.restore();
  ctx.restore();
  claimBox('s07-membrane', 140, 270, 800, 560);
  txt('蛋形大孔', 330, 880, { size: 44, alpha: rv(t, 0.3), id: 's07-egg' });
  txt('致密结构（大孔之间）', 720, 880, { size: 44, alpha: rv(t, 0.5), id: 's07-dense' });

  // WAXS panel
  const pa = rv(t, 0.4, 0.5);
  const bx = 1080, by = 290, bw = 700, bh = 400;
  ctx.save(); ctx.globalAlpha = pa;
  rrect(bx, by, bw, bh, 18, { fill: 'rgba(255,255,255,0.55)', stroke: C.ink, lw: 4 });
  // axes
  line(bx + 70, by + bh - 60, bx + bw - 40, by + bh - 60, { col: C.ink, w: 4 });
  arrow(bx + 70, by + bh - 60, bx + bw - 30, by + bh - 60, { col: C.ink, w: 4, head: 14 });
  arrow(bx + 70, by + bh - 60, bx + 70, by + 40, { col: C.ink, w: 4, head: 14 });
  // curve: peak at Q=1.74 on x range 0.6..3.4
  const qx = q => bx + 70 + ((q - 0.6) / (3.4 - 0.6)) * (bw - 130);
  const peakQ = 1.74;
  const drawP = prog(t, 0.5, 1.6);
  ctx.save(); ctx.strokeStyle = C.ink; ctx.lineWidth = 5; ctx.beginPath();
  const steps = 140;
  for (let i = 0; i <= steps * drawP; i++) {
    const q = 0.6 + (3.4 - 0.6) * (i / steps);
    const d = (q - peakQ) / 0.16;
    const y = by + bh - 70 - Math.exp(-0.5 * d * d) * 230 - 16;
    if (i === 0) ctx.moveTo(qx(q), y); else ctx.lineTo(qx(q), y);
  }
  ctx.stroke(); ctx.restore();
  // peak marker
  if (drawP > 0.45) {
    const k = rv(t, 1.3, 0.4);
    line(qx(peakQ), by + bh - 60, qx(peakQ), by + 70, { col: C.cross, w: 3, dash: [10, 8], alpha: k });
    dot(qx(peakQ), by + bh - 70 - 230 - 16, 9, C.cross, k);
  }
  ctx.restore();
  // panel texts
  txt('宽角 X 射线散射（WAXS）', bx + bw / 2, by - 44, { size: 44, alpha: pa, id: 's07-waxs' });
  txt('Q ≈ 1.74 Å⁻¹', qx(peakQ), by + bh + 46 + 0, { size: 40, alpha: rv(t, 1.3), color: C.cross, id: 's07-q' });
  txt('强度', bx + 40, by + 60, { size: 32, weight: 400, alpha: pa, color: C.inkSoft, id: 's07-y' });
  txt('孔径 ≈ 3.6 Å（WAXS 推算）', bx + bw / 2, 880, { size: 52, alpha: rv(t, 1.0), id: 's07-pore' });
  txt('示意图，非严格比例', 1830, 1004, { size: 34, weight: 400, align: 'right', color: C.inkSoft, alpha: rv(t, 1.2), id: 's07-note' });
}

// ============================== S08 尺寸对照 ==============================
function scene08(t, dur) {
  txt('尺寸对照', 960, 120, { size: 96, alpha: rv(t, 0.05), id: 's08-title' });
  const ga = rv(t, 0.15, 0.4);

  const cols = [
    { x: 300, head: 'NPBI@HEP 致密孔', val: '≈ 3.6 Å', note: '（WAXS 推算）', t0: 0.25, accent: C.ink },
    { x: 740, head: '水合钒离子', val: '> 8.1 Å', note: '（转引）', t0: 0.55, accent: C.V4 },
    { x: 1180, head: '水合质子', val: '4.12 Å', note: '（转引）', t0: 0.85, accent: C.proton },
    { x: 1620, head: '膜厚', val: '1.4 µm', note: 'NPBI@HEP', t0: 1.15, accent: C.ink },
  ];
  cols.forEach((c, i) => {
    const a = rv(t, c.t0, 0.35);
    if (a <= 0.005) return;
    // column frame
    ctx.save(); ctx.globalAlpha = a * 0.9;
    rrect(c.x - 200, 300, 400, 520, 20, { fill: 'rgba(255,255,255,0.5)', stroke: alpha(C.ink, 0.35), lw: 3 });
    ctx.restore();
    txt(c.head, c.x, 356, { size: i === 0 ? 38 : 44, alpha: a, id: 's08-h' + i });
    txt(c.val, c.x, 470, { size: 80, alpha: a, id: 's08-v' + i, color: c.accent });
    txt(c.note, c.x, 552, { size: 40, weight: 400, alpha: a, id: 's08-n' + i, color: c.note === '（转引）' ? C.cross : C.inkSoft });
  });

  // simple "not to scale" visual marks (not strict-size comparison)
  const a1 = rv(t, 0.4, 0.4);
  // col1: pore gap marker
  if (a1 > 0) {
    ctx.save(); ctx.globalAlpha = a1;
    line(230, 700, 330, 700, { col: C.inkSoft, w: 4, dash: [8, 8] });
    line(370, 700, 300, 700, { col: C.inkSoft, w: 4 });
    line(230, 700, 300, 700, { col: C.inkSoft, w: 4 });
    // gap between two blocks
    ctx.fillStyle = alpha(C.ink, 0.16); ctx.fillRect(230, 660, 56, 82); ctx.fillRect(314, 660, 56, 82);
    ctx.restore();
    claimBox('s08-gap', 230, 660, 140, 82);
  }
  // col2/3: dashed ion circles (not to scale)
  [[740, 0.7, 70, C.V4, 'ring'], [1180, 1.0, 54, C.proton, 'ring']].forEach(([x, t0, r, col], idx) => {
    const a = rv(t, t0, 0.4); if (a <= 0.005) return;
    ctx.save(); ctx.globalAlpha = a; ctx.strokeStyle = col; ctx.lineWidth = 5; ctx.setLineDash([10, 8]);
    ctx.beginPath(); ctx.arc(x, 700, r, 0, Math.PI * 2); ctx.stroke();
    ctx.restore();
    txt('示意', x, 700, { size: 32, weight: 400, alpha: a, color: C.inkSoft, id: 's08-s' + idx });
  });
  // col4: thickness ruler
  const a4 = rv(t, 1.3, 0.4);
  if (a4 > 0) {
    ctx.save(); ctx.globalAlpha = a4;
    rrect(1620 - 18, 640, 36, 120, 6, { fill: alpha(C.ink, 0.18), stroke: C.ink, lw: 4 });
    line(1510, 640, 1730, 640, { col: C.inkSoft, w: 3 }); line(1510, 760, 1730, 760, { col: C.inkSoft, w: 3 });
    ctx.restore();
    claimBox('s08-thick', 1510, 640, 220, 120);
  }

  txt('示意图，不按比例；水合离子尺寸为论文转引值', 960, 1002, { size: 36, weight: 400, color: C.inkSoft, alpha: rv(t, 1.4), id: 's08-note' });
}

// ============================== S09 作者解释 ==============================
function scene09(t, dur) {
  txt('作者解释', 960, 122, { size: 96, alpha: rv(t, 0.05), id: 's09-title' });
  txt('超薄膜厚度 + 较高亲水性', 960, 210, { size: 52, weight: 400, alpha: rv(t, 0.3), id: 's09-sub' });

  const ga = rv(t, 0.15, 0.4);
  // dashed "author interpretation" frame
  dashedBox(170, 270, 1580, 600, C.ink, ga * 0.8, [18, 12], 4);
  txt('作者解释（非直接观测）', 1750, 236, { size: 36, weight: 400, color: C.inkSoft, alpha: rv(t, 0.5), align: 'right', id: 's09-tag' });

  // left: thin membrane slab with thickness ruler
  const thin = lerp(120, 26, easeInOut(prog(t, 0.5, 2.2)));
  ctx.save(); ctx.globalAlpha = ga;
  ctx.fillStyle = alpha(C.ink, 0.18); ctx.fillRect(520 - thin / 2, 360, thin, 360);
  ctx.strokeStyle = C.ink; ctx.lineWidth = 5; ctx.strokeRect(520 - thin / 2, 360, thin, 360);
  ctx.restore();
  claimBox('s09-thin', 520 - 60, 360, 120, 360);
  txt('超薄膜厚度', 520, 770, { size: 48, alpha: rv(t, 0.4), id: 's09-thinL' });
  txt('1.4 µm', 520, 830, { size: 50, alpha: rv(t, 0.7), color: C.inkSoft, id: 's09-thinV' });

  // right: hydrophilic surface with droplets (contact angle small) + proton streamlines
  const hx = 1240, hy = 540;
  ctx.save(); ctx.globalAlpha = ga;
  // surface
  rrect(hx - 260, hy + 90, 520, 40, 10, { fill: alpha(C.ink, 0.15), stroke: C.ink, lw: 4 });
  // droplets
  for (let i = 0; i < 4; i++) {
    const dx = hx - 180 + i * 120;
    ctx.fillStyle = alpha(C.proton, 0.35); ctx.strokeStyle = C.proton; ctx.lineWidth = 4;
    ctx.beginPath();
    ctx.ellipse(dx, hy + 66, 34 + i * 3, 20 + Math.sin(t + i) * 2, 0, Math.PI, 0);
    ctx.lineTo(dx + 30, hy + 90); ctx.lineTo(dx - 30, hy + 90); ctx.closePath();
    ctx.fill(); ctx.stroke();
  }
  // proton streamlines through the thin slab (dashed)
  for (let j = 0; j < 4; j++) {
    const y = 420 + j * 80;
    ctx.save(); ctx.strokeStyle = C.proton; ctx.lineWidth = 4; ctx.globalAlpha = ga * 0.75; ctx.setLineDash([14, 12]);
    ctx.lineDashOffset = -t * 90;
    ctx.beginPath(); ctx.moveTo(300, y); ctx.lineTo(1240, y + Math.sin(y) * 4); ctx.stroke(); ctx.restore();
    dot(300 + ((t * 220 + j * 150) % 940), y, 8, C.proton, ga);
  }
  ctx.restore();
  txt('较高亲水性', hx, 760, { size: 48, alpha: rv(t, 0.9), id: 's09-hydro' });
  txt('水珠 / 接触角示意', hx, 820, { size: 36, weight: 400, color: C.inkSoft, alpha: rv(t, 1.0), id: 's09-hydro2' });

  txt('有助于减轻小孔对质子传输的不利影响', 960, 950, { size: 48, alpha: rv(t, 1.1), id: 's09-bottom' });
  txt('示意图，非严格比例', 1830, 1004, { size: 34, weight: 400, align: 'right', color: C.inkSoft, alpha: rv(t, 1.2), id: 's09-note' });
}

// ============================== S10 渗透率（对数坐标） ==============================
function scene10(t, dur) {
  txt('VO²⁺ 渗透率', 960, 120, { size: 96, alpha: rv(t, 0.05), id: 's10-title' });
  txt('对数坐标（logarithmic scale）', 960, 206, { size: 44, weight: 400, alpha: rv(t, 0.3), id: 's10-log' });

  const ga = rv(t, 0.2, 0.5);
  const x0 = 640, x1 = 1760;
  const q = v => x0 + (Math.log10(v) - (-7.2)) / ((-4.2) - (-7.2)) * (x1 - x0);
  // axis
  ctx.save(); ctx.globalAlpha = ga;
  line(x0, 330, x0, 720, { col: C.ink, w: 4 });
  line(x0, 720, x1 + 20, 720, { col: C.ink, w: 4 });
  for (let d = -7; d <= -4; d++) {
    const x = q(Math.pow(10, d));
    line(x, 330, x, 720, { col: alpha(C.ink, 0.16), w: 2, dash: [6, 8] });
    line(x, 720, x, 734, { col: C.ink, w: 4 });
  }
  ctx.restore();
  const SUP = { 7: '⁷', 6: '⁶', 5: '⁵', 4: '⁴' };
  for (let d = -7; d <= -4; d++) {
    const x = q(Math.pow(10, d));
    txt('10⁻' + SUP[-d], x, 772, { size: 34, weight: 400, alpha: ga, color: C.inkSoft, id: 's10-tick' + (-d) });
  }
  txt('cm²/h', x1 + 20, 830, { size: 34, weight: 400, alpha: ga, color: C.inkSoft, align: 'right', id: 's10-unit' });

  const bars = [
    { name: 'Nafion 212', val: 6.01e-5, label: '6.01×10⁻⁵ cm²/h', y: 400, col: C.neutral, t0: 0.6 },
    { name: 'NPBI@HEP', val: 2.28e-7, label: '2.28×10⁻⁷ cm²/h', y: 550, col: C.ink, t0: 0.9 },
  ];
  bars.forEach((b, i) => {
    const a = rv(t, b.t0, 0.4); if (a <= 0.005) return;
    const xe = lerp(x0, q(b.val), easeInOut(prog(t, b.t0 + 0.2, b.t0 + 1.5)));
    ctx.save(); ctx.globalAlpha = a;
    ctx.fillStyle = b.col; ctx.fillRect(x0, b.y, xe - x0, 86);
    ctx.restore();
    claimBox('s10-bar' + i, x0, b.y, xe - x0, 86);
    txt(b.name, x0 - 30, b.y + 43, { size: 46, align: 'right', alpha: a, id: 's10-n' + i });
    txt(b.label, x0, b.y - 30, { size: 42, weight: 400, align: 'left', alpha: a, id: 's10-v' + i });
  });

  txt('≈ 1/264（派生值）', 960, 860, { size: 60, alpha: rv(t, 1.6), id: 's10-ratio' });
  txt('条件：常规渗透池 · VO²⁺ · NPBI@HEP 1.4 µm', 960, 960, { size: 40, weight: 400, color: C.inkSoft, alpha: rv(t, 1.8), id: 's10-cond' });
}

// ============================== S11 面积电阻（线性同尺度） ==============================
function scene11(t, dur) {
  txt('面积电阻（AR）', 960, 120, { size: 96, alpha: rv(t, 0.05), id: 's11-title' });
  txt('非质子电导率 · 同一坐标尺度 · 零基线', 960, 206, { size: 44, weight: 400, alpha: rv(t, 0.3), id: 's11-sub' });

  const ga = rv(t, 0.2, 0.5);
  const x0 = 640, x1 = 1520, maxV = 0.08;
  const q = v => x0 + (v / maxV) * (x1 - x0);
  ctx.save(); ctx.globalAlpha = ga;
  line(x0, 330, x0, 720, { col: C.ink, w: 4 });
  line(x0, 720, x1 + 120, 720, { col: C.ink, w: 4 });
  for (let k = 0; k <= 4; k++) {
    const v = k * 0.02, x = q(v);
    line(x, 330, x, 720, { col: alpha(C.ink, 0.14), w: 2, dash: [6, 8] });
    line(x, 720, x, 734, { col: C.ink, w: 4 });
  }
  ctx.restore();
  [0, 0.02, 0.04, 0.06, 0.08].forEach((v, i) => {
    txt(v === 0 ? '0' : v.toFixed(2), q(v), 772, { size: 34, weight: 400, alpha: ga, color: C.inkSoft, id: 's11-tick' + i });
  });
  txt('Ω·cm²', 1770, 772, { size: 34, weight: 400, alpha: ga, color: C.inkSoft, align: 'right', id: 's11-unit' });

  const bars = [
    { name: 'Nafion 212', val: 0.08, label: '0.08 Ω·cm²', y: 400, col: C.neutral, t0: 0.6 },
    { name: 'NPBI@HEP', val: 0.015, label: '0.015 Ω·cm²', y: 550, col: C.ink, t0: 0.9 },
  ];
  bars.forEach((b, i) => {
    const a = rv(t, b.t0, 0.4); if (a <= 0.005) return;
    const xe = lerp(x0, q(b.val), easeInOut(prog(t, b.t0 + 0.2, b.t0 + 1.4)));
    ctx.save(); ctx.globalAlpha = a; ctx.fillStyle = b.col; ctx.fillRect(x0, b.y, xe - x0, 86); ctx.restore();
    claimBox('s11-bar' + i, x0, b.y, xe - x0, 86);
    txt(b.name, x0 - 30, b.y + 43, { size: 46, align: 'right', alpha: a, id: 's11-n' + i });
    txt(b.label, x0, b.y - 30, { size: 42, weight: 400, align: 'left', alpha: a, id: 's11-v' + i });
  });

  txt('约为对照的 1/5', 960, 860, { size: 60, alpha: rv(t, 1.5), id: 's11-ratio' });
  txt('面积电阻，不是质子电导率', 960, 960, { size: 44, weight: 400, color: C.inkSoft, alpha: rv(t, 1.7), id: 's11-warn' });
}

// ============================== S12 单电池结果 ==============================
function scene12(t, dur) {
  txt('单电池 · 200 mA/cm²', 960, 122, { size: 96, alpha: rv(t, 0.05), id: 's12-title' });
  const ga = rv(t, 0.15, 0.4);

  const stats = [
    { x: 420, label: '库仑效率 CE', val: '98.57%', t0: 0.4 },
    { x: 960, label: '能量效率 EE', val: '81.72%', t0: 0.7 },
    { x: 1500, label: '稳定循环', val: '500 圈', t0: 1.0 },
  ];
  stats.forEach((s, i) => {
    const a = rv(t, s.t0, 0.4); if (a <= 0.005) return;
    ctx.save(); ctx.globalAlpha = a;
    rrect(s.x - 230, 290, 460, 200, 20, { fill: 'rgba(255,255,255,0.55)', stroke: alpha(C.ink, 0.35), lw: 3 });
    ctx.restore();
    txt(s.val, s.x, 366, { size: 84, alpha: a, id: 's12-v' + i });
    txt(s.label, s.x, 448, { size: 44, weight: 400, alpha: a, color: C.inkSoft, id: 's12-l' + i });
    claimBox('s12-stat' + i, s.x - 230, 290, 460, 200);
  });

  // EE vs cycle curve (schematic)
  const ca = rv(t, 0.6, 0.5);
  const cx0 = 380, cx1 = 1580, cy0 = 620, cy1 = 900;
  ctx.save(); ctx.globalAlpha = ca;
  line(cx0, cy1, cx1 + 20, cy1, { col: C.ink, w: 4 });
  line(cx0, cy0 - 10, cx0, cy1, { col: C.ink, w: 4 });
  const dp = prog(t, 0.9, 2.4);
  ctx.strokeStyle = C.ink; ctx.lineWidth = 5; ctx.beginPath();
  const n = 120;
  for (let i = 0; i <= n * dp; i++) {
    const u = i / n;
    const x = lerp(cx0, cx1, u);
    // schematic: quick break-in then stable plateau (stable cycling), small ripple
    const rise = easeOut(Math.min(1, u / 0.18));
    const y = lerp(cy1 - 60, cy1 - 215, rise) - Math.sin(u * 22) * 3;
    if (i === 0) ctx.moveTo(x, y); else ctx.lineTo(x, y);
  }
  ctx.stroke(); ctx.restore();
  txt('能量效率随循环（示意）', 960, 600 - 20 + 0, { size: 40, weight: 400, alpha: ca, color: C.inkSoft, id: 's12-curve' });
  txt('循环圈数 → 500', cx1, cy1 + 44, { size: 36, weight: 400, align: 'right', alpha: ca, color: C.inkSoft, id: 's12-x' });

  txt('单电池结果，非电堆或商业化性能', 960, 1000, { size: 40, weight: 400, color: C.inkSoft, alpha: rv(t, 1.6), id: 's12-note' });
}

// ============================== S13 结论边界 ==============================
function scene13(t, dur) {
  txt('单电池结果 ≠ 电堆', 960, 116, { size: 96, alpha: rv(t, 0.05), id: 's13-title' });

  const ga = rv(t, 0.1, 0.5);
  // dashed claim box + texts (above the system, no overlap)
  dashedBox(230, 180, 1460, 250, C.ink, rv(t, 0.3, 0.4) * 0.6, [18, 12], 4);
  txt('这只是单电池结果', 960, 250, { size: 56, alpha: rv(t, 0.3), id: 's13-t1' });
  txt('作者解释待检验', 960, 340, { size: 56, alpha: rv(t, 0.7), id: 's13-t2' });

  ctx.save(); ctx.globalAlpha = ga;
  // tanks with liquid level
  rrect(180, 500, 300, 280, 24, { fill: 'rgba(255,255,255,0.5)', stroke: alpha(C.ink, 0.6), lw: 4 });
  rrect(1440, 500, 300, 280, 24, { fill: 'rgba(255,255,255,0.5)', stroke: alpha(C.ink, 0.6), lw: 4 });
  ctx.save(); rrectPath(187, 507, 286, 266, 20); ctx.clip();
  ctx.fillStyle = alpha(C.V5, 0.55); ctx.fillRect(180, 590, 300, 190);
  ctx.fillStyle = alpha(C.V4, 0.35); ctx.fillRect(180, 690, 300, 90);
  ctx.restore();
  ctx.save(); rrectPath(1447, 507, 286, 266, 20); ctx.clip();
  ctx.fillStyle = alpha(C.V3, 0.55); ctx.fillRect(1440, 590, 300, 190);
  ctx.fillStyle = alpha(C.V2, 0.35); ctx.fillRect(1440, 690, 300, 90);
  ctx.restore();
  ctx.restore();
  ctx.save(); ctx.globalAlpha = ga;
  ionField(C.V5, 3, 210, 620, 450, 750, t, 31, 12, 1, [186, 506, 288, 268, 20]);
  ionField(C.V4, 3, 210, 620, 450, 750, t, 32, 12, 1, [186, 506, 288, 268, 20]);
  ionField(C.V3, 3, 1470, 620, 1710, 750, t, 33, 12, 1, [1446, 506, 288, 268, 20]);
  ionField(C.V2, 3, 1470, 620, 1710, 750, t, 34, 12, 1, [1446, 506, 288, 268, 20]);
  // single-cell stack (highlighted)
  rrect(740, 470, 440, 340, 20, { fill: 'rgba(255,255,255,0.7)', stroke: C.ink, lw: 6 });
  for (let i = 0; i < 7; i++) line(790 + i * 50, 494, 790 + i * 50, 786, { col: alpha(C.ink, 0.5), w: 4 });
  ctx.restore();
  claimBox('s13-stack', 740, 470, 440, 340);
  claimBox('s13-tankL', 180, 500, 300, 280);
  claimBox('s13-tankR', 1440, 500, 300, 280);
  txt('单电池', 960, 866, { size: 48, alpha: rv(t, 0.3), id: 's13-cell' });
  txt('正极液', 330, 826, { size: 44, weight: 400, alpha: ga, color: C.inkSoft, id: 's13-L' });
  txt('负极液', 1590, 826, { size: 44, weight: 400, alpha: ga, color: C.inkSoft, id: 's13-R' });

  // greyed "stack (multi-cell)" silhouette
  const g1 = rv(t, 0.8, 0.5);
  ctx.save(); ctx.globalAlpha = g1 * 0.55;
  ctx.setLineDash([14, 10]);
  rrect(1250, 860, 240, 120, 14, { stroke: C.neutral, lw: 4 });
  for (let i = 0; i < 4; i++) line(1290 + i * 44, 876, 1290 + i * 44, 964, { col: C.neutral, w: 3, dash: [6, 6] });
  ctx.restore();
  txt('电堆（未验证）', 1370, 1004, { size: 40, weight: 400, alpha: g1, color: C.inkSoft, id: 's13-stackL' });

  // greyed long-term icon
  const g2 = rv(t, 1.0, 0.5);
  ctx.save(); ctx.globalAlpha = g2 * 0.55; ctx.strokeStyle = C.neutral; ctx.lineWidth = 4; ctx.setLineDash([12, 10]);
  ctx.beginPath(); ctx.arc(390, 916, 46, 0, Math.PI * 2); ctx.stroke();
  ctx.beginPath(); ctx.moveTo(390, 916); ctx.lineTo(390, 888); ctx.moveTo(390, 916); ctx.lineTo(414, 929); ctx.stroke();
  ctx.restore();
  txt('长期运行（未验证）', 390, 1004, { size: 40, weight: 400, alpha: g2, color: C.inkSoft, id: 's13-long' });

  txt('示意图，非严格比例', 1830, 1004, { size: 34, weight: 400, align: 'right', color: C.inkSoft, alpha: ga, id: 's13-note' });
}

const SCENES = [scene01, scene02, scene03, scene04, scene05, scene06, scene07, scene08, scene09, scene10, scene11, scene12, scene13];
