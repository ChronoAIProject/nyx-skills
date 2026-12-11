# 视频技术执行指南（按需加载）

## 技术路线与画幅选择
| 内容与场景 | 推荐画幅 | 首选可行路线 | 注意点 |
|---|---|---|---|
| 例会推介、产品发布、品牌概念片、UI demo、大屏汇报 | **`16:9`（1920×1080）** | HTML/CSS/SVG（3D 透视 + 景深虚化 + 精致静态道具）或录屏/HyperFrames/Remotion | 优先连续单世界转场、克制主色与宽幅留白；避免在大屏播 `9:16` 导致左右 2/3 黑边；不虚构不存在功能 |
| 财经资讯、新闻、移动端强留存短视频 | **`9:16`（1080×1920）** | HyperFrames / HTML+CSS+SVG（零卡片框高能快剪）或授权片段混剪 | 时间戳、来源、实际画面与示意图明确区分；35–55s 高能不注水 |
| 数据/知识图解、白板、代码教程 | 横屏 `16:9` / 竖屏 `9:16` 按平台定 | SVG/HTML 或 Canvas / HyperFrames / Remotion / Motion Canvas | 真实比例、标注、字体和阅读速度 |
| 3D、抽象、像素、粒子 | 按场景匹配 `16:9` / `9:16` | Three.js 或 Canvas 2D | 预检 WebGL、固定种子、性能小样；复杂粒子优先 Canvas |
| Vlog、广告、长片、双平台复用 | 主场景先出主画幅，副场景独立重构 | 现成授权素材 + FFmpeg/编辑框架 | 主叙事、素材授权、章节节奏；跨比例独立重排不暴力裁切 |

默认避免重装庞大依赖；先检测现有环境（ffmpeg/ffprobe、Python、Node、浏览器、字体、音频工具），确认安装权限；无依赖就选轻量方案或给出缺失项，不编造成功。锁定依赖版本；第三方下载不执行不可信脚本。原演示固定 61 秒、30fps、120 BPM 并非通用参数。

可选预检脚本（按本 Skill 实际安装目录解析路径，只读、无第三方依赖）：
```bash
python3 <skill_dir>/scripts/check_env.py --probe-tts
```
常见本地环境陷阱（以实测为准，不假设默认可用）：
- **FFmpeg 缺少 `drawtext` / `subtitles` / `ass` 滤镜**：部分精简构建（如未编入 `libfreetype`/`libass` 的 Homebrew 构建）无法用 FFmpeg 直接烧录文字/字幕；此时可在 HTML/CSS/SVG/Canvas、Pillow 中渲染画面文字/字幕，或以 `mov_text` 软封装 SRT，同时保留独立 `.srt`/`.vtt` 文件。
- **未安装 Playwright 但本机有 Chrome/Chromium + Node.js**：不必强装 Playwright；可直接用本 Skill 内置零依赖脚本 `<skill_dir>/scripts/render_cdp.mjs`，通过 Chrome `--remote-debugging-pipe` + 临时 `--user-data-dir` 驱动 `window.renderFrame(t)`（免监听端口、离线与沙箱可用），亦完全支持继续自由选择 Remotion、Motion Canvas、Playwright、Python/Pillow 或 FFmpeg 混剪。
- **系统 TTS（如 macOS `say`）在受限沙箱中可能静默输出空音频头**：生成旁白后务必用 `ffprobe` 校验实际时长 > 0；若受沙箱限制，应在授权宿主环境运行或切换其他合规音轨方案。
- **中文字体**：在 macOS 浏览器/CoreText 路径优先 `PingFang SC`、`Hiragino Sans GB`、`Heiti SC`、`Songti SC`；若使用 Python/Pillow 等直接加载字体文件的路线，先确认真实字体文件路径与字形覆盖。

