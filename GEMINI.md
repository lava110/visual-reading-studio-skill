# Visual Reading Studio（视觉化阅读）v3.1 · 导演制片、多机位摄影与电影剪辑规范

将静态 2D **群像叙事名画**转化为**100% 忠于原作笔触、以真实物理摄影机系统与电影蒙太奇剪辑语言重塑读画体验、支持 60fps 实时交互与 1080p 展陈级 MP4 直出**的「视觉化阅读（Visual Reading）」作品。本文件作为仓库根目录指令，供 Google AI Studio（Build 模式）与本地开发自动读取并严格执行。

> **v3.1 核心突破（从“图层思维”全面升级为“导演 · 摄影 · 剪辑制片体系”）**：
> 1. **以剧本定机位、以机位定「场景×群组」结构化分层（不盲目降维、绝不切碎人脸）**：先拆建筑空间纵深骨架，再按**物理接触闭环**划分叙事人物群组——绝不在交错人脸、手势或衣袍之间硬切，更**绝对禁止代码矩形框裁切、直线截断与纯灰剪影填洞**（`scripts/clean_layer.py --strict` 自动拦截）；
> 2. **五套物理摄影机系统（Camera Rigs）**：`dolly_track`（轨道滑轨平移检阅整排群像）、`steadicam`（斯坦尼康步入画境呼吸漂移）、`macro_probe`（`14°–21°` 微距探针强浮雕笔触特写）、`tripod_lock`（三脚架绝对静止定镜凝视）、`crane_jib`（大型升降摇臂）；
> 3. **真正的电影剪辑引擎（告别“死图盖活图”与 PPT 翻页感）**：
>    - **真·动态双机叠化（Live Dual-Render Dissolve）**：叠化期间 A/B 两台摄影机同时活态缓移、水乳交融；
>    - **干净硬切（`hard_cut`）+ 跨器材/跨尺度反差法则**：宏微跳切、视线正反打、动极而静；
>    - **错位展签呼吸（L-Cut Caption Stagger）**：切镜前 0.35s 旧展签提前退场，新镜头先给 0.58s 纯视觉冲击空白，新展签再优雅浮现；
> 4. **UV 精确锁定 + 零重叠守卫 + 问答式渐进微观双屏**：双屏不再盲算 3D 坐标，直接用归一化原画 `uv` 与微观视窗 `boxH` 锁死手势/眼神局部，引擎内置零重叠守卫彻底杜绝“左右复制同一人群”；采用「左屏先独停提问 → 优雅推开右屏作答」问答节奏，期间自动隐去左上角常驻铭牌防止撞字。

---

## 一、仓库标准目录结构

```text
visual-reading-studio/
├── GEMINI.md                  # 本规范文件（AI Studio 自动读取的全局规则）
├── index.html                 # 默认入口（自动跳转至 viewer.html 并透传 ?story= 参数）
├── viewer.html                # v3.1 多机位渲染、真动态剪辑、问答双屏与 1080p MP4 引擎（严禁写死画作数据）
├── server.py                  # 本地运行时的免弹窗静默写盘服务（POST /api/save-story）
├── scripts/
│   ├── clean_layer.py         # v3.1 确定性洗边、1:1 原图回采 + 直线硬切/纯灰补洞自动审计拦截脚本
│   └── generate_music.py      # Gemini API Lyria 3.5 真实交响/室内乐生成脚本（四型分化矩阵）
└── stories/
    ├── story_template.json    # v3.1 标准剧本模板（含五套摄影机、硬切/真叠化、UV 问答双屏与解构线）
    ├── adoration.json         # 基准作品：《三博士来朝》十幕完整剧本
    └── adoration_assets/      # 分层资产目录（L1 ~ Ln + bgm.mp3）
```

---

## 二、v3.1 核心制片规范：镜头模式智能路由 + 五套物理摄影机

### 1. 镜头模式智能路由（保留一镜到底与电影剪辑双轨）

AI 在 Step 1 读画阶段按三因子（空间连续性 × 人物量级与画幅跨度 × 思想叙事结构）决策 `artwork.cameraMode`：

