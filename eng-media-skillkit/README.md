# 工科生与轻量剪辑 · Codex 一站式技能包

简体中文 · [English](README.en.md) · [81 个可安装技能](docs/SKILLS.md) · [GitHub 独立仓库](https://github.com/ZeyuYan66/eng-media-skillkit)

从尺寸表生成 STEP 模型，把实验 CSV 画成报告图，或把镜头表转成剪映能导入的字幕。用一条命令离线安装全部 **81 个技能**，也可以按需选装。建模、切片和视频导出所需的软件需另装。

## 下载与安装

1. 下载 **[eng-media-skillkit-v1.2.0.zip](https://raw.githubusercontent.com/ZeyuYan66/eng-media-skillkit/main/downloads/eng-media-skillkit-v1.2.0.zip)**，解压后在含有 `install.py` 的 `eng-media-skillkit` 目录打开终端。
2. 使用 Python 3.10 或更新版本运行 `python install.py`。Windows 也可用 `py install.py`，macOS 和 Linux 也可用 `python3 install.py`。
3. 在 Codex 新会话中输入 `$engineering-media-studio` 或 `$lab-demo-edit`。如果技能菜单还没刷新，重启 Codex。

默认安装到用户目录下的 `.agents/skills`。如果设置了 `CODEX_HOME`，则使用该变量指向的目录下的 `skills`。已有安装位于 `~/.codex/skills` 时，可以通过 `--dest "~/.codex/skills"` 指定原目录。团队可以在项目根目录设置 `--dest .agents/skills` 并使用安装脚本的绝对路径。

### 查找、选装与更新

在[双语清单](docs/SKILLS.md)点技能名可以查看用法。解压后也能按技能名称、类别或用途离线搜索，搜索不会安装或删除技能。

| 想做什么 | 在解压目录运行 |
| --- | --- |
| 找到字幕或建模工具 | `python install.py list --search 字幕` 或 `python install.py list --search CAD` |
| 列出全部可安装名称 | `python install.py list` |
| 只安装实验绘图和剪辑 | `python install.py install --skill academic-plotting --skill lab-demo-edit` |
| 查看实际安装目录和状态 | `python install.py status` |
| 用新包更新已有技能 | `python install.py update` |
| 只卸载实验剪辑 | `python install.py uninstall --skill lab-demo-edit` |

升级时在新版解压目录里运行更新命令，沿用原来的 `--dest`。如果提示找不到已安装技能，先用 `status` 核对路径。更新只处理以前选装的技能。安装器保留同名的其他技能和本地修改。`uninstall` 不加 `--skill` 时移除本包安装且未改动的所有技能。

**从 v1.1.3 升级**时，想补齐新增的 10 个技能，可先运行 `python install.py update`，再运行 `python install.py install`。只需要单位换算时，第二步可用 `python install.py install --skill uncertainty-and-units`。

## 从任务开始

| 任务 | 在 Codex 中可以这样说 | 常用技能和工具 |
| --- | --- | --- |
| 建模和 3D 打印 | 「用 `$engineering-media-studio` 按这份尺寸表建外壳，导出 STEP 和 STL，并核对孔位。」 | `cadquery-llm`、`cad`、`engineering-drawing`、`print3d`。建模需 CadQuery 或 build123d，切片需适合打印机的切片器和配置。 |
| PCB、固件和机器人 | 「按这份 I/O 表核对传感器接线、采样频率和串口输出。」 | `embedded-systems`、`pcb`、`easyeda-format-skill`、`ros2`、`tf2-transforms`。实际验板需要相应软件和硬件。 |
| 可编辑实验流程图 | 「用 `$drawio-skill` 画出传感器安装、采样和数据核对流程，交付可编辑的 draw.io 文件。」 | `drawio-skill`。附 [可编辑示例](skills/drawio-skill/assets/lab-workflow.drawio)，可用 Python 离线做结构校验。 |
| 实验设计和测量 | 「比较 3 档层高和 2 档打印速度，随机安排 6 组试验。分清独立样件与同一样件的重复读数。」 | `experimental-design`、`statistical-power`、`uncertainty-and-units`、`pandas-pro`、`statistical-analysis`。[试验和单位换算示例](docs/DATA-EXAMPLES.md) |
| 实验图表与答辩报告 | 「用 `$academic-plotting` 把实测 CSV 画成论文图，给出单位、样本数和复现脚本。」 | `academic-plotting`、`literature-review`、`scientific-critical-thinking`、`presenting-conference-talks`。 |
| 演示短视频 | 「用 `$lab-demo-edit` 选出从操作到稳定读数的镜头，生成剪映可导入的 SRT。」 | `lab-demo-edit`、`ffmpeg`、`video-edit`、`capcut-edit`。本地导出需 FFmpeg 或视频编辑器，编辑剪映草稿需兼容版本和另装的 CLI。 |

**传感器标定示例**用 11 组模拟数据展示从实验记录到答辩短片的过程。载荷从 0 增至 20 N，拟合斜率为 0.500 mV/N。短片为无声演示，在 2.50–3.75 秒留空字幕，方便观察读数。[数据 CSV](docs/examples/calibration.csv) · [标定图](docs/examples/calibration.png) · [7.5 秒成片](docs/examples/calibration.mp4) · [字幕 SRT](docs/examples/calibration.srt)

**可复核的示例文件**包括 30 × 20 × 15 mm 的双端开口套筒和 2.4 秒的模拟载荷动图。用 CAD 软件打开套筒时，检查是否为一个实体、壁厚是否为 2 mm。[建模方法](skills/cadquery-llm/patterns/common-patterns.md#rectangular-sleeve-for-step-export) · [STEP](docs/examples/sleeve.step) · [STL](docs/examples/sleeve.stl) · [载荷表盘 GIF](docs/examples/load-cell.gif)

在解压目录运行以下命令，把三段镜头转换为字幕。示例时长 7.5 秒，其中保留 1.25 秒无字幕画面。

```sh
python skills/lab-demo-edit/scripts/timeline.py skills/lab-demo-edit/assets/shots.csv --srt demo.srt
```

## 清单、授权与维护

截至 2026-12-14，技能目录记录了 112 个个人入口、7 个系统入口、107 个会话已列出的插件技能、53 个其他插件缓存条目和 22 个参考集合。下载包提供 81 个可安装技能。系统或插件功能通过相应宿主获取，MATLAB、Simulink 等工具依各自许可证安装。

- 查看盘点时的本机技能和插件状态，部分条目由宿主提供。[环境盘点目录](docs/CATALOG.md)
- 查找本机条目对应的上游固定版本或宿主。[来源索引](docs/SOURCES.md)
- 查看随包技能的许可证、固定版本与工具依赖。[第三方技能](THIRD_PARTY.md) · [补充来源](docs/ADDITIONAL-SOURCES.md)
- 校验下载、更新技能、重建 ZIP 并运行测试。[维护与版本](docs/MAINTAINING.md) · [SHA-256](https://raw.githubusercontent.com/ZeyuYan66/eng-media-skillkit/main/downloads/SHA256SUMS.txt)

原创脚本、工作流和包文档采用 MIT 许可。各上游技能的许可证附在相应技能目录中。第三方技能正文保留上游语言。[原创许可](LICENSE)
