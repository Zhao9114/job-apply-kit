// Run on a Handshake job-search results page. Skips cards whose job ID is in localStorage
// "hsSeen" (loaded by `python3 tools/seen.py start hs`: applied or skipped in the last 30 days), or that are
// older than ~2 weeks, opens only the rest,
// and returns one compact line per direct-apply candidate (index | title | company | button | flags).
// Last line says SWITCH QUERY when the page is mostly used up.
const want = ['Quick apply', 'Apply']; // external mode: ['Apply externally']
const wait = ms => new Promise(r => setTimeout(r, ms));
const seen = JSON.parse(localStorage.getItem('hsSeen') || '{}');
const fresh = JSON.parse(localStorage.getItem('hsNew') || '[]');
const today = new Date().toLocaleDateString('en-CA');
for (let t = 0; t < 20 && !document.querySelector('[role=button] a[aria-label]'); t++) await wait(300);
const cards = () => [...document.querySelectorAll('a[aria-label]')].filter(a => a.closest('[role=button]'));
const idOf = a => ((a.getAttribute('href') || '').match(/\/job-search\/(\d+)/) || [])[1];
const list = cards().map(a => ({ id: idOf(a), label: a.getAttribute('aria-label').replace('Selected, ', '') }));
const old = /\b(\d+mo|[3-9]wk)\b/;
let known = 0, stale = 0; const out = [];
for (const c of list) {
  if (seen[c.id]) { known++; continue; }
  if (old.test(c.label)) { stale++; continue; }
  const a = cards().find(x => idOf(x) === c.id); if (!a) continue;
  a.click();
  for (let t = 0; t < 15 && !(document.querySelector('main h1')?.innerText && c.label.includes(document.querySelector('main h1').innerText.slice(0, 25))); t++) await wait(200);
  await wait(400);
  const h = document.querySelector('main h1'); let p = h;
  while (p && p.parentElement && p.innerText.length < 1500) p = p.parentElement;
  const t = p ? p.innerText : '';
  if (/Applied on/.test(t)) { seen[c.id] = [today, 'applied']; fresh.push(c.id); known++; continue; }
  const btn = [...(p ? p.querySelectorAll('button') : [])].map(b => b.innerText.trim()).find(x => /^(quick apply|apply|apply externally)$/i.test(x)) || '-';
  if (!want.includes(btn)) continue;
  const flags = [...new Set((t.match(/(\d\+? ?years|clearance|U\.?S\.? citizen|Master|PhD|ITAR|unpaid)/gi) || []).map(s => s.toLowerCase()))].slice(0, 3).join(',');
  out.push(`${list.indexOf(c)}|${h.innerText.slice(0, 45)}|${c.label.slice(0, 22)}|${btn}|${flags}`);
  if (out.length >= 10) break;
}
localStorage.setItem('hsSeen', JSON.stringify(seen));
localStorage.setItem('hsNew', JSON.stringify(fresh));
const used = (known + stale) / Math.max(list.length, 1);
// Output is cut near 1000 chars: summary first, then at most 10 candidates.
[`cards=${list.length} seen=${known} old=${stale} candidates=${out.length}` + (used > 0.6 || out.length < 3 ? ' SWITCH QUERY' : ''), ...out].join('\n')
