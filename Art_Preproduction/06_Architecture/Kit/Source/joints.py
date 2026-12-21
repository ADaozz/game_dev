"""Independent isometric wearing surfaces, inserts, and substrates."""
from atelier import *
from forms import mix, PAL, rng
from math import pi
def xy(x,z,y):return x-z,.41*(x+z)-y
def face(a,c,s=SK,t=1.5):return poly([xy(*p) for p in a],c,s,t)
def seg(a,b,c=P,t=1.3):return ln(*xy(*a),*xy(*b),c,t)
def extr(contour,h,t,col,surf='tone0'):
 out=''
 for (x,z),(a,b) in zip(contour,contour[1:]+contour[:1]):
  if b-z<=a-x:continue
  side=[(x,z,h),(a,b,h),(a,b,h+t),(x,z,h+t)]
  out+=face(side,mix(col,K,.48 if b-z>0 else .26))+face(side,'@'+surf,N)
  if b-z>0:out+=face(side,'@h',N)
 top=[(x,z,h+t) for x,z in contour];out+=face(top,col)+face(top,'@'+surf,N)
 for (x,z),(a,b) in zip(contour,contour[1:]+contour[:1]):
  if b-z>a-x:out+=seg((x,z,h+t-1.6),(a,b,h+t-1.6),mix(col,W,.52),.94)
 return out
def block(x,z,u,v,h,t,c,s='tone0'):
 return extr([(x-u,z-v),(x+u,z-v),(x+u,z+v),(x-u,z+v)],h,t,c,s)
def ring(x,z,y,r,thick,c,w=0):
 a,b=xy(x,z,y);t=.41;r2=r*t
 out=el(a,b,r,r2,mix(c,K,.4),SK,1.2)
 if thick:out+=p(f'M{a-r} {b-thick}v{thick}a{r} {r2} 0 1 0 {2*r} 0v{-thick}',mix(c,K,.28),K,1)
 out+=el(a,b-thick,r,r2,c,SK,1.1)
 if w:out+=el(a,b-thick,w,w*t,SK,W,.8)+p(f'M{a-w} {b-thick}a{w} {w*t} 0 0 1 {2*w} 0',N,mix(c,K,.4),1.4)
 return out
def bolt(x,z,h,r=5):
 return ring(x,z,h,r,2,I)+ring(x,z,h+2,r*.7,4,B)+seg((x-r*.52,z,h+6),(x+r*.52,z,h+6),K,1.35)
def row(x,X,z,y,n=5):return ''.join(bolt(x+i*(X-x)/(n-1),z,y) for i in range(n))
def bore(x,z,h,r=6):return el(*xy(x,z,h),r,.41*r,SK,mix(B,P,.45),1)
def cheek(x,z,w,d,h,t,c):
 out=block(x,z,w,d,h,t,c,'tone3')
 return out+g(el(0,0,12,14,mix(c,W,.2),K,1.2)+el(0,0,8,9,SK,B,1)+p('M-9 1Q-6 -13 7 -6',N,W,1),*xy(x+w,z,h+t*.59),1,-38)
