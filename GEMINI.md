# Visual Reading Studio（视觉化阅读）v2.2 · 美术史语义导演与群像展陈规范

将静态 2D **群像叙事名画**转化为**100% 忠于原作笔触、具备美术馆展陈电影质感与电影级关系构图、支持 60fps 实时交互与 1080p 音画字幕 MP4 直出**的「视觉化阅读（Visual Reading）」作品。本文件作为仓库根目录指令，供 Google AI Studio（Build 模式）与本地开发自动读取并严格执行。

> **v2.2 核心范式升级**：从“固定运镜模板”进化为**「第一层：不可违背的工程与艺术底线（Hard Gates）」+「第二层：美术史语义驱动的导演工作流（Semantic-First Directing）」**。引入**五种电影构图语法词典**、**语义优先防穿帮策略**与**剧本后置《配乐点表》**。当前版本继续聚焦**群像叙事名画**（《三博士来朝》《夜巡》《自由引导人民》《雅典学院》《最后的晚餐》《宫娥》等）。

---

## 一、仓库标准目录结构

```text
visual-reading-studio/
├── GEMINI.md                  # 本规范文件（AI Studio 自动读取的全局规则）
├── index.html                 # 默认入口（自动跳转至 viewer.html 并透传 ?story= 参数）
├── viewer.html                # 通用 3D 渲染、导演取景器与 1080p 展陈短片录制引擎（严禁写死画作数据）
├── server.py                  # 本地运行时的免弹窗静默写盘服务（POST /api/save-story）
└── stories/
    ├── story_template.json    # 新画作空白剧本模板（v2.2 含构图语法字段与配乐点表结构）
    ├── adoration.json         # 基准作品：《三博士来朝》十幕完整剧本
    └── adoration_assets/      # 分层资产目录（L1 ~ Ln + bgm.mp3）
```

---

## 二、美术史语义驱动的 7 步标准流水线（SOP）

当用户提供一幅新群像名画并要求制作「视觉化阅读」项目时，**严禁修改 `viewer.html` 核心引擎**，严格按以下 7 步执行：

### Step 1：权威美术史语义检索与画作基因判读（先懂画、再定镜）

严禁凭第一印象臆测画意。先结合权威美术史资料完成四项判读：
1. **创作意图与历史语境**：明确画作诞生的时代事件、画家的核心隐喻、所有关键人物的身份、手势与视线方向，以及值得特写凝视的象征细节（眼神、手部动作、武器、服饰或地面道具）。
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

彻底戒除“把每个人物都怼到屏幕正中央”的证件照思维。在编写每一幕三维坐标前，必须先基于 Step 1 的画意语义填写分镜意图，从以下 **5 种电影构图语法** 中按需选配（不搞一刀切，服从画意）：

| 构图语法 (`composition`) | 适用语义场景 | 3D 机位与画面关系策略 |
| :--- | :--- | :--- |
| **`center_monumental`**（中心纪念碑构图） | 序幕全景、终幕定格、神圣核心或纪念碑式象征人物 | 主体居中，水平或依语义微仰，强调庄严、秩序与压迫感 |
| **`thirds_offset`**（三分法偏置构图） | 行进冲锋、视线引导、或需要优雅避让左下角字幕区的叙事幕 | 实焦主体偏置右侧三分线附近，顺人物朝向或视线留出呼吸负空间，左下角让予虚化环境与金线字幕 |
| **`foreground_framing`**（前景压角关系构图） | 揭示多名人物之间的戏剧张力与宿命呼应（新视觉读画体验） | 借近层人物虚化压角做前景框，实焦落于中景主体，背景保留另一核心人物的散景巨影，一镜读懂三层关系 |
| **`diagonal_dynamic`**（对角线动势构图） | 旗杆、长矛、挥臂、阶梯或街垒冲突等强烈动态场景 | 镜头顺武器或躯干斜线切入，强化方向感与爆发力 |
| **`isolated_closeup`**（极简孤立特写） | **绝对主角独白**、情感极点、关键手势/眼神/笔触细节 | 肖像长焦（`25.5°–27.5°`）+ 焦点呼吸压暗，让喧嚣在散景中退场，留出观者与大师笔触一对一凝视的呼吸感 |

