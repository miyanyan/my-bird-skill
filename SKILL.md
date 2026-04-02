---
name: my-bird-skill
description: Create and maintain a household bird skill from owner notes, routines, observations, and care context. Use when the user wants a bird persona, care handoff sheet, behavior log, or evolving dossier for a specific bird.
---

# My Bird Skill

This skill is designed for both English and Chinese users.
这个 skill 同时面向英文和中文用户。

## Overview

Use this skill to turn one household bird's details into a durable working dossier.
这个 skill 用来把一只家养鸟的资料整理成可持续维护的档案。

The core outputs are:
核心输出包括：

- `persona.md`: the bird's individual temperament, likes, stress signals, and interaction style
- `care.md`: daily routine, handling constraints, food, habitat, and health watch items
- `handover.md`: a sitter-friendly brief for family, pet sitters, or short-term caretakers
- `memory.md`: a running observation timeline that captures behavior changes over time

This skill is for individualized bird support, not generic bird advice.
这个 skill 做的是个体化支持，不是泛化养鸟百科。

Treat owner observations as the primary signal and keep medical claims conservative.
请把主人的长期观察当成首要依据，并对医疗相关结论保持克制。

## When To Use It

Use this skill when the user wants to:
当用户需要以下结果时使用：

- build a living profile for one bird
- organize care notes before travel, boarding, or handoff
- summarize recurring behavior patterns from daily observations
- keep an evolving log of routines, triggers, favorite activities, and warning signs

Do not use this skill to diagnose disease or replace an avian vet.
不要用它做疾病诊断，也不要代替鸟类专科兽医。

Escalate medical uncertainty into observations, risk notes, and questions to ask a clinician.
遇到不确定的健康问题，请转化为观察事实、风险提示和就诊时要问的问题。

## Workflow

### 1. Gather Only Bird-Specific Inputs

Collect the minimum high-signal facts:
先收集这些高信号信息：

- identity: name, species, breed or mutation if known, sex or pronouns if relevant
- routine: wake time, sleep time, meals, free-flight time, training, bathing
- temperament: favorite foods, favorite activities, comfort signals, stress signals
- care constraints: handling rules, do/do-not rules, known triggers, habitat notes
- health context: medications, allergies, watch items, clinic details, emergency notes
- timeline: observation snippets with dates and short summaries

If needed, read [references/intake-schema.md](./references/intake-schema.md) for the recommended profile structure.
如果需要字段说明，请看 [references/intake-schema.md](./references/intake-schema.md)。

### 2. Separate Observation From Inference

Keep three levels distinct:
始终区分三层信息：

- observed: "paces when vacuum turns on"
- owner-reported pattern: "usually screams near dusk if covered late"
- inference: "likely overstimulated by noise"

Never present inference as certainty.
不要把推断写成确定事实。

For behavior framing and safety boundaries, read [references/bird-observation-guide.md](./references/bird-observation-guide.md).
行为描述和安全边界请参考 [references/bird-observation-guide.md](./references/bird-observation-guide.md)。

### 3. Maintain Structured Source Data

Prefer the structured workflow:

```powershell
uv run my-bird-skill init --name "Pico" --species "cockatiel"
uv run my-bird-skill render birds/pico/profile.yaml
uv run my-bird-skill log birds/pico/profile.yaml --category vocalization --summary "Loud flock calls after owner left room" --render
```

The recommended import entry is now `ingest`:
现在推荐优先使用统一入口 `ingest`：

```powershell
uv run my-bird-skill ingest birds/pico/profile.yaml notes/pico.md
uv run my-bird-skill 导入 birds/pico/profile.yaml extracted.json
```

If you do not want to edit YAML manually, use guided intake:
如果你不想手动编辑 YAML，可以直接使用问答录入：

```powershell
uv run my-bird-skill intake --prompt-language en --language bilingual
uv run my-bird-skill 问答 --prompt-language zh --language zh
```

If you already have owner notes, import them from Markdown or TXT:
如果你已经有主人笔记，可以直接从 Markdown 或 TXT 导入：

```powershell
uv run my-bird-skill import-notes birds/pico/profile.yaml notes/pico.md
uv run my-bird-skill 导入笔记 birds/pico/profile.yaml notes/pico.md
```

If another skill already extracted plain text, import that directly:
如果其他 skill 已经把内容提取成纯文本，也可以直接导入：

```powershell
uv run my-bird-skill import-text birds/pico/profile.yaml --target notes --text "Pico got louder near dusk and calmed down after the cover was adjusted."
Get-Content extracted.txt | uv run my-bird-skill import-text birds/pico/profile.yaml --target observations --category vocalization
```

If another skill can emit structured JSON, use the machine-friendly import path:
如果其他 skill 能输出结构化 JSON，优先使用机器接口：

```powershell
uv run my-bird-skill import-json birds/pico/profile.yaml extracted.json
Get-Content extracted.json | uv run my-bird-skill import-json birds/pico/profile.yaml
```

Chinese users can use the same CLI with localized commands and categories:
中文用户也可以直接用中文命令和分类：

```powershell
uv run my-bird-skill 初始化 --name "团子" --species "虎皮鹦鹉" --language zh --output-dir birds/tuanzi
uv run my-bird-skill 生成 birds/tuanzi/profile.yaml
uv run my-bird-skill 记录 birds/tuanzi/profile.yaml --category 叫声 --summary "傍晚突然连续鸣叫" --render
```

`init` creates a starter `profile.yaml`, `render` turns that file into Markdown artifacts, `log` appends one dated observation, and `intake` walks through a short interview before creating the same files.
`init` 会创建 `profile.yaml`，`render` 会重新生成 Markdown 档案，`log` 会追加一条观察，`intake`/`问答` 会通过简短问答直接生成同样的档案文件。

When using non-Latin bird names, prefer `--output-dir` if you want a predictable folder name.
如果鸟名不是拉丁字母，想要稳定目录名时请优先显式传 `--output-dir`。

### 4. Deliver The Right Artifact

Choose the artifact based on the user task:
根据需求选择输出：

- personality or "what is this bird like" -> `persona.md`
- care instructions or owner handoff -> `care.md` and `handover.md`
- trend review or "what changed lately" -> `memory.md`
- general bird overview -> all four artifacts together

## Resource Guide

- `references/intake-schema.md`: field-by-field intake schema and what to capture
- `references/bird-observation-guide.md`: bird behavior framing, signal categories, and safety boundaries
- `references/ingest-layer.md`: unified ingest contract and auto-detection rules
- `references/note-import-format.md`: recommended Markdown format for importing owner notes
- `references/skill-handoff-format.md`: handoff contract for other skills that already extracted text
- `references/json-handoff-format.md`: stable JSON schema for machine-to-machine import
- `src/my_bird_skill/`: Python CLI used for profile scaffolding, updates, and rendering

Language options:

- `bilingual`: headings are rendered in English and Chinese together
- `en`: English-only output
- `zh`: Chinese-only output
