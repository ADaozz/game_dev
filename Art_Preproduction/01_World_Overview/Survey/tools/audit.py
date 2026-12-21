"""有向拓扑验证，输出可复盘的路径与状态表。立体碰撞仍需引擎试走。"""
from survey import *

def legal_replay(events):
    f=frozenset(); current=201; legs=[]
    for token in events:
        e=EVENT[token]
        assert permits(e.need,f),(token,e.need,f)
        ls=route(f,current,e.n)
        assert ls,(token,current,e.n,sorted(f))
        old=stable(f)
        f|=e.addset()
        new=stable(f)
        assert e.n in new
        assert not (old-new)-WET
        legs.append((e.n,e.action,e.add,ls,len(new),len(new-old),len(old-new)))
        current=e.n
    return f,legs

def orders():
    for order in itertools.permutations([2,3,4]):
        steps='DOME CAT ORG B1 LIB A1 EAST SOUTH ARCH ROPE'.split()
        branched=set()
        for n in order:
            branched.add(n)
            if n==2:steps+=['A2','TIP','B2']
            if n==3:steps+=['A3','GATE','LIFT','PLATE','STEAM']
            if n==4:steps+=['A4','NEEDLE']
            if n in (2,3) and 'M1' not in steps:steps+=['M1']
            if 2 in branched and 3 in branched and 'FREE' not in steps:steps+=['FREE']
            if 3 in branched and 4 in branched and 'M2' not in steps:steps+=['M2','MINE','SHELF','BRAKE']
        steps+=['BRIDGE','ARM','BOARD']
        f,legs=legal_replay(steps)
        assert len(stable(f))==220
        lost=sum(i[-1] for i in legs)
        assert lost==(4 if order.index(2)<order.index(3) else 0)
        yield order,legs

def summaries():
    seen=set();now=set();edges=set()
    for k,f in enumerate(states()):
        nodes=stable(f)
        first=nodes-seen
        old=(nodes-now)&seen
        lost=now-nodes
        assert len(nodes)==EXPECTED[k]
        assert first=={n for n,r in R.items() if r['stage']==k}
        assert set(old)==(set(WET) if k==7 else set())
        assert set(lost)==(set(WET) if k==3 else set())
        arcs=active_edges(f,nodes)
        yield dict(k=k,stage=STAGENAMES[k],f=sorted(f),room_count=len(nodes),initial=sorted(first),recovered=sorted(old),lost=sorted(lost),added_dirs=len(arcs-edges),lost_dirs=len(edges-arcs),arcs=len(arcs),returnable=len(reachable(f,True)&nodes))
        seen|=nodes;now=nodes;edges=arcs
    assert seen==set(R)

