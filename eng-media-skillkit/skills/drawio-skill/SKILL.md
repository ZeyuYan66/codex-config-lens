---
name: drawio-skill
description: Create or validate editable draw.io diagrams for engineering reports and lab demos. 生成或检查可编辑的 draw.io 实验流程图与系统框图。
license: MIT
---

# Editable engineering diagrams · 可编辑工程图

## English

Start from [the editable example](assets/lab-workflow.drawio) when creating a simple block diagram or lab workflow. Name each block for its actual operation and label connections when the signal, data, or condition would otherwise be unclear. Keep source and target IDs stable when changing labels or geometry. If an existing diagram uses compressed pages, save an uncompressed copy from the editor for validation.

Run `python scripts/validate.py diagram.drawio --strict` from this skill's directory. Review any structural or layout warnings, then open the file in draw.io or diagrams.net to inspect readability and routing. Provide the editable `.drawio` source with any requested PNG, SVG, or PDF export.

## 简体中文

简单的系统框图或实验流程图可以从[可编辑示例](assets/lab-workflow.drawio)改起。用操作或模块的实际名称标注方块，在线上补充有歧义的信号、数据或判断条件。调整文字和位置时保留连接的源 ID 和目标 ID。已有图使用压缩页面时，先在编辑器保存一份未压缩副本做校验。

在该技能目录运行 `python scripts/validate.py diagram.drawio --strict`。检查结构和布局提示，再用 draw.io 或 diagrams.net 查看可读性与走线。交付可编辑的 `.drawio` 文件，并按需导出 PNG、SVG 或 PDF。

## Attribution · 来源

This pack includes the upstream Python validator and MIT license from [Agents365-ai/drawio-skill at 8cc0921c](https://github.com/Agents365-ai/drawio-skill/tree/8cc0921caf00a9412b33cce6840c19dafae059bd/skills/drawio-skill). This bilingual guide and example are specific to the skill kit.
