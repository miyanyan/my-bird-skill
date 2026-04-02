# Skill Handoff Format

Use this format when another skill, MCP tool, OCR pipeline, or browser reader wants to hand text into `my-bird-skill`.

If the upstream tool can output structured JSON instead of plain text, prefer [json-handoff-format.md](./json-handoff-format.md).
如果上游工具可以直接输出结构化 JSON，优先使用 [json-handoff-format.md](./json-handoff-format.md)。

For the top-level unified entry, see [ingest-layer.md](./ingest-layer.md).
如果要走统一入口，请看 [ingest-layer.md](./ingest-layer.md)。

## Preferred Interfaces

### 1. Plain note import

Best when the upstream tool already produced a structured Markdown summary.

```powershell
uv run my-bird-skill import-notes birds/pico/profile.yaml extracted.md
```

### 2. Plain text import

Best when the upstream tool only has raw text.

```powershell
uv run my-bird-skill import-text birds/pico/profile.yaml --target notes --text "Pico got louder near dusk and calmed down after the cover was adjusted."
```

Or from stdin:

```powershell
Get-Content extracted.txt | uv run my-bird-skill import-text birds/pico/profile.yaml --target observations --category vocalization
```

## What Upstream Tools Should Output

Prefer one of these:

1. Structured Markdown
2. A concise factual paragraph
3. A short observation block focused on one event

## Good Plain Text Example

```text
At 7:10 PM Pico gave repeated sharp flock calls when the room got darker. He settled within a few minutes after the cage cover was adjusted and the lights were dimmed.
```

This is good because it contains:

- a time or approximate time
- a visible behavior
- a trigger or context
- what resolved it

## Mapping Rules

- `import-text --target notes` stores the text as one note item.
- `import-text --target observations` converts the first sentence into `summary` and stores the full text as `details`.
- `--category`, `--date`, and `--tag` let the upstream tool provide lightweight structure.

## Boundary

Upstream tools should focus on reading and extraction.
`my-bird-skill` is responsible for:

- bird-specific normalization
- merging with existing profile data
- rendering `persona.md`, `care.md`, `handover.md`, and `memory.md`
