# Note Import Format

The first importer version supports `.md`, `.markdown`, and `.txt`.
第一版导入器支持 `.md`、`.markdown` 和 `.txt`。

It works best with structured Markdown notes that use headings plus `Field: value`.
最推荐使用带标题和 `字段: 值` 的结构化 Markdown。

## Recommended Structure

```md
# Bird Notes

## Profile
Name: Pico
Species: Cockatiel
Breed: Pearl
Owner: Lin
Language: bilingual

## Traits
Personality: curious, gentle
Favorite foods: millet, broccoli
Comfort signals: beak grinding, half-closed eyes
Stress signals: crest up, sharp flock calls

## Routine
Wake time: 07:30
Sleep time: 20:30
Meals: seed mix in the morning, pellets at night
Free flight: 1 hour after dinner

## Care
Handling rules: offer hand first, let the bird step up by itself
Donts: do not chase, do not grab suddenly

## Health
Watch items: skips two meals, breathing sounds different

## Contacts
Primary name: Lin
Primary phone: 13800000000

## Notes
- Loves shoulder time.
- Gets louder near dusk.

## Observations
Date: 2026-04-02
Category: vocalization
Summary: Sharp calls near dusk
Details: Quieted down after the room lights were dimmed.
Tags: dusk, lights

Date: 2026-04-03
Category: feeding
Summary: Ate less than usual at breakfast
Details: Normal appetite returned in the evening.
Tags: appetite
```

## Supported Sections

- `Profile` / `基本信息`
- `Traits` / `性格`
- `Routine` / `作息`
- `Care` / `照护`
- `Health` / `健康`
- `Contacts` / `联系人`
- `Notes` / `备注`
- `Observations` / `观察`

## Merge Rules

- Empty scalar fields in `profile.yaml` are filled from notes.
- List fields are appended and deduplicated.
- Observations are appended and deduplicated by `date + category + summary`.
- Existing hand-edited values are preserved by default.

## Commands

```powershell
uv run my-bird-skill import-notes birds/pico/profile.yaml notes/pico.md
uv run my-bird-skill 导入笔记 birds/pico/profile.yaml notes/pico.md
```