| `artwork.cameraMode` | 适用画作与判定条件 | 镜头与剪辑行为 |
| :--- | :--- | :--- |
| **`continuous_oner`**<br>（一镜到底长镜头） | 单一强凝聚力动作/构图漩涡（`Unified`），人物间距紧凑、`aspect < 1.35`（如《三博士来朝》《夜巡》《自由引导人民》） | 全程单条连续样条巡礼，零剪辑切换；靠摄影机手感变换、节奏变速、静态拉焦与柔边聚光池完成起承转合 |
| **`editorial_montage`**<br>（电影蒙太奇剪辑） | 百科全书式多组团群像（`Multi-Cluster`，人数 `> 25` 或独立学派 `>= 4`），宽画幅（`aspect >= 1.35`）或鲜明二元思辨对照（如《雅典学院》《最后的晚餐》） | 组合五套摄影机 + **干净硬切 / 真动态双机叠化 / 呼吸黑场**（全片克制在 3–5 次内）+ **1 次 UV 问答式微观双屏** + L-Cut 错位展签 |
| **`hybrid_cinema`**<br>（混合叙事模式） | 主体群像紧密连贯，但存在空间隔离的隐喻区（如《宫娥》镜中君王/门廊剪影） | 主体群像内部长镜头连贯推进，跨隐喻时空时切入 1–2 次真动态叠化或微距硬切 |

### 2. 五套物理摄影机系统（每个 `shot` 必须明确指定 `rig`）

**剪辑之所以震撼，核心在于不同物理器材与景别尺度的切换，而非在雷同中景间来回跳转。**

| 摄影机标识 (`rig`) | 物理运动与光学特征 | 典型导演用途 |
| :--- | :--- | :--- |
| **`dolly_track`**<br>轨道滑轨机 | 零横滚、严格锁定视高、沿水平轨道恒速平行横移（`FOV 29°–33°`） | **横向检阅一整排连贯站立群像**（如《雅典学院》上层平台哲人长廊、《最后的晚餐》长桌众徒），无需强拆人物即可展现极高电影质感的空间游移 |
| **`steadicam`**<br>斯坦尼康稳定器 | 低频多谐波柔和步行呼吸漂移 + 入弯微倾，自带“步入画境”临场感 | 穿行于前景独立组团与石阶之间、跟随人群冲锋动势 |
| **`macro_probe`**<br>微距探针镜头 | 开放 **`14°–21°` 超窄微距焦段**、超浅景深（1.5x 散景倍率）、自动增强 1.48x 掠射光微法线笔触浮雕感 | 凝视大师笔触的灵魂局部——手指、眼神、书卷乐理图、武器肌理与衣褶厚涂 |
| **`tripod_lock`**<br>三脚架固定定镜 | 机身绝对纹丝不动（零漂移、零横滚），纯靠静态拉焦、同层聚光池或 3D 解构线引导视线 | 营造“动极而静”的古典仪式感，与画外目光或核心主角独处凝视 |
| **`crane_jib`**<br>大型升降摇臂 | 宏大平滑的垂直升降与俯仰弧线 | 开篇从前景石阶缓缓升起揭示宏阔穹顶，或终幕平稳拉回全景定格 |

### 3. 电影剪辑三项核心法则（`editorial_montage` / `hybrid_cinema` 必守）
1. **剪辑必须制造器材/尺度反差（严禁雷同中景互切）**：
   - **宏微尺度跳切**：`crane_jib` 穹顶大全景 → `hard_cut`（干净硬切）→ `macro_probe` 极近微距凝视手部或书卷；
   - **视线正反打**：近景看学者凝望或指向某处 → `hard_cut` 切入其注视的对象；
   - **动静节奏骤转**：`dolly_track` 滑轨扫过争辩群贤 → `breath_cut`（0.75s 呼吸气口）→ `tripod_lock` 三脚架绝对静止凝视角落独行者或画家自画像。
2. **真动态双机叠化（`dissolve`, 1.4s）**：用于跨越学派或思想承接的抒情连接，A/B 两机同时活态运镜融接。
3. **UV 精确锁定的问答式微观双屏（`diptychs[]`，全片最多 1 次）**：
   - 必须使用归一化原画坐标 `uv: [u, v]` + 微观视窗比例 `boxH`（严格控制在 **`0.14 ~ 0.24`**，即只框选核心手势、面部或关键局部）+ `z`（目标层深度），**严禁再手写远处 `cam` 坐标拍出两半相同的复制群像**。
   - 默认启用 `staggered: true`（左屏先独停 1.5 秒“提出问题”，再优雅推开右屏“给出答案”），引擎内置**零重叠守卫**，自动保证左右视野重叠率 `<= 12%` 并隐去左上角常驻铭牌。

