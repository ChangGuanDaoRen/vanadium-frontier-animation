// test_audio_review_browser.mjs (M12.1 regression) — real Chrome + real local review server.
//
// Exercises tools/audio-review.html state machine end-to-end and checks that the page state equals
// the server-derived state (POST response / GET /api/state). All results go to a TEMP file; the real
// reports/audio-review-results.json and data/pronunciation.json are never written.
//
// Usage: node tools/test_audio_review_browser.mjs
import { chromium } from 'playwright-core';
import { spawn } from 'node:child_process';
import { existsSync, mkdtempSync, readFileSync, rmSync, writeFileSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join, resolve, dirname } from 'node:path';
import { fileURLToPath } from 'node:url';

const ROOT = resolve(dirname(fileURLToPath(import.meta.url)), '..');
const tmp = mkdtempSync(join(tmpdir(), 'vf-review-'));
const resultsPath = join(tmp, 'audio-review-results.json');
const failures = [];
const log = (...a) => console.log(...a);
const check = (cond, msg) => { if (!cond) { failures.push(msg); console.error('FAIL:', msg); } else { log('ok  :', msg); } };

function freePort() { return 18765 + Math.floor(Math.random() * 1000); }

async function startServer(port, manifestPath, resultsFile = resultsPath) {
  const args = ['tools/audio_review_server.py', '--port', String(port), '--results', resultsFile];
  if (manifestPath) args.push('--manifest', manifestPath);
  const srv = spawn('python', args, { cwd: ROOT, stdio: 'ignore' });
  const base = `http://127.0.0.1:${port}`;
  for (let i = 0; i < 80; i++) {
    try { const r = await fetch(base + '/api/state'); if (r.ok) return { srv, base }; } catch {}
    await new Promise(r => setTimeout(r, 150));
  }
  srv.kill();
  throw new Error('server did not start: ' + base);
}

async function serverState(base) {
  const r = await fetch(base + '/api/state');
  return (await r.json()).state;
}

const pageState = page => page.evaluate(() => document.getElementById('statePill').textContent.replace(/^状态\s*/, '').trim());
const saveMsg = page => page.evaluate(() => document.getElementById('saveMsg').textContent);

async function waitSaved(page, needle) {
  await page.waitForFunction((n) => document.getElementById('saveMsg').textContent.includes(n), needle, { timeout: 15000 });
  return saveMsg(page);
}

async function playLine(page, lid) {
  await page.evaluate(async (lineId) => {
    const a = document.querySelector(`audio[data-line="${lineId}"]`);
    a.muted = true;
    if (a.readyState < 1) await new Promise(r => { a.addEventListener('loadedmetadata', r, { once: true }); setTimeout(r, 1500); });
    a.currentTime = Math.max(0, a.duration - 0.12);
    await a.play().catch(() => {});
    await new Promise(r => { a.addEventListener('ended', r, { once: true }); setTimeout(r, 2500); });
  }, lid);
}

async function setLine(page, lid, verdict, confirmed = true) {
  await page.evaluate(({ lid, verdict, confirmed }) => {
    const card = document.querySelector(`#lines .card[data-line="${lid}"]`);
    const r = card.querySelector(`input[name="verdict-${lid}"][value="${verdict}"]`);
    r.checked = true; r.dispatchEvent(new Event('change', { bubbles: true }));
    const cb = card.querySelector(`[data-confirm="${lid}"]`);
    cb.checked = confirmed; cb.dispatchEvent(new Event('change', { bubbles: true }));
  }, { lid, verdict, confirmed });
}

async function setAllLines(page, verdict) {
  const ids = await page.evaluate(() => [...document.querySelectorAll('#lines .card')].map(c => c.dataset.line));
  for (const lid of ids) await setLine(page, lid, verdict, true);
}

