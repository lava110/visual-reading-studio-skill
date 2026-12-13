# Visual Reading Studio（视觉化阅读）v3.0 · 美术馆级电影读画引擎与全流程规范

将静态 2D **群像叙事名画**转化为**100% 忠于原作笔触、融合电影剪辑蒙太奇与 3D 隐形美术史解构线、支持 60fps 实时交互与 1080p 展陈级 MP4 直出**的「视觉化阅读（Visual Reading）」作品。本文件作为仓库根目录指令，供 Google AI Studio（Build 模式）与本地开发自动读取并严格执行。

> **v3.0 代际跃迁总览**（完整继承 v2.4 全部工程与艺术底线）：
> 1. **镜头模式智能路由算法（保留一镜到底）**：AI 按三因子算法自动决策 `continuous_oner`（一镜到底长镜头）/ `editorial_montage`（电影蒙太奇剪辑）/ `hybrid_cinema`（混合叙事），控制台支持一键 A/B 切换对比；
> 2. **真正的电影剪辑语法**：新增 **慢叠化（Slow Dissolve）**、**呼吸黑场（Breath Cut）** 与 **策展双画框对照（Curatorial Diptych）**，跳过无效赶路、在思想层面瞬间接通相隔的人物与手势；
> 3. **3D 大师隐形骨架解构线（Analytical Overlays）**：极细银尖笔/暖金矢量线在 3D 原画空间中如呼吸般渐绘浮现 2.5–4.5 秒后消散，直观呈现透视灭点、视线接力与几何金字塔；
> 4. **同层柔边策展聚光池 + 外围微降饱和（Spatial Focus Pool）**：围绕画眼自然形成柔边暖池，将同一纵深层上的周围无关人物暗退 22% 并微降饱和，实现无硬切心理聚焦；
> 5. **物理掠射光微角巡扫（Raking Light Sweep）**：主光源在原作光向 `±9°` 内极慢呼吸偏转，凸显湿壁画灰泥微粒与厚涂油画清漆浮雕感；
> 6. **空间声景与静默留白**：保留 `scripts/generate_music.py`（Gemini API `lyria-3.5` 四型分化矩阵、严禁代码数学波形合成），并新增极克制展厅石质空间残响与 `audioEnergy` 低至 `0.20` 的静默留白呼吸；
> 7. **全线保留 v2.4 硬核底线**：展签零摄影与剪辑黑话、互斥纯色洗边 `scripts/clean_layer.py`、严禁人物脑补、严禁涂抹删除原画物体、无 3D 舞台黑边。

---

## 一、仓库标准目录结构

```text
visual-reading-studio/
├── GEMINI.md                  # 本规范文件（AI Studio 自动读取的全局规则）
├── index.html                 # 默认入口（自动跳转至 viewer.html 并透传 ?story= 参数）
├── viewer.html                # v3.0 通用 3D 渲染、电影剪辑合成、导演监视器与 1080p MP4 录制引擎（严禁写死画作数据）
├── server.py                  # 本地运行时的免弹窗静默写盘服务（POST /api/save-story）
├── scripts/
│   ├── clean_layer.py         # 确定性洗边、连通域去建筑残影、1:1 原图像素回采与 t=0 叠加核验脚本
│   └── generate_music.py      # Gemini API Lyria 3.5 真实交响/室内乐生成脚本（四型分化矩阵）
└── stories/
    ├── story_template.json    # v3.0 新画作标准剧本模板（含剪辑转场、双画框、3D 解构线示范）
    ├── adoration.json         # 基准作品：《三博士来朝》十幕完整剧本（向下完全兼容）
    └── adoration_assets/      # 分层资产目录（L1 ~ Ln + bgm.mp3）
```

---

## 二、v3.0 核心决策引擎：镜头模式智能路由算法（Camera Mode Routing）

**一镜到底长镜头与电影蒙太奇剪辑并列保留。** AI 在 Step 1 读画阶段必须先评估以下 **三项可量化判别因子**，按确定性规则为 `artwork.cameraMode` 做出决策，并在构思说明中写明判定依据：

