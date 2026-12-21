"""镜头按前件展开。W/K/C 的值来自显式事件。表中动作属于本拍，不是全图房间顺序。"""
from continuity import *

ALIAS = dict(D0='SB01',D1='SB13',D2='RETURN',D3='BFIRST',D4='SB21',D5='SB33a')
GLYPHS = dict(zip('猎猫龙洛钟巴阿菲奥吏修工弃打流狗病虫怨裁药',
                 '猎人 随从猫 鹭鹰龙 洛克 老钟匠 巴顿 阿格尼丝 菲奇 奥斯瓦尔德 盲抄书吏 年轻修女 失业矿工 冷窑弃民 茶栈打手 桥头流民 野狗 重症病人 食腐盲虫 矿难怨影 老裁缝 药铺掌柜'.split()))
GLYPHS['工']='矿工'
SLOTS = {'A1':'左肩灰毛残披风','A2':'右腰骨丝绞筒','A3':'右肩棘甲与双膝护胫','A4':'背部 0.90H 紫晶骨鞘，右肩至左小腿'}
SCARS = dict(zip(SLOTS,['焦灰硬边、断铜丝箍痕','铜筒凹痕、黑铁棘轮焊疤','五棘外两片钟铁粗铆，胫带磨旧','水银斑、蜡垢、双折射裂面']))
OWNERS = dict(zip(SLOTS,['R3-23 巴顿压在排烟铅阀上','R5-08 院长左腕与腰扣承力','R4-07 菲奇右肩与双胫','R5-11 执事账台上方两爪铜灯臂']))
DROPS = dict(zip(SLOTS,['R3-23 副井铁管架','R5-06 收容院断桥','R4-07 铁桥关石墩','R5-09 密窖采光井']))
BASIC = dict(zip(SLOTS,['疾掠穿薄栅','骨丝勾索','挂壁与重坠','投光与居合']))
UP = dict(zip(SLOTS,['疾掠 2.6H，薄栅 ≤0.8H，留影 2.2s，6H 内回溯','勾索 5.5H，蓄力 0.8s 过载绞断','双壁攀升、壁弹、逆震，落差 ≥1.5H 破石，≥4H 二档破铁','鞘光 2.5H，投棱折光与显影，离雾固化 5s']))
TRANS = dict(zip(SLOTS,['凡身疾闪','猫铃索与油罐快投','轻身空战与龙俯冲蹬鞍坠斩','冷焰破雾与熄紫铁棘架刀']))
W_EVENTS='COOL DRAIN GATE DARK STEAM FREE BRAKE MINE'.split()
K_EVENTS='DOME BLUE NEEDLE ROPE'.split()
BOTH=dict(zip(WS+KS,W_EVENTS+K_EVENTS))
STYLES=['Art_Preproduction/00_Art_Bible/Trials/D'+str(i)+'.png' for i in (3,4,5)]


def compile_rows(paths):
    out={}
    for path in paths:
        for key,prev,rooms,changes,glyphs,title,action,avoid,sources in tabletxt(path,9):
            check(key not in out and key not in ALIAS,key)
            check(prev in out or key=='SB01' and prev=='-',f'{key} 前件 {prev}')
            before=out[prev]['events'] if prev!='-' else []
            delta=[] if changes=='-' else changes.split()
            visible=[GLYPHS[g] for g in glyphs if g!='-']
            src=sources.split()
            for token in src: read_cite(token)
            ids=[idof(n) for n in rooms.split()]
            base=dict(id=key,room=ids[0],rooms=ids,title=title,prev=prev if prev!='-' else None,
                      before=before,delta=delta,events=before+delta,visible=visible,
                      action=action,avoid=avoid,sources=src)
            out[key]=state(base)
    return out


