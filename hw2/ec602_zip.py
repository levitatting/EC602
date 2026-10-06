#!/usr/bin/env python3
"""ec602_zip.py: build and check your EC602 homework submission .zip.

A homework is submitted as one .zip, uploaded on the Assignments page at
curl.bu.edu/ec602. This helper builds that zip from the files in the current
directory and checks it the same way the website does, so a missing file is
found before the upload, not after the due date.

Plain Python 3 (3.9 or later), standard library only. Run it from the
directory that holds your files.

    python3 ec602_zip.py list            # what each assignment expects
    python3 ec602_zip.py build hw1       # write hw1_submission.zip and check it
    python3 ec602_zip.py check hw1       # check a zip you made some other way
    python3 ec602_zip.py check hw1 my.zip

Exit status is 0 when every required file is present and GROUP.md names at
least one BU address, 1 otherwise.

The check is the website's check: file names are compared case-insensitively
by their path inside the zip (so `tests/test_pygrep.py` must be inside a
`tests` folder), a single top-level folder is ignored (zipping the directory
itself is fine), and macOS `__MACOSX` / `.DS_Store` cruft is skipped.
"""

import argparse
import re
import sys
import zipfile
from pathlib import Path, PurePosixPath

# Required files per assignment: the same lists the upload page checks.
MANIFESTS = {
    "hw1": ["GROUP.md", "SPEC.md", "pygrep.py", "tests/test_pygrep.py"],
    "hw2": ["GROUP.md", "tests/test_lsp.py", "REVIEW.md", "lsp.py"],
    "hw5": ["GROUP.md", "SPEC.md", "numhash.py", "tests/test_numhash.py", "REPORT.md"],
}

GROUP_FILE = "GROUP.md"
EMAIL_RE = re.compile(r"[A-Za-z0-9._%+-]+@bu\.edu", re.I)

_ZIP_JUNK_PREFIXES = ("__MACOSX/",)
_ZIP_JUNK_BASENAMES = {".DS_Store", "Thumbs.db"}
# Never bundled: not deliverables, and .venv alone can be hundreds of MB.
_SKIP_DIRS = {".venv", "venv", "__pycache__", ".git", ".pytest_cache", ".ruff_cache",
              ".idea", ".vscode", "build", "dist"}


def _die(msg: str) -> int:
    print(f"error: {msg}", file=sys.stderr)
    return 2


def _real_members(zf: zipfile.ZipFile) -> list[str]:
    out = []
    for info in zf.infolist():
        if info.is_dir():
            continue
        name = info.filename
        if any(name.startswith(p) for p in _ZIP_JUNK_PREFIXES):
            continue
        if PurePosixPath(name).name in _ZIP_JUNK_BASENAMES or not PurePosixPath(name).name:
            continue
        out.append(name)
    return out


def _strip_common_folder(paths: list[str]) -> list[str]:
    tops = {PurePosixPath(p).parts[0] for p in paths}
    if len(tops) == 1 and all(len(PurePosixPath(p).parts) > 1 for p in paths):
        return [str(PurePosixPath(*PurePosixPath(p).parts[1:])) for p in paths]
    return list(paths)


def zip_member_paths(zip_path: Path) -> tuple[list[str], dict[str, str]]:
    """(relative member paths, lower-cased path -> stored name)."""
    with zipfile.ZipFile(zip_path) as zf:
        raw = _real_members(zf)
    rel = _strip_common_folder(raw)
    return rel, {r.lower(): s for r, s in zip(rel, raw)}


def _group_emails(zip_path: Path, stored: dict[str, str]) -> list[str] | None:
    name = stored.get(GROUP_FILE.lower())
    if name is None:
        return None
    with zipfile.ZipFile(zip_path) as zf:
        text = zf.read(name).decode("utf-8", errors="replace")
    out: list[str] = []
    for m in EMAIL_RE.findall(text):
        if m.lower() not in out:
            out.append(m.lower())
    return out


def _report(assignment: str, zip_path: Path) -> bool:
    required = MANIFESTS[assignment]
    paths, stored = zip_member_paths(zip_path)
    have = {p.lower() for p in paths}
    missing = [r for r in required if r.lower() not in have]
    extra = [p for p in paths if p.lower() not in {r.lower() for r in required}]
    print(f"Checking {zip_path} against the {assignment} manifest:")
    print(f"  required: {len(required) - len(missing)}/{len(required)} present")
    for r in required:
        print(f"    [{'OK ' if r.lower() in have else 'MISS'}] {r}")
    if extra:
        print("  also included (not required, fine to keep):")
        for p in sorted(extra):
            print(f"    [+]   {p}")
    ok = not missing
    if GROUP_FILE in required:
        emails = _group_emails(zip_path, stored)
        if emails is None:
            print(f"  {GROUP_FILE}: not found")
        elif not emails:
            print(f"  {GROUP_FILE}: no @bu.edu address found; list one per member")
            ok = False
        else:
            print(f"  {GROUP_FILE}: {len(emails)} member(s): {', '.join(emails)}")
    print()
    if missing:
        print(f"  MISSING {len(missing)} required file(s): {', '.join(missing)}")
        print("  Add them and build again before you upload.")
    elif ok:
        print("  All required files present. Ready to upload.")
    return ok


