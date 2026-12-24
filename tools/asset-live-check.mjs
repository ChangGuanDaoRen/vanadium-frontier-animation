#!/usr/bin/env node
// asset-live-check.mjs — live zero-asset check that works on Windows file:// URLs.
// (The skill's asset-audit.mjs live check compares raw file paths and mis-flags the page itself on Windows;
//  its static scan remains the authority for embedded assets. This script does the live network check.)
// Usage: node tools/asset-live-check.mjs [index.html]
import { chromium } from 'playwright-core';
import { resolve } from 'node:path';

const file = process.argv[2] || 'index.html';
const abs = resolve(file).replace(/\\/g, '/');
const url = 'file:///' + abs.replace(/^\/+/, '') + '?render';
const browser = await chromium.launch({ channel: 'chrome' });
const page = await browser.newPage();
const reqs = [];
const errs = [];
page.on('request', r => reqs.push(r.url()));
page.on('pageerror', e => errs.push(String(e && e.message || e)));
await page.goto(url);
await page.waitForTimeout(1200);
const info = await page.evaluate(() => {
  window.draw(0);
  const l0 = window.LAYOUT ? window.LAYOUT.length : 0;
  window.draw(1000);
  const l1 = window.LAYOUT ? window.LAYOUT.length : 0;
  return { FRAMES: window.FRAMES, FPS: window.FPS, hasDraw: typeof window.draw === 'function', l0, l1, cues: (window.CUES || []).length };
});
await browser.close();
const base = url.split('?')[0];
const external = reqs.filter(u => !u.startsWith(base));
console.log(JSON.stringify({ file: abs, FRAMES: info.FRAMES, FPS: info.FPS, hasDraw: info.hasDraw, layoutBoxesAt0: info.l0, layoutBoxesAt1000: info.l1, cues: info.cues, requests: reqs.length, externalRequests: external.length, pageErrors: errs.length }));
if (errs.length) console.log('pageErrors:', errs.slice(0, 5));
if (external.length) console.log('external:', external.slice(0, 5));
const ok = info.hasDraw && info.FRAMES > 0 && info.FPS === 30 && external.length === 0 && errs.length === 0 && info.l0 > 0;
console.log(ok ? 'CLEAN' : 'FAIL');
process.exit(ok ? 0 : 1);
