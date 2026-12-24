// core.js — constants, deterministic helpers, drawing primitives, layout registry
'use strict';

const W = 1920, H = 1080, FPS = 30;
const FONT = '"Microsoft YaHei", "SimHei", "Noto Sans CJK SC", sans-serif';

const C = {
  paper: '#F3EFE4',
  ink: '#1E1C18',
  inkSoft: '#4A463C',
  rule: '#B9B0A0',
  neutral: '#8C8577',
  V2: '#6B4C9A',
  V3: '#2E7D5B',
  V4: '#2B6CB0',
  V5: '#D9A21B',
  cross: '#B23A2E',
  proton: '#1F7A8C',
  white: '#FFFFFF',
};

const clamp = (x, a = 0, b = 1) => Math.max(a, Math.min(b, x));
const lerp = (a, b, t) => a + (b - a) * t;
const prog = (t, a, b) => clamp((t - a) / (b - a));
const easeInOut = t => { t = clamp(t); return t < 0.5 ? 4 * t * t * t : 1 - Math.pow(-2 * t + 2, 3) / 2; };
const easeOut = t => 1 - Math.pow(1 - clamp(t), 3);

function hash2(a, b) {
  let n = Math.imul(a | 0, 374761393) + Math.imul(b | 0, 668265263);
  n = Math.imul(n ^ (n >>> 13), 1274126177);
  return ((n ^ (n >>> 16)) >>> 0) / 4294967295;
}

let ctx = null;
let LAYOUT = [];
let PX = 1;

function setCtx(c) { ctx = c; }
function resetLayout() { LAYOUT = []; }
function getLayout() { return LAYOUT; }

function hexToRgb(h) {
  return [parseInt(h.slice(1, 3), 16), parseInt(h.slice(3, 5), 16), parseInt(h.slice(5, 7), 16)];
}
function alpha(hex, a) {
  const [r, g, b] = hexToRgb(hex);
  return `rgba(${r},${g},${b},${a})`;
}

// ---------- camera ----------
function withCamera(cam, fn) {
  ctx.save();
  ctx.translate(W / 2, H / 2);
  ctx.scale(cam.k, cam.k);
  ctx.translate(-cam.cx, -cam.cy);
  const px = PX; PX = 1 / cam.k;
  fn();
  PX = px;
  ctx.restore();
}

// ---------- layout claims ----------
function claim(id, kind, x, y, w, h) {
  const m = ctx.getTransform();
  const P = [[x, y], [x + w, y], [x, y + h], [x + w, y + h]].map(([a, c]) => [m.a * a + m.c * c + m.e, m.b * a + m.d * c + m.f]);
  const xs = P.map(p => p[0]), ys = P.map(p => p[1]);
  LAYOUT.push({
    id, kind,
    x: Math.min(...xs), y: Math.min(...ys),
    w: Math.max(...xs) - Math.min(...xs), h: Math.max(...ys) - Math.min(...ys),
  });
}

// ---------- primitives ----------
function stroke(col, w, alphaV = 1) {
  ctx.strokeStyle = col; ctx.lineWidth = w; ctx.globalAlpha = alphaV;
}
function line(x0, y0, x1, y1, o = {}) {
  const { col = C.ink, w = 4, alpha: a = 1, dash = null } = o;
  if (a <= 0.005) return;
  ctx.save(); stroke(col, w, a); ctx.lineCap = 'round';
  if (dash) ctx.setLineDash(dash);
  ctx.beginPath(); ctx.moveTo(x0, y0); ctx.lineTo(x1, y1); ctx.stroke(); ctx.restore();
}
function arrow(x0, y0, x1, y1, o = {}) {
  const { col = C.ink, w = 5, alpha: a = 1, dash = null, head = 18 } = o;
  if (a <= 0.005) return;
  const ang = Math.atan2(y1 - y0, x1 - x0);
  const bx = x1 - Math.cos(ang) * head * 0.9, by = y1 - Math.sin(ang) * head * 0.9;
  line(x0, y0, bx, by, { col, w, alpha: a, dash });
  ctx.save(); stroke(col, w, a); ctx.fillStyle = col; ctx.globalAlpha = a;
  ctx.beginPath();
  ctx.moveTo(x1, y1);
  ctx.lineTo(x1 - Math.cos(ang - 0.42) * head, y1 - Math.sin(ang - 0.42) * head);
  ctx.lineTo(x1 - Math.cos(ang + 0.42) * head, y1 - Math.sin(ang + 0.42) * head);
  ctx.closePath(); ctx.fill(); ctx.restore();
}
function rrectPath(x, y, w, h, r) {
  ctx.beginPath();
  ctx.moveTo(x + r, y);
  ctx.arcTo(x + w, y, x + w, y + h, r);
  ctx.arcTo(x + w, y + h, x, y + h, r);
  ctx.arcTo(x, y + h, x, y, r);
  ctx.arcTo(x, y, x + w, y, r);
  ctx.closePath();
}
function rrect(x, y, w, h, r, o = {}) {
  const { fill = null, stroke: st = null, lw = 3, alpha: a = 1, dash = null } = o;
  if (a <= 0.005) return;
  ctx.save(); ctx.globalAlpha = a;
  rrectPath(x, y, w, h, r);
  if (fill) { ctx.fillStyle = fill; ctx.fill(); }
  if (st) { ctx.strokeStyle = st; ctx.lineWidth = lw; if (dash) ctx.setLineDash(dash); ctx.stroke(); }
  ctx.restore();
}
function dot(x, y, r, col, a = 1) {
  if (a <= 0.005) return;
  ctx.save(); ctx.globalAlpha = a; ctx.fillStyle = col;
  ctx.beginPath(); ctx.arc(x, y, r, 0, Math.PI * 2); ctx.fill(); ctx.restore();
}
function arcArrow(cx, cy, r, a0, a1, o = {}) {
  const { col = C.ink, w = 5, alpha: a = 1, dash = null, head = 20 } = o;
  if (a <= 0.005) return;
  ctx.save(); stroke(col, w, a); ctx.lineCap = 'round';
  if (dash) ctx.setLineDash(dash);
  ctx.beginPath(); ctx.arc(cx, cy, r, a0, a1, a1 < a0); ctx.stroke(); ctx.restore();
  const dir = a1 < a0 ? -1 : 1;
  const hx = cx + Math.cos(a1) * r, hy = cy + Math.sin(a1) * r;
  const tang = a1 + dir * Math.PI / 2;
  ctx.save(); ctx.fillStyle = col; ctx.globalAlpha = a;
  ctx.beginPath();
  ctx.moveTo(hx + Math.cos(tang) * head, hy + Math.sin(tang) * head);
  ctx.lineTo(hx + Math.cos(tang + 2.5) * head * 0.7, hy + Math.sin(tang + 2.5) * head * 0.7);
  ctx.lineTo(hx + Math.cos(tang - 2.5) * head * 0.7, hy + Math.sin(tang - 2.5) * head * 0.7);
  ctx.closePath(); ctx.fill(); ctx.restore();
}

