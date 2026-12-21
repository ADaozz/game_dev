from world import *
from local import local
from collections import defaultdict
from functools import lru_cache
import copy
from dataclasses import dataclass
@dataclass
class Block:
    key:str; title:str; ids:tuple; hull:list; support:str; motion:str; story:str; around:tuple
def parse(s):
    ns=[]
    for token in s.split(','):
        a,b=map(int,(token.split('-') if '-' in token else [token,token]));ns.extend(range(a,b+1))
    return tuple(ns)
def blocks():
    for s in (DATA/'blocks.txt').read_text().splitlines():
        if not s or s.startswith('#'):continue
        k,t,ns,pts,support,motion,story,others=s.split('|')
        yield k,Block(k,t,parse(ns),[tuple(float(p) for p in pair.split(',')) for pair in pts.split(' ')],support,motion,story,parse(others))
B=dict(blocks())
N={n:k for k,b in B.items() for n in b.ids}
assert sorted(n for b in B.values() for n in b.ids)==list(sorted(R))
def regkeys(i):return [k for k in B if k.startswith(str(i))]
def regdir(i):return next((ROOT/'02_Regions').glob(f'0{i}_*'))/'Survey'
tints=[teal,brass,fog,rust,'#818573']
def color(k):return tints[ord(k[-1])-65]
def covered(pt,poly):
    x,y=pt;c=False
    for i,(a,b) in enumerate(poly):
        d,e=poly[i-1]
        if (b>y)!=(e>y) and x<(d-a)*(y-b)/(e-b)+a:c=not c
    return c
def check():
    for k,b in B.items():
        for m in b.ids:
            x,y,z=xyz(m)
            if not (covered((x,z),b.hull) or any(covered((x+dx,z+dz),b.hull) for dx,dz in ((0,.001),(0,-.001),(.001,0),(-.001,0)))):
                d=min(hypot(x-u,z-v) for u,v in b.hull)
                assert d<.01,(k,m,x,z,round(d,2))

