"""检查数据，重建全部可编辑 SVG，再以本机中文字体渲染 PDF。"""
from survey import *
from area import B,N,regdir,nums,allplans
from pathlib import Path
import audit,area,sight,world,viewplate,temple,topology,render
import xml.etree.ElementTree as ET
import re,zlib
def docs():
    return sorted(SURVEY.glob('[BCD]0*.svg'))+[next(regdir(int(k[0])).glob('E0'+k+'_*.svg')) for i in range(1,8) for k in [str(i)]+area.regkeys(i)]
def publish(redraw=True):
    if redraw:
        audit.go();sight.go();world.world();temple.altar();viewplate.dual();viewplate.shafts();topology.topology();allplans()
    files=docs()
    assert len(files)==41
    catalog=[]
    for f in files:
        tree=ET.parse(f)
        labels=[e.text for e in tree.iter() if e.tag.endswith('text') and e.text]
        ids=[e.get('id') for e in tree.iter() if e.get('id')]
        assert len(ids)==len(set(ids)),f
        code,title=f.stem.split('_',1)
        if code.startswith('E'):
            ns=nums(code[2:])
            for m in ns:assert labels.count(str(m))==3,(f,m,labels.count(str(m)))
            base=','.join(rid(m) for m in ns)
        else:base='全城'
        catalog.append([code,title,base,'C2（历史试稿，Git 0c78c7f）、00_Art_Bible/Trials/D1.png、00_Art_Bible/Trials/D2.png','r1.2','生成并回读','方案级核验','接缝与操作手感须白盒复核',f.relative_to(ROOT).as_posix()])
    write_csv('publication.csv',['图号','设计','范围','视觉依据','版次','状态','复审','待跟进','文件'],catalog)
    pdf=SURVEY/'圣钟城_世界测绘卷.pdf'
    render.execute([str(f) for f in files],str(pdf),1280)
    raw=pdf.read_bytes()
    packed=[]
    for match in re.finditer(rb'\bstream\r?\n',raw):
        if b'/ObjStm' not in raw[match.start()-230:match.start()]:continue
        try:packed.append(zlib.decompress(raw[match.end():]))
        except zlib.error:pass
    stream=b' '.join([raw]+packed)
    assert len(re.findall(rb'/Type /Page\b',stream))==41
    assert b'/Count 41' in stream and raw.rstrip().endswith(b'%%EOF')
    print('PDF',pdf.name,pdf.stat().st_size)
if __name__=='__main__':publish()
