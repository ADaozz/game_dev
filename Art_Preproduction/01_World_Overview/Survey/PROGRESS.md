# 全城测绘工作底稿

本轮沿用 14_Production_Manifest/Spatial/rooms.csv 的 220 处坐标，不改原图或原案。门槛为接驳点，不能用房间长度将所有点扩充成实体建筑几何。原世界图的米制标高与视线角度互斥，保留其区域和铅垂关系，以 H 重新测绘。

2026-12-20 17:21 UTC · 已核根稿三份、五份原图、房间坐标、七区细案关键段、交互总表和旧四图。data/links.txt 和 events.txt 是全城通路、状态规则初稿。下一步计算可达、回程、排列与断路，再制作视线、投影、实体剖面。正式图面待总监母版。

2026-12-20 17:25 UTC · 运行 python3 tools/audit.py。已验证九段逐房可达和双向撤离、六种顺序、1894 组地形状态与 8391 次合法操作。276 段含纯演出 3 段。以 data/links.txt 和 data/events.txt 为编辑源，routes.csv、replays.csv、audit.json 可重生。已与机械组同步 G04、G07、S03/4/5/6 与教学房，审查组另做 99 龙行房补绘。landmarks.txt 已存三维锚点，下一步算多方位视角与压缩投影、分区技术图轴网、三轴同源标高。无生成器依赖。

2026-12-20 23:43 UTC · 总监确认 C2、D2 实图依据。tools/plate.py 和 world.py 完成中央峰、主拱、三链、斜轨及七区剖面底绘，待添加标高与索引。

2026-12-20 23:44 UTC · B01 全城纵剖首轮已开图，补上铸钟桥脚锚座、斜轨三角排架、冷窑古兽根骨、沿峰四根截断主管。下一步 C01 拓扑、D01 地标、七区与子区图。制图脚本直接在 tools 下运行。

2026-12-20 23:47 UTC · C01、D01 已作，第一轮开图修订交叠路名和炉座。R3-03 望受台仰角 +70.81°，R4-20 为 +67.01°，游戏背景压缩与坐标图分开。剩 D02 井内视线及地域双投影、入口与验收。

2026-12-20 23:50 UTC · data/blocks.txt 将 220 间分到 29 个工作分区。每区实绘轮廓、通行、状态与门槛向导。双投影组版与标注避让待验收。

2026-12-20 23:57 UTC · 36 页区域双投影已经逐页生成，联系表检查过。D02 核算破洞视锥、井底冷缝和 629→703→705 互见。总计 40 张 SVG 已持久化。后续在分区侧剖补重点切口、测绘出版与一致性检查。

2026-12-20 23:59 UTC · B02 的三肋承托、西栅、东阀、十二风琴管、三类链组与 34H→136H 四股绕组已完成。待改旧断链显示粗细与 7E 独立切面。总计 41 页。

2026-12-21 00:01 UTC · 29 个独立子区新增局部切面。tools/publish.py 出版到 41 页 PDF，待修正 PDF 审查器对 Cairo 压缩对象流的检验。重渲后的分区样图已在 /tmp/bellsurvey/regions。

2026-12-21 00:02 UTC · tools/publish.py 现可读压缩的 Cairo PDF，41 页已确认。新增任务是逐房单独设计 220 个可编辑关卡工程图和平台数据，存入 02_Regions/0*/Survey/Room 与本处 data/，不覆盖原案。先完成交互式门序检视。可用 /tmp/bp/bin/python，PLAYWRIGHT_BROWSERS_PATH=/tmp/bp-browser，/tmp/bp-browser/chromium_headless_shell-1260/chrome-headless-shell-linux64/chrome-headless-shell。World 41 页可运行 python3 tools/publish.py 重新输出。

2026-12-21 00:04 UTC · 首版本地交互检视 220房_通路检视.html 与 tools/{interactive.py,viewer.html} 已存。新单房统一局部原点 0,0 为水平中央、主舞台站立线。+x向右 +y向下，单位1=1px于常规，H=100。JSON 每房键为 R2-01 等，值为 {floors:[[x_min,x_max,y],...],spawn:[x,y],things:[{id,x,y},...],...}，平面采上沿，左右端点均计。R2-01 升台 x=-225..225 y=0，圆盘西接圣堂到-830、东到+830，西阶每级下降+20，东栅杆 x560。主场宽镜头能见+-1040，y=-962..208，普通16H镜头+-800 y=-740..160。门序合并脚本不改源。单房文件严格写 02_Regions/0*/Survey/Room/R2-01.svg。

2026-12-21 00:09 UTC · 交互页面 Playwright 211 事件、升井与 603 暂淹、模拟脚本 220 室逐项已过。需要 LD_LIBRARY_PATH=/tmp/bellsurvey/apt/usr/lib/x86_64-linux-gnu FONTCONFIG_FILE=/tmp/bellsurvey/fontconfig.conf PLAYWRIGHT_BROWSERS_PATH=/tmp/bp-browser /tmp/bp/bin/python /tmp/bellsurvey/test.py。单房 data/rooms/01.txt、02.txt 手绘几何与说明已存，格式见首行。原房注可按段短读 python3 /tmp/bellsurvey/info 301 336 90。

2026-12-21 05:19 UTC · 衔接旧稿。修正 D0/D5 洛克站位、D1 汤碗钟匠与东闩、R2-16 由洞外向内看同组破链的尾高。data/rooms/03.txt 与 04.txt 完成，1–4 区共 114 间，四个数的面段是左端、右端、左高、右高的直坡。D2、D3 局部坐标和门槛按 D_anchors 绑定。按独审要求 D3 为 B 先、D4 为 A 先。下一步补 05–07，建立单房脚本与审查。当前可用 python3 tools/render.py 和 /tmp/bellsurvey/info。
