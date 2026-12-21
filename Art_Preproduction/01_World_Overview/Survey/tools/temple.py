"""中殿的切面与提速绕组，支承和教学尺度另核。"""
from world import *
def section(p):
    # 横向以 H 为单位。后墙为三抱肋夹一束的受力构造，顶部实开洞。
    p.rect(-8.5,0,17,6.05,'url(#stone)')
    p.path('M-8.5 6.05 Q-6.8 8.34 -2.6 8.6 H2.6 Q6.8 8.34 8.5 6.05','url(#stone)','none',0)
    for j in (-1,1):
        p.begin(f'transform="scale({j} 1)"')
        # 石皮下为三道分开的钢肋
        p.path('M2.6 8.6 L3.3 8.55 Q6.8 8 8.4 4.82 L8.65 .08 H9.15 L9.15 6.16 Q6.95 8.6 2.75 9.08 L2.61 8.95 L2.67 8.82 Z',lead,paper,.035)
        for i in range(12):
            a=i*.455+2.9;b=9.12-((a-2.8)/5.5)**1.61*2.19;p.line(a,b,a-.13,b-.39,mesh,.033)
        p.rect(8.4,0,.69,5.17,'url(#iron)',paper,.038)
        p.line(8.79,0,8.79,5.29,brass,.043)
        p.path('M6.5 .32 V 3.77 Q6.44 6.9 3.82 8.21 L4.15 8.47 Q7.1 6.93 7.12 4.66 V.31Z',mesh,paper,.05)
        p.line(6.79,0,6.79,3.95,brass,.056)
        for k in range(6):
            x=5.39+k*.45;h=6.5-k*.276
            p.rect(x,1.48,.34,h-1.53,'url(#iron)',teal,.029)
            p.line(x,h-.22,x+.34,h-.13,brass,.052)
            p.rect(x,1.98,.34,.11,brass)
            p.line(x+.112,2.3,x+.112,h-.48,teal,.031)
        p.rect(5.11,.03,3.1,1.52,'url(#stone)',paper,.04)
        p.lines([(5.05,1.55),(5.05,1.79),(6.62,2.1),(8.28,1.79),(8.28,1.55)],brass,.04)
        for z in (5.25,5.84,6.44,7.09,7.8):p.line(z,.08,z,1.52,lead,.061)
        p.line(5.22,2.31,8.12,2.31,gold,.048)
        arch(p,3.68,.02,1.38,2.55,fog,pitch,.037)
        p.path('M.27 5.24 L.66 5.58 H3.56 L3.95 5.24 L3.73 5.16 H.55 Z',lead,paper,.05)
        p.path('M2.69 5.18 Q3.5 4.88 3.56 3.77 Q3.59 4.65 3.84 5.15 Z',mesh,paper,.043)
        p.path('M1.8 5.1 Q2.9 4.6 3.56 3.77 Q3.27 4.67 3.13 5.15 Z',mesh,brass,.035)
        p.line(2.9,5.51,2.9,8.5,lead,.043)
        p.line(4.73,6,4.73,7.51,fog,.053)
        p.rect(.55,5.57,2.8,.1,lead)
        for x in (4.75,5.01):
            p.line(x,5.7,x,7.4,teal,.033)
        p.end()
    for i in (-1,0,1):
        x=i*.206
        p.rect(x-.03,2.74,.066,5.18,lead,brass,.012)
    p.poly([(-.45,2.72),(.45,2.72),(.29,2.49),(-.29,2.49)],lead,brass,.025)
    # 北后墙旧链投影与无障碍动盘
    for i,(x,end) in enumerate(((-2.14,5.8),(-.81,4.9),(1.69,6.2))):
        chain(p,x,end,8.4,.185,paper)
        p.rect(x-.16,8.41,.32,.12,lead,brass,.023)
    p.line(-2.6,8.6,2.6,8.6,teal,.022,'.14 .12')
    for x in (-2.25,2.25):p.line(x,0,x,9.98,teal,.018,'.24 .14')
    # 西耳离跃点有一段可见空隙
    p.line(-3,6.5,-3,7.98,paper,.04);p.cir(-3,6.5,.19,ink,gold,.045)
    p.line(-3,6.5,-3,1.2,brass,.014,'.13 .16')
    # 两侧门洞
    arch(p,-8.23,.015,1.32,1.83,paper,pitch,.024)
    p.rect(-6.73,0,.66,.42,pitch,brass,.028)
    for i in range(4):p.line(-6.68+i*.163,.016,-6.68+i*.163,.38,brass,.012)
    arch(p,5.49,.015,1.84,3.35,paper,pitch,.047)
    for i in range(5):p.line(5.60+i*.32,.09,5.60+i*.32,2.63,brass,.043)
    p.line(5.49,1.66,7.31,1.66,brass,.053)
    # 站立线、盘与固定外圈
    p.rect(-9.4,-.25,7.15,.25,mesh,paper,.043)
    p.rect(2.25,-.25,7.15,.25,mesh,paper,.043)
    p.rect(-2.25,-.38,4.5,.38,'url(#iron)',gold,.064)
    for x in (-2.09,2.09):
        p.rect(x-.059,-1.45,.118,1.07,brass,gold,.023)
        p.rect(x-.19,-.67,.38,.09,lead,gold,.02)
    # 西井栅，三碗，工席，东避风席
    p.rect(-3.67,-.21,1.03,.21,pitch,gold,.035)
    for j in range(5):p.line(-3.63+j*.23,-.21,-3.63+j*.23,0,gold,.015)
    p.line(-3.69,0,-4.03,.95,jade,.03,'.08 .06')
    p.rect(-4.95,.48,.98,.09,lead,paper,.026)
    for x in (-4.78,-4.08):p.line(x,.04,x,.47,brass,.05)
    for j in range(3):
        x=-4.77+j*.26
        p.poly([(x-.10,.69),(x+.10,.69),(x+.055,.575),(x-.055,.575)],paper,white,.012)
    p.rect(2.53,.01,.51,.45,mesh,paper,.029);wheel(p,2.79,.56,.23)
    for j in (3.55,4.01,4.47):
        p.line(j,0,j,.42,lead,.048)
    p.rect(3.46,.38,1.15,.064,brass,paper,.018)
    p.poly([(3.19,.32),(3.6,.32),(3.53,.14),(3.27,.14)],mesh,brass,.021)
    # 立高 1 H 人尺
    human(p,-1.36,0,1)
