# 81 个可安装技能 · 81 installable skills

[中文安装说明](../README.md) · [English setup](../README.en.md)

按 Ctrl+F 或 ⌘F 查用途，点技能名查看说明。下例只安装绘图和实验剪辑两个技能。部分任务还需安装对应软件，参见[工具依赖](../THIRD_PARTY.md)。

Use Ctrl+F or ⌘F to find a task. Select a name to read its guide. The example installs just the plotting and lab editing skills. Some workflows need [additional software](../THIRD_PARTY.en.md).

```sh
python install.py list --search 字幕
python install.py list --search CAD
python install.py install --skill academic-plotting --skill lab-demo-edit
```

## 课程设计与演示 · Project workflows

| Skill | 用途 | Purpose |
| --- | --- | --- |
| [engineering-media-studio](../skills/engineering-media-studio/SKILL.md) | 串联课程设计、建模、实验记录和答辩演示，核对交付文件。 | Plan an engineering project from CAD and lab data through the final presentation. |
| [lab-demo-edit](../skills/lab-demo-edit/SKILL.md) | 把实验镜头表换算成剪辑时间线，导出剪映可用的 SRT 字幕。 | Turn a lab shot list into timed captions and export SRT subtitles for CapCut. |
| [drawio-skill](../skills/drawio-skill/SKILL.md) | 制作和校验可编辑的实验流程图与工程框图。 | Create and validate editable lab workflows and engineering block diagrams. |

## 机械建模与 3D 打印 · CAD and 3D printing

| Skill | 用途 | Purpose |
| --- | --- | --- |
| [cad](../skills/cad/SKILL.md) | 用 build123d 建立可修改的零件和装配，核对几何并导出 STEP 或 STL。 | Create editable parts and assemblies, check geometry, and export STEP or STL. |
| [cadquery-llm](../skills/cadquery-llm/SKILL.md) | 编写参数化实体、选择器和倒角，导出工程几何。 | Write parametric solids, selectors, and fillets, then export geometry. |
| [engineering-drawing](../skills/engineering-drawing/SKILL.md) | 从零件几何生成带尺寸、孔标注和标题栏的工程图。 | Generate drawings with dimensions, hole annotations, and title blocks. |
| [fea](../skills/fea/SKILL.md) | 为给定材料、约束和负载建立线弹性静力模型，核对网格、位移和应力。 | Prepare static linear analysis and check loads, mesh, displacement, and stress. |
| [print3d](../skills/print3d/SKILL.md) | 按打印机与喷嘴配置切片，核对板面和切片预览，交付 G-code。 | Slice against a printer profile and check bed placement and layer previews. |
| [render](../skills/render/SKILL.md) | 给 STEP 或参数化模型设置材质、灯光和相机，生成产品图与转台视频。 | Render product images and turntable videos from CAD geometry. |

## 电子与机器人 · Electronics and robotics

| Skill | 用途 | Purpose |
| --- | --- | --- |
| [easyeda-format-skill](../skills/easyeda-format-skill/SKILL.md) | 查阅嘉立创 EDA 专业版图元格式，生成数据并按文档类型校验。 | Generate EasyEDA Pro objects and validate them by document type. |
| [embedded-systems](../skills/embedded-systems/SKILL.md) | 按芯片规格和实时约束设计固件，覆盖中断、DMA、RTOS 与功耗。 | Design firmware around hardware and timing constraints, including interrupts, DMA, and RTOS scheduling. |
| [pcb](../skills/pcb/SKILL.md) | 规划 KiCad 原理图与 PCB 布局，检查网络、设计规则和制造输出。 | Plan KiCad schematics and layouts and check nets, rules, and manufacturing outputs. |
| [robot-perception](../skills/robot-perception/SKILL.md) | 处理相机、点云、标定和时间同步，核对传感器数据与坐标系。 | Plan and verify a perception pipeline for a robot. |
| [robot-simulation](../skills/robot-simulation/SKILL.md) | 从连杆、关节、惯量与坐标系建立 URDF、SRDF 或 MJCF 仿真描述。 | Set up robot simulation scenarios and verify the resulting behavior. |
| [ros2](../skills/ros2/SKILL.md) | 实现 ROS 2 节点、服务、参数和 QoS，排查构建与通信问题。 | Build ROS 2 nodes, packages, and runtime configuration. |
| [tf2-transforms](../skills/tf2-transforms/SKILL.md) | 发布和查询 TF2 坐标变换，定位时间戳与坐标树错误。 | Check TF2 coordinate frames and transforms. |

