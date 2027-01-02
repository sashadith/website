import * as T from 'three';
import {EffectComposer} from 'three/addons/postprocessing/EffectComposer.js';
import {RenderPass} from 'three/addons/postprocessing/RenderPass.js';
import {UnrealBloomPass} from 'three/addons/postprocessing/UnrealBloomPass.js';
import {OutputPass} from 'three/addons/postprocessing/OutputPass.js';
import {sound} from './sound.js';

const hero=document.querySelector('.hero'),cv=document.querySelector('#stage'),phone=innerWidth<760;
const calm=matchMedia('(prefers-reduced-motion:reduce)').matches;
const R=new T.WebGLRenderer({canvas:cv,antialias:!phone,powerPreference:'high-performance'});
R.setPixelRatio(Math.min(devicePixelRatio,phone?1.5:1.75));
const S=new T.Scene();S.background=new T.Color('#050406');S.fog=new T.FogExp2('#050406',.035);
const cam=new T.PerspectiveCamera(42,1,.1,90);
const FLOOR=phone?-2.12:-2.72; // on phones right below the main screen, so its reflection starts there

// Screens: a landscape main screen with portrait LED towers curving around it
// iPhones only keep a clip running that is part of the page, so the clips sit in the hero in a barely visible corner
const vids={},reel=document.createElement('div');reel.setAttribute('aria-hidden','true');reel.style.cssText='position:absolute;left:0;bottom:0;width:4px;height:4px;overflow:hidden;opacity:.01;pointer-events:none';cv.after(reel);
// The seven clips load at the same time, so they are kept small (about 4 MB in all): larger ones stood still on slow lines
function video(n){
  if(vids[n])return vids[n];
  const v=document.createElement('video');for(const a of['muted','playsinline','disableremoteplayback'])v.setAttribute(a,'');v.tabIndex=-1;v.style.cssText='position:absolute;inset:0;width:4px;height:4px';Object.assign(v,{src:`media/hero-${n}.mp4`,poster:`media/${n}.jpg`,muted:true,loop:true,playsInline:true,preload:'auto'});
  reel.append(v);
  const still=new T.TextureLoader().load(`media/${n}.jpg`);still.colorSpace=T.SRGBColorSpace;
  const o=vids[n]={v,tex:still,n};
  if(!calm){v.addEventListener('playing',()=>{const t=new T.VideoTexture(v);t.colorSpace=T.SRGBColorSpace;o.tex=t;o.vid=1},{once:true});play(o)}
  return o;
}
// Low Power Mode lets no clip start before a touch. Until then the screens run from contact sheets of the same clips, 12 pictures a second
const SHEET={main:[8,9,72],t1:[9,5,45],t2:[9,5,45],t3:[9,5,45],t4:[9,5,45],t5:[9,5,45],t6:[9,5,45]};
function play(o){
  if(o.at!=null&&!o.vid)o.v.currentTime=o.at; // the clip takes over where the sheet is
  o.v.play().catch(e=>{
    if(e.name==='AbortError')return void setTimeout(clips,500); // interrupted while loading, not refused
    if(e.name!=='NotAllowedError'||o.vid||o.load||!SHEET[o.n])return;o.load=1;
    new T.TextureLoader().load(`media/${o.n}-reel.webp`,t=>{if(o.vid)return;t.colorSpace=T.SRGBColorSpace;t.generateMipmaps=false;t.minFilter=T.LinearFilter;o.tex=t;o.sheet=SHEET[o.n];o.from=performance.now()})})
}
const WHOLE=new T.Vector4(0,0,1,1),cell=new T.Vector4();
function part(o,now){
  if(o.vid||!o.sheet)return WHOLE;
  const[c,r,n]=o.sheet,k=Math.floor((now-o.from)/1000*12)%n;o.at=Math.max(0,k)/12;const i=Math.max(0,k);
  return cell.set((i%c)/c,1-(Math.floor(i/c)+1)/r,1/c,1/r);
}
// On phones the main screen is 4:3: it shows the middle three quarters of the clip
const crop=c=>phone?c.set(c.x+c.z*.125,c.y,c.z*.75,c.w):c;
const vs=`uniform float bend,lift;varying vec2 u;varying float d;void main(){u=uv;vec3 p=position;p.z+=p.x*p.x*bend;vec4 m=modelViewMatrix*vec4(p,1.);d=-m.z;gl_Position=projectionMatrix*m;}`;
const fs=`uniform sampler2D map;uniform float amp,time,mirror,fill,vid;uniform vec2 grid;uniform vec4 cell;varying vec2 u;varying float d;
void main(){
  vec2 q=u;
  if(mirror>.5){q.x+=sin(u.y*70.+time*1.6)*.006+sin(u.y*23.-time)*.008;}
  vec3 c=texture2D(map,cell.xy+clamp(q,.004,.996)*cell.zw).rgb;
  if(vid>.5)c=mix(c/12.92,pow((c+.055)/1.055,vec3(2.4)),step(.04045,c)); // browsers hand video over undecoded
  // LED dots, fading with distance. While the screen grows to fill the view they give way to dots half the size, so the grid stays fine
  float dot_=1.-mix(smoothstep(.2,.52,length(fract(u*grid)-.5)),smoothstep(.2,.52,length(fract(u*grid*2.)-.5)),fill);
  float near=smoothstep(.16,.5,1./(fwidth(u.x*grid.x)*(4.+4.*fill)+.001));
  c*=mix(1.,.35+1.05*dot_,near*.75);
  vec2 e=min(u,1.-u);float edge=smoothstep(0.,.012,min(e.x,e.y));
  c*=1.05+min(amp,1.)*.4;c=c/(1.+max(max(c.r,max(c.g,c.b))-.8,0.)*.6);
  if(mirror>.5)c*=.8*pow(max(1.-u.y,0.),1.8)*edge;
  c*=exp(-d*d*.0009);
  gl_FragColor=vec4(c*edge,1.);
}`;
const plan=phone
 ?[['main',0,0,5.76,4.32,0],['t1',-2.75,-1,2.5,4.45,.5],['t2',2.75,-1,2.5,4.45,-.5],['t3',-4.7,3.2,2.3,4.1,.8],['t6',4.7,3.2,2.3,4.1,-.8]]
 :[['main',0,0,8.6,4.84,0],['t1',-6.15,1.15,2.9,5.15,.42],['t2',6.15,1.15,2.9,5.15,-.42],['t3',-8.9,3,2.9,5.15,.72],['t6',8.9,3,2.9,5.15,-.72],['t5',-10.9,5.7,2.9,5.15,1.02],['t4',10.9,5.7,2.9,5.15,-1.02]];
