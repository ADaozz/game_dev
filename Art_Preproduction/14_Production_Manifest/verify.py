"""Validate canonical inputs without rewriting the user's working tree."""
import hashlib,json,subprocess,sys,struct
from pathlib import Path
BASE=Path(__file__).resolve().parent
ART=BASE.parent
ROOT=ART.parent
def valid(cond,txt):
    if not cond: raise SystemExit('FAIL  '+txt)
def digest(data):return hashlib.sha256(data).hexdigest()
def inputs():
    for row in (BASE/'sources.sha256').read_text('utf8').splitlines():
        sha,name=row.split('  ',1)
        buf=(ROOT/name).read_bytes()
        if digest(buf)==sha:
            print('OK    '+name)
        else:
            valid(name.endswith('.md') and digest(buf.replace(b'\r\n',b'\n'))==sha,name)
            print('OK    '+name+'   [CRLF ↔ LF]')
def references():
    r=json.loads((BASE/'references.json').read_text('utf-8'))
    for ref in r['files']:
        file=ART/ref['file']
        valid(digest(file.read_bytes())==ref['sha256'],str(file))
    assert [k['role'] for k in r['files'] if 'mount' in k['role']]==['paint+mount']
    print('OK    接收件与母版参照  '+str(len(r['files'])))
def verifyframes():
    output=ART/'10_Gameplay_Screens'/'D'
    if not (output/'index.json').exists(): return
    for id,desc in json.loads((output/'index.json').read_text('utf8')).items():
        p=output/(id+'.png')
        valid(p.is_file(),str(p))
        with p.open('rb') as f:
            f.seek(16)
            valid(struct.unpack('>II',f.read(8))==(1600,900),str(p)+' 应为 1600 × 900')
        valid(digest(p.read_bytes())==desc['sha256'],str(p)+' 校验失败')
        print('OK    '+id+' 1600 × 900')
if __name__=='__main__':
    inputs()
    references()
    verifyframes()
    subprocess.run([sys.executable,str(BASE/'Prompts/compose.py'),'--check'],check=True)
