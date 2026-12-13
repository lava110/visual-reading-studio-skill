# Visual Reading Studio（视觉化阅读）v2.4 · 美术史语义导演与群像展陈规范

将静态 2D **群像叙事名画**转化为**100% 忠于原作笔触、具备美术馆展陈电影质感与电影级关系构图、支持 60fps 实时交互与 1080p 音画字幕 MP4 直出**的「视觉化阅读（Visual Reading）」作品。本文件作为仓库根目录指令，供 Google AI Studio（Build 模式）与本地开发自动读取并严格执行。

> **v2.4 核心修复与升级（聚焦解决建筑残影 & 音乐同质化两大瓶颈）**：
> 1. **彻底根治建筑残影与白边光晕**：浅色壁画/建筑群像（如《雅典学院》）升级为**「互斥纯色幕布隔离（`#FF00FF`）+ `scripts/clean_layer.py` 连通域清渣 + 1px 去晕 + 1:1 原图像素回采」**，配合 `viewer.html` 渲染器内置微距净边阀；
> 2. **严禁纯代码数学波形合成伪造配乐**：明令禁止使用 Python 正弦波/谐波脚本拼凑“塑料垫乐”；必须通过 `scripts/generate_music.py` 调用 Gemini API **`lyria-3.5`**（支持多模态读图谱曲、44.1kHz 立体声 2 分钟完整叙事曲，严禁调用已下线的 `lyria-realtime-exp`），并严格按**「四型配乐分化矩阵」**拉开不同名画的节奏与配器反差；
> 3. **完整继承 v2.3 全部底线**：展签零摄影术语、严禁人物层脑补、严禁涂抹删除原画物体、无 3D 舞台黑边、导演构图引导线与一键 1080p 剧照抓拍。

---

## 一、仓库标准目录结构

```text
visual-reading-studio/
├── GEMINI.md                  # 本规范文件（AI Studio 自动读取的全局规则）
├── index.html                 # 默认入口（自动跳转至 viewer.html 并透传 ?story= 参数）
├── viewer.html                # 通用 3D 渲染、导演监视器与 1080p 展陈短片录制引擎（严禁写死画作数据）
├── server.py                  # 本地运行时的免弹窗静默写盘服务（POST /api/save-story）
├── scripts/
│   ├── clean_layer.py         # v2.4 确定性洗边、连通域去建筑残影、1:1 原图像素回采与 t=0 叠加核验脚本
│   └── generate_music.py      # v2.4 Gemini API Lyria 3.5 真实交响/室内乐生成脚本（含四型分化模板）
└── stories/
    ├── story_template.json    # 新画作空白剧本模板（v2.4 含 alphaChoke 与 audioEnergy 动态声场）
    ├── adoration.json         # 基准作品：《三博士来朝》十幕完整剧本
    └── adoration_assets/      # 分层资产目录（L1 ~ Ln + bgm.mp3）
```

---

## 二、美术史语义驱动的 6 步标准流水线（SOP）

当用户提供一幅新群像名画并要求制作「视觉化阅读」项目时，**严禁修改 `viewer.html` 核心引擎**，严格按以下 6 步执行：

### Step 1：权威美术史语义检索与画作基因判读（先懂画、再定镜）

严禁凭第一印象臆测画意。先结合权威美术史资料完成三项判读：
1. **创作意图与历史语境**：明确画作诞生的时代事件、画家隐喻、所有关键人物的身份、手势与视线方向，以及值得凝视的象征细节（眼神、手部动作、武器、服饰或地面道具）。
2. **物理介质与原作主光向**：
   - `artwork.medium` 三选一：`oil_impasto`（厚涂油画：亮部清漆微光、暗部吸光）/ `wood_panel`（木板底稿/坦培拉：温润丝缎）/ `fresco`（湿壁画：矿物质哑光）。
   - `environment.keyLightDir`：锁定原作真实主光方向向量 `[x, y, z]`，严禁让镜头自带“头灯”破坏大师明暗秩序。
3. **群像构图原型归类**：

