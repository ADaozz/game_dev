#!/usr/bin/env python3
"""Read-only prompt builder for Saint Bell. Each template owns one style paragraph."""
from pathlib import Path
import hashlib, json, argparse, re, sys
P=Path(__file__).resolve().parent
M=P.parent
ART=M.parent
ROOT=ART.parent
read=lambda path: json.loads(path.read_text('utf-8'))
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
cfg=read(P/'templates.json')
states=read(M/'Continuity/states.json')
slots='D0 D1 D2 D3 D4 D5'.split()
def check(cond, msg):
    if not cond:
        raise ValueError(msg)
def style(k):
    entry=cfg['styles'][k]
    path=P/entry['file']
    s=path.read_text('utf8').strip()
    check(sha(path)==entry['sha256'],f'风格原文有变动 {k}')
    check(len(s.splitlines())==1 and s.startswith('Direction '+k+'. '),f'风格段数错误 {k}')
    return s
def join(k,*fields):
    s='\n'.join((style(k),)+tuple(fields))
    check(len(re.findall(r'Direction [A-Z]\.',s))==1,'不能叠加风格')
    return s
def frame(slot,k):
    check(slot in slots,'镜头编号应为 0–5')
    d=states[slot]
    b=d['blade']
    f=(P/'Frame.txt').read_text('utf-8').strip()
    lines=[
        f,'本拍以如下状态布置。画面中不写字。',d['action'],
        '在场 '+ '、'.join(d['visible']),
        '服装 '+d['hunter'] if isinstance(d['hunter'],str) else '',
        '契具 '+ ('、'.join(v['at']+'（'+v['trace']+'）' for v in d['slots'].values() if '穿戴' in v['mode']) or '四件均未穿戴'),
        '领口 '+d['pin'],
        '刀总长 '+str(b['lengthH'])+'H。'+b['note'],
        '猫 0.60H，'+d['cat']['note'] if d['cat']['visible'] else '猫不在画内。',
        '龙站高 1.40H，长 1.82H，骑乘合高 1.85H。'+d['mount']['note'] if d['mount']['visible'] else '龙不在画内。',
        '画内约束 '+json.dumps(d['avoid'],ensure_ascii=False)
    ]
    return join(k,*(x for x in lines if x))
def job(name, proof=False):
    check(re.fullmatch(r'[\w.-]+',name),name)
    j=read(M/'Shots'/(name+'.json'))
    check(j['template']==cfg['master'] and 'prompt' not in j,'作业中禁止内嵌模板')
    check(j['state'] in states and j['room'],f'{name} 缺时间点或房号')
    check(1<=len(j['refs'])<=5,name+' 参考数量')
    for f in j['refs']:
        check((ART/f).is_file() or (ROOT/f).is_file(),name+' 缺 '+f)
    if j['status']=='generated' and proof: check(sha(ART/j['png'])==j['sha256'],name+' 输出校验失败')
    return join(j['template'], *(([(P/'Frame.txt').read_text('utf-8').strip()] if j['kind']=='game-frame' else [])+[j['brief']]))
def test():
    check(cfg['master']=='D' and cfg['reference']==['D3','D4','D5'],'母版偏离')
    check([x for x,v in cfg['styles'].items() if v['scope']=='production']==['D'],'只能有一份生产模板')
    check(sha(P/'Frame.txt')==cfg['frame'],'构图约束变动')
    arch=M/'Archive/Pre_D/Prompts'
    for k in 'ABCD':
        style(k)
        if arch.is_dir():
            for i in (3,4,5):
                source=read(arch/f'{k}{i}.json')['prompt'].splitlines()
                check(source[1]==style(k),f'{k}{i} 原稿与唯一风格段不一致')
                if k=='D': check(source[0]==(P/'Frame.txt').read_text('utf8').strip(),'构图约束变动')
    for n in slots:
        check(len({frame(n,k).split('\n',1)[1] for k in 'ABCD'})==1,'不同方向更改了剧情 '+n)
    files=sorted((M/'Shots').glob('*.json'))
    for p in files: job(p.stem,True)
    print('PASS | 4 styles × 1 paragraph | D3 = D4 = D5 (style) | 6 identical scene bindings × 4 |',len(files),'shot records')
if __name__=='__main__':
    cli=argparse.ArgumentParser(description='圣钟城统一模板。省略方向默认 D。只打印，不调用生图服务。')
    mode=cli.add_mutually_exclusive_group()
    mode.add_argument('--check',action='store_true')
    mode.add_argument('--job',metavar='ID')
    mode.add_argument('--frame',choices=range(6),type=int)
    cli.add_argument('--compare',choices=list('ABC'),help='只用于回看横比')
    a=cli.parse_args()
    k=a.compare or cfg['master']
    if a.check: test()
    elif a.job:
        if a.compare: cli.error('新作业只能使用 D')
        print(job(a.job))
    elif a.frame is not None: print(frame(slots[a.frame],k))
    else: print(style(k))