## 实验与数据分析 · Experiments and data analysis

| Skill | 用途 | Purpose |
| --- | --- | --- |
| [experimental-design](../skills/experimental-design/SKILL.md) | 安排多因素实验、独立重复、随机顺序和分组，生成试验表。 | Plan factorial experiments, independent replicates, randomized runs and blocks. |
| [statistical-power](../skills/statistical-power/SKILL.md) | 按预期效应估算样本量、统计功效或最小可检测差异。 | Estimate sample size, statistical power or a minimum detectable effect. |
| [uncertainty-and-units](../skills/uncertainty-and-units/SKILL.md) | 换算工程单位，检查量纲，传播测量不确定度并整理误差预算。 | Convert engineering units, check dimensions and propagate measurement uncertainty. |
| [pandas-pro](../skills/pandas-pro/SKILL.md) | 清洗传感器日志，合并 CSV 和 Excel 表，核对键值、缺失与时间序列。 | Clean sensor logs, join CSV or Excel data and check keys, missing values and timestamps. |
| [statistical-analysis](../skills/statistical-analysis/SKILL.md) | 检查实验数据的缺失值、分组和检验前提，解释效应量与置信区间。 | Check missing observations, group structure and assumptions before reporting effects and confidence intervals. |
| [sql-pro](../skills/sql-pro/SKILL.md) | 编写报表查询，核对表连接、窗口函数、索引和执行计划。 | Build reporting queries and review joins, window functions, indexes and query plans. |

## 视频剪辑与动效 · Video editing and motion

| Skill | 用途 | Purpose |
| --- | --- | --- |
| [capcut-edit](../skills/capcut-edit/SKILL.md) | 检查、备份并修改可读取的剪映或 CapCut 草稿，调整字幕、片段与音量。 | Back up and edit captions, clips and audio in readable CapCut or Jianying drafts. |
| [ffmpeg](../skills/ffmpeg/SKILL.md) | 处理格式转换、画幅、帧率、音频和压缩参数。 | Convert media and adjust framing, frame rates, audio, and compression. |
| [video-edit](../skills/video-edit/SKILL.md) | 用本地 FFmpeg 完成裁剪、拼接、变速、音轨替换和交付导出。 | Trim, cut, concatenate, retime, replace audio, and export video. |
| [slack-gif-creator](../skills/slack-gif-creator/SKILL.md) | 用 Python 绘制并验证短 GIF 的帧率、尺寸和压缩。 | Create short GIFs and check frame rate, dimensions, and compression. |
| [openmotion-bilingual-captions](../skills/openmotion-bilingual-captions/SKILL.md) | 为口播视频编排双语字幕，核对断句、译文和时间轴。 | Align captions in two languages with a video timeline. |
| [openmotion-caption-styling](../skills/openmotion-caption-styling/SKILL.md) | 调整字幕字重、行宽、留白和展示节奏，比较不同预览样式。 | Review caption weight, line length, spacing, and timing. |
| [openmotion-storyboard-to-motion](../skills/openmotion-storyboard-to-motion/SKILL.md) | 将已确认的静态分镜转成逐镜可修改的动画合成。 | Turn an approved storyboard into editable motion compositions. |
| [gsap-core](../skills/gsap-core/SKILL.md) | 给网页演示添加 GSAP 动画，控制时长、顺序与交错。 | Author GSAP timelines and coordinate animation with interface state. |
| [gsap-performance](../skills/gsap-performance/SKILL.md) | 检查 GSAP 动画的布局重算、渲染成本和播放流畅度。 | Diagnose browser animation performance. |

## 科研、报告与笔记 · Research, reports and notes

