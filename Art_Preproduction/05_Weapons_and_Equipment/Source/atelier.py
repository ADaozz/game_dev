"""Shared SVG engraving vocabulary. Coordinates are local to a plate."""
from pathlib import Path
from html import escape
import csv,math,re,itertools
from math import sin,cos,radians,sqrt
K='#14191D'; V='#232B30'; I='#50595C'; G='#789993'; B='#AE9060'; D='#785635'; R='#974A41'; P='#C4C1B8'; W='#EEE9D9'; A='#85858B'; L='#B9D3CA'; U='#897099'; N='none'; SK='#0A1013'
fe='Georgia,serif'; fc='SimSun,Noto Serif CJK SC,serif'; fb='Microsoft YaHei,Noto Sans CJK SC,sans-serif'
def fill(f):return 'url(#'+f[1:]+')' if f.startswith('@') else f
def props(f,s,w):return f'fill="{fill(f)}" stroke="{fill(s)}" stroke-width="{w}"'
def q(n):return ('%.3f'%n).rstrip('0').rstrip('.')
def box(x,y,w,h,f=I,s=K,t=2,r=0):return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" {props(f,s,t)}/>'
def el(x,y,rx,ry,f=I,s=K,t=2):return f'<ellipse cx="{x}" cy="{y}" rx="{rx}" ry="{ry}" {props(f,s,t)}/>'
def ci(x,y,r,f=I,s=K,t=2):return el(x,y,r,r,f,s,t)
def p(d,f=N,s=K,t=2):return f'<path d="{d}" {props(f,s,t)}/>'
def ln(x,y,a,b,s=P,t=2):return p(f'M{x} {y}L{a} {b}',N,s,t)
def poly(pts,f=I,s=K,t=2):return p('M'+' '.join(f'{q(x)},{q(y)}' for x,y in pts)+'Z',f,s,t)
def g(body,x=0,y=0,k=1,a=0,alpha=1,name=''):
 tag=f' id="{name}"' if name else ''
 return f'<g{tag} transform="translate({q(x)} {q(y)}) rotate({q(a)}) scale({k})" opacity="{q(alpha)}">{body}</g>'
def mirror(body,x=0,y=0):return g(body,x,y,'-1 1')
def tx(x,y,s,size=18,c=P,font=fb,anchor='start',space=0):return f'<text x="{x}" y="{y}" text-anchor="{anchor}" font-size="{size}" fill="{c}" font-family="{font}" letter-spacing="{space}">{escape(str(s))}</text>'
def wrap(s,m):
 out=[]; width=0; line=''
 for c in s:
  delta=1 if ord(c)>255 else .56
  if width+delta>m and c not in '，。、）》”！。':
   out.append(line);line='';width=0
  line+=c;width+=delta
 if line:out.append(line)
 return out
def para(x,y,s,m=24,z=18,h=30,c=P):return ''.join(tx(x,y+i*h,t,z,c) for i,t in enumerate(wrap(s,m)))
def rep(fn,n):return ''.join(fn(i) for i in range(n))
def gradient(id,colors,vert=True):
 return f'<linearGradient id="{id}" x2="{0 if vert else 1}" y2="{1 if vert else 0}">'+''.join(f'<stop offset="{q(i/(len(colors)-1))}" stop-color="{c}"/>' for i,c in enumerate(colors))+'</linearGradient>'
defs='<defs>'+''.join(gradient(*x) for x in [
 ('fe',['#889091','#535E62','#374249','#1E262B']),('rod',['#22292D','#737F80','#404B52','#182126'],False),('cu',['#5B4431','#B89563','#856A4D','#473B31'],False),('brass',['#CBAB77','#A6885D','#584634']),('stone',['#AAA79D','#747675','#454F52']),('black',['#525C62','#293139','#14191D','#363E40']),('air',['#273138','#161E22','#20282A']),('crystal',['#BEA4D1','#825E9C','#4A325E','#291F39']),('iron',['#B2B5B5','#565F68','#313C42','#1D252B']),('fur',['#DDD9CF','#A9A8A1','#6B7175']),('warm',['#BB8962','#98553F','#342C28']),('leather',['#664D3D','#43352F','#251D1D'])])+''.join(f'<pattern id="{id}" patternUnits="userSpaceOnUse" width="{n}" height="{n}" patternTransform="rotate({a})"><path stroke="{c}" stroke-opacity="{o}" stroke-width="{t}" d="M0 0 V{n}"/></pattern>' for id,n,a,c,t,o in [('h',5,34,SK,1.3,.65),('etch',4,-38,P,.9,.25),('trim',7,46,B,2,.55)])+'<pattern id="grid" patternUnits="userSpaceOnUse" width="40" height="40"><path d="M0 40V0H40" stroke="#CAD4CE" fill="none" stroke-width="1" opacity=".08"/></pattern></defs>'
def svg(b,w=1800,h=1120):return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" stroke-linejoin="round" stroke-linecap="round">'+defs+b+'</svg>'
def screw(x,y,r=4):
 return ci(x,y+r*.28,r*1.17,SK,N)+ci(x,y,r,'@brass',K,.7)+ln(x-.5*r,y+.47*r,x+.5*r,y-.47*r,'#43382C',r*.27)+p(f'M{x-r*.75} {y-r*.25}q{r*.3} {-r*.8} {r*1.03} {-r*.4}',N,P,.55)