| 群像构图原型 | 代表作 | 整体动线骨架 |
| :--- | :--- | :--- |
| **1. 中心金字塔汇聚型** | 《三博士来朝》《雅典学院》 | 边缘引路人切入 → 视线向圆心收束 → 核心主角独立慢镜 → 群像横扫 → 穿景揭示远景 → 平视归位 |
| **2. 前冲破框推进型** | 《夜巡》《自由引导人民》 | 顺主角团行进轴线迎面切入 → 贴近动作与手势 → 沿光线切入中景“光点”与人物关系 → 纵深拉出，忌大角度侧绕 |
| **3. 横向戏剧对峙型** | 《最后的晚餐》《荷拉斯兄弟之誓》 | 低速轨道横移（Tracking Shot）+ 组团静态拉焦接力，凸显左右阵营的手势与情绪张力 |
| **4. 多光源环形剧场型** | 《宫娥》《杜尔博士的解剖学课》 | 以光源链条或镜面视线为线索，在前景观者、核心主体与背景人物间做深度拉焦切换 |

---

### Step 2：电影分镜设计——五种构图语法词典与语义推导

彻底戒除“把每个人物都怼到屏幕正中央”的证件照思维。在编写每一幕三维坐标前，先基于 Step 1 的画意语义从以下 **5 种电影构图语法** 中按需选配（记录在后台 `shots[]` 中，**绝不写进前台展签文案**）：

| 构图语法 (`composition`) | 适用语义场景 | 3D 机位与画面关系策略 |
| :--- | :--- | :--- |
| **`center_monumental`**（中心纪念碑构图） | 序幕全景、终幕定格、神圣核心或纪念碑式象征人物 | 主体居中，水平或依语义微仰，强调庄严、秩序与压迫感 |
| **`thirds_offset`**（三分法偏置构图） | 行进冲锋、视线引导、或需要优雅避让左下角展签区的叙事幕 | 实焦主体偏置右侧三分线附近，顺人物朝向或视线留出呼吸负空间，左下角让予虚化环境与金线展签 |
| **`foreground_framing`**（前景压角关系构图） | 揭示多名人物之间的戏剧张力与宿命呼应（新视觉读画体验） | 借近层人物虚化压角做前景框，实焦落于中景主体，背景保留另一核心人物的散景巨影，一镜读懂三层关系 |
| **`diagonal_dynamic`**（对角线动势构图） | 旗杆、长矛、挥臂、阶梯或街垒冲突等强烈动态场景 | 镜头顺武器或躯干斜线切入，强化方向感与爆发力 |
| **`isolated_closeup`**（极简孤立特写） | **绝对主角独白**、情感极点、关键手势/眼神/笔触细节 | 肖像长焦（`25.5°–27.5°`）+ 焦点呼吸压暗，让喧嚣在散景中退场，留出观者与大师笔触一对一凝视的呼吸感 |

#### 导演调度四项语义策略（服从画意，非教条）
1. **关系构图与绝对主角独白交替**：配角与群像呼应幕多用 `foreground_framing`；画作**绝对主角或核心画眼**必须保留独立的 `isolated_closeup` 或 `center_monumental` 慢镜幕。
2. **视高与视线留白服从画意**：仰望崇高象征时微仰（`cam.y < look.y`），展现战局压迫或群像格局时微俯，平等对话与笔触凝视时平视；顺人物注视/冲锋方向留出负空间。
3. **语义重点遇接缝时的防穿帮策略（禁止抹除原画）**：重要细节若紧贴同色接触面，只能采用：① 拆层时将支撑物明确归属正确深度层；② 运镜时以微推/静态拉焦替代大角度横移。
4. **“先拉焦、再运镜”的静态拉焦**：在关键视线接力或情绪转折处，安排 1–2 次同机位静态拉焦（相邻两帧 `cam` 相同、仅平滑移动 `focusZ`）。

---

### Step 3：AI 语义拆层 + 确定性洗边工艺（四大铁律 + 互斥纯色幕布两步法）

#### 铁律 A：拆层前强制「道具绑定清单预审」（Hand-Held Binding）
- **绝对禁止将人物与手中握持的道具拆分到不同纵深层**（旗帜、长矛、火枪、双枪、猎枪、宝剑、权杖、书卷、天球仪、圆规、伸出的手臂）。
- **执行前必须先输出《道具绑定表》**，逐一列明每件跨区道具绑定到持有人所在的图层 ID，并显式声明人物脚下延伸的木板、阶梯、碎石街垒归属哪一层。
- 只有**无人物手持的独立空间物**（树冠、拱门、石柱、垂幔）才允许单独拆作穿行层。

