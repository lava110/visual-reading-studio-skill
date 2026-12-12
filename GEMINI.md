# Visual Reading Studio（视觉化阅读）· 工程架构与 AI Studio 协作规范

将静态 2D 名画转化为**100% 忠于原作笔触、支持 60fps 实时交互与 1080p 音画字幕 MP4 直出**的「视觉化阅读（Visual Reading）」3D 叙事作品。本文件作为仓库根目录指令，供 Google AI Studio（Build 模式）与本地开发自动读取并严格执行。

---

## 一、仓库标准目录结构

```text
visual-reading-studio/
├── GEMINI.md                  # 本规范文件（AI Studio 自动读取的工程与艺术标准）
├── index.html                 # 默认入口（自动跳转至 viewer.html 并透传 ?story= 参数）
├── viewer.html                # 通用 3D 渲染、导演取景器与 1080p MP4 录制引擎（严禁写死特定画作数据）
├── server.py                  # 本地运行时的免弹窗静默写盘服务（POST /api/save-story）
└── stories/
    ├── story_template.json    # 新画作空白剧本模板
    ├── adoration.json         # 基准作品：《三博士来朝》十幕完整剧本
    └── adoration_assets/      # 《三博士来朝》分层资产目录（放入 L1_frame.png ~ L6_ruins.jpg + bgm.mp3）
```

---

## 二、新画作复用 6 步标准流水线（SOP）

当用户提供一幅新画作并要求制作「视觉化阅读」项目时，**严禁修改 `viewer.html` 核心引擎**，按以下 6 步执行：

### Step 1：策展读画与十幕分镜规划（先艺术、后技术）
1. **提炼四维画作结构**：
   - **视觉守门人 / 引路视角**：画中面向画外或具有强烈视线引导的引路人物；
   - **视线接力与情感高潮**：次要人物如何通过眼神与手势指向核心主角（**核心主角必须拥有独立的慢速特写幕**）；
   - **几何构图与哲学对照**：如金字塔构图、神圣静谧 vs. 尘世动荡；
   - **笔触细赏区**：需要肖像定焦慢速停留的肌理区域。
2. **标准 8–10 幕节奏弧线**：
   - `Act 01`：1:1 原画全景建立；
   - `Act 02–03`：画框边缘引路人与构图守望者；
   - `Act 04–06`：铺垫人物 → 视线接力 → **核心主角独立慢镜特写**（最慢节奏、最紧肖像焦段）；
   - `Act 07–08`：周围群像反应横扫；
   - `Act 09`：穿过自然遮挡物（树冠叶隙、拱门等）转场，揭示远景建筑或历史隐喻；
   - `Act 10`：回归绝对水平正视定格，交待“重归画作本身”。

### Step 2：AI 语义拆层与遮挡区补全（Prompt 母版）
根据 Step 1 的动线，将原画按景别拆分为 5–7 个纵深层（`L1` 最近至 `Ln` 最远）。所有图层必须保持与原画完全一致的宽高比和 1:1 像素坐标。

- **前景 / 中景透明层提取（`L1` ~ `L(n-1)`，保存为 PNG）**：
```text
Edit [input_image] to isolate ONLY [target subject description] on a completely transparent background for 3D multi-plane parallax. Keep ONLY [target subject] in their exact 1:1 original pixel positions, scale, silhouettes, brushwork, and lighting (do NOT move, enlarge, crop, or re-center them). Completely erase all other figures, ground, and background elements, leaving all removed areas completely empty on a transparent background (no checkerboard, no solid white or colored fill, no borders). Preserve the aspect ratio of the input image.
```

- **远景底图剥离与语义补全（`Ln`，保存为 JPG）**：
```text
Edit [input_image] to create a clean far-background plate for 3D multi-plane parallax by completely removing [all foreground and midground subjects], while strictly preserving [distant architecture, landscape, and sky elements] in their exact 1:1 original positions and proportions. Seamlessly reconstruct and inpaint all occluded areas behind the removed subjects, filling them with matching [original medium, brushwork, and color palette]. Do not add new people, prominent objects, text, or borders. Preserve the aspect ratio of the input image.
```

