"""Compile canonical scene indexes, the actor register and its offline viewer."""
import argparse
import sys
import xml.etree.ElementTree as ET
from checks import *

def href(path):
    check(path.resolve().is_relative_to(ROOT) and path.is_file(),f'图册链接不存在 {path}')
    return Path(os.path.relpath(path,REGISTER)).as_posix()

def cast_rows(states):
    out={}
    for id_,group,name,h,place,note,keys,refs,actor in tabletxt(BASE/'cast.psv',9):
        check(id_ not in out, '重复角色 '+id_)
        keys,refs=keys.split(),refs.split()
        for k in keys:
            check(k in states,f'名册 {id_} 引用缺失 {k}')
            if actor!='-':check(actor in states[k]['visible'], f'名册 {actor} 未入镜 {k}')
        for ref in refs:read_cite(ref)
        kind='入镜' if actor!='-' else '痕迹' if id_.startswith('C') else '生态参照'
        tones=list(dict.fromkeys(re.findall(r'#[0-9a-fA-F]{6}\b',read_cite(refs[0]))))
        out[id_]=dict(id=id_,name=name,group=group,h=h,place=place,note=note,keys=keys,refs=refs,
                      actor=actor if actor!='-' else None,kind=kind,tones=tones)
    check({r['actor'] for r in out.values()}-{None}=={a for s in states.values() for a in s['visible']},'名册与出镜表不全')
    check({k[:3] for k in out}=={f'C{i:02}' for i in range(1,17)}|{f'B{i:02}' for i in range(1,9)}|{'X01','X02'},'人物与生物编号')
    return out

def gear_rows(states):
    src=list(csv.DictReader((GEAR/'gear.csv').read_text(encoding='utf-8-sig').splitlines()))
    keys={}
    for i,(a,drop,owner,boss,got,use,wedge) in enumerate(zip(SLOTS,
            ('SB05a','SB05b','SB05c','SB05'),('CARE',)*4,('BARTON','AGNES','FITCH','OSWALD'),
            ('SB16','SB18','ARMOR','SB20'),('ASH','A2TEST','A3TEST','A4TEST'),
            ('SB32a','SB32b','SB32c','SB32'))):
        for j,shot in enumerate(('D0','D0','SB04',drop,drop,owner,boss,got,use,'SB31',wedge),1):
            label={'02':'制式结构','03':'松卯特写','05':'离身后的落点','06':'十日间改装','10':'组合前提','11':'任序示例'}.get(f'{j:02}','镜头对应')
            keys[f'{a}.{j:02}']=(shot,f'装{16+j}',label)
    for n,k in enumerate(['D0','SB04','D1','FORGE1','TIP','SB24','SPIKE','REEL','D5'],1):
        keys[f'B-{n:02}']=(k,f'装{73+n}','独立物品' if n==5 else '镜头对应')
    for n,k in enumerate(['SB08','CARE','SB28a','SB28','OLD_PIN1 OLD_PIN2 OLD_PIN3'],1):
        keys[f'P-{n:02}']=(k,f'装{41+n}','旧碎针' if n==5 else '镜头对应')
    keys.update({'F-01':('SB04','装52','音叉生效'),'F-02':('SB31','装53','音叉失效')})
    check(len(src)==len(keys)==60 and {r['id'] for r in src}==set(keys),'器具清单缺项')
    out={}
    xmlids={}
    for row in src:
        i=row['id']
        shot,ref,label=keys[i];ks=shot.split()
        check(all(k in states for k in ks),i+' 跳转')
        check(i in read_cite(ref) or not i.startswith('B-'),i+' 器具依据')
        if i.startswith('B-') and i!='B-05':check(states[shot]['blade']['code']==i,i+' 持刀')
        if i=='B-05':check(i in states[shot]['blade']['tip'],'B-05 布包')
        if i.startswith('A'):
            k=i[:2];idx=int(i[-2:]);part=states[shot]['slots'][k]
            check(part['mode']==[None,'制式穿戴','制式穿戴','松脱仍挂','离身','离身','十日改装','当地使用','改装穿戴','改装穿戴','改装穿戴','楔毁'][idx],i+' 槽位')
            if idx==5:check(part['drop'].startswith(row['room']),i+' 落点')
        file,_,frag=row['path'].partition('#')
        path=GEAR/file
        if path not in xmlids:
            xmlids[path]={node.get('id') for node in ET.parse(path).iter()}
        if frag:check(frag in xmlids[path],row['path'])
        link=href(path)+('#'+frag if frag else '')
        out[i]=dict(id=i,name=row['item'],stage=row['stage'],place=row['room'],note=plain(row['notes']),spec=plain(row['spec']),
                    keys=ks,ref=ref,label=label,url=link)
    check(len(xmlids)==13,'器械分步图版数')
    return out

