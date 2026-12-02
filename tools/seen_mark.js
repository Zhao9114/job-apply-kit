// Run on a Handshake or LinkedIn job page right after deciding on it. Set status to 'applied' or 'skipped'.
const status = 'applied';
const src = location.hostname.includes('linkedin') ? 'li' : 'hs';
const id = (location.href.match(/(?:\/jobs\/view\/|currentJobId=|\/job-search\/|\/jobs\/)(\d{6,})/) || [])[1];
const seen = JSON.parse(localStorage.getItem(src + 'Seen') || '{}');
const fresh = JSON.parse(localStorage.getItem(src + 'New') || '[]');
if (id) {
  seen[id] = [new Date().toLocaleDateString('en-CA'), status];
  if (!fresh.includes(id)) fresh.push(id);
  localStorage.setItem(src + 'Seen', JSON.stringify(seen));
  localStorage.setItem(src + 'New', JSON.stringify(fresh));
}
id ? `marked ${status}` : 'no job id in URL'