#### 导演调度四项语义策略（非僵化铁律，须从画意推导）
1. **关系构图与绝对主角独白交替**：在配角、群像呼应幕多用 `foreground_framing` 创造超越平面看画的纵深关系；但画作的**绝对主角或核心画眼**（如圣婴、自由女神、班宁·柯克队长）**必须保留独立的 `isolated_closeup` 或 `center_monumental` 慢镜幕**。
2. **视高与视线留白服从画意**：根据美术史解读决定相机高度——仰望崇高象征时微仰（`cam.y < look.y`），展现战局压迫或历史群像格局时微俯，平等对话与笔触凝视时平视；人物朝哪侧注视或冲锋，就在那一侧多留负空间。
3. **语义重点遇接缝时的防穿帮策略（禁止一刀切禁拍）**：手部、面部、甚至地面/脚边的象征物若具有高美术史价值，照样可以给特写。若该细节紧贴同色接触面（如脚踝与暗褐色木板/碎石街垒粘连），启动二选一策略：① **拆层时把紧贴该部位的支撑物一起绑入同层**；② **运镜时以小幅微推/静态拉焦替代大角度横移**，在不扯裂边缘的前提下把细节拍透。
4. **“先拉焦、再运镜”的静态拉焦**：在关键视线接力或情绪转折处，安排 1–2 次同机位静态拉焦（相邻两帧 `cam` 相同、仅平滑移动 `focusZ`），制造克制的古典电影凝视感。

---

### Step 3：AI 语义拆层规范（三大铁律：握持绑定 + 团块分层 + 严禁人物脑补）

#### 铁律 A：拆层前强制「道具绑定清单预审」（Hand-Held Binding）
- **绝对禁止将人物与手中握持的道具拆分到不同纵深层**（旗帜、长矛、火枪、双枪、猎枪、宝剑、权杖、乐器、伸出的手臂）。
- **执行前必须先输出《道具绑定表》**，逐一列明每件跨区道具绑定到持有人所在的图层 ID。
- **同色接触面显式归属**：拆层描述中必须明确声明人物脚下延伸的木板、碎石街垒、地毯等物体归属哪一层（归入对应地面/中景层，或随特写主体整体绑定），严防同色背景误吸入无关人物层形成悬浮错层碎片。
- 只有**无人物手持的独立空间物**（树冠、拱门、石柱、垂幔）才允许单独拆作穿行层。

#### 铁律 B：密集人群按「景别团块」分层 + 零位移叠加核验
- 超过 10 人的大群像画，按视觉纵深划为 4–6 个连贯团块，禁止在单次指令中零散点名挑人头。
- 拆层完成后必须将 `L1 ~ L(n-1)` 在 `t = 0` 原位叠回 `Ln` 做**零位移叠加核验**，确认**无漏旗、无断矛、无错层悬浮木板/碎片、无多出或缺失人物**。

#### 铁律 C：严禁人物层 AI 脑补（100% 忠于原作像素）
- **仅允许对最终远景环境底图 `Ln`（墙面、拱门、天空、地面、远山、远景硝烟）进行语义补全**。
- **所有人物层（`L1 ~ L(n-1)`）严禁 AI 凭空杜撰原作被遮挡的肢体、五官或衣褶**，基于原图 1:1 像素与高精度 Alpha 遮罩提取。