### 三项判别因子
1. **空间连续性（Space Continuity）**：画作是否构成一个紧密咬合的单一动作/构图漩涡（`Unified`），还是被建筑纵深或宽广画幅切分为多个相对独立的人物学派/阵营（`Multi-Cluster`）？
2. **人物量级与画幅跨度（Scale & Aspect）**：核心需解读人物数 `N`、独立组团数 `G`，以及原画宽高比 `aspect = width / height`。
3. **思想叙事结构（Thematic Logic）**：画作核心是**动势推进与空间沉浸**，还是**二元观念对立 / 人物群像图谱对照**？

### 确定性路由规则表

| `artwork.cameraMode` | 镜头与剪辑行为 | 触发判定条件 | 典型代表作 |
| :--- | :--- | :--- | :--- |
| **`continuous_oner`**<br>（一镜到底长镜头模式） | 全程单条连续样条巡礼，零剪辑切换；靠节奏变速、静态拉焦、柔边聚光池与微倾呼吸完成起承转合 | 满足任一核心特征：<br>• 单一强凝聚力动作/构图漩涡（`Unified`）<br>• 核心人物群间距紧凑、`aspect < 1.35` 且无跨画幅远距离思辨双屏对照需求 | 《三博士来朝》《夜巡》《自由引导人民》 |
| **`editorial_montage`**<br>（电影蒙太奇剪辑模式） | 局部短距慢移 + **慢叠化（`dissolve`, 1.4s–1.8s）** 跳过长途无效赶路 + **1 次策展双画框对照（`diptychs`）** + 关键主角幕前 **`breath_cut`（0.7s 呼吸黑场）** | 同时满足：<br>• 百科全书式多组团群像（`Multi-Cluster`，人数 `> 25` 或独立学派/阵营 `>= 4` 组）<br>• 横向宽画幅（`aspect >= 1.35`）或存在鲜明的二元思想/手势对照（如柏拉图 vs. 亚里士多德） | 《雅典学院》《最后的晚餐》 |
| **`hybrid_cinema`**<br>（混合叙事模式） | 主体群像内部保持长镜头连贯推进，仅在**跨越强烈时空/主客隐喻对照**处插入 1–2 次慢叠化或 1 次双画框对照 | 前景戏剧群像紧密连贯，但存在空间隔离的关键隐喻呼应（如远处镜中君王、门廊剪影、画外自画像呼应） | 《宫娥》 |

> **克制剪辑红线**：即使在 `editorial_montage` 模式下，全片慢叠化/呼吸黑场总数不得超过 **3–4 次**，策展双画框全片最多 **1 次**（停留 4–6 秒），绝不允许做成高频快剪 PPT。

---

## 三、美术史语义驱动的 6 步标准流水线（SOP）

当用户提供一幅新群像名画并要求制作「视觉化阅读」项目时，**严禁修改 `viewer.html` 核心引擎**，严格按以下 6 步执行：

### Step 1：权威美术史语义检索与画作基因判读
1. **创作意图与历史语境**：查明画作背景、核心隐喻、关键人物身份、手势与视线方向、隐藏几何结构（如单点透视灭点、黄金三角、视线链条）。
2. **物理介质与原作主光向**：
   - `artwork.medium`：`oil_impasto`（厚涂油画）/ `wood_panel`（木板底稿/坦培拉）/ `fresco`（湿壁画）。
   - `environment.keyLightDir`：锁定原作真实物理主光方向 `[x, y, z]`（引擎默认在其 `±9°` 弧度内叠加极慢物理掠射光呼吸，展现灰泥与油彩肌理）。
3. **判定构图原型 & 执行镜头模式智能路由**：确定群像构图原型（中心金字塔汇聚 / 前冲破框推进 / 横向戏剧对峙 / 多光源环形剧场）并输出 `artwork.cameraMode`。

---

### Step 2：电影分镜、构图词典与 3D 隐形解构线设计

#### 1. 五种电影构图语法词典（仅存后台 `shots[]`，严禁写入前台展签）

