"""Mounted camera preflight. Python 3.10+, stdlib only. Never edits supplied sources.
World axes here: +x right, +y up. All lengths below are world pixels (1H=100).
Use --check to verify persisted exports without rewriting them.
"""
from pathlib import Path
import argparse, collections, csv, hashlib, io, itertools, json, math, sys
from decimal import Decimal

BASE = Path(__file__).resolve().parent
ART = BASE.parents[2]
SOURCE = ART / "14_Production_Manifest/Spatial/rooms.csv"
CUES = BASE / "checkpoints.tsv"
W,H,A,M,DX,DY = 2080,1170,416,150,16,12
HALF_DRAGON,MAX_SPEED,TIME,TRACK,OPAQUE = 91,650,2,20,20
REQUIRE = MAX_SPEED * TIME
BUDGET = HALF_DRAGON + DX + TRACK + OPAQUE
NATIVE = [
    ("L1","Sky",3,2),("L2","Skyline",15,8),("L2","Distance",35,20),
    ("L3","Fog",45,25),("L3","Wall",60,45),("L4","Rear",85,75),
    ("L5","StageRear",100,100),("L6","GameplayPlane",100,100),
    ("L7","StageFront",100,100),("L8","Foreground",120,108),("L9","Near",155,118)]
ALT = {
    '栈桥':{'Distance':(30,18)},
    '深层':{'Sky':(2,2),'Distance':(25,15),'Wall':(55,40),'Rear':(82,72),
           'Foreground':(122,110),'Near':(150,115)},
    '通用':{}
}
# Extended tilt travel in addition to normal room budget, never a new traversal gate.
TILT = {
    'R2-10':(500,300,'西望桥面刮痕，东看桥叶上端与下层检修口'),
    'R4-02':(500,300,'桥叶竖起时先见顶销，放下后回到水平线'),
    'R2-16':(0,900,'从破顶俯看祭坛，先停住再俯镜'),
    'R4-30':(800,0,'上摇预看塔肩 15H，塔冠实际高度待定'),
    'R5-12':(0,1200,'以井唇为零向下预看草垫，回程看吊环'),
    'R7-26':(0,460,'铁板破裂后再向下追母晶，不给未破封的暗室打底光'),
    'R7-27':(0,858,'无风等效最大沉降预算，仅供风洞美术压力测试'),
}
# Only arithmetic. A world-wide origin is NOT inferred by summing local room lengths.
def load():
    with SOURCE.open(encoding='utf-8-sig',newline='') as f: rooms=list(csv.DictReader(f))
    with CUES.open(encoding='utf-8-sig',newline='') as f: checks=list(csv.DictReader(f,delimiter='\t'))
    assert len(rooms)==len({r['id'] for r in rooms})==220
    d={r['id']:r for r in rooms if r['scale']=='D'}
    c={r['房号']:r for r in checks}
    assert set(c)==set(d) and len(c)==len(checks)==99 and set(TILT)<=set(d)
    assert all(v.strip() for r in checks for v in r.values())
    assert [sum(r['region']==str(i) for r in d.values()) for i in range(1,8)]==[10,11,10,24,11,11,22]
    return d,c
def unit(v):
    val=Decimal(v)*100
    assert val==int(val)
    return int(val)
def uceil(n): return (n+99)//100
def dims(rate,move):
    """Return left/right/up/down *extra at target border* in px. Corners rounded out."""
    x,y=rate
    return tuple(M+uceil(v*r) for r,v in zip((x,x,y,y),move))
def seam(front,back,move):
    """Opening in foreground samples background at q0 + (s_back-s_front)*camera.
    With larger front rate, moving up exposes art BELOW. Report the art edge.
    """
    dx,dy=[b-a for a,b in zip(front,back)]
    l,r,u,d=move
    if dx<0: l,r=r,l
    if dy<0: u,d=d,u
    return dims((abs(dx),abs(dy)),(l,r,u,d))
