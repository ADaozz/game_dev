"""Validate saved-shot histories and endpoint contracts without certifying any rendered image."""
import copy
from itertools import permutations
from model import *

# Keep one set of image fingerprints, including the user's explicit mount selection.
references = {r['id']:r for r in json.loads((BASE.parent/'references.json').read_text('utf8'))['files']}
REF_HASH = {'Art_Preproduction/'+r['file']:r['sha256'] for r in references.values() if 'paint' in r['role']}
check(set(REF_HASH)==set(STYLES),'D3-D5 风格依据不齐')
check(references['D4']['role']=='paint+mount' and references['D4']['userImage']==1,'鹭鹰龙补充图一身份错误')
# Validate event prerequisites alone. The order inside a branch is prescribed, the branch order is free.
PREREQ={}
for seq in [
    'START LOCK BREAK LOSS1 LOSS2 LOSS3 LOSS4 BITE CATLOST BIRDLOST KICK SCAR HOLE CARE WAKE DOME SHARD MID CAT ORG A1 COOL EXODUS MINERS',
    'MID B1 B2 SPIKE REEL', 'A1 SOUTH A2 DRAIN SIDE', 'SOUTH ROPE', 'DRAIN TIP B2',
    'A1 EAST A3 GATE BRIDGE','GATE ARM ROOF3 BRAKE','M2 ROOF3','M2 ROOF4 BRAKE',
    'CAT LIB ARCH A4 DARK SCRIBE NEEDLE','A1 ARCH','DARK BLUE','A4 HIDDEN',
    'A3 PLATE','A3 LIFT','A3 STEAM', 'A1 STEAM','A2 FREE','A3 FREE','A2 ARM',
    'TOES BELT M1 LEAVE','M1 SOLID CORE M2 MINE SHELF','A4 SOLID','A3 CORE',
    'A4 BRAKE','M2 BRAKE','STEAM GATHER UNPIN PIN BOARD TOP FAIL WALL',
    'FREE GATHER','BRAKE GATHER','NEEDLE UNPIN','B2 FAIL',
    'P3 TOUCH END1 OUT1','TOUCH END2 OUT2',
    *(f'WALL W{i} P3' for i in range(1,5))
]:
    items=seq.split()
    PREREQ.setdefault(items[0],set())
    for prev,event in zip(items,items[1:]):PREREQ.setdefault(event,set()).add(prev)
# Either roof entrance is sufficient.
PREREQ['BRAKE']-={'ROOF3','ROOF4'}
ROOM_PRIMARY=dict(zip(('A1','A2','A3','A4','B1','B2','TIP','M1','M2','STEAM','FREE','BRAKE','GATE','MINE','SHELF','PIN','PLATE','ARM'),
                      (323,508,407,511,202,202,513,705,726,630,530,226,423,731,305,201,629,429)))
ALIASES={
    'D0':('SB01',114,15,'B-01','原装',True,True,True,()),
    'D1':('SB13',201,0,'B-03','M0',False,False,False,()),
    'D2':('RETURN',303,1,'B-04','M0',True,True,False,(0,)),
    'D3':('BFIRST',402,5,'B-04','M0',True,True,False,(0,2)),
    'D4':('SB21',705,3,'B-04','M0',True,True,True,(0,1)),
    'D5':('SB33a',114,0,'B-09','M2',True,True,True,tuple(range(8)))}
BLADE= {
'B-01':(1.35,1.85,0),'B-02':(.67,.95,0),'B-03':(.67,.95,0),'B-04':(1.02,1.4,1),
'B-06':(1.35,1.85,2),'B-07':(.67,.95,2),'B-08':(1.35,1.85,2),'B-09':(1.35,1.85,2)}
FAST_IMAGES={f'Art_Preproduction/00_Art_Bible/Trials/D{i}.png' for i in (3,4,5)}
def history(events):
    check(events and events[0]=='START','序章缺失')
    have=set()
    for item in events:
        check(item in PREREQ,f'未定义事件 {item}')
        check(item not in have,f'事件重复 {item}')
        check(PREREQ[item]<=have,f'{item} 未满足 {sorted(PREREQ[item]-have)}')
        if item=='TOES':check(have&{'DRAIN','PLATE'},'两条冷窑浅路均未开')
        if item=='BRAKE':check(have&{'ROOF3','ROOF4'},'未登顶，不能解除北钟楼')
        if item=='END1':check('END2' not in have,'两个结局不可并存')
        if item=='END2':check('END1' not in have,'两个结局不可并存')
        if item=='FAIL':check('SPIKE' not in have or 'REEL' in have,'P1 刀刃尚在外')
        have.add(item)

