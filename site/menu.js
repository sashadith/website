// Full-screen menu: a dialog, the clip behind it follows the word you point at
const hd=document.querySelector('header'),d=hd.querySelector('dialog'),as=[...d.querySelectorAll('nav a')],bg=[...d.querySelectorAll('.bg>*')],calm=matchMedia('(prefers-reduced-motion:reduce)').matches;let cur=-1;
const show=i=>{as.forEach((a,n)=>a.classList.toggle('s',n===i));bg.forEach((b,n)=>{b.classList.toggle('s',n===i);if(b.play)n===i&&!calm&&d.open?b.play().catch(()=>{}):b.pause()})};
hd.querySelector('.mb').onclick=()=>{d.showModal();const i=Math.max(0,cur);as[i].focus({focusVisible:false});show(i)};
d.querySelector('.x').onclick=()=>d.close();d.onclose=()=>show(-1);
as.forEach((a,i)=>{a.onpointerenter=a.onfocus=()=>show(i);a.onclick=()=>d.close()});
const io=new IntersectionObserver(es=>es.forEach(e=>{const i=as.findIndex(a=>a.hash==='#'+e.target.id);if(e.isIntersecting)cur=i;else if(cur===i)cur=-1}),{rootMargin:'-50% 0px -49%'});as.forEach(a=>io.observe(document.querySelector(a.hash)));
// Over the red booking area the red lines of the menu button turn white
new IntersectionObserver(([e])=>document.querySelector('header').classList.toggle('red',e.isIntersecting),{rootMargin:'-8% 0px -91%'}).observe(document.getElementById('booking'));
