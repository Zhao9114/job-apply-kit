// Template: run `python3 tools/seen.py start hs` and paste its output on
// https://app.joinhandshake.com/job-tracker?status=applied. Do not paste this file directly.
const wait = ms => new Promise(r => setTimeout(r, ms));
const CUTOFF = '__CUTOFF__';
const seen = {};
'__CACHE__'.split(';').filter(Boolean).forEach(l => { const [i, d, s] = l.split(','); seen[i] = [d, s]; });
const fromCache = Object.keys(seen).length;
const fresh = [];
const rows = () => [...document.querySelectorAll('main tbody tr')];
const first = () => (rows()[0]?.innerText || '').trim().slice(0, 60);
const iso = s => { const [m, d, y] = s.split('/'); return `20${y}-${m}-${d}`; };
for (let t = 0; t < 30 && !first(); t++) await wait(300);
let done = false;
for (let p = 0; p < 40 && !done; p++) {
  for (const r of rows()) {
    const id = [...r.querySelectorAll('a[href]')].map(a => (a.getAttribute('href').match(/\/(?:jobs|job-search)\/(\d+)/) || [])[1]).find(Boolean);
    const m = r.innerText.match(/\d{2}\/\d{2}\/\d{2}/);
    if (!id || !m) continue;
    const d = iso(m[0]);
    if (d < CUTOFF) { done = true; break; }
    if (!seen[id]) { seen[id] = [d, 'applied']; fresh.push(id); }
  }
  if (done) break;
  const next = document.querySelector('main [aria-label="next page"]');
  const f = first();
  if (!next || next.getAttribute('aria-disabled') === 'true') break;
  next.click();
  for (let t = 0; t < 30 && (first() === f || !first()); t++) await wait(300);
  if (first() === f) break;
}
['hsApplied', 'hsAppliedFull', 'hsSkip'].forEach(k => localStorage.removeItem(k));
localStorage.setItem('hsSeen', JSON.stringify(seen));
localStorage.setItem('hsNew', JSON.stringify(fresh));
`hsSeen: ${Object.keys(seen).length} (cache ${fromCache}, +${fresh.length} from Handshake)`
