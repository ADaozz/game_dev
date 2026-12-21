"""圣钟城测绘局 • 工程图素描。坐标、字形、线宽分离。"""
from survey import *
from math import cos,sin,pi,atan2,radians,hypot
from html import escape
import xml.etree.ElementTree as ET
import random
ink='#14191D';pitch='#0E1316';lead='#50595C';fog='#829091';paper='#C4C1B8';white='#E2DFD4'
brass='#AE9060';gold='#D6B77F';teal='#789993';jade='#98B6AD';rust='#974A41';red='#CA7665';mesh='#303A3F';slate='#212A2F'
zh='Microsoft YaHei';song='SimSun';en='Georgia'
def n(v):return f'{v:.3f}'.rstrip('0').rstrip('.')
def pt(x,y):return n(x)+','+n(y)
def pointlist(p):return ' '.join(pt(*a) for a in p)
def fit(s,fs,w):
    size=sum(.565 if ord(k)<127 else 1 for k in s)
    return min(fs,w/max(.01,size))
class Page:
    def __init__(self,w,h):
        self.w=w;self.h=h;self.b=[];self.add=self.b.append
        self.add(f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}">')
        self.add(f'''<defs>
<pattern id="hatch" width="8" height="8" patternUnits="userSpaceOnUse"><path d="M0 8L8 0M-2 2L2 -2M6 10L10 6" stroke="{lead}" stroke-width="1.2"/></pattern>
<pattern id="cut" width="8" height="8" patternUnits="userSpaceOnUse" patternTransform="rotate(90)"><path d="M0 8L8 0M-2 2L2 -2M6 10L10 6" stroke="{brass}" stroke-width="1.25"/></pattern>
<pattern id="wave" width="12" height="9" patternUnits="userSpaceOnUse"><path d="M0 0H7M7 4H12" stroke="{teal}" stroke-width=".8"/></pattern>
<linearGradient id="stone" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="{mesh}"/><stop offset=".46" stop-color="{slate}"/><stop offset="1" stop-color="{ink}"/></linearGradient>
<linearGradient id="iron" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="{lead}"/><stop offset=".48" stop-color="{ink}"/><stop offset="1" stop-color="{mesh}"/></linearGradient>
<linearGradient id="shaft" x1="0" y1="1" x2="0" y2="0"><stop offset="0" stop-color="{pitch}"/><stop offset=".62" stop-color="{slate}"/><stop offset="1" stop-color="{mesh}"/></linearGradient>
</defs>''')
        self.rect(0,0,w,h,ink)
    def begin(self,attr):self.add('<g '+attr+'>')
    def end(self):self.add('</g>')
    def clip(self,nm,x,y,w,h):
        self.add(f'<defs><clipPath id="{nm}"><rect x="{x}" y="{y}" width="{w}" height="{h}"/></clipPath></defs>');self.begin(f'clip-path="url(#{nm})"')
    def text(self,x,y,s,f=18,c=paper,a='start',font=zh,bold=False,spacing=0,w=None):
        s=str(s)
        if w: f=fit(s,f,w)
        self.add(f'<text x="{n(x)}" y="{n(y)}" fill="{c}" font-family="{font}" font-size="{n(f)}" font-weight="{"bold" if bold else "normal"}" text-anchor="{a}" letter-spacing="{spacing}">{escape(s)}</text>')
    def style(self,f,c,t,d='',o=1):
        return f'fill="{f}" stroke="{c}" stroke-width="{n(t)}" stroke-linejoin="round" stroke-linecap="round" opacity="{o}"'+(f' stroke-dasharray="{d}"' if d else '')
    def line(self,x,y,u,v,c=lead,t=1,d='',o=1):self.path('M'+pt(x,y)+'L'+pt(u,v),'none',c,t,d,o)
    def rect(self,x,y,w,h,f='none',c='none',t=1,o=1,r=0):
        self.add(f'<rect x="{n(x)}" y="{n(y)}" width="{n(w)}" height="{n(h)}" rx="{n(r)}" {self.style(f,c,t,"",o)}/>')
    def path(self,s,f='none',c=lead,t=1,d='',o=1):self.add(f'<path d="{s}" {self.style(f,c,t,d,o)}/>')
    def poly(self,p,f='none',c=lead,t=1,o=1):self.path('M'+'L'.join(pt(*a) for a in p)+'Z',f,c,t,'',o)
    def lines(self,p,c=lead,t=1,d='',o=1):self.path('M'+'L'.join(pt(*a) for a in p),'none',c,t,d,o)
    def cir(self,x,y,r,f='none',c='none',t=1,o=1):
        self.add(f'<circle cx="{n(x)}" cy="{n(y)}" r="{n(r)}" {self.style(f,c,t,"",o)}/>')
    def ring(self,x,y,r,c):self.cir(x,y,r,ink,c,1.5);self.cir(x,y,r*.33,c)
    def arrow(self,x,y,a,c,w=8):
        self.poly([(x,y),(x-w*cos(a-.41),y-w*sin(a-.41)),(x-w*cos(a+.41),y-w*sin(a+.41))],c,'none')
    def title(self,k,s,sub):
        w=self.w
        self.text(62,60,'圣 钟 城     /     B E L L   P I T       •       城 市 测 绘 卷',17,gold)
        self.line(62,82,w-62,82,brass,1)
        self.text(61,148,s,50,white,'start',song,True,3)
        self.text(62,189,sub,19,fog)
        self.text(w-62,58,k,25,gold,'end',en)
        self.text(w-62,143,'H',36,white,'end',en)
        self.text(w-62,181,'1 H  =  猎人立高  =  100 世界单位',17,paper,'end')
    def foot(self,a,b):
        self.line(62,self.h-76,self.w-62,self.h-76,lead)
        self.text(62,self.h-36,a,17,paper,w=self.w*.66)
        self.text(self.w-62,self.h-36,b,16,gold,'end',w=self.w*.27)
    def save(self,fn):
        p=Path(fn);p.parent.mkdir(exist_ok=True,parents=True)
        content='\n'.join(self.b+['</svg>'])
        assert 'nan,' not in content and 'inf,' not in content
        root=ET.fromstring(content)
        for r in root.iter():
            if r.tag.endswith('rect'):assert min(float(r.attrib[z]) for z in ['width','height'])>=0
        p.write_text(content+'\n',encoding='utf8')