---

## 三、导演制片 6 步标准流水线（SOP）

当用户提供一幅新群像名画并要求制作「视觉化阅读」项目时，**严禁修改 `viewer.html` 核心引擎**，严格按以下 6 步执行：

### Step 1：权威美术史解读、故事架构与镜头规划（先想怎么讲故事、用什么器材，再拆层！）
1. **权威美术史读画**：明确画作背景、核心隐喻、所有关键人物的身份、手势、视线链与隐藏几何秩序。
2. **确立介质、主光向与镜头路由**：设定 `artwork.medium`（`oil_impasto` / `wood_panel` / `fresco`）、`environment.keyLightDir`、`artwork.archetype` 与 `artwork.cameraMode`。
3. **制定《导演分场与摄影机规划表》**：在拆任何一张图之前，先定清每幕用什么 `rig`（例如哪一段用 `dolly_track` 轨道平移检阅站立群像、哪一段用 `steadicam` 穿行前景、哪两处用 `macro_probe` 切入微距手势/眼神、哪一处用 UV 微观双屏对照）。

---

### Step 2：「场景纵深 × 叙事群组」结构化分层规范（不降维、不切碎、零矩形硬切）

**不再为了凑层数乱砍人物，也不为了偷懒强压成 3 层。** 按以下两步结构化拆层：
1. **先拆场景纵深骨架**：厘清建筑或自然空间的真实进深（前景阶梯/栏杆 → 中景柱廊/拱门 → 远景穹顶/天空）。
2. **再按「物理接触闭环」划分叙事人物群组**：
   - **空间彼此独立的人物组团**（中间隔着阶梯、地面或明显空隙）按真实纵深分置不同层（5 层、6 层均可，不设僵化上限）；
   - **肩并肩、手搭肩、衣袍紧密交错的同一戏剧组团**（如毕达哥拉斯与围观弟子、柏拉图与两侧上层站立哲人长廊）**作为一个完整人物群组留在同一层**，配合 `dolly_track` 滑轨平移和同层聚光池逐一展现，**绝不在任何人脸、头部、手势与交叠衣袖之间下刀**！
3. **四大不可违背的拆层工程铁律**：
   - **铁律 A（握持绑定）**：旗帜、武器、书卷、天球仪、圆规与伸出的手臂必须与持有人同层，先列《道具绑定表》。
   - **铁律 B（绝对禁绝矩形框硬裁与纯灰剪影补洞）**：严禁任何代码级 Bounding Box 矩形裁剪、直线切平衣袍/手臂或用纯灰色块填充前景人物！所有人物层必须由语义模型基于自然轮廓配合互斥纯色幕布 **`#FF00FF`** 隔离，再经 `scripts/clean_layer.py clean --strict` 洗边、1:1 原图回采并**通过直线硬切与纯灰补洞自动审计**！若 `audit` 报错，必须重新调整群组合并方案并重拆，严禁带病上线。
   - **铁律 C（严禁人物层 AI 脑补）**：仅允许对远景环境底图 `Ln` 做语义补全；所有人物层 100% 忠于原图像素。
   - **铁律 D（严禁涂抹删除原画物体）**：绝不得为回避错层而擦除原画中本就存在的任何物体。

#### 清洗与强制审计命令（每层必跑）
```bash
# 1. 清洗单层 + 1:1 原图像素回采 + 严格拦截直线硬切/纯灰补洞
python3 scripts/clean_layer.py clean   --orig original_painting.jpg   --matte raw_L2_magenta.png   --out stories/<id>_assets/L2_cluster.png   --mode auto --chroma "#FF00FF"   --alpha-floor 0.22 --min-area-ratio 0.0020 --erode 1 --strict

# 2. 全部图层 t=0 零位移叠加核验 + 全层硬切审计
python3 scripts/clean_layer.py verify   --orig original_painting.jpg   --layers L1.png L2.png ... Ln_bg.jpg   --diff-out verify_diff.png --strict
```

