// Run on a LinkedIn job search results page. Reads the cards only (no clicks), skips cards marked
// "Applied" or in localStorage "liSeen" (loaded by `python3 tools/seen.py start li`), and returns one
// compact line per candidate: index|card text. Last line says SWITCH QUERY when the page is mostly used up.
// Scroll the results list first if fewer than ~25 cards loaded.
if (!/\/jobs\/search/.test(location.pathname)) throw new Error('not a LinkedIn job search page');
const wait = ms => new Promise(r => setTimeout(r, ms));
const seen = JSON.parse(localStorage.getItem('liSeen') || '{}');
const fresh = JSON.parse(localStorage.getItem('liNew') || '[]');
const today = new Date().toLocaleDateString('en-CA');
for (let t = 0; t < 20 && !document.querySelector('button[aria-label^="Dismiss "]'); t++) await wait(300);
const card = b => { let p = b.parentElement; while (p && !p.querySelector('[role=button]:not([aria-label^="Dismiss"]), button:not([aria-label^="Dismiss"])')) p = p.parentElement; return p; };
const dismiss = [...document.querySelectorAll('button[aria-label^="Dismiss "][aria-label$=" job"]')];
const cards = dismiss.map(card);
let known = 0, stale = 0; const out = [];
cards.forEach((c, i) => {
  const id = [...c.querySelectorAll('[componentkey]')].map(e => (e.getAttribute('componentkey').match(/\d{9,}/) || [])[0]).find(Boolean);
  const title = dismiss[i].getAttribute('aria-label').replace(/^Dismiss /, '').replace(/ job$/, '');
  const text = c.innerText.replace(/\s+/g, ' ').replace(/^Selected, /, '').replace(/ \(Verified job\)/g, '').split(title).join(' ').replace(/\s+/g, ' ').trim();
  if (/\bApplied\b/.test(text)) { if (id && !seen[id]) { seen[id] = [today, 'applied']; fresh.push(id); } known++; return; }
  if (id && seen[id]) { known++; return; }
  if (/\b([2-9]|\d\d) weeks? ago|months? ago/.test(text)) { stale++; return; }
  out.push(`${i}|${title.slice(0, 42)}|${text.replace(/ · .*/, '').slice(0, 36)}`);
});
localStorage.setItem('liSeen', JSON.stringify(seen));
localStorage.setItem('liNew', JSON.stringify(fresh));
const used = (known + stale) / Math.max(cards.length, 1);
// Output is cut near 1000 chars: summary first, then at most 10 candidates.
[`cards=${cards.length} seen=${known} old=${stale} candidates=${out.length}` + (used > 0.6 || out.length < 3 ? ' SWITCH QUERY' : ''), ...out.slice(0, 10)].join('\n')