## 可复现的时间轴与渲染
- `timeline.json` 是剪辑时钟的唯一依据。使用 `start_frame`（含）与 `end_frame`（不含）；主画面分段连续，允许多轨叠加但应另外记录叠加层，不能把转场重复计时。用有理数 FPS；`t = frame / fps`，总时长由总帧数确定。音频事件以同一全局时钟映射至采样点。配音先测真实时长，不靠字符数猜测；字幕与实测语音对齐。
- 浏览器渲染可用 `window.renderFrame(t)` 或等价接口：相同时间和种子产生相同场景。用可控帧时间计算动效；避免定时器、系统时间或未固定随机状态影响渲染。先等待字体、图片、纹理、模型等依赖真正完成加载，再截图。
- Playwright 或内置零依赖 Chrome CDP 渲染器（`<skill_dir>/scripts/render_cdp.mjs`）驱动浏览器按帧定位场景，经图片序列或 pipe 交 FFmpeg；静态字幕/简单图形也可直接 Python 或 FFmpeg 渲染以节省开销。以上内置脚本均为可选辅助工具，不限制改用 Remotion、Motion Canvas、Three.js、实拍剪辑或其它更合适的技术路线。WebGL 按实际 GPU 能力选择渲染配置；测试软件渲染，失败则降低复杂度或改 2D，不空白交付。
- 先抽样 5–6 个场景关键帧/转场（长片按关键段落采样），合成接触表检查布局（例如 `node <skill_dir>/scripts/render_cdp.mjs --html scene.html --timeline timeline.json --frames 0,30,150,300,450,599 --contact-sheet previews/contact-sheet.png`）。代表段试渲染并测时；昂贵模糊、粒子、重复几何可缓存。检查真实字体字形、长中文、字幕边距、透明层。预览满意后才批量运行；分段缓存，改一段只重渲染必要范围。
- 合成前核对各段分辨率、像素格式、编码/时基及帧数。若不一致先标准化，确保 concat 后无缝。对于非整数帧率，以精确有理数计算，不把 29.97 约等于 30 来累计时间。

## 画面动态与视听质感（反 PPT 化原则，不限制具体风格）
代码视频最容易落入“静态深色圆角卡片轮播（SaaS 仪表盘式 PPT）”的平庸陷阱。以下为提升视频感与导演质感的第一性原理启发，不限定任何特定配色、构图或技术栈：
- **连续单世界与景深聚焦（品牌/产品发布片）vs 零卡片框高能快剪（财经/资讯/悬疑短视频）**：
  - 品牌/产品片优先用连续单世界镜头推拉平移、物件展开/变形与景深虚化（`blur`）串联叙事，减少无意义的生硬硬切；
  - 强留存财经/资讯/悬疑短视频若落入「多块圆角矩形信息卡片堆叠（单屏 60–80 字）+ 4–6 秒静态停留 + 教科书平稳解说 + 催眠循环环境音」，即便配色高级也很难看完。破局范式：**彻底删除卡片框**，用 3–4 套全屏高反差视觉世界（如黑曜暗底 / 冲击绯红 / 档案新闻纸 / 深绿金库）硬切推进，**每 1.5–2.5 秒一镜**、**单镜头仅保留 1 个巨型数字或 1 个动态机关**（≤ 4–6 个核心大词），全镜头叠加连续微推拉缩放消除死帧；宁可压缩到 **35–45 秒高能不注水**，不硬凑 60 秒。
  - 深色与浅色纸面镜头高速切换时，顶栏文字/进度条必须随当前镜头背景极性动态反色（暗底浅字 / 纸底炭黑无阴影），防止浅底白字发虚；口播双语字幕优先全宽柔和渐变暗带 + 锐利文字投影，不贴厚重圆角黑盒。