def bounds(row):
    rid=row['id']
    length,height=unit(row['length']),unit(row['height'])
    assert length%2==0 and unit(row['door'])>=300 and height>=300
    # Symmetric horizontal transition extending beyond either doorway.
    x=length//2+A+DX+TRACK
    # Lowest ordinary deck as datum. Conservative: full mountable rise, then ejection.
    extra_up,extra_down,tilt=TILT.get(rid,(0,0,'常规'))
    rise=max(0,height-300)
    up=max(rise+520,extra_up)+DY
    down=max(100,extra_down)+DY
    # Optional clamped horizontal limits include all look offsets. Only legal if
    # the edge is a safe stop. These values are not an alternative transit budget.
    tight=max(0,(length-W)//2)+DX
    return (x,x,up,down),(tight,tight,up,down),tilt

def verify(rates,move):
    """Independent signed projections. Check linear extrema at corners and the axes."""
    left,right,up,down=move
    samples=list(itertools.product((-left,0,right),(-down,0,up)))
    count=0
    def check_pixels(rate,values):
        for x,y in samples:
            off_x=x*rate[0]
            off_y=y*rate[1]
            for val,border in zip((-off_x,off_x,off_y,-off_y),values):
                assert val<=100*(border-M)
        for extreme,border in zip([max(-x*rate[0] for x,y in samples),
                                   max(x*rate[0] for x,y in samples),
                                   max(y*rate[1] for x,y in samples),
                                   max(-y*rate[1] for x,y in samples)],values):
            assert 0<=100*(border-M)-extreme<100
    for i,(_l,_n,*rate) in enumerate(rates):
        check_pixels(rate,dims(rate,move))
        for _g,_b,*rear in rates[:i]:
            check_pixels([rear[0]-rate[0],rear[1]-rate[1]],seam(rate,rear,move))
            count+=len(samples)
    for _l,n,*rate in rates:
        if n in ('StageRear','GameplayPlane','StageFront'):
            assert rate==[100,100]
            for x,y in samples:
                assert (x*rate[0]-100*x,y*rate[1]-100*y)==(0,0)
    return count
def motion():
    """Replicate the local spec's discrete smoothing, including same-frame zoom."""
    data=[]
    for hz in (30,60,120):
        for state,zoom,look in [('上鞍',1.0,96.0),('掉头',1.0/1.3,-float(A))]:
            for f in range(2*hz+1):
                if f:
                    zoom+=(1/1.3-zoom)*(1-math.exp(-1/(hz*.22)))
                    look+=(1600/zoom*.20-look)*(1-math.exp(-1/(hz*.18)))
                ahead=800/zoom+look-BUDGET
                data.append([state,hz,f,round(f/hz,5),round(zoom,7),round(look,3),round(ahead/100,4),
                             round(ahead/MAX_SPEED,4),int(ahead>=REQUIRE),round(MAX_SPEED*f/(100*hz),3)])
    return data

def csv_bytes(rows):
    buf=io.StringIO(newline='')
    csv.writer(buf,lineterminator='\n').writerows(rows)
    return buf.getvalue().encode('utf-8-sig')
def compile_files():
    rooms,cues=load()
    output={}
    overview=[['房号','区域','名称','局部长H','局部高H','登记门高H','门宽实测','剖面Y锚H','倍率方案','脚线屏幕Y','上缘基准H','下缘基准H',
        '相机左','相机右','相机上','相机下','夹边横移单侧','画幅比房长多H','前房预告至少H','墙整宽','墙整高','舞台遮墙单侧X','近景整宽',
        '俯仰复查','停帧点','遮挡与光源复核','回程或极限复核','源文件','源行','验证级别']]
    surfaces=[['房号','分组','层','水平倍率','垂直倍率','接房总宽','接房总高','左扩','右扩','上扩','下扩','夹边总宽','相对舞台滑动X','相对舞台滑动Y','采样']]
    joins=[['房号','前层开口','后层补绘','横倍率差绝对值','纵倍率差绝对值','补左','补右','补上','补下','夹边补左','夹边补右','相机右移露出','相机上移露出']]
    # G12 uses measured altitude datum. Falling and rising use one shared strip.
    ascent=unit(rooms['R1-01']['y'])-unit(rooms['R2-01']['y'])
    assert ascent==13600
    g12=(A+DX+TRACK,A+DX+TRACK,ascent+DY,DY)
    anchors=[['镜头','地标高程H','相机X偏移左','相机X偏移右','相机Y偏移上','相机Y偏移下','层','总宽','总高','左扩','右扩','上扩','下扩',
              '舞台遮本层补左','补右','补上','补下']]
    for _,name,*rate in NATIVE:
        edges=dims(rate,g12)
        anchors.append(['G12','0→136',*g12,name,W+sum(edges[:2]),H+sum(edges[2:]),*edges,*seam([100,100],rate,g12)])
    rt=verify(NATIVE,g12)
    data=[]
    nc=0
    for rid,row in rooms.items():
        profile='栈桥' if row['region']=='4' else '深层' if row['region']=='7' and int(rid[-2:])>=13 else '通用'
        rates=[(g,n,*ALT[profile].get(n,(rx,ry))) for g,n,rx,ry in NATIVE]
        move,hard,tilt=bounds(row)
        nc+=verify(rates,move)+verify(rates,hard)
        viewy=740 if rid=='R2-01' else 630
        base_top=viewy*13//10
        length=unit(row['length'])
        visual_short=max(0,W-length)/100
        advance=max(0,REQUIRE+HALF_DRAGON-length)/100
        layers=[]
        for i,(group,name,*rate) in enumerate(rates):
            ext=dims(rate,move)
            fixed=dims(rate,hard)
            w=W+sum(ext[:2])
            h=H+sum(ext[2:])
            # How far a connected object slides relative to the playable plane
            # between the two extremes. No safety margin here.
            drift=[round(abs(k-100)*t/100,2) for k,t in zip(rate,(sum(move[:2]),sum(move[2:])))]
            entry=[rid,group,name,rate[0]/100,rate[1]/100,w,h,*ext,W+sum(fixed[:2]),*drift,'四角及轴点']
            surfaces.append(entry)
            layers.append(entry[1:-1])
            for _g,back,*prior in rates[:i]:
                fx,fy=rate
                bx,by=prior
                joins.append([rid,name,back,abs(fx-bx)/100,abs(fy-by)/100,*seam(rate,prior,move),*seam(rate,prior,hard)[:2],
                             '左' if fx>bx else '右' if fx<bx else '无','下' if fy>by else '上' if fy<by else '无'])
        wall=layers[4]
        near=layers[10]
        xmargin=seam([100,100],rates[4][2:],move)[0]
        check=cues[rid]
        cue=[check[k] for k in ('停帧点','遮挡与光源复核','回程或极限复核')]
        entry=[rid,row['region_name'],row['name'],row['length'],row['height'],row['door'],'待测',row['y'],profile,viewy,base_top/100,(base_top-H)/100,
             *move,hard[0],visual_short,advance,wall[4],wall[5],xmargin,near[4],tilt,*cue,row['source'],row['line'],'公式校核，待实机']
        assert len(entry)==len(overview[0])
        overview.append(entry)
        data.append([entry,layers])
    assert len(surfaces)==99*11+1 and len(joins)==99*55+1
    stats={'schema':1,'rooms':len(rooms),'subplanes':len(surfaces)-1,'seam_pairs':len(joins)-1,
           'corner_seam_checks':nc,'lift_checks':rt,'width_short':sum(e[17]>0 for e in overview[1:]),
           'advance_cues':{e[0]:e[18] for e in overview[1:] if e[18]>0},
           'min_door_H':min(float(e[5]) for e in overview[1:]),
           'sheet_most':max((e[5],e[0],e[2]) for e in surfaces[1:]),
           'mount_speed':MAX_SPEED/100,'decision_H':(W/2+A-BUDGET)/100,'dynamic':{}}
    times=motion()
    for hz in (30,60,120):
        for state in ('上鞍','掉头'):
            first=next(e for e in times if e[0]==state and e[1]==hz and e[8])
            stats['dynamic'][state+str(hz)]=dict(zip(('frame','time_s','movement_H'),[first[2],first[3],first[9]]))
    for name,rows in [('rooms.csv',overview),('layers.csv',surfaces),('seams.csv',joins),('G12.csv',anchors),
                        ('motion.csv',[['测试','帧率','帧序','秒','相机缩放','朝前偏移','有效前视H','最速决策秒','满足两秒','满速距离H'],*times])]:
        assert len(set(map(len,rows)))==1
        output[name]=csv_bytes(rows)
    stats['inputs_sha256']={str(p.relative_to(ART)):hashlib.sha256(p.read_bytes()).hexdigest() for p in [SOURCE,CUES]}
    output['summary.json']=(json.dumps(stats,ensure_ascii=False,indent=2)+'\n').encode()
    template=BASE/'review.html.in'
    if template.exists():
        contents=json.dumps(data,ensure_ascii=False,separators=(',',':')).replace('</','<\\/')
        output['index.html']=template.read_text(encoding='utf-8').replace('/*DATA*/[]',contents).encode()
    return output,stats

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--check',action='store_true')
    args=p.parse_args()
    if not __debug__: sys.exit("Use Python without -O; invariants must run.")
    outputs,stats=compile_files()
    for name,contents in outputs.items():
        path=BASE/name
        if args.check:
            if not path.is_file() or path.read_bytes()!=contents: sys.exit("Stale or missing export: "+name)
        else: path.write_bytes(contents)
    print('Verified' if args.check else 'Exported',len(outputs),'files;',stats['rooms'],'rooms;',stats['seam_pairs'],'ordered openings;',stats['corner_seam_checks'],'corner samples.')
