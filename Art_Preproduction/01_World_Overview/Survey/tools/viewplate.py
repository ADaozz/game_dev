from world import *
from sight import *
def scene(p,x,y,k):
    w=1190;h=623;sg=1 if k=='A1' else -1
    p.clip('scene'+k,x,y,w,h)
    p.rect(x,y,w,h,'url(#shaft)',lead,1)
    # 停帧美术视口，水平基线保留指向，纵向压缩。下方角度网另算。
    cx=x+(537 if sg==1 else 651); yy=y+180
    p.path(f'M{x} {y+440} L{x+183} {y+344} L{cx-178} {y+414} L{cx-104} {y+366} L{cx-62} {y+243} L{cx-55} {yy} H{cx+43} L{cx+59} {y+245} L{cx+89} {y+311} L{x+907} {y+378} L{x+1190} {y+240} V{y+647} H{x} Z',ink,lead,1)
    rng=random.Random(110)
    for i in range(15):
        a=cx+rng.uniform(-39,39)
        p.lines([(a,yy),(a+4,y+289),(a*1.4-cx*.4,y+370)],mesh,1,'',.83)
    s=Section(p,cx,yy+136*4.79,4.79);s.begin('sky'+k,.96)
    p.begin(f'transform="translate({-sg*.9} 136) skewX({sg*3.1}) translate(0 -136)"')
    gallery(p);p.end();s.end()
    cc=cx+(-51 if sg==1 else 54);ay=y+459
    for m in range(-2,2):
        u=cc+m*147
        p.path(f'M{u} {ay} h147 v180 h-14 v-105 Q{u+73} {ay-9} {u+13} {ay+75} v105 h-13 Z',mesh,fog,1.6)
        p.line(u,ay+5,u+146,ay+5,paper,1.4)
        p.rect(u-6,ay-3,12,180,slate,lead,1)
    s=Section(p,cc,ay,7.72);s.begin('dome'+k);abbey(p);s.end()
    s=Section(p,x+w/2,y+h,1);s.begin('near'+k)
    p.begin(f'transform="scale({sg} 1)"')
    if sg==1:
        p.poly([(-595,0),(-595,623),(-444,623),(-389,40),(-221,56),(-221,0)],pitch,fog)
        for i in range(4):
            for j in range(2):
                p.begin(f'transform="translate({-594+j*98+i*6} {98+i*123}) scale(17 23)"')
                terrace(p,0,0,5.75,4.4,rng)
                p.end()
        p.path('M-397 361 Q-342 303 -294 364','none',paper,1)
        for xx in [-360,-342,-333]:p.rect(xx,308,7,24,lead)
        p.line(-295,60,-295,380,paper,2.4)
        p.begin('transform="translate(433 175) scale(13)"');bell(p,0,0,7,9);p.end()
        for xx in (395,472):p.line(xx,490,433+(xx-433)*.16,285,brass,1.9)
        p.begin('transform="translate(319 498) scale(10)"');truss(p,0,0,40,0,2,paper);p.end()
        p.lines([(326,497),(453,389),(591,497)],lead,4)
        p.poly([(311,0),(336,106),(397,148),(586,148),(603,137),(603,0)],slate,lead,2)
        p.lines([(330,0),(338,104),(398,148),(423,476)],fog,4)
        p.line(569,148,579,499,lead,5)
        p.line(338,103,420,157,lead,3)
        p.line(402,149,594,149,paper,3)
        for i in range(3):
            arch(p,426+i*48,78,41,60,brass,ink,1.6)
            p.rect(434+i*48,81,24,30,rust,brass,1)
        p.line(420,77,595,77,paper,2)
    else:
        p.begin('transform="translate(-451 157) scale(35)"');bell(p,0,0,8.7,10.3);p.end()
        p.begin('transform="translate(-456 519) scale(23)"');chain(p,.25,-.4,5.2,.72);p.end()
        p.line(-580,151,-315,151,brass,5)
        p.begin('transform="translate(-600 64) scale(12)"');truss(p,0,0,37,0,3,paper);p.end()
        p.poly([(251,-8),(267,60),(540,269),(595,253),(595,-8)],mesh,fog,1.8)
        for i in range(4):
            p.lines([(269+i*62,60+i*51),(337+i*62,60+i*51),(338+i*62,24+i*51)],paper,1.5)
            p.begin(f'transform="translate({269+i*62} {60+i*51}) scale(10)"');terrace(p,0,0,7,4,rng);p.end()
        p.lines([(277,57),(534,275),(600,275)],fog,3)
    p.rect(-595,61,391,10,pitch,paper,1.5)
    p.poly([(-595,-1),(-595,56),(-205,56),(-249,-5)],ink,lead,1)
    # 只用立高量杆，避免把测绘用比例图当正片
    p.line(-254,71,-254,107,gold,2.4)
    for h0 in (71,107):p.line(-259,h0,-248,h0,gold,1.65)
    p.end();s.end();p.end()
    p.rect(x,y,w,54,ink,'none',0,.79)
    p.text(x+26,y+39,'A   ·   晒衣崖东缘' if k=='A1' else 'B   ·   未铭钟西唇',20,white)
    p.text(x+w-28,y+39,'R3-03' if k=='A1' else 'R4-20',20,gold,'end',en)
    p.text(x+26,y+h-19,'立高量杆  1 H' if k=='A1' else '西岸旧街从画左进入    /    立高量杆在右',16,gold)
