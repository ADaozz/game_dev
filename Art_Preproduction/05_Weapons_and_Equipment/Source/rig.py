"""Two-facing clothing rig. All points are expressed in hundredths of standing height."""
from atelier import *
from gear import blade,sheath,obj,armor_shoulder,pin
from pathlib import Path
from itertools import permutations
import json
def side(mask,face=1,steel=False,plain=False):
 # Work in right-facing camera space, then place local parts at their anatomical layer.
 flip=face<0;z={};layers=[]
 def place(depth,id,body): layers.append((depth,id,body))
 leg=p('M-6 -49Q-13 -40 -7 -25L-6 -14L-5 -4L-5 0H6L9 -2L3 -6L5 -22L8 -33L9 -45Z','@black',I,.44)+p('M-5 -8L-1 -26 M-7 -17L4 -20 M-4 -7L3 -8',N,D,.7)+p('M-5 -3L2 -4L8 -2L7 0H-5Z',K,I,.3)
 greave=p('M-4 -37L1 -38L8 -43L8 -36L4 -28L3 -10L-2 -13L-4 -29L-7 -31Z','@black',G,.32)+p('M6 -37L0 -34L-2 -24L2 -28',N,A,.48)+screw(1,-33,1.02)
 place(-7,'leg_far',g(leg,-9,0,1,9,.74))
 place(5,'leg_near',g(leg,6,0,1,-5))
 if mask&4:
  place(-6,'greave_far',g(greave,-9,0,1,9,.88));place(16,'greave_near',g(greave,6,0,1,-5))
 coat=p('M-7 -83L2 -89L8 -85L12 -78L9 -72L8 -62L12 -43L5 -41L-1 -54L-8 -33L-12 -31L-13 -49L-8 -62L-12 -73Z','@black',I,.37)+p('M-9 -78L2 -73L8 -74L4 -66L-6 -63Z','@h',A,.22)+p('M-8 -64L10 -66L10 -61L-10 -60Z',D,P,.25)+screw(5,-64,.93)
 place(6,'coat',coat)
 place(7,'sleeve',p('M-12 -77Q-12 -86 -3 -83Q1 -82 0 -76L-1 -71Q0 -65 -2 -60L-7 -56L-15 -62L-10 -71Z','@fur',K,.35)+p('M-13 -60L-3 -61L-5 -51L0 -46L-1 -43L-4 -45L-5 -41L-10 -49Z','@black',I,.45)+p('M-9 -76L-8 -63 M-3 -72L-6 -62',N,A,.5))
 head=p('M-5 -95Q-3 -101 5 -97L7 -92L8 -90L7 -89L7 -85L3 -85L4 -82L-3 -82Z','#B7A89B',K,.25)+p('M-7 -93Q-5 -100 1 -100Q7 -100 8 -94L5 -96L4 -89L3 -93L0 -86L0 -91L-3 -86L-10 -80L-8 -87L-11 -85Z','@fur',I,.32)+p('M-6 -93Q-4 -98 4 -98 M-5 -87L0 -95',N,W,.34)+ln(4,-91,6,-91,K,.32)+p('M-2 -85L7 -85L9 -82L6 -81L9 -76L1 -81L-1 -82Z',P,K,.3)
 # Four sections descend from the nape to the original belt (y=-62).
 # When A1 is present the long plait is mostly concealed by the fur.
 braid=p('M-6 -90 Q-15 -87 -16 -76 L-18 -66 L-15 -65 L-12 -75 L-7 -87Z','@fur',I,.34)
 for j in range(4):
  braid+=g(p('M0 0 Q-3.6 1.1 -1.6 3.8 L1.1 6.1 Q3.9 3.2 1.8 1.5Z','@fur',I,.33)+ln(-1,1.1,1.1,3.7,P,.29),-11-1.7*j,-87+5.1*j,1,-11 if j%2 else 18)
 braid+=p('M-18 -68 L-15 -68 L-16 -64 L-20 -61 L-19 -64 L-21 -63 Z','#B4BE89',I,.3)+ln(-18,-67.5,-15.3,-67,B,.75)
 place(-20 if mask&1 else 8,'braid',braid)
 place(13,'head',head)
 if not plain:place(19,'pin',g(pin(1),7.4,-82,.08))
 if mask&1:
  place(-18 if not flip else 26,'cloak',g(obj(1,1 if steel else 8),-16,-55,'.145 .231',14))
 if mask&2:place(-12 if flip else 22,'spool',g(obj(2,1 if steel else 8),11 if flip else -8,-55,.051 if flip else .056))
 if mask&4:place(-14 if flip else 28,'shoulder',g(armor_shoulder(not steel),9 if flip else -5,-82,.156))
 if mask&8:place(-8,'sheath',g(sheath(not steel),-3,-84,.1,128))
 return ('<g transform="scale(-1 1)">' if flip else '<g>')+''.join(f'<g data-z="{d}" data-slot="{name}">{b}</g>' for d,name,b in sorted(layers))+'</g>'
