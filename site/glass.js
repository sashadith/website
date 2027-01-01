// The light on the glass buttons follows the pointer.
if(matchMedia('(hover:hover)').matches)document.addEventListener('pointermove',e=>{const b=e.target.closest?.('.key,.go,.glass');if(!b)return;
 const r=b.getBoundingClientRect();b.style.setProperty('--x',e.clientX-r.left+'px');b.style.setProperty('--y',e.clientY-r.top+'px')},{passive:true});