- **克制色彩、实体微缩道具与混合质感**：主色通常控制在 1–2 个品牌色加极少量语义警示色，用可感知的实物隐喻（票据、档案夹、盖章、表盘、开关、断缆火花、资金流、天平、矩阵点阵、激光防线标尺与柔和多层投影）替代粗糙霓虹发光和圆角卡片堆叠；纯代码难以表现细腻 3D/静物材质时，采用「精致静态微缩资产 + 代码精准 UI/连线动效」的混合路线。
- **音频策略、静音骤停与强节拍设计**：产品发布片、品牌片等适合音乐主导的任务，可直接用高质量配乐配合画内主副标题与微动效讲清故事，不必强加 AI 旁白或底部黑框字幕；需要旁白时优先真人配音或高质量神经语音（如 `uv run --with edge-tts` 神经主播音色，按段缓存并加瞬断重试，`+8%～+12%` 语速更贴近高能纪录片），避免机械感明显的系统基础 TTS 直出。悬疑/资讯类短视频避免全程平铺柔和环境音：可在核心反转前切出 **0.3–0.4 秒彻底静音真空（`-∞ dB`）** 配合全屏极简反差字，紧接重低音 Drop 切入驱动感节拍（如 128 BPM 底鼓/机械滴答/低频脉冲 + 侧链闪避压在人声之下）及精裁 CC0 冲击/转场/UI 音效；若外部音效库检索偶发 503 限流，避免高频连刷，可用已有 CC0 音效叠加程序化节拍混音兜底。
- **轻量零依赖动效原语库与低内存 DOM 复用（v2.0 新增）**：纯代码或混合路线优先直接引入 `<skill_dir>/scripts/motion-kit.js`（约 215 行原生 ES Module，零 npm 依赖）：用 `createAuraField`（纯 CSS 非对称径向溢光）替代昂贵的全屏 SVG `feGaussianBlur`、用 `renderBackdropTexture` 离屏一次生成径向半调点阵或 3×2 极细参考线、用 `spring()` 与 `capsuleLightSweep()` 替代呆板的 `opacity + translate` 淡入。**严禁在 `renderFrame(t)` 中每帧清空重建整棵 SVG DOM**，应初始化建好图层并仅更新 `transform / opacity / stroke-dashoffset`，可显著降低低内存设备的 GC 抖动与软渲染耗时。
- **物理拟音（Kinetic Foley）与声音留白**：高级动效需配合物理一致的极简声音——光迹掠过配轻空气感 sweep、胶囊/印章落定配柔和木质或玻璃轻敲、极性硬切配克制低频脉冲、静谧对话镜头抽空鼓点仅留空气感，避免全程平铺廉价循环电子垫乐。
- **HyperFrames / GSAP / SVG 渲染高频避坑清单**：
  - **HyperFrames 音频与低内存渲染**：`<audio>` 必须带显式 `id` 属性（否则易触发 `media_missing_id` 导致导出无声）；在可用内存偏紧主机（如 16 GB 总内存 / <4 GB 可用）优先纯 2D 画布，避免多 3D 画布并行，并加 `--low-memory-mode` 锁定单 worker 稳态出片。
  - **GSAP 与 CSS/SVG `transform` 冲突**：不要在 CSS 中写 `transform: scaleX(0)` 再用 `gsap.to` 动效（会覆盖其他 transform 并触发 lint 报错），统一由 `gsap.fromTo` 接管完整状态；不要直接用 GSAP 动画带内联 `transform="translate(x,y)"` 的 SVG `<g>`，应在外层 `<g transform="translate(x,y)">` 定位、内层 `<g id="...">` 做动画。
  - **SVG 指针/旋转圆心偏移坑**：对 SVG `<g>` 使用 CSS `transformOrigin: "0px 0px"` 会按元素外接框左上角而非数学坐标 `(0,0)` 旋转，导致表盘指针脱离轴心；对精确圆心旋转（仪表盘指针、雷达扫描等），改用 SVG 原生 `el.setAttribute("transform", "rotate(" + deg + ")")`，配合外层 `<g transform="translate(cx,cy)">` 可保证 100% 几何居中。
  - **Chromium 1D 水平/垂直 SVG `<line>` 滤镜裁切坑**：对纯水平（`y1=y2`）或纯垂直（`x1=x2`）的 SVG `<line>` 施加默认 `filterUnits="objectBoundingBox"` 的发光/模糊滤镜时，因外接框高/宽为 0，整条线会被静默裁成不可见；必须显式声明 `filterUnits="userSpaceOnUse"` 或改用实心 `<rect>`。
- **材质、码率效率、解码复核与磁盘清理**：避免每帧叠加全屏高频随机噪点（会导致 60 秒 1080p 视频体积从 ~5–15 MB 暴涨至 60+ MB），优先静态纸纹/微点阵或低频光影材质；在无头 Chrome 软件渲染（`--disable-gpu`）下，抽帧核查 `backdrop-filter: blur()` 透明层是否裁切；导出前确认像素格式为标准 `yuv420p` + `bt709`（避免 full-range `yuvj420p` 偏色）；浏览器预览通过后，**最终 MP4 仍须直接用 `ffmpeg` 解码抽帧拼图复检**（防止编码或合成差异漏网）；验收通过后及时清理可复现的大型未压缩中间文件（如临时 `.wav` 与旧版草稿截屏）。
- **神经语音 TTS、双语高对比字幕、实屏羽化合成与仓库 CI 铁律（v2.1 实战避坑清单）**：
  - **TTS 合成前强制 IPA 音素预检 + 零重叠断言 + 分句缓存**：使用 `Kokoro-82M` / `espeak-ng` 等神经语音时，**严禁把 `AI` 写成 `"Ay Eye"`**（`espeak-ng` 会读成 `"II"` `/ˈaɪ ˈaɪ/`！应直接写 `"AI"` 得 `ˌeɪˈaɪ`）；直接写 `"PDF"`、`"GPU"`、`"four-oh-three"`（403），把 `"read-back"` 在 TTS 输入中写为 `"reed-back"`（否则易读成过去式 `red-back`），并规避 `"live"` 等多音词（在动词位置易读成 `/lɪv/`，改用 `"ready"` / `"on duty"`）。每句合成前先打印 `tokenizer.phonemize()` 审音，合成后按句缓存 `tts_<id>.wav`（微调单句 10 秒重出），并加自动化断言 `next_start - prev_voice_end >= 0.08s` 杜绝任何两句旁白叠声。
  - **跨黑白极性高对比双语字幕带**：当视频在深黑与纯白 `#FFFFFF` 画布之间高频切换时，浅淡渐变条会导致纯白帧上的白色中文字幕发虚；应采用 **顶部 28px smoothstep 柔边过渡进 `91%` 不透明度深空黑 `#070B14`（`alpha = 234`）+ `1px` 极细顶边高光** 的底部字幕带，在纯白与深黑画面上均可保持 `> 13:1` 清晰对比度且无廉价方框感。
  - **FFmpeg 实屏羽化合成滤镜顺序铁律**：用灰度余弦羽化蒙版叠加多段真实录屏时，① 必须先对单张蒙版流做 `split[m1][m2]`（同一输入流不可被重复消费）并给 `-loop 1` 蒙版显式加 `-t <dur>`；② 必须先执行 `[clip][mask]alphamerge=shortest=1` 再执行 `fade=t=in/out:alpha=1`（若先 `fade` 后 `alphamerge`，alpha 淡入淡出会被蒙版覆盖失效！）；③ 最后再执行 `setpts=PTS-STARTPTS+<start>/TB` 落位时间轴。
  - **带 Harness / Filemap 校验仓库的首提交原子登记**：向包含资产清单校验（如 `.chrono-harness/filemap.project.json`）的 Git 仓库提交新 `.mp4` / `.srt` 时，**务必在第一笔 commit 内同步登记新文件路径**，避免后续补提导致 `push` 事件校验对比 `base..head` 报 `unregistered path in base`。