#### 标准化拆层 Prompt 母版
- **前景 / 中景透明团块层（`L1` ~ `L(n-1)`，保存为 PNG）**：
```text
Edit [input_image] to isolate ONLY [target depth cluster AND ALL hand-held props explicitly bound to them, e.g., flags, muskets, pistols, spears, outstretched arms] on a completely transparent background for 3D multi-plane parallax. Explicitly EXCLUDE adjacent same-tone floor planks, debris, or background figures belonging to other depth planes (unless explicitly assigned to this cluster). STRICTLY preserve the exact 1:1 original pixels, positions, scale, silhouettes, brushwork, and lighting from the source painting (do NOT move, crop, re-center, repaint faces, or hallucinate/inpaint any occluded body parts or clothing that do not exist in the original painting). Completely erase all other elements, leaving removed areas completely transparent (no checkerboard, no solid fill, no borders). Preserve the exact aspect ratio of the input image.
```

- **远景环境底图剥离与补全（`Ln`，保存为 JPG）**：
```text
Edit [input_image] to create a clean far-background environment plate for 3D multi-plane parallax by completely removing [all foreground and midground figure clusters and held props], while strictly preserving [distant architecture, arches, walls, sky, smoke/atmosphere, and horizon elements] in their exact 1:1 original positions and proportions. Seamlessly reconstruct and inpaint ONLY the occluded architectural/environmental background behind the removed figures using matching [original medium, brushwork, and lighting tone]. Do NOT add new people, prominent objects, text, or borders. Preserve the exact aspect ratio of the input image.
```

---

### Step 4：空间密度自适应 Z 轴纵深与画幅自动适配
- **开阔场景群像**（如《三博士来朝》）：总纵深 `10 ~ 13m`（`L1: +3.45` 至 `L6: -9.30`）。
- **密集人物/街垒/室内群像**（如《夜巡》《自由引导人民》《最后的晚餐》）：压缩人物层 `L1 ~ L4` 在 `0 ~ 3.5m` 区间内（如 `+1.60, +0.60, -0.45, -1.65`，底图 `-4.20`），防大横移扯出遮挡空腔。
- **画幅自动对齐**：`artwork.aspect` 填写原画 `width / height`（未填时引擎自动读取首图比例），同步对齐图层与 3D 舞台画框。

---

### Step 5：编写 `stories/<artwork_id>.json`（含分镜语义元数据与画册精炼文案）
- 基于 `stories/story_template.json` 填充 `artwork`、`environment`、`layers`、`chapters` 与 `shots`。
- 每个关键帧 `shot` 必须附带 `composition`（选用的构图语法）、`elevation`（视高逻辑）与 `intent`（本帧视觉关系意图，如 `"前景蓝衣工人虚化压角 + 右三分线双枪少年实焦 + 背景自由女神虚化巨影"`），强迫先立构图再算坐标。
- **画册图注字数标准**：每幕 `desc` 控制在 **45–68 个汉字**（画册窄栏下自然折成 2–3 行），语言克制、富于美术史洞察。

---

### Step 6：剧本后置——编制《配乐点表（Spotting Sheet）》与叙事原声生成

**禁止脱离剧本盲生成 30 秒平缓循环垫乐。** 必须在 Step 5 剧本章节与运镜节奏定稿后，根据画作创作意图、章节情感弧线与镜头快慢，先输出一份《配乐点表》（同步记录在 `musicSpotting` 字段中），再生成 **90–150 秒完整单曲（覆盖全片 1–2 分钟时长）**：
1. **情绪基因与乐器编制**：严格契合画作时代与精神内核，避免廉价罐头燃曲或无变化的白噪音；必须设计**主旋律动机（Leitmotif）**与**配器层次对比**（如独奏大提琴/圆号起势 → 弦乐群铺垫 → 克制史诗高潮 → 尾声乐器抽离独奏收束）。
2. **章节时间轴映射**：明确标出片头序幕、铺垫段、核心主角高潮段、终幕回落段对应的秒数区间、BPM 呼吸变化与动态起伏（`pp → mf → f → pp`）。
3. **保存接入**：将完整叙事原声保存为 `bgm.mp3` 放入 `*_assets/` 目录；引擎在片头自动淡入、终幕同步渐弱收尾。