def blade_state(E):
    if 'BREAK' not in E: data=('B-01',1.35,1.85,0,'完整制式紫晶太刀。无箍，无退销。')
    elif 'CARE' not in E: data=('B-02',.67,.95,0,'护手前 0.22H 斜断。无绑丝。')
    elif 'B1' not in E: data=('B-03',.67,.95,0,'0.45H 柄接 0.22H 残刃。废铁片与粗丝临时固定。')
    elif 'B2' not in E: data=('B-04',1.02,1.40,1,'0.35H 中段已锻。护手前 0.22H 一道薄箍与黑铅。前端斜断。')
    elif 'W4' in E: data=('B-09',1.35,1.85,2,'原刀两箍与铅瘤均在，刃芯转暗烟石英，零紫光。')
    elif 'SPIKE' in E and 'REEL' not in E: data=('B-07',.67,.95,2,'手中仅残柄，0.68H 前刃带第二箍，钢缆仍接在第一箍。')
    elif 'REEL' in E and E[-1]=='REEL': data=('B-08',1.35,1.85,2,'钢缆拉回，退销栓重新扣死。')
    else: data=('B-06',1.35,1.85,2,'冷锻箍在护手前 0.22H 与 0.57H。补铅、黄铜退销栓、钢缆俱在。')
    code,length,reach,bands,note=data
    return dict(code=code,lengthH=length,reachH=reach,bands=bands,note=note,
                middle=('原刀' if 'BREAK' not in E else '已接' if 'B1' in E else '随身待锻' if 'MID' in E else '靴前' if 'SHARD' in E else '茶栈梁上' if 'WAKE' in E else '与柄分离'),
                tip=('原刀' if 'BREAK' not in E else '已接' if 'B2' in E else 'B-05 布包收袋' if 'TIP' in E else 'R5-13 干筛' if 'DRAIN' in E else 'R5-13 水下' if 'WAKE' in E else '与柄分离'),
                detachedH=.68 if code=='B-07' else 0,
                pinMechanism='B2' in E,parrySeconds=.15)


def parts(E,visible,room):
    opening='BREAK' not in E
    catStage=('原装' if 'CATLOST' not in E else '西檐脱队' if 'WAKE' not in E else
              '茶栈梁上' if 'CAT' not in E else '归队')
    cat=dict(stage=catStage,joined=catStage in ('原装','归队'),visible='随从猫' in visible,heightH=.6,
             note=('绿眼、黑金尖帽、金帘、绿松石、完整钱串' if 'WAKE' not in E else
                   '右帽角撕口以粗铜针补，缺 3–4 枚腰钱，留瘪圈，披角煤灰'+('，爪裤沾洗墨白粉' if 'LIB' in E else '')))
    m=('原装' if 'BIRDLOST' not in E else '失散' if 'WAKE' not in E else
       'M2' if 'M2' in E else 'M1' if 'M1' in E else 'M0')
    scar=('双颊朱穗完好' if 'SCAR' not in E else '左颊穗短，缺段在 R2-17')
    if 'WAKE' in E:
        scar+='。'+('肚带重结' if 'BELT' in E else '肚带崩断')+'、'+('趾渣已除' if 'TOES' in E else '趾缝硬紫矿渣')
        scar+='、'+('翅根浅疤' if 'M2' in E else '翅根 2–3 根黑硝刺')
        scar+='。'+('红鞍抖落浮灰，保留折痕' if 'M1' in E else 'R7-05 伏地，红鞍落灰')
    else: scar+='。青铜眼罩、褐羽、黑钩喙、猩红暗金绣鞍。'
    mount=dict(stage=m,joined=m in ('原装','M1','M2'),visible='鹭鹰龙' in visible,
               heightH=1.4,lengthH=1.82,riddenH=1.85,lightH=5.2,lightOriginH=.85,
               location=('入镜' if '鹭鹰龙' in visible else 'R7-05' if m=='M0' else '失散途中' if m=='失散' else '画外，狭门前停驻'),
               note=scar)
    C=dict(C_BladeStage=None if opening else 2 if 'B2' in E else 1 if 'B1' in E else 0,
           C_CatJoined=None if 'CATLOST' not in E else 'CAT' in E,
           C_MountStage={'原装':None,'失散':0,'M0':0,'M1':1,'M2':2}[m])
    return cat,mount,C


def inventory(E):
    slots={}
    for i,k in enumerate(SLOTS,1):
        if f'W{i}' in E: mode='楔毁'
        elif k in E: mode='改装穿戴'
        elif f'LOSS{i}' not in E: mode='松脱仍挂' if 'BREAK' in E else '制式穿戴'
        elif 'WAKE' in E: mode='当地使用'
        elif 'CARE' in E: mode='十日改装'
        else: mode='离身'
        loc=({'楔毁':'R1-13/14 晶障残座','离身':'离身，落向 '+DROPS[k],
              '当地使用':OWNERS[k],'十日改装':DROPS[k]+' → '+OWNERS[k]}).get(mode,SLOTS[k])
        slots[k]=dict(mode=mode,at=loc,trace=SCARS[k] if 'WAKE' in E else '无下城改装')
    wear=[k for k,d in slots.items() if d['mode'] in ('制式穿戴','松脱仍挂','改装穿戴')]
    return wear,slots