#### 铁律 B：浅色湿壁画/建筑群像采用「互斥纯色幕布 + 程序化洗边 + 1:1 原图回采」
扩散图像模型直接输出透明 PNG 时，在浅色湿壁画（如《雅典学院》）人物头顶极易残留半透明石柱竖纹、灰雾与白边光晕。**强制升级为确定性两步法**：
1. **第一步（互斥纯色幕布隔离）**：要求图像模型将目标人物团块完整保留，其余所有区域（**包括人物头顶上方和人物肩隙间的石柱、壁龛、拱门线脚与墙面竖纹**）全部替换为画中绝对不存在的高饱和纯洋红 **`#FF00FF`**（若画中有洋红衣袍则改用纯荧光绿 **`#00FF00`**）。
2. **第二步（运行 `scripts/clean_layer.py` 洗边与 1:1 原图回采）**：
```bash
python3 scripts/clean_layer.py clean   --orig original_painting.jpg   --matte raw_L2_magenta.png   --out stories/<id>_assets/L2_cluster.png   --mode auto --chroma "#FF00FF"   --alpha-floor 0.22 --min-area-ratio 0.0020 --erode 1
```
*(浅色高调湿壁画如《雅典学院》可将 `--erode` 设为 `2`、`--alpha-floor` 设为 `0.26`，彻底斩断头顶建筑残影与白边光晕；同时脚本直接从 `--orig` 回采 RGB 像素，确保 100% 原作笔触、零洋红溢色、零人脸微变形。)*
3. **零位移叠加核验**：所有图层清洗完成后，执行 `verify` 命令做 `t = 0` 原位叠合校验：
```bash
python3 scripts/clean_layer.py verify   --orig original_painting.jpg   --layers L1.png L2.png ... Ln_bg.jpg   --diff-out verify_diff.png
```

#### 铁律 C：严禁人物层 AI 脑补（100% 忠于原作像素）
- **仅允许对最终远景环境底图 `Ln`（墙面、拱门、天空、地面、远山、远景硝烟）进行语义补全**；所有人物层严格忠于原作像素，严禁杜撰被遮挡的肢体、五官或衣褶。

#### 铁律 D：严禁涂抹或删除原画中本就存在的物体（零容忍篡改名画）
- 遇到同色接触物错吸进错误图层时，**绝对禁止用涂抹、擦除或直接删除的方式“消灭问题”**；只能迁移至正确深度层或微调运镜视差，若受模型边界限制宁可如实标注并保留原貌，绝不篡改名画。

#### 标准化拆层 Prompt 母版（v2.4 建筑群像净边版）
- **前景 / 中景团块层（`L1` ~ `L(n-1)`，互斥纯色隔离，再经 `clean_layer.py` 转 1:1 透明 PNG）**：
```text
Edit [input_image] to isolate ONLY [target depth cluster AND ALL hand-held props explicitly bound to them, e.g., flags, weapons, scrolls, globes, outstretched arms] against a flat, solid, uniform pure magenta background (#FF00FF) for 3D multi-plane parallax matting. Hug the exact outer contour of every head, hair, hat, shoulder, robe, and held prop tightly; completely replace ALL architectural vertical columns, wall niches, arches, stairs, gaps between heads, floor planks belonging to other planes, and other figures with solid uniform #FF00FF (zero faint gray architectural ghosts, zero translucent smoke/wall slivers above heads). STRICTLY preserve the exact 1:1 original positions, scale, silhouettes, brushwork, and lighting of the isolated subjects (do NOT move, crop, repaint faces, or hallucinate any occluded body parts). Preserve the exact aspect ratio of the input image.
```

- **远景环境底图剥离与补全（`Ln`，保存为 JPG）**：
```text
Edit [input_image] to create a clean far-background environment plate for 3D multi-plane parallax by completely removing [all foreground and midground figure clusters and held props], while strictly preserving [distant architecture, arches, columns, walls, floor/stair bases assigned to background, sky, and horizon elements] in their exact 1:1 original positions and proportions. Seamlessly reconstruct and inpaint ONLY the occluded architectural/environmental background behind the removed figures using matching [original medium, brushwork, and lighting tone]. Do NOT add new people, prominent objects, text, or borders. Preserve the exact aspect ratio of the input image.
```

