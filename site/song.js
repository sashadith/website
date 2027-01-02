// Song pages: the clip at the top moves, the button on the cover plays 30 seconds of the song.
const clip=document.querySelector('.clip video');
if(clip&&!matchMedia('(prefers-reduced-motion:reduce)').matches){const go=()=>clip.play().catch(()=>{});
  new IntersectionObserver(([e])=>e.isIntersecting?go():clip.pause()).observe(clip);addEventListener('pointerdown',go,{once:true})}
const b=document.getElementById('pv'),bar=document.querySelector('.bar'),a=new Audio();a.preload='none';a.src=b.dataset.p;a.volume=+b.dataset.g;
const say=b.ariaLabel??b.getAttribute('aria-label');
const show=on=>{b.classList.toggle('on',on);b.setAttribute('aria-label',on?b.dataset.stop:say)};
b.onclick=()=>{if(a.paused)a.play().catch(()=>show(false));else a.pause()};
a.onplay=()=>show(true);a.onpause=()=>show(false);a.onended=()=>{show(false);bar.style.transform=''};
a.ontimeupdate=()=>{if(a.duration)bar.style.transform=`scaleX(${a.currentTime/a.duration})`};
document.addEventListener('visibilitychange',()=>{if(document.hidden)a.pause()});
