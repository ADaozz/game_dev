from area import *
from audit import orders
from html import escape
def build():
    rooms={}
    for m,r in R.items():
        a={k:r[k] for k in ('id','region','region_name','caption','stage','scale','x','y','z','length','height','depth','door')}
        a['group']=N[m];a['groupName']=B[N[m]].title
        f=next(regdir(m//100).glob('E0'+N[m]+'_*.svg'))
        a['sheet']='../../'+f.relative_to(ROOT).as_posix()
        a['file']=a['sheet'].rsplit('/',1)[0]+'/Room/'+rid(m)+'.svg'
        a['phase']={l:[] for l in ['X','Z']}
        rooms[m]=a
    W,H=1110,645
    for i in range(1,8):
        ns=nums(str(i))
        for top in (False,True):
            t=2 if top else 1
            x=[xyz(m)[0] for m in ns];y=[xyz(m)[t] for m in ns]
            sx,sy=(W-162)/max(1,max(x)-min(x)),(H-112)/max(1,max(y)-min(y))
            pos={m:(81+(xyz(m)[0]-min(x))*sx,56+(max(y)-xyz(m)[t])*sy) for m in ns}
            labels=labellayout(pos,8,10,W-8,H-10,64,34)
            for m in ns:rooms[m]['phase']['Z' if top else 'X']=[round(t,1) for t in (*pos[m],*labels[m])]
    replay={k:[] for k in ['基准']}
    with (DATA/'replays.csv').open(encoding='utf-8-sig') as f:
        for e in csv.DictReader(f):
            replay.setdefault(e['顺序'],[]).append([e['操作'],e['写入'],int(e['触发房'].replace('R','').replace('-','')),int(e['当前可达'])])
    offs=[];s=0
    for words in STAGES:
        s+=len(words.split());offs.append(s)
    obj={'room':rooms,'routes':[dict(n=i+1,a=l.a,b=l.b,bi=l.direction=='=',req=l.need,ref=l.ref,kind=l.tag,msg=l.expression) for i,l in enumerate(L) if l.tag!='Q'],'orders':replay,'offsets':offs,'labels':STAGENAMES,'tags':TAGS}
    s=(SURVEY/'tools/viewer.html').read_text(encoding='utf8')
    s=s.replace('/*DATA*/',json.dumps(obj,ensure_ascii=False,separators=(',',':')))
    (SURVEY/'220房_通路检视.html').write_text(s,encoding='utf8')
if __name__=='__main__':build()
