"""Conservative local typography for UTF-8 Markdown and plain text. Python 3.10+."""
import argparse
import codecs
import re
import stat
import sys
from pathlib import Path

HAN = r"[\u3400-\u9fff\uf900-\ufaff]"
LATIN = r"[A-Za-z0-9]"
PAIR = re.compile(r"(?<=" + HAN + r")(?=" + LATIN + r")|(?<=" + LATIN + r")(?=" + HAN + r")")
STRONG = re.compile(r"\*\*([^\s*](?:[^*\r\n]*?[^\s*])?)\*\*")
FENCE = re.compile(r"^[ \t]*(" + chr(96) + r"{3,}|~{3,})")
RISK = re.compile(r"[<>\[\]|\\$_&{}@]|://|www\.|^ {4}|^\t|^ {0,3}(?:[-+*>] |\d+[.)] )|(?:^|\s)\S+\.\w+\b")
LIMIT = 8 * 1024 * 1024


def format_text(text, spacing=True, emphasis=True):
    lines = text.splitlines(keepends=True)
    result = []
    front = lines and lines[0].strip() in ("---", "+++")
    fence = None
    math = False
    opaque = False
    for i, line in enumerate(lines):
        stripped = line.strip()
        if front:
            if i and stripped in (lines[0].strip(), "..."):
                front = False
        elif fence:
            if re.fullmatch(re.escape(fence[0]) + "{%d,}" % len(fence), stripped):
                fence = None
        elif math:
            if stripped == "$$":
                math = False
        elif opaque:
            pass
        elif FENCE.match(line):
            fence = FENCE.match(line).group(1)
        elif stripped == "$$":
            math = True
        elif "<" in line or chr(96) in line and line.count(chr(96)) % 2:
            # Unbalanced inline code and HTML can span multiple lines.
            opaque = True
        elif not RISK.search(line) and chr(96) not in line:
            if spacing:
                line = PAIR.sub(" ", line)
            if emphasis:
                def fix(m):
                    inner = m.group(1)
                    before = line[m.start()-1:m.start()] if m.start() else ""
                    after = line[m.end():m.end()+1]
                    left = " " if re.fullmatch(HAN, before) and inner[0] in "“‘「『（《【" else ""
                    right = " " if re.fullmatch(HAN, after) and inner[-1] in "”’」』）》】。！？，" else ""
                    return left + m.group() + right
                line = STRONG.sub(fix, line)
        result.append(line)
    return "".join(result)


def run(args):
    if args.source.startswith(("\\\\", "//")) or "://" in args.source:
        raise ValueError("Expected a local file")
    src = Path(args.source).absolute()
    if ":" in str(src)[len(src.anchor):] or src.suffix.lower() not in {".md", ".markdown", ".txt"}:
        raise ValueError("Expected a local .md, .markdown or .txt document")
    if any(p.is_symlink() or getattr(p.lstat(), "st_file_attributes", 0) & stat.FILE_ATTRIBUTE_REPARSE_POINT for p in (src, *src.parents)):
        raise ValueError("Linked files and folders are not accepted")
    if not src.is_file():
        raise ValueError("Expected a regular file")
    with src.open("rb") as handle:
        data = handle.read(LIMIT + 1)
    if len(data) > LIMIT or b"\0" in data:
        raise ValueError("Expected UTF-8 text up to 8 MiB")
    raw = data.decode("utf-8-sig")
    out = format_text(raw, not args.no_spacing, not args.no_emphasis)
    prefix = codecs.BOM_UTF8 if data.startswith(codecs.BOM_UTF8) else b""
    dest = src.with_name(src.stem + "-formatted.md")
    if not args.check:
        with dest.open("xb") as handle:
            handle.write(prefix + out.encode("utf8"))
    print("Changed" if out != raw else "Unchanged", str(dest) if not args.check else "(check only)")


if __name__ == "__main__":
    for stream in (sys.stdout, sys.stderr):
        if stream is not None and not stream.isatty():
            stream.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source")
    parser.add_argument("--check", action="store_true", help="inspect only, no output file")
    parser.add_argument("--no-spacing", action="store_true")
    parser.add_argument("--no-emphasis", action="store_true")
    try:
        run(parser.parse_args())
    except (ValueError, OSError) as exc:
        print(str(exc), file=sys.stderr)
        sys.exit(2)
