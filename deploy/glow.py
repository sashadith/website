"""Writes site/glow.js: the coloured light behind the singles carousel. Run again when a cover is added or changed."""
import base64, io, json, pathlib, re
from PIL import Image, ImageEnhance, ImageFilter
ROOT = pathlib.Path(__file__).resolve().parent.parent/'site'
html = (ROOT/'index.html').read_text()
def light(f):
    im = Image.open(ROOT/f).convert('RGB').resize((64, 64), Image.LANCZOS).filter(ImageFilter.GaussianBlur(6))
    im = ImageEnhance.Color(im).enhance(1.5); top = max(hi for _, hi in im.getextrema())
    im = im.point(lambda v: min(255, int(v * 215 / top))); b = io.BytesIO(); im.save(b, 'WEBP', quality=80)
    return base64.b64encode(b.getvalue()).decode()
G = [light(f) for f in re.findall(r'src="(media/r_[^"]+)"', html[html.index('id="ring"'):])]
(ROOT/'glow.js').write_text('''// All singles: soft light in the colours of the chosen cover. Written by deploy/glow.py, in the order of the covers.
const G=%s;
const box=document.getElementById('glow'),calm=matchMedia('(prefers-reduced-motion:reduce)').matches;let now=-1,wait;
function show(i){if(i===now)return;const first=now<0;now=i;const n=new Image();n.alt='';n.src='data:image/webp;base64,'+G[i];
  n.decode().catch(()=>{}).then(()=>{if(i!==now)return;const old=[...box.children];box.append(n);
    if(first||calm){old.forEach(o=>o.remove());return}
    n.animate([{opacity:0},{opacity:1}],{duration:900,easing:'ease-in-out'}).finished.then(()=>old.forEach(o=>o.remove()),()=>{})})}
// A fast spin passes many covers: only the one it slows down on changes the light
addEventListener('track',e=>{clearTimeout(wait);wait=setTimeout(show,now<0?0:130,e.detail.i)});
''' % json.dumps(G).replace('", "', '",\n"'))
print(len(G), (ROOT/'glow.js').stat().st_size)