### Step 3：分辨率分级与外部超分
- **WebGL 网页端**：原生 **2K（2048px）** 为最佳甜点区，兼顾笔触锐度与 60fps 显存安全。
- **4K–8K 大屏展陈**：使用 Upscayl（`4x-UltraSharp`）或 ComfyUI（`SUPIR`）做 4× 超分；透明 PNG 必须拆分 RGB 与 Alpha 通道分别超分后再合并，避免边缘白边/黑边。

### Step 4：时代器乐配乐
- 生成 30 秒契合画作时代与克制气质的纯器乐音频（70–85 BPM、古乐器室内乐质感、无现代鼓点），保存为 `bgm.mp3` 放入对应 `*_assets/` 目录。引擎内置 Web Audio 会自动做 `2.5s` 等功率余弦交叉淡化无缝循环。

### Step 5：生成 `stories/<artwork_id>.json`
- 基于 `stories/story_template.json` 生成完整剧本 JSON，确保 `assetBase` 指向 `./<artwork_id>_assets/`，并为每一幕撰写策展导览文案（`act`、`title`、`desc`）。

### Step 6：导演取景器精调与 1080p MP4 直出
- **本地开发（Mac/PC）**：运行 `python3 server.py`，访问 `http://localhost:8000/viewer.html?story=stories/<artwork_id>.json`。点击右上角「取景器」飞控调整机位后，点击「一键保存并更新剧本」可直接静默覆写本地 JSON。
- **AI Studio 在线预览**：预览环境中无 Python 后端，点击「一键保存并更新剧本」会自动调用浏览器文件保存弹窗导出 JSON，替换回仓库即可。

---

## 三、10 条强制工程与艺术质量红线（Quality Gates）

生成任何新剧本或维护引擎时，必须严格满足以下 10 条约束：

1. **1:1 像素零漂移**：所有 `L1~Ln` 保持原始宽高比；在 `t = 0.0` 与 `t = 1.0` 时，按视锥公式 `s_i = |Z_ref - Z_i| / |Z_ref|` 缩放，确保边缘 100% 咬合原画。
2. **远景外扩穹幕防黑边**：最终背景层 `isBg: true` 必须设 `padding: 1.45 ~ 1.60` 与内凹曲率 `curve: 0.12 ~ 0.18`，防止 16:9 / 2.35:1 宽屏横摇露出黑框。
3. **禁止对背景层做旧深度置换**：多层卡片模式下严禁将含前景人物轮廓的深度图贴给 `Ln`，防止人物背后出现黑色重影；前景卡片必须关闭阴影投射。
4. **预乘 Alpha 圆盘散景**：只允许使用着色器内 20 点黄金角预乘圆盘散景，禁止使用全屏 Z-Buffer `BokehPass` 造成透明边缘黑边。
5. **零抖动与肖像定焦区间**：严禁相机震动、360° 桶滚与广角畸变；镜头 `FOV` 严格限制在 **`25.5° ~ 36.0°`**，横滚角限制在 **`±5°` 以内**。
6. **分级近距淡出阈值**：常规人物特写层 `nearFade` 设为 `[0.18, 0.78]`（保证 `1.3m` 特写 100% 实心清晰）；树冠/拱门穿行转场层设为 `[0.05, 0.36]`。
7. **终幕绝对平视定格**：最后一个关键帧（`t = 0.985 ~ 1.000`）必须回到 `cam.y = 0, look.y = 0` 绝对平视并归零鼠标偏移，交待“重归画作本身”。
8. **话剧舞台明度退让**：3D 镜框与侧幕亮度必须低于原画最暗部，`beamOpacity <= 0.05`，绝不抢夺画心视觉焦点。
9. **统一无衬线黑体与无蒙层投影**：录制画布与网页预览共用无衬线黑体栈，使用双层轮廓投影保证清晰度，严禁在字幕下方叠加半透明灰色矩形色块。
10. **H.264 偶数尺寸与静态文字缓存**：录制画布宽高必须向下对齐为**偶数**（上限 1080p），文字层仅在切幕时重绘缓存并配合 `captureStream(0)` + `requestFrame()` 逐帧推送，杜绝编码器卡帧。
