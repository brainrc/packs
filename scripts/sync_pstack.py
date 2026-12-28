#!/usr/bin/env python3
"""Sync upstream cursor/plugins pstack/ into the brainrc/pstack pack.

Reads pstack/upstream.lock, fetches that commit, and writes skills/, agents/,
docs/ and LICENSE. Hand-maintained pack files (pack.toml, README.md, tests/,
evals/, permissions.toml, tripwires.toml) stay untouched.

Usage:
  sync_pstack.py                 sync the commit pinned in upstream.lock
  sync_pstack.py --source DIR    sync from a local pstack/ tree (no network)
  sync_pstack.py --update        pin the latest upstream pstack commit, then sync
"""
from __future__ import annotations

import argparse
import io
import json
import os
import re
import shutil
import sys
import tarfile
import tempfile
import tomllib
import urllib.error
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PACK = ROOT / "pstack"
LOCK = PACK / "upstream.lock"
PREFIX = "brainrc-pstack-"
NAME_MAX = 64  # brainrc validate refuses a longer skill or agent name
USER_INVOKED = frozenset({"poteto-mode"})
# The required prefix makes this one upstream name 65 characters. Shorten the
# verb so validate accepts it; every other skill keeps brainrc-pstack-<name>.
NAME_OVERRIDES = {
    "principle-separate-before-serializing-shared-state":
        "brainrc-pstack-principle-separate-before-serialize-shared-state",
}
GENERATED = ("skills", "agents", "docs", "LICENSE")
TEXT_SUFFIX = {
    ".md", ".txt", ".json", ".yml", ".yaml", ".toml", ".py", ".sh", ".ts", ".js",
    ".css", ".html", ".svg", ".tsv", ".cfg", ".lean", ".tla",
}
FRONTMATTER = re.compile(r"\A---\n(.*?)\n---\n?", re.S)
DROP_KEYS = frozenset({
    "disable-model-invocation", "icon", "color", "paths", "is_background",
})
LINK = re.compile(r"\[([^\]]*)\]\(([^)]+)\)")
USER_AGENT = "brainrc-packs-sync-pstack"


class Error(Exception):
    pass


def load_lock(path: Path = LOCK) -> dict[str, str]:
    if not path.is_file():
        raise Error(f"{path}: missing upstream.lock")
    data = tomllib.loads(path.read_text(encoding="utf-8"))
    for key in ("repo", "path", "commit", "version"):
        if not str(data.get(key, "")).strip():
            raise Error(f"{path}: `{key}` is required")
    return {k: str(data[k]).strip() for k in ("repo", "path", "commit", "version")}


def write_lock(lock: dict[str, str], path: Path = LOCK) -> None:
    path.write_text(
        "# Pin for scripts/sync_pstack.py. Weekly sync updates this when upstream pstack moves.\n"
        f'repo = "{lock["repo"]}"\n'
        f'path = "{lock["path"]}"\n'
        f'commit = "{lock["commit"]}"\n'
        f'version = "{lock["version"]}"\n',
        encoding="utf-8",
    )


def github_repo(url: str) -> str:
    m = re.search(r"github\.com[:/](?P<repo>[^/]+/[^/.]+)", url)
    if not m:
        raise Error(f"unsupported repo URL `{url}`")
    return m.group("repo")


def fetch_bytes(url: str) -> bytes:
    req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    try:
        with urllib.request.urlopen(req, timeout=60) as resp:
            return resp.read()
    except urllib.error.URLError as e:
        raise Error(f"fetch {url}: {e}") from e


def extract_tar(tar: tarfile.TarFile, dest: Path) -> None:
    dest = dest.resolve()
    for member in tar.getmembers():
        if member.issym() or member.islnk():
            raise Error(f"refusing tar link {member.name}")
        target = (dest / member.name).resolve()
        if dest not in target.parents and target != dest:
            raise Error(f"refusing tar path {member.name}")
    if sys.version_info >= (3, 12):
        tar.extractall(dest, filter="data")
    else:
        tar.extractall(dest)