// ---------- text ----------
function textWidth(str, size, weight = 700, italic = false) {
  ctx.save();
  ctx.font = `${italic ? 'italic ' : ''}${weight} ${size}px ${FONT}`;
  const w = ctx.measureText(str).width;
  ctx.restore();
  return w;
}

// txt: draws text, registers a LAYOUT box (kind 'text') in world coordinates (transformed to screen)
function txt(str, x, y, o = {}) {
  const {
    size = 44, weight = 700, color = C.ink, align = 'center', alpha: a = 1,
    italic = false, id = null, kind = 'text', pad = 2, cap = null, box = true,
  } = o;
  if (a <= 0.005) return 0;
  ctx.save();
  ctx.globalAlpha = clamp(a);
  ctx.font = `${italic ? 'italic ' : ''}${weight} ${size}px ${FONT}`;
  ctx.fillStyle = color;
  ctx.textAlign = align; ctx.textBaseline = 'middle';
  ctx.fillText(str, x, y);
  const w = ctx.measureText(str).width;
  if (box) {
    const x0 = align === 'center' ? x - w / 2 : align === 'right' ? x - w : x;
    const h = size * 1.08;
    claim(id || cap || ('t:' + str.slice(0, 12)), kind, x0 - pad, y - h / 2 - pad, w + pad * 2, h + pad * 2);
  }
  ctx.restore();
  return w;
}

// pill: rounded capsule with centered text (text claimed; pill not claimed)
function pill(str, x, y, o = {}) {
  const { size = 40, bg = C.ink, fg = C.white, weight = 700, align = 'center', alpha: a = 1, padX = 22, h = size * 1.5, id = null } = o;
  if (a <= 0.005) return 0;
  const w = textWidth(str, size, weight) + padX * 2;
  const x0 = align === 'center' ? x - w / 2 : align === 'right' ? x - w : x;
  ctx.save(); ctx.globalAlpha = clamp(a);
  rrect(x0, y - h / 2, w, h, h / 2, { fill: bg });
  ctx.font = `${weight} ${size}px ${FONT}`;
  ctx.fillStyle = fg; ctx.textAlign = 'left'; ctx.textBaseline = 'middle';
  ctx.fillText(str, x0 + padX, y + 1);
  ctx.restore();
  claim(id || ('pill:' + str.slice(0, 10)), 'text', x0, y - h / 2 + 2, w, h - 4);
  return w;
}

// claimBox: register a key object box (kind 'keep')
function claimBox(id, x, y, w, h) { claim(id, 'keep', x, y, w, h); }

// paper background with subtle grain
function makePaper() {
  const cv = document.createElement('canvas'); cv.width = W; cv.height = H;
  const p = cv.getContext('2d');
  p.fillStyle = C.paper; p.fillRect(0, 0, W, H);
  // faint grid
  p.strokeStyle = 'rgba(120,110,95,0.07)'; p.lineWidth = 1;
  for (let x = 0; x <= W; x += 60) { p.beginPath(); p.moveTo(x, 0); p.lineTo(x, H); p.stroke(); }
  for (let y = 0; y <= H; y += 60) { p.beginPath(); p.moveTo(0, y); p.lineTo(W, y); p.stroke(); }
  // grain
  for (let i = 0; i < 42000; i++) {
    const x = hash2(i, 11) * W, y = hash2(i, 29) * H;
    p.fillStyle = hash2(i, 7) < 0.5 ? 'rgba(90,70,45,0.045)' : 'rgba(255,255,255,0.05)';
    p.fillRect(x, y, 1.6, 1.6);
  }
  // soft vignette
  const g = p.createRadialGradient(W / 2, H / 2, W * 0.42, W / 2, H / 2, W * 0.78);
  g.addColorStop(0, 'rgba(0,0,0,0)'); g.addColorStop(1, 'rgba(90,70,40,0.10)');
  p.fillStyle = g; p.fillRect(0, 0, W, H);
  return cv;
}
