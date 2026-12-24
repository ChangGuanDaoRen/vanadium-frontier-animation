#!/usr/bin/env node
// print_handout.mjs — print dist/handout/classroom-handout.html to dist/handout/classroom-handout.pdf
// using local Chrome (playwright-core). A4 portrait, print CSS, background graphics on.
// Also reports the PDF page count via a simple /Count scan and fails if != 1.
import { chromium } from 'playwright-core';
import { readFileSync, statSync, existsSync } from 'node:fs';
import { resolve } from 'node:path';

const ROOT = resolve('.');
const htmlPath = resolve(ROOT, 'dist/handout/classroom-handout.html');
const pdfPath = resolve(ROOT, 'dist/handout/classroom-handout.pdf');
if (!existsSync(htmlPath)) { console.error('missing', htmlPath, '(run python tools/build_handout.py)'); process.exit(1); }

const browser = await chromium.launch({ channel: 'chrome' });
const page = await browser.newPage();
await page.goto('file:///' + htmlPath.replace(/\\/g, '/'), { waitUntil: 'load' });
await page.emulateMedia({ media: 'print' });
await page.pdf({ path: pdfPath, format: 'A4', printBackground: true, preferCSSPageSize: true, margin: { top: '0mm', bottom: '0mm', left: '0mm', right: '0mm' } });
await browser.close();

const buf = readFileSync(pdfPath);
const text = buf.toString('latin1');
const counts = [...text.matchAll(/\/Count\s+(\d+)/g)].map(m => Number(m[1]));
const pages = counts.length ? Math.max(...counts) : 0;
console.log(JSON.stringify({ pdf: pdfPath, bytes: statSync(pdfPath).size, pages }));
if (pages !== 1) { console.error('handout PDF must be exactly 1 page, got', pages); process.exit(1); }