| Skill | 用途 | Purpose |
| --- | --- | --- |
| [academic-plotting](../skills/academic-plotting/SKILL.md) | 选择数据图型、可读配色和矢量导出，保留生成图表的脚本。 | Choose a chart, use an accessible palette, and export reproducible figures. |
| [literature-review](../skills/literature-review/SKILL.md) | 记录检索策略、文献筛选与证据来源，核对引用并形成综述。 | Document searches, screening, and sources for a literature review. |
| [scientific-critical-thinking](../skills/scientific-critical-thinking/SKILL.md) | 核对研究设计、抽样、混杂、统计推断和结论适用范围。 | Check research design, sampling, confounding factors, and the scope of conclusions. |
| [scientific-writing](../skills/scientific-writing/SKILL.md) | 组织报告结构、论据来源和作者信息，检查引用与正文一致性。 | Organize a report and check that its citations support the claims. |
| [presenting-conference-talks](../skills/presenting-conference-talks/SKILL.md) | 把研究问题、方法和结果组织成适合口头报告的幻灯片。 | Organize questions, methods, and findings into slides for an oral presentation. |
| [baoyu-format-markdown](../skills/baoyu-format-markdown/SKILL.md) | 检查中英文混排空格与部分加粗标点，另存 Markdown 副本。 | Check Chinese and English spacing and bold punctuation in a separate Markdown copy. |
| [humanizer](../skills/humanizer/SKILL.md) | 润色说明和演示稿，保留作者原意与事实。 | Polish prose and presentation scripts while preserving meaning and facts. |
| [research](../skills/research/SKILL.md) | 查阅一手资料并形成研究记录。 | Read primary sources and document findings. |
| [json-canvas](../skills/json-canvas/SKILL.md) | 将实验任务、资料和关系整理为可编辑的 JSON Canvas。 | Organize lab work, materials, and relationships on a JSON Canvas. |
| [obsidian-bases](../skills/obsidian-bases/SKILL.md) | 用属性、过滤和公式把笔记组织成可查询的资料表。 | Build queryable note tables with properties, filters, and formulas. |
| [obsidian-markdown](../skills/obsidian-markdown/SKILL.md) | 组织带双链、嵌入和属性的课程笔记。 | Organize notes using links, embeds, and properties. |

## 编程与测试 · Programming and testing

| Skill | 用途 | Purpose |
| --- | --- | --- |
| [cpp-pro](../skills/cpp-pro/SKILL.md) | 编写和调试 C++20/23 项目，分析模板、并发、内存与 CMake 配置。 | Develop and debug C++20 and C++23 code, including templates and concurrency. |
| [python-pro](../skills/python-pro/SKILL.md) | 组织带类型标注的 Python 程序，检查测试、异步代码与项目依赖。 | Develop typed Python applications and check asynchronous code, tests, and dependencies. |
| [code-review](../skills/code-review/SKILL.md) | 对照项目约定和需求审查改动。 | Review changes against documented conventions and requirements. |
| [codebase-design](../skills/codebase-design/SKILL.md) | 讨论模块接口与可测试性。 | Discuss module interfaces and testability. |
| [diagnosing-bugs](../skills/diagnosing-bugs/SKILL.md) | 围绕可观察现象定位回归原因。 | Track regressions through reproducible symptoms. |
| [domain-modeling](../skills/domain-modeling/SKILL.md) | 整理领域术语和设计决策。 | Document domain vocabulary and design decisions. |
| [improve-codebase-architecture](../skills/improve-codebase-architecture/SKILL.md) | 检查模块职责并评估重构机会。 | Review module responsibilities and refactoring opportunities. |
| [prototype](../skills/prototype/SKILL.md) | 制作小原型来检验设计假设。 | Test a design assumption with a small prototype. |
| [software-engineering-guides](../skills/software-engineering-guides/SKILL.md) | 查阅 FastAPI、Rust、需求、接口联调、架构选择和部署指南。 | Consult guides to FastAPI, Rust, requirements, integration, architecture and deployment. |
| [spec-miner](../skills/spec-miner/SKILL.md) | 从现有代码和测试提取功能、业务规则和边界条件，附文件与行号。 | Trace features, business rules and edge cases to code and test locations. |
| [tdd](../skills/tdd/SKILL.md) | 用红绿重构循环编写回归测试。 | Add regression tests through the red-green-refactor cycle. |
| [webapp-testing](../skills/webapp-testing/SKILL.md) | 通过 Playwright 打开自己的应用，验证元素、交互和截图。 | Test interaction in your app and capture screenshots with Playwright. |
| [web-performance](../skills/web-performance/SKILL.md) | 测量网页加载、交互响应和布局稳定性，定位性能瓶颈。 | Measure web loading, responsiveness and visual stability to locate bottlenecks. |

## 学习和团队协作 · Study and teamwork