def human(p,x,y,a):
    p.cir(x,y+.917*a,.083*a,white)
    p.lines([(x-.093*a,y+.79*a),(x-.127*a,y+.59*a),(x-.039*a,y+.495*a),(x-.09*a,y+.09*a),(x-.17*a,y+.04*a)],paper,.068*a)
    p.lines([(x+.091*a,y+.73*a),(x+.096*a,y+.54*a),(x+.054*a,y+.44*a),(x+.091*a,y+.06*a),(x+.132*a,y+.03*a)],paper,.061*a)
    p.poly([(x-.1*a,y+.808*a),(x+.09*a,y+.808*a),(x+.057*a,y+.408*a),(x-.07*a,y+.408*a)],paper,'none')
def drums(p,x,y,delta):
    # 局部放大示意。开式绕组由两定轮、两动轮、固定点与上部转向轮组成。
    p.begin(f'transform="translate({x} {y})"')
    p.rect(0,0,469,410,slate)
    p.rect(30,74,261,11,lead,fog,1.3)
    p.rect(33,242+delta,267,13,mesh,brass,2)
    p.rect(106,257+delta,118,132-delta,ink,fog,2)
    p.rect(148,252+delta,33,99-delta,brass)
    p.rect(112,343,106,22,lead,brass,2)
    for i in range(3):p.line(133+i*32,377,133+i*32,388,teal,3)
    for xx,yy in [(84,217+delta),(204,217+delta),(144,110),(264,110)]:
        p.begin(f'transform="translate({xx} {yy}) scale(16)"')
        wheel(p,0,0,1.51,paper);p.end()
    y1=217+delta
    p.path(f'M54 85 V{y1} a30 30 0 0 0 60 0 V110 a30 30 0 0 1 60 0 V{y1} a30 30 0 0 0 60 0 V110 a30 30 0 0 1 60 0 V119 L344 119 V38 H406 V{335-delta*4}', 'none',gold,2.9)
    for xx,yy in [(344,119),(344,38),(406,38)]:p.cir(xx,yy,7,mesh,paper,1.3)
    p.rect(361,335-delta*4,91,10,lead,paper,1.5)
    p.text(33,40,'缓冲终点' if delta else '起升前',19,white)
    p.text(393,374,'升台',17,gold,'middle')
    p.end()
