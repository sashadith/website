// Legal notice and privacy policy open as a pane of glass over the page. The links stay real pages, for search engines, new tabs and when this script fails.
(()=>{
for(const y of document.querySelectorAll('.yr'))y.textContent=new Date().getFullYear();
const LINK='a[href="/legal-notice"],a[href="/privacy-policy"]',CLOSE={de:'Schließen',ru:'Закрыть'}[document.documentElement.lang]||'Close',pages={};
const load=u=>pages[u]??=fetch(u).then(r=>r.ok?r.text():Promise.reject()).then(t=>new DOMParser().parseFromString(t,'text/html').querySelector('main')).catch(e=>{delete pages[u];throw e});
let d;
function build(){
 const css=document.createElement('link');css.rel='stylesheet';css.href='/pane.css';
 const ready=new Promise(r=>{css.onload=css.onerror=r});document.head.append(css);
 d=document.createElement('dialog');d.className='pane';d.setAttribute('aria-labelledby','pane-h');
 d.innerHTML='<div class="in"><div class="cap"><h2 id="pane-h" lang="en"></h2><button type="button" class="glass"><span></span></button></div><div class="doc" lang="en" tabindex="0" role="region" aria-labelledby="pane-h"></div></div>';
 const b=d.querySelector('button');b.firstChild.textContent=CLOSE;b.onclick=()=>d.close();
 d.onclick=e=>{if(e.target===d||e.target.closest('[data-consent]'))d.close()}; // beside the pane, or to the cookie choice behind it
 d.onclose=()=>document.documentElement.style.removeProperty('overflow');
 document.body.append(d);return ready}
let ready;
async function open(u){
 try{ready??=build();const[m]=await Promise.all([load(u),ready]),c=m.cloneNode(true),h=c.querySelector('h1'),doc=d.querySelector('.doc');
  d.querySelector('h2').textContent=h.textContent;h.remove();doc.replaceChildren(...c.childNodes);
  if(!d.open){document.documentElement.style.overflow='hidden';d.showModal()}doc.scrollTop=0;doc.focus({preventScroll:true})}
 catch{location.href=u}}
document.addEventListener('click',e=>{const a=e.target.closest(LINK);if(!a||e.button||e.metaKey||e.ctrlKey||e.shiftKey||e.altKey)return;e.preventDefault();open(a.getAttribute('href'))});
})();
