// On phones the round PLAY button stays at the bottom left. At the end of the red contact section it glides to the right and stays there.
const b=document.getElementById('mini'),head=b.parentNode,book=document.getElementById('booking'),mq=matchMedia('(max-width:760px)'),calm=matchMedia('(prefers-reduced-motion:reduce)').matches;
const spot=document.createElement('div');spot.id='spot';book.append(spot);
let io;
function put(home){
  if(b.parentNode===home)return;
  const a=b.getBoundingClientRect(),focus=document.activeElement===b;home.append(b);if(focus)b.focus({preventScroll:true});
  const z=b.getBoundingClientRect();if(calm||!a.width||!z.width)return;
  b.animate({transform:[`translate(${a.x-z.x}px,${a.y-z.y}px)`,'none']},{duration:650,easing:'cubic-bezier(.16,1,.3,1)'})}
function watch(){
  io?.disconnect();if(!mq.matches){put(head);return}
  // The spot counts as reached once it stands as high as the button
  io=new IntersectionObserver(([e])=>put(e.intersectionRatio>.95||e.boundingClientRect.top<0?book:head),{rootMargin:'0px 0px -20px 0px',threshold:[0,.96]});io.observe(spot)}
mq.addEventListener('change',watch);watch();