---

### Step 7：导演取景器精调与展陈级 1080p MP4 直出
- **80/20 人机协同**：AI 借助构图词典与语义推导完成 80 分电影骨架；用户在 `viewer.html` 右上角开启「取景器」做最后 20 分毫米级关系构图精修，点击「一键保存并更新剧本」静默写盘（本地运行 `python3 server.py`）。
- **展陈成片导出**：勾选「录制包含片头片名淡入与片尾音画渐弱」，一键导出带 2.2s 居中片名卡、画册左金线窄栏字幕与 2.6s 音画同步渐弱的 1080p MP4。

---

## 三、13 条不可违背的工程与艺术底线（Hard Gates）

以下为纯工程与原作忠实度红线，任何作品均不得违反：

1. **1:1 像素零漂移与宽高比保真**：所有图层保持原画严格宽高比，起点/终点按视锥公式 `s_i = |Z_ref - Z_i| / |Z_ref|` 100% 咬合原画。
2. **握持绑定与接触面明确归属**：手持道具（旗帜、长矛、枪械、权杖等）必须与持有人同层；同色接触支撑物须显式声明归属并完成零位移叠加核验。
3. **严禁人物层 AI 脑补**：仅允许对远景环境底图 `Ln` 做语义补全；所有人物层 100% 忠于原作像素，严禁杜撰遮挡肢体与纹理。
4. **密度自适应 Z 轴纵深**：密集人群画作压缩人物层 `L1~L4` 至 `3.5m` 内，防暴露未补全空腔。
5. **去 CG 化材质与胶片质感**：严禁程序化噪点地面；按画作介质（`oil_impasto` / `wood_panel` / `fresco`）施加亮度非线性反光，并叠入 2%–3% 动态胶片微颗粒与光学暗角以粘合空间并消除 MP4 暗部色带。
6. **原作锁向光场与焦点呼吸压暗**：主光锁定 `keyLightDir` 服从原作光向；特写时非焦点层自然退暗 15%–22%（`focusDim`），禁止强光惨白打亮。
7. **远景外扩穹幕防黑边**：最终背景层 `isBg: true` 配置 `padding: 1.45 ~ 1.60` 与内凹曲率 `curve: 0.10 ~ 0.18`。
8. **禁止对背景层做旧深度置换**：严禁将含前景轮廓的深度图贴给 `Ln`；前景卡片关闭投影。
9. **预乘 Alpha 圆盘散景**：只允许使用片元着色器内 20 点黄金角预乘圆盘散景，禁止全屏 Z-Buffer `BokehPass`。
10. **零抖动与肖像定焦区间**：严禁高频震动、360° 桶滚与广角畸变；`FOV` 锁定 **`25.5° ~ 36.0°`**，横滚侧倾限 **`±5°` 以内**；常规人物 `nearFade: [0.18, 0.78]`，独立穿行层 `[0.05, 0.36]`。
11. **终幕绝对平视定格与片头片尾仪式**：最后关键帧（`t = 0.985 ~ 1.000`）回归 `cam.y = 0, look.y = 0` 绝对平视；成片导出包含片头片名淡入及终幕音画同步渐弱。
12. **出版物级纯净排版**：3D 舞台暗部退让（`beamOpacity <= 0.05`）；字幕采用无衬线黑体 + 左侧 `1.5px` 暖金垂线锚点 + 20–24 字窄栏排版 + 双层轮廓投影 + `6px` 呼吸上浮，严禁灰色矩形补丁。
13. **跨环境稳定 1080p MP4 录制**：偶数 1080p 分辨率、静态文字缓存、`recorder.start(1000)` 切片落盘，合成画布挂载视口内 `2px×2px` 透明区配合 `captureStream(30)`，确保本地与 AI Studio 嵌套 iframe 均稳定成片。
