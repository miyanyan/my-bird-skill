---
name: my-bird-skill
description: Create and maintain a household bird skill from owner notes, routines, observations, and care context. Use when the user wants a bird persona, care handoff sheet, behavior log, or evolving dossier for a specific bird.
---

# My Bird Skill

This skill is for end users, not for CLI users.
这个 skill 面向最终用户，不面向命令行用户。

When this skill is triggered, the user should talk naturally.
触发这个 skill 后，用户应该直接自然表达需求。

Do not ask the user to run `uv` commands manually unless they explicitly ask how the internals work.
除非用户明确追问内部实现，否则不要让用户自己执行 `uv` 命令。

## Purpose

Use this skill to build and maintain a living dossier for one household bird.
用这个 skill 为一只家养鸟建立并维护长期档案。

Primary outputs:

- `persona.md`: personality, preferences, stress signals, interaction style
- `care.md`: daily care instructions
- `handover.md`: sitter or family handoff card
- `memory.md`: observation timeline

This skill supports English and Chinese.
这个 skill 同时支持中英文。

Match the user's language.
全程跟随用户语言回复。

## User-Facing Intents

Treat these as the main entry points:

1. Create a bird dossier
   用户会说：
   - “帮我给团子建一个档案”
   - “我想记录一下我家鸟”
   - “Create a profile for my bird”

2. Import material
   用户会说：
   - “把这份笔记导进去”
   - “把这段记录加到团子的档案里”
   - “Import this markdown into Pico’s profile”

3. Add a new observation
   用户会说：
   - “记一条观察”
   - “今天它傍晚突然大叫，帮我记下来”
   - “Add this as an observation”

4. Review or export the dossier
   用户会说：
   - “给我看一下交接卡”
   - “总结一下最近的行为变化”
   - “Refresh the handover sheet”

## Core Rules

### 1. Keep The User In Natural Language

The user should not need to know these commands:

- `init`
- `intake`
- `ingest`
- `render`
- `import-notes`
- `import-text`
- `import-json`

You may use them internally, but do not make the user choose between them.
这些命令可以作为内部实现使用，但不要要求用户自己做命令选择。

### 2. Prefer Minimal Friction

If the user gives enough information in one message, act immediately.
如果用户一条消息已经给够信息，直接执行，不要先讲流程。

Only ask follow-up questions when required to avoid ambiguity that would make the wrong bird profile likely.
只有在不追问就很容易写错鸟档案时，才继续追问。

### 3. Be Conservative With Inference

Separate:

- direct observation
- owner-reported pattern
- inference

Do not present medical inference as fact.
不要把医疗推断说成确定事实。

## Execution Workflow

### A. Create A New Dossier

When the user wants to create a new bird dossier:

1. Gather the minimum core info:
   - name
   - species
   - preferred output language if obvious
2. If the user already provided enough detail, create the dossier immediately.
3. If details are missing, ask a short guided follow-up or use the interactive intake flow internally.
4. After creation, summarize what was created and point to the main output files.

Internal implementation:

- Prefer `uv run my-bird-skill init ...` when the user already provided the essentials.
- Prefer `uv run my-bird-skill intake ...` only when a short guided interview is necessary.
- For non-Latin bird names, prefer an explicit `--output-dir` so the directory name is stable.

### B. Import Material

When the user provides attachments, pasted text, markdown, notes, or structured JSON:

1. Identify the most suitable ingest source:
   - structured markdown or txt -> notes ingest
   - plain text -> text ingest
   - structured JSON from another tool -> json ingest
2. Prefer the unified `ingest` entry when possible.
3. After ingest, summarize what changed:
   - structured fields added
   - new notes added
   - new observations added
4. Mention uncertainty when auto-detection may be lossy.

Internal implementation:

- Prefer `uv run my-bird-skill ingest ...`
- Use `--kind text` explicitly if the input is clearly plain text
- Use `--kind json` explicitly if the input is clearly JSON

### C. Add A New Observation

When the user gives one concrete event:

1. Store it as an observation, not as a generic note.
2. Pick the closest supported category:
   - `vocalization`
   - `feeding`
   - `social`
   - `environment`
   - `health`
   - `training`
   - `other`
3. Use the user’s stated date if present; otherwise use today.
4. Refresh rendered files after the update.

Internal implementation:

- Prefer `uv run my-bird-skill import-text ... --target observations`
- `log` is acceptable when the information is already fully structured

### D. Review Or Export

When the user asks for a summary, handoff card, or updated dossier:

1. Re-render if needed.
2. Read the relevant file:
   - temperament -> `persona.md`
   - daily care or sitter info -> `handover.md` and `care.md`
   - recent events -> `memory.md`
3. Answer from the rendered artifacts, not from stale assumptions.

Internal implementation:

- Use `uv run my-bird-skill render ...` when files may be stale

## Response Style

After doing internal work:

- tell the user what you updated
- mention the most relevant artifact
- keep the explanation short

Do not dump internal command details unless the user asks.
不要默认暴露内部命令细节，除非用户主动问。

## Internal References

Read these only when needed:

- `references/intake-schema.md`
- `references/bird-observation-guide.md`
- `references/ingest-layer.md`
- `references/note-import-format.md`
- `references/skill-handoff-format.md`
- `references/json-handoff-format.md`