const screens=plan.map(([n,x,z,w,h,ry],i)=>{
  const g=new T.PlaneGeometry(w,h,24,1),o=video(n);
  const mk=mirror=>new T.ShaderMaterial({vertexShader:vs,fragmentShader:fs,transparent:!!mirror,blending:mirror?T.AdditiveBlending:T.NormalBlending,depthWrite:!mirror,
    uniforms:{map:{value:o.tex},amp:{value:0},time:{value:0},mirror:{value:mirror},fill:{value:0},vid:{value:0},cell:{value:new T.Vector4(0,0,1,1)},lift:{value:0},bend:{value:i?.02:.012},grid:{value:new T.Vector2(w*26,h*26)}}});
  const a=new T.Mesh(g,mk(0)),b=new T.Mesh(g,mk(1));
  a.position.set(x,i?.35:.1,z);a.rotation.y=b.rotation.y=ry;b.scale.y=-1;b.material.side=T.DoubleSide;
  S.add(a,b);return{a,b,o,h,y:a.position.y,z,e:0};
});

// Moving light beams
const beamM=new T.ShaderMaterial({transparent:true,depthWrite:false,blending:T.AdditiveBlending,side:T.DoubleSide,
  uniforms:{amp:{value:0}},vertexShader:`varying vec2 u;varying vec3 c;void main(){u=uv;c=instanceColor;gl_Position=projectionMatrix*modelViewMatrix*instanceMatrix*vec4(position,1.);}`,
  fragmentShader:`uniform float amp;varying vec2 u;varying vec3 c;void main(){float x=abs(u.x-.5)*2.;float a=pow(max(1.-x,0.),1.7)*pow(max(u.y,0.),1.7)*(.42+amp*.9);gl_FragColor=vec4(c*a,a);}`});
const NB=phone?8:14,bg=new T.PlaneGeometry(1,17,2,14);bg.translate(0,-8.5,0);
{const p=bg.attributes.position;for(let i=0;i<p.count;i++)p.setX(i,p.getX(i)*(.55-p.getY(i)*.2))}
const beams=new T.InstancedMesh(bg,beamM,NB),D=new T.Object3D();
for(let i=0;i<NB;i++)beams.setColorAt(i,new T.Color(i%2?'#ff1f3a':'#1a5cff'));
beams.frustumCulled=false;S.add(beams);

