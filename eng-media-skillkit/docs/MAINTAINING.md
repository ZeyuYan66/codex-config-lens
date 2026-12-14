# 维护与版本

简体中文 · [English](MAINTAINING.en.md)

## v1.2.0 · 2026-12-14

- 现在通过独立公开仓库 [eng-media-skillkit](https://github.com/ZeyuYan66/eng-media-skillkit) 发布。旧仓库中的文件和历史下载继续保留。[v1.2.0 ZIP](https://raw.githubusercontent.com/ZeyuYan66/eng-media-skillkit/main/downloads/eng-media-skillkit-v1.2.0.zip)
- [双语清单](SKILLS.md)按用途列出 81 个可安装技能。运行 `python install.py list --search 字幕` 可以离线搜索名称、类别和中英文说明。
- 新增 10 个技能，覆盖实验设计、功效分析、统计检查、不确定度与单位、pandas、SQL、需求提取、软件工程、网页性能和 Markdown 排版。[工程示例](DATA-EXAMPLES.md)列出可复现的命令与选装依赖。
- 安装器在重定向输出时保留中文路径。拼错技能名不会创建安装目录。更新目标为空时会提示检查路径。源目录中的缓存与本地依赖不再触发多余更新，已安装目录中的用户文件仍受保护。
- 用中英文镜头表各生成一份 7.5 秒时间线，字幕写到项目目录，安装状态仍为 `current`。旧版示例生成的 `demo.srt` 若在已安装技能目录内，请先把它保存到项目目录，再检查状态。
- 用两页传感器标定流程图验证了空白 ID、无穷大坐标和中文报错。校验器会指出出错页，并把诊断以 UTF-8 写入日志。

## v1.1.3 · 2026-12-13

- 在 CadQuery 2.8 中复测直径、选面、工作平面和开口方向。三种建模方法都能得到直径 3 mm 的通孔。[套筒 STEP](examples/sleeve.step) 回读为一个实体，体积 2,760 mm³。
- OrcaSlicer 预设导出会检查类型与继承循环，所有材料解析完成后再写入。测试使用模拟 JSON 文件，只检查文件处理。
- 实验报告工具能读取带 UTF-8 BOM 的 JSON、CSV 和 Markdown，修正中文题名、重复网址及百分数校验。
- 剪映脚本按片长限制标题时长，支持路径和文案中的引号。用 1.5 秒测试草稿检查了文字范围、动画时长和原稿保护。
- GIF 预览和常规版能从同一组帧分别导出。合并重复帧后保留原有停顿，校验器按每帧延迟计算总时长。[表盘 GIF](examples/load-cell.gif) · [v1.1.3 ZIP](https://raw.githubusercontent.com/ZeyuYan66/codex-config-lens/main/eng-media-skillkit/downloads/eng-media-skillkit-v1.1.3.zip)

## v1.1.2 · 2026-12-12

- 实验绘图示例会创建所需目录，接受 `Path` 路径，并同时导出 PDF 和 300 DPI PNG。[标定示例](examples/calibration.png)
- draw.io 校验器能定位多页流程图中的断线和缺失图根节点。`--json --score` 现在输出一份可解析的 JSON。
- EasyEDA 图元校验能区分丝印中的 `||` 与记录分界，识别规范行尾和类型冲突。用 3.3 V 分压电路的三段走线做了格式测试。连通性和间距请在 EDA 软件中核验。
- 修复 Windows 重定向剪辑清单时中文文件名引起的报错。修正 FFmpeg 竖屏导出奇数宽度、不同帧率与音轨混剪后片长缩短的问题。[示例短片](examples/calibration.mp4) · [v1.1.2 ZIP](https://raw.githubusercontent.com/ZeyuYan66/codex-config-lens/main/eng-media-skillkit/downloads/eng-media-skillkit-v1.1.2.zip)

## v1.1.1 · 2026-12-03

- 只升级已安装的技能。安装器写入事务记录时若被中断，下次运行可以安全重试。
- 字幕工具现在会报告镜头表中未闭合的引号。中文示例命令可以直接读取随包素材。
- 在 macOS 和 Linux 上，即使解压工具没保留执行权限，安装后也能调用剪映技能的淡入、淡出等 Shell 脚本。
- 运行 `scientific-writing` 的命令行工具后，安装状态仍为 `current`。如果旧版曾因此显示 `modified`，先把该技能的 `scripts/__pycache__` 移到技能目录外保存，再运行 `status` 检查是否还有自己的改动。
- 解压后的双语指南提供可用的下载和校验链接。持续集成直接测试发布 ZIP。[v1.1.1 ZIP](https://raw.githubusercontent.com/ZeyuYan66/codex-config-lens/main/eng-media-skillkit/downloads/eng-media-skillkit-v1.1.1.zip)

## v1.1.0 · 2026-12-01

更新技能盘点和固定上游版本。新增 `drawio-skill`，附双语用法、可编辑实验流程图和离线结构校验，安装包现含 71 个技能。来源索引同步了 5 个个人入口和 6 个领域模块的新版本，插件目录新增 Figma Weave 工作流。[v1.1.0 ZIP](https://raw.githubusercontent.com/ZeyuYan66/codex-config-lens/main/eng-media-skillkit/downloads/eng-media-skillkit-v1.1.0.zip)

Windows 暂时拒绝重命名时，安装器会短暂重试。若目标已存在或错误持续出现，安装器仍报告错误并保护原有内容。

## v1.0.1 · 2026-11-24

补齐英文安装指南、完整目录、来源、授权与维护说明。两个原创工作流增加英文指引和字幕示例，中英文共用一个安装包。[v1.0.1 ZIP](https://raw.githubusercontent.com/ZeyuYan66/codex-config-lens/main/eng-media-skillkit/downloads/eng-media-skillkit-v1.0.1.zip)

## v1.0.0 · 2026-11-24

首次发布。整理 98 个个人技能入口及其插件和参考库目录，提供离线安装、检查、更新与卸载。新增中文工程演示入口和可复用的镜头时间线与 SRT 生成脚本。[v1.0.0 ZIP](https://raw.githubusercontent.com/ZeyuYan66/codex-config-lens/main/eng-media-skillkit/downloads/eng-media-skillkit-v1.0.0.zip)

## 更新一个技能

1. 找到当前固定提交以及相应许可证。比较新版的技能入口、脚本和资源，检查文件来源、运行依赖和作者声明。保留相对路径、许可证、NOTICE 和更新说明。
2. 更新 `catalog/bundled.json` 或 `catalog/additional.json` 及 `catalog/english.json` 中的英文说明。更新本机盘点时也修改 `catalog/inventory.json` 和 `catalog/sources.json`，然后重新生成中英文目录。
3. 跑安装测试和发布校验。涉及专业软件时，根据本次改动运行对应示例或项目测试。安装通过只能验证分发与装卸。
4. 更新 `tools/skill_index.py` 中的任务分组、中英文 README、版本记录和工作流中的版本号。核对公开文件、ZIP 及 SHA-256。跨平台验证通过后，在独立仓库为同一提交发布带版本标签的 GitHub Release，附上 ZIP 和校验清单，保留历史下载地址。

```sh
python tools/render_catalog.py
python tools/render_sources.py
python tools/render_english.py
python tools/skill_index.py
python -m unittest discover -s tests -v
python tools/build_release.py 1.2.0 --output downloads
python tools/verify_release.py downloads/eng-media-skillkit-v1.2.0.zip --skills 81
```

发布 ZIP 包含安装技能所需的源码、资源、脚本和许可证。在 Windows 运行 `Get-FileHash eng-media-skillkit-v1.2.0.zip -Algorithm SHA256`，在 macOS 或 Linux 运行 `shasum -a 256 eng-media-skillkit-v1.2.0.zip`，将输出与[官方校验值](https://raw.githubusercontent.com/ZeyuYan66/eng-media-skillkit/main/downloads/SHA256SUMS.txt)中该版本所在行对照。

## 处理安装冲突

- `unmanaged` 表示目标目录已有同名技能。可以用 `--skill` 选择其他条目，或用 `--dest` 选一个适合当前项目的新目录。
- `modified` 表示安装后的文件有本地改动。把自己修改的部分备份到工作区后，再决定如何合并新版。
- `update available` 表示本包提供了新版。用同一目标目录运行 `update` 即可更新由本包管理的未改动副本。
- 安装程序报告存在中断事务时，使用相同目标目录重跑安装、更新或卸载。若仍出现错误，保留原目录和事务数据，附命令、发行版本和报错反馈。

安装、更新、卸载退出码 `0` 表示成功，`1` 表示至少一项冲突或失败，`2` 表示参数错误。反馈具体技能时附上操作系统、Codex 版本和相关工具版本，并去除个人路径和账户信息。