#### 标准化拆层 Prompt 母版（互斥纯色净边版）
- **前景 / 中景完整群组层（`L1` ~ `L(n-1)`，互斥纯色隔离，再经 `clean_layer.py --strict` 转 1:1 透明 PNG）**：
```text
Edit [input_image] to isolate ONLY [target complete narrative cluster AND ALL hand-held props bound to them, keeping every overlapping face, head, hand, and robe in this cluster 100% intact] against a flat, solid, uniform pure magenta background (#FF00FF) for 3D multi-plane parallax matting. Follow organic natural silhouettes strictly (NEVER slice straight vertical/horizontal lines across any figure, robe, head, or hand; NEVER leave flat gray silhouette patches). Completely replace ALL architectural vertical columns, wall niches, arches, stairs, gaps between heads, and other figures outside this cluster with solid uniform #FF00FF. STRICTLY preserve exact 1:1 original positions, scale, brushwork, and lighting (do NOT repaint faces or hallucinate occluded body parts). Preserve exact aspect ratio.
```

- **远景环境底图剥离与补全（`Ln`，保存为 JPG）**：
```text
Edit [input_image] to create a clean far-background environment plate for 3D multi-plane parallax by completely removing [all foreground and midground figure clusters and held props], while strictly preserving [distant architecture, arches, columns, walls, floor/stair bases assigned to background, sky, and horizon elements] in their exact 1:1 original positions and proportions. Seamlessly reconstruct and inpaint ONLY the occluded architectural/environmental background behind the removed figures using matching [original medium, brushwork, and lighting tone]. Do NOT add new people, prominent objects, text, or borders. Preserve exact aspect ratio.
```

---

### Step 3：空间密度自适应 Z 轴纵深与画幅自动适配
- **开阔场景群像**（如《三博士来朝》）：总纵深 `10 ~ 13m`（`L1: +3.45` 至 `L6: -9.30`）。
- **密集人物/建筑群像**（如《夜巡》《自由引导人民》《雅典学院》《最后的晚餐》）：压缩人物层在 `0 ~ 3.5m` 区间内（如 `L1: +1.55, L2: +0.55, L3: -0.45, L4: -1.55, L5(建筑底图): -4.20`），防暴露未补全空腔。
- **画幅自动对齐**：`artwork.aspect` 填写原画 `width / height`（未填时引擎自动读取首图比例）。

---

### Step 4：编写 `stories/<artwork_id>.json`（五种构图语法 + 五套摄影机 + 3D 解构线 + UV 问答双屏）
- **前台展签（`chapters[].title`、`chapters[].desc` 与 `diptychs[].left/right.label`）——纯粹的美术馆导览语言**：
  - **绝对禁用任何摄影与剪辑术语**：`前景压角`、`静态拉焦`、`虚化`、`实焦`、`焦点`、`机位`、`镜头`、`滑轨`、`斯坦尼康`、`微距`、`三脚架`、`硬切`、`叠化`、`双屏`、`剪辑`、`转场`、`特写`、`景深`、`散景`、`三分线`、`画框之外`、`平视定格`等。
  - 每幕 `desc` 控制在 **45–68 个汉字**；可配置 `audioEnergy`（`0.20 ~ 1.20`，静默留白幕设 `0.25 ~ 0.35`）。
- **后台分镜（`shots[]`）**：每帧写清 `rig`、`composition`（5 种构图语法之一：`center_monumental` / `thirds_offset` / `foreground_framing` / `diagonal_dynamic` / `isolated_closeup`）、`elevation`、`intent`，及按需标注 `cutType`（`hard_cut` / `dissolve` / `breath_cut`）。
- **3D 隐形解构线（`analyticalOverlays[]`）**：精选 1–2 处，采用 `space: "painting"` 归一化坐标锁死原作透视或视线结构，渐绘停留 2.5–4.5 秒后消散。

---

### Step 5：真实器乐配乐规范（严禁代码数学合成 · 四型分化矩阵 + Lyria 3.5）
- **绝对禁令（Anti-Synth Rule）**：严禁使用 Python 数学振荡器/正弦波脚本伪造 `bgm.mp3`。
- 需要生成配乐时，调用 `scripts/generate_music.py`（使用 `lyria-3.5`，严禁调用已弃用的 `lyria-realtime-exp`），按四型分化矩阵匹配：`romantic_epic_march`（108–122 BPM 冲锋铜管定音鼓）/ `baroque_ceremonial`（92–104 BPM 小军鼓羽管键琴）/ `renaissance_polyphony`（86–98 BPM 鲁特琴复调管风琴）/ `sacred_contemplative`（64–74 BPM 独奏古大提琴留白）；若环境无权限或用户暂不处理音乐，如实留空即可。