def overhead(p,k):
    # 尺寸以 H 计。平面按 X-Z，从南缘看入。非门槛尺寸为预制装配提案。
    col=paper;ln=fog
    def line(a,b,c,d,t=.10):p.line(a,b,c,d,ln,t)
    def slab(a,b,w,h):p.rect(a,b,w,h,slate,ln,.08)
    def ribs(a,b,w,h,count,direction=True):
        slab(a,b,w,h)
        for i in range(1,count):
            if direction:line(a+w*i/count,b,a+w*i/count,b+h,.064)
            else:line(a,b+h*i/count,a+w,b+h*i/count,.064)
    def roundel(x,z,r):
        p.cir(x,z,r,ink,paper,.11);p.cir(x,z,r*.7,mesh,ln,.11)
        for a in range(0,360,60):p.cir(x+.84*r*cos(radians(a)),z+.84*r*sin(radians(a)),r*.045,brass)
    def barrel(u,v,w,h):
        p.rect(u,v,w,h,'url(#iron)',paper,.1,1,.46*min(w,h))
        for f in (.19,.37,.63,.81):line(u+w*f,v+.21,u+w*f,v+h-.21,.09)
    def hall(a,b,w,h,count):
        ribs(a,b,w,h,count)
        for y in (b,b+h):
            for i in range(count+1):p.rect(a+i*w/count-.18,y-.18,.36,.36,lead,ln,.06)
    if k=='1A':
        for q in [(-17.4,7),(-15.8,15),(16,15)]:
            x,z=q;p.lines([(x+1,z-1.5),(x-1.14,z),(x+2.34,z+.57),(x+.35,z+.21),(x-.6,z+1.63)],brass,.17)
        roundel(0,0,2.25)
        line(15,16.9,25,17);line(15,18.9,25,19)
        p.line(-13,6,-8,2,brass,.17)
    elif k=='1B':
        for x,z in ((-10,20),(9,21)):roundel(x,z,2.05)
        roundel(0,8,3.4);roundel(0,8,.9)
        for x in (-2,0,2):p.line(x,8,x,20,brass,.13)
        for x in (-12,-8,8,12):roundel(x,13,.61)
        line(-13,15.5,14,15.5)
        for y in (18.8,19.9):line(-12,y,10,y,.24)
        for i in range(8):p.cir(2+i*.67,21.8,.25,mesh,brass,.07)
    elif k=='2A':
        for s in (-1,1):
            ribs(s*5.3-1.5,1.48,3,1,6)
            for j in (-1,1):roundel(s*7.3,j*1.4,.42)
            slab(s*4.28-1.5,2.85,3,1.28)
        p.cir(0,0,2.65,slate,brass,.12);roundel(0,0,2.25)
        ribs(-3.8,-.52,1.14,1.04,5);roundel(3.29,0,.4)
        for x in (-3.67,-3.37,-3.07):p.cir(x,-.9,.11,paper)
        ribs(5.6,-1.34,.6,2.68,6,False)
    elif k=='2B':
        ribs(-10,2.65,5.1,2.16,9)
        p.lines([(-6.4,0),(-6.4,1.7),(-7,1.7),(-7,4),(-8,4),(-8,2),(-7,2),(-7,1)],teal,.18)
        roundel(-6.4,.6,.38)
    elif k=='2C':
        p.cir(0,0,2.6,pitch,paper,.17);p.cir(0,0,2.25,'none',brass,.09)
        for a in range(0,360,30):
            u,v=cos(radians(a)),sin(radians(a))
            line(2.6*u,2.6*v,9.5*u,4.35*v)
        for x in (-8.5,7):ribs(x-2.4,-1.6,4.8,3,5)
    elif k=='2D':
        roundel(-7,6,1.9);roundel(-7,6,.64)
        p.lines([(-7,8),(-6.3,8.7),(-6.27,6.4)],brass,.14)
        ribs(-9.5,1.6,1.1,4,9,False)
    elif k=='3A':
        for x,z,w,h in [(-81,-5.9,10,3),(-72,-2.75,8.6,3),(-67,-9.5,12,3.5),(-54,-11.5,8,3.5),(-54,-5.5,7.4,3),(-42,-15,5,1.6)]:
            hall(x,z,w,h,3)
        p.lines([(-70,-5),(-64,-6),(-52,-6),(-46,-12),(-46,-23)],fog,.18)
        for j in range(5):line(-53+j*2.3,-21,-53+j*2.3,-17)
    elif k=='3B':
        ribs(-65.1,4.64,6.6,1,6)
        for i in range(3):ribs(-57+i*5.3,5.32,4.32,3.4,4,False)
        slab(-61,4,2,2)
        p.lines([(-58,4),(-58,5),(-57,5),(-57,7)],brass,.16)
    elif k=='3C':
        roundel(-39,10,2.37)
        for i in range(3):barrel(-37+i*2.6,7,2.25,4.1)
        ribs(-36,1.6,5.5,3.5,7)
        for x in (-29,-25):roundel(x,6,.8)
    elif k=='3D':
        p.lines([(-66,-22),(-53,-22),(-44,-19),(-31,-3),(-29,0)],paper,.21)
        for x in (-62,-59,-56,-53):slab(x,-24,2.45,1)
        for i in range(8):line(-45+i*1.5,-18+i*1.93,-42+i*1.5,-20+i*1.93)
    elif k=='4A':
        ribs(14,-1.25,12,2.5,9)
        for z in (-1.5,1.5):roundel(26,z,.48)
        roundel(35,5,1.59);barrel(38,3,4,1.7)
    elif k=='4B':
        hall(34,-6,10,3.55,5)
        for i in range(4):
            for z in (-3,-1.28):slab(45+i*1.54,z,1.3,1.05)
        ribs(53,2,9.5,.64,6);ribs(57,-1,3.2,2.8,2)
    elif k=='4C':
        for x,z,r in [(46,2,2.3),(48,7,1.8),(53,10,1.95),(58,6,1.87),(66,5,1.43)]:roundel(x,z,r)
        ribs(46.6,12.2,9.5,2.7,7)
    elif k=='4D':
        ribs(37,-17.4,12.3,2.53,7);roundel(54,-15,3.34)
        barrel(62,-17,6,2.43);ribs(75,-12,7,2.05,8)
        roundel(86,-4,1.5)
    elif k=='4E':
        ribs(19,-1.43,17,2.86,12);roundel(30,0,1.22)
        for i in (-1,1):
            line(59,4+i,75.5,4+i)
            line(29,1.34*i,47,6)
        barrel(62,2.07,6.2,3.85);roundel(46,0,1.7)
    elif k=='5A':
        for i in range(5):
            for z in (4.65,7.2):slab(-40+i*1.88,z,.84,1.27)
        roundel(-29,9,2.12)
        for i in range(3):p.line(-27.94,9.1,-24.65,7.2+i*1.14,brass,.1)
        ribs(-24,1.14,7.25,2.49,5)
    elif k=='5B':
        for x in [-53,-50,-47,-44]:
            ribs(x,7.92,1.53,3.45,4,False)
        for x in (-47,-44,-40):slab(x,14,2.74,1.09)
        slab(-42,11.2,2,1.6);roundel(-41,12,.62)
        p.line(-41,12,-56,6,brass,.1,'0.24 0.23')
    elif k=='5C':
        for x,z in [(-24,2.3),(-14,3.74),(-6,5.35),(3,7)]:ribs(x,z,6,1.9,5)
        p.lines([(-25,-3),(-18,-3),(-18,1),(-14,2)],teal,.17)
    elif k=='5D':
        roundel(5,0,1.84);roundel(26,7,1.73)
        ribs(12,3.5,8,1.35,8);p.lines([(9,-1),(13,2),(20,5),(24,7)],teal,.33)
    elif k=='5E':
        p.cir(0,0,2.25,ink,paper,.14)
        for x,z in [(0,1),(-1,-.53),(1,-.53)]:roundel(x,z,.72)
        ribs(3.5,3.15,3,2.75,2)
        for j in range(3):line(-2,-1+j,2,-1+j)
    elif k=='6A':
        for x,z in [(-31,1),(-25,0),(-18,2)]:barrel(x-2,z-1.48,4,3)
        roundel(-13,-5.34,1.2);roundel(-23,6,1.26);ribs(-20,5.3,5,2,6)
    elif k=='6B':
        ribs(27.5,2.75,18.5,2.5,11);roundel(27,6,2.56)
        p.lines([(11,-5),(23,-9),(27,-12),(34,-20)],teal,.21)
        for x in (13,23,30):ribs(x,-21,9,2.6,4)
        roundel(23,-9,1.68)
    elif k=='6C':
        for x,z in [(-9,7),(-1,8),(9,7)]:barrel(x-3.1,z-1.94,6.2,3.88)
        slab(-2.75,-.6,5.5,1.2)
        for x in (-2.75,2.75):roundel(x,0,.73)
        roundel(18,5,2.45);ribs(5,1,8,2,6)
    elif k=='6D':
        ribs(8,5.3,4.8,2.35,5)
        for x in (-1,1):
            for z in (-1,1):slab(17+x*.6-.57,4+z*.6-.57,1.14,1.14)
        roundel(17,4,1.22)
    elif k=='7A':
        p.lines([(-17,-3),(-3,-3),(7,-.41),(17,4),(25,-1)],teal,.14)
        for x in (-4,2,8,14,20):
            p.path(f'M{x} {-1 if x>6 else -5} q-4 2.5 -.3 5.14','none',lead,.48)
        p.cir(17,4,5.2,'none',jade,.11,.74)
        slab(8.5,.4,3,1.63)
    elif k=='7B':
        p.lines([(19,-16),(31,-16),(37,-10),(42,-12),(50,-20),(55,-20)],teal,.22)
        for i in range(4):line(39+i*2.48,-12-i*2,42+i*2.48,-10-i*2,.16)
    elif k=='7C':
        p.path('M-48 5 Q-28 1 -6 5 T28 1','none',fog,.28)
        for i in range(10):
            x=-39+i*6.07
            p.path(f'M{x} {-.65 if x<-19 else 2.5} q-3.7 2.45 .3 5 t1.8 4','none',lead,.64)
        p.line(-22,10,-11,13,teal,.12)
    elif k=='7D':
        ribs(-11,11,7,2.35,7);roundel(0,12,1.24)
        for i in range(3):p.line(-14-i*8,16.2,-16-i*8,19,paper,.17)
        p.lines([(-11,17),(-28,17),(-45,11)],jade,.19)
    elif k=='7E':
        ribs(-61,4,2,2,4,False)
        for j in range(4):p.lines([(-55+j,3),(-54.6+j,5),(-55.4+j,7)],fog,.27)
