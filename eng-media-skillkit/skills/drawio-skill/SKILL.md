---
name: drawio-skill
description: Create or validate editable draw.io diagrams for engineering reports and lab demos. 生成或检查可编辑的 draw.io 实验流程图与系统框图。
license: MIT
---

# Editable engineering diagrams · 可编辑工程图

## English

Start from [the editable example](assets/lab-workflow.drawio) when creating a simple block diagram or lab workflow. Name each block for its actual operation and label connections when the signal, data, or condition would otherwise be unclear. Keep source and target IDs stable when changing labels or geometry. If an existing diagram uses compressed pages, save an uncompressed copy from the editor for validation.

Keep the diagram in your project. Replace `<project-dir>` with its absolute directory and run `python scripts/validate.py "<project-dir>/diagram.drawio" --strict` from this skill's directory. Give each cell a unique, nonblank ID and use finite coordinates. Review structural and layout warnings, then open the file in draw.io or diagrams.net to check readability and routing. Provide the editable `.drawio` source with any requested PNG, SVG, or PDF export.

Add `--json --score` for a machine-readable report with a layout score. Multi-page findings include the page number and name. For a free-ended line, set a `sourcePoint` or `targetPoint` in the edge geometry at the unconnected end.

## 简体中文

简单的系统框图或实验流程图可以从[可编辑示例](assets/lab-workflow.drawio)改起。用操作或模块的实际名称标注方块，在线上补充有歧义的信号、数据或判断条件。调整文字和位置时保留连接的源 ID 和目标 ID。已有图使用压缩页面时，先在编辑器保存一份未压缩副本做校验。

把图存入项目，将 `<project-dir>` 换成项目目录的绝对路径，在技能目录运行 `python scripts/validate.py "<project-dir>/diagram.drawio" --strict`。每个图元都要有唯一、非空的 ID，坐标必须是有限数。查看结构和布局提示，再用 draw.io 或 diagrams.net 检查可读性与走线。交付可编辑的 `.drawio` 文件，并按需导出 PNG、SVG 或 PDF。

加上 `--json --score` 可输出包含布局评分的 JSON 报告。多页图的每条问题都列出页码和页名。若连线一端需要停在空白处，在连线的几何信息中给该端设置 `sourcePoint` 或 `targetPoint`。

## Attribution · 来源

The Python validator is adapted from [Agents365-ai/drawio-skill at 8cc0921c](https://github.com/Agents365-ai/drawio-skill/tree/8cc0921caf00a9412b33cce6840c19dafae059bd/skills/drawio-skill) under the included MIT license. The kit adds page and endpoint checks, page identification, JSON scoring, this bilingual guide, and an editable example.
