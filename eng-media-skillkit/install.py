"""Install, inspect, update or remove the offline engineering and media skill pack."""

import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import stat
import sys
import time
from contextlib import contextmanager


SOURCE = Path(__file__).resolve().parent / "skills"
RECEIPT = ".eng-media-skillkit.json"
TRANSACTION = ".eng-media-skillkit-transaction"
LOCK = ".eng-media-skillkit.lock"
FORMAT = "eng-media-skillkit/1"
NAME = re.compile(r"[a-z0-9][a-z0-9_-]{0,127}\Z")
HASH = re.compile(r"[a-f0-9]{64}\Z")
SOURCE_IGNORE = shutil.ignore_patterns("__pycache__", "*.pyc", "*.pyo", ".DS_Store", ".git", "node_modules")


class PackError(Exception):
    pass


def kind(path):
    """lstat also recognizes Windows junctions on supported Python versions."""
    try:
        info = path.lstat()
    except FileNotFoundError:
        return "missing"
    if stat.S_ISLNK(info.st_mode) or getattr(info, "st_file_attributes", 0) & 1024:
        return "link"
    if stat.S_ISDIR(info.st_mode):
        return "dir"
    if stat.S_ISREG(info.st_mode):
        return "file"
    return "special"


def check(value, message):
    if not value:
        raise PackError(message)


def bundled_file_mode(path, mode):
    if stat.S_ISREG(mode) and path.suffix == ".sh":
        return stat.S_IMODE(mode) | stat.S_IXUSR
    return stat.S_IMODE(mode)


def copy_posix_file(source, target):
    copied = Path(shutil.copy2(source, target))
    if copied.suffix == ".sh":
        mode = copied.stat().st_mode
        if not mode & stat.S_IXUSR:
            copied.chmod(bundled_file_mode(copied, mode))
    return str(copied)


def digest_tree(root, installed=False, *, bundled=False):
    result = hashlib.sha256()
    check(kind(root) == "dir", f"expected regular directory: {root}")

    def record_mode(path):
        if os.name != "nt":
            mode = path.stat().st_mode
            expected = bundled_file_mode(path, mode) if bundled else stat.S_IMODE(mode)
            result.update(expected.to_bytes(2, "big"))

    def visit(parent):
        entries = sorted(parent.iterdir(), key=lambda p: p.name)
        # Ignore build products in the distribution only. Extra files in an
        # installed skill still count as local edits and prevent replacement.
        ignored = SOURCE_IGNORE(parent, [p.name for p in entries]) if bundled else set()
        for entry in entries:
            if entry.name in ignored:
                continue
            if entry.parent == root and entry.name.casefold() == RECEIPT:
                check(installed and entry.name == RECEIPT, f"reserved filename: {entry}")
                continue
            entry_kind = kind(entry)
            check(entry_kind in {"dir", "file"}, f"unsupported {entry_kind}: {entry}")
            relative = entry.relative_to(root).as_posix().encode("utf-8")
            result.update(entry_kind.encode("ascii") + b"\0" + relative + b"\0")
            record_mode(entry)
            if entry_kind == "dir":
                visit(entry)
            else:
                content = hashlib.sha256()
                with entry.open("rb") as reader:
                    for chunk in iter(lambda: reader.read(1024 * 1024), b""):
                        content.update(chunk)
                result.update(content.digest())

    record_mode(root)
    visit(root)
    return result.hexdigest()


def read_json(path):
    check(kind(path) == "file", f"expected regular file: {path}")
    check(path.stat().st_size <= 8192, f"oversized metadata: {path}")
    record = json.loads(path.read_text(encoding="utf-8"))
    check(isinstance(record, dict) and record.get("format") == FORMAT,
          f"unrecognized metadata: {path}")
    return record


def write_json(path, values):
    with path.open("x", encoding="utf-8") as writer:
        json.dump(dict(format=FORMAT, **values), writer, sort_keys=True)
        writer.write("\n")


def installed_state(target, name):
    target_kind = kind(target)
    if target_kind == "missing":
        return "missing", None
    if target_kind != "dir" or kind(target / RECEIPT) == "missing":
        return "unmanaged", None
    receipt = read_json(target / RECEIPT)
    digest = receipt.get("sha256")
    check(receipt.get("name") == name and isinstance(digest, str) and HASH.fullmatch(digest),
          f"invalid receipt: {target / RECEIPT}")
    if digest_tree(target, installed=True) != digest:
        return "modified", digest
    return "managed", digest


