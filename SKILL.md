---
name: obsidian-sync
description: Save Codex conversation logs, selected answers, decisions, summaries, research notes, and implementation notes into the user's Obsidian vault as Markdown. Use when the user asks to sync, export, archive, save, or send Codex/ChatGPT/Codex session content to Obsidian, create Obsidian notes from the current conversation, or preserve project decisions outside the repository.
---

# Obsidian Sync

## Overview

Use this skill to turn the current Codex conversation or selected content into an Obsidian Markdown note without writing into the project repository. Prefer direct Markdown file creation in the user's vault; Obsidian will show the note automatically when opened or refreshed.

## Workflow

1. Confirm what to sync only if unclear: selected answer, full conversation summary, decision record, research note, or raw transcript.
2. Prefer a concise note over dumping the entire thread. Include:
   - short title
   - date
   - source conversation context
   - key decisions / action items
   - selected original excerpts when useful
3. Write the note using `scripts/write_obsidian_note.py`.
4. Report the created absolute file path.

## Vault Resolution

The script resolves the vault in this order:

1. `--vault /absolute/path`
2. `OBSIDIAN_VAULT_PATH`
3. `~/.codex/obsidian-sync.json` with `{"vault_path": "..."}`
4. Auto-detect a single folder containing `.obsidian` under common user locations

If multiple vaults are found, ask the user for the target vault path or set `OBSIDIAN_VAULT_PATH`.

## Quick Commands

Create a note from stdin:

```bash
python3 ~/.codex/skills/obsidian-sync/scripts/write_obsidian_note.py \
  --title "Codex Session Summary" \
  --project "PowerPath-AI" \
  --folder "AI/Codex Logs" \
  --stdin <<'EOF'
Markdown content here.
EOF
```

Use an explicit vault:

```bash
python3 ~/.codex/skills/obsidian-sync/scripts/write_obsidian_note.py \
  --vault "/Users/yuuu/Documents/Your Vault" \
  --title "AI Model Compliance Strategy" \
  --tags "codex,ai-compliance,powerpath" \
  --stdin
```

Configure a default vault for future runs:

```bash
python3 ~/.codex/skills/obsidian-sync/scripts/write_obsidian_note.py \
  --init-config "/Users/yuuu/Documents/Your Vault"
```

## Note Style

Use this shape unless the user requests raw transcript:

```markdown
# Clear Title

## Summary
3-6 bullets or short paragraphs.

## Decisions
- Decision: ...
- Rationale: ...

## Action Items
- ...

## Source Notes
Selected details from the conversation.
```

## Privacy

Do not include secrets, API keys, bearer tokens, database URLs with credentials, private health data, or full raw logs containing sensitive data unless the user explicitly asks and understands the risk. Prefer summarized decisions for long Codex sessions.
