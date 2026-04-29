#!/usr/bin/env python3
"""Write a Markdown note into an Obsidian vault.

This script is intentionally dependency-free so Codex can use it from any
workspace. It writes plain Markdown files; Obsidian discovers them naturally.
"""

from __future__ import annotations

import argparse
import datetime as dt
import json
import os
import re
import sys
from pathlib import Path
from typing import Iterable


CONFIG_PATH = Path.home() / ".codex" / "obsidian-sync.json"
DEFAULT_FOLDER = "AI/Codex Logs"
DEFAULT_TAGS = ["codex", "obsidian-sync"]


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Write Markdown into an Obsidian vault.")
    parser.add_argument("--vault", help="Absolute path to the Obsidian vault.")
    parser.add_argument("--folder", help=f"Folder inside the vault. Default: {DEFAULT_FOLDER!r}.")
    parser.add_argument("--title", help="Note title. Used as H1 and filename stem.")
    parser.add_argument("--project", help="Project or repository name for frontmatter.")
    parser.add_argument("--tags", help="Comma-separated tags. Default: codex,obsidian-sync.")
    parser.add_argument("--content-file", help="Read note body from this Markdown/text file.")
    parser.add_argument("--stdin", action="store_true", help="Read note body from stdin.")
    parser.add_argument("--dry-run", action="store_true", help="Print the target path without writing.")
    parser.add_argument(
        "--init-config",
        metavar="VAULT_PATH",
        help="Save a default vault path to ~/.codex/obsidian-sync.json and exit.",
    )
    return parser.parse_args()


def load_config() -> dict:
    if not CONFIG_PATH.exists():
        return {}
    try:
        return json.loads(CONFIG_PATH.read_text(encoding="utf-8"))
    except Exception:
        return {}


def save_config(vault_path: str) -> None:
    vault = Path(vault_path).expanduser().resolve()
    if not (vault / ".obsidian").is_dir():
        raise SystemExit(f"Not an Obsidian vault: {vault} (missing .obsidian)")
    CONFIG_PATH.parent.mkdir(parents=True, exist_ok=True)
    CONFIG_PATH.write_text(
        json.dumps({"vault_path": str(vault), "folder": DEFAULT_FOLDER}, indent=2) + "\n",
        encoding="utf-8",
    )
    print(f"Saved Obsidian sync config: {CONFIG_PATH}")


def candidate_roots() -> list[Path]:
    home = Path.home()
    one_drive = os.environ.get("OneDrive") or os.environ.get("ONEDRIVE")
    roots = [
        home / "Documents",
        home / "Desktop",
        home / "Obsidian",
        home / "Vaults",
        home / "Documents" / "Obsidian",
        home / "Documents" / "Obsidian Vaults",
        home / "OneDrive" / "Documents",
        home / "Dropbox",
        home / "Google Drive",
        home / "Library" / "Mobile Documents" / "iCloud~md~obsidian" / "Documents",
        home / "Library" / "Mobile Documents" / "iCloud~obsidian" / "Documents",
    ]
    if one_drive:
        roots.extend([Path(one_drive), Path(one_drive) / "Documents"])
    return [root for root in roots if root.exists()]


def find_vaults() -> list[Path]:
    vaults: list[Path] = []
    for root in candidate_roots():
        try:
            for obsidian_dir in root.rglob(".obsidian"):
                if obsidian_dir.is_dir():
                    vaults.append(obsidian_dir.parent.resolve())
        except (OSError, PermissionError):
            continue
    return sorted({str(path): path for path in vaults}.values(), key=lambda p: str(p))


