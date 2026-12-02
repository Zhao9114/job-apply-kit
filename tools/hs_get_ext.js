// Run on a Handshake job page (external or two-step job). Clicks 'Apply externally' (and 'Step 2' if shown) but
// catches window.open so the company site does NOT open in a stray window outside the tab group.
// Returns the real URL; then navigate your own tab to it (window.__extUrl holds the full URL).
await new Promise(r=>setTimeout(r,2500));
window.__opened=[]; window.open=function(u){window.__opened.push(String(u)); const loc={assign(v){window.__opened.push(String(v))},replace(v){window.__opened.push(String(v))},set href(v){window.__opened.push(String(v))}}; const w={closed:false,opener:null,focus(){},close(){},document:{write(){},close(){}}}; Object.defineProperty(w,'location',{get(){return loc},set(v){window.__opened.push(String(v))}}); return w;};
document.addEventListener('click',e=>{const a=e.target.closest&&e.target.closest('a'); if(a&&a.target==='_blank'&&!a.href.includes('joinhandshake')){window.__opened.push(a.href); e.preventDefault();}},true);
const b=[...document.querySelectorAll('main button, main a')].find(b=>b.innerText.trim()==='Apply externally'); if(!b) throw 'no Apply externally button';
b.click(); await new Promise(r=>setTimeout(r,3000));
let u=window.__opened.find(u=>/^https?:/.test(u));
if(!u){ const d=[...document.querySelectorAll('[role=dialog]')].find(d=>d.innerText.includes('Step 2')); if(d){ const s=[...d.querySelectorAll('button')].find(b=>b.innerText.includes('Step 2')); s.click(); await new Promise(r=>setTimeout(r,3500)); u=window.__opened.find(u=>/^https?:/.test(u)); if(!u) u='TWO-STEP: '+d.innerText.replace(/\n+/g,' | ').slice(0,300);} }
window.__extUrl=u||'';
(u||'none').replace(/([?&][^=&]*(token|key|sig|auth)[^=&]*=)[^&]*/gi,'$1X')