| Skill | 用途 | Purpose |
| --- | --- | --- |
| [grill-me](../skills/grill-me/SKILL.md) | 通过追问明确设计假设。 | Clarify a design's assumptions through questions. |
| [grill-with-docs](../skills/grill-with-docs/SKILL.md) | 把需求讨论整理成设计记录。 | Capture design discussions in project documentation. |
| [grilling](../skills/grilling/SKILL.md) | 梳理方案中的待决问题。 | Identify decisions a proposal still needs. |
| [handoff](../skills/handoff/SKILL.md) | 整理下一次开发会话所需的交接信息。 | Prepare context for a later development session. |
| [scaffold-exercises](../skills/scaffold-exercises/SKILL.md) | 为一门课程组织题目、答案与讲解。 | Organize course exercises, answers, and explanations. |
| [setup-matt-pocock-skills](../skills/setup-matt-pocock-skills/SKILL.md) | 为项目选择术语文档和工单系统。 | Choose project vocabulary files and an issue tracker. |
| [teach](../skills/teach/SKILL.md) | 在工作区安排循序渐进的练习。 | Set up a sequence of practice exercises in a workspace. |
| [to-questionnaire](../skills/to-questionnaire/SKILL.md) | 将待决选择整理为问卷。 | Turn unresolved choices into a questionnaire. |
| [triage](../skills/triage/SKILL.md) | 整理已有项目问题和贡献者反馈。 | Organize project issues and contributor feedback. |
| [wait-what](../skills/wait-what/SKILL.md) | 用不同的解释方式重述难懂的回答。 | Explain a difficult answer in a different way. |
| [writing-for-agents](../skills/writing-for-agents/SKILL.md) | 编写面向开发代理的项目说明。 | Write project instructions for coding agents. |

## 网页与视觉设计 · Web and visual design

| Skill | 用途 | Purpose |
| --- | --- | --- |
| [brandkit](../skills/brandkit/SKILL.md) | 为项目整理视觉规范与图像资产。 | Organize visual guidelines and imagery for a project. |
| [design-taste-frontend-v1](../skills/design-taste-frontend-v1/SKILL.md) | 设计具有明确视觉方向的展示页。 | Choose a visual direction for a project website. |
| [design-taste-frontend-v2-experimental](../skills/design-taste-frontend-v2-experimental/SKILL.md) | 试验展示页面的字体与布局。 | Explore typography and layout for a project website. |
| [emil-design-eng](../skills/emil-design-eng/SKILL.md) | 打磨演示页面的交互和动效。 | Refine interactions and animation in a demo page. |
| [figma-designer](../skills/figma-designer/SKILL.md) | 在 Figma 中组织页面与组件。 | Organize Figma pages and components. |
| [frontend-design](../skills/frontend-design/SKILL.md) | 设计课程演示网页的排版、配色和交互层次。 | Design the layout, palette, and interactions of a web interface. |
| [gpt-taste](../skills/gpt-taste/SKILL.md) | 评估网页布局与视觉层次。 | Review page layout and visual hierarchy. |
| [high-end-visual-design](../skills/high-end-visual-design/SKILL.md) | 为品牌展示设计柔和的视觉层次。 | Design a softer visual hierarchy for a brand or demo. |
| [image-to-code](../skills/image-to-code/SKILL.md) | 将界面参考图转成前端实现。 | Implement a frontend from a visual reference. |
| [imagegen-frontend-mobile](../skills/imagegen-frontend-mobile/SKILL.md) | 用图像概念稿设计移动页面。 | Design a mobile interface from image concepts. |
| [imagegen-frontend-web](../skills/imagegen-frontend-web/SKILL.md) | 用图像参考设计网页。 | Design a website from image references. |
| [industrial-brutalist-ui](../skills/industrial-brutalist-ui/SKILL.md) | 设计工业风网页界面。 | Design industrial-style web interfaces. |
| [landing-page-design](../skills/landing-page-design/SKILL.md) | 策划项目展示页的内容和视觉层次。 | Plan landing-page content and hierarchy. |
| [minimalist-ui](../skills/minimalist-ui/SKILL.md) | 设计极简文档与产品界面。 | Design minimalist product interfaces and documents. |
| [stitch-design-taste](../skills/stitch-design-taste/SKILL.md) | 为 Stitch 整理视觉设计说明。 | Prepare visual design instructions for Stitch. |
