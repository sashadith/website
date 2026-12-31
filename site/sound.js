// Transport (PLAY / CUE as on a CDJ), spectrum for the stage and the footer meters, confetti
const $=i=>document.getElementById(i),au=$('au'),root=document.documentElement,calm=matchMedia('(prefers-reduced-motion:reduce)').matches;
export const sound={on:false,bins:null,read(){if(an)an.getByteFrequencyData(sound.bins)}};
let ac,an;
function state(on){sound.on=on;root.classList.toggle('on',on);$('play').setAttribute('aria-pressed',on);for(const b of['play','mini'])$(b).setAttribute('aria-label',on?'Pause music':'Play music');if(on)requestAnimationFrame(meters);else chans.forEach((c,i)=>c.style.setProperty('--v',rest[i]))}
async function play(){
  try{if(!ac){ac=new AudioContext();an=ac.createAnalyser();an.fftSize=512;an.smoothingTimeConstant=.5;sound.bins=new Uint8Array(an.frequencyBinCount);ac.createMediaElementSource(au).connect(an);an.connect(ac.destination)}
    await ac.resume();await au.play();$('msg').textContent='';state(true);return true}
  catch{$('msg').textContent='Sound is not available here.';return false}
}
const pause=()=>{au.pause();state(false)};
$('play').onclick=async()=>{if(sound.on)pause();else if(await play())burst()};
$('mini').onclick=()=>sound.on?pause():play();
// keep the buttons right when the music is stopped with a media key
au.onpause=()=>{if(sound.on)state(false)};au.onplay=()=>{if(ac&&!sound.on)state(true)};
$('cue').onclick=()=>{pause();au.currentTime=0};

const chans=[...document.querySelectorAll('.mix a')],rest=[.34,.5,.42,.38,.27,.3,.46,.24],band=[[1,3],[3,6],[6,11],[11,19],[19,31],[31,50],[50,80],[80,120]];
chans.forEach((c,i)=>c.style.setProperty('--v',rest[i]));
let foot=false;new IntersectionObserver(([e])=>{foot=e.isIntersecting;if(foot&&sound.on)requestAnimationFrame(meters)}).observe(document.querySelector('.mix'));
function meters(){if(!sound.on||!foot)return;sound.read();chans.forEach((c,i)=>{const[a,b]=band[i];let q=0;for(let k=a;k<b;k++)q+=sound.bins[k];c.style.setProperty('--v',Math.min(1,.06+(q/(b-a)/255)**1.5*1.25).toFixed(3))});requestAnimationFrame(meters)}

// Confetti cannons in the bottom corners
const cv=$('conf'),g=cv.getContext('2d'),COL=['#ffd76a','#f2b632','#ffe49a','#d6951f','#ffc94a','#b97a14'];let bits=[],going=false,last;
// every piece gets its own peak somewhere on the screen, so the cloud fills it instead of hugging the corners
function shoot(n){const w=cv.clientWidth,h=cv.clientHeight;for(let i=0;i<n;i++){const l=i%2,up=h*(.25+Math.random()*.8),to=w*(.02+Math.random()*.83);bits.push({x:l?w+8:-8,y:h+8,vx:(l?-1:1)*to*1.75,vy:-Math.sqrt(1640*up)*1.6,s:6+Math.random()*9,r:Math.random()*6,vr:(Math.random()-.5)*14,f:Math.random()*6,c:COL[Math.random()*COL.length|0],t:0,d:3.4+Math.random()*2.4})}}
function burst(){if(calm)return;const d=Math.min(devicePixelRatio,2);cv.width=cv.clientWidth*d;cv.height=cv.clientHeight*d;g.setTransform(d,0,0,d,0,0);const n=innerWidth<760?110:240;shoot(n);setTimeout(()=>shoot(n*.6|0),260);setTimeout(()=>shoot(n*.6|0),620);if(!going){going=true;last=performance.now();requestAnimationFrame(fly)}}
function fly(now){const dt=Math.min(.04,(now-last)/1000);last=now;g.clearRect(0,0,cv.width,cv.height);
  bits=bits.filter(b=>{b.t+=dt;b.vx*=1-1.5*dt;b.vy+=(b.vy<0?820:230)*dt;b.vy*=1-1.1*dt;b.x+=(b.vx+Math.sin(b.t*4+b.f)*46)*dt;b.y+=b.vy*dt;b.r+=b.vr*dt;
    g.save();g.translate(b.x,b.y);g.rotate(b.r);g.scale(1,Math.cos(b.t*8+b.f));g.globalAlpha=Math.min(1,(b.d-b.t)*2.5);g.fillStyle=Math.cos(b.t*8+b.f)>.86?'#fff8dc':b.c;g.fillRect(-b.s/2,-b.s*.3,b.s,b.s*.6);g.restore();return b.t<b.d&&b.y<cv.clientHeight+40});
  if(bits.length)requestAnimationFrame(fly);else going=false}