| 构图语法 (`composition`) | 适用语义场景 | 3D 机位与画面关系策略 |
| :--- | :--- | :--- |
| **`center_monumental`**（中心纪念碑构图） | 序幕全景、终幕定格、神圣核心或纪念碑式象征主体 | 主体居中，水平或依语义微仰，强调庄严与秩序 |
| **`thirds_offset`**（三分法偏置构图） | 行进冲锋、视线引导、或优雅避让左下角展签区 | 实焦主体偏右三分线，顺人物朝向留出呼吸负空间 |
| **`foreground_framing`**（前景压角关系构图） | 揭示多名人物之间的戏剧张力与宿命呼应 | 近层人物虚化压角做前景框，实焦落中景主体，背景留散景呼应 |
| **`diagonal_dynamic`**（对角线动势构图） | 旗杆、长矛、挥臂、阶梯或街垒冲突等强烈动态 | 顺武器或躯干斜线切入，强化方向感与爆发力 |
| **`isolated_closeup`**（极简孤立特写） | **绝对主角独白**、情感极点、关键手势/眼神/笔触细节 | 肖像长焦（`25.5°–27.5°`）+ 同层柔边策展聚光池，令周围人物退入低饱和暗影 |

#### 2. 电影剪辑转场与双画框对照（仅当 `cameraMode` 为 `editorial_montage` 或 `hybrid_cinema` 时启用）
- **段内连贯、段间剪辑**：在 `shots[k]` 上标注 `"cutType": "dissolve"`（`cutDuration: 1.5`）或 `"cutType": "breath_cut"`（`cutDuration: 0.7`），引擎会自动将该点作为新运镜段落起点，避免镜头横跨整幅画做无意义长途飞行。每个独立段落建议至少包含 2 个相近机位关键帧以形成温柔慢移（即便只有 1 帧，引擎也会自动补上克制的呼吸微推）。
- **策展双画框对照（`diptychs[]`）**：全片最多 1 处，选在画作最核心的二元观念或手势对照处（如《雅典学院》中柏拉图指天 vs. 亚里士多德掌心向下），左右各配独立 `cam` / `look` / `focusZ` / `fov` 与极简 `label`（仅写人物与手势含义，**不含任何摄影术语**）。

#### 3. 3D 大师隐形骨架解构线（`analyticalOverlays[]`）
- 全片精选 **1–2 处**最具美术史启发性的隐形结构（如单点透视灭点射线、金字塔构图轮廓、师徒视线连线），使用 **`space: "painting"` 归一化原画坐标**（`u ∈ [0, 1]` 从左到右，`v ∈ [0, 1]` 从上到下，自动精确投影到指定深度 `z` 平面，100% 零误差锁死原作结构）。
- 每段解构线只停留 **2.5–4.5 秒**（对应约 `Δt = 0.08 ~ 0.14`），随时间优雅渐绘浮现后彻底消散回纯粹画作，绝不常驻干扰观画。

---

### Step 3：AI 语义拆层 + 确定性洗边工艺（四大铁律 + 互斥纯色幕布两步法）

#### 铁律 A：拆层前强制「道具绑定清单预审」（Hand-Held Binding）
- **绝对禁止将人物与手中握持的道具拆分到不同纵深层**（旗帜、长矛、火枪、双枪、猎枪、宝剑、权杖、书卷、天球仪、圆规、伸出的手臂）。
- **执行前必须先输出《道具绑定表》**，并显式声明人物脚下延伸的木板、阶梯、碎石街垒归属哪一层；仅无人物手持的独立空间物（树冠、拱门、石柱、垂幔）允许单独拆作穿行层。

#### 铁律 B：浅色湿壁画/建筑群像采用「互斥纯色幕布 + `scripts/clean_layer.py` + 1:1 原图回采」
1. **第一步（互斥纯色幕布隔离）**：将目标人物团块之外的所有区域（**含人物头顶上方和肩隙间的石柱、壁龛、拱门线脚与墙面竖纹**）全部替换为纯洋红 **`#FF00FF`**（若画中有洋红衣袍则改用纯荧光绿 **`#00FF00`**）。
2. **第二步（程序化清洗与 1:1 原图回采）**：
```bash
python3 scripts/clean_layer.py clean   --orig original_painting.jpg   --matte raw_L2_magenta.png   --out stories/<id>_assets/L2_cluster.png   --mode auto --chroma "#FF00FF"   --alpha-floor 0.22 --min-area-ratio 0.0020 --erode 1
```
*(浅色高调湿壁画如《雅典学院》建议 `--erode 2 --alpha-floor 0.26`，彻底斩断头顶建筑残影与白边光晕。)*
3. **零位移叠加核验**：
```bash
python3 scripts/clean_layer.py verify   --orig original_painting.jpg   --layers L1.png L2.png ... Ln_bg.jpg   --diff-out verify_diff.png
```

