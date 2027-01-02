// The record follows the row you point at. On touch screens it is the row in the middle of the screen.
const nav=document.querySelector('.tales'),rows=[...nav.querySelectorAll('a')],lp=nav.querySelector('.lp'),faces=[...lp.querySelectorAll('.face')];
const calm=matchMedia('(prefers-reduced-motion:reduce)').matches,beam=document.createElement('div');
beam.className='beam';beam.append(...faces.map(f=>f.querySelector('.v').cloneNode()));nav.append(beam);const lights=[...beam.children];
let now=-1;
function put(i){if(i===now)return;const d=i>now?1:-1,first=now<0;now=i;
  for(const set of[rows,faces,lights])set.forEach((e,n)=>e.classList.toggle('on',n===i));
  if(!first&&!calm)lp.animate({rotate:[`${-75*d}deg`,'0deg']},{duration:1000,easing:'cubic-bezier(.16,1,.3,1)'})}
put(0);
rows.forEach((a,i)=>{a.addEventListener('pointerenter',e=>{if(e.pointerType==='mouse')put(i)});a.addEventListener('focus',()=>put(i))});
if(matchMedia('(hover:none)').matches){const io=new IntersectionObserver(l=>{for(const e of l)if(e.isIntersecting)put(rows.indexOf(e.target))},{rootMargin:'-56% 0px -43% 0px'});rows.forEach(a=>io.observe(a))}
new IntersectionObserver(([e])=>nav.classList.toggle('play',e.isIntersecting)).observe(lp);
