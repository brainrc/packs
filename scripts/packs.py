#!/usr/bin/env python3
"""brainrc/packs' own release tooling (stdlib only, no brainrc needed).

Usage:
  packs.py check                 CHANGELOG matches VERSION, fragments valid
  packs.py release [--dry-run]   fold changelog.d/ into CHANGELOG.md and bump VERSION
  packs.py release --notes X.Y.Z print a version's CHANGELOG section (the GitHub Release body)

The same model as brainrc's and Gatework's: .github/workflows/release.yml runs `release` on every
merge to main, then tags v<VERSION> and starts sign.yml on that tag.
"""
from __future__ import annotations

import argparse
import datetime
import re
import sys
import tomllib
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
FRAGMENTS = "changelog.d"
BUMPS = ("patch", "minor", "major")
VERSION_RE = re.compile(r"^(\d+)\.(\d+)\.(\d+)$")
CHANGELOG_VERSION = re.compile(r"^## (\d+\.\d+\.\d+)\b", re.M)
FRONTMATTER = re.compile(r"\A---\n(.*?)\n---\n(.*)\Z", re.S)


class Error(Exception):
    pass


def version(root: Path = ROOT) -> tuple[int, ...]:
    text = (root / "VERSION").read_text().strip()
    m = VERSION_RE.match(text)
    if not m:
        raise Error(f"VERSION: `{text}` is not MAJOR.MINOR.PATCH")
    return tuple(int(n) for n in m.groups())


def fragment_paths(root: Path = ROOT) -> list[Path]:
    d = root / FRAGMENTS
    return sorted(p for p in d.glob("*.md") if p.name != "README.md") if d.is_dir() else []


def parse_fragment(text: str, rel: str) -> tuple[str, str]:
    """(bump, entry) from `---\\nbump: patch\\n---\\n- entry`."""
    m = FRONTMATTER.match(text)
    if not m:
        raise Error(f"{rel}: needs frontmatter `---` / `bump: patch|minor|major` / `---`")
    fields = dict(line.split(":", 1) for line in m.group(1).splitlines() if ":" in line)
    bump = fields.get("bump", "").strip()
    if bump not in BUMPS:
        raise Error(f"{rel}: `bump` must be one of {', '.join(BUMPS)}, got `{bump}`")
    entry = m.group(2).strip()
    if not entry.startswith("- "):
        raise Error(f"{rel}: the entry must be a changelog bullet starting with `- `")
    return bump, entry


def next_version(current: tuple[int, ...], bump: str) -> tuple[int, ...]:
    major, minor, patch = current
    if bump == "major":
        return major + 1, 0, 0
    if bump == "minor":
        return major, minor + 1, 0
    return major, minor, patch + 1


def check(root: Path = ROOT) -> list[str]:
    errors = []
    try:
        v = ".".join(map(str, version(root)))
    except (Error, OSError) as e:
        return [str(e)]
    changelog = root / "CHANGELOG.md"
    m = CHANGELOG_VERSION.search(changelog.read_text()) if changelog.is_file() else None
    if not m:
        errors.append(f"CHANGELOG.md: no `## X.Y.Z` heading (expected `## {v}`)")
    elif m.group(1) != v:
        errors.append(f"CHANGELOG.md: newest version {m.group(1)} doesn't match VERSION {v}. "
                      "`packs.py release` updates both.")
    for p in fragment_paths(root):
        try:
            parse_fragment(p.read_text(), f"{FRAGMENTS}/{p.name}")
        except Error as e:
            errors.append(str(e))
    return errors + pin_errors(root)


def pin_errors(root: Path = ROOT) -> list[str]:
    """Every pack pins the pack API: a core release that moves past `requires_core`'s range
    (0.9, 1.0) would otherwise refuse to install it (brainrc docs/packs.md#compatibility)."""
    errors = []
    for toml in sorted(root.glob("*/pack.toml")):
        rel = toml.relative_to(root).as_posix()
        try:
            meta = tomllib.loads(toml.read_text())
        except tomllib.TOMLDecodeError as e:
            errors.append(f"{rel}: {e}")
            continue
        if "requires_api" not in meta:
            errors.append(f'{rel}: add `requires_api = "^1"` (or the minimum it needs, like "^1.2"), '
                          "so core releases past `requires_core` still load it")
    return errors


def cmd_check(root: Path = ROOT) -> int:
    errors = check(root)
    for e in errors:
        print(f"ERROR {e}")
    print("FAILED" if errors else "OK")
    return 1 if errors else 0


def cmd_release(root: Path = ROOT, dry_run: bool = False) -> int:
    """Bump VERSION by the largest fragment bump, prepend the entries, delete the fragments."""
    paths = fragment_paths(root)
    if not paths:
        print(f"No fragments in {FRAGMENTS}/: nothing to release.")
        return 0
    try:
        parsed = [parse_fragment(p.read_text(), f"{FRAGMENTS}/{p.name}") for p in paths]
        current = version(root)
    except Error as e:
        print(f"ERROR {e}")
        return 1
    bump = max((b for b, _ in parsed), key=BUMPS.index)
    new = ".".join(map(str, next_version(current, bump)))
    today = datetime.datetime.now(datetime.timezone.utc).date().isoformat()
    section = f"## {new} ({today})\n\n" + "\n".join(entry for _, entry in parsed) + "\n\n"
    print(f"{'Would release' if dry_run else 'Releasing'} {new} ({bump}) from {len(paths)} fragment(s)")
    if dry_run:
        print(section, end="")
        return 0
    changelog = root / "CHANGELOG.md"
    text = changelog.read_text()
    m = CHANGELOG_VERSION.search(text)
    at = m.start() if m else len(text)
    changelog.write_text(text[:at] + section + text[at:])
    (root / "VERSION").write_text(new + "\n")
    for p in paths:
        p.unlink()
    return 0


def release_notes(text: str, v: str) -> str | None:
    """The body of CHANGELOG.md's `## <version>` section, stripped; None if there is none."""
    head = re.search(rf"^## {re.escape(v)}\b.*$", text, re.M)
    if not head:
        return None
    end = CHANGELOG_VERSION.search(text, head.end())
    return text[head.end():end.start() if end else len(text)].strip()


def cmd_notes(v: str, root: Path = ROOT) -> int:
    if not VERSION_RE.match(v):
        print(f"ERROR `{v}` is not MAJOR.MINOR.PATCH")
        return 1
    notes = release_notes((root / "CHANGELOG.md").read_text(), v)
    if notes is None:
        print(f"ERROR CHANGELOG.md has no section for {v}")
        return 1
    print(notes)
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="packs.py", description=__doc__.splitlines()[0])
    sub = parser.add_subparsers(dest="cmd", required=True)
    sub.add_parser("check", help="check CHANGELOG.md against VERSION, and changelog.d/")
    p = sub.add_parser("release", help="fold changelog.d/ into CHANGELOG.md and bump VERSION")
    group = p.add_mutually_exclusive_group()
    group.add_argument("--dry-run", action="store_true", help="print the release, write nothing")
    group.add_argument("--notes", metavar="VERSION", help="print that version's CHANGELOG section")
    args = parser.parse_args(argv)
    try:
        if args.cmd == "check":
            return cmd_check()
        return cmd_notes(args.notes) if args.notes else cmd_release(dry_run=args.dry_run)
    except (Error, OSError) as e:  # an ERROR line and exit 1, never a traceback
        print(f"ERROR {e}")
        return 1


if __name__ == "__main__":
    sys.exit(main())
