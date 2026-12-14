"""Check a published ZIP against its checksum and checkout, then test the extracted kit."""

import argparse
import hashlib
from pathlib import Path
import subprocess
import sys
import tempfile
import zipfile

import build_release


def same_contents(archived, checked_out):
    if archived == checked_out:
        return True
    # Git can check out text as CRLF on Windows. Keep binary comparisons exact.
    if b"\0" in archived or b"\0" in checked_out:
        return False
    try:
        archive_text = archived.decode("utf-8").replace("\r\n", "\n")
        checkout_text = checked_out.decode("utf-8").replace("\r\n", "\n")
        return archive_text == checkout_text
    except UnicodeDecodeError:
        return False


def verify(archive, expected_skills):
    manifest = archive.with_name("SHA256SUMS.txt").read_text(encoding="utf-8").splitlines()
    digest = hashlib.sha256(archive.read_bytes()).hexdigest()
    checksums = [line for line in manifest if line.endswith(f"  {archive.name}")]
    if checksums != [f"{digest}  {archive.name}"]:
        raise ValueError(f"incorrect or missing published checksum for {archive.name}")
    for guide in ("README.md", "README.en.md"):
        text = (build_release.ROOT / guide).read_text(encoding="utf-8")
        if f"/downloads/{archive.name})" not in text:
            raise ValueError(f"{guide} does not link to {archive.name}")

    count = build_release.check_skills()
    if count != expected_skills:
        raise ValueError(f"expected {expected_skills} skills, found {count}")
    expected = {
        "eng-media-skillkit/" + path.relative_to(build_release.ROOT).as_posix(): path
        for path in build_release.paths()
    }
    with tempfile.TemporaryDirectory() as temp:
        with zipfile.ZipFile(archive) as bundle:
            members = bundle.namelist()
            if len(members) != len(expected) or set(members) != expected.keys():
                raise ValueError("ZIP members differ from release files in checkout")
            for name, path in expected.items():
                data = bundle.read(name)
                if path.suffix == ".sh" and b"\r\n" in data:
                    raise ValueError(f"shell script in ZIP needs Unix line endings: {name}")
                if not same_contents(data, path.read_bytes()):
                    raise ValueError(f"ZIP contents differ from checkout: {name}")
            bundle.extractall(temp)
        print(f"Verified {len(expected)} files and {count} skills in {archive.name}.", flush=True)
        subprocess.run(
            [sys.executable, "-m", "unittest", "discover", "-s", "tests", "-v"],
            cwd=Path(temp) / "eng-media-skillkit", check=True,
        )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archive", type=Path)
    parser.add_argument("--skills", required=True, type=int, help="number of skills in this release")
    args = parser.parse_args()
    verify(args.archive, args.skills)