def skills(E,wear,cat,mount):
    if 'LOCK' in E and 'WAKE' not in E: return ['压刃被锁，失去行动优势' if 'BREAK' not in E else '剥离至昏睡。无可用契具。断刃初落仍可爬行']
    if 'TOUCH' in E: return ['收束演出。四件已毁。保留同一把熄紫铁箍刀与双伴。']
    ab=['铁棘架刀 0.15s']
    if 'BREAK' not in E: return ab+list(BASIC.values())+['压刃','猫摇铃投油','骑乘冲锋、蹬鞍跃斩']
    if 'B1' not in E: ab+=['残柄弹反电弧 3s']
    if 'B2' in E and 'W4' not in E: ab+=['机械拔销钉刃、钢缆回收']
    if cat['joined']: ab+=['派猫钻缝、嗅探、借跃、摇铃投油']
    if mount['joined']: ab+=['外环疾驰、冷焰破雾、空地鸣哨']
    if mount['stage']=='M2': ab+=['滑翔 3.5:1、蹬鞍弹射、重躯破岩']
    for i,k in enumerate(SLOTS,1):
        if k in wear: ab+=[k+' '+UP[k]]
        if f'W{i}' in E: ab+=[k+' 已转为'+TRANS[k]]
    if 'A4' in wear: ab+=['归鞘拔斩' if 'B2' in E else '残鞘急拔']
    return ab


def staging(E):
    late='WAKE' in E
    flooded='DRAIN' in E and 'STEAM' not in E
    wet=flooded or 'DRAIN' in E and E.index('DRAIN')<E.index('STEAM')
    g12=all(k in E for k in ('STEAM','BRAKE','FREE'))
    end='END1' in E or 'END2' in E
    chain='三短锁已断，主链复位' if 'FREE' in E else '三短锁仍闭，主链不受升台拉力'
    world={
      '高廊':'东悬轿已炸、主输管已断。三具旧梭、遗骨和三枚碎针早已在外廊',
      '总槽':('冷钟，底阀劈开，余压尽，铅灰雪' if 'END1' in E else '赊冬，废铁楔卡在 1/4 开度，仅一缕淡烟' if end else
            '半干，尚未选择' if 'TOP' in E else '洛克分阶放压，未作终局处置'),
      '晶障':('已破 '+str(sum(i in E for i in ('W1','W2','W3','W4')))+'/4，留楔屑' if 'WALL' in E else '未拉起'),
      '穹顶':'同一破洞，三截断链不承重' if 'HOLE' in E else '玫瑰石盖尚未被砸穿',
      '石像鬼':'爪痕与左颊朱穗' if 'SCAR' in E else '无龙的抓痕',
      '副井':'副井熄火，烟道结霜' if 'COOL' in E else '热汽，披风塞阀' if late else '旧漏阀未装披风',
      '骨渠':'闸落排干，古渠与骨龛露出' if 'DRAIN' in E else '水位高，骨龛淹没',
      '下炉厂四低道':('暂淹 R6-01 至 04，R6-05 旁阀与高口保留' if flooded else
            '复压后抽干，泥线尚在' if wet else '先复压，排水只留短湿线' if 'DRAIN' in E else '未淹'),
      '主炉':'冷钟停机' if 'END1' in E else '复压史保留，余压仅一季' if end else '蒸汽主炉复压，风琴管喷汽' if 'STEAM' in E else '主炉未复压，风琴管无汽',
      '密窖':'强灯灭，壁镜接鞘光，巷缝灭' if 'DARK' in E else '强灯亮，巷口漏紫' if late else '尚无骨鞘强灯',
      '铁桥':'东侧钢桥已落座' if 'BRIDGE' in E else '关破，东侧放桥尚未落座' if 'GATE' in E else '铁桥关封锁，桥翼竖立',
      '天车':'臂已水平' if 'ARM' in E else '解锁仍上仰 40°' if 'GATE' in E else '锁住，上仰 40°',
      '斜轨':'冷钟停机' if 'END1' in E else '已解除制动' if 'GATE' in E else '制动中',
      '配重':chain,
      '北钟楼':'闸瓦开，放外墙梯' if 'BRAKE' in E else '闸瓦合，梯收',
      '祭坛':'结局后另审' if end else '已沿破洞上行' if 'BOARD' in E else '机械三项齐，未离地' if g12 else '未启动',
      '煤窑':'铁板破，双壁可返' if 'PLATE' in E else '铁板未破',
      '古封岩':'岩破、书架开' if 'SHELF' in E else '岩破，书架内栓未开' if 'MINE' in E else '古封岩、书架均闭'}
    npc={
      '洛克':('钟架旁倒下' if end else '靠钟架触箍' if 'TOUCH' in E else '旧呢衣、左铁护手、右 0.55H 平锤，围裙和压力盒已卸' if 'P3' in E else 'R1-14 总槽，旧呢大衣、围裙、左铁护手、腰叉与短锤'),
      '老钟匠':'R2-02 西壁矮工席，汤碗保留' if 'CARE' in E else '尚未救治猎人',
      '矿工':'R2-06 炭盆旁' if 'MINERS' in E else '正在迁堂，炭盆未设' if 'EXODUS' in E else '冷副井失业' if 'COOL' in E else '副井等班',
      '抄书吏':'R2-06 独立干阶，小油灯与残页' if 'SCRIBE' in E else '折笔，沿墙坐下，尚未迁堂' if 'DARK' in E else 'R5-33 灯下失明' if late else '尚未受此次强灯灼伤',
      '修女与病患':'圣像落沟，侧门已反锁' if 'SIDE' in E else '部分重症咽气，偏门未锁' if 'DRAIN' in E else '病床骨丝绷紧' if late else '尚无此次骨丝牵制',
      '桥头':'仅 R4-03 流民野狗撬铜，不进安全屋' if 'GATE' in E else '街口尚无破闸劫掠',
      '弃民':'R7-04 再陷黑暗' if 'LEAVE' in E else 'R7-04 暗沟借冷光' if late else '龙尚未落至沟底'}
    for k,name in zip(SLOTS,['巴顿','阿格尼丝','菲奇','奥斯瓦尔德']):
        npc[name]='已击倒，未指定后续去向' if k in E else OWNERS[k] if late else '尚未接手契具'
    mechanisms=dict(S01='LIFT' in E,S02='BRIDGE' in E,S03='ARM' in E and 'M2' in E,
                    S04='M2' in E,S05='GATE' in E,S06='SHELF' in E,
                    G01='ORG' in E,G02='EAST' in E,G03='ARCH' in E,
                    G04='LIFT' in E,G05='DRAIN' in E,G06='PLATE' in E,
                    G07_front='M1' in E,G07_core='CORE' in E,G08='SHELF' in E,
                    G09_west_jump='M2' in E,G10_arm='ARM' in E,G11_capable='A4' in E and 'W4' not in E,
                    G12_mechanical=g12,G12_pin_sequence=g12 and 'NEEDLE' in E)
    return world,npc,mechanisms


