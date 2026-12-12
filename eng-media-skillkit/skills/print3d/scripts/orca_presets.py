#!/usr/bin/env python3
"""Make complete OrcaSlicer presets for its command line.

OrcaSlicer stores a preset as its differences from a parent (`inherits`), and
its command line neither fills the parent's settings in nor reads compatibility
conditions: it slices with defaults, or refuses the process as incompatible.
This writes each chosen preset complete, with the process and filaments naming
the printer as compatible, ready for `--load-settings` and `--load-filaments`.
It reads and writes JSON files and nothing else.

    python orca_presets.py --list machine --match "MK4S 0.4"
    python orca_presets.py --printer "Prusa MK4S 0.4 nozzle" \\
        --process "0.20mm SPEED @MK4S 0.4" --filament "Prusa Generic PLA @MK4S" --out presets
"""

from __future__ import annotations

import argparse
import json
import os
from pathlib import Path
import shutil
import sys

KINDS = ("machine", "process", "filament")


def profile_roots(extra: list[str]) -> list[Path]:
    """Where presets live, most specific first: given folders, the user's own, Orca's copies, the app's."""
    home = Path.home()
    data_dirs = [home / "Library" / "Application Support" / "OrcaSlicer",
                 Path(os.environ.get("XDG_CONFIG_HOME") or home / ".config") / "OrcaSlicer"]
    if os.environ.get("APPDATA"):
        data_dirs.append(Path(os.environ["APPDATA"]) / "OrcaSlicer")
    # The Flathub build keeps its config under the sandbox's own XDG_CONFIG_HOME
    # (current app id, then the id it had before OrcaSlicer 2.3.2).
    for app_id in ("com.orcaslicer.OrcaSlicer", "io.github.softfever.OrcaSlicer"):
        data_dirs.append(home / ".var" / "app" / app_id / "config" / "OrcaSlicer")
    roots = [Path(folder) for folder in extra]
    roots += [data / "user" for data in data_dirs] + [data / "system" for data in data_dirs]
    roots.append(Path("/Applications/OrcaSlicer.app/Contents/Resources/profiles"))
    roots.append(Path(os.environ.get("ProgramFiles") or r"C:\Program Files") / "OrcaSlicer" / "resources" / "profiles")
    return [root for root in roots if root.is_dir()]


def read_preset(path: Path) -> dict:
    # Some vendors' files start with a UTF-8 byte-order mark (Snapmaker's fdm_process_common.json).
    return json.loads(path.read_text(encoding="utf-8-sig"))


def index_presets(roots: list[Path], output: Path | None = None) -> tuple[dict[tuple[str, str], list[Path]], set[tuple[str, str]]]:
    found: dict[tuple[str, str], list[Path]] = {}
    selectable: set[tuple[str, str]] = set()
    for root in roots:
        for path in sorted(root.rglob("*.json")):
            # Generated children can shadow their own parents on a second run.
            if output and path.parent.resolve() == output and (
                path.name in {"printer.json", "process.json"} or path.match("filament-*.json")
            ):
                continue
            try:
                data = read_preset(path)
            except (OSError, ValueError) as error:
                # A file left out may be another preset's parent, which would then come from another vendor.
                print(f"Skipped {path}: {error}", file=sys.stderr)
                continue
            if isinstance(data, dict) and data.get("type") in KINDS and isinstance(data.get("name"), str):
                key = (data["type"], data["name"])
                found.setdefault(key, []).append(path)
                if data.get("instantiation") not in ("false", False):
                    selectable.add(key)
    return found, selectable


def shared_path_depth(a: Path, b: Path) -> int:
    """Compare resolved paths; different Windows drives have no shared parent."""
    try:
        return len(Path(os.path.commonpath([a.resolve(), b.resolve()])).parts)
    except ValueError:
        return 0


def locate(index: dict[tuple[str, str], list[Path]], kind: str, ref: str,
           printer: tuple[str, Path] | None = None) -> Path:
    """The file of a preset given by file or by name. Several vendors can ship a preset of one name
    (`Generic PETG`): with a printer (its name and file), take the one that lists it as compatible,
    else the one nearest its file."""
    path = Path(ref).expanduser()
    if path.is_file():
        return path
    if (kind, ref) not in index:
        sys.exit(f"No {kind} preset named {ref!r}; list them with --list {kind}.")
    candidates = index[(kind, ref)]
    if printer is None or len(candidates) == 1:
        return candidates[0]
    name, printer_path = printer
    return max(candidates, key=lambda candidate: (name in (read_preset(candidate).get("compatible_printers") or []),
                                                  shared_path_depth(candidate, printer_path)))