def fetch_upstream(lock: dict[str, str], dest: Path) -> Path:
    repo = github_repo(lock["repo"])
    url = f"https://codeload.github.com/{repo}/tar.gz/{lock['commit']}"
    raw = fetch_bytes(url)
    with tarfile.open(fileobj=io.BytesIO(raw), mode="r:gz") as tar:
        extract_tar(tar, dest)
    roots = [p for p in dest.iterdir() if p.is_dir()]
    if len(roots) != 1:
        raise Error(f"unexpected archive layout from {url}")
    src = roots[0] / lock["path"]
    if not src.is_dir():
        raise Error(f"{lock['path']}/ missing at {lock['commit']}")
    version = plugin_version(src)
    if version != lock["version"]:
        raise Error(f"plugin.json version {version} != lock {lock['version']}")
    return src


def plugin_version(src: Path) -> str:
    meta = json.loads((src / "plugin.json").read_text(encoding="utf-8"))
    version = str(meta.get("version", "")).strip()
    if not version:
        raise Error("plugin.json: missing version")
    return version


def latest_upstream(lock: dict[str, str]) -> dict[str, str]:
    repo = github_repo(lock["repo"])
    api = (
        f"https://api.github.com/repos/{repo}/commits"
        f"?path={lock['path']}&sha=main&per_page=1"
    )
    commits = json.loads(fetch_bytes(api).decode("utf-8"))
    if not commits:
        raise Error(f"no commits for {repo} {lock['path']}")
    commit = commits[0]["sha"]
    raw = fetch_bytes(
        f"https://raw.githubusercontent.com/{repo}/{commit}/{lock['path']}/plugin.json"
    )
    version = str(json.loads(raw.decode("utf-8")).get("version", "")).strip()
    if not version:
        raise Error("upstream plugin.json: missing version")
    return {**lock, "commit": commit, "version": version}


def item_names(src: Path) -> tuple[list[str], list[str]]:
    skills = sorted(p.name for p in (src / "skills").iterdir() if (p / "SKILL.md").is_file())
    agents = sorted(p.stem for p in (src / "agents").glob("*.md"))
    if not skills:
        raise Error("upstream pstack has no skills")
    return skills, agents


def prefixed(name: str) -> str:
    if name.startswith(PREFIX):
        return name
    if name in NAME_OVERRIDES:
        return NAME_OVERRIDES[name]
    new = PREFIX + name
    if len(new) > NAME_MAX:
        raise Error(f"{new}: installed name is {len(new)} chars; brainrc allows {NAME_MAX}")
    return new


def parse_frontmatter(text: str) -> tuple[list[tuple[str, str]], str]:
    m = FRONTMATTER.match(text)
    if not m:
        return [], text
    fields: list[tuple[str, str]] = []
    key = None
    for line in m.group(1).splitlines():
        if re.match(r"^[A-Za-z0-9_-]+:", line):
            k, v = line.split(":", 1)
            fields.append((k.strip(), v.strip()))
            key = k.strip()
        elif key and fields:
            k, v = fields[-1]
            fields[-1] = (k, (v + "\n" + line).strip())
    return fields, text[m.end():]


def dump_frontmatter(fields: list[tuple[str, str]], body: str) -> str:
    lines = ["---"]
    for key, value in fields:
        lines.append(f"{key}: {value}" if value else f"{key}:")
    lines.append("---")
    body = body.lstrip("\n")
    return "\n".join(lines) + "\n" + body


def map_model(value: str) -> str:
    raw = value.strip().strip("\"'")
    m = re.fullmatch(r"claude-(opus|sonnet|haiku|fable)-[A-Za-z0-9.-]+", raw)
    if m:
        return m.group(1)
    if raw.startswith("gemini-") or raw in {"auto", "inherit-parent"}:
        return "inherit"
    return raw


def rewrite_frontmatter(text: str, new_name: str, user_invoked: bool) -> str:
    fields, body = parse_frontmatter(text)
    if not fields:
        return text
    out: list[tuple[str, str]] = []
    seen_name = False
    for key, value in fields:
        if key in DROP_KEYS:
            continue
        if key == "name":
            out.append(("name", new_name))
            seen_name = True
            continue
        if key == "model":
            out.append(("model", map_model(value)))
            continue
        out.append((key, value))
    if not seen_name:
        out.insert(0, ("name", new_name))
    if user_invoked:
        # Keep poteto-mode slash-only after Cursor-only keys are stripped.
        insert_at = next((i for i, (k, _) in enumerate(out) if k == "description"), len(out) - 1) + 1
        out.insert(insert_at, ("disable-model-invocation", "true"))
    return dump_frontmatter(out, body)


