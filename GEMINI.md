# Visual Reading Studio（视觉化阅读）v2.1 · 群像名画展陈级美学与工程规范

将静态 2D **群像叙事名画**转化为**100% 忠于原作笔触、具备美术馆展陈电影质感、支持 60fps 实时交互与 1080p 音画字幕 MP4 直出**的「视觉化阅读（Visual Reading）」作品。本文件作为仓库根目录指令，供 Google AI Studio（Build 模式）与本地开发自动读取并严格执行。

> **v2.1 适用范围**：聚焦**群像叙事名画**（《三博士来朝》《夜巡》《雅典学院》《最后的晚餐》《宫娥》等），在 v2.0 工程闭环之上全面升级画作材质物理反光、原作锁向光场、焦点呼吸压暗、静态拉焦、片头片尾仪式及出版物级排版。

---

## 一、仓库标准目录结构

```text
visual-reading-studio/
├── GEMINI.md                  # 本规范文件（AI Studio 自动读取的全局规则）
├── index.html                 # 默认入口（自动跳转至 viewer.html 并透传 ?story= 参数）
├── viewer.html                # 通用 3D 渲染、导演取景器与 1080p 展陈短片录制引擎（严禁写死画作数据）
├── server.py                  # 本地运行时的免弹窗静默写盘服务（POST /api/save-story）
└── stories/
    ├── story_template.json    # 新画作空白剧本模板（v2.1 含介质、主光向与拉焦示范）
    ├── adoration.json         # 基准作品：《三博士来朝》十幕完整剧本
    └── adoration_assets/      # 分层资产目录（L1 ~ Ln + bgm.mp3）
```

---

## 二、群像名画复用 6 步标准流水线（SOP）

当用户提供一幅新群像名画并要求制作「视觉化阅读」项目时，**严禁修改 `viewer.html` 核心引擎**，严格按以下 6 步执行：

### Step 1：策展读画、介质辨识与「构图动力学」分析（先艺术、后技术）

1. **辨识画作物理介质与原作主光向**：
   - `artwork.medium` 三选一：
     - `oil_impasto`：厚涂油画（如《夜巡》《宫娥》），亮部厚涂颜料呈清漆微光，暗部完全吸光；
     - `wood_panel`：木板底稿/坦培拉（如《三博士来朝》），温润哑光丝缎质感；
     - `fresco`：湿壁画（如《雅典学院》《最后的晚餐》），矿物质哑光漫反射。
   - `environment.keyLightDir`：严格锁定原作大师的真实物理主光方向向量 `[x, y, z]`（例如伦勃朗左上 45° 戏剧光 `[-0.65, 0.72, 0.62]`），严禁让相机自带“头灯”破坏原作明暗秩序。

2. **判定群像构图原型（禁止套用千篇一律的固定动线）**：

| 群像构图原型 | 代表作 | 专属运镜与叙事语法 |
| :--- | :--- | :--- |
| **1. 中心金字塔汇聚型** | 《三博士来朝》《雅典学院》 | 边缘引路人切入 → 沿人物视线向几何圆心收束 → 核心主角独立极慢特写 → 外围群像横扫 → 穿景揭示远景对照 → 平视归位 |
| **2. 前冲破框推进型** | 《夜巡》《自由引导人民》 | **顺主副将行进轴线迎面切入** → 略侧身让路贴近主角手势与动态 → 沿光线切入中景“光点”人物与武器仪仗 → 纵深拉出；**忌大角度侧绕暴露拥挤人群背部** |
| **3. 横向戏剧对峙型** | 《最后的晚餐》《荷拉斯兄弟之誓》 | 以**低速轨道横移（Tracking Shot）+ 组团静态拉焦接力**为主，凸显左右人物阵营的手势与情绪张力，少做大纵深穿梭 |
| **4. 多光源环形剧场型** | 《宫娥》《杜尔博士的解剖学课》 | 以画面中的**光源链条或镜面视线**作为运镜线索，在前景观者、核心主体与背景暗门/镜中人物间做深度拉焦切换 |

3. **电影级“先拉焦、再运镜”语法（Static Rack Focus）**：
   - 鼓励在关键情绪转换处安排 1–2 次**同机位静态拉焦**：相邻两个 `shots` 保持相同 `cam` 与相近 `look`，仅将 `focusZ` 从前景道具/人物平滑移至中景人物眼神（`viewer.html` v2.1 已对零位移样条做防 NaN 保护），制造克制的古典电影凝视感。

---