def wrap(s,limit):
    t='';w=0
    for ch in s:
        n=.565 if ord(ch)<127 else 1
        if w+n>limit and ch not in '，。；、。':
            yield t;t='';w=0
        t+=ch;w+=n
    if t:yield t
def nums(key):return sorted(B[key].ids if len(key)>1 else (n for n in R if n//100==int(key)))
def bounds(key,plan):
    keys=regkeys(int(key)) if len(key)==1 else [key]
    hull=[v for k in keys for v in B[k].hull];ns=nums(key)
    xs=[u[0] for u in hull]+[xyz(n)[0] for n in ns]
    if plan:ys=[u[1] for u in hull]+[xyz(m)[2] for m in ns]
    else:
        ys=[y for m in ns for y in (R[m]['y']-.55,R[m]['y']+R[m]['height'])]
        if '1B' in keys:ys.append(164)
        if '4E' in keys:ys.append(23)
        if '2D' in keys:ys.append(24.6)
        if '5A' in keys:ys.append(-33)
        if '6D' in keys:ys.append(-76)
    return min(xs),max(xs),min(ys),max(ys)
def labellayout(nodes,x0,y0,x1,y1,w=53,h=27):
    boxes=[];result={}
    def nearby(item):
        m,(x,y)=item
        return sum(hypot(x-a,y-b)<66 for n,(a,b) in nodes.items())
    rays=[]
    for m,(x,y) in sorted(nodes.items(),key=nearby,reverse=True):
        cand=[]
        for d in [29,41,56,72,90,111,133,156,185]:
            for i in range(16):
                a=radians((i*5+4)*22.5)
                u=x+d*cos(a);v=y+d*sin(a)
                if not (x0+w/2<u<x1-w/2 and y0+h/2<v<y1-h/2):continue
                if any(abs(X-u)<w and abs(Y-v)<h for X,Y in boxes):continue
                if any(abs(a1-u)<w/2+6 and abs(b1-v)<h/2+6 for a1,b1 in nodes.values()):continue
                penalty=0
                for f in (.32,.56,.81):
                    X=x+(u-x)*f;Y=y+(v-y)*f
                    if any(abs(a1-X)<w/2+3 and abs(b1-Y)<h/2+3 for a1,b1 in boxes):penalty+=150
                    if any(hypot(a1-X,b1-Y)<7 and m!=m1 for m1,(a1,b1) in nodes.items()):penalty+=45
                for a1,b1,c1,d1 in rays:
                    if any(abs(a1+(c1-a1)*q-u)<w/2 and abs(b1+(d1-b1)*q-v)<h/2 for q in (.28,.57)):penalty+=110
                cand.append((penalty+d+abs(sin(2*a))*11+.002*i,u,v))
            if cand and min(cand)[0]<d+8:break
        assert cand,m
        _,u,v=min(cand);boxes.append((u,v));result[m]=(u,v);rays.append((x,y,u,v))
    return result
def projection(p,key,plan):
    keys=regkeys(int(key)) if len(key)==1 else [key]
    ns=nums(key);a,b,c,d=bounds(key,plan)
    x0=96;x1=1750;y0=318 if plan else 1088;y1=y0+595
    scale=min((x1-x0-162)/(b-a),(y1-y0-94)/(d-c))
    ox=(x1+x0)/2-(a+b)*.5*scale;oy=(y1+y0)/2+(d+c)*.5*scale
    s=Section(p,ox,oy,scale)
    step=next(k for k in (.5,1,2,5,10,20,40,50) if k*scale>=80)
    label='01  /  俯视     X — Z' if plan else '02  /  侧剖     X — Y'
    p.text(70,y0-37,label,24,white,font=song,bold=True)
    p.text(445,y0-37,'北在上，东向右    ·    各层投影于同一底图' if plan else '自南望北    ·    门槛标高与承重结构叠合',17,fog)
    p.text(x1-450,y0-37,'每格  '+fmt(step)+' H',17,paper,'end')
    p.line(x1-400,y0-44,x1-400+step*scale,y0-44,gold,2)
    for a1 in (0,.5,1):
        x=x1-400+step*scale*a1;p.line(x,y0-50,x,y0-38,gold,2)
    p.text(x1,y0-37,'N   ↑' if plan else 'Y   ↑',19,gold,'end')
    p.rect(x0,y0,x1-x0,y1-y0,pitch,mesh,1)
    clip='groundPlan' if plan else 'vertical'
    p.clip(clip,x0,y0,x1-x0,y1-y0)
    s.begin(clip+'-details',.86 if plan else (.20 if len(key)>1 else .50))
    if plan:
        for k in keys:
            t=color(k)
            p.poly(B[k].hull,t,t,1.35/scale,.12)
            p.poly(B[k].hull,'none',t,1.58/scale)
            overhead(p,k)
    else:art(p)
    s.end()
    if not plan and len(key)>1:
        s.begin('cut-face',.86);local(p,key);s.end()
    p.end()
    ticks=lambda low,high,origin,sign:range(math.ceil(min((low-origin)*sign,(high-origin)*sign)/(step*scale)),math.floor(max((low-origin)*sign,(high-origin)*sign)/(step*scale))+1)
    for j in ticks(x0+18,x1-18,ox,1):
        xx=ox+j*step*scale
        p.line(xx,y0,xx,y1,lead,.85,'5 5',.66)
        p.text(xx,y1+23,fmt(j*step),15,fog,'middle',en)
    for j in ticks(y0+8,y1-8,oy,-1):
        yy=oy-j*step*scale
        p.line(x0,yy,x1,yy,lead,.85,'5 5',.67)
        p.text(x0-9,yy+5,fmt(j*step),15,fog,'end',en)
    pos={m:s.pos(R[m]['x'],R[m]['z' if plan else 'y']) for m in ns}
    routes=sorted([l for l in L if l.tag!='Q' and l.a in ns and l.b in ns],key=lambda l:'BSCMTWU'.index(l.tag))
    for l in routes:
        x,y=pos[l.a];u,v=pos[l.b]
        if hypot(x-u,y-v)<3:continue
        c,t,ds={'B':(fog,1.4,'5 6'),'T':(gold,2.45,'5 3'),'S':(jade,1.92,''),'M':(jade,2.08,'12 6'),'W':(paper,2.14,''),'U':(gold,2.7,''),'C':(red,1.8,'2 4')}[l.tag]
        p.line(x,y,u,v,pitch,t+2.75);p.line(x,y,u,v,c,t,ds)
        if l.direction=='>':p.arrow((x+u)*.5,(y+v)*.5,atan2(v-y,u-x),c,10)
    lab=labellayout(pos,x0+1,y0+2,x1-1,y1-2)
    for m,(x,y) in pos.items():
        u,v=lab[m]
        p.line(x,y,u,v,pitch,3.3)
        p.line(x,y,u,v,fog,.9)
    for m,(x,y) in pos.items():
        u,v=lab[m]
        group=R[m]['scale']
        c={'D':gold,'C':red,'F':white}[group]
        if group=='D':p.ring(x,y,5.6,c)
        if group=='C':p.poly([(x,y-5.2),(x+5.2,y),(x,y+5.2),(x-5.2,y)],ink,c,1.75)
        if group=='F':p.rect(x-3.54,y-3.54,7.1,7.1,ink,c,1.86)
        p.rect(u-23.5,v-12,47,24,ink)
        p.text(u,v+6.3,str(m),18,c,'middle',en,bold=True)
    if not plan and (b-a)*scale<620 and key!='7E':
        # 大落差竖井保留真实比例，在两旁空地写出极值和剖切方向。
        hi=max(ns,key=lambda m:R[m]['y']);lo=min(ns,key=lambda m:R[m]['y'])
        for x,m,txt,off in [(x0+47,hi,'高位门槛',92),(x1-245,lo,'低位门槛',410)]:
            p.text(x,y0+off,txt,18,jade)
            p.text(x,y0+off+45,rid(m),28,white,font=en)
            p.text(x,y0+off+81,name(m),20,paper)
            p.text(x,y0+off+122,'Y  '+fmt(R[m]['y'])+' H',21,gold,font=en)
    if not plan and key=='7E':
        for m,x,y in [(305,204,1319),(732,1137,1410)]:
            p.rect(x-13,y-64,418,232,ink,lead,1)
            p.text(x+12,y-16,'井顶剖面' if m==305 else '井底剖面',21,white)
            p.text(x+12,y+28,rid(m)+'    '+name(m),21,gold)
            p.text(x+12,y+70,'X Y Z     '+at(m)+' H',18,paper)
            p.text(x+12,y+115,'书架内扣向北旋开' if m==305 else '放手下鞍，从此处独自上梯',17,jade)
    return len(routes)
def rows(p,key):
    reg=len(key)==1
    ns=nums(key)
    x=1818
    p.line(1787,234,1787,1815,lead)
    p.text(x,279,'03  /  门槛与净空',24,white,font=song,bold=True)
    p.text(2590,279,'长 × 高 × 深，单位 H',17,fog,'end')
    mids=[x+12,x+78,x+316,x+385,x+459,x+584,x+707,x+763]
    for xx,t,alignment in zip(mids,['号','房名','X','Y','Z','舞台尺寸','门','阶'],['start','start','end','end','end','middle','end','end']):p.text(xx,332,t,16,fog,alignment)
    p.line(x,349,2592,349,brass)
    last=350;sep=30.1 if reg else 32
    for i,m in enumerate(ns):
        y=last+sep;r=R[m]
        if i%2==0:p.rect(x,last,778,sep,slate)
        p.rect(x,last+2,3,sep-4,color(N[m]))
        y-=8
        dim='×'.join(fmt(r[j]) for j in ('length','height','depth'))
        c={'F':white,'D':gold,'C':red}[r['scale']]
        for j,t in enumerate([str(m),name(m),*(fmt(v) for v in xyz(m)),dim,fmt(r['door']),str(r['stage'])]):
            a='start' if j<2 else 'middle' if j==5 else 'end'
            p.text(mids[j],y,t,17.3,c if j in (0,6) else paper,a,zh if j in (1,5) else en,w=171 if j==1 else 194 if j==5 else 63)
        last+=sep
    p.line(x,last+3,2592,last+3,lead)
    y=last+49
    if reg:
        p.text(x,y,'详图索引',21,gold,font=song,bold=True)
        for i,k in enumerate(regkeys(int(key))):
            yy=y+39+i*34
            p.rect(x,yy-14,12,12,color(k))
            p.text(x+28,yy,k,18,gold,font=en)
            p.text(x+79,yy,B[k].title,18,paper)
            p.text(x+752,yy,str(len(B[k].ids))+' 处',17,fog,'end')
        if yy<1428:
            p.text(x,yy+72,'剖面读法',21,gold,font=song,bold=True)
            for i,t in enumerate([
                '实线承接主通路或捷径。长虚线为龙道，细灰虚线为支巷，点线为猫道。',
                '圆点为大尺度房，方点为徒步房，菱形为猫道。重合点分别引出编号。',
                '阶是基准序首次到达。门为净高。表内坐标标在门槛，不放在房间中心。'
            ]):p.text(x,yy+113+34*i,t,17,paper,w=748)
    else:
        b=B[key]
        for i,(tt,s) in enumerate([('受力与用途',b.support),('通行与操作',b.motion),('前后变化',b.story)]):
            p.text(x,y+12,tt,23,gold,font=song,bold=True)
            yy=y+52
            for line in wrap(s,34):p.text(x,yy,line,20,paper,w=745);yy+=31
            y=yy+34
        p.text(x,y+15,'相邻图与对照位置',22,gold,font=song,bold=True)
        for j,m in enumerate(b.around):
            xx=x+(j%2)*380;yy=y+59+38*(j//2)
            p.text(xx,yy,rid(m),18,jade,font=en)
            p.text(xx+84,yy,name(m),17,paper,w=193)
            p.text(xx+345,yy,N[m],17,fog,'end',en)
        assert yy<1818,(key,yy)
def create(key):
    reg=len(key)==1
    i=int(key[0]);ids=nums(key)
    title=R[ids[0]]['region_name'] if reg else B[key].title
    p=Page(2660,1930)
    p.title('E   /   0'+key+'      ·      '+('SECTOR' if reg else 'DETAIL'),title,('全区' if reg else R[ids[0]]['region_name'])+'    /    '+str(len(ids))+' 处门槛    /    彩线为平面投影外缘，近实远虚。俯视与侧剖等轴绘制，格距各标。')
    for plan in (True,False):projection(p,key,plan)
    rows(p,key)
    for j,(c,t) in enumerate([(gold,'D    宏大空间'),(white,'F    徒步'),(red,'C    伏猫'),(jade,'回路与龙道'),(fog,'几何重合按编号查标高')]):
        xx=99+j*300
        p.line(xx,1787,xx+35,1787,c,2.5)
        p.text(xx+52,1793,t,17,paper,w=233)
    p.foot('连接线仅表示本图所含的直连房，不作墙线或跳距。投影穿越处无共用门槛不互通。支巷、跨图路线与开门条件查 routes.csv。','E 0'+key+'    /    原始房号、门槛坐标与净空沿用 rooms.csv')
    dest=regdir(i)/('E0'+key+'_'+title+'.svg');p.save(dest)
    return dest
def allplans():
    check()
    sheet=[]
    for i in range(1,8):
        for k in [str(i)]+regkeys(i):
            f=create(k)
            sheet.append([k,f.stem.split('_',1)[1],len(nums(k)),','.join(rid(n) for n in nums(k)),f.relative_to(ROOT).as_posix()])
    write_csv('sheet_index.csv',['图号','分区','点数','房间','相对 Art_Preproduction 路径'],sheet)
if __name__=='__main__':allplans()