---

### Step 4：空间密度自适应 Z 轴纵深与画幅自动适配
- **开阔场景群像**（如《三博士来朝》）：总纵深 `10 ~ 13m`（`L1: +3.45` 至 `L6: -9.30`）。
- **密集人物/街垒/室内群像**（如《夜巡》《自由引导人民》《雅典学院》《最后的晚餐》）：压缩人物层 `L1 ~ L4` 在 `0 ~ 3.5m` 区间内（如 `+1.60, +0.60, -0.45, -1.65`，底图 `-4.20`），防大横移扯出遮挡空腔。
- **画幅自动对齐**：`artwork.aspect` 填写原画 `width / height`（未填时引擎自动读取首图比例）。

---

### Step 5：编写 `stories/<artwork_id>.json`（严格隔离「展签解读」与「后台分镜」）

- **前台展签（`chapters[].title` 与 `chapters[].desc`）——纯粹的美术馆导览语言**：
  - 展签面向观众解读名画本身，**严禁出现任何摄影机、分镜、机位、构图术或后期名词**！
  - **绝对禁用词**：`前景压角`、`静态拉焦`、`虚化`、`实焦`、`焦点`、`机位`、`镜头`、`推镜`、`拉镜`、`横移`、`特写`、`景深`、`散景`、`三分线`、`画框之外`、`平视定格`等。
  - **字数与声场**：每幕 `desc` 控制在 **45–68 个汉字**；可按剧情起伏为每幕配置 `audioEnergy`（`0.65 ~ 1.20`，默认 `1.0`，用于静谧幕与高潮幕的微妙音色呼吸落差）。
- **后台分镜（`shots[]`）**：所有构图与机位参数（`composition`、`elevation`、`intent`、`bokehMult`）均存放于此，绝不泄露至展签。

---

### Step 6：真实器乐配乐规范（严禁代码数学合成 · 四型分化矩阵 + Lyria 3.5）

- **绝对禁令（Anti-Synth Rule）**：**严禁使用 Python 数学振荡器/正弦波/谐波叠加脚本伪造 `bgm.mp3`**！纯代码合成音色会彻底拉低展陈质感，导致不同名画听感雷同且柔缓塑料。
- **唯一推荐生成通道（Gemini API `lyria-3.5`）**：
  - 必须调用仓库内置的 `scripts/generate_music.py`（基于 `google-genai` SDK `v1beta` Interactions API，使用 **`lyria-3.5`** 生成 44.1kHz 立体声 2 分钟完整叙事曲，支持传入原画 `--image` 多模态读图谱曲；**严禁使用已弃用下线的 `lyria-realtime-exp`**）。
  - 若当前运行环境未配置 `GEMINI_API_KEY` 或暂无 `lyria-3.5` 额度，**必须如实告知用户并留空/等待用户替换真实音频 `bgm.mp3`，绝对禁止偷偷退化为 Python 波形合成**！
- **废除“全员慢板禁鼓点”旧规——强制按画作戏剧基因匹配「四型配乐分化矩阵」**：

| `musicProfile` 标识 | 适配名画 | 速度与节奏骨架 | 核心器乐与听感标志（强制拉开反差） |
| :--- | :--- | :--- | :--- |
| **`romantic_epic_march`**（浪漫史诗冲锋型） | 《自由引导人民》 | **`108–122 BPM`**，强进行曲切分与渐强冲击 | 定音鼓滚奏 + 闷音军鼓行进律动 + 悲壮圆号/铜管强奏 + 急促弦乐震音，严禁温吞慢板 |
| **`baroque_ceremonial`**（巴洛克仪仗戏剧型） | 《夜巡》 | **`92–104 BPM`**，清晰节拍驱动与强弱明暗突转 | 清脆军营小军鼓 + 羽管键琴低音顽固音型 + 大提琴骤强骤弱（明暗法声效化） |
| **`renaissance_polyphony`**（文艺复兴建筑复调型） | 《雅典学院》 | **`86–98 BPM`**，明快颗粒感、工整理性律动 | **剔除黏腻慢弦乐**；清脆鲁特琴/古竖琴双声部复调拨奏 + 宏伟石厅管风琴空灵五度和声，明亮通透有骨架 |
| **`sacred_contemplative`**（神圣冥想留白型） | 《三博士来朝》 | **`64–74 BPM`**，极简呼吸、大面积静默留白 | 独奏古大提琴（Viola da Gamba）+ 零星竖琴泛音 + 深邃木厅残响 |