def rewrite_names(text: str, names: list[str]) -> str:
    ordered = sorted(names, key=len, reverse=True)
    for name in ordered:
        new = prefixed(name)
        text = text.replace(f"skills/{name}/", f"skills/{new}/")
        text = text.replace(f"skills/{name}", f"skills/{new}")
        text = text.replace(f"../{name}/", f"../{new}/")
        text = text.replace(f"agents/{name}.md", f"agents/{new}.md")
        text = re.sub(
            rf"(?<![A-Za-z0-9-])/{re.escape(name)}(?![A-Za-z0-9-])",
            f"/{new}",
            text,
        )
        text = text.replace(f"`{name}`", f"`{new}`")
        text = text.replace(f"**{name}**", f"**{new}**")
        text = re.sub(
            rf"(?<![A-Za-z0-9-]){re.escape(name)} skill\b",
            f"{new} skill",
            text,
        )
        if "-" in name:
            text = re.sub(
                rf"(?<![A-Za-z0-9-]){re.escape(name)}(?![A-Za-z0-9-])",
                new,
                text,
            )
    text = text.replace(PREFIX + PREFIX, PREFIX)
    return text


def rewrite_cursor(text: str) -> str:
    replacements = (
        ("`AskQuestion`", "`AskUserQuestion`"),
        ("AskQuestion", "AskUserQuestion"),
        ("`Task`", "`Agent`"),
        ("Task tool", "Agent tool"),
        ("Task call", "Agent call"),
        ("Task subagent", "Agent subagent"),
        ("one Task ", "one Agent "),
        ("every Task ", "every Agent "),
        ("subagent_type: generalPurpose", 'subagent_type: "general-purpose"'),
        ('subagent_type: "generalPurpose"', 'subagent_type: "general-purpose"'),
        ("spawn `generalPurpose`", 'spawn `general-purpose`'),
        ("`generalPurpose`", "`general-purpose`"),
        ("~/.cursor/skills/", "~/.claude/skills/"),
        (".cursor/skills/", ".claude/skills/"),
        ("~/.cursor/plugins/", "~/.claude/plugins/"),
        (".cursor-plugin/plugin.json", ".claude-plugin/plugin.json"),
        ("~/.cursor/rules/pstack-models.mdc", "~/.claude/rules/pstack-models.md"),
        ("~/.cursor/rules/*.mdc", "~/.claude/rules/*.md"),
        ("~/.cursor/projects/<slug>/agent-transcripts/",
         "~/.claude/projects/<slug>/"),
        ("~/.cursor/projects/", "~/.claude/projects/"),
        ("$HOME/.cursor/projects/", "$HOME/.claude/projects/"),
        (".cursor/rules/", ".claude/rules/"),
        ("`cursor-team-kit`", "an optional local helper"),
        ("cursor-team-kit", "an optional local helper"),
        ("`-mode` skill", "mode skill"),
        ("`create-skill`", "the built-in skill authoring command"),
        ("`deslop` skill", "comment-stripping pass"),
        ("/Users/you/", "~/"),
    )
    for old, new in replacements:
        text = text.replace(old, new)
    text = text.replace(".cursor/", ".claude/")
    if any(token in text for token in ("update_state", "SendToUser", "api2.cursor.sh/automations")):
        if "Skipped: this step needs a Cursor-only feature." not in text:
            text = text.replace(
                "\n---\n",
                "\n---\n\nSkipped: this step needs a Cursor-only feature.\n",
                1,
            )
    text = re.sub(
        r"(?m)^(.*\b(?:Bugbot|Automations)\b.*)$",
        lambda m: m.group(1) if "Skipped:" in m.group(1) else (
            m.group(1) + " Skipped: this step needs a Cursor-only feature."
            if re.search(r"\b(start|wait|configure|open|editor)\b", m.group(1), re.I)
            else m.group(1)
        ),
        text,
    )
    return text


