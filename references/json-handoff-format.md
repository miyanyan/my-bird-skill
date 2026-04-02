# JSON Handoff Format

Use this format when another skill wants a stable machine-to-machine interface into `my-bird-skill`.

## Command

From a file:

```powershell
uv run my-bird-skill import-json birds/pico/profile.yaml extracted.json
```

From stdin:

```powershell
Get-Content extracted.json | uv run my-bird-skill import-json birds/pico/profile.yaml
```

## Supported Shape

The importer accepts either:

1. a top-level object with profile sections
2. a wrapper object under `bird_profile_import`

Example:

```json
{
  "bird_profile_import": {
    "profile": {
      "owner": "Lin",
      "home_name": "Little Pico",
      "preferred_language": "bilingual"
    },
    "traits": {
      "personality": ["curious", "gentle"],
      "favorite_foods": ["millet", "broccoli"],
      "stress_signals": ["sharp flock calls"]
    },
    "routine": {
      "wake_time": "07:45",
      "sleep_time": "20:15",
      "free_flight": "1 hour after dinner"
    },
    "care": {
      "handling_rules": ["offer hand first", "let Pico step up on his own"],
      "donts": ["do not chase", "do not grab suddenly"]
    },
    "health": {
      "watch_items": ["skips two meals", "breathing sounds different"]
    },
    "contacts": {
      "primary_name": "Lin",
      "primary_phone": "13800000000"
    },
    "notes": [
      "Gets louder near dusk."
    ],
    "observations": [
      {
        "date": "2026-04-02",
        "category": "vocalization",
        "summary": "Sharp calls near dusk",
        "details": "Quieted down after the room lights were dimmed.",
        "tags": ["dusk", "lights"]
      }
    ]
  }
}
```

## Merge Rules

- Empty scalar fields in `profile.yaml` are filled from JSON.
- List fields are appended and deduplicated.
- Observations are appended and deduplicated by `date + category + summary`.
- Existing hand-edited values are preserved by default.

## Supported Categories

For `observations[].category`, use:

- `vocalization`
- `feeding`
- `social`
- `environment`
- `health`
- `training`
- `other`

Chinese aliases such as `叫声` and `健康` are also accepted.
