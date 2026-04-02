# My Bird Skill

`my-bird-skill` is a Codex skill for building and maintaining a dossier for one household bird.

It helps with:

- bird persona summaries
- care instructions
- sitter handoff sheets
- behavior and observation logs

This repository root is the skill root.

## Install In Codex

Ask Codex to install it with `$skill-installer` from this GitHub repo:

```text
Use $skill-installer to install this skill from https://github.com/<owner>/<repo>
```

If the skill is stored in a subdirectory in another repo, specify the path too:

```text
Use $skill-installer to install this skill from GitHub repo <owner>/<repo> at path skills/my-bird-skill
```

After installing, restart Codex to pick up new skills.

## Use In Codex

After installation, invoke it naturally:

```text
$my-bird-skill Help me create a dossier for my bird Tuanzi.
$my-bird-skill Import this markdown into Pico's profile.
$my-bird-skill Add this as a new observation for Mochi.
$my-bird-skill Show me the current handover sheet.
```

Users should not need to run internal CLI commands manually.

## Repo Layout

- `SKILL.md`: skill behavior and routing rules
- `agents/openai.yaml`: Codex UI metadata
- `src/my_bird_skill/`: internal CLI and ingest pipeline
- `references/`: input format and workflow references