def rewrite_readme_links(text: str, file_path: Path, pack_root: Path) -> str:
    def repl(m: re.Match[str]) -> str:
        label, target = m.group(1), m.group(2)
        if target.startswith(("http://", "https://", "mailto:")):
            return m.group(0)
        path, frag = (target.split("#", 1) + [""])[:2]
        if path.endswith("upstream-README.md") or not path.endswith("README.md"):
            return m.group(0)
        # poteto-help and the guide point at the plugin README, which this pack
        # stores as docs/upstream-README.md so the pack README can stay local.
        if path in {"README.md", "../README.md", "../../README.md"}:
            rel = os.path.relpath(pack_root / "docs" / "upstream-README.md",
                                  file_path.parent).replace(os.sep, "/")
            if frag:
                rel += "#" + frag
            return f"[{label}]({rel})"
        return m.group(0)

    return LINK.sub(repl, text)


def rewrite_relocated_readme(text: str) -> str:
    """docs/upstream-README.md sits one folder down from the plugin root."""
    def repl(m: re.Match[str]) -> str:
        label, target = m.group(1), m.group(2)
        if target.startswith(("http://", "https://", "mailto:", "#")):
            return m.group(0)
        path, frag = (target.split("#", 1) + [""])[:2]
        if path.startswith("./docs/"):
            path = "./" + path[len("./docs/"):]
        elif path.startswith("./"):
            path = "../" + path[2:]
        if frag:
            path += "#" + frag
        return f"[{label}]({path})"

    return LINK.sub(repl, text)


def rewrite_automation_links(text: str, commit: str) -> str:
    def repl(m: re.Match[str]) -> str:
        label, target = m.group(1), m.group(2)
        if "automations/" not in target or target.startswith(("http://", "https://")):
            return m.group(0)
        path = target.split("#", 1)[0]
        idx = path.find("automations/")
        rel = path[idx:]
        url = f"https://github.com/cursor/plugins/blob/{commit}/pstack/{rel}"
        return f"[{label}]({url})"

    return LINK.sub(repl, text)


def rewrite_text(text: str, names: list[str], new_name: str | None,
                 user_invoked: bool, file_path: Path, pack_root: Path,
                 commit: str, relocated_readme: bool = False) -> str:
    if new_name is not None:
        text = rewrite_frontmatter(text, new_name, user_invoked)
    text = rewrite_names(text, names)
    text = rewrite_cursor(text)
    if relocated_readme:
        text = rewrite_relocated_readme(text)
    text = rewrite_readme_links(text, file_path, pack_root)
    text = rewrite_automation_links(text, commit)
    if not text.endswith("\n"):
        text += "\n"
    return text


def is_text(path: Path) -> bool:
    return path.suffix.lower() in TEXT_SUFFIX or path.name in {"LICENSE", "Dockerfile"}


def copy_rewritten(src: Path, dest: Path, names: list[str], pack_root: Path,
                   commit: str, new_name: str | None = None,
                   user_invoked: bool = False, relocated_readme: bool = False) -> None:
    dest.parent.mkdir(parents=True, exist_ok=True)
    if src.is_dir():
        dest.mkdir(parents=True, exist_ok=True)
        for child in sorted(src.iterdir(), key=lambda p: p.name):
            copy_rewritten(child, dest / child.name, names, pack_root, commit)
        return
    if is_text(src):
        text = src.read_text(encoding="utf-8")
        dest.write_text(
            rewrite_text(text, names, new_name, user_invoked, dest, pack_root,
                         commit, relocated_readme),
            encoding="utf-8",
        )
        shutil.copystat(src, dest, follow_symlinks=True)
    else:
        shutil.copy2(src, dest)


def linked_docs(src: Path) -> list[Path]:
    """Docs reachable from poteto-help, plus files those docs link."""
    help_skill = src / "skills" / "poteto-help" / "SKILL.md"
    queue: list[Path] = []
    seen: set[Path] = set()

    def enqueue(path: Path) -> None:
        path = path.resolve()
        if path in seen or not path.exists():
            return
        try:
            path.relative_to(src.resolve())
        except ValueError:
            return
        seen.add(path)
        queue.append(path)

    if help_skill.is_file():
        for _, target in LINK.findall(help_skill.read_text(encoding="utf-8")):
            if target.startswith(("http://", "https://")):
                continue
            enqueue((help_skill.parent / target.split("#", 1)[0]))
    docs: list[Path] = []
    while queue:
        path = queue.pop(0)
        rel = path.relative_to(src.resolve())
        if rel.parts[0] == "docs" or rel.as_posix() == "README.md":
            docs.append(path)
            if path.is_file() and path.suffix.lower() == ".md":
                for _, target in LINK.findall(path.read_text(encoding="utf-8")):
                    if target.startswith(("http://", "https://")):
                        continue
                    enqueue(path.parent / target.split("#", 1)[0])
            elif path.is_dir():
                for child in sorted(path.rglob("*")):
                    enqueue(child)
    # Keep a stable unique list of files.
    files = []
    seen_files = set()
    for path in docs:
        if path.is_file() and path not in seen_files:
            seen_files.add(path)
            files.append(path)
        elif path.is_dir():
            for child in sorted(p for p in path.rglob("*") if p.is_file()):
                if child not in seen_files:
                    seen_files.add(child)
                    files.append(child)
    return files