def resolve_vault(args: argparse.Namespace, config: dict) -> Path:
    raw = args.vault or os.environ.get("OBSIDIAN_VAULT_PATH") or config.get("vault_path")
    if raw:
        vault = Path(raw).expanduser().resolve()
        if not (vault / ".obsidian").is_dir():
            raise SystemExit(f"Not an Obsidian vault: {vault} (missing .obsidian)")
        return vault

    vaults = find_vaults()
    if len(vaults) == 1:
        return vaults[0]
    if not vaults:
        raise SystemExit(
            "No Obsidian vault found. Pass --vault or set OBSIDIAN_VAULT_PATH, "
            "or run with --init-config /path/to/vault."
        )

    choices = "\n".join(f"  - {path}" for path in vaults[:20])
    raise SystemExit(
        "Multiple Obsidian vaults found. Pass --vault or set OBSIDIAN_VAULT_PATH:\n" + choices
    )


def safe_folder(folder: str) -> Path:
    parts = []
    for part in Path(folder).parts:
        if part in ("", ".", "..") or part == os.sep:
            continue
        parts.append(part)
    return Path(*parts) if parts else Path(DEFAULT_FOLDER)


def slugify(value: str, max_len: int = 80) -> str:
    value = value.strip().lower()
    value = re.sub(r"[^\w\s\u4e00-\u9fff-]", "", value)
    value = re.sub(r"[\s_]+", "-", value)
    value = value.strip("-")
    return (value[:max_len].strip("-") or "codex-note")


def parse_tags(raw: str | None) -> list[str]:
    if not raw:
        return DEFAULT_TAGS
    tags = []
    for item in raw.split(","):
        tag = item.strip().lstrip("#")
        if tag:
            tags.append(tag)
    return tags or DEFAULT_TAGS


def read_body(args: argparse.Namespace) -> str:
    if args.content_file:
        return Path(args.content_file).expanduser().read_text(encoding="utf-8")
    if args.stdin or not sys.stdin.isatty():
        return sys.stdin.read()
    raise SystemExit("No content supplied. Use --stdin or --content-file.")


def yaml_scalar(value: str) -> str:
    escaped = value.replace("\\", "\\\\").replace('"', '\\"')
    return f'"{escaped}"'


def build_frontmatter(title: str, args: argparse.Namespace, tags: Iterable[str]) -> str:
    now = dt.datetime.now().astimezone().isoformat(timespec="seconds")
    lines = [
        "---",
        "source: codex",
        f"created: {yaml_scalar(now)}",
        f"title: {yaml_scalar(title)}",
    ]
    if args.project:
        lines.append(f"project: {yaml_scalar(args.project)}")
    lines.append("tags:")
    for tag in tags:
        lines.append(f"  - {yaml_scalar(tag)}")
    lines.append("---")
    return "\n".join(lines) + "\n\n"


def unique_path(directory: Path, filename: str) -> Path:
    path = directory / filename
    if not path.exists():
        return path
    stem = path.stem
    suffix = path.suffix
    for index in range(2, 1000):
        candidate = directory / f"{stem}-{index}{suffix}"
        if not candidate.exists():
            return candidate
    raise SystemExit(f"Could not create a unique filename for {path}")


def main() -> int:
    args = parse_args()
    if args.init_config:
        save_config(args.init_config)
        return 0

    config = load_config()
    vault = resolve_vault(args, config)
    folder = args.folder or os.environ.get("OBSIDIAN_CODEX_LOG_DIR") or config.get("folder") or DEFAULT_FOLDER
    note_dir = vault / safe_folder(folder)

    timestamp = dt.datetime.now().strftime("%Y-%m-%d")
    title = args.title or f"Codex Sync {dt.datetime.now().strftime('%Y-%m-%d %H:%M')}"
    filename = f"{timestamp}-{slugify(title)}.md"
    target = unique_path(note_dir, filename)

    body = read_body(args).strip() + "\n"
    content = build_frontmatter(title, args, parse_tags(args.tags))
    content += f"# {title}\n\n{body}"

    if args.dry_run:
        print(target)
        return 0

    note_dir.mkdir(parents=True, exist_ok=True)
    target.write_text(content, encoding="utf-8")
    print(target)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
