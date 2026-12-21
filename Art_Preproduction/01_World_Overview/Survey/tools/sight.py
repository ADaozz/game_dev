"""地标位置与视线设计。角采用真三维，绘景投影另算。"""
from survey import *
import math
from math import hypot,degrees,atan2,cos,sin,radians
M={code:(int(n),(float(x),float(y),float(z)),caption) for code,n,x,y,z,caption in lines('landmarks.txt',6)}
V={code:(int(n),float(h),kind,targets.split(','),note) for code,n,h,kind,targets,note in lines('views.txt',6)}
def eye(code):
    n,h,*_=V[code]
    x,y,z=xyz(n)
    return (x,y+h,z)
def direction(a,b):
    dx,dy,dz=(j-i for i,j in zip(a,b))
    p=hypot(dx,dz);dist=hypot(p,dy)
    return None if p==0 else degrees(atan2(dx,dz)),degrees(atan2(dy,p)),p,dist
def aim(key,point):return direction(eye(key),M[point][1])
def ray(a,b,axis,value):
    assert b[axis]!=a[axis]
    t=(value-a[axis])/(b[axis]-a[axis])
    return tuple(i+(j-i)*t for i,j in zip(a,b))
def fx(x):return '—' if x is None else f'{x:.2f}'
def go():
    assert M['01S'][1]==xyz(101)
    assert M['02P'][1]==xyz(201)
    assert M['01A'][1]==xyz(107)
    rows=[]
    for key,(n,h,kind,targets,note) in V.items():
        a=eye(key)
        for point in targets:
            b=M[point][1]
            az,el,p,d=direction(a,b)
            rows.append([key,rid(n),name(n),*a,point,M[point][-1],*b,fx(az),fx(el),fx(p),fx(d),note])
    write_csv('sightlines.csv',['机位','观察房','位置','观察X','眼Y','观察Z','目标','落点','目标X','目标Y','目标Z','北为零东正°','仰正俯负°','平距H','斜距H','遮挡条件'],rows)
    aperture=[]
    a=eye('A3')
    for code in [k for k in M if k.startswith('01')]:
        b=M[code][1]
        x,y,z=ray(a,b,1,8.6); r=hypot(x,z)
        assert r<2.6
        bx,by,bz=ray(a,b,1,136)
        aperture.append([code,M[code][-1],fx(x),fx(z),fx(r),fx(2.6-r),fx(bx),fx(bz),'仅验破洞内圈，须另查受台、承力肋与塔脚遮断'])
    write_csv('dome.csv',['地标','说明','入洞X','入洞Z','距洞心H','内沿余H','受台层X','受台层Z','限制'],aperture)
    for k in V:print(k, ' '.join(t+' '+fx(aim(k,t)[0])+'/'+fx(aim(k,t)[1]) for t in V[k][3]))
if __name__=='__main__':go()