def altar():
    p=Page(2500,1980)
    p.title('B   /   02      ·      THE ALTAR','秤砣堂的两层骨架','中殿向北看    /    三肋在背墙夹成一束，底端收成倒梯形榫肩。切开石皮后，排气管与主链转向槽才同时显露。')
    p.rect(61,232,2378,898,pitch,mesh,1)
    s=Section(p,1250,990,82)
    s.begin('choir');section(p);s.end()
    def call(x,y,j,t,b,c=paper):
        u,v=s.pos(x,y)
        start=341 if j<0 else 2160
        p.lines([(start,b),(start-j*27,b),(start-j*97,v),(u,v)],c,1.23)
        p.ring(u,v,4,c)
        p.text(95 if j<0 else 2407,b-9,t,18,c,'start' if j<0 else 'end',w=247)
    for a in [(-2.61,8.6,-1,'01   破洞内缘 +8.60',317,jade),(-3,6.5,-1,'02   维修吊耳 +6.50',454,gold),(-6.6,4.34,-1,'03   西六管  ·  遮肋',621,teal),(-6.4,.21,-1,'04   伏猫铜槽 0.42',881,brass),(-3.36,-.1,-1,'05   翻栅只从下开启',1054,jade),(2.61,8.6,1,'06   洞口 Ø 5.20',317,jade),(1.69,6.2,1,'07   断链止于后排',483,paper),(.16,2.71,1,'08   承托肋下榫肩',721,brass),(5.62,1.78,1,'09   东栅厚 0.60',880,brass),(2.78,.54,1,'10   卡针热阀',1054,gold)]:call(*a)
    for a,b,t,row in [(-2.25,2.25,'4.50 H    活动盘',1069),(-2.6,2.6,'5.20 H    旧吊装口',272)]:
        ax=s.pos(a,0)[0];bx=s.pos(b,0)[0]
        p.line(ax,row,bx,row,brass,1.4)
        for k in (ax,bx):p.line(k,row-7,k,row+7,brass,1.3)
        p.rect(1156,row-16,188,28,pitch)
        p.text(1250,row+6,t,17,paper,'middle')
    p.text(544,1093,'三只碗留在固定西席',17,white)
    p.text(1960,1093,'东侧炭盆远离动盘',17,white,'end')
    p.text(64,1205,'四股绕组的行程关系',28,white,font=song,bold=True)
    p.text(637,1205,'机构提案    /    图示为变形原理，局部不等尺',18,gold)
    drums(p,63,1245,0);drums(p,604,1245,51)
    p.line(541,1451,593,1451,gold,1.5);p.arrow(593,1451,0,gold,10)
    p.text(66,1703,'单组动轮架下移 34 H，四股有效长度合计增 136 H，末端平台同量上移。',19,paper)
    p.text(66,1741,'底部三套下拉活塞由均压管联动。绳槽在背墙后，下降端有制动，末段以机械限位找平。',18,paper)
    p.text(66,1780,'忽略摩擦时，单组下拉力需达到其承担载荷的四倍。轮径、强度和速度仍待样机核算。',18,fog)
    for i,(t,a,b) in enumerate([
        ('旧残链    /    穹顶北侧','三条残链最低点分别在 5.8、4.9、6.2 H。','后排吊点退至 Z ≥ 2.70 H，阴影可过盘，实体不得入盘。'),
        ('三短锈锁    /    R5-30','卡栓在干套底部锁住与动轮架相连的安全索。','A3 双壁挂稳后用 A2 过载绞断三条横锁，留主链完好。'),
        ('工作链    /    井上与井下','轮座从北侧固定导槽进入高廊转向头，外石环完全不动。','锅炉复压、配重释放、北塔松闸，缺一不抬盘。'),
        ('读懂红契    /    R2-06','盲吏带回的批号与蜡管图必须看过。','先认出东阀的卡齿，升井前用报丧领针压住热铁。')]):
        x=1170;y=1235+i*151
        p.line(x,y,2438,y,lead)
        p.text(x,y+42,t,24,gold,font=song,bold=True)
        p.text(x,y+82,a,20,paper)
        p.text(x,y+116,b,20,paper)
    p.foot('立高尺只作人物尺寸参照。石环、阀座、门框与遮光体均与舞台同移。隐藏工作链与上部专用转向轮在中殿镜头外。','B02    /    结构母题    D1 · C2')
    p.save(SURVEY/'B02_祭坛与三肋承托.svg')
if __name__=='__main__':altar()
