# Maintenance and releases

[简体中文](MAINTAINING.md) · English

## v1.1.3 · 2026-12-13

- Checked primitive dimensions, selectors, workplane origins and shell openings with CadQuery 2.8. Three modeling methods produce a 3 mm through-hole. The [sleeve STEP](examples/sleeve.step) imports as one solid with a volume of 2,760 mm³.
- The OrcaSlicer helper checks preset types and inheritance cycles and resolves every material before writing. Synthetic JSON fixtures exercise the file handling.
- Report checks now handle UTF-8 BOM files, Chinese reference titles, repeated URLs and common percentage symbols.
- CapCut scripts keep overlays within the clip and handle quotes in paths and titles. A 1.5-second test draft exercises overlay timing, animation validation and source preservation.
- Export previews and full-size GIFs from the same frames. Optimization preserves pauses and validation adds the individual frame delays. [Gauge GIF](examples/load-cell.gif) · [v1.1.3 ZIP](https://raw.githubusercontent.com/ZeyuYan66/codex-config-lens/main/eng-media-skillkit/downloads/eng-media-skillkit-v1.1.3.zip)

## v1.1.2 · 2026-12-12

- Plotting templates now create output folders, accept `Path` objects, and export both PDF and 300 DPI PNG files. [Calibration plot](examples/calibration.png)
- The draw.io validator identifies the page containing an incomplete connector or missing graph root. Combining `--json` and `--score` returns one valid JSON report.
- The EasyEDA validator handles literal `||` in silkscreen text, record endings, and conflicting object types. The three traces of a 3.3 V divider exercise the record format. Check connectivity and clearances separately in your EDA software.
- Redirected timeline output preserves Chinese filenames on Windows. Updated FFmpeg recipes keep portrait dimensions even and preserve duration when combining clips with different frame rates and audio layouts. [Sample video](examples/calibration.mp4) · [v1.1.2 ZIP](https://raw.githubusercontent.com/ZeyuYan66/codex-config-lens/main/eng-media-skillkit/downloads/eng-media-skillkit-v1.1.2.zip)

## v1.1.1 · 2026-12-03

- Running `update` refreshes only the skills you installed. The installer can recover if writing the transaction plan was interrupted.
- The subtitle tool reports an unclosed quote in a shot list. The Chinese example now opens the bundled sample.
- On macOS and Linux the installer makes the bundled shell scripts executable, including the CapCut fade-in and fade-out helpers, even when the ZIP extractor drops their executable permissions.
- Running the `scientific-writing` command-line tools keeps the skill's status at `current`. If an older version shows `modified` after running these tools, move its `scripts/__pycache__` outside the skill directory for safekeeping. Run `status` again to check for other edits.
- Download and checksum links work from the extracted guides. CI tests the published ZIP directly. [v1.1.1 ZIP](https://raw.githubusercontent.com/ZeyuYan66/codex-config-lens/main/eng-media-skillkit/downloads/eng-media-skillkit-v1.1.1.zip)

## v1.1.0 · 2026-12-01

Refreshed the installation snapshot and pinned revisions for five personal entries and six domain modules. The pack now installs 71 skills, including `drawio-skill` with a bilingual guide, an editable lab workflow, and offline validation. The plugin catalog includes Figma Weave workflows. [v1.1.0 ZIP](https://raw.githubusercontent.com/ZeyuYan66/codex-config-lens/main/eng-media-skillkit/downloads/eng-media-skillkit-v1.1.0.zip)

The installer now retries brief Windows rename failures. It reports an error if the destination is occupied or the failure persists, preserving existing content.

## v1.0.1 · 2026-11-24

Added English installation, catalog, source, licensing, and maintenance pages, plus English guides and a subtitle sample for the original workflows. Both languages use the same offline package. [v1.0.1 ZIP](https://raw.githubusercontent.com/ZeyuYan66/codex-config-lens/main/eng-media-skillkit/downloads/eng-media-skillkit-v1.0.1.zip)

## v1.0.0 · 2026-11-24

Initial release. Inventoried 98 personal skill entries along with system skills, plugins, and reference collections. Added offline installation and a shot-list tool for generating SRT subtitles. [v1.0.0 ZIP](https://raw.githubusercontent.com/ZeyuYan66/codex-config-lens/main/eng-media-skillkit/downloads/eng-media-skillkit-v1.0.0.zip)

## Update a skill

1. Find the currently pinned revision and license. Review changes to the entry point, scripts, and resources. Keep relative paths, license files, notices, and descriptions of local adaptations.
2. Update `catalog/bundled.json` or `catalog/additional.json` along with the English descriptions in `catalog/english.json`. If the installation snapshot has changed, update `catalog/inventory.json` and `catalog/sources.json` as well.
3. Regenerate the catalog and source pages, run the installer tests, and build the release ZIP. Run the relevant task example after making changes that affect an external application or runtime.
4. Update both README download links and this version history. Commit the reviewed files, the new versioned ZIP, and its checksum. Keep previous archives available at their original paths.

```sh
python tools/render_catalog.py
python tools/render_sources.py
python tools/render_english.py
python -m unittest discover -s tests -v
python tools/build_release.py 1.1.3 --output downloads
python tools/verify_release.py downloads/eng-media-skillkit-v1.1.3.zip --skills 71
```

To verify a download, run `Get-FileHash eng-media-skillkit-v1.1.3.zip -Algorithm SHA256` on Windows or `shasum -a 256 eng-media-skillkit-v1.1.3.zip` on macOS or Linux. Compare the result with the published [SHA-256 checksums](https://raw.githubusercontent.com/ZeyuYan66/codex-config-lens/main/eng-media-skillkit/downloads/SHA256SUMS.txt).

## Resolve installation conflicts

- `unmanaged` means the destination already has a skill with the same name. Use `--skill` to select other entries or `--dest` to choose a separate location.
- `modified` means an installed skill has local edits. Back up the changes before merging the new version.
- `update available` means the pack contains a newer version. Run `update` with the same destination to upgrade managed, unmodified copies.
- If an operation was interrupted, rerun install, update, or uninstall with the same destination. If the error persists, keep the destination and transaction files for troubleshooting.

For install, update, and uninstall, exit code `0` indicates success, `1` indicates a conflict or error, and `2` indicates invalid arguments. When reporting an issue, include the pack, Codex, OS, and relevant runtime versions plus a copy of the error with account details and personal paths removed.
