// Template: run `python3 tools/seen.py start li` and paste its output on any LinkedIn page.
const seen = {};
'__CACHE__'.split(';').filter(Boolean).forEach(l => { const [i, d, s] = l.split(','); seen[i] = [d, s]; });
localStorage.setItem('liSeen', JSON.stringify(seen));
localStorage.setItem('liNew', '[]');
`liSeen: ${Object.keys(seen).length}`