def deliver(emit,base):
 ctx='MHW.png  ·  weapon.png  ·  比例.png'
 code='R-1'
 b=frame('挂点与立尺',code,'1 H = 100 px    /    常规镜头','单位 H 以靴底为零。图上为技术侧影，脸部、衣料和材质以五张原始参考图为准。','RED CONTRACT    /    FITTING SCALE')
 b+=bigpanel(48,173,981,646)+bigpanel(1050,173,702,646)+sub(79,217,'背挂正投影    /    4.7 倍检查',21,W)+sub(1082,217,'站立线    /    常规镜头 100 px',21,W)
 # 1H=470 in this panel. Use only blade handle section via clipping to avoid changing the silhouette.
 y=769;x=498;k=4.7
 b+=ln(90,y,998,y,P,1.4)
 b+='<defs><clipPath id="grip"><rect x="-3" y="-110" width="458" height="220"/></clipPath></defs>'
 b+=g('<g clip-path="url(#grip)">'+blade(6)+'</g>',x+(-3+45*cos(radians(52)))*k,y-(84+45*sin(radians(52)))*k,.1*k,128)+g(side(15),x,y,k,name='profile')
 b+=dim(139,y,139,y-100*k,'1.00 H',G,18)
 for value,note in [(0,'靴底'),(.13,'鞘尾'),(.84,'鞘口'),(1,'头顶')]:
  yy=y-value*100*k
  b+=ln(715,yy,949,yy,G,.7)+tx(967,yy-8,f'{note}    {value:.2f} H',17,P,fb,'end')
 b+=dim(184,680,444,347,'0.90 H',G,18)+tx(250,735,'52°',23,B,fe)+p('M205 720H304M249 720Q249 700 230 692',N,G,1.5)
 b+=tx(1101,265,'左向',17,G)+tx(1354,265,'右向',17,G)+tx(1568,265,'凡铁',17,G)
 for z,m in enumerate([(15,-1),(15,1),(0,1)]):
  dx=1207+177*z
  b+=g(side(*m,plain=z==2),dx,404,1,name=f'actual-{z}')+ln(dx-40,404,dx+48,404,G,1)+g(blade(9 if z==2 else 6),dx+(28 if z==0 else -28),355,.1,9 if z else 171)
 for j,(s,v,t) in enumerate([('完整',1.35,6),('中段合拢',1.02,4),('残柄',.67,3),('可拆前刃',.68,7),('骨鞘',.90,0)]):
  yy=480+j*64
  b+=tx(1100,yy,s,18,P)+tx(1675,yy,f'{v:.2f} H  /  {int(round(v*100))} px',17,B,fe,'end')
  if t==7:b+='<defs><clipPath id="front"><rect x="670" y="-105" width="700" height="210"/></clipPath></defs>'+g('<g clip-path="url(#front)">'+blade(6)+'</g>',1223,yy-5,.1)
  else:b+=g(blade(t) if t else sheath(True),1290,yy-5,.1)
  b+=ln(1290,yy+10,1290+v*100,yy+10,G,1)
 b+=sub(75,882,'背鞘',20,B)+para(75,931,'口高 0.84 H，尾高 0.131 H。水平投影 0.554 H，柄尖高 1.195 H。',26,19,32)
 b+=sub(641,882,'解剖侧与前后序',20,B)+para(641,931,'右向时棘肩在近侧，披风在远侧。左向时分别改挂远、近侧，左右手不交换。',26,19,32)
 b+=sub(1204,882,'骑乘与变焦',20,B)+para(1204,931,'拉远 1.3 倍，站高约 76.9 像素。刀和鞘按同一倍率投影，靴底与接触影不漂移。',26,19,32)
 emit(code,'挂点与立尺',ctx,b,[('说明','立尺示意为双箍改装与终局去装。及腰长辫在有披风时多被遮住。48° 为近肩局部遮挡修正。')])
 code='R-2'
 b=frame('背负与卸下',code,'16 种组合    /    32 个朝向样本','四位掩码从左至右依次表示 A4 骨鞘、A3 棘肩与双胫、A2 绞筒、A1 披风。1 表示穿戴。','RED CONTRACT    /    SLOT TEST')
 for z in range(16):
  x,y=48+(z%4)*430,171+(z//4)*220
  b+=bigpanel(x,y,415,206)+tx(x+15,y+30,format(z,'04b'),17,B,fe,space=2)
  for facing in [-1,1]:
   b+=g(side(z,facing,plain=True),x+212+facing*100,y+182,1.44,name=f'mask-{z}-{facing}')+ln(x+211+facing*100-41,y+182,x+211+facing*100+41,y+182,G,.7)
  b+=tx(x+378,y+31,f'{z:02}',14,G,fe,'end')
 emit(code,'背负与卸下','16 × 2   /   四件任序',b,[('掩码','工程组合校验包含不可在正常流程中同时出现的搭配。剧情上 A1 先取，A2、A3、A4 可任序，终局可任序舍弃。')])
 slots={'A1':('shoulder','left',-18,26),'A2':('hip','right',22,-12),'A3':('shoulder','right',28,-14),'A4':('back','both',-8,-8),'A3K':('knee','both',16,-6)}
 manifest={'schema':'1.1','scale':'100 px/H','hair':dict(type='及腰长辫',segments=4,tail='淡青黄',belt_y=.62,under='A1'),'blade':{'full':1.35,'tail':.67,'tip':.33,'mid':.35,'front':.68,'grip':.45,'back':.9,'mouth_y':.84,'angle_deg':52,'projected_tip_y':.84-.9*sin(radians(52)),'grip_y':.84+.45*sin(radians(52))},'slots':{k:dict(slot=m,anatomy=q,z_right=r,z_left=l) if k!='A3K' else dict(slot=m,anatomy=q,z_near=r,z_far=l) for k,(m,q,r,l) in slots.items()},'return_orders':[['A1']+list(o) for o in permutations(['A2','A3','A4'])],'wedge_orders':[list(o) for o in permutations(['A1','A2','A3','A4'])]}
 (base/'rig.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2))