#### 铁律 C：严禁人物层 AI 脑补（100% 忠于原作像素）
- **仅允许对远景环境底图 `Ln` 进行语义补全**；所有人物层严格忠于原作像素，严禁杜撰被遮挡肢体、五官或衣褶。

#### 铁律 D：严禁涂抹或删除原画中本就存在的物体（零容忍篡改名画）
- 遇到同色接触物错吸进错误图层时，**绝对禁止用涂抹、擦除或直接删除的方式“消灭问题”**；只能迁移至正确深度层或微调运镜视差，若受模型边界限制宁可如实标注并保留原貌，绝不篡改名画。

#### 标准化拆层 Prompt 母版（建筑群像净边版）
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
- **密集人物/街垒/建筑群像**（如《夜巡》《自由引导人民》《雅典学院》《最后的晚餐》）：压缩人物层 `L1 ~ L4` 在 `0 ~ 3.5m` 区间内（如 `+1.60, +0.60, -0.45, -1.65`，底图 `-4.20`），防暴露未补全空腔。
- **画幅自动对齐**：`artwork.aspect` 填写原画 `width / height`（未填时引擎自动读取首图比例）。

---

### Step 5：编写 `stories/<artwork_id>.json`（严格隔离「展签解读」与「后台分镜」）

- **前台展签（`chapters[].title`、`chapters[].desc` 与 `diptychs[].left/right.label`）——纯粹的美术馆导览语言**：
  - 展签面向观众解读名画本身，**严禁出现任何摄影机、分镜、机位、构图术、剪辑词或后期名词**！
  - **绝对禁用词**：`前景压角`、`静态拉焦`、`虚化`、`实焦`、`焦点`、`机位`、`镜头`、`推镜`、`拉镜`、`横移`、`特写`、`景深`、`散景`、`三分线`、`画框之外`、`平视定格`、`慢叠化`、`双屏`、`剪辑`、`转场`等。
  - **字数与声场留白**：每幕 `desc` 控制在 **45–68 个汉字**；每幕可配置 `audioEnergy`（`0.20 ~ 1.20`——设为 `0.25 ~ 0.35` 可在最震撼的细节凝视幕创造 3 秒“音乐主动抽离、仅留建筑空间残响”的策展静默留白）。
- **后台分镜（`shots[]`）**：所有构图、视高与剪辑意图（`composition`、`elevation`、`intent`、`bokehMult`、`cutType`、`cutDuration`）均存放于此，绝不泄露至展签。

---

### Step 6：真实器乐配乐规范（严禁代码数学合成 · 四型分化矩阵 + Lyria 3.5）

- **绝对禁令（Anti-Synth Rule）**：**严禁使用 Python 数学振荡器/正弦波/谐波叠加脚本伪造 `bgm.mp3`**！
- **唯一推荐生成通道（Gemini API `lyria-3.5`）**：调用 `scripts/generate_music.py`（使用 `lyria-3.5`，严禁调用已弃用的 `lyria-realtime-exp`），按以下**「四型配乐分化矩阵」**拉出鲜明节奏与器乐反差；若运行环境无 API Key 或额度，必须如实告知并留空，绝不偷偷退化为波形合成。

| `musicProfile` 标识 | 适配名画 | 速度与节奏骨架 | 核心器乐与听感标志 |
| :--- | :--- | :--- | :--- |
| **`romantic_epic_march`**（浪漫史诗冲锋型） | 《自由引导人民》 | **`108–122 BPM`**，强进行曲切分与渐强冲击 | 定音鼓滚奏 + 闷音军鼓行进律动 + 悲壮圆号/铜管强奏 + 急促弦乐震音 |
| **`baroque_ceremonial`**（巴洛克仪仗戏剧型） | 《夜巡》 | **`92–104 BPM`**，清晰节拍驱动与明暗突转 | 清脆军营小军鼓 + 羽管键琴低音顽固音型 + 大提琴骤强骤弱 |
| **`renaissance_polyphony`**（文艺复兴建筑复调型） | 《雅典学院》 | **`86–98 BPM`**，明快颗粒感、工整理性律动 | 清脆鲁特琴/古竖琴双声部复调拨奏 + 宏伟石厅管风琴空灵五度和声 |
| **`sacred_contemplative`**（神圣冥想留白型） | 《三博士来朝》 | **`64–74 BPM`**，极简呼吸、大面积静默留白 | 独奏古大提琴（Viola da Gamba）+ 零星竖琴泛音 + 深邃木厅残响 |