def package():
    verify_source_hashes()
    states=compile_all();hierarchy(states)
    paths=branch_tests(states);neg=negative_tests(states)
    cast=cast_rows(states);gear=gear_rows(states)
    refs={t for s in states.values() for t in s['sources']}|{t for c in cast.values() for t in c['refs']}|{r['ref'] for r in gear.values()}
    refs.update('图162 图166-170 图178-181 图486 图487 图437-442 图468-479 图400-413 剧60-66 剧104 剧109-115 装151-155 装36-39 装59-68 人195'.split())
    cites={t:read_cite(t) for t in sorted(refs)}
    files={k:dict(name=v.name,url=href(v)) for k,v in SOURCES.items()}
    assets={name[:-4]:href(ROOT/name) for name in IMAGES}
    assets.update({Path(s).stem:href(ROOT/s) for s in STYLES})
    assets.update({k:href(ART/'03_Characters/Atelier'/f'{k}.png') for k in ('SilverBraid','Coppers','AshPlume','BenchHands','CutWing','ColdIron')})
    assets.update({k:href(ART/'00_Art_Bible/Locked_Master/Paintings'/f'{k}.png') for k in ('D1_Wake','D2_Laundry')})
    assets.update({k:href(GEAR/'Plates'/f'{k}.svg') for k in ('B-4','R-1','R-2')})
    assets['audit']=href(ART/'13_Reviews/D_Audit/Recast/复核.html')
    assets['atlas']=href(GEAR/'Atlas.pdf');assets['equipment']=href(GEAR/'index.html')
    names={row['id']:row['name'] for row in ROOMS.values()}
    summary={'nodes':len(states)-len(ALIAS),'aliases':len(ALIAS),'rooms':len(ROOMS),'cast':len(cast),'gear':len(gear),'cases':len(paths),'negatives':neg,'citations':len(cites)}
    # Keep full states in one authority. The offline copy needs no historical event arrays.
    viewstates={k:{f:v for f,v in row.items() if f not in ('before','events','refs','styleRefs')} for k,row in states.items() if k not in ALIAS}
    data=dict(alt=ALIAS,names=names,scenes=viewstates,cast=cast,gear=gear,files=files,assets=assets,cites=cites,summary=summary,
              variants=sorted(set(p[1] for p in paths)),orders=sorted(set(p[0] for p in paths)),after=TRANS)
    return data,states,paths

def fileset(data,states,paths):
    ret={}
    def csvfile(filename,head,rows):
        sio=io.StringIO(newline='')
        wr=csv.writer(sio,lineterminator='\r\n')
        wr.writerow(head)
        for r in rows:
            check(len(head)==len(r),filename+' 列数')
            wr.writerow([' · '.join(map(str,x)) if isinstance(x,(list,tuple)) else x for x in r])
        ret[BASE/filename]='\ufeff'+sio.getvalue()
    def obj(o):return ' | '.join(k+' '+str(v) for k,v in o.items())
    def joined(p):return ' · '.join((p['stage'],'在队' if p['joined'] else '未在队','入镜' if p['visible'] else '画外',p['location'],p['note']))
    def slot(p):return ' · '.join((p['mode'],p['at'],p['trace'],p['skill']))
    ret[BASE/'states.json']=json.dumps(states,ensure_ascii=False,indent=2)+'\n'
    csvfile('timeline.csv','编号 本拍 前件 增量 后续 主房间 关联房间 标题 动作 本拍禁项 镜内 猎人 A1 A2 A3 A4 在身 刀型 刃长H 攻距H 手中铁箍 离手前刃H 中段 锋尖 刃色 领针 随从猫 鹭鹰龙 能力 NPC 建筑机关 W K C 门与捷径 行号 角色原稿 鹭鹰龙补充图 备注'.split(),(
        [k,s.get('aliasOf',k),s['prev'],s['delta'],s['nextNodes'],s['room'],s['rooms'],s['title'],s['action'],s['avoid'],s['visible'],s['hunter'],
         *[slot(p) for p in s['slots'].values()],s['wear'],*[s['blade'][f] for f in ['code','lengthH','reachH','permanentBandsOnHand','detachedH','middle','tip','color']],
         s['pin'],joined(s['cat']),joined(s['mount']),s['abilities'],obj(s['npc']),obj(s['world']),obj(s['W']),obj(s['K']),obj(s['C']),obj(s['links']),s['sources'],s['refs'],s['mount']['designRef'],s['review']]
        for k,s in states.items()))
    csvfile('permutations.csv',['回收顺序','楔毁顺序','穿戴掩码 0 至 4 楔','第几楔熄紫','凡铁刀型'],paths)
    csvfile('cast.csv',['编号','姓名或类别','分组','尺度','常驻与迁入','表演','镜头性质','镜头','依据'],([r[k] for k in 'id name group h place note kind keys refs'.split()] for r in data['cast'].values()))
    template=(BASE/'viewer.html.in').read_text('utf8')
    check(template.count('@@DATA@@')==1,'模板数据标记')
    js=json.dumps(data,ensure_ascii=False,separators=(',',':')).replace('<','\\u003c').replace('\u2028','\\u2028').replace('\u2029','\\u2029')
    ret[REGISTER/'index.html']=template.replace('@@DATA@@',js)
    return ret

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check',action='store_true',help='run the same tests and report stale output without changing files')
    args=parser.parse_args()
    data,states,paths=package()
    outputs=fileset(data,states,paths)
    if args.check:
        stale=[p.name for p,s in outputs.items() if not p.exists() or p.read_bytes()!=s.encode('utf8')]
        check(not stale,'需重新生成 '+', '.join(stale))
    else:
        for p,s in outputs.items():put(p,s)
    print('核验' if args.check else '编译',json.dumps(data['summary'],ensure_ascii=False))
    print('角色册',REGISTER/'index.html')

if __name__=='__main__':main()
