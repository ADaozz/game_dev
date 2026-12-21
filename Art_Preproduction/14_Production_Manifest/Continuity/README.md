# 角色与镜头连续性

直接打开 [角色册](../../03_Characters/Register/index.html#D4)。图像和图纸按相对路径读取，保留项目目录结构即可离线查阅。正文按钮显示对应行原文，原图与矢量图版可以单独打开。图册按剧情校核镜头条件，画面是否通过独立审查另见[绘画试版复核](../../13_Reviews/D_Audit/Recast/复核.html)。

| 入口 | 绑定时刻 | 最容易错画之处 |
|---|---|---|
| [D0](../../03_Characters/Register/index.html#D0) | SB01，R1-14，初次抵达 | 四件原装，完整 1.35H 太刀没有黑铁箍。双伴在场，双颊朱穗完整。以根目录五张原稿为准。 |
| [D1](../../03_Characters/Register/index.html#D1) | SB13，R2-01，第十天抬头 | 老钟匠在西壁，三只汤碗在固定外圈。猎人无四件，临时包扎的残柄 0.67H，双伴均失散。 |
| [D2](../../03_Characters/Register/index.html#D2) | RETURN，R3-03，矿工迁入后 | A1 与猫已归，单箍中刃 1.02H，龙未归。独行的第一次俯瞰另见 [SB14](../../03_Characters/Register/index.html#SB14)。 |
| [D3](../../03_Characters/Register/index.html#D3) | BFIRST，R4-02，先走桥关 | A1+A3，桥翼落座，斜轨解制动，天车臂仍上仰。骨渠未排水。 |
| [D4](../../03_Characters/Register/index.html#D4) | SB21，R7-05，先走水院 | A1+A2，锋尖装袋，手中仍是 1.02H。龙入镜尚未归队。图一取伏姿、钩喙、羽束、鞍色与喉焰。伤情对照 AshPlume，体尺按比例图。 |
| [D5](../../03_Characters/Register/index.html#D5) | SB33a，R1-14，凡铁交错前 | 四楔已毁，刀保留双箍，领针在热阀上。未接锤。下一拍 [SB33](../../03_Characters/Register/index.html#SB33) 才接触。 |

D3 与 D4 是两份平行存档，不能按编号顺接。D1_Wake 与 D2_Laundry 仅作绘画试版。SilverBraid 是及腰长辫的动作底层，Coppers 的原装与补针缺币分列。图册中的人物图和动作试版独立展示，不表示同场、同尺或全套穿戴已经验收。

## 读表

- [镜头与路线](../../03_Characters/Register/index.html#timeline) 可按房号、编号、人物、刀型和伙伴状态检索。174 个镜头节点另有 6 个 D 入口，合计 180 条。[timeline.csv](timeline.csv) 可直接交给表格软件。[states.json](states.json) 保留完整结构。
- [人物名册](../../03_Characters/Register/index.html#cast) 和 [cast.csv](cast.csv) 列出人物谱系 C01–C16、病人及旧猎人遗骨、B01–B08 生物与敌械，按分型共 30 项。入镜条目逐项核对 visible。工位痕迹、生态参照只关联环境，不新增人物出场或固定刷怪点。编号 B01 的野狗与 B-01 的刀型分属不同编号体系。
- [器具演化](../../03_Characters/Register/index.html#gear) 引用 05 的 gear.csv 与原始 SVG。B-05 是布包里的 0.33H 锋尖，不是手中刀型。试切回收顺序和楔毁顺序，掩码从左到右读 A4、A3、A2、A1。[permutations.csv](permutations.csv) 记录 144 条技术组合，不增加剧情节点。
- 镜头的 prev 是演示线路前一拍，before 是已有事件，delta 是当拍新增，events 为两者相接。nextNodes 为已登记的后续取景选择，不等于游戏通路列表。人物 visible 与 joined 分开计算。C 的序章空值表示相应的成长计数尚未写入，原装在队情况看 cat 和 mount。
- 地图事件 W、已知证据 K 和同行成长 C 不可相互替代。W1 到 W4 仅在镜头事件列中简写四次主动楔毁，与地图 W_ 开头的世界变量分列。G12_mechanical 是复压、解配重、解制动，G12_pin_sequence 另需领针知识，G12 表示登台已发生。引文的首字对应剧情、地图、照明、人物、生物、装备和世界变化，数字是从 1 开始计算的原文件行号。
- 三只汤碗、人物分期构图、取景房号和镜头衔接有制作选择。原始叙事和地图逻辑仍归根目录文档。图一只补充鹭鹰龙设定，风格沿用 [D3–D5 唯一母版](../Prompts/D.txt)。

## 再生产

在工作区根目录使用 Python 3.10 或更高版本，编译只需标准库。

~~~sh
python3 -B Art_Preproduction/14_Production_Manifest/Continuity/build.py
python3 -B Art_Preproduction/14_Production_Manifest/Continuity/build.py --check
~~~

第一条更新 states.json、timeline.csv、cast.csv、permutations.csv 和角色册 index.html。第二条在内存重算并逐字节比较，全程只读。修改 shots.psv、alternates.psv、cast.psv 或 viewer.html.in 后重跑。不要手改生成文件。原始角色图、设定文、房间表、装备图版、D3–D5 指纹表均为输入。

校验包括八份根目录来源、D3–D5 哈希、220 房分区数量和引用、36 个分镜主编号、前置条件、角色损伤、武器与契具、伙伴归队、NPC 迁移、建筑状态、60 条器具记录和矢量图锚点。测试还会枚举六种回收顺序与二十四种终局顺序，检查 16 种穿戴掩码，并向私有副本注入 25 条错误。全套校验只保证数据关系与资源引用，单帧造型、遮挡、脚底与光照另由审片确认。

浏览器测试可选，运行时需要本机 Node、Playwright 与 Chrome。也可设置 CHROME_PATH 直接指定 Chromium 可执行文件。测试创建无持久配置的浏览器上下文，断网读取本地文件，不启动服务。

~~~sh
node Art_Preproduction/14_Production_Manifest/Continuity/browser-test.cjs
~~~
