# Codex Skills for Engineering Students and Light Video Editing

[简体中文](README.md) · English

An offline skill pack for engineering coursework, hardware prototypes, lab reports, and short demo videos. Turn a dimension sheet into a model, lab readings into a figure, or a shot list into a subtitle file.

## Download and install

1. Download [eng-media-skillkit-v1.1.3.zip](https://raw.githubusercontent.com/ZeyuYan66/codex-config-lens/main/eng-media-skillkit/downloads/eng-media-skillkit-v1.1.3.zip), extract it, and open a terminal in the `eng-media-skillkit` folder.
2. Run `python install.py` with Python 3.10 or newer. Use `py install.py` on Windows or `python3 install.py` on macOS and Linux if that is how Python is installed.
3. In a new Codex chat, type `$engineering-media-studio` or `$lab-demo-edit`. Restart Codex if the skills menu has yet to refresh.

The default destination is `~/.agents/skills`. If you set `CODEX_HOME`, the installer uses its `skills` directory. Pass `--dest "~/.codex/skills"` if your Codex installation uses that location. To install into a single project, run the installer using its absolute path from the project root with `--dest .agents/skills`.

```sh
python install.py list
python install.py status
python install.py --skill engineering-media-studio --skill lab-demo-edit
python install.py update
python install.py uninstall
```

After extracting a new version, run `python install.py update` from its folder using the same destination as before. If you installed one skill, only that skill updates. To add another, run `python install.py install --skill NAME`. The installer preserves existing skills with matching names and locally edited files. Uninstall removes unmodified copies installed by this pack.

## Try a workflow

| Task | Prompt to try in Codex | Skills and tools |
| --- | --- | --- |
| CAD and 3D printing | “Use `$engineering-media-studio` to model an enclosure from this dimension sheet, export STEP and STL, and check the mounting holes.” | `cadquery-llm`, `cad`, `engineering-drawing`, `print3d`. Use CadQuery or build123d for modeling and a slicer profile for your printer. |
| PCB, firmware, and robotics | “Use this I/O table to check the sensor wiring, sampling rate, and serial output.” | `embedded-systems`, `pcb`, `easyeda-format-skill`, `ros2`, `tf2-transforms`. Board verification needs the relevant software and hardware. |
| Editable lab diagrams | “Use `$drawio-skill` to diagram the sensor setup, sampling, and data checks as an editable draw.io file.” | `drawio-skill` includes an [editable example](skills/drawio-skill/assets/lab-workflow.drawio) and an offline Python validator. |
| Lab figures and presentations | “Use `$academic-plotting` to turn this CSV into a report figure with units, sample counts, and a script I can rerun.” | `academic-plotting`, `literature-review`, `scientific-critical-thinking`, `presenting-conference-talks`. |
| Short demo videos | “Use `$lab-demo-edit` to pick the shots from setup through the final reading and create an SRT I can import into CapCut.” | `lab-demo-edit`, `ffmpeg`, `video-edit`, `capcut-edit`. Export with FFmpeg or a video editor. Draft editing requires a compatible editor version and the CapCut CLI. |

**Sensor calibration example.** Eleven simulated readings between 0 and 20 N give a fitted slope of 0.500 mV/N. The silent demo leaves the screen free of captions from 2.50 to 3.75 seconds so viewers can follow the readings. [CSV data](docs/examples/calibration.csv) · [Plot](docs/examples/calibration.png) · [7.5-second video](docs/examples/calibration.mp4) · [Chinese SRT](docs/examples/calibration.srt)

**Geometry and animation examples.** Inspect a 30 × 20 × 15 mm sleeve with two open ends, then check the timing of a 2.4-second simulated load gauge. The sleeve should import as one solid with 2 mm walls. [Modeling recipe](skills/cadquery-llm/patterns/common-patterns.md#rectangular-sleeve-for-step-export) · [STEP](docs/examples/sleeve.step) · [STL](docs/examples/sleeve.stl) · [Gauge GIF](docs/examples/load-cell.gif)

For a separate English subtitle example, run this command from the extracted folder. The three sample shots total 7.5 seconds, with a 1.25-second gap between the two subtitles.

```sh
python skills/lab-demo-edit/scripts/timeline.py skills/lab-demo-edit/assets/shots.en.csv --srt demo.srt
```

## Catalog, licenses, and maintenance

The download installs **71 skills**. The December 1, 2026 snapshot covers 98 personal skill entries, six system entries, 101 skills listed by plugins in the session, 53 other cached plugin entries, and 21 reference collections. System skills and plugin features come through their respective hosts. MATLAB, Simulink, and similar tools use their own licenses.

- Find a skill by purpose and see how it was available at the time of the snapshot. [Complete catalog](docs/CATALOG.en.md)
- Find pinned upstream revisions and requirements for tools such as MATLAB and Simulink. [Source index](docs/SOURCES.en.md)
- Check licenses, origins, and runtime requirements for the bundled skills. [Third-party skills](THIRD_PARTY.en.md)
- Verify a download, update a skill, or rebuild the ZIP. [Maintenance and releases](docs/MAINTAINING.en.md) · [SHA-256 checksums](https://raw.githubusercontent.com/ZeyuYan66/codex-config-lens/main/eng-media-skillkit/downloads/SHA256SUMS.txt)

The original scripts, workflows, and package documentation use the MIT license. Third-party skills retain their upstream language and include their own licenses. [Original license](LICENSE)
