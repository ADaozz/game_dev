"""Read pixels only. Emit numerical observations and source hashes; never save or change images."""
from pathlib import Path
import hashlib
import csv
import json
import sys
import numpy as np
from PIL import Image

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
# Explicit upper-left-inclusive, lower-right-exclusive boxes on the 1672 × 941 trial canvases.
AREAS = {
    'D1': [('银发',480,651,503,678),('发后灰墙',445,645,475,684),('西壁工灯',192,663,210,699),('漏雨天口',808,32,920,94),('汤碗',611,736,660,783),('风琴格',261,745,293,772)],
    'D2': [('白袖与披风',399,612,479,673),('谷中静区',647,427,736,622),('近侧灯',122,477,154,508),('远处石穹',1260,560,1413,647),('高廊槽体',1355,121,1437,216),('猫的帽脸',528,622,576,677)],
    'D3': [('雨里头发',435,426,458,449),('披风后空岩',333,413,401,455),('梁腹铆接',466,602,566,615),('地板亮线',506,576,570,583),('税鞋',1508,515,1545,571),('炉眼',1380,345,1429,391),('远端无人物岩壁',830,406,935,550)],
    'D4': [('空暗层',1100,120,1470,322),('远骨',238,152,381,262),('喙上冠焰',977,627,1040,668),('前爪',1114,793,1221,826),('灰鞍',1122,709,1225,769),('喙下灰地',881,804,985,820),('远足边灰地',409,802,481,830),('沟内借光',73,712,198,786)],
    'D5': [('交锋负形',733,657,890,768),('刀尖',673,765,733,799),('锤头',938,672,965,701),('总槽腰',1021,339,1192,392),('发冠',523,735,552,756),('龙冠',243,638,320,675),('云影',359,832,830,879)]
}

def sample(name, path, areas):
    source=Image.open(path)
    rgb=np.array(source)
    if rgb.ndim != 3 or rgb.shape[2] < 3:
        raise ValueError('仅统计 RGB 或 RGBA 图。')
    rgb=rgb[:,:,:3].astype(np.float32)
    y=rgb[:,:,0]*.2126+rgb[:,:,1]*.7152+rgb[:,:,2]*.0722
    color=np.ptp(rgb,axis=2)
    for label,x1,y1,x2,y2 in [('整幅',0,0,source.width,source.height),*areas]:
        if not (0<=x1<x2<=source.width and 0<=y1<y2<=source.height):
            raise ValueError((name,label,'采样框越界'))
        values=y[y1:y2,x1:x2]
        spread=color[y1:y2,x1:x2]
        yield [name,label,x1,y1,x2,y2,*[round(float(q),1) for q in np.percentile(values,[5,50,95,99])],
               round(float(np.mean(values<42)*100),2),round(float(np.mean(values>205)*100),2),
               round(float(np.median(spread)),1),round(float(np.percentile(spread,95)),1)]

def readings(outname, specs):
    hashes=[]
    for label,path,_ in specs:
        digest=hashlib.sha256((ROOT/path).read_bytes()).hexdigest()
        hashes.append(f'{digest}  {path}')
    hashes_path=HERE/f'{outname}.sha256'
    source_hashes='\n'.join(hashes)+'\n'
    if hashes_path.exists() and hashes_path.read_text()!=source_hashes:
        raise RuntimeError(f'{hashes_path.name} 源图已变化，另立版本。')
    rows=[]
    for name,path,areas in specs: rows.extend(sample(name,ROOT/path,areas))
    hashes_path.write_text(source_hashes,encoding='utf8')
    with (HERE/f'{outname}.csv').open('w',encoding='utf-8-sig',newline='') as stream:
        writer=csv.writer(stream)
        writer.writerow(('图号','采样区','左','上','右开','下开','Yp5','Yp50','Yp95','Yp99','Y低于42的像素占比％','Y高于205的像素占比％','通道差中位','通道差P95'))
        writer.writerows(rows)
    print(f'{outname}  {len(specs)} 幅 / {len(rows)} 组')
    for row in rows:
        if row[1]=='整幅': print(*row)

if __name__=='__main__':
    if len(sys.argv)>1:
        config=HERE / sys.argv[1]
        readings(config.stem,json.loads(config.read_text(encoding='utf8')))
    else:
        readings('01_原稿抽检',[(n,f'00_Art_Bible/Trials/{n}.png',areas) for n,areas in AREAS.items()])