def snapshot(s,full=True):
    k=s['id']; E=s['events']; V=s['visible']; worn=s['wear']; b=s['blade']; d=s['mount']; c=s['cat']
    # Enforce the source facts separately from the scene-description generator.
    history(E)
    check(s['room']==s['rooms'][0] and len(s['rooms'])==len(set(s['rooms'])),f'{k} 房间')
    check(all(r in {v['id'] for v in ROOMS.values()} for r in s['rooms']),f'{k} 房号')
    for e in s['delta']:
        if e in ROOM_PRIMARY:check(idof(ROOM_PRIMARY[e]) in s['rooms'],f'{k} 的 {e} 房间')
    check(s['styleRefs']==STYLES and set(s['styleRefs'])==FAST_IMAGES,f'{k} D 引用')
    check(s['events']==s['before']+s['delta'],f'{k} 事件增量')
    for token in s['sources']:read_cite(token)
    active=[a for i,a in enumerate(SLOTS,1) if (f'LOSS{i}' not in E or a in E) and f'W{i}' not in E]
    check(worn==active and s['mask']==sum(2**(int(a[1])-1) for a in active),f'{k} 槽位')
    for i,a in enumerate(SLOTS,1):
        data=s['slots'][a]
        check((data['mode']=='楔毁')==(f'W{i}' in E),f'{k} 楔毁 {a}')
        check((data['mode']=='改装穿戴')==(a in E and f'W{i}' not in E),f'{k} 回收 {a}')
        check(data['body']==SLOTS[a],f'{k} 解剖侧 {a}')
        if 'BREAK' in E and f'LOSS{i}' not in E:check(data['mode']=='松脱仍挂',f'{k} 松卯 {a}')
        if f'W{i}' in E:check(data['skill']==TRANS[a],f'{k} 楔后按键 {a}')
    check('及腰' in s['hunter'],f'{k} 发长')
    check((b['lengthH'],b['reachH'],b['bands'])==BLADE[b['code']],f'{k} 刃长或铁箍')
    check(('W4' in E)==(b['code']=='B-09'),f'{k} 熄紫')
    check((b['code']=='B-07')==('SPIKE' in E and 'REEL' not in E),f'{k} 脱榫')
    check((b['code']=='B-08')==(E[-1]=='REEL'),f'{k} 收回')
    check((b['code']=='B-01')==('BREAK' not in E),f'{k} 原刀')
    check((b['code']=='B-02')==('BREAK' in E and 'CARE' not in E),f'{k} 裸断面')
    check((b['code']=='B-03')==('CARE' in E and 'B1' not in E),f'{k} 临时铁丝')
    check((b['code']=='B-04')==('B1' in E and 'B2' not in E),f'{k} 一道箍')
    check((b['pinMechanism'])==('B2' in E),f'{k} 机械退销')
    check((b['detachedH']==.68)==(b['code']=='B-07'),f'{k} 离手前刃')
    check(('B-05' in b['tip'])==('TIP' in E and 'B2' not in E),f'{k} 锋尖布包')
    check(('R2-01' in s['pin'])==('PIN' in E),f'{k} 领针留置')
    check(('在手' in s['pin'])==('UNPIN' in E and 'PIN' not in E),f'{k} 秘针')
    for flag,trigger in BOTH.items():check(s[flag[0]][flag]==(trigger in E),f'{k} {flag}')
    check(s['C']==dict(C_BladeStage=None if 'BREAK' not in E else int('B1' in E)+int('B2' in E),
                       C_CatJoined=None if 'CATLOST' not in E else 'CAT' in E,
                       C_MountStage=None if 'BIRDLOST' not in E else int('M1' in E)+int('M2' in E)),f'{k} C')
    check(c['joined']==('CATLOST' not in E or 'CAT' in E) and c['visible']==('随从猫' in V),f'{k} 猫归队')
    check((c['heightH'],c['crawlH'])==(.6,.42),f'{k} 猫体型')
    check(('粗铜针' in c['note'])==('WAKE' in E) and ('白粉' in c['note'])==('LIB' in E),f'{k} 猫磨损')
    if not c['joined'] and c['visible']:check(k in ('WEST','SB15a'),f'{k} 过早带猫')
    check(d['joined']==('BIRDLOST' not in E or 'M1' in E) and d['visible']==('鹭鹰龙' in V),f'{k} 龙归队')
    check(d['designRef']==STYLES[1] and d['originalRef']=='ride.png' and d['metricRef']=='比例.png',f'{k} 龙设定引用')
    check((d['heightH'],d['lengthH'],d['riddenH'],d['lightH'])==(1.4,1.82,1.85,5.2),f'{k} 龙体型')
    if not d['joined'] and d['visible']:
        check(k=='SB07' or s['room']=='R7-05' and set(E)&{'DRAIN','PLATE'},f'{k} 过早带龙')
    for event,phrase in [('TOES','趾渣已除'),('BELT','肚带重结'),('SCAR','左颊穗短'),('M2','翅根浅银疤')]:
        check((event in E)==(phrase in d['note']),f'{k} {phrase}')
    if 'WAKE' in E:check(('黑硝刺' in d['note'])==('M2' not in E),f'{k} 翅刺')
    check(s['links']['G12_mechanical']==({'FREE','STEAM','BRAKE'}<=set(E)),f'{k} 升台条件')
    check(s['links']['G12_pin_sequence']==({'FREE','STEAM','BRAKE','NEEDLE'}<=set(E)),f'{k} 领针条件')
    check(s['links']['S03']==({'ARM','M2'}<=set(E)) and s['links']['S04']==('M2' in E),f'{k} 屋顶入口')
    check(s['links']['S06']==('SHELF' in E) and s['links']['S02']==('BRIDGE' in E),f'{k} 内栓及桥翼')
    check(('暂淹' in s['world']['下炉厂四低道'])==('DRAIN' in E and 'STEAM' not in E),f'{k} 低道水位')
    check(('强灯灭' in s['world']['密窖'])==('DARK' in E),f'{k} 硝灯')
    check(('R2-06' in s['npc']['抄书吏'])==('SCRIBE' in E),f'{k} 抄书吏迁入')
    check(('R2-06' in s['npc']['矿工'])==('MINERS' in E),f'{k} 矿工迁入')
    check(('风琴管喷汽' in s['world']['主炉'])==('STEAM' in E and not set(E)&{'END1','END2'}),f'{k} 喷汽')
    if k in ALIASES:
        alias,r,mask,blade,ms,cj,cv,dv,flags=ALIASES[k]
        check((s['aliasOf'],s['room'],s['mask'],b['code'],d['stage'],c['joined'],c['visible'],d['visible'])==
              (alias,idof(r),mask,blade,ms,cj,cv,dv),f'{k} 母版节点')
        check(tuple(i for i,w in enumerate(WS) if s['W'][w])==flags,f'{k} 世界前件')
    if k in ('D5','SB33a','SB33'):
        cam=s['camera']
        check(cam['contact']==(k=='SB33') and cam['entryFeetPx']==[650,869] and
              abs(cam['entryDistanceH']-(869-650)/cam['pxPerH'])<.001,f'{k} 接锤时机')
    if full:
        keys='id room rooms title prev before delta events visible action avoid sources'.split()
        expected=state({f:s[f] if f!='id' else ALIAS.get(k,k) for f in keys})
        for key in ('world','npc','links','lights','abilities','refs','C','blade','mount','cat','camera'):
            check(s[key]==expected[key],f'{k} 与事件不符 {key}')