def _gather(required: list[str]) -> list[Path]:
    """The required files found in the current directory, case-insensitively,
    plus any other ordinary files here (but nothing under the skipped dirs)."""
    cwd = Path.cwd()
    by_lower = {str(p.relative_to(cwd)).lower(): p for p in cwd.rglob("*")
                if p.is_file() and not (set(p.relative_to(cwd).parts[:-1]) & _SKIP_DIRS)
                and not p.name.startswith(".") and p.suffix != ".zip"}
    chosen: list[Path] = []
    for r in required:
        hit = by_lower.get(r.replace("\\", "/").lower())
        if hit is not None:
            chosen.append(hit)
    # Top-level companions (a README, notes) ride along; nothing nested does.
    for p in sorted(cwd.iterdir()):
        if p.is_file() and p not in chosen and not p.name.startswith(".") and p.suffix != ".zip":
            chosen.append(p)
    return chosen


def cmd_list(args: argparse.Namespace) -> int:
    names = [args.assignment] if args.assignment else sorted(MANIFESTS)
    for name in names:
        if name not in MANIFESTS:
            return _die(f"unknown assignment {name!r}; known: {', '.join(sorted(MANIFESTS))}")
        print(f"{name}: required files ({len(MANIFESTS[name])})")
        for f in MANIFESTS[name]:
            print(f"  - {f}")
    return 0


def cmd_build(args: argparse.Namespace) -> int:
    if args.assignment not in MANIFESTS:
        return _die(f"unknown assignment {args.assignment!r}; known: {', '.join(sorted(MANIFESTS))}")
    files = _gather(MANIFESTS[args.assignment])
    if not files:
        return _die("no files found here. cd to the directory that holds your submission.")
    out = Path(args.output or f"{args.assignment}_submission.zip")
    if out.exists():
        out.unlink()
    cwd = Path.cwd()
    with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as zf:
        for p in files:
            zf.write(p, arcname=p.relative_to(cwd).as_posix())
    print(f"Wrote {out} ({out.stat().st_size} bytes, {len(files)} files).\n")
    ok = _report(args.assignment, out)
    print(f"\nUpload {out} on the Assignments page (one .zip, nothing else).")
    return 0 if ok else 1


def cmd_check(args: argparse.Namespace) -> int:
    if args.assignment not in MANIFESTS:
        return _die(f"unknown assignment {args.assignment!r}; known: {', '.join(sorted(MANIFESTS))}")
    if args.zipfile:
        zpath = Path(args.zipfile)
    else:
        zpath = Path(f"{args.assignment}_submission.zip")
        if not zpath.is_file():
            zips = sorted(Path.cwd().glob("*.zip"))
            if len(zips) != 1:
                return _die("which zip? Pass it explicitly: "
                            f"python3 ec602_zip.py check {args.assignment} YOURFILE.zip")
            zpath = zips[0]
    if not zpath.is_file():
        return _die(f"no such file: {zpath}")
    if not zipfile.is_zipfile(zpath):
        return _die(f"{zpath} is not a valid .zip archive.")
    return 0 if _report(args.assignment, zpath) else 1


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(prog="ec602_zip.py",
                                     description="Build and check your EC602 submission .zip.")
    sub = parser.add_subparsers(dest="command", required=True)
    p = sub.add_parser("list", help="show an assignment's required files")
    p.add_argument("assignment", nargs="?")
    p.set_defaults(func=cmd_list)
    p = sub.add_parser("build", help="zip up this directory for an assignment")
    p.add_argument("assignment")
    p.add_argument("-o", "--output", help="output zip name")
    p.set_defaults(func=cmd_build)
    p = sub.add_parser("check", help="check a zip against the manifest")
    p.add_argument("assignment")
    p.add_argument("zipfile", nargs="?")
    p.set_defaults(func=cmd_check)
    args = parser.parse_args(argv)
    return args.func(args)


if __name__ == "__main__":
    raise SystemExit(main())