class Section:
    """同一坐标系的 X-Y 纵剖，也可为 X-Z 平面。"""
    def __init__(self,p,x,y,s):
        self.p=p; self.x=x;self.y=y;self.s=s
    def pos(self,x,y):return self.x+self.s*x,self.y-self.s*y
    def begin(self,nm,opacity=1):self.p.begin(f'id="{nm}" transform="translate({n(self.x)} {n(self.y)}) scale({n(self.s)} -{n(self.s)})" opacity="{opacity}"')
    def end(self):self.p.end()
def wheel(p,x,y,r,c=brass):
    p.cir(x,y,r,pitch,c,.17);p.cir(x,y,r*.82,'none',c,.09)
    for a in range(0,360,45):p.line(x,y,x+cos(radians(a))*r*.82,y+sin(radians(a))*r*.82,c,.1)
    p.cir(x,y,r*.21,lead,c,.13)
def truss(p,x,y,u,v,h=1.1,c=paper,fill=ink):
    length=hypot(u-x,v-y);count=max(2,round(length/(h*1.45)))
    p.begin(f'transform="translate({n(x)} {n(y)}) rotate({n(atan2(v-y,u-x)*180/pi)})"')
    p.rect(0,-h,length,h,fill,c,.16)
    for i in range(count):
        a=length*i/count;b=length*(i+1)/count
        p.line(a,0,a,-h,c,.095)
        p.line(a,-(i%2)*h,b,-((i+1)%2)*h,c,.105)
        if h>1.25:p.cir(a,-h/2,.08,c)
    p.end()
def arch(p,x,y,w,h,c=lead,fill=pitch,s=.16):
    p.path(f'M{x} {y} v{.58*h} q0 {.22*h} {.29*w} {.32*h} l{.21*w} {.10*h} l{.21*w} {-.10*h} q{.29*w} {-.10*h} {.29*w} {-.32*h} V{y} Z',fill,c,s)
def chain(p,x,y,y2,w=.6,c=brass):
    count=max(1,round(abs(y2-y)/(w*1.25)));h=(y2-y)/count
    for i in range(count):
        a=w*(.5 if i%2 else .22)
        p.rect(x-a,min(y+i*h,y+(i+1)*h)-.09,a*2,abs(h)+.18,'none',c,min(.12,w*.17),1,a*.7)
def bell(p,x,y,w,h,c=gold,inverted=False):
    p.begin(f'transform="translate({x} {y}) scale({n(w)} {n(h)})"')
    d='M-.5 .98 L-.36 .72 Q-.30 .64 -.24 .25 L-.12 .04 H.12 L.24 .25 Q.30 .64 .36 .72 L.5 .98 Z' if inverted else 'M-.5 .04 Q-.26 .25 -.24 .77 L-.16 .90 L-.11 .98 H.11 L.16 .90 L.24 .77 Q.26 .25 .5 .04 Z'
    p.path(d,'url(#iron)',c,.019)
    for level,span in ([(.92,.47),(.88,.45),(.7,.35),(.31,.25),(.19,.21)] if inverted else [(.09,.45),(.15,.4),(.25,.34),(.71,.255),(.84,.20)]):p.line(-span,level,span,level,c,.011)
    for j in [-1,0,1]:p.line(j*.12,.28,j*.16,.7,c,.012)
    p.end()