调用命令示例：
```bash
python3 scripts/generate_music.py   --profile renaissance_polyphony   --story stories/school_of_athens.json   --image original_school_of_athens.jpg   --out stories/school_of_athens_assets/bgm.mp3
```

---

## 三、14 条不可违背的工程与艺术底线（Hard Gates）

1. **展签纯粹读画、零摄影术语**：`chapters[].title` 与 `chapters[].desc` 仅解读画作本身，严禁出现任何机位、镜头、拉焦、虚化、压角、画框等技术词；分镜意图仅存后台 `shots[].intent`。
2. **1:1 像素零漂移与宽高比保真**：所有图层保持原画严格宽高比，起点/终点按视锥公式 `s_i = |Z_ref - Z_i| / |Z_ref|` 100% 咬合原画。
3. **握持绑定与接触面明确归属**：手持道具（旗帜、长矛、枪械、权杖、书卷等）必须与持有人同层；同色接触支撑物须显式声明归属。
4. **互斥纯色净边与 1:1 原图像素回采**：建筑群像/浅色壁画人物层须紧贴发际线与肩线剔除建筑竖纹，经 `scripts/clean_layer.py` 完成去雾、连通域清渣、1–2px 去晕与原图 1:1 像素回采，并通过 `verify` 零位移核验。
5. **严禁人物层 AI 脑补**：仅允许对远景环境底图 `Ln` 做语义补全；所有人物层 100% 忠于原作像素，严禁杜撰遮挡肢体与纹理。
6. **严禁涂抹删除原画物体（零篡改底线）**：不得为了回避错层或粘连而直接涂抹/擦除原画本就存在的物体；宁可保留原貌并调整运镜或注明边界，绝不篡改名画。
7. **严禁代码数学合成伪造配乐**：禁止用 Python 振荡器/正弦波脚本生成 `bgm.mp3`；须接入 `lyria-3.5`（按四型分化矩阵谱曲）或使用真实音频文件，缺失密钥时须如实告知用户。
8. **密度自适应 Z 轴纵深**：密集人群画作压缩人物层 `L1~L4` 至 `3.5m` 内，防暴露未补全空腔。
9. **纯净暗场、去 CG 化材质与胶片质感**：严禁程序化噪点地面与 3D 舞台黑边；按画作介质施加亮度非线性反光，叠入 2%–3% 动态胶片微颗粒与光学暗角。
10. **原作锁向光场与焦点呼吸压暗**：主光锁定 `keyLightDir` 服从原作光向；特写时非焦点层自然退暗 15%–22%（`focusDim`），禁止强光惨白打亮。
11. **远景外扩穹幕防黑边**：最终背景层 `isBg: true` 配置 `padding: 1.45 ~ 1.60` 与内凹曲率 `curve: 0.10 ~ 0.18`；严禁贴含前景轮廓的旧深度图。
12. **预乘 Alpha 圆盘散景与着色器微距净边**：只允许片元着色器 20 点预乘圆盘散景，并启用 `uAlphaChoke` 实时消除残余边缘薄雾。
13. **零抖动、肖像定焦与片头片尾仪式**：`FOV` 锁定 **`25.5° ~ 36.0°`**，横滚限 **`±5°`**；终幕绝对平视定格并衔接片头片名淡入与片尾音画同步渐弱。
14. **出版物级纯净排版与跨环境稳定 1080p MP4 录制**：无衬线黑体 + 左侧 `1.5px` 暖金垂线锚点 + 20–24 字窄栏 + 双层轮廓投影；偶数 1080p、静态文字缓存、`start(1000)` 切片 + 视口内 `2px×2px` 透明挂载 + `captureStream(30)`。