def hierarchy(allstates):
    for k,s in allstates.items():
        check(k==s['id'],f'{k} 键名')
        prev=s['prev']
        if not prev:check(k in ('SB01','D0') and not s['before'],f'{k} 唯一开场')
        else:
            check(s['before']==allstates[prev]['events'],f'{k} 前件错接')
            check(ALIAS.get(k,k) in allstates[prev]['nextNodes'],f'{k} 子节点缺失')
        if k in ALIAS:check(s==dict(allstates[ALIAS[k]],aliasOf=ALIAS[k],id=k),f'{k} 别名漂移')
        snapshot(s)
    for i in range(1,37):check(f'SB{i:02}' in allstates,'分镜编号')
    check(all(k in allstates for k in ALIASES),'D 系列')
    check('MINERS' in allstates['D2']['events'] and 'DOME' in allstates['D1']['events'],'回访节点错置')
    check('TIP' in allstates['D4']['events'] and 'B2' not in allstates['D4']['events'],'D4 锋尖尚未锻')
    check('DRAIN' not in allstates['D3']['events'] and 'GATE' not in allstates['D4']['events'],'混合 A/B 支线')
    check('ARM' not in allstates['BRAKE4']['events'],'西侧屋顶被天车强绑')
    check(set(ROOMS)=={100*region+n for region,total in enumerate([14,26,36,38,38,36,32],1) for n in range(1,total+1)},'分区数量')
    old_path=BASE/'states.json'
    if old_path.is_file():
        for k,old in json.loads(old_path.read_text()).items():
            check(k in allstates,f'移除了已发布键 {k}')
            for col,val in old.items():
                check(col in allstates[k],f'{k} 缺列 {col}')
                if isinstance(val,dict):check(val.keys()<=allstates[k][col].keys(),f'{k} 缺子列 {col}')
    for ref,digest in REF_HASH.items():
        check(hashlib.sha256((ROOT/ref).read_bytes()).hexdigest()==digest,f'图版需复核 {ref}')



