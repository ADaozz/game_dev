"""圣钟城 · 镜头、服装与机关连续性。标准 Python 3.10+，从本目录执行 python3 make.py。"""
from pathlib import Path
import sys,csv,json,html,re,os,math,statistics,itertools
BASE=Path(__file__).resolve().parent
ART=BASE.parents[1]
ROOT=ART.parent
def sub(n):
    return next(ART.glob(f'{int(n):02}_*'))/'Continuity'
def src(n):
    return next(sub(n).parent.glob('*.md')).read_text(encoding='utf-8-sig')
def put(path,s):
    path.parent.mkdir(parents=True,exist_ok=True)
    if not path.exists() or path.read_text(encoding='utf-8')!=s:
        path.write_text(s,encoding='utf-8')
def save_json(path,data):
    put(path,json.dumps(data,ensure_ascii=False,indent=2)+'\n')
def save_csv(path,header,rows):
    import io
    sio=io.StringIO()
    wr=csv.writer(sio)
    wr.writerow(header)
    for r in rows:
        if isinstance(r,dict):r=list(r.values())
        assert len(r)==len(header),(len(r),len(header),r)
        wr.writerow([(' · '.join(map(str,x)) if isinstance(x,list) else x) for x in r])
    put(path,'\ufeff'+sio.getvalue())
def tabletxt(path,ncol=None):
    out=[]
    for i,s in enumerate(path.read_text(encoding='utf8').splitlines(),1):
        if not s.strip() or s.startswith('#'):continue
        r=s.split('|')
        if ncol:assert len(r)==ncol,(path,i,ncol,len(r))
        out.append(r)
    return out
ROOMS={int(r['number']):r for r in json.loads((ART/'14_Production_Manifest/Spatial/rooms.json').read_text())}
assert len(ROOMS)==220
def idof(n):return ROOMS[int(n)]['id']
def ridlist(ns):return [idof(n) for n in ns]
def roomkey(n):return idof(n)+' '+ROOMS[int(n)]['name']
def roomnums(s):
    res=[]
    for n in s.split():
        l=n.split('-')
        res.extend(range(int(l[0]),int(l[-1])+1))
    assert all(x in ROOMS for x in res),res
    return list(dict.fromkeys(res))
def plain(t):return re.sub(r'(\*\*|\x60|</?[^>]+>)','',t).strip().replace('；','。')
def esc(s):return html.escape(str(s),quote=True)
def words(t):return re.sub(r'\s+',' ',str(t)).strip()
def relpath(p):return Path(p).relative_to(ART).as_posix()
def direct(p,there):return os.path.relpath(p,there)
def by_number(a):return int(a[1:].replace('-',''))
def mixclip(s,n=80):return s[:n]+('…' if len(s)>n else '')
WS=['W_ExhaustCooled','W_CisternDrained','W_BridgeGateBroken','W_ArchiveDarkened','W_BoilerPressurized','W_CounterweightFreed','W_BelfryBrakeReleased','W_OldMineWallBroken']
KS=['K_SawDomeChains','K_ReadLiftBlueprint','K_KnowNeedleRule','K_ReadCutTheRope']
CS=['C_BladeStage','C_CatJoined','C_MountStage']
ARTIFACTS={n:f'A{n}' for n in range(1,5)}
for i in [3,4,5,7,8,12,14]:sub(i).mkdir(parents=True,exist_ok=True)

