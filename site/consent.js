// Google Analytics loads only after a click on "Accept". The choice stays in this browser and can be changed any time.
(()=>{
const ID='G-2XCZ4C7BCY',KEY='sd-consent',root=document.documentElement;
const T={en:['May we count your visit with Google Analytics? It uses cookies.','Accept','Decline','Privacy policy'],
de:['Dürfen wir deinen Besuch mit Google Analytics zählen? Dabei werden Cookies gesetzt.','Zustimmen','Ablehnen','Privacy policy'],
ru:['Можно учесть ваш визит в Google Analytics? При этом используются cookie.','Разрешить','Отклонить','Privacy policy']}[root.lang]||[];
const read=()=>{try{return localStorage.getItem(KEY)}catch{return null}},save=v=>{try{localStorage.setItem(KEY,v)}catch{}};
let loaded=false,box;
function start(){
 window['ga-disable-'+ID]=false;if(loaded)return;loaded=true;
 window.dataLayer=window.dataLayer||[];window.gtag=function(){dataLayer.push(arguments)};
 gtag('consent','default',{ad_storage:'denied',ad_user_data:'denied',ad_personalization:'denied',analytics_storage:'granted'});
 gtag('js',new Date());gtag('config',ID,{allow_google_signals:false,allow_ad_personalization_signals:false});
 const s=document.createElement('script');s.async=true;s.src='https://www.googletagmanager.com/gtag/js?id='+ID;document.head.append(s)}
function stop(){
 window['ga-disable-'+ID]=true;
 for(const c of document.cookie.split('; ')){const n=c.split('=')[0];if(n.startsWith('_ga'))for(const d of ['','; domain='+location.hostname,'; domain=.'+location.hostname])document.cookie=n+'=; path=/; max-age=0'+d}}
function choose(v){save(v);v==='yes'?start():stop();box.remove();box=null}
function ask(focus){
 if(box)return;
 box=document.createElement('section');box.className='consent';box.setAttribute('aria-label','Cookies');
 box.innerHTML='<p></p><div><button type="button" class="glass"><span></span></button><button type="button" class="glass"><span></span></button></div>';
 const p=box.firstChild,[y,n]=box.querySelectorAll('button'),a=document.createElement('a');
 a.href='/privacy-policy';a.textContent=T[3];p.append(T[0]+' ',a);y.firstChild.textContent=T[1];n.firstChild.textContent=T[2];
 y.onclick=()=>choose('yes');n.onclick=()=>choose('no');document.body.append(box);if(focus)y.focus()}
const css=document.createElement('style');css.textContent=`.consent{box-sizing:border-box;position:fixed;z-index:20;right:104px;bottom:22px;width:min(390px,calc(100vw - 20px));padding:16px 18px 18px;border-radius:6px;background:#151112;color:#f6f2f1;box-shadow:inset 0 1px #ffffff2e,0 14px 44px #000c;font:400 15px/1.45 "Golos Text",Arial,sans-serif}
.consent p{margin:0 0 12px}.consent a{color:inherit;white-space:nowrap}.consent div{display:grid;grid-template-columns:1fr 1fr;gap:10px}
.consent button{min-height:44px;margin:0 5px;padding:0 10px;font-size:26px}.consent button::before{-webkit-backdrop-filter:none;backdrop-filter:none}.consent :focus-visible{outline:3px solid #ff5a2b;outline-offset:3px}
@media(max-width:760px){.consent{right:10px;bottom:calc(84px + env(safe-area-inset-bottom));padding:12px 14px 14px;font-size:14px}}`;
document.head.append(css);
// The legal pages have no glass buttons of their own
if(!document.querySelector('link[href$="buttons.css"]')){const l=document.createElement('link');l.rel='stylesheet';l.href='/buttons.css';document.head.append(l)}
document.addEventListener('click',e=>{if(e.target.closest('[data-consent]'))ask(true)});
const c=read(),hero=document.querySelector('.hero');
// On phones the box would cover CUE and PLAY, so there it waits until the hero is scrolled away
if(c==='yes')start();else if(c!=='no'){
 if(hero&&innerWidth<=1100){const o=new IntersectionObserver(([e])=>{if(!e.isIntersecting){o.disconnect();if(!read())ask()}});o.observe(hero)}
 else ask()}
})();