def branch_tests(states):
    """Run independent permutations against the rig, including A4 as the very first wedge."""
    rig=json.loads((GEAR/'rig.json').read_text('utf8'))
    recovery=[('A1',)+t for t in permutations(('A2','A3','A4'))]
    wedges=list(permutations(SLOTS))
    for k,want in [('return_orders',recovery),('wedge_orders',wedges)]:
        check(sorted(tuple(t) for t in rig[k])==sorted(want),f'rig.json {k}')
    measure=rig['blade']
    for k,val in dict(full=1.35,tail=.67,tip=.33,mid=.35,front=.68,grip=.45,back=.9,angle_deg=52).items():
        check(measure[k]==val,f'rig.json {k}')
    check(rig['hair']['type']=='及腰长辫' and rig['hair']['under']=='A1','骨架发长及遮挡')
    legs={'A2':'SOUTH ROPE A2 DRAIN SIDE TIP','A3':'EAST A3 GATE BRIDGE',
          'A4':'LIB ARCH A4 DARK BLUE SCRIBE NEEDLE'}
    paths=[]
    end=states['BARRIERS']['events']
    masks=set()
    for order in recovery:
        E=list(states['RETURN']['events'])
        for i,k in enumerate(order[1:],2):
            E+=legs[k].split()
            history(E)
            wear,slots=inventory(E)
            check(set(wear)==set(order[:i]) and all(slots[p]['mode']=='改装穿戴' for p in wear),f'回收 {order} / {i}')
            check(blade_state(E)['code']=='B-04','锋尖入袋不可自动合刃')
        E+='TOES BELT M1 LEAVE'.split()+end[end.index('B2'):]
        history(E)
        check(set(E)==set(end),'测试线路与总槽基准不同')
        for wedge in wedges:
            stack=list(E)
            path=[]
            for count in range(5):
                if count:stack+=['W'+wedge[count-1][1]]
                history(stack)
                worn,slots=inventory(stack)
                check(set(worn)==set(wedge[count:]),f'楔序 {wedge} / {count}')
                check(all(slots[p]['mode']=='楔毁' and slots[p]['skill']==TRANS[p] for p in wedge[:count]),f'楔技 {wedge}')
                b=blade_state(stack)
                check(b['code']==('B-09' if 'A4' in wedge[:count] else 'B-06') and b['lengthH']==1.35 and b['bands']==2,'熄紫时机')
                mask=sum(1<<i for i,k in enumerate(SLOTS) if k in worn)
                path.append(str(mask))
                masks.add(mask)
            history(stack+['P3'])
            paths.append([' '.join(order),' '.join(wedge),' → '.join(path),wedge.index('A4')+1,blade_state(stack)['code']])
    check(masks==set(range(16)) and len(paths)==144,'穿戴组合不全')
    return paths


def negative_tests(states):
    # Mutate private copies. snapshot(full=False) uses facts independent of the renderer.
    def rejected(call,label):
        try:call()
        except ValueError:return
        raise ValueError('反例漏检 '+label)
    cases=[('D0','wear',[]),('D1','cat.joined',True),('D2','mount.visible',True),
           ('D3','W.W_CisternDrained',True),('D4','mount.joined',True),('D4','blade.lengthH',1.35),
           ('D4','mount.designRef','ride.png'),('D4','slots.A2.body','左腕'),
           ('SB22a','mount.note','已修完'),('D5','blade.code','B-06'),('D5','camera.contact',True),
           ('W4_FIRST','wear',['A1','A2','A3','A4']),('SPIKE','blade.detachedH',0),
           ('SB29','pin','扣在领口'),('SB29','npc.抄书吏','死亡'),('B_STEAM','world.主炉','无汽')]
    for key,dot,value in cases:
        s=copy.deepcopy(states[key])
        obj=s
        fields=dot.split('.')
        for f in fields[:-1]:obj=obj[f]
        check(fields[-1] in obj and obj[fields[-1]]!=value,'反例字段错误 '+key+dot)
        obj[fields[-1]]=value
        rejected(lambda:snapshot(s,False),key+dot)
    blocked=[('SB35','END2'),('D4','M1'),('SB22','M2'),('D2','DRAIN'),('COLD','GATHER'),
             ('BARRIERS','P3'),('SB12','CAT'),('D1','B2'),('SB28a','BOARD')]
    for k,e in blocked:rejected(lambda:history(states[k]['events']+[e]),k+' '+e)
    return len(cases)+len(blocked)