def emblem(x,y,k=1,c=B):
 return g(p('M-9 -30V-3 M0 -35V-3 M9 -30V-3',N,c,2)+p('M-14 0H14L7 11H-7Z',c,K,.8),x,y,k)
def hatch(x,y,w,h):return box(x,y,w,h,'@h',N)
def fl(x,y,w,h,f='@fe',n=4):
 return box(x,y,w,h,f,K,1.8,1.5)+ln(x+1,y+1,x+w-1,y+1,P,.9)+box(x+1,y+h*.74,w-2,h*.22,'@h',N)+rep(lambda i:screw(x+7+(w-14)*i/(n-1),y+h*.5,min(h*.22,3.2)),n)
def dim(x,y,a,b,tag,c=G,z=12):
 u=sqrt((a-x)**2+(b-y)**2)
 h=ln(0,0,u,0,c,1)+p(f'M-4 4L4 -4M{u-4} 4l8 -8',N,c,1.5)+tx(u/2,-6,tag,z,c,fe,'middle')
 return g(h,x,y,1,math.degrees(math.atan2(b-y,a-x)))
def mark(x,y,s,z=12,c=B):
 return ci(x,y,z,K,c,1.3)+tx(x,y+z*.36,s,z*1.02,c,fe,'middle')
def dot(x,y,r=3):return ci(x,y,r,P,K,.6)
def frame(title,code,sub,subtitle,tag='SAINT BELL    /    CITY MECHANICS',kicker='THE BELL-PIT',w=1800,h=1120):
 return box(0,0,w,h,K,N)+emblem(66,83,1.17,B)+tx(108,50,tag,15,B,fe,space=3)+tx(108,112,title,44,W,fc,space=3)+tx(w-47,54,code,27,W,fe,'end',2)+tx(w-47,107,sub,23,G,fb,'end')+ln(48,145,w-48,145,I,1.5)+ln(48,145,166,145,B,3)+ln(48,h-61,w-48,h-61,I,1.3)+tx(48,h-26,subtitle,16,P)+tx(w-48,h-26,kicker,16,B,fe,'end',2)
def sub(x,y,t,z=19,c=B):return ln(x,y-18,x,y,c,3)+tx(x+14,y,t,z,c)
def bigpanel(x=48,y=170,w=1140,h=615):
 return box(x,y,w,h,'@air',I,1)+box(x,y,w,h,'@grid',N)+p(f'M{x} {y+18}v-18h18 M{x+w-18} {y}h18v18 M{x+w} {y+h-18}v18h-18 M{x+18} {y+h}h-18v-18',N,G,1)
def writecsv(path,rows):
 with path.open('w',encoding='utf-8-sig',newline='') as f:
  w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
def make_index(path,labels,items,man):
 f=''.join(f'<option value="{a}">{escape(a+"   "+b)}</option>' for a,b,*_ in items)
 s=''.join(f'<article id="{a}" data-term="{escape(a+" "+b+" "+c)}"><a href="{d}" target="_blank"><img loading="lazy" src="{d}" alt="{escape(b)}"></a><h2>{escape(a)}　{escape(b)}</h2><p>{escape(c)}</p><dl>'+''.join(f'<dt>{escape(k)}</dt><dd>{escape(v)}</dd>' for k,v in pairs)+'</dl></article>' for a,b,c,d,pairs in items)
 path.write_text('''<!DOCTYPE html><html lang="zh"><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>'''+labels+'''</title><style>body{background:#101518;color:#c4c1b8;max-width:1650px;margin:auto;font-family:serif;line-height:1.7;padding:2vw}header{background:#14191df5;position:sticky;top:0;z-index:1;display:flex;flex-wrap:wrap;gap:1em;padding:1em;border-bottom:1px solid #50595c;align-items:center}h1{font-size:18px;margin:0}h2{font-weight:normal;color:#eee9d9}a{color:#ae9060}select,input,button{padding:.6em;background:#232b30;color:#c4c1b8;border:1px solid #50595c;max-width:90vw}article{scroll-margin-top:7em;padding:2vw 0 4vw;border-bottom:1px solid #50595c}img{width:100%;aspect-ratio:1800/1120}dl{display:grid;grid-template-columns:auto 1fr;gap:.4em 1em;font:16px/1.8 sans-serif}dt{color:#ae9060}dd{margin:0}p{color:#89aba7}*{box-sizing:border-box}@media(max-width:700px){header{position:relative}}</style><header><h1>'''+labels+'''</h1><select onchange="go(this.value)">'''+f+'''</select><input id="q" placeholder="查编号、房号或名称" oninput="search(this.value)"><a href="'''+man+'''">数据表</a><a href="Atlas.pdf">图版 PDF</a></header><p><a href="../03_Characters/Register/index.html#gear">核对每件装备的时刻与房间</a>　单件试装与插槽全组合仅供结构检查。剧情画面另查当拍的穿戴、伙伴与武器。</p>'''+s+'''<script>const aa=[...document.querySelectorAll('article')];function search(s){aa.forEach(a=>a.hidden=!a.dataset.term.toLowerCase().includes(s.trim().toLowerCase()))}function go(i){q.value='';search('');location.hash=i;document.getElementById(i).scrollIntoView()}</script></html>''',encoding='utf-8')
