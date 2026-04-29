# Obsidian Sync Skill for Codex

Save Codex conversation summaries, selected answers, decisions, research notes, and implementation notes directly into an Obsidian vault as Markdown.

This skill does not require an Obsidian API. Obsidian vaults are local folders, so the skill writes normal `.md` files into your vault. Open Obsidian and the notes appear automatically.

## What It Does

- Turns Codex conversations into clean Obsidian notes.
- Writes to a configurable vault folder, not into your project repository.
- Adds simple YAML frontmatter for search and organization.
- Supports explicit vault paths, environment variables, config files, and auto-detection.
- Works as a Codex skill or as a standalone Python script.
- Uses only Python standard library dependencies.

## Repository Layout

```text
obsidian-sync/
├── SKILL.md
├── README.md
├── LICENSE
├── agents/
│   └── openai.yaml
└── scripts/
    └── write_obsidian_note.py
```

## Install as a Codex Skill

Clone this repository into your Codex skills directory:

```bash
mkdir -p "${CODEX_HOME:-$HOME/.codex}/skills"
git clone https://github.com/YOUR_USERNAME/obsidian-sync.git \
  "${CODEX_HOME:-$HOME/.codex}/skills/obsidian-sync"
```

If you already cloned it somewhere else, symlink it:

```bash
mkdir -p "${CODEX_HOME:-$HOME/.codex}/skills"
ln -s /path/to/obsidian-sync "${CODEX_HOME:-$HOME/.codex}/skills/obsidian-sync"
```

Restart or refresh Codex so the new skill metadata is loaded.

## Configure Your Vault

The script resolves the vault in this order:

1. `--vault /absolute/path`
2. `OBSIDIAN_VAULT_PATH`
3. `~/.codex/obsidian-sync.json`
4. Auto-detect a single folder containing `.obsidian`

Recommended setup:

```bash
python3 "${CODEX_HOME:-$HOME/.codex}/skills/obsidian-sync/scripts/write_obsidian_note.py" \
  --init-config "/absolute/path/to/Your Obsidian Vault"
```

You can also use an environment variable:

```bash
export OBSIDIAN_VAULT_PATH="/absolute/path/to/Your Obsidian Vault"
```

Optional: set the default destination folder inside the vault:

```bash
export OBSIDIAN_CODEX_LOG_DIR="AI/Codex Logs"
```

## Use from Codex

Examples:

```text
$obsidian-sync Save this conversation as a concise Obsidian note.
```

```text
Use obsidian-sync to save the AI compliance strategy we just discussed.
```

```text
Sync only the final decision and action items to Obsidian.
```

By default, the skill should create a concise note, not a raw transcript, unless you explicitly ask for raw logs.

## Use as a Standalone Script

Create a note from standard input:

```bash
python3 ~/.codex/skills/obsidian-sync/scripts/write_obsidian_note.py \
  --title "Codex Session Summary" \
  --project "My Project" \
  --tags "codex,research,decision" \
  --stdin <<'EOF'
## Summary

We decided to keep the architecture simple for the first release.

## Action Items

- Add provider routing.
- Update the privacy policy.
EOF
```

Use an explicit vault:

```bash
python3 ~/.codex/skills/obsidian-sync/scripts/write_obsidian_note.py \
  --vault "/absolute/path/to/Your Vault" \
  --folder "AI/Codex Logs" \
  --title "Model Provider Strategy" \
  --stdin < note.md
```

Dry-run the target path without writing:

```bash
echo "test" | python3 ~/.codex/skills/obsidian-sync/scripts/write_obsidian_note.py \
  --title "Dry Run" \
  --stdin \
  --dry-run
```

## Output Format

Notes are written as Markdown with frontmatter:

```markdown
---
source: codex
created: "2026-04-29T10:13:13+08:00"
title: "AI Compliance Strategy"
project: "PowerPath-AI"
tags:
  - "codex"
  - "ai-compliance"
---

# AI Compliance Strategy

## Summary

...
```

## Privacy Guidance

Do not blindly export full raw conversations. Codex sessions can contain secrets, customer data, personal health information, API keys, database URLs, bearer tokens, or internal decisions.

Recommended default:

- Save concise summaries.
- Include decisions and action items.
- Include selected original excerpts only when useful.
- Remove secrets and private personal data before writing.
- Avoid exporting raw transcripts unless explicitly required.

## Global Notes

This repository should work anywhere Python 3 and a local Obsidian vault are available:

- macOS
- Linux
- Windows with Python 3
- iCloud Drive / OneDrive / Dropbox / local vault folders

Auto-detection is intentionally conservative. If it cannot find your vault or finds multiple vaults, pass `--vault` or set `OBSIDIAN_VAULT_PATH`.

## Troubleshooting

### `No Obsidian vault found`

Pass an explicit vault path:

```bash
python3 scripts/write_obsidian_note.py --vault "/path/to/vault" --title "Test" --stdin
```

Or initialize the config:

```bash
python3 scripts/write_obsidian_note.py --init-config "/path/to/vault"
```

### `Not an Obsidian vault`

The target folder must contain a `.obsidian` directory. Open the folder as an Obsidian vault first, or choose the correct vault root.

### The note was created but Obsidian does not show it

Check the path printed by the script. The note is usually under:

```text
AI/Codex Logs/
```

If Obsidian is open, refresh the file explorer or restart Obsidian.

## License

MIT