def polar(p,x,y,k):
    w=1190;h=386;mn,mx=(-1,90) if k=='A1' else (-110,-19)
    low=-16;high=83
    def point(a,e):return x+52+(a-mn)*(w-75)/(mx-mn), y+24+(high-e)*(h-63)/(high-low)
    for j in range(-10,81,15):
        xx,yy=point(mn,j)
        p.line(xx,yy,x+w-24,yy,lead,1,'3 6')
        p.text(xx-12,yy+5,str(j)+'°',14,fog,'end',en)
    for j in range(mn+6,mx-4,10):
        xx,yy=point(j,low);p.line(xx,y+17,xx,yy,lead,.8)
        p.text(xx,yy+25,str(j)+'°',15,fog,'middle',en)
    for i,code in enumerate(V[k][3]):
        a,e,d,r=aim(k,code)
        u,v=point(a,e)
        c=gold if code.startswith('01') else jade if code.startswith('02') else paper
        xs={'A1':[908,390,522,587,888,910,553,939,861],'A2':[241,794,881,438,1043,351,398,278,178,776]}[k]
        ys={'A1':[41,40,109,30,98,201,164,245,330],'A2':[48,114,41,117,127,310,178,290,227,245]}[k]
        tx=x+xs[i];ty=y+ys[i]
        p.line(u,v,tx,ty,c,.93)
        p.ring(u,v,4.6,c)
        t=M[code][-1].replace('南沿中线','').replace('东悬轿撕断轨','东残臂')
        width=min(165,len(t)*16+55)
        p.rect(tx-width/2,ty-16,width,27,ink)
        p.text(tx,ty+3,t+'  '+f'{e:.1f}°',15.5,c,'middle',w=width-4)
def dual():
    p=Page(2590,1830)
    p.title('D   /   01      ·      LANDMARKS','两岸看同一座高廊','上排为背景构图的压缩投影，底部短尺标出立高。下排按实测门槛坐标绘制角网，不以画面像素反推距离。')
    for x,k in [(70,'A1'),(1330,'A2')]:
        scene(p,x,244,k)
        n,h,kind,targets,note=V[k]
        p.text(x,929,'观测点   '+rid(n)+'       X Y Z     '+at(n)+' H       /       视高 0.90 H',20,white)
        p.text(x,972,note,18,paper,w=1150)
        polar(p,x,1031,k)
        p.text(x,1457,'方位  β  向东为正，正北为零。      仰角  α  以观察点水平面为零。',16.5,fog)
        y=1523
        for q in ('01S','02D','04K' if k=='A1' else '03S'):
            b,a,pl,d=aim(k,q)
            p.text(x,y,M[q][-1],19,white)
            p.text(x+235,y,f'β   {b:+.2f}°',19,paper)
            p.text(x+445,y,f'α   {a:+.2f}°',19,paper)
            p.text(x+688,y,'平距   '+fx(pl)+' H',19,paper)
            p.text(x+934,y,'斜距   '+fx(d)+' H',19,paper)
            y+=45
    p.line(1295,244,1295,1680,lead,1)
    p.foot('压缩投影固定西刃较高、东侧残轿与三链倒槽。方位角网记录遮挡前的位置，视口按近景开口裁切。','D01    /    观测详表    sightlines.csv')
    p.save(SURVEY/'D01_东西两岸地标.svg')