// Sparks in the air
const NP=phone?500:1300,pos=new Float32Array(NP*3),seed=new Float32Array(NP);
for(let i=0;i<NP;i++){pos[i*3]=(Math.random()-.5)*30;pos[i*3+1]=Math.random()*10;pos[i*3+2]=Math.random()*16-3;seed[i]=Math.random()}
const pg=new T.BufferGeometry();pg.setAttribute('position',new T.BufferAttribute(pos,3));pg.setAttribute('seed',new T.BufferAttribute(seed,1));
const pm=new T.ShaderMaterial({transparent:true,depthWrite:false,blending:T.AdditiveBlending,uniforms:{time:{value:0},amp:{value:0},dpr:{value:R.getPixelRatio()}},
  vertexShader:`uniform float time,amp,dpr;attribute float seed;varying float k;void main(){vec3 p=position;p.y=mod(p.y-time*(.25+seed*.5),10.)-3.1;p.x+=sin(time*.6+seed*40.)*.5;vec4 m=modelViewMatrix*vec4(p,1.);k=(.35+.65*sin(time*(2.+seed*5.)+seed*60.))*(.7+amp);gl_PointSize=dpr*(8.+seed*22.)/max(1.,-m.z);gl_Position=projectionMatrix*m;}`,
  fragmentShader:`varying float k;void main(){float d=length(gl_PointCoord-.5);float a=(1.-smoothstep(0.,.5,d))*max(k,0.);gl_FragColor=vec4(vec3(1.,.72,.42)*a*1.3,a);}`});
const pts=new T.Points(pg,pm);pts.frustumCulled=false;S.add(pts);

const comp=new EffectComposer(R);comp.addPass(new RenderPass(S,cam));
const bloom=new UnrealBloomPass(new T.Vector2(256,256),.55,.7,.62);
// One broken pixel would be blurred into a big black box, so only sane values reach the glow
bloom.materialHighPassFilter.fragmentShader=bloom.materialHighPassFilter.fragmentShader.replace('texture2D( tDiffuse, vUv )','min(max(texture2D( tDiffuse, vUv ),vec4(0.)),vec4(64.))');
comp.addPass(bloom);comp.addPass(new OutputPass());

// The logo stands above the main screen and the PLAY and CUE keys below it: far and off put the screen exactly between them
let W=0,H=0,far=16,off=0,lift=0,px=0;const LOOK=phone?-1:-.45,HALF=Math.tan(cam.fov*Math.PI/360),logo=document.querySelector('.front h1'),keys=document.querySelector('.cdj');
function fitScreen(){const f=logo.parentElement.offsetTop,a=f+logo.offsetTop+logo.offsetHeight+10,b=f+keys.offsetTop-22,[,,,w,h]=plan[0];
  far=Math.max(h*H/(2*HALF*Math.max(120,b-a)),w*H/(2*HALF*W*(phone?.88:.7)));
  cam.clearViewOffset();cam.position.set(0,-.8,far);cam.lookAt(0,LOOK,0);cam.updateMatrixWorld();const at=y=>(1-new T.Vector3(0,y,0).project(cam).y)/2*H;off=(a+b)/2-at(.1);
  // On phones the main screen stands right above the keys; the beams keep their height and the towers hang 100 px higher than them
  if(phone){const o=b+3-at(.1-h/2);px=1/(at(0)-at(1));lift=Math.max(0,(o-off)*px);off=o}}
function size(){const w=cv.clientWidth,h=cv.clientHeight;if(w===W&&h===H)return;W=w;H=h;R.setSize(w,h,false);comp.setPixelRatio(R.getPixelRatio());comp.setSize(w,h);cam.aspect=w/h;cam.updateProjectionMatrix();fitScreen()}
let mx=0,my=0,cx=0,cy=0;addEventListener('pointermove',e=>{mx=e.clientX/innerWidth-.5;my=e.clientY/innerHeight-.5},{passive:true});

const bands=[[1,4],[4,8],[8,16],[16,30],[30,54],[54,90],[90,130]];
const ease=x=>x*x*(3-2*x),cl=x=>Math.min(1,Math.max(0,x));
let vis=true,slow=0,kick=0,t0=performance.now(),run=false;
const front=document.querySelector('.front'),single=document.querySelector('.single');
// The logo travels from its place in the hero (the h1 keeps that space free) into the top left corner and stays there; q 0 = hero, 1 = corner
const mark=document.querySelector('header .logo'),mb=document.querySelector('header .mb');
function dock(q,x=0,y=0,k=0){
  if(calm)q=q<.5?0:1;const w=logo.offsetWidth,h=logo.offsetHeight,r=mb.getBoundingClientRect(),n=innerWidth<=760?92:136,z=n/w,e=1-q,s=(1+(z-1)*q)*(1+k*.05*e);
  const ax=front.offsetLeft+logo.offsetLeft+x-w*k*.025,ay=front.offsetTop+logo.offsetTop+y-h*k*.025,bx=innerWidth-r.right,by=Math.max(8,r.top+r.height/2-h*z*.45)+(n>92?20:0);
  mark.style.width=w+'px';mark.style.height=h+'px';mark.style.transform=`translate(${ax*e+bx*q}px,${ay*e+by*q}px) scale(${s})`;
  mark.style.setProperty('--k',(k*e).toFixed(3));mark.style.setProperty('--cut',105-Math.max(0,q-.5)*46+'%');mark.classList.toggle('dock',q>.98);mark.inert=q<.98}
