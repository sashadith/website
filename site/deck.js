// Waveform on the CDJ display. Every track gets its own pattern, drawn from its number. It runs with the music and spins when the track changes.
const cv=document.getElementById('wave'),g=cv.getContext('2d'),root=document.documentElement,calm=matchMedia('(prefers-reduced-motion:reduce)').matches;
const LEN=1536,BEAT=16;let W=0,H=0,D=1,pos=0,push=0,vis=false,run=false,last=0,wave=make(4);
function make(n){let s=n*7919+17;const R=()=>(s=(s*16807)%2147483647)/2147483647,out=[];let part=1;
  for(let i=0;i<LEN;i++){if(i%128===0)part=[.35,.7,1,1,.85][R()*5|0];const b=i%BEAT,kick=part>.4?Math.exp(-b/3.2):0,off=Math.exp(-Math.abs(b-8)/2.4);
    out.push([.12+kick*.86*part,.1+(off*.45+R()*.3)*part,.04+(b%4===2?.24:.05)*(.5+R())*part])}return out}
function draw(){g.setTransform(D,0,0,D,0,0);g.clearRect(0,0,W,H);const step=3,n=Math.ceil(W/step),m=H/2,a=Math.floor(pos),f=pos-a,h=H*.46;
  for(const[k,c]of[[0,'#3a2cff'],[1,'#9a3dff'],[2,'#dccbff']]){g.fillStyle=c;for(let x=-1;x<=n;x++){const v=wave[((a+x-(n>>1))%LEN+LEN)%LEN][k]*h;g.fillRect((x-f)*step,m-v,step-1,v*2)}}
  g.fillStyle='#ffffff73';for(let x=-1;x<=n;x++)if((((a+x-(n>>1))%BEAT)+BEAT)%BEAT===0){g.fillRect((x-f)*step,0,2,6);g.fillRect((x-f)*step,H-6,2,6)}
  g.fillStyle='#fff';g.fillRect((n>>1)*step-1,0,3,H)}
function tick(t){const dt=Math.min(.05,(t-last)/1000);last=t;const on=root.classList.contains('on');pos+=(push+(on?BEAT*2.1:0))*dt;push*=Math.exp(-4*dt);if(Math.abs(push)<3)push=0;draw();
  if(vis&&!calm&&(on||push))requestAnimationFrame(tick);else run=false}
const go=()=>{if(run||!vis)return;if(calm)return draw();run=true;last=performance.now();requestAnimationFrame(tick)};
addEventListener('track',e=>{wave=make(e.detail.i);push=Math.sign(e.detail.d||1)*900;calm?draw():go()});
new ResizeObserver(()=>{W=cv.clientWidth;H=cv.clientHeight;D=Math.min(devicePixelRatio,2);cv.width=W*D;cv.height=H*D;draw()}).observe(cv);
new IntersectionObserver(([e])=>{vis=e.isIntersecting;go()}).observe(cv);
new MutationObserver(go).observe(root,{attributes:true,attributeFilter:['class']});