@contextmanager
def locked(dest):
    dest.mkdir(parents=True, exist_ok=True)
    path = dest / LOCK
    check(kind(path) in {"missing", "file"}, f"invalid lock file: {path}")
    # Open without truncating. Keep the lock file after release so two processes
    # can never lock different inodes at the same path.
    with path.open("a+b") as handle:
        handle.seek(0)
        try:
            if os.name == "nt":
                import msvcrt
                msvcrt.locking(handle.fileno(), msvcrt.LK_NBLCK, 1)
            else:
                import fcntl
                fcntl.flock(handle, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except OSError as exc:
            raise PackError(f"cannot lock {dest} (another installation may be running)") from exc
        yield


def rename_staged(source, target):
    # Windows can briefly deny a rename immediately after files are closed.
    for delay in (0.05, 0.1, 0.2, 0.4, None):
        try:
            source.rename(target)
            return
        except OSError as exc:
            if (delay is None or getattr(exc, "winerror", None) not in {5, 32, 33}
                    or kind(target) != "missing"):
                raise
            time.sleep(delay)


def protect_source(path):
    resolved = path.resolve()
    source = SOURCE.resolve()
    check(resolved != source and resolved not in source.parents,
          f"destination would modify the bundled source: {path}")


def finish_transaction(dest):
    txn = dest / TRANSACTION
    if kind(txn) == "missing":
        return
    check(kind(txn) == "dir", f"invalid transaction directory: {txn}")
    protect_source(txn)
    entries = {p.name for p in txn.iterdir()}
    if entries == {"plan.tmp"} and kind(txn / "plan.tmp") == "file":
        # No directory move can precede publication of the plan.
        (txn / "plan.tmp").unlink()
        txn.rmdir()
        return
    if not entries:
        txn.rmdir()
        return
    check(entries <= {"plan.json", "new", "old", "discard"},
          f"unexpected transaction files; inspect {txn}")
    try:
        plan = read_json(txn / "plan.json")
    except (json.JSONDecodeError, UnicodeDecodeError):
        # Older installers wrote directly to plan.json. A torn plan with no
        # staged directories has no pending directory move to recover.
        if entries != {"plan.json"}:
            raise
        (txn / "plan.json").unlink()
        txn.rmdir()
        return
    name = plan.get("name")
    check(isinstance(name, str) and NAME.fullmatch(name), f"invalid transaction name in {txn}")
    before, after = plan.get("before"), plan.get("after")
    for digest in (before, after):
        check(digest is None or (isinstance(digest, str) and HASH.fullmatch(digest)),
              f"invalid transaction digest in {txn}")
    check(before or after, f"empty transaction in {txn}")
    target, old, new, discard = dest / name, txn / "old", txn / "new", txn / "discard"
    if kind(old) != "missing":
        protect_source(target)
        state, previous = installed_state(old, name)
        check(state == "managed" and previous == before,
              f"preserved previous copy for inspection: {old}")
        if after and kind(target) == "missing":
            # Interrupted between the two directory renames. Restore old data.
            rename_staged(old, target)
        else:
            if after:
                state, current = installed_state(target, name)
                check(state == "managed" and current == after,
                      f"destination changed during update; previous copy preserved in {old}")
            check(kind(discard) == "missing", f"unexpected cleanup directory: {discard}")
            rename_staged(old, discard)
    for path in (new, discard):
        if kind(path) != "missing":
            check(kind(path) == "dir", f"invalid transaction data: {path}")
            shutil.rmtree(path)
    (txn / "plan.json").unlink()
    txn.rmdir()


def replace(dest, name, before, after):
    txn = dest / TRANSACTION
    target, new, old = dest / name, txn / "new", txn / "old"
    protect_source(target)
    txn.mkdir()
    try:
        write_json(txn / "plan.tmp", dict(name=name, before=before, after=after))
        (txn / "plan.tmp").replace(txn / "plan.json")
        if after:
            # ZIP extractors can drop executable bits on POSIX. On Windows a read-only
            # source attribute would interfere with future managed cleanups.
            copier = shutil.copyfile if os.name == "nt" else copy_posix_file
            shutil.copytree(SOURCE / name, new, symlinks=True, copy_function=copier,
                            ignore=SOURCE_IGNORE)
            check(digest_tree(new) == after, f"source changed while copying {name}")
            write_json(new / RECEIPT, dict(name=name, sha256=after))
        if before:
            rename_staged(target, old)
            try:
                current, actual = installed_state(old, name)
                check(current == "managed" and actual == before,
                      f"{name} changed during operation; preserved")
            except (PackError, OSError, ValueError):
                rename_staged(old, target)
                raise
        if after:
            check(kind(target) == "missing", f"destination occupied: {target}")
            rename_staged(new, target)
    finally:
        finish_transaction(dest)


def bundle_names():
    check(kind(SOURCE) == "dir", f"bundle has no skills directory: {SOURCE}")
    names = []
    for path in SOURCE.iterdir():
        if path.name.startswith("."):
            continue
        check(NAME.fullmatch(path.name) and kind(path) == "dir" and kind(path / "SKILL.md") == "file",
              f"invalid bundled skill: {path}")
        names.append(path.name)
    check(names, "bundle contains no skills")
    return sorted(names)


def managed_names(dest):
    if kind(dest) == "missing":
        return set()
    return {p.name for p in dest.iterdir() if NAME.fullmatch(p.name)
            and kind(p) == "dir" and kind(p / RECEIPT) != "missing"}


def process(action, dest, name, bundled):
    state, current = installed_state(dest / name, name)
    if action == "uninstall":
        if state == "missing":
            return "already absent"
        check(state == "managed", f"{state}; preserved")
        replace(dest, name, current, None)
        return "removed"
    if state in {"modified", "unmanaged"}:
        if action == "status":
            return state
        raise PackError(f"{state}; preserved")
    if action == "update" and state == "missing":
        raise PackError("not installed; run install")
    available = digest_tree(SOURCE / name, bundled=True) if bundled else None
    if action == "status":
        if state == "missing":
            return "missing"
        if not available:
            return "managed (removed from bundle)"
        return "current" if current == available else "update available"
    check(available, "no longer bundled; use uninstall to remove")
    if current == available:
        return "current"
    check(not current or action == "update", "update available; run update")
    replace(dest, name, current, available)
    return "updated" if current else "installed"


def default_dest():
    configured = os.environ.get("CODEX_HOME")
    base = Path(configured).expanduser() if configured else Path.home() / ".agents"
    return base / "skills"


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", nargs="?", default="install",
                        choices=["install", "list", "status", "update", "uninstall"])
    parser.add_argument("--dest", type=Path, default=default_dest(), help="target skills directory")
    parser.add_argument("--skill", action="append", metavar="NAME", help="limit to a skill (repeatable)")
    parser.add_argument("--search", metavar="TEXT", help="list only: find a skill by name or purpose in Chinese or English")
    args = parser.parse_args(argv)
    if args.search is not None and (args.action != "list" or not args.search.strip()):
        parser.error("use list --search with a non-empty keyword")
    try:
        bundled = set(bundle_names())
        for name in args.skill or ():
            if not NAME.fullmatch(name):
                parser.error(f"invalid skill name: {name}")
        requested = set(args.skill or ())
        if args.action in {"install", "list"} and not requested <= bundled:
            parser.error("unknown skill: " + ", ".join(sorted(requested - bundled)))
        if args.action == "list":
            names = sorted(requested or bundled)
            if args.search is None:
                for name in names:
                    print(name)
                return 0
            from tools.skill_index import entries
            index = entries()
            check(index.keys() == bundled, "skill index differs from this bundle")
            term = args.search.strip().casefold()
            # "CAD" should find CADQuery without matching the middle of "academic".
            boundary = r"(?<![a-z0-9])" if term[0].isascii() and term[0].isalnum() else ""
            query = re.compile(boundary + re.escape(term))
            matches = [name for name in names
                       if any(query.search(part.casefold()) for part in (name, *index[name]))]
            for name in matches:
                _, chinese, english = index[name]
                print(f"{name}  {chinese} {english}")
            if not matches:
                print("No matches. Try another keyword or run: python install.py list")
            return 0

        dest = args.dest.expanduser().absolute()
        check(kind(dest) in {"missing", "dir"}, f"invalid target directory: {dest}")
        resolved = dest.resolve()
        source = SOURCE.resolve()
        check(resolved != source and source not in resolved.parents, "choose a destination outside bundled skills")

        def run():
            managed = managed_names(dest) if args.action in {"status", "update", "uninstall"} else set()
            known = bundled | managed
            if args.action == "update":
                default = managed & bundled
            elif args.action == "uninstall":
                default = managed
            else:
                default = known
            names = requested or default
            if not names <= known:
                parser.error("unknown skill: " + ", ".join(sorted(names - known)))
            print(f"Skills directory: {dest}")
            if args.action == "update" and not names:
                print("No installed skills from this bundle to update. "
                      "Check --dest or run install for a new installation.")
                return 0
            problems = 0
            for name in sorted(names):
                try:
                    result = process(args.action, dest, name, name in bundled)
                except (PackError, OSError, ValueError) as exc:
                    problems += 1
                    print(f"{name}: {exc}", file=sys.stderr)
                    if kind(dest / TRANSACTION) != "missing":
                        print("Transaction needs attention. Interrupted remaining operations.", file=sys.stderr)
                        break
                else:
                    print(f"{name}: {result}")
            return int(problems != 0)

        if args.action == "status":
            if kind(dest / TRANSACTION) != "missing":
                raise PackError("interrupted operation; rerun install, update or uninstall for recovery")
            return run()
        if args.action == "update" and kind(dest) == "missing":
            return run()
        with locked(dest):
            finish_transaction(dest)
            return run()
    except (PackError, OSError, ValueError, RuntimeError) as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    # Windows pipes and log files may otherwise use a legacy code page.
    for stream in (sys.stdout, sys.stderr):
        if stream is not None and not stream.isatty():
            stream.reconfigure(encoding="utf-8")
    sys.exit(main())