addEventListener('resize',()=>{if(!vis)dock(1)});
function frame(now){
  run=false;if(!vis)return;size();
  const dt=Math.min(.05,(now-t0)/1000);t0=now;const t=now/1000;
  const p=cl(-hero.getBoundingClientRect().top/(hero.offsetHeight-innerHeight));
  const on=sound.on,bins=sound.bins;if(on)sound.read();
  let lead=0;
  screens.forEach((s,i)=>{
    let v=.16+.1*Math.sin(t*1.3+i*1.9);
    if(on){const[a,b]=bands[i];let q=0;for(let k=a;k<b;k++)q+=bins[k];v=Math.pow(q/(b-a)/255,2.4)*1.15}
    s.e+=(v-s.e)*(v>s.e?.5:.1);if(!i)lead=s.e;
    const f=i?0:ease(cl((p-.35)/.3));
    s.a.position.y=s.y+(i?(s.e-.25)*1.5+lift+(phone?100*px*(far-s.z)/far:0):0);s.a.position.z=s.z+(i?s.e*.6:0);
    s.b.position.set(s.a.position.x,2*FLOOR-s.a.position.y,s.a.position.z);
    const o=s.o;if(o.vid&&o.v.currentTime!==o.t){o.t=o.v.currentTime;o.tex.needsUpdate=true} // Safari does not report new frames of a hidden clip
    const pt=part(o,now);for(const m of[s.a.material.uniforms,s.b.material.uniforms]){m.map.value=s.o.tex;m.vid.value=s.o.vid?1:0;m.cell.value.copy(pt);if(!i)crop(m.cell.value);m.amp.value=s.e*(1-f*.6);m.time.value=t;m.fill.value=f}
  });
  kick+=(lead-kick)*.35;slow+=(lead-slow)*.03;const hit=cl((kick-slow)*3);
  beamM.uniforms.amp.value=on?kick*.8:.12;pm.uniforms.time.value=t;pm.uniforms.amp.value=hit*2;
  for(let i=0;i<NB;i++){const x=(i/(NB-1)-.5)*24;D.position.set(x,phone?10+lift:8.2,-2.5-Math.abs(x)*.05);D.rotation.set(-.12+.18*Math.sin(t*.5+i),0,.55*Math.sin(t*.42+i*1.3)+x*.012);D.updateMatrix();beams.setMatrixAt(i,D.matrix)}
  beams.instanceMatrix.needsUpdate=true;
  // Camera: drift, then fly into the main screen while scrolling
  cx+=(mx-cx)*.05;cy+=(my-cy)*.05;
  const main=plan[0],fit=Math.min(main[4]/2/HALF,main[3]/2/(HALF*cam.aspect))*.93,k=ease(cl(p/.62));
  const intro=calm?0:Math.exp(-(now-born)/700)*6;
  cam.position.set(cx*3*(1-k)+Math.sin(t*.17)*.5*(1-k),(.1+(-.9+Math.sin(t*.23)*.15-cy*1.2)*(1-k)),far+(fit-far)*k+intro-hit*.16*(1-k));
  cam.lookAt(0,.1+(LOOK-.1)*(1-k),0);cam.setViewOffset(W,H,0,-off*(1-k),W,H);cam.rotation.z+=Math.sin(t*.2)*.008*(1-k);
  bloom.strength=.34+hit*.28-k*.25;
  dock(ease(cl(p/.3)),cx*-26,cy*-16,hit);front.style.opacity=cl(1-p*5);front.style.transform=`translate3d(${cx*-26}px,${cy*-16-p*160}px,0)`;front.inert=p>.2;
  const q=ease(cl((p-.62)/.2));single.style.opacity=q;single.style.transform=`translate3d(0,${(1-q)*80}px,0)`;single.inert=q<.5;
  hero.style.setProperty('--shade',q);
  comp.render();ask();
}
const ask=()=>{if(!run&&vis){run=true;requestAnimationFrame(frame)}};
const born=performance.now();
// Low Power Mode refuses to start clips by itself: try again with every touch and when the page comes back
const clips=()=>{if(vis&&!calm&&!document.hidden)Object.values(vids).forEach(o=>o.v.paused&&play(o))};
for(const e of['touchend','click','keydown','pageshow'])addEventListener(e,clips,{passive:true});document.addEventListener('visibilitychange',clips);
new IntersectionObserver(([e])=>{vis=e.isIntersecting;if(!vis)dock(1);Object.values(vids).forEach(o=>vis&&!calm?play(o):o.v.pause());ask()}).observe(hero);
ask();document.documentElement.classList.add('live');