def state(raw):
    E=raw['events']
    wear,slots=inventory(E)
    visible=raw['visible']
    cat,mount,C=parts(E,visible,raw['room'])
    world,npc,mechanisms=staging(E)
    pin=('R2-01 固定外圈热阀，领巾留白印' if 'PIN' in E else '秘针已解，领针在手' if 'UNPIN' in E else '白领巾中央黑铁倒梯形，蜡管未碎')
    imageRefs=(['MHW.png','weapon.png'] if '猎人' in visible else [])
    if '随从猫' in visible: imageRefs+=['cat.png']
    if '鹭鹰龙' in visible: imageRefs+=['ride.png']
    if imageRefs: imageRefs+=['比例.png']
    camera={}
    if raw['id'] in ('SB33a','SB33'):
        camera=dict(cameraGroup='R1-14_P3',width=1600,height=900,pxPerH=100/1.3,entryFeetPx=[650,869],entryDistanceH=2.847)
        camera.update(beat='接锤' if raw['id']=='SB33' else '交错前',contact=raw['id']=='SB33')
    return dict(**raw,camera=camera,wear=wear,slots=slots,mask=sum(1<<i for i,k in enumerate(SLOTS) if k in wear),
                blade=blade_state(E),pin=pin,cat=cat,mount=mount,
                hunter=('白袖领巾沾冷灰干雨渍，底衣与革袋保留' if 'HOLE' in E else '原白袖、领巾、黑鳞马甲、腰件、裤靴'),
                C=C,W={k:BOTH[k] in E for k in WS},K={k:BOTH[k] in E for k in KS},
                abilities=skills(E,wear,cat,mount),npc=npc,world=world,links=mechanisms,
                refs=imageRefs,styleRefs=STYLES,review='剧情状态基准，非画面验收')


def compile_all():
    core=compile_rows([BASE/'shots.psv']+([BASE/'alternates.psv'] if (BASE/'alternates.psv').is_file() else []))
    d={k:dict(core[v],id=k,aliasOf=v) for k,v in ALIAS.items()}
    return dict(**d,**core)


if __name__=='__main__':
    verify_source_hashes()
    states=compile_all()
    save_json(BASE/'states.json',states)
    for k in ALIAS:
        s=states[k]
        print(k,s['room'],s['visible'],s['wear'],s['blade']['lengthH'],s['mount']['stage'],s['pin'])
