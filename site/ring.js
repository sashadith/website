// All singles: an endless carousel. pos is a running position (any whole number, also below zero, is a cover); a spring pulls it to goal.
import {select} from './preview.js';
const $=i=>document.getElementById(i),ring=$('ring'),cov=[...ring.children],N=cov.length,calm=matchMedia('(prefers-reduced-motion:reduce)').matches;
const mod=n=>((n%N)+N)%N,wall=()=>ring.classList.contains('wall');
// Distance from the middle -> place (in cover widths), turn, size. The steps shrink outwards, so the gaps between the covers stay even.
const X=[0,.97,1.67,2.18,2.59,2.92,3.2],A=[0,38,52,60,64,66,67],S=[1,.9,.82,.75,.69,.64,.6],FAR=6;
// Smooth curve through the points (Catmull-Rom), so that no cover changes speed abruptly on its way
const at=(T,d,odd)=>{const i=Math.min(FAR-1,d|0),t=d-i,p=k=>k<0?(odd?-T[-k]:T[-k]):k>FAR?2*T[FAR]-T[FAR-1]:T[k],a=p(i-1),b=p(i),c=p(i+1),e=p(i+2);return b+.5*t*(c-a+t*(2*a-5*b+4*c-e+t*(3*(b-c)+e-a)))};
let pos=0,goal=0,vel=0,cur=-1,run=false,last=0,W=420;
function place(){
  cov.forEach((a,i)=>{let d=mod(i-pos);if(d>N/2)d-=N;const m=Math.abs(d),s=Math.sign(d);
    if(m>=FAR){a.style.visibility='hidden';return}
    a.style.visibility='';a.style.zIndex=50-Math.round(m*8);a.style.opacity=Math.min(1,FAR-m);
    a.style.transform=`translateX(${(s*at(X,m,true)*W).toFixed(2)}px) perspective(1100px) rotateY(${(-s*at(A,m,true)).toFixed(2)}deg) scale(${at(S,m).toFixed(4)})`});
  const i=mod(Math.round(pos));if(i!==cur){let d=i-cur;if(Math.abs(d)>N/2)d=-d;cov[cur]?.classList.remove('mid');cur=i;cov[i].classList.add('mid');dispatchEvent(new CustomEvent('track',{detail:{i,d}}))}}
const name=()=>{const t=cov[mod(Math.round(goal))].dataset.t;if($('ttl').textContent!==t)$('ttl').textContent=t};
function tick(now){let dt=Math.min(.05,(now-last)/1000);last=now;
  if(!held){const K=45,C=2*Math.sqrt(K);for(;dt>0;dt-=.008){const h=Math.min(dt,.008);vel+=((goal-pos)*K-vel*C)*h;pos+=vel*h}
    if(Math.abs(goal-pos)<.0008&&Math.abs(vel)<.004){pos=goal=mod(goal);vel=0;run=false}}
  place();if(run&&!wall())requestAnimationFrame(tick);else run=false}
const wake=()=>{if(wall())return;if(calm&&!held){pos=goal=mod(goal);place();name();return}if(!run){run=true;last=performance.now();requestAnimationFrame(tick)}};
const chosen=()=>cov[mod(Math.round(goal))];let sel=cov[0];
// A newly chosen single plays its preview; dir adds the vinyl spin (1 forward, -1 back)
const hear=dir=>{const a=chosen();if(a!==sel||dir){sel=a;select(a,dir)}};
const go=(d,quiet)=>{goal=Math.round(goal)+d;name();wake();if(!quiet)hear(Math.sign(d))};
$('prev').onclick=()=>go(-1);$('next').onclick=()=>go(1);
ring.onkeydown=e=>{const d={ArrowRight:1,ArrowLeft:-1}[e.key];if(d&&!wall()){e.preventDefault();go(d)}};
ring.addEventListener('focusin',e=>{const i=cov.indexOf(e.target);if(i<0||wall()||!e.target.matches(':focus-visible'))return;let d=mod(i-Math.round(goal));if(d>N/2)d-=N;if(d){go(d,true);sel=chosen()}});
// Drag and swipe: the cover stays under the finger, a flick carries on and settles on a cover
let held=null,moved=false;
ring.onpointerdown=e=>{if(wall()||e.button)return;moved=false;held={x:e.clientX,p:pos,id:e.pointerId,lx:e.clientX,lt:e.timeStamp,on:false,v:0}};
ring.onpointermove=e=>{if(!held||e.pointerId!==held.id)return;const dx=e.clientX-held.x;
  if(!held.on){if(Math.abs(dx)<6)return;held.on=moved=true;held.x=e.clientX;held.p=pos;vel=0;ring.setPointerCapture(e.pointerId);ring.classList.add('drag');wake();return}
  const dt=Math.max(1,e.timeStamp-held.lt);held.v=held.v*.6-(e.clientX-held.lx)/W/dt*1000*.4;held.lx=e.clientX;held.lt=e.timeStamp;pos=held.p-(e.clientX-held.x)/(W*.97)};
const drop=e=>{if(!held||e.pointerId!==held.id)return;const h=held;held=null;ring.classList.remove('drag');if(!h.on)return;
  vel=e.timeStamp-h.lt>90?0:Math.max(-14,Math.min(14,h.v));goal=Math.round(pos+vel*.28);name();wake();hear(0)};
ring.onpointerup=ring.onpointercancel=drop;
ring.addEventListener('click',e=>{if(moved){e.preventDefault();moved=false;return}
  // A cover at the side comes to the middle first, the one in the middle opens its BandLink
  const i=cov.indexOf(e.target.closest('a'));if(i<0||wall()||e.metaKey||e.ctrlKey||!e.detail)return;let d=mod(i-Math.round(goal));if(d>N/2)d-=N;if(d){e.preventDefault();go(d)}},true);ring.ondragstart=e=>e.preventDefault();
// Trackpad: sideways movement turns the row, up and down still scrolls the page
let rest;ring.addEventListener('wheel',e=>{if(wall()||Math.abs(e.deltaX)<=Math.abs(e.deltaY))return;e.preventDefault();goal+=e.deltaX*(e.deltaMode?16:1)/(W*.97);wake();clearTimeout(rest);rest=setTimeout(()=>{goal=Math.round(goal);name();wake();hear(0)},110)},{passive:false});
$('lcd').onclick=()=>{sel=chosen();select(sel,0,true)};
$('all').onclick=()=>{dispatchEvent(new Event('prestop'));const w=ring.classList.toggle('wall');ring.classList.toggle('flow',!w);$('all').setAttribute('aria-pressed',w);$('all').firstChild.textContent=w?'Show less':'Show all';
  if(w)cov.forEach(a=>a.removeAttribute('style'));else{place();$('music').scrollIntoView()}};
ring.classList.add('flow');new ResizeObserver(()=>{if(!wall()){W=cov[0].offsetWidth;place()}}).observe(ring);name();