async function setTermOccurrences(page, verdict, except = null) {
  await page.evaluate(({ verdict, except }) => {
    document.querySelectorAll('input[type=radio][name^="tv-"]').forEach(r => {
      if (except && r.name === except) return;
      const v = r.value === verdict ? r : document.querySelector(`input[name="${r.name}"][value="${verdict}"]`);
      v.checked = true; v.dispatchEvent(new Event('change', { bubbles: true }));
    });
  }, { verdict, except });
}

async function setOneTerm(page, name, verdict) {
  await page.evaluate(({ name, verdict }) => {
    const r = document.querySelector(`input[name="${name}"][value="${verdict}"]`);
    r.checked = true; r.dispatchEvent(new Event('change', { bubbles: true }));
  }, { name, verdict });
}

async function setGlobal(page, v) {
  await page.evaluate((v) => { const c = document.getElementById('confirmed'); c.checked = v; c.dispatchEvent(new Event('change', { bubbles: true })); }, v);
}

async function saveDraft(page) { await page.click('#saveDraftBtn'); return waitSaved(page, '部分进度'); }
async function saveComplete(page) { await page.click('#saveCompleteBtn'); return waitSaved(page, '完整提交'); }

const browser = await chromium.launch({ channel: 'chrome' });
const servers = [];
try {
  // ================= server #1: normal manifest =================
  const port1 = freePort();
  const s1 = await startServer(port1); servers.push(s1.srv);
  const page = await browser.newPage();
  const pageErrors = [];
  page.on('pageerror', e => pageErrors.push(String(e.message || e)));
  page.on('dialog', d => d.accept());
  await page.goto(s1.base + '/');
  await page.waitForSelector('#lines .card');
  const initial = await page.evaluate(() => ({
    lines: document.querySelectorAll('#lines .card').length,
    terms: document.querySelectorAll('#terms .card').length,
    audios: document.querySelectorAll('audio').length,
  }));
  check(initial.lines === 13 && initial.audios === 13 && initial.terms === 14, `workbench renders 13 lines / 13 audio / 14 terms (${JSON.stringify(initial)})`);
  check(await pageState(page) === 'DRAFT', 'initial page state is DRAFT');
  check(await serverState(s1.base) === 'DRAFT', 'initial server state is DRAFT');

  // ---- partial progress ----
  await playLine(page, 'L01');
  await setLine(page, 'L01', 'pass', true);
  const msgPartial = await saveDraft(page);
  check(msgPartial.includes('状态 DRAFT'), `partial save reports state DRAFT (${msgPartial.slice(0, 80)})`);
  check(await pageState(page) === 'DRAFT', 'partial page state is DRAFT');
  check(await serverState(s1.base) === 'DRAFT', 'partial server state is DRAFT');
  const savedPartial = JSON.parse(readFileSync(resultsPath, 'utf8'));
  check(savedPartial.confirmed_human_listened === false && savedPartial.lines.find(l => l.line_id === 'L01').verdict === 'pass', 'partial save persisted (confirmed=false, L01 pass)');

  // reload restores from server
  await page.reload(); await page.waitForSelector('#lines .card');
  const restored = await page.evaluate(() => ({
    state: document.getElementById('statePill').textContent,
    l01: (document.querySelector('input[name="verdict-L01"][value="pass"]') || {}).checked === true,
    prog: document.getElementById('progPill').textContent,
  }));
  check(restored.state.includes('DRAFT') && restored.l01, `reload restores partial progress from server (${JSON.stringify(restored)})`);

  // ---- complete all pass -> ALL_PASS ----
  for (const lid of ['L02', 'L03', 'L04', 'L05', 'L06', 'L07', 'L08', 'L09', 'L10', 'L11', 'L12', 'L13']) await playLine(page, lid);
  await setAllLines(page, 'pass');
  await setTermOccurrences(page, 'pass');
  await setGlobal(page, true);
  const msgAllPass = await saveComplete(page);
  check(msgAllPass.includes('状态 ALL_PASS'), `complete all-pass response state ALL_PASS (${msgAllPass.slice(0, 80)})`);
  check(await pageState(page) === 'ALL_PASS', 'page state ALL_PASS after complete all-pass submit');
  check(await serverState(s1.base) === 'ALL_PASS', 'server state ALL_PASS');

  // ---- 12 pass + 1 line uncertain + ALL terms pass -> READY_TO_APPLY (NOT ALL_PASS) ----
  await setLine(page, 'L01', 'uncertain');
  check(await pageState(page) === 'DRAFT', 'after edit (complete submission invalidated) page is DRAFT');
  const msgLineUncertain = await saveComplete(page);
  check(msgLineUncertain.includes('状态 READY_TO_APPLY'), `line uncertain + all terms pass -> READY_TO_APPLY (${msgLineUncertain.slice(0, 80)})`);
  const stLineUncertain = await pageState(page);
  check(stLineUncertain === 'READY_TO_APPLY' && stLineUncertain !== 'ALL_PASS', `page does NOT misreport ALL_PASS when one line is uncertain (${stLineUncertain})`);
  check(await serverState(s1.base) === 'READY_TO_APPLY', 'server matches READY_TO_APPLY for line uncertain');
  const savedUncertain = JSON.parse(readFileSync(resultsPath, 'utf8'));
  check(savedUncertain.lines.find(l => l.line_id === 'L01').verdict === 'uncertain' && savedUncertain.terms.every(t => t.occurrences.every(o => o.verdict === 'pass')), 'results show line uncertain with all term occurrences pass (regression fixture)');

  // ---- 13 lines pass + 16 occurrences pass + 1 term uncertain -> READY_TO_APPLY ----
  await setLine(page, 'L01', 'pass');
  await setOneTerm(page, 'tv-T-001-L03', 'uncertain');
  const msgTermUncertain = await saveComplete(page);
  check(msgTermUncertain.includes('状态 READY_TO_APPLY'), `term uncertain -> READY_TO_APPLY (${msgTermUncertain.slice(0, 80)})`);
  check(await pageState(page) === 'READY_TO_APPLY' && await serverState(s1.base) === 'READY_TO_APPLY', 'page and server both READY_TO_APPLY for term uncertain');

  // ---- line issue -> REVIEW_REQUIRED ----
  await setOneTerm(page, 'tv-T-001-L03', 'pass');
  await setLine(page, 'L02', 'issue');
  const msgLineIssue = await saveComplete(page);
  check(msgLineIssue.includes('状态 REVIEW_REQUIRED'), `line issue -> REVIEW_REQUIRED (${msgLineIssue.slice(0, 80)})`);
  check(await pageState(page) === 'REVIEW_REQUIRED' && await serverState(s1.base) === 'REVIEW_REQUIRED', 'page and server both REVIEW_REQUIRED for line issue');

  // ---- term issue -> REVIEW_REQUIRED ----
  await setLine(page, 'L02', 'pass');
  await setOneTerm(page, 'tv-T-010-L11', 'issue');
  const msgTermIssue = await saveComplete(page);
  check(msgTermIssue.includes('状态 REVIEW_REQUIRED'), `term issue -> REVIEW_REQUIRED (${msgTermIssue.slice(0, 80)})`);
  check(await pageState(page) === 'REVIEW_REQUIRED' && await serverState(s1.base) === 'REVIEW_REQUIRED', 'page and server both REVIEW_REQUIRED for term issue');

  // ---- all judged but no complete confirmation -> DRAFT ----
  await setOneTerm(page, 'tv-T-010-L11', 'pass');
  await setGlobal(page, false);
  check(await pageState(page) === 'DRAFT', 'all judged but global confirmation unchecked -> DRAFT');
  const msgDraft = await saveDraft(page);
  check(msgDraft.includes('状态 DRAFT'), `draft save while all judged -> DRAFT (${msgDraft.slice(0, 80)})`);
  check(await serverState(s1.base) === 'DRAFT', 'server DRAFT when confirmed_human_listened=false even if all judged');
  await setGlobal(page, true);
  check(await pageState(page) === 'DRAFT', 're-checking global confirmation without complete submit stays DRAFT');
  const msgFinalPass = await saveComplete(page);
  check(msgFinalPass.includes('状态 ALL_PASS') && await pageState(page) === 'ALL_PASS', 'final complete all-pass submission returns ALL_PASS');
  check(pageErrors.length === 0, `no page errors (${pageErrors.join(' | ')})`);
  await page.close();

  // ================= server #2: dynamic occurrence count manifest =================
  const man = JSON.parse(readFileSync(resolve(ROOT, 'data/audio-review-manifest.json'), 'utf8'));
  man.lines.find(l => l.line_id === 'L01').term_occurrences.push({ term_id: 'T-099', display_form: '动态测试', tts_form: '动态', phrase: '动态', expected: '测试' });
  man.terms.push({ term_id: 'T-099', display_form: '动态测试', tts_form: '动态', pronunciation: '测试', spoken_rendering: 'test', notes: 'dynamic count fixture',
    occurrences: [{ line_id: 'L01', phrase: '动态', expected: '测试' }] });
  const dynManifest = join(tmp, 'manifest-dynamic.json');
  writeFileSync(dynManifest, JSON.stringify(man, null, 2));
  const port2 = freePort();
  const s2 = await startServer(port2, dynManifest, join(tmp, 'results-dynamic.json')); servers.push(s2.srv);
  const page2 = await browser.newPage();
  await page2.goto(s2.base + '/'); await page2.waitForSelector('#lines .card');
  const dyn = await page2.evaluate(() => ({
    head: document.getElementById('termsHead').textContent,
    prog: document.querySelector('#progress span:nth-child(3)').textContent,
    termCards: document.querySelectorAll('#terms .card').length,
  }));
  check(dyn.head.includes('15 个口播术语') && dyn.head.includes('18 个实际发音位置'), `dynamic header counts 15 terms / 18 occurrences (${dyn.head})`);
  check(/0\/18/.test(dyn.prog) && dyn.termCards === 15, `dynamic occurrence count used instead of hardcoded 17 (${dyn.prog})`);
  await page2.close();

  // ================= server #3: stale manifest hash -> STALE_AUDIO =================
  const stale = JSON.parse(readFileSync(resolve(ROOT, 'data/audio-review-manifest.json'), 'utf8'));
  stale.lines[0].sha256 = '0'.repeat(64);
  const staleManifest = join(tmp, 'manifest-stale.json');
  writeFileSync(staleManifest, JSON.stringify(stale, null, 2));
  const port3 = freePort();
  const s3 = await startServer(port3, staleManifest, join(tmp, 'results-stale.json')); servers.push(s3.srv);
  const page3 = await browser.newPage();
  await page3.goto(s3.base + '/'); await page3.waitForSelector('#lines .card');
  check(await pageState(page3) === 'STALE_AUDIO', 'hash mismatch page state is STALE_AUDIO');
  check(await serverState(s3.base) === 'STALE_AUDIO', 'hash mismatch server state is STALE_AUDIO');
  await page3.close();
} catch (e) {
  failures.push('exception: ' + (e && e.stack || e));
} finally {
  await browser.close();
  for (const s of servers) { try { s.kill(); } catch {} }
  try { rmSync(tmp, { recursive: true, force: true }); } catch {}
}

const realResults = resolve(ROOT, 'reports/audio-review-results.json');
check(!existsSync(realResults), 'real reports/audio-review-results.json was NOT created by tests');

if (failures.length) {
  console.error(`\nBROWSER TEST: FAIL (${failures.length} failures)`);
  process.exit(1);
}
console.log('\nBROWSER TEST: PASS');