def tower(p,x,y,w,h,c=paper):
    p.rect(x-w/2,y,w,h,'url(#iron)',c,.16)
    for k in (-.35,.35):p.line(x+k*w,y,x+k*w,y+h,c,.1)
    for k in (0,.52,.81,1):p.rect(x-.56*w,y+k*h-.22,1.12*w,.4,mesh,c,.1)
    arch(p,x-.28*w,y+.57*h,w*.56,h*.205,c,pitch,.11)
def gallery(p):
    for x in (-13,12):
        s=1 if x>0 else -1
        p.poly([(x,121),(x,135),(x+s*11,135),(x+s*11,132)],mesh,lead,.21)
        for k in (0,2,4):p.line(x,121+k,x+s*(11-k),132,paper,.10)
    truss(p,-19,136,25,136,2.4,paper)
    for x,h in [(-10,28),(9,22)]:
        tower(p,x,136,4.6,17)
        p.poly([(x-2.15,153),(x-.48,136+h-1),(x+.5,136+h),(x+2.1,153)],'url(#iron)',paper,.2)
        p.line(x,153,x,136+h-.8,brass,.14)
        for offset in [-1,1]:
            p.line(x+offset*.6,136+h-2,x+offset*7.8,152,lead,.12)
            p.line(x+offset*1.8,151,x+offset*8,136,lead,.12)
    truss(p,-16,152,16,152,1.65,paper)
    for x in [-2.4,0,2.4]:
        chain(p,x,148.3,150.36,.45,gold)
        p.line(x-.32,148.65,x-.95,150.35,brass,.11)
        p.line(x+.32,148.65,x+.95,150.35,brass,.11)
    bell(p,0,137.8,6.8,11,gold,True)
    p.rect(-.9,136,1.8,2.1,brass,gold,.12)
    for j in range(4):
        p.lines([(0,136.4),(-1.6-j*.6,135.4-j*.46),(-8-j*.63,135.4-j*.46),(-8-j*.63,129-j*.45)],brass,.19)
    p.lines([(17,137),(22,137),(23.3,138.1),(25,138.3)],gold,.18)
    p.lines([(23.4,134),(23.3,132.5),(24.2,130.5),(23.7,129)],red,.18)
    p.poly([(22.7,129.5),(25,128.7),(25.5,127),(23.2,127.6)],lead,brass,.12)
    p.lines([(-19,136),(-18,139.3),(-16.6,136),(-15,137.8)],paper,.16)
    for x in [-16,-4,4,16]:
        p.rect(x-.28,136,.56,2.8,pitch,brass,.1)
def abbey(p):
    for x,h in [(-7,24.6),(6.9,21.4)]:
        tower(p,x,0,3.65,h*.7,paper)
        arch(p,x-1.48,h*.7,2.96,h*.22,paper,pitch)
        for a in (-1.8,1.8):p.rect(x+a-.19,h*.7,.38,h*.22,lead,paper,.1)
        p.poly([(x-2.21,h*.92),(x-1.06,h*.98),(x-.36,h),(x+.36,h),(x+1.06,h*.98),(x+2.21,h*.92)],mesh,paper,.16)
        p.line(x-2.3,h*.918,x+2.3,h*.918,brass,.16)
        if x<0:
            bell(p,x,h*.741,1.82,h*.139)
            wheel(p,x,15.45,1.24)
    p.rect(-9,0,18,3.6,'url(#iron)',paper,.16)
    arch(p,-8.85,0,17.7,9.1,paper,ink,.28)
    for sign in (-1,1):
        p.begin(f'transform="scale({sign} 1)"')
        p.path('M2.60 8.86 Q7.7 7.6 9.4 3.52 L9.4 .25 H10.3 V4 Q8.6 8.35 2.63 9.35 L2.85 9.05 Z',lead,paper,.17)
        for k in range(6):p.rect(5.05+.43*k,.3,.32,6.2-.33*k,mesh,teal,.09)
        p.lines([(6,7.2),(8.3,10.2),(9.1,9.65),(9.6,6.5),(13,2.3)],paper,.17)
        p.poly([(9,.1),(9,4.9),(14,2.7),(14,.1)],mesh,paper,.14)
        arch(p,10.1,.14,2.67,3.2,paper,pitch,.11)
        p.end()
    p.line(-2.6,8.6,2.6,8.6,ink,.7)
    for x,y in [(-2.1,5.8),(-.4,4.9),(2.2,6.2)]:chain(p,x,y,8.7,.36)
    p.lines([(-4,10),(-3.7,9.4),(-3.96,9),(-3.8,8.4)],red,.16)
    p.rect(-2.25,0,4.5,.31,brass,gold,.12)
    p.line(-14,0,14,0,paper,.2)
