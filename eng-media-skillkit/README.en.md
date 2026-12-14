# Codex Skills for Engineering Students and Light Video Editing

[简体中文](README.md) · English · [81 installable skills](docs/SKILLS.md) · [GitHub repository](https://github.com/ZeyuYan66/eng-media-skillkit)

Turn a dimension sheet into a STEP model, lab readings into a figure, or a shot list into CapCut subtitles. Install all **81 skills** offline with one command or pick the ones you need. Modeling, slicing and video export require separate software.

## Download and install

1. Download **[eng-media-skillkit-v1.2.0.zip](https://raw.githubusercontent.com/ZeyuYan66/eng-media-skillkit/main/downloads/eng-media-skillkit-v1.2.0.zip)**, extract it, and open a terminal in the `eng-media-skillkit` folder containing `install.py`.
2. Run `python install.py` with Python 3.10 or newer. Use `py install.py` on Windows or `python3 install.py` on macOS and Linux if that is how Python is installed.
3. In a new Codex chat, type `$engineering-media-studio` or `$lab-demo-edit`. Restart Codex if the skills menu has yet to refresh.

The default destination is `~/.agents/skills`. If you set `CODEX_HOME`, the installer uses its `skills` directory. Pass `--dest "~/.codex/skills"` if your Codex installation uses that location. To install into a single project, run the installer using its absolute path from the project root with `--dest .agents/skills`.

### Find, select and update skills

Choose a name in the [bilingual index](docs/SKILLS.md) to read its guide. Search works offline by name, category or task in Chinese and English. Searching leaves the installation untouched.

| Task | Run in the extracted folder |
| --- | --- |
| Find captioning or modeling tools | `python install.py list --search captions` or `python install.py list --search CAD` |
| List all available names | `python install.py list` |
| Install just plotting and lab video editing | `python install.py install --skill academic-plotting --skill lab-demo-edit` |
| Check the installation path and status | `python install.py status` |
| Update previously installed skills | `python install.py update` |
| Remove just the lab editing skill | `python install.py uninstall --skill lab-demo-edit` |

Run updates from the newly extracted folder using the same `--dest` as before. If the installer finds no managed skills, check the path with `status`. Updates preserve your selection, unrelated skills and locally edited files. Running `uninstall` without `--skill` removes all unmodified skills installed by this pack.

**Upgrading from v1.1.3** and want all ten additions? Run `python install.py update` followed by `python install.py install`. To add just the unit conversion tools, use `python install.py install --skill uncertainty-and-units` for the second command.

## Try a workflow

| Task | Prompt to try in Codex | Skills and tools |
| --- | --- | --- |
| CAD and 3D printing | “Use `$engineering-media-studio` to model an enclosure from this dimension sheet, export STEP and STL, and check the mounting holes.” | `cadquery-llm`, `cad`, `engineering-drawing`, `print3d`. Use CadQuery or build123d for modeling and a slicer profile for your printer. |
| PCB, firmware, and robotics | “Use this I/O table to check the sensor wiring, sampling rate, and serial output.” | `embedded-systems`, `pcb`, `easyeda-format-skill`, `ros2`, `tf2-transforms`. Board verification needs the relevant software and hardware. |
| Editable lab diagrams | “Use `$drawio-skill` to diagram the sensor setup, sampling, and data checks as an editable draw.io file.” | `drawio-skill` includes an [editable example](skills/drawio-skill/assets/lab-workflow.drawio) and an offline Python validator. |
| Experiments and measurement | “Randomize a six-run test of three layer heights and two print speeds. Distinguish separate specimens from repeated readings of one specimen.” | `experimental-design`, `statistical-power`, `uncertainty-and-units`, `pandas-pro`, `statistical-analysis`. [Experiment and unit conversion examples](docs/DATA-EXAMPLES.md) |
| Lab figures and presentations | “Use `$academic-plotting` to turn this CSV into a report figure with units, sample counts, and a script I can rerun.” | `academic-plotting`, `literature-review`, `scientific-critical-thinking`, `presenting-conference-talks`. |
| Short demo videos | “Use `$lab-demo-edit` to pick the shots from setup through the final reading and create an SRT I can import into CapCut.” | `lab-demo-edit`, `ffmpeg`, `video-edit`, `capcut-edit`. Export with FFmpeg or a video editor. Draft editing requires a compatible editor version and the CapCut CLI. |

**Sensor calibration example.** Eleven simulated readings between 0 and 20 N give a fitted slope of 0.500 mV/N. The silent demo leaves the screen free of captions from 2.50 to 3.75 seconds so viewers can follow the readings. [CSV data](docs/examples/calibration.csv) · [Plot](docs/examples/calibration.png) · [7.5-second video](docs/examples/calibration.mp4) · [Chinese SRT](docs/examples/calibration.srt)

**Geometry and animation examples.** Inspect a 30 × 20 × 15 mm sleeve with two open ends, then check the timing of a 2.4-second simulated load gauge. The sleeve should import as one solid with 2 mm walls. [Modeling recipe](skills/cadquery-llm/patterns/common-patterns.md#rectangular-sleeve-for-step-export) · [STEP](docs/examples/sleeve.step) · [STL](docs/examples/sleeve.stl) · [Gauge GIF](docs/examples/load-cell.gif)

For a separate English subtitle example, run this command from the extracted folder. The three sample shots total 7.5 seconds, with a 1.25-second gap between the two subtitles.

```sh
python skills/lab-demo-edit/scripts/timeline.py skills/lab-demo-edit/assets/shots.en.csv --srt demo.srt
```

## Catalog, licenses, and maintenance

The download installs **81 skills**. The December 14, 2026 snapshot covers 112 personal skill entries, seven system entries, 107 skills listed by plugins in the session, 53 other cached plugin entries, and 22 reference collections. System skills and plugin features come through their respective hosts. MATLAB, Simulink, and similar tools use their own licenses.

- Check the original installation and host-provided plugins. [Environment inventory](docs/CATALOG.en.md)
- Find pinned upstream revisions and requirements for tools such as MATLAB and Simulink. [Source index](docs/SOURCES.en.md)
- Check licenses, origins, and runtime requirements for the bundled skills. [Third-party skills](THIRD_PARTY.en.md)
- Verify a download, update a skill, or rebuild the ZIP. [Maintenance and releases](docs/MAINTAINING.en.md) · [SHA-256 checksums](https://raw.githubusercontent.com/ZeyuYan66/eng-media-skillkit/main/downloads/SHA256SUMS.txt)

The original scripts, workflows, and package documentation use the MIT license. Third-party skills retain their upstream language and include their own licenses. [Original license](LICENSE)
