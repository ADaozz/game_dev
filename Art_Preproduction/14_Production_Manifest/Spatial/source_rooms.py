"""Extract source-room rows without changing thresholds or stage keys. Run with Python 3.10+."""
from pathlib import Path
from collections import Counter
import csv,json,re

HERE = Path(__file__).resolve().parent
ART = HERE.parents[1]
REG = ART/'02_Regions'
NUM = re.compile(r'[+-]?\d+(?:\.\d+)?')
COUNT = ((4,10,0),(11,11,4),(18,10,8),(11,24,3),(21,11,6),(21,11,4),(8,22,2))
GROWTH = (18,18,26,34,28,36,24,22,14)

def numeric(v):
    return float(v) if '.' in v else int(v)

def rid(i):
    i=int(i)
    return f'R{i//100}-{i%100:02d}'

def source_rooms():
    rooms={}
    for i,f in enumerate(sorted(REG.glob('0*/*_Art_Design.md')),1):
        layer=(None,1+1,1,0,0,-1,-2,-3)[i]
        for line,text in enumerate(f.read_text(encoding='utf8').splitlines(),1):
            if not re.match(r'^\| \*\*(R[1-7]-|[1-7])\d\d\*\*',text):
                continue
            cells=[x.strip().replace('**','').replace('`','') for x in text.split('|')[1:-1]]
            num,step,zone,name,position,envelope,form,*rest=cells
            n=int(num.replace('R','').replace('-',''))
            assert n//100==i and n not in rooms
            stage,body=re.search(r'[0-8][CDF]',step)[0]
            x,y,z=map(numeric,NUM.findall(position))
            length,height,depth,door=map(numeric,NUM.findall(envelope))
            rooms[n]=dict(
              id=rid(n),number=n,region=i,region_name=f.parent.name.split('_',1)[-1],
              layer=layer,area=zone,name=name,stage=int(stage),scale=body,
              x=x,y=y,z=z,length=length,height=height,depth=depth,door=door,
              form=form.split(' / ')[0],keys=form.partition(' / ')[2],
              original_use=rest[0] if len(rest)>1 else '',note=rest[-1],
              source=f.relative_to(ART).as_posix(),line=line)
    for i,bodies in enumerate(COUNT,1):
        reg=[room for n,room in rooms.items() if n//100==i]
        assert [r['number'] for r in reg]==list(range(100*i+1,100*i+sum(bodies)+1))
        assert [sum(r['scale']==k for r in reg) for k in 'FDC']==list(bodies)
    assert [sum(r['stage']==i for r in rooms.values()) for i in range(9)]==list(GROWTH)
    return rooms

def save(name,rows):
    rows=list(rows)
    (HERE/(name+'.json')).write_text(json.dumps(rows,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
    with (HERE/(name+'.csv')).open('w',encoding='utf-8-sig',newline='') as io:
        out=csv.DictWriter(io, fieldnames=rows[0])
        out.writeheader()
        out.writerows(rows)

if __name__=='__main__':
    r=source_rooms()
    save('rooms',r.values())
    print(len(r),'source rooms',Counter(k['scale'] for k in r.values()))
