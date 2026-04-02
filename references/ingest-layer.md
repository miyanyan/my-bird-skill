# Ingest Layer

`my-bird-skill` now has a unified ingest layer.

The top-level command is:

```powershell
uv run my-bird-skill ingest birds/pico/profile.yaml <source>
```

Chinese alias:

```powershell
uv run my-bird-skill 导入 birds/pico/profile.yaml <source>
```

## Purpose

The ingest layer normalizes different input types into one internal payload:

- `notes`
- `observations`
- optional profile sections such as `traits`, `routine`, and `health`

After normalization, every import path uses the same merge and render pipeline.

## Supported Kinds

- `auto`
- `notes`
- `text`
- `json`

## Auto Detection

When `--kind auto` is used:

- `.json` -> JSON import
- `.md` / `.markdown` -> notes import
- `.txt` -> try structured notes first, otherwise treat as plain text
- stdin or `--text` -> try JSON first if it starts with `{`, otherwise try notes structure, otherwise plain text

## Examples

Structured Markdown:

```powershell
uv run my-bird-skill ingest birds/pico/profile.yaml notes/pico.md
```

Plain text as notes:

```powershell
uv run my-bird-skill ingest birds/pico/profile.yaml --kind text --target notes --text "Pico gets louder near dusk."
```

Plain text as an observation:

```powershell
Get-Content extracted.txt | uv run my-bird-skill ingest birds/pico/profile.yaml --kind text --target observations --category vocalization
```

Structured JSON:

```powershell
uv run my-bird-skill ingest birds/pico/profile.yaml extracted.json
```

## Compatibility

These commands still work and now route through the same internal ingest pipeline:

- `import-notes`
- `import-text`
- `import-json`