def node(rowdata):
 i,n,st,pixel,kind,name,cap,insert,root,fit,trace=rowdata
 dark,base,skin,lip,ore,stain=PAL[i[0]]
 cc=[mix(skin,lip,.35),ore,mix(base,skin,.35)]
 u,v,w=cc
 rear=block(0,0,85,51,0,28,w)
 fix=row(-70,70,40,28,5)+row(-70,70,-40,28,5)
 if kind=='guide':
  rear+=block(0,0,70,29,28,15,skin)+fix
  mid=block(0,0,64,33,111,10,v)+''.join(block(0,z,64,7,121,20,v) for z in [-26,26])
  mid+=rep(lambda j:seg((-63,9*j-13.5,122),(63,9*j-13.5,122),D,1.5),4)
  top=block(0,0,70,17,219,22,u,'tone1')+row(-58,58,0,241,4)
  top+=block(0,0,77,36,241,10,skin,'tone1')+row(-59,59,23,251,4)+row(-59,59,-23,251,4)
 elif kind=='ear':
  rear+=block(0,0,77,31,28,10,skin)+fix
  rear+=rep(lambda j:bore(j*78-39,0,38),2)
  mid=block(0,0,72,34,99,10,skin)
  for x in (-38,38):mid+=cheek(x,0,7,27,109,56,v)
  mid+=seg((-66,0,142),(66,0,142),SK,14)+seg((-66,0,142),(66,0,142),mix(w,lip,.35),10)+seg((-66,0,146),(66,0,146),lip,1.4)
  mid+=g(el(0,0,8,11,'@tin',K,1)+el(0,0,4,5,V,L,.8),*xy(66,0,142),1,-25)
  top=''.join(block(j,0,12,31,224,9,u,'tone1')+rep(lambda k:bolt(j,k*38-19,233),2) for j in [-38,38])
  top+=block(0,0,53,8,233,6,w)+row(-37,37,0,239,2)
 elif kind=='edge':
  rear+=block(0,-38,85,13,28,17,w)+block(0,37,85,14,28,7,skin)
  rear+=rep(lambda j:bore(j*42-63,0,28),4)
  mid=block(0,0,86,30,113,7,v)+block(0,-25,86,5,120,8,v)+block(0,30,86,5,103,18,v)
  mid+=row(-70,70,4,120,4)
  for j in [-54,0,54]:mid+=seg((j,-20,121),(j,23,121),D,1.5)
  c=[(-82,-46),(-9,-46),(-5,-14),(-14,1),(-9,27),(-13,42),(-85,42),(-82,32)]
  top=extr(c,214,25,u)+extr([(-x,-z) for x,z in c],214,25,u)
  top+=seg((-67,-39,240),(-67,31,240),skin)+seg((67,-39,240),(67,31,240),skin)
  if i=='6D':top+=seg((-82,0,240),(82,0,240),K,3)
 elif kind=='slot':
  rear+=fix+block(0,0,61,29,28,4,base)
  mid=''.join(block(x,0,14,44,101,32,v)+block(x,0,21,45,133,7,skin)+''.join(bore(x,z,140) for z in [-31,31]) for x in [-57,57])
  top=''.join(block(0,z,77,5,220,12,u,'tone1')+''.join(bolt(x,z,232,4) for x in [-57,57]) for z in range(-36,37,18))
  if i=='3B':top=block(0,0,87,48,220,30,u)+seg((-80,34,250),(73,34,250),base)
 elif kind=='pin':
  rear+=fix+ring(0,0,28,39,14,skin,17)
  mid=ring(0,0,96,44,19,v,20)+ring(0,0,115,31,46,v,16)
  for a in range(0,360,45):mid+=bolt(cos(radians(a))*38,sin(radians(a))*38,115,4)
  top=ring(0,0,215,58,19,w,19)+ring(0,0,234,38,9,u,16)
  for a in range(0,360,45):top+=bolt(cos(radians(a))*47,sin(radians(a))*47,234)
  if i=='2D':top+=face([(-47,-33,242),(51,-33,242),(51,33,308),(-47,33,308)],v)+seg((-45,18,293),(49,-8,267),W,1.3)+seg((-45,12,287),(49,-14,261),W,2.7)
 elif kind=='pipe':
  rear+=fix+ring(0,0,28,58,8,skin,28)
  mid=ring(0,0,97,51,9,base,24)+ring(0,0,106,35,55,v,22)
  for j in (0,11,44,54):mid+=ring(0,0,103+j,37,5,v,22)
  top=ring(0,0,218,62,13,u,24)+ring(0,0,231,35,13,w,25)
  for a in range(0,360,36):top+=bolt(cos(radians(a))*50,sin(radians(a))*50,231,5)
  if i=='3C':
   mid+=face([(-49,4,153),(-26,22,136),(8,41,133),(-3,56,77),(-14,42,90),(-22,46,84),(-25,44,108),(-48,22,95)],lip)
   for j in range(5):mid+=seg((-44,15,142-j*5),(4,41,131-j*4),D,2.2)
 elif kind=='rail':
  rear=block(0,0,83,47,0,28,'#6A5445','tone3')+block(0,0,61,44,28,9,skin)
  mid=block(0,0,58,44,97,8,w)+block(0,0,20,44,105,8,v)
  for x in [-41,41]:mid+=block(x,0,12,42,105,13,skin)+block(x*.83,0,19,42,118,7,v)+''.join(bolt(x,z,125,6) for z in [-27,27])
  top=block(0,0,24,71,195,8,skin)+block(0,0,6,71,203,37,w)+block(0,0,17,71,240,13,u)+seg((8,-71,254),(8,71,254),lip,3)
 elif kind=='ledge':
  rear+=fix
  mid=''.join(block(x,0,13,48,103,29,v,'tone3')+block(x,0,19,48,132,6,skin)+''.join(bolt(x,z,138) for z in [-36,36]) for x in [-47,47])
  top=''.join(block(0,z,79,14,221,12,u,'tone3')+''.join(bolt(x,z,233,4) for x in [-45,45]) for z in [-32,0,32])
 elif kind=='bone':
  def chunk(size,h,t,col,j):
   rr=rng(j,i)
   curve=[(size*math.cos(j*pi/7)*rr.uniform(.82,1.1),size*.67*math.sin(j*pi/7)*rr.uniform(.76,1.12)) for j in range(14)]
   body=extr(curve,h,t,col)
   for k in range(21):
    x,z=rr.uniform(-size*.61,size*.61),rr.uniform(-size*.3,size*.3)
    body+=el(*xy(x,z,h+t),rr.uniform(1,7),rr.uniform(.5,3),mix(col,K,.4),mix(col,W,.23),.72)
   return body
  rear=chunk(102,0,35,w,0)
  mid=chunk(87,104,26,mix(skin,v,.4),1)
  top=chunk(76,202,41,u,2)
  for j in (1,-1):top+=seg((j*18,-39,243),(j*29,4,243),skin,1.3)+seg((j*29,4,243),(j*10,28,243),skin,1.3)
 else:raise ValueError(kind)
 body=''
 for x,z in [(-61,2),(61,2),(0,-25),(0,25)]:body+='<g stroke-dasharray="3 7">'+seg((x,z,12),(x,z,239),G,1)+'</g>'
 body+=g(rear,name='joint-seat')+g(mid,name='joint-interface')+g(top,name='joint-surface')
 out=sub(21,40,'接合详图',18)+tx(448,41,name,22,W,fc,'end')+ln(21,60,451,60,I,1)
 out+=g(body,163,377)
 for j,(label,col,level) in enumerate(zip([cap,insert,root],cc,[236,122,24])):
  y=389-level
  out+=ln(248,y,311,y,G,1)+mark(307,y,'ABC'[j],12,col)+tx(327,y+6,label,18,W)
  out+=ln(327,y+19,446,y+19,col,4)
 out+=ln(21,492,451,492,I,1)+tx(22,531,'拆装次序',16,B)+tx(448,531,'C　承底　→　B　过渡　→　A　表层',16,P,fb,'end')
 if kind=='bone':out=out.replace('拆装次序','地层读序').replace('承底','基底').replace('过渡','夹层').replace('表层','外壳')
 return out
