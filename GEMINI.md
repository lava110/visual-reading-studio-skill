# Visual Reading Studio（视觉化阅读）v2.0 · 群像名画工程规范与 AI Studio 协作指南

将静态 2D **群像叙事名画**转化为**100% 忠于原作笔触、支持 60fps 实时交互与 1080p 音画字幕 MP4 直出**的「视觉化阅读（Visual Reading）」3D 叙事作品。本文件作为仓库根目录指令，供 Google AI Studio（Build 模式）与本地开发自动读取并严格执行。

> **v2.0 适用范围声明**：当前版本聚焦**群像叙事名画**（如《三博士来朝》《夜巡》《雅典学院》《最后的晚餐》《宫娥》等），把多人戏剧空间与镜头叙事做深做透；暂不对单人肖像或纯风景画强套本流程。

---

## 一、仓库标准目录结构

```text
visual-reading-studio/
├── GEMINI.md                  # 本规范文件（AI Studio 自动读取的全局规则）
├── index.html                 # 默认入口（自动跳转至 viewer.html 并透传 ?story= 参数）
├── viewer.html                # 通用 3D 渲染、导演取景器与 1080p MP4 录制引擎（严禁写死特定画作数据）
├── server.py                  # 本地运行时的免弹窗静默写盘服务（POST /api/save-story）
└── stories/
    ├── story_template.json    # 新画作空白剧本模板
    ├── adoration.json         # 基准作品：《三博士来朝》十幕完整剧本
    └── adoration_assets/      # 分层资产目录（L1 ~ Ln + bgm.mp3）
```

---

## 二、群像名画复用 6 步标准流水线（SOP）

当用户提供一幅新群像名画并要求制作「视觉化阅读」项目时，**严禁修改 `viewer.html` 核心引擎**，严格按以下 6 步执行：

### Step 1：策展读画与「构图动力学」分析（先艺术、后技术）

**禁止把所有群像画硬套进同一条固定动线。** 必须先识别画作所属的群像构图原型，再定制 8–10 幕的进场方向、视线接力顺序、停留节奏与穿景方式：

| 群像构图原型 | 代表作 | 专属运镜与叙事语法 |
| :--- | :--- | :--- |
| **1. 中心金字塔汇聚型** | 《三博士来朝》《雅典学院》 | 边缘引路人切入 → 沿人物视线向几何圆心收束 → 核心主角独立极慢特写 → 外围群像横扫 → 穿景揭示远景对照 → 平视归位 |
| **2. 前冲破框推进型** | 《夜巡》《自由引导人民》 | **顺主副将行进轴线迎面切入** → 略侧身让路贴近主角手势与动态 → 沿光线切入中景“光点”人物（如金衣小女孩）与武器仪仗 → 纵深拉出；**忌大角度侧绕暴露拥挤人群背部** |
| **3. 横向戏剧对峙型** | 《最后的晚餐》《荷拉斯兄弟之誓》 | 以**低速轨道横移（Tracking Shot）+ 组团拉焦接力**为主，凸显左右人物阵营的手势与情绪张力，少做大纵深穿梭 |
| **4. 多光源环形剧场型** | 《宫娥》《杜尔博士的解剖学课》 | 以画面中的**光源链条或镜面视线**作为运镜线索，在前景观者、核心主体与背景暗门/镜中人物间做深度拉焦切换 |

同时完成四维解构：
1. **视觉守门人 / 切入轴线**：画中面向画外、领队前行或引导视线的入口；
2. **视线接力与核心主角幕**：核心主角（如圣婴、班宁·柯克队长与鲁伊滕伯格副队长）必须拥有独立的慢速特写停留；
3. **戏剧/哲学对照**：光影核心与暗部群像、前景静谧与远景建筑/动荡的呼应；
4. **笔触细赏区**：最值得以 25.5°–28° 肖像焦段慢速凝视的肌理区。

---

### Step 2：AI 语义拆层规范（三大铁律：握持绑定 + 团块分层 + 严禁人物脑补）

#### 铁律 A：拆层前强制「道具绑定清单预审」（Hand-Held Binding）
- **绝对禁止将人物与手中握持的道具拆分到不同纵深层**（例如旗帜、长矛、火枪、宝剑、权杖、乐器、伸出的手臂）。一旦拆分，镜头微移就会出现手杆错位断裂或漏旗断矛。
- **执行前必须先输出一张《道具绑定表》**，逐一明确每件细长/跨区道具绑定到哪一位持有人所在的图层 ID（如：`掌旗官 + 整面军旗 -> L3`、`后排持矛兵 + 长矛阵 -> L4`）。
- 只有**无人物手持的独立空间物**（如树冠、拱门、石柱、垂幔）才允许单独拆作穿行层（`L5`）。

#### 铁律 B：密集人群按「景别团块」分层，不按“人头”零散硬抠
- 超过 10 人的大群像画（如《夜巡》34 人），禁止在单次指令里让模型从人堆中零散点名挑出七八个人头；应按视觉纵深划分为 4–6 个连贯团块（如：**前景主角团块 → 前翼动作团块 → 中景核心光点与仪仗团块 → 后景人墙与长矛阵团块 → 远景建筑底图**）。
- **零位移叠加核验**：拆层完成后，必须将 `L1 ~ L(n-1)` 以 `t = 0` 原位叠回 `Ln` 进行逐项比对，确认**无漏旗、无断矛、无多出/缺失人物**后方可进入剧本制作。