### Step 2：AI 语义拆层规范（三大铁律：握持绑定 + 团块分层 + 严禁人物脑补）

#### 铁律 A：拆层前强制「道具绑定清单预审」（Hand-Held Binding）
- **绝对禁止将人物与手中握持的道具拆分到不同纵深层**（旗帜、长矛、火枪、宝剑、权杖、乐器、伸出的手臂）。
- **执行前必须先输出一张《道具绑定表》**，逐一明确每件细长/跨区道具绑定到持有人所在的图层 ID（如：`掌旗官 + 整面军旗 -> L3`、`后排持矛兵 + 长矛阵 -> L4`）。
- 只有**无人物手持的独立空间物**（树冠、拱门、石柱、垂幔）才允许单独拆作穿行层。

#### 铁律 B：密集人群按「景别团块」分层，不按“人头”零散硬抠
- 超过 10 人的大群像画，禁止在单次指令中让模型零散点名挑人头；按视觉纵深划为 4–6 个连贯团块（前景主角团块 → 前翼动作团块 → 中景核心光点与仪仗团块 → 后景人墙与长矛阵团块 → 远景建筑底图）。
- **零位移叠加核验**：拆层完成后，必须将 `L1 ~ L(n-1)` 以 `t = 0` 原位叠回 `Ln` 核对，确认**无漏旗、无断矛、无多出/缺失人物**。

#### 铁律 C：严禁人物层 AI 脑补（100% 忠于原作像素）
- **仅允许对最终远景环境底图 `Ln`（墙面、拱门、天空、地面、远山）进行语义补全（Inpainting）**。
- **所有人物层（`L1 ~ L(n-1)`）严禁 AI 凭空杜撰原作被遮挡的肢体、面部或衣褶**，应基于原图 1:1 像素与高精度 Alpha 遮罩提取。

#### 标准化拆层 Prompt 母版
- **前景 / 中景透明团块层（`L1` ~ `L(n-1)`，保存为 PNG）**：
```text
Edit [input_image] to isolate ONLY [target depth cluster AND ALL hand-held props explicitly bound to them, e.g., weapons, flags, staffs, outstretched arms] on a completely transparent background for 3D multi-plane parallax. STRICTLY preserve the exact 1:1 original pixels, positions, scale, silhouettes, brushwork, and lighting from the source painting (do NOT move, crop, re-center, repaint faces, or hallucinate/inpaint any occluded body parts or clothing that do not exist in the original painting). Completely erase all other figures and background elements, leaving removed areas completely transparent (no checkerboard, no solid fill, no borders). Preserve the exact aspect ratio of the input image.
```

- **远景环境底图剥离与补全（`Ln`，保存为 JPG）**：
```text
Edit [input_image] to create a clean far-background environment plate for 3D multi-plane parallax by completely removing [all foreground and midground figure clusters and held props], while strictly preserving [distant architecture, arches, walls, floor, landscape, and sky elements] in their exact 1:1 original positions and proportions. Seamlessly reconstruct and inpaint ONLY the occluded architectural/environmental background behind the removed figures using matching [original medium, brushwork, and lighting tone]. Do NOT add new people, prominent objects, text, or borders. Preserve the exact aspect ratio of the input image.
```

---

### Step 3：空间密度自适应 Z 轴纵深与画幅自动适配
- **开阔场景群像**（如《三博士来朝》）：总纵深 `10 ~ 13m`（`L1: +3.45` 至 `L6: -9.30`）。
- **密集人物/室内拱门群像**（如《夜巡》《最后的晚餐》）：压缩人物层 `L1 ~ L4` 在 `0 ~ 3.5m` 区间内（如 `+1.60, +0.60, -0.45, -1.65`，底图 `-4.20`），运镜以纵深推拉 + 静态拉焦 + 小角度弧线为主，严防扯出遮挡空腔。
- **画幅自动对齐**：`artwork.aspect` 填写原画 `width / height`（未填时引擎自动读取首图比例），同步对齐图层与 3D 舞台画框。

---

### Step 4：分辨率、超分与时代器乐配乐
- **WebGL 网页端**：原生 **2K（2048px）**；大屏 4K–8K 外部超分时拆分 PNG 的 RGB 与 Alpha 通道分别放大再合并。
- **时代器乐配乐**：30 秒契合画作时代与克制气质的纯器乐音频（70–85 BPM、无现代电子鼓点），保存为 `bgm.mp3`，引擎自动执行 `2.5s` 等功率交叉淡化循环。

---