def complete(index: dict[tuple[str, str], list[Path]], kind: str, ref: str,
             printer: tuple[str, Path] | None = None) -> tuple[dict, str]:
    """The preset merged with every parent, and the selectable system preset it comes from."""
    path = locate(index, kind, ref, printer)
    chain = [read_preset(path)]
    if not isinstance(chain[0], dict) or not isinstance(chain[0].get("name"), str):
        sys.exit(f"Expected a named {kind} preset in {path}.")
    if chain[0].get("type", kind) != kind:
        sys.exit(f"Expected a {kind} preset in {path}, found {chain[0]['type']!r}.")
    visited = {path.resolve()}
    while chain[-1].get("inherits"):
        parent_name = chain[-1]["inherits"]
        if not isinstance(parent_name, str):
            sys.exit(f"Invalid parent name in {path}.")
        parents = index.get((kind, parent_name))
        if not parents:
            sys.exit(f"Can't resolve parent {chain[-1]['inherits']!r} of {kind} preset {chain[0].get('name')!r}.")
        # A parent of the same name can exist under several vendors: take the one nearest the child.
        path = max(parents, key=lambda parent: shared_path_depth(parent, path))
        if path.resolve() in visited:
            sys.exit(f"Circular inheritance in {kind} preset {path}.")
        visited.add(path.resolve())
        chain.append(read_preset(path))
    merged: dict = {}
    for layer in reversed(chain):
        merged.update(layer)
    system = next((layer["name"] for layer in chain
                   if layer.get("from") == "system" and layer.get("instantiation") in ("true", True)), chain[0]["name"])
    return merged, system


def write_presets(out: Path, files: dict[Path, dict]) -> None:
    """Stage a complete set before replacing any file from a previous export."""
    out.mkdir(parents=True, exist_ok=True)
    for target in files:
        if target.is_symlink() or (target.exists() and not target.is_file()):
            sys.exit(f"Expected a regular output file: {target}")
    stage = out / ".orca-presets-staging"
    try:
        stage.mkdir()
    except FileExistsError:
        sys.exit(f"Export in progress or interrupted. Inspect {stage} before retrying.")
    replaced = []
    try:
        for target, preset in files.items():
            (stage / (target.name + ".new")).write_text(json.dumps(preset, indent=1), encoding="utf-8")
        for target in files:
            backup = stage / (target.name + ".previous")
            if target.exists():
                target.replace(backup)
            replaced.append((target, backup))
            (stage / (target.name + ".new")).replace(target)
    except OSError:
        try:
            for target, backup in reversed(replaced):
                if backup.exists():
                    backup.replace(target)
                else:
                    target.unlink(missing_ok=True)
        except OSError as error:
            sys.exit(f"Could not restore all outputs. Inspect {stage}: {error}")
        shutil.rmtree(stage)
        raise
    shutil.rmtree(stage)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("--list", choices=KINDS, help="print the selectable presets of one kind")
    parser.add_argument("--match", default="", help="with --list, only names containing this text")
    parser.add_argument("--printer", help="printer preset name, or a preset JSON file")
    parser.add_argument("--process", help="process preset name, or a preset JSON file")
    parser.add_argument("--filament", action="append", default=[], help="filament preset name or file; once per material")
    parser.add_argument("--profiles", action="append", default=[], help="another folder of OrcaSlicer presets to search")
    parser.add_argument("--out", default="presets", help="folder for the complete presets")
    args = parser.parse_args()

    out = Path(args.out).expanduser().resolve()
    index, selectable = index_presets(profile_roots(args.profiles), None if args.list else out)
    if args.list:
        for kind, name in sorted(selectable):
            if kind == args.list and args.match.lower() in name.lower():
                print(name)
        return 0
    if not (args.printer and args.process and args.filament):
        parser.error("give --printer, --process and at least one --filament, or --list")

    printer_path = locate(index, "machine", args.printer)
    printer, printer_system = complete(index, "machine", str(printer_path))
    printer.update({"from": "User", "inherits": printer_system})
    made_for = (printer_system, printer_path)
    process, process_system = complete(index, "process", args.process, made_for)
    process.update({"from": "User", "inherits": process_system, "compatible_printers": [printer_system]})
    written = {"printer": out / "printer.json", "process": out / "process.json", "filaments": []}
    files = {written["printer"]: printer, written["process"]: process}
    for number, ref in enumerate(args.filament, start=1):
        filament, filament_system = complete(index, "filament", ref, made_for)
        filament.update({"from": "User", "inherits": filament_system, "compatible_printers": [printer_system]})
        path = out / f"filament-{number}.json"
        files[path] = filament
        written["filaments"].append(path)
    for ref in (args.printer, args.process, *args.filament):
        source = Path(ref).expanduser()
        if source.is_file() and source.resolve() in files:
            sys.exit(f"Choose an output directory separate from the source preset: {source}")
    write_presets(out, files)
    print(json.dumps({key: [str(p) for p in value] if isinstance(value, list) else str(value)
                      for key, value in written.items()}, indent=1))
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except (OSError, ValueError) as error:
        sys.exit(f"Preset export failed: {error}")