def static():
    assert [r['id'] for r in R.values()]==[rid(n) for n in sorted(R)]
    scale=collections.Counter((n//100,r['scale']) for n,r in R.items())
    for i,v in enumerate(SCALES,1):assert tuple(scale[i,m] for m in 'FDC')==v
    for n,r in R.items():
        d=r['door']
        assert {'F':1.5<=d<=2.2,'D':d>=3.0,'C':.38<=d<=.48}[r['scale']],(n,d)
        assert r['height']>=d
    assert {item for l in L for item in l.ref.split('/') if item!='-'}=={f'G{i:02}' for i in range(1,13)}|{f'S{i:02}' for i in range(1,7)}
    for l in L:
        if 'C' in (R[l.a]['scale'],R[l.b]['scale']):assert l.tag=='C'
    for k,f in enumerate(states()):
        dup=collections.Counter(pair for l in accessible(f) for pair in l.pairs())
        assert all(v==1 for v in dup.values()),[(a,b) for (a,b),v in dup.items() if v>1]
    # 龙道无隐含狭门
    for l in L:
        if l.tag=='M':
            assert R[l.a]['scale']==R[l.b]['scale']=='D'
        if l.tag=='C':
            assert 'CAT' in l.need
    for n in (101,201,216,214,527,530,630):
        assert xyz(n)[::2]==(0.,0.),n
    assert dist(402,210)==12 and dist(732,305)==72
    assert xyz(703)[::2]==xyz(629)[::2]==xyz(705)[::2]==(17.,4.)
    # 叙事顺序，首行必经裂墙
    g=adj(set());del g[304]
    assert 309 not in explore(g)
    assert 114 not in reachable(set())
    f=list(states())[-1]
    assert route(f,201,101)==[201,101]
    for key in ('FREE','BRAKE','STEAM'):
        assert 101 not in reachable(f-{key})
    m=adj(list(states())[4],only={'M'})
    assert {705,711,709,710,606,414,330,331,332,422}-{705} <=set(explore(m,708))

def distinct_orders():
    """枚举可达图变化的事件集，同图同门等价合并。独立检查无卡死。"""
    # EAST 与 SOUTH 取得必须有 A1，开门后可达方向与 A1 完全等价。
    ignore={'MID','B1','B2','DOME','EAST','SOUTH','ROPE','BLUE','TIP'}
    deps=[e for e in E if e.tag not in ignore]
    todo=[frozenset()]; cache={todo[0]};tested=0;terminal=0
    for f in todo:
        nodes=stable(f)
        if 'M2' in f: assert {'M1','A3','A4'}<=f
        if 'GATE' not in f:assert 429 not in nodes
        if 'M1' not in f:assert 713 not in nodes
        if 'A4' not in f:assert 725 not in nodes
        if not {'A3','A4','M1'}<=f:assert 726 not in nodes
        if 'M2' not in f:assert 216 not in nodes
        if 'LIFT' in f: assert 214 in nodes and 'A3' in f
        if 'FREE' in f:assert {'A2','A3'}<=f
        if 'SHELF' in f:assert {'MINE','M2'}<=f
        if 'A1' in f: assert {407,508,511} & nodes
        if 'BOARD' in f:
            assert {'NEEDLE','BLUE','A1','A2','A3','A4','M2','CAT','STEAM','FREE','BRAKE'}<=f
            assert 114 in nodes
        else: assert 101 not in nodes
        if wet(f):
            assert not (nodes&WET)
            assert 605 in nodes and route(f,605,201)
        if 'STEAM' in f:assert WET<=nodes
        extended=0
        for e in deps:
            if e.tag in f or e.n not in nodes or not permits(e.need,f):continue
            extended+=1;tested+=1
            t=f|e.addset()
            if t not in cache:cache.add(t);todo.append(t)
        if not extended:
            terminal+=1
            assert len(nodes)==220
    return len(todo),tested,terminal

def go():
    static()
    basesteps=' '.join(STAGES).split()
    f,legs=legal_replay(basesteps)
    rows=list(summaries())
    permutations=list(orders())
    tests=distinct_orders()
    used=[n for n in R if any(n==e.n for e in E)]
    print('表',len(R),'边',len(L),'状态事件',len(E),'落点',len(used),'试算',tests)
    print('可达', [r['room_count'] for r in rows])
    print('有向', [r['arcs'] for r in rows])
    print('新增', [r['added_dirs'] for r in rows])
    print('减向', [r['lost_dirs'] for r in rows])
    print('六条首重组完成后暂淹', [(''.join(str(i) for i in o),sum(row[-1] for row in sequence)) for o,sequence in permutations])
    base=list(states())
    records=[]
    for i,l in enumerate(L,1):
        times=[]
        for k,f in enumerate(base):
            if l.tag=='Q':break
            if l in accessible(f) and l.a in reachable(f):times.append(str(k))
        records.append([f'X{i:03d}',rid(l.a),name(l.a),'↔' if l.direction=='=' else '→',rid(l.b),name(l.b),TAGS[l.tag],l.ref,l.need,' '.join(times) or '演出',f'{dist(l.a,l.b):.3f}',l.expression])
    write_csv('routes.csv',['边号','起点','起房','方向','终点','终房','通行类型','路口','必要条件','基准可达阶段','门槛直距H','空间连接'],records)
    write_csv('replays.csv',['顺序','序号','触发房','操作','写入','当前可达','增加或恢复','暂失','最少经过的房间','经过门数'],[
        [k,s,rid(n),act,add,c,more,lost,'→'.join(map(rid,path)),len(path)-1]
        for k,seq in [('基准',legs)]+[(' '.join(f'A{i}' for i in o),se) for o,se in permutations]
        for s,(n,act,add,path,c,more,lost) in enumerate(seq,1)])
    tojson(DATA/'audit.json',dict(checks=dict(rooms_sha256=hashlib.sha256(ROOMS.read_bytes()).hexdigest(),survey_edges=len(L),cutscene_edges=sum(l.tag=='Q' for l in L),reachable_flag_sets=tests[0],event_transitions=tests[1],saturated_sets=tests[2],max_room_count=220,code='tools/audit.py'),stages=rows))
if __name__=='__main__':go()