## 节奏与声音
- 语音主导：画面与语义同步；配乐给旁白让位。数据图表保留理解时间。纯视觉音乐主导：可从 BPM 和节拍生成转场、动效和音效事件。不要为了卡点剪掉重要信息。
- 音乐、拟音可原创算法合成，或使用权利清楚的音乐/素材；不得复制未授权曲目或伪造新闻原声。真人配音与 TTS 取决于用户许可和实际能力，不冒充真人。
- 独立音轨（旁白、BGM、SFX）；检查底噪、音量、峰值、对白可懂度与同步。按平台规范选响度目标，无明确规范时可用约 -14 至 -16 LUFS 作为网络发行的起点，真峰值预留约 1 dB；并非所有内容的硬标准。
- 普通转场不必白闪；避免密集高对比闪烁。优先可读的运动、视觉层级和对比。

## 检验与输出
通常输出 MP4（H.264 + AAC，标准 `yuv420p`，适用时 `+faststart`），编码质量/码率按素材、目标体积和平台限制选择，不固定 3.4Mbps。无声任务应显式标记不要求音轨。

**中 / 英文及双语字幕规范**：
- **语种匹配**：单语受众保持纯中文或纯英文；双语/跨语种（如英文配音面向中文受众、国际产品发布片）用明确主次层级展示中英双语（主语高对比、副语小一号并降不透明度），并同步输出同源 `timeline.json` 时钟的 `subtitles_zh.srt` 与 `subtitles_en.srt`。
- **呈现形态**：画内文案已充分自解释的视觉/发布片，不必在底部重复贴厚重黑框字幕条；口播解说为主的视频可烧录简洁高对比字幕（中文每行约 12–18 字、英文按意群断行，避免单字孤行，置于平台 UI 安全区内）。
- **零重编码软封装中/英双轨字幕（可选）**：可在保留干净画面的同时让播放器自由切换中/英字幕：
```bash
ffmpeg -y -i final.mp4 -i subtitles_zh.srt -i subtitles_en.srt -map 0 -map 1 -map 2 -c copy -c:s mov_text -metadata:s:s:0 language=zho -metadata:s:s:1 language=eng final_dual_sub.mp4
```

结构与技术验证示例（按本 Skill 实际安装目录解析路径；可选附加 `--check-decode`、`--check-audio`、`--check-web-compat`、`--check-craft`）：
```bash
python3 <skill_dir>/scripts/validate_video.py /path/to/project/timeline.json --video /path/to/project/final.mp4 --check-decode --check-audio --check-craft --report /path/to/project/technical-report.json
```
解码检查示例：
```bash
ffmpeg -v error -xerror -i final.mp4 -map 0:v:0 -map '0:a?' -f null -
```
检查输出实际退出码；若无音轨是设计要求则不阻断。抽帧、波形和响度不能证明故事质量或每个卡点准确，必须配合人工或有能力的 agent 检查。对于最终帧数、字幕、音轨对齐、素材许可及来源，保留可追溯记录。无法观看/收听时标为未验证，不把元数据通过当作观看通过。