if __name__=='__main__':dual()
def shafts():
    p=Page(2470,1780)
    p.title('D   /   02      ·      VERTICAL SIGHT','五个开口，三条视线','只计算开口边界与视线的关系。实体遮光优先，星标位置仅用来检查几何方向。')
    def paragraph(x,y,title,body):
        p.text(x,y,title,24,white,font=song,bold=True)
        for j,t in enumerate(body):p.text(x,y+40+j*31,t,17,paper,w=667)
    for x in (62,861,1660):p.rect(x,241,748,734,pitch,mesh,1)
    for x,lab,t in [(62,'A3','祭坛中心仰视破口'),(861,'A6  /  B3','卡栓位仰看西翻栅'),(1660,'A7  /  A8','煤窑与废灰沟互望')]:
        p.text(x+25,291,lab,20,gold,font=en)
        p.text(x+721,291,t,21,white,'end')
    x=436;y=618;u=107.65
    p.cir(x,y,2.6*u,mesh,paper,3.1)
    p.cir(x,y,2.25*u,ink,brass,1.4)
    for j in range(48):
        a=j*pi/24
        p.line(x+cos(a)*u*2.62,y+sin(a)*u*2.62,x+cos(a)*u*2.69,y+sin(a)*u*2.69,brass if j%4==0 else lead,1.4)
    for q in [-1,1]:
        p.line(x+q*u*2.13,y,x+q*u*.08,y,fog,1,'4 4')
        p.line(x,y+q*u*2.13,x,y+q*u*.08,fog,1,'4 4')
    p.text(x,y-u*2.02,'北    Z+',16,teal,'middle')
    p.text(x+2.04*u,y+23,'东',16,teal,'middle')
    for code,xx,yy,t in [('01W',326,445,'西刃'),('01E',549,451,'东刃'),('01V',490,544,'底阀上方'),('01T',437,467,'北桁'),('01A',620,570,'断轿'),('01M',262,515,'泊位'),('01S',435,679,'受台轴')]:
        dx,dy,dz=ray(eye('A3'),M[code][1],1,8.6)
        a=x+dx*u;b=y-dz*u
        p.line(a,b,xx,yy,lead,1.6)
        p.ring(a,b,5.4,gold)
        p.text(xx,yy-6 if b>yy else yy+20,t,16,paper,'middle')
    p.text(x,835,'升台外缘',17,gold,'middle')
    p.text(x,943,'内破口    Ø 5.2 H             单边净隙    0.35 H',18,paper,'middle')
    s=Section(p,1257,382,12.6)
    p.clip('piston-look',864,316,742,591)
    s.begin('lower-projection')
    for sign in (-1,1):
        p.begin(f'transform="scale({sign} 1)"')
        p.rect(3.85,-44,4.95,44,'url(#iron)',lead,.12)
        for j in range(8):p.rect(3.43,-3.62-j*5,.94,.42,lead,brass,.12)
        p.rect(4.69,-44,.77,42,ink,paper,.12)
        p.end()
    p.rect(-2.25,-.4,4.5,.4,brass,gold,.13)
    p.rect(-8,-.52,4.08,.52,mesh,paper,.13)
    p.rect(2.25,-.52,5.75,.52,mesh,paper,.13)
    p.line(-3.95,-.05,-4.43,1.5,paper,.2)
    p.rect(.61,-44,2.13,35,'url(#iron)',brass,.2)
    for j in range(3):p.line(-.25,-39.5-j*.53,3.7,-39.5-j*.53,red,.17)
    p.line(-2.5,0,0,-39.1,jade,.15)
    p.line(-2.5,0,0,-4.90,paper,.13)
    p.line(0,-.4,0,-39.1,lead,.1,'.71 .65')
    p.rect(-.4,-40,.8,.12,paper)
    s.end();p.end()
    for x,y,u,v,t,a in [(1087,361,1209,363,'110° 靠石','end'),(1400,400,1280,384,'动盘遮实','start'),(1098,486,1257,444,'井肩  −5.8 H','end'),(1392,688,1287,688,'后排活塞','start'),(1078,823,1251,822,'西侧冷缝','end'),(1397,857,1299,885,'三条短锁','start')]:
        p.line(x,y,u,v,fog,1);p.text(x,y-6,t,16,paper,a)
    p.text(1235,943,'高位仰角    62.97°             低位仰角    86.34°',18,paper,'middle')
    x=2024;y=372;s=Section(p,x,y-68*34,34)
    p.clip('kiln',1662,310,742,594)
    q=Section(p,x-17*34,y-68*34,34);q.begin('kiln-view')
    for sign in (-1,1):
        qx=1.57*sign+17
        p.rect(qx-.19,-77.43,.38,9.43,lead,paper,.045)
        for i in range(22):
            p.cir(qx-sign*.24,-68.3-i*.41,.073,brass)
        p.rect(qx+(.19 if sign>0 else -9.5),-68.49,9.31,.49,mesh,lead,.039)
        p.line(qx-sign*.29,-68,qx-sign*.29,-69.04,gold,.103)
    p.line(15.7,-68,18.3,-68,brass,.086,'.28 .17')
    p.path('M7 -82.43 L10 -82.2 L12 -82.4 L16 -82 L19 -82.2 L23 -81.8 L27 -82','none',fog,.09)
    for i in range(4):p.line(15.13+i*.65,-81.99,15.53+i*.63,-81.57,brass,.16)
    p.line(17,-67.1,17,-82,jade,.079,'.17 .17')
    p.line(17,-74,17,-77,jade,.088)
    p.cir(17,-81.15,5.2,'none',teal,.055)
    p.cir(17,-81.15,.17,jade)
    for x0 in (10.2,21.3):
        p.path(f'M{x0} -82 q-1.5 3.4 -4.1 4.3 l.6 .25 q3.2 -1.21 4.13 -4.55 Z',mesh,paper,.052)
    q.end();p.end()
    for v,nm in [(-68,'629    −68 H'),(-76,'703    −76 H'),(-82,'705    −82 H')]:
        yy=y+(-v-68)*34
        p.line(2074,yy,2320,yy,lead,1.2,'3 7')
        p.text(2327,yy-13,nm,18,paper,'end')
    p.text(1710,531,'粗铆双壁',19,paper)
    p.text(1709,640,'灰堆留四瓣铁痕',18,gold)
    p.text(2034,943,'同轴    X +17    Z +4            封板至沟底    14 H',18,paper,'middle')
    paragraph(77,1040,'先认受台，再认出塔刃的高低',[
        '眼高 0.90 H，以视线穿过内穹 Y8.6 的位置落点。',
        '东轿为最偏目标，距孔心 1.76 H，内圈留余 0.84 H。',
        '破顶本身容得下视锥，北脊、槽底与实梁仍可挡住一部分。',
        '游戏仰镜在孔后压缩天际，轴向剖面不随构图变化。'])
    paragraph(876,1040,'冷缝在西，整座台面不透光',[
        '从卡栓向上只认一条冷缝。侧向 2.50 H，眼位 Y−39.10。',
        '从肩口抬头，西侧活舌和铆钉才脱离透视重叠。',
        '放下梯后以外石环为固定点，轴心净空要让给动盘。',
        '双壁连跳、开顶栅和过载断锁是三个不同动作。'])
    paragraph(1676,1040,'玩家看到的是井底同一组残片',[
        '下夹井在板下 8 H。四瓣盖板落入沟底，只余边缘铰座。',
        '伙伴焰心距台面 0.85 H，半径 5.2 H，照不到板底。',
        '透过板缝只看见下方被照亮的骨影，不另设青色常亮灯。',
        '离开后关闭伙伴光，挑高和回路只由暗面反差保留。'])
    p.line(63,1273,2407,1273,lead)
    p.text(64,1334,'光路逐处止于实体边界',27,white,font=song,bold=True)
    for i,(t,a,b) in enumerate([
        ('①   南受台  →  ②   中殿','轴高差 136 H，塔尖在北后排。','云隙只在受台朝下开口处可见。'),
        ('②   中殿  →  ⑤   干井','西栅与主盘在同层，翻栅外缘遮实。','风琴排气先沿侧槽进入背墙，避开人物。'),
        ('⑥   龟裂板  →  ⑦   废灰沟','井道上下互为 ±90°，无水平罗盘方位。','底端焰光撞铁壁截止，逐层切换遮光体。')]):
        xx=80+800*i
        p.text(xx,1410,t,22,gold,font=song,bold=True)
        p.text(xx,1457,a,19,paper);p.text(xx,1493,b,19,paper)
    p.text(65,1605,'开口验算只决定是否存在直视通道。冷青磷焰和灯具另按实际距离衰减，不能沿一根投影线把整井照亮。',20,white)
    p.foot('A3、A6 等为视线机位，能力编号只用于地图册。观测坐标及 15 处机位明细可见 data/views.txt。','D02     /     破顶投影    dome.csv')
    p.save(SURVEY/'D02_上下井口视线.svg')
if __name__=='__main__':shafts()