def sync_tree(src: Path, pack: Path = PACK, commit: str | None = None) -> None:
    skills, agents = item_names(src)
    names = skills + agents
    commit = commit or load_lock()["commit"]
    staging = Path(tempfile.mkdtemp(prefix="pstack-sync-"))
    try:
        for skill in skills:
            new = prefixed(skill)
            dest = staging / "skills" / new
            copy_rewritten(src / "skills" / skill, dest, names, staging, commit)
            skill_md = dest / "SKILL.md"
            skill_md.write_text(
                rewrite_text(
                    (src / "skills" / skill / "SKILL.md").read_text(encoding="utf-8"),
                    names,
                    new,
                    skill in USER_INVOKED,
                    skill_md,
                    staging,
                    commit,
                ),
                encoding="utf-8",
            )
        (staging / "agents").mkdir(parents=True, exist_ok=True)
        for agent in agents:
            new = prefixed(agent)
            dest = staging / "agents" / f"{new}.md"
            copy_rewritten(
                src / "agents" / f"{agent}.md", dest, names, staging, commit,
                new_name=new, user_invoked=False,
            )
        license_src = src / "LICENSE"
        if license_src.is_file():
            shutil.copy2(license_src, staging / "LICENSE")
        for doc in linked_docs(src):
            rel = doc.relative_to(src)
            relocated = rel.as_posix() == "README.md"
            dest_rel = Path("docs/upstream-README.md") if relocated else rel
            dest = staging / dest_rel
            copy_rewritten(doc, dest, names, staging, commit, relocated_readme=relocated)
        pack.mkdir(parents=True, exist_ok=True)
        for name in GENERATED:
            target = pack / name
            staged = staging / name
            if target.is_dir():
                shutil.rmtree(target)
            elif target.is_file():
                target.unlink()
            if staged.is_dir():
                shutil.copytree(staged, target)
            elif staged.is_file():
                shutil.copy2(staged, target)
    finally:
        shutil.rmtree(staging, ignore_errors=True)


def cmd_sync(source: Path | None, update: bool) -> int:
    lock = load_lock()
    if update:
        latest = latest_upstream(lock)
        if latest["commit"] != lock["commit"] or latest["version"] != lock["version"]:
            write_lock(latest)
            lock = latest
            print(f"updated lock to {lock['version']} {lock['commit']}")
        else:
            print(f"already at {lock['version']} {lock['commit']}")
    tmp = None
    try:
        if source is None:
            tmp = Path(tempfile.mkdtemp(prefix="pstack-upstream-"))
            source = fetch_upstream(lock, tmp)
        else:
            source = source.resolve()
            if not (source / "skills").is_dir():
                raise Error(f"{source}: not a pstack tree")
        sync_tree(source, commit=lock["commit"])
        print(f"synced {lock['version']} {lock['commit']} -> {PACK}")
        return 0
    finally:
        if tmp is not None:
            shutil.rmtree(tmp, ignore_errors=True)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="sync_pstack.py", description=__doc__.splitlines()[0])
    parser.add_argument("--source", type=Path, help="local upstream pstack/ tree")
    parser.add_argument("--update", action="store_true", help="pin latest upstream pstack, then sync")
    args = parser.parse_args(argv)
    try:
        return cmd_sync(args.source, args.update)
    except (Error, OSError, json.JSONDecodeError, tarfile.TarError, tomllib.TOMLDecodeError) as e:
        print(f"ERROR {e}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
