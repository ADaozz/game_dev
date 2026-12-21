"""圣钟城世界接驳数据。Python 3.10+，只读参考表，无第三方库。"""
from pathlib import Path
import csv, math, json, itertools, collections, hashlib
from dataclasses import dataclass
from functools import lru_cache
SURVEY=Path(__file__).resolve().parents[1]
ROOT=SURVEY.parents[1]
DATA=SURVEY/'data'
ROOMS=ROOT/'14_Production_Manifest/Spatial/rooms.csv'
def getrooms():
    rooms={}
    with ROOMS.open(encoding='utf-8-sig',newline='') as f:
        for r in csv.DictReader(f):
            for k in ['number','stage','region','layer']: r[k]=int(r[k])
            for k in ['x','y','z','length','height','depth','door']: r[k]=float(r[k])
            n=r['number']
            assert n not in rooms
            assert r['id']==f'R{n//100}-{n%100:02d}'
            r['caption']={513:'锋尖沉砂斗'}.get(n, r['name'])
            rooms[n]=r
    assert len(rooms)==220
    return rooms
R=getrooms()
def xyz(n):
    return tuple(R[n][k] for k in ('x','y','z'))
def dist(a,b): return math.dist(xyz(a),xyz(b))
def rid(n): return R[n]['id']
def name(n): return R[n]['caption']
def fmt(x):
    return f'{x:g}'.replace('-','−')
def at(n):
    return '  '.join(map(fmt,xyz(n)))
def lines(file,n):
    for i,line in enumerate((DATA/file).read_text(encoding='utf8').splitlines(),1):
        if not line or line.startswith('#'): continue
        row=line.split(None,n-1)
        if len(row)!=n: raise ValueError((i,row))
        yield row
@dataclass(frozen=True,slots=True)
class Link:
    tag:str; direction:str; need:str; ref:str; a:int; b:int; expression:str
    @property
    def label(self): return f'{self.a}{"↔" if self.direction=="=" else "→"}{self.b}'
    def pairs(self):
        yield self.a,self.b
        if self.direction=='=': yield self.b,self.a
@dataclass(frozen=True,slots=True)
class Event:
    n:int; need:str; add:str; key:str; action:str
    def addset(self): return frozenset(self.add.split('+'))
    @property
    def tag(self): return self.add.split('+')[0]
def links():
    for tag,d,need,ref,numbers,action in lines('links.txt',6):
        assert tag in 'WBCMSTUQ' and d in '=>'
        ids=list(map(int,numbers.split(',')))
        for a,b in zip(ids,ids[1:]):
            assert a in R and b in R and a!=b
            yield Link(tag,d,need,ref,a,b,action)
L=list(links())
E=[Event(int(n),need,add,key,action) for n,need,add,key,action in lines('events.txt',5)]
FLAGS=frozenset.union(*(e.addset() for e in E))
EVENT={e.tag:e for e in E}
WET=frozenset(range(601,605))
STAGES=[
    'DOME',
    'CAT B1 ORG LIB',
    'A1 EAST SOUTH ARCH ROPE',
    'A2 TIP B2',
    'M1',
    'A3 GATE BRIDGE LIFT PLATE FREE ARM',
    'A4 BLUE NEEDLE',
    'M2 MINE SHELF STEAM BRAKE',
    'BOARD'
]
EXPECTED=(18,36,62,92,120,156,180,206,220)
SCALES=((4,10,0),(11,11,4),(18,10,8),(11,24,3),(21,11,6),(21,11,4),(8,22,2))
STAGENAMES=['苏醒','随从猫','披风','绞筒','龙初逢','棘肩','骨鞘','龙复翼','升井']
TAGS={'W':'主干','B':'支巷','C':'猫道','M':'龙道','S':'折返','T':'教学','U':'终局','Q':'演出'}
@lru_cache(None)
def clauses(expr):
    def clause(branch):
        p,q=set(),set()
        for item in branch.split('+'):
            if item=='-': continue
            if item.startswith('!'): q.add(item[1:])
            else: p.add(item)
        assert (p|q)<=FLAGS, (expr,p|q)
        return p,q
    return tuple(clause(branch) for branch in expr.split('|'))
def permits(expr,flags):
    return expr=='-' or any(p<=flags and q.isdisjoint(flags) for p,q in clauses(expr))
def wet(flags):return 'DRAIN' in flags and 'STEAM' not in flags
def accessible(flags):
    deny=WET if wet(flags) else frozenset()
    for link in L:
        if link.tag=='Q' or link.a in deny or link.b in deny:continue
        if permits(link.need,flags):yield link
def adj(flags,reverse=False,only=None):
    g=collections.defaultdict(list)
    for link in accessible(flags):
        if only and link.tag not in only: continue
        for a,b in link.pairs():
            if reverse:a,b=b,a
            g[a].append(b)
    return g
def explore(g, start=201):
    seen={start:None}; queue=[start]
    for a in queue:
        for b in g.get(a,[]):
            if b not in seen: seen[b]=a;queue.append(b)
    return seen
def route(flags,a,b):
    seen=explore(adj(flags),a)
    if b not in seen:return None
    path=[b]
    while path[-1]!=a: path.append(seen[path[-1]])
    return path[::-1]
def reachable(flags,reverse=False):
    return set(explore(adj(flags,reverse)))
def active_edges(flags,nodes):
    return {(a,b) for l in accessible(flags) for a,b in l.pairs() if a in nodes}
def states():
    f=frozenset()
    for words in STAGES:
        for word in words.split():f|=EVENT[word].addset()
        yield f
def stable(flags):
    nodes=reachable(flags)
    assert not nodes-reachable(flags,True), ('无返程房',nodes-reachable(flags,True),flags)
    return nodes
def write_csv(file,headers,rows):
    p=DATA/file
    with p.open('w',encoding='utf-8-sig',newline='') as f:
        w=csv.writer(f);w.writerow(headers);w.writerows(rows)
def tojson(path,obj,indent=2):
    path.write_text(json.dumps(obj,indent=indent,ensure_ascii=False)+'\n',encoding='utf8')
if __name__=='__main__':
    for i,f in enumerate(states()):
        rn=reachable(f)
        should={n for n,r in R.items() if r['stage']<=i}-(WET if wet(f) else set())
        print(i, len(rn),'少',sorted(should-rn),'多',sorted(rn-should),'困',sorted(rn-reachable(f,True)))
    print('房',len(R),'边',len(L),'事',len(E))