---

## 四、15 条不可违背的工程与艺术底线（Hard Gates）

1. **展签纯粹读画、零摄影与剪辑术语**：前台展签与双画框铭牌仅解读画作本身，严禁出现机位、镜头、拉焦、虚化、压角、叠化、双屏等技术词；导演意图仅存后台 `shots[].intent`。
2. **镜头模式智能路由与克制剪辑**：按三因子算法明确选择 `continuous_oner` / `editorial_montage` / `hybrid_cinema`；剪辑模式全片转场不超过 3–4 次、双画框最多 1 次，严禁做成快剪 PPT。
3. **1:1 像素零漂移与宽高比保真**：所有图层保持原画严格宽高比，起点/终点按视锥公式 `s_i = |Z_ref - Z_i| / |Z_ref|` 100% 咬合原画。
4. **握持绑定与接触面明确归属**：手持道具必须与持有人同层；同色接触支撑物须显式声明归属。
5. **互斥纯色净边与 1:1 原图像素回采**：建筑群像/浅色壁画人物层须紧贴发际线与肩线剔除建筑竖纹，经 `scripts/clean_layer.py` 完成去雾、连通域清渣、1–2px 去晕与原图 1:1 像素回采，并通过 `verify` 零位移核验。
6. **严禁人物层 AI 脑补**：仅允许对远景环境底图 `Ln` 做语义补全；所有人物层 100% 忠于原作像素。
7. **严禁涂抹删除原画物体（零篡改底线）**：不得为了回避错层或粘连而涂抹/删除原画本就存在的任何物体。
8. **严禁代码数学合成伪造配乐**：禁止用 Python 振荡器/正弦波脚本生成 `bgm.mp3`；须接入 `lyria-3.5`（按四型分化矩阵）或真实音频文件，缺失权限时须如实告知。
9. **密度自适应 Z 轴纵深**：密集人群画作压缩人物层 `L1~L4` 至 `3.5m` 内，防暴露未补全空腔。
10. **纯净暗场、物理材质、掠射光与胶片质感**：严禁程序化噪点地面与 3D 舞台黑边；按画作介质施加亮度非线性反光，启用 `±9°` 物理掠射光微角巡扫，并叠入 2%–3% 动态胶片微颗粒与光学暗角。
11. **原作锁向光场与同层柔边聚光池**：主光锁定 `keyLightDir`；特写时联动跨层压暗（`focusDim`）与同层柔边聚光池（`focusPool`，外围暗退 + 微降饱和），序幕与终幕自动还原 100% 原画色彩。
12. **3D 隐形解构线克制浮现**：`analyticalOverlays` 使用归一化原画坐标精确锁死原作结构，渐绘停留 2.5–4.5 秒后彻底消散回纯粹画作。
13. **远景外扩穹幕、预乘圆盘散景与着色器微距净边**：背景层 `padding: 1.45 ~ 1.60`、`curve: 0.10 ~ 0.18`；仅允许片元着色器 20 点预乘圆盘散景与 `uAlphaChoke` 实时净边。
14. **零抖动、肖像定焦与片头片尾仪式**：`FOV` 锁定 **`25.5° ~ 36.0°`**，横滚限 **`±5°`**；终幕绝对平视定格并衔接片头片名淡入与片尾音画同步渐弱。
15. **出版物级纯净排版与跨环境稳定 1080p MP4 录制**：无衬线黑体 + 左侧 `1.5px` 暖金垂线锚点 + 20–24 字窄栏 + 双层轮廓投影；偶数 1080p、静态文字缓存、`start(1000)` 切片 + 视口内 `2px×2px` 透明挂载 + `captureStream(30)`，且慢叠化、呼吸黑场、双画框与 3D 解构线 100% 同步烧录进成片。
