# Intake Schema

This schema is bilingual-friendly.
字段键名保持英文，便于程序处理；填写内容可以是中文、英文或混合。

You can either edit the YAML directly or start with the guided CLI:
你可以直接编辑 YAML，也可以先用问答命令生成初稿：

```powershell
uv run my-bird-skill intake --prompt-language en --language bilingual
uv run my-bird-skill 问答 --prompt-language zh --language zh
```

If you already keep notes in Markdown, see [note-import-format.md](./note-import-format.md).
如果你已经在用 Markdown 记笔记，请看 [note-import-format.md](./note-import-format.md)。

If another tool already extracted text for you, see [skill-handoff-format.md](./skill-handoff-format.md).
如果其他工具已经帮你提取成文本，请看 [skill-handoff-format.md](./skill-handoff-format.md)。

Use this schema when creating or updating a single bird profile.

## Core Fields

```yaml
schema_version: 1
profile:
  name: ""
  slug: ""
  species: ""
  breed: ""
  pronouns: ""
  hatch_date: ""
  adopted_on: ""
  home_name: ""
  owner: ""
  preferred_language: "bilingual"
traits:
  personality: []
  favorite_foods: []
  favorite_activities: []
  comfort_signals: []
  stress_signals: []
routine:
  wake_time: ""
  sleep_time: ""
  meals: []
  free_flight: ""
  training: ""
  bathing: ""
care:
  handling_rules: []
  dos: []
  donts: []
  habitat_notes: []
  cleaning_schedule: []
health:
  vet_clinic: ""
  vet_contact: ""
  allergies: []
  medications: []
  watch_items: []
  emergency_notes: []
contacts:
  primary_name: ""
  primary_phone: ""
  backup_name: ""
  backup_phone: ""
notes: []
observations:
  - date: "2026-04-02"
    category: "vocalization"
    summary: "Short flock calls at dusk"
    details: "Settled after owner uncovered cage and dimmed the room."
    tags: ["evening", "routine"]
```

## Capture Priorities

Collect these first:
优先填写这些：

1. handling limits and bite or fear triggers
2. sleep schedule and cover routine
3. normal eating and drinking behavior
4. known stress signals and what usually resolves them
5. current medication, watch items, and emergency contacts

Capture these second:
第二优先级：

- favorite foods and enrichment
- bath preferences
- voice habits or mimic phrases
- social behavior around strangers, children, other pets, and mirrors

## Observation Rules

- Prefer one concrete event per observation.
- Keep summaries short and factual.
- Put interpretation in `details`, not `summary`.
- Add tags only when they help later grouping, such as `dusk`, `visitor`, `vacuum`, or `free-flight`.
- 内容可以直接写中文，例如 `怕陌生人靠近`、`晚饭后更活跃`。

## Output Mapping

- `profile` + `traits` -> `persona.md`
- `routine` + `care` + `health` + `contacts` -> `care.md` and `handover.md`
- `observations` + `notes` -> `memory.md`

## Language

- `preferred_language: bilingual` -> bilingual output
- `preferred_language: en` -> English output
- `preferred_language: zh` -> Chinese output
