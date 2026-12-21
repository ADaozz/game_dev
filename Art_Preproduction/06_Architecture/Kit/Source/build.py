#!/usr/bin/env python3
"""Regenerate the construction atlas from the shared geographic and narrative data."""
import sys,json,csv,collections,xml.etree.ElementTree as ET
from pathlib import Path
from atelier import *
import landmarks as lm
from joints import node
from render import execute
SRC=Path(__file__).resolve().parent
KIT=SRC.parent
ART=KIT.parents[1]
PL=KIT/'Plates'
PL.mkdir(exist_ok=True)
def table(path):return [v.split('|') for v in path.read_text(encoding='utf-8').splitlines() if v and not v.startswith('#')]
def unpack(s):
 out=[]
 for a in s.split(','):
  p=a.split('-');out.extend(str(n) for n in range(int(p[0]),int(p[-1])+1))
 return out
rows={r['number']:r for r in csv.DictReader((ART/'14_Production_Manifest/Spatial/rooms.csv').open(encoding='utf-8-sig'))}
states=json.loads((ART/'14_Production_Manifest/Continuity/states.json').read_text())
areas={i:data for i,*data in table(ART/'01_World_Overview/Survey/data/blocks.txt')}
catalog=table(SRC/'joints.txt')
assert len(areas)==len(catalog)==29 and list(areas)==[r[0] for r in catalog]
allNos=[n for a in areas.values() for n in unpack(a[1])]
assert len(allNos)==len(set(allNos))==len(rows)==220 and set(allNos)==set(rows)
def clip(label,w,h):
 return f'<defs><clipPath id="{label}" clipPathUnits="userSpaceOnUse"><rect width="{w}" height="{h}"/></clipPath></defs>'
def sliced(label,b):return f'<g clip-path="url(#{label})">{b}</g>'
def labels(x,y,w,name,s1,alt,s2):
 out=sub(x,y,name)+ln(x+153,y-8,x+w,y-8,I,1)
 for n,s in enumerate([s1,s2]):
  lines=wrap(s,int((w-10)/18))
  assert len(lines)<=3,(s,len(lines),w)
  if n:out+=tx(x,y+136,alt,17,G)
  for j,l in enumerate(lines):out+=tx(x,y+33+133*n+27*j,l,18,P)
 return out
def front(row,page):
 i,n,st,pix,kind,jname,cap,insert,root,fit,trace=row
 title,rooms,pts,physics,access,evo,near=areas[i]
 assert n in unpack(rooms)
 r=rows[n];state=states[st];cx,cy,h=map(float,pix.split())
 stamp='同拍离镜' if r['id'] not in state['rooms'] else '局部剖切'
 scope=f"{r['id']}  {r['name']}    ·    {stamp}    /    {st}  {state['title']}"
 b=lm.register(i[0])+clip('cutline',1200,560)+clip('focus',348,217)
 b+=frame(title,'06     /     '+i,scope,'分区房号　'+rooms+'　　　　关联房　'+near+'　　　　红白尺 1 H　·　分层正投影　·　接合构造为美术提案','SAINT BELL    /    ARCHITECTURE      ·      '+r['region_name'],f'PLATE    {page:02}')
 b+=bigpanel(48,170,1200,560)+bigpanel(1277,170,475,560)
 layers=lm.drawing(i)
 assert len(layers)==4
 cut=g(''.join(g(a,name=name) for name,a in zip(['surround','support','floor','fittings'],layers)),name='front')
 # Ring brackets mark the authentic location of the magnified inset.
 k=2.55 if i!='1B' else 3.15
 focus=g(p('M-62 -23V-36H-49 M49 -36H62V-23 M-62 23V36H-49 M49 36H62V23',N,L,2),cx,cy,2.55/k,name='locator')
 b+=g(sliced('cutline',cut+focus),48,170)
 b+=g(node(row),1277,170,name='assembly')
 b+=sub(48,778,'节点放大',19)+tx(396,778,'× '+q(k),18,L,fe,'end')
 b+=bigpanel(48,799,348,217)
 b+=g(sliced('focus',lm.use('front',174-cx*k,108.5-cy*k,k)),48,799,name='inset')
 b+=labels(426,778,411,'结构与边界',physics,'通行方向',access)
 b+=labels(865,778,419,'结合与替换' if kind!='bone' else '断层与叠压',fit,'表面痕迹',trace)
 b+=labels(1315,778,437,'回访与条件',evo,'本图适用范围','局部定在 '+st+'。区内不同标高可压叠。西在左，东在右。分区路径和回访文字涵盖其他阶段。')
 return svg(b)
def publish(code,s):
 t=ET.fromstring(s)
 ids=[el.attrib['id'] for el in t.iter() if 'id' in el.attrib]
 dup=[key for key,v in collections.Counter(ids).items() if v>1]
 assert not dup,(code,dup)
 links=set(re.findall(r'url\(#([^\)]+)\)|xlink:href="#([^"]+)"',s))
 assert not {x or y for x,y in links}-set(ids),(code,{x or y for x,y in links}-set(ids))
 (PL/(code+'.svg')).write_text(s)
 return str(PL/(code+'.svg'))
def main():
 files=[];manifest=[];roomindex=[];index=[]
 for page,row in enumerate(catalog,1):
  i,n,st,pix,kind,jname,cap,insert,root,fit,trace=row
  title,rooms,pts,physics,access,evo,near=areas[i]
  r=rows[n]; v=states[st]; fp='Plates/'+i+'.svg'
  files.append(publish(i,front(row,page)))
  manifest.append(dict(编号=i,区域=r['region_name'],分区=title,房间=rooms,样板房=r['id'],房名=r['name'],时相=st,事件=v['title'],事件房=v['room'],镜内=r['id'] in v['rooms'],接口=kind,节点=jname,面层=cap,接件=insert,基材=root,装配=fit,老化=trace,结构=physics,通行=access,回访=evo,来源=r['source']+'#L'+r['line'],图版=fp))
  names=[]
  for num in unpack(rooms):
   a=rows[num];names.append(a['id']+' '+a['name'])
   roomindex.append(dict(房号=a['id'],房名=a['name'],图号=i,分区=title,图中主节点=n==num,图内时相=st,空间原型=a['form'],原用途=a['original_use'],交互=a['keys'],来源=a['source']+'#L'+a['line'],图版=fp))
  index.append((i,title,' · '.join(names),fp,[('接合',jname+'　'+root+' → '+insert+' → '+cap),('时相',st+'　'+v['title']+'　'+v['room']),('主节点',r['id']+'　'+r['name']),('图号',i)]))
 writecsv(KIT/'Modules.csv',manifest);writecsv(KIT/'Rooms.csv',sorted(roomindex,key=lambda z:z['房号']))
 try:
  from sections import specials
 except ModuleNotFoundError:specials=None
 if specials:
  for code,title,extra,s,pairs in specials():
   files.append(publish(code,s))
   index.append((code,title,extra,'Plates/'+code+'.svg',pairs))
 try:
  from reader import website
 except ModuleNotFoundError:website=None
 if website: website(KIT,index)
 else: make_index(KIT/'index.html','圣钟城 · 建筑构件',index,'Modules.csv')
 if '--no-pdf' not in sys.argv: execute(files,str(KIT/'Atlas.pdf'),width=1260)
 print(f'{len(files)} plates, {len(manifest)} assemblies, {len(roomindex)} rooms',flush=True)
if __name__=='__main__':main()