#### 铁律 C：严禁人物层 AI 脑补（100% 忠于原作像素）
- **仅允许对最终远景环境底图 `Ln`（墙面、拱门、天空、地面、远山）进行语义补全（Inpainting）**。
- **所有人物层（`L1 ~ L(n-1)`）严禁 AI 凭空杜撰原作被遮挡的手臂、肩膀、面部或衣褶**，避免产生二创感与艺术史误导。提取人物层时应尽量基于原图 1:1 像素与高精度 Alpha 遮罩直出，不让图像模型重绘五官纹理。
- 为防止人物层边缘露出未补全的空腔，密集人群画作必须配合下文的**「密度自适应 Z 轴纵深」**收紧层间距并控制横向摆幅。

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
- **开阔场景群像**（如《三博士来朝》背后为山丘废墟）：总纵深可拉开 `10 ~ 13m`（如 `L1: +3.45` 至 `L6: -9.30`）。
- **密集人物/室内拱门群像**（如《夜巡》《最后的晚餐》）：**必须压缩人物层间距**，将 `L1` 到后景人墙 `L4` 压缩在 `0 ~ 3.5m` 区间内（例如 `L1: +1.60, L2: +0.60, L3: -0.45, L4: -1.65, L5(建筑底图): -4.20`），运镜以纵深推拉 + 小角度弧线摇移为主，严防扯出人物遮挡缝隙。
- **非正方形画幅支持**：`viewer.html` v2.0 已内置宽高比自动识别（也可在 `artwork.aspect` 中显式填写 `width / height`，如《夜巡》约 `1.20`），3D 卡片尺寸与舞台前框会自动对齐原画比例，绝不拉伸变形。

---

### Step 4：分辨率、超分与时代器乐配乐
- **WebGL 网页端**：原生 **2K（2048px）** 为最佳甜点区；大屏展览 4K–8K 需在外部用 Upscayl / SUPIR 拆分 RGB 与 Alpha 通道分别超分再合并。
- **时代器乐配乐**：生成 30 秒契合画作时代与克制气质的纯器乐音频（70–85 BPM、无现代电子鼓点），保存为 `bgm.mp3` 放入 `*_assets/` 目录，引擎自动执行 `2.5s` 等功率交叉淡化无缝循环。

---

### Step 5：编写 `stories/<artwork_id>.json`
- 基于 `stories/story_template.json` 配置 `artwork`（含 `aspect` 与 `assetBase`）、`layers`、`chapters`（8–10 幕策展解说）与 `shots`（初始三维机位轨）。

---

### Step 6：导演取景器精调与 1080p MP4 直出
- **本地 Mac/PC**：运行 `python3 server.py` → 打开 `http://localhost:8000/viewer.html?story=stories/<artwork_id>.json` → 点右上角「取景器」飞控微调关键帧 → 点击「一键保存并更新剧本」静默写盘。
- **AI Studio 在线预览**：点击「录制 1080p 音画字幕成片（MP4）」可直接录出完整流畅的音画字幕视频（v2.0 已修复嵌套 iframe 1 秒静帧问题）。

---

## 三、13 条强制工程与艺术质量红线（Quality Gates）

1. **1:1 像素零漂移与宽高比保真**：所有图层保持原画严格宽高比，起点/终点按视锥公式 `s_i = |Z_ref - Z_i| / |Z_ref|` 100% 咬合原画。
2. **握持绑定不可拆断**：所有旗帜、长矛、火枪、权杖等手持道具必须与持有人在同一图层，拆层前须列道具绑定清单并做零位移叠加核验。
3. **严禁人物层 AI 脑补**：仅允许对远景环境底图 `Ln` 做语义补全；所有人物层严格忠于原作像素，严禁杜撰遮挡部位。
4. **密度自适应 Z 轴纵深**：密集人群画作必须压缩人物层间距（`L1~L4` 控制在 `3.5m` 内）并克制横移角度，避免暴露遮挡空腔。
5. **构图动力学匹配**：群像剧本必须先归类构图原型（中心汇聚 / 前冲破框 / 横向对峙 / 多光源剧场）再设计动线，核心主角必有独立慢镜幕。
6. **远景外扩穹幕防黑边**：最终背景层 `isBg: true` 配置 `padding: 1.45 ~ 1.60` 与内凹曲率 `curve: 0.10 ~ 0.18`，确保宽银幕转角不露黑框。
7. **禁止对背景层做旧深度置换**：严禁将含前景轮廓的深度图贴给 `Ln`，防止人物背后出现黑影重影；前景卡片关闭投影。
8. **预乘 Alpha 圆盘散景**：只允许使用片元着色器内 20 点黄金角预乘圆盘散景，禁止全屏 Z-Buffer `BokehPass`。
9. **零抖动与肖像定焦区间**：严禁高频震动、360° 桶滚与广角畸变；镜头 `FOV` 锁定 **`25.5° ~ 36.0°`**，横滚侧倾限 **`±5°` 以内**。
10. **分级近距淡出阈值**：常规人物特写层 `nearFade` 设为 `[0.18, 0.78]`（保障近距面部清晰）；独立树冠/拱门穿行层设为 `[0.05, 0.36]`。
11. **终幕绝对平视定格**：最后关键帧（`t = 0.985 ~ 1.000`）回归 `cam.y = 0, look.y = 0` 绝对平视并归零鼠标偏移，交待“重归画作本身”。
12. **舞台退让与纯净无衬线字幕**：3D 前框/侧幕亮度低于原画暗部（`beamOpacity <= 0.05`）；字幕统一使用无衬线黑体 + 双层轮廓投影，严禁叠加灰色矩形色块。
13. **跨环境稳定 1080p MP4 录制**：录制画布强制偶数 1080p 分辨率、使用静态文字缓存、`recorder.start(1000)` 切片落盘，并将合成画布挂载在视口内 `2px×2px` 透明区配合 `captureStream(30)`，确保本地浏览器与 AI Studio 嵌套 iframe 均稳定录出完整 MP4。