---

### Step 6：导演监视器精调、剧照抓拍与 1080p MP4 直出
- 在 `viewer.html` 右上角开启「取景器」，可自由飞控并随时切换每帧的**物理摄影机（`dirRig`）、微距焦段（低至 `14°`）、转场类型（`dirCutType`）、散景倍率（`bokehMult`）**，开启三分线/黄金分割/左下展签安全区辅助线，一键导出 1080p 高清剧照或静默写盘更新剧本。

---

## 四、15 条不可违背的工程与艺术底线（Hard Gates）

1. **展签纯粹读画、零摄影与剪辑术语**：前台展签与双画框铭牌仅解读画作本身，严禁出现任何摄影机、分镜、构图术与剪辑黑话；导演意图仅存后台 `shots[].intent`。
2. **结构化分群与零矩形硬切/零灰块填洞**：先定剧本机位、再拆场景骨架与物理接触闭环群组；**严禁切碎人脸/头部/手势、严禁代码矩形硬裁或纯灰剪影填洞**，所有前景层必须通过 `scripts/clean_layer.py --strict` 审计。
3. **1:1 像素零漂移与宽高比保真**：所有图层保持原画严格宽高比，通过 `verify --strict` 零位移核验。
4. **握持绑定与互斥纯色净边回采**：手持道具必须与持有人同层；建筑/浅色壁画人物层须用互斥纯色幕布隔离并由 `clean_layer.py` 做 1:1 原图像素回采。
5. **严禁人物层 AI 脑补与严禁涂抹删除原画物体**：仅允许对远景底图 `Ln` 补全；严禁杜撰遮挡肢体，更严禁为回避错层而抹除原画原有元素。
6. **五套摄影机反差与克制剪辑**：按三因子智能路由选择镜头模式；剪辑模式下每次 `hard_cut` / `dissolve` / `breath_cut` 必须带来器材或景别尺度反差，全片转场克制在 3–5 次内。
7. **UV 精确微观双屏 + 零重叠守卫**：双屏必须使用归一化 `uv` + 微观 `boxH`（`0.14–0.24`）聚焦手势或跨画幅对照，经引擎零重叠守卫确保左右视野绝不重复复制，并采用问答式渐进分屏且自动隐去左上常驻铭牌。
8. **真动态双机叠化与 L-Cut 错位展签**：严禁静帧死图叠化；切镜前后自动触发 L-Cut 提前退字与 0.58s 纯视觉冲击气口。
9. **严禁代码数学合成伪造配乐**：禁止 Python 正弦波脚本合成 `bgm.mp3`，须接入 `lyria-3.5` 或真实音频。
10. **密度自适应 Z 轴纵深**：密集人群画作压缩人物层至 `3.5m` 内，防暴露未补全空腔。
11. **纯净暗场、物理材质、掠射光与胶片质感**：严禁程序化地面与 3D 舞台黑边；按画作介质施加亮度非线性反光，启用物理掠射光微角巡扫（`macro_probe` 自动强化微浮雕），叠入 2%–3% 动态胶片颗粒与光学暗角。
12. **原作锁向光场与同层柔边聚光池**：主光锁定 `keyLightDir`；特写联动跨层压暗（`focusDim`）与同层柔边聚光池（`focusPool`），序幕与终幕自动还原 100% 原画色彩。
13. **3D 隐形解构线克制浮现**：`analyticalOverlays` 采用归一化原画坐标精确锁死结构，渐绘停留 2.5–4.5 秒后消散。
14. **安全焦段与片头片尾仪式**：常规镜头 `FOV` 锁定 `25.5° ~ 36.0°`，**仅 `macro_probe` 微距镜头开放 `14° ~ 21°` 超窄特写**；终幕绝对平视定格并衔接片头片名淡入与片尾音画同步渐弱。
15. **出版物级排版与跨环境稳定 1080p MP4 录制**：无衬线黑体 + 左侧 `1.5px` 暖金垂线锚点 + 20–24 字窄栏；偶数 1080p、静态文字缓存、`start(1000)` 切片 + 视口内 `2px×2px` 透明挂载 + `captureStream(30)`，且五套摄影机、真动态叠化、问答双屏与 3D 解构线 100% 同步烧录成片。
