"""统一目录、正文切片及确定性写入。仅写入本目录及角色册。"""
import csv
import hashlib
import html
import io
import json
import os
import re
from pathlib import Path

BASE = Path(__file__).resolve().parent
ART = BASE.parents[1]
ROOT = ART.parent
REGISTER = ART / '03_Characters/Register'
GEAR = ART / '05_Weapons_and_Equipment'
SURVEY = ART / '01_World_Overview/Survey'
ROOM_FILE = BASE.parent / 'Spatial/rooms.json'
ROOMS = {int(r['number']): r for r in json.loads(ROOM_FILE.read_text(encoding='utf8'))}
WS = ['W_ExhaustCooled', 'W_CisternDrained', 'W_BridgeGateBroken', 'W_ArchiveDarkened',
      'W_BoilerPressurized', 'W_CounterweightFreed', 'W_BelfryBrakeReleased', 'W_OldMineWallBroken']
KS = ['K_SawDomeChains', 'K_ReadLiftBlueprint', 'K_KnowNeedleRule', 'K_ReadCutTheRope']
CS = ['C_BladeStage', 'C_CatJoined', 'C_MountStage']
IMAGES = ['MHW.png', 'weapon.png', '比例.png', 'cat.png', 'ride.png']
SOURCES = {
    '剧': ROOT / '游戏剧情框架与世界观设定.md',
    '图': ROOT / '银河恶魔城地图设计、能力成长与剧情联动.md',
    '光': ROOT / '横版游戏场景搭建与照明规范-完整版.md',
    '人': ART / '03_Characters/Characters_Art_Bible.md',
    '生': ART / '04_Creatures/Creatures_Bestiary_Art_Bible.md',
    '装': ART / '05_Weapons_and_Equipment/Equipment_and_Blade_Evolution.md',
    '变': ART / '12_World_State_Variations/World_State_Visual_Transitions.md'
}
LINES = {k: p.read_text(encoding='utf-8-sig').splitlines() for k,p in SOURCES.items()}


def check(condition, message):
    if not condition:
        raise ValueError(message)


def verify_source_hashes():
    checked = {}
    for row in (BASE.parent / 'sources.sha256').read_text(encoding='utf-8-sig').splitlines():
        digest, name = row.split(maxsplit=1)
        raw = (ROOT/name).read_bytes()
        actual = hashlib.sha256(raw).hexdigest()
        if name.endswith('.md') and actual != digest:
            # A WSL checkout can change only CRLF. Do not fold any other whitespace.
            actual = hashlib.sha256(raw.replace(b'\r\n', b'\n')).hexdigest()
        check(digest == actual, f'根目录依据发生变化，请复核 {name}')
        checked[name] = digest
    check(set(checked) == set(IMAGES) | {SOURCES[k].name for k in '剧图光'}, '8 份权威依据不全')
    check(len(ROOMS)==220, '房间表应有 220 房')
    return checked


def read_cite(token):
    m = re.fullmatch(r'([剧图光人生装变])(\d+)(?:-(\d+))?',token)
    check(m, f'引文格式不对 {token}')
    key, start, end = m.groups()
    lo, hi = int(start), int(end or start)
    check(0 < lo <= hi <= len(LINES[key]), token)
    text = '\n'.join(LINES[key][lo-1:hi]).strip()
    check(text, f'空引文 {token}')
    return text


def put(path, text):
    path = Path(path)
    check(any(path.resolve().is_relative_to(root) for root in (BASE, REGISTER)), f'越界写入 {path}')
    binary = text.encode('utf8')
    if not path.exists() or path.read_bytes() != binary:
        path.parent.mkdir(parents=True, exist_ok=True)
        from tempfile import NamedTemporaryFile
        with NamedTemporaryFile(dir=path.parent, delete=False) as tmp:
            tmp.write(binary)
        try:
            os.chmod(tmp.name, path.stat().st_mode & 0o777 if path.exists() else 0o644)
            os.replace(tmp.name, path)
        finally:
            if Path(tmp.name).is_file():
                Path(tmp.name).unlink()


def save_json(path, data):
    put(path, json.dumps(data,ensure_ascii=False,indent=2)+'\n')


def save_csv(path, header, rows):
    sio = io.StringIO(newline='')
    wr = csv.writer(sio,lineterminator='\r\n')
    wr.writerow(header)
    for r in rows:
        check(len(r) == len(header), f'CSV 列数 {len(r)} / {len(header)} • {r}')
        wr.writerow([' · '.join(map(str,x)) if isinstance(x, (list,tuple)) else x for x in r])
    put(path, '\ufeff'+sio.getvalue())


def tabletxt(path,ncol):
    out=[]
    for i,s in enumerate(path.read_text(encoding='utf8').splitlines(),1):
        if not s.strip() or s.startswith('#'): continue
        r=s.split('|')
        check(len(r)==ncol, f'{path.name} 第 {i} 行应有 {ncol} 列，实有 {len(r)} 列')
        out.append(r)
    return out


def idof(n): return ROOMS[int(n)]['id']
def roomkey(n): return idof(n)+' '+ROOMS[int(n)]['name']
def plain(t): return re.sub(r'(\*\*|`|</?[^>]+>)','',t).strip().replace('；','。')
def esc(s): return html.escape(str(s),quote=True)
def direct(p): return Path(os.path.relpath(p,BASE)).as_posix()
