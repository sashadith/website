// Previews of the singles (30 s, nearly all streamed from Apple) and the vinyl spin. Both stay silent while the song from the hero is playing.
import {sound} from './sound.js';
const root=document.documentElement,lcd=document.getElementById('lcd'),BASE='https://audio-ssl.itunes.apple.com/itunes-assets/',el=new Audio();el.crossOrigin='anonymous';el.preload='none';
const files=['spin-fwd','spin-back'];let raw,ready,buf=[],ac,vol,spun,run=0,now=null;
const fetchSpins=()=>raw??=files.map(f=>fetch(`media/${f}.mp3`).then(r=>r.arrayBuffer()).catch(()=>null));
function boot(){
  if(!ac){ac=new AudioContext();vol=ac.createGain();vol.gain.value=0;ac.createMediaElementSource(el).connect(vol).connect(ac.destination);
    ready=Promise.all(fetchSpins().map((p,i)=>p.then(b=>b&&ac.decodeAudioData(b)).then(b=>{buf[i]=b}).catch(()=>{})))}
  if(navigator.audioSession)navigator.audioSession.type='playback';
  ac.resume()}
const state=on=>{root.classList.toggle('pre',on);lcd.setAttribute('aria-label',on?'Stop preview':'Play preview');if(!sound.on)document.getElementById('mini').setAttribute('aria-label',on?'Stop preview':'Play music')};
const fade=(to,at,len)=>{const g=vol.gain,t=ac.currentTime;g.cancelScheduledValues(t);g.setValueAtTime(g.value,t);if(at)g.setValueAtTime(g.value,t+at);g.linearRampToValueAtTime(to,t+at+len)};
function spin(dir){spun?.stop();const b=buf[dir>0?0:1];if(!b)return 0;spun=new AudioBufferSourceNode(ac,{buffer:b});const g=new GainNode(ac,{gain:.45});spun.connect(g).connect(ac.destination);spun.start();return b.duration}
export function stop(){if(!ac||!now)return;now=null;const n=++run;fade(0,0,.25);state(false);setTimeout(()=>{if(n===run)el.pause()},280)}
// a: the cover link, dir: 1 or -1 with vinyl spin, 0 without, toggle: a second press on the same single stops it
export async function select(a,dir,toggle){
  if(sound.on)return;if(toggle&&now===a)return stop();
  boot();const n=++run;if(dir){if(buf.length)spin(dir);else ready.then(()=>{if(n===run&&!sound.on)spin(dir)})}const wait=dir?.5:0;vol.gain.cancelScheduledValues(0);vol.gain.value=0;
  const{p,g}=a.dataset;if(!p){now=null;el.pause();state(false);return}
  now=a;el.src=p.startsWith('media/')?p:BASE+p; // three singles are not at Apple and come from this server
  try{await el.play();if(n!==run)return;if(sound.on)return stop();state(true);fade(+g*.9,wait,.3)}
  catch{if(n===run){now=null;state(false)}}}
el.onended=()=>{now=null;state(false)};
addEventListener('prestop',stop);
document.addEventListener('visibilitychange',()=>{if(document.hidden)stop()});
new MutationObserver(()=>{if(root.classList.contains('on'))stop()}).observe(root,{attributes:true,attributeFilter:['class']});
new IntersectionObserver(([e])=>{if(e.isIntersecting)fetchSpins();else stop()}).observe(document.getElementById('music'));
