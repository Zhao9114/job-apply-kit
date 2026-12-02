// End of run: paste on a Handshake or LinkedIn page. Returns this run's new entries, grouped:
// "hs,2026-12-02,applied: 123 456 ...". Pipe all output into `python3 tools/seen.py save`.
// Output is cut near 1000 chars, so it pages: bump START by 80 while it says "MORE".
const START = 0;
const src = location.hostname.includes('linkedin') ? 'li' : 'hs';
const seen = JSON.parse(localStorage.getItem(src + 'Seen') || '{}');
const ids = JSON.parse(localStorage.getItem(src + 'New') || '[]').filter(i => seen[i]);
const groups = {};
ids.slice(START, START + 80).forEach(i => (groups[src + ',' + seen[i].join(',')] ||= []).push(i));
(Object.entries(groups).map(([k, v]) => `${k}: ${v.join(' ')}`).join(' ') || 'none') + (ids.length > START + 80 ? ' MORE' : '')