### Step 5：编写 `stories/<artwork_id>.json`（含画册级精炼文案）
- 基于 `stories/story_template.json` 配置 `artwork`（含 `medium`、`archetype`、`aspect`）、`environment`（含 `keyLightDir`、`focusDim`、`filmGrain`、`vignette`）、`layers`、`chapters` 与 `shots`。
- **画册图注字数标准**：每幕 `desc` 控制在 **45–68 个汉字**（在画册级窄栏下自然折成 2–3 行），语言凝练克制、富于美术史洞察，避免冗长说明文。

---

### Step 6：导演取景器精调与展陈级 1080p MP4 直出
- **本地 Mac/PC**：运行 `python3 server.py` → 打开 `http://localhost:8000/viewer.html?story=stories/<artwork_id>.json` → 右上角「取景器」精调关键帧 → 点击「一键保存并更新剧本」静默写盘。
- **展陈级短片录制**：勾选**「录制包含片头片名淡入与片尾音画渐弱」**，一键导出自带 2.2s 居中极简片名卡、动态胶片微颗粒、画册金线字幕与 2.6s 音画同步渐弱收尾的标准 1080p MP4 成片。

---

## 三、14 条强制工程与美学质量红线（Quality Gates）

1. **1:1 像素零漂移与宽高比保真**：所有图层严格保持原画宽高比，起点/终点按视锥公式 `s_i = |Z_ref - Z_i| / |Z_ref|` 100% 咬合原画。
2. **握持绑定不可拆断**：旗帜、长矛、火枪、权杖等手持道具必须与持有人在同一图层，拆层前须列《道具绑定表》并做零位移叠加核验。
3. **严禁人物层 AI 脑补**：仅允许对远景环境底图 `Ln` 做语义补全；所有人物层严格忠于原作像素，严禁杜撰遮挡部位。
4. **密度自适应 Z 轴纵深**：密集人群画作必须压缩人物层间距（`L1~L4` 控制在 `3.5m` 内）并克制横移幅度，防止暴露遮挡空腔。
5. **构图动力学与拉焦节奏**：群像剧本必须匹配构图原型，核心主角必有独立慢镜幕，鼓励加入 1–2 处同机位静态拉焦。
6. **去 CG 化物理材质与胶片质感**：严禁使用廉价程序化噪点地面；必须按画作介质（`oil_impasto` / `wood_panel` / `fresco`）施加亮度非线性反光，并在后处理叠加 2%–3% 有机胶片微颗粒与光学暗角以粘合空间并消除 MP4 暗部色带。
7. **原作锁向光场与焦点呼吸压暗**：主光源严格锁定 `keyLightDir` 服从大师原作光向；特写时非焦点层自然压暗 15%–22%（`focusDim`），禁止强光惨白打亮。
8. **远景外扩穹幕防黑边**：最终背景层 `isBg: true` 配置 `padding: 1.45 ~ 1.60` 与内凹曲率 `curve: 0.10 ~ 0.18`。
9. **禁止对背景层做旧深度置换**：严禁将含前景轮廓的深度图贴给 `Ln`；前景卡片关闭投影。
10. **预乘 Alpha 圆盘散景**：只允许使用片元着色器内 20 点黄金角预乘圆盘散景，禁止全屏 Z-Buffer `BokehPass`。
11. **零抖动与肖像定焦区间**：严禁高频震动、360° 桶滚与广角畸变；`FOV` 锁定 **`25.5° ~ 36.0°`**，横滚侧倾限 **`±5°` 以内**；常规人物 `nearFade: [0.18, 0.78]`，独立穿行层 `[0.05, 0.36]`。
12. **终幕绝对平视定格与完整片头片尾仪式**：最后关键帧（`t = 0.985 ~ 1.000`）回归 `cam.y = 0, look.y = 0` 绝对平视；成片导出包含居中极简片名淡入及终幕音画同步渐弱。
13. **出版物级纯净排版**：3D 舞台暗部退让（`beamOpacity <= 0.05`）；字幕采用无衬线黑体 + 左侧 `1.5px` 暖金垂线锚点 + 20–24 字窄栏排版 + 双层轮廓投影 + `6px` 呼吸上浮转场，严禁灰色矩形补丁。
14. **跨环境稳定 1080p MP4 录制**：偶数 1080p 分辨率、静态文字缓存、`recorder.start(1000)` 切片落盘，合成画布挂载视口内 `2px×2px` 透明区配合 `captureStream(30)`，确保本地与 AI Studio 嵌套 iframe 均流畅成片。
