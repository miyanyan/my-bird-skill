from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
from copy import deepcopy
from datetime import date, datetime, timezone
from pathlib import Path
from typing import Any

import yaml

DEFAULT_ROOT = Path("birds")
DEFAULT_PROFILE_NAME = "profile.yaml"
OBSERVATION_CATEGORIES = (
    "vocalization",
    "feeding",
    "social",
    "environment",
    "health",
    "training",
    "other",
)
SUPPORTED_LANGUAGES = ("bilingual", "en", "zh")
INGEST_KINDS = ("auto", "notes", "text", "json")
COMMAND_ALIASES = {
    "ingest": "ingest",
    "intake": "intake",
    "import-notes": "import-notes",
    "import-text": "import-text",
    "import-json": "import-json",
    "初始化": "init",
    "建立": "init",
    "生成": "render",
    "渲染": "render",
    "更新": "render",
    "记录": "log",
    "日志": "log",
    "录入": "intake",
    "问答": "intake",
    "导入": "ingest",
    "统一导入": "ingest",
    "导入笔记": "import-notes",
    "导入文本": "import-text",
    "文本导入": "import-text",
    "导入JSON": "import-json",
    "json导入": "import-json",
}
CATEGORY_ALIASES = {
    "vocalization": "vocalization",
    "叫声": "vocalization",
    "鸣叫": "vocalization",
    "feeding": "feeding",
    "饮食": "feeding",
    "进食": "feeding",
    "social": "social",
    "社交": "social",
    "互动": "social",
    "environment": "environment",
    "环境": "environment",
    "health": "health",
    "健康": "health",
    "medical": "health",
    "training": "training",
    "训练": "training",
    "other": "other",
    "其他": "other",
}
TEXT = {
    "en": {
        "persona_title": "Persona",
        "care_title": "Care",
        "handover_title": "Handover",
        "memory_title": "Memory",
        "species": "Species",
        "breed": "Breed or mutation",
        "pronouns": "Pronouns or sex note",
        "home_name": "Home name",
        "owner": "Owner",
        "personality": "Personality",
        "favorite_foods": "Favorite Foods",
        "favorite_activities": "Favorite Activities",
        "comfort_signals": "Comfort Signals",
        "stress_signals": "Stress Signals",
        "owner_notes": "Owner Notes",
        "daily_routine": "Daily Routine",
        "wake_time": "Wake time",
        "sleep_time": "Sleep time",
        "free_flight": "Free-flight",
        "training": "Training",
        "bathing": "Bathing",
        "meals": "Meals",
        "handling_rules": "Handling Rules",
        "dos": "Do",
        "donts": "Do Not",
        "habitat_notes": "Habitat Notes",
        "cleaning_schedule": "Cleaning Schedule",
        "allergies": "Allergies",
        "medications": "Medications",
        "watch_items": "Watch Items",
        "emergency_notes": "Emergency Notes",
        "contacts": "Contacts",
        "primary": "Primary",
        "backup": "Backup",
        "vet_clinic": "Vet clinic",
        "vet_contact": "Vet contact",
        "temperament_summary": "Temperament summary",
        "before_interact": "Before You Interact",
        "schedule": "Schedule",
        "hard_no": "Hard No",
        "watch_closely": "Watch Closely",
        "vet": "Vet",
        "summary": "Summary",
        "details": "Details",
        "tags": "Tags",
        "not_recorded": "Not recorded",
        "not_recorded_yet": "Not recorded yet.",
        "not_specified": "Not specified",
        "unknown_or_mixed": "Unknown or mixed",
        "none": "None",
        "no_observations": "No observations recorded yet.",
        "default_interaction_rule": "Ask the owner to confirm handling preferences first.",
    },
    "zh": {
        "persona_title": "个体画像",
        "care_title": "照护说明",
        "handover_title": "交接卡",
        "memory_title": "观察日志",
        "species": "物种",
        "breed": "品种或变异",
        "pronouns": "性别或称呼说明",
        "home_name": "家中昵称",
        "owner": "主人",
        "personality": "性格特点",
        "favorite_foods": "喜欢的食物",
        "favorite_activities": "喜欢的活动",
        "comfort_signals": "放松信号",
        "stress_signals": "压力信号",
        "owner_notes": "主人备注",
        "daily_routine": "日常作息",
        "wake_time": "起床时间",
        "sleep_time": "睡觉时间",
        "free_flight": "放风安排",
        "training": "训练安排",
        "bathing": "洗澡习惯",
        "meals": "饮食安排",
        "handling_rules": "接触规则",
        "dos": "建议这样做",
        "donts": "不要这样做",
        "habitat_notes": "环境说明",
        "cleaning_schedule": "清洁安排",
        "allergies": "过敏或禁忌",
        "medications": "用药情况",
        "watch_items": "重点观察项",
        "emergency_notes": "紧急说明",
        "contacts": "联系人",
        "primary": "主要联系人",
        "backup": "备用联系人",
        "vet_clinic": "医院",
        "vet_contact": "医生或医院联系方式",
        "temperament_summary": "性格摘要",
        "before_interact": "互动前先看",
        "schedule": "作息安排",
        "hard_no": "明确禁忌",
        "watch_closely": "重点留意",
        "vet": "医院",
        "summary": "摘要",
        "details": "详情",
        "tags": "标签",
        "not_recorded": "未填写",
        "not_recorded_yet": "暂未记录。",
        "not_specified": "未说明",
        "unknown_or_mixed": "未知或混合",
        "none": "无",
        "no_observations": "暂时还没有观察记录。",
        "default_interaction_rule": "第一次接触前先向主人确认上手和互动方式。",
    },
}
PROMPTS = {
    "intro": {
        "en": "Guided intake for one household bird. Press Enter to skip optional questions.",
        "zh": "开始为一只家养鸟做问答录入。可选问题直接回车跳过。",
    },
    "name": {"en": "Bird name", "zh": "鸟的名字"},
    "species": {"en": "Species", "zh": "物种"},
    "breed": {"en": "Breed or mutation", "zh": "品种或变异"},
    "language": {"en": "Output language (bilingual/en/zh)", "zh": "输出语言（bilingual/en/zh）"},
    "owner": {"en": "Owner name", "zh": "主人名字"},
    "home_name": {"en": "Home nickname", "zh": "家中昵称"},
    "personality": {"en": "Personality tags (comma-separated)", "zh": "性格标签（用逗号分隔）"},
    "favorite_foods": {"en": "Favorite foods (comma-separated)", "zh": "喜欢的食物（用逗号分隔）"},
    "favorite_activities": {"en": "Favorite activities (comma-separated)", "zh": "喜欢的活动（用逗号分隔）"},
    "comfort_signals": {"en": "Comfort signals (comma-separated)", "zh": "放松信号（用逗号分隔）"},
    "stress_signals": {"en": "Stress signals (comma-separated)", "zh": "压力信号（用逗号分隔）"},
    "wake_time": {"en": "Wake time", "zh": "起床时间"},
    "sleep_time": {"en": "Sleep time", "zh": "睡觉时间"},
    "meals": {"en": "Meals or food routine (comma-separated)", "zh": "饮食安排（用逗号分隔）"},
    "free_flight": {"en": "Free-flight routine", "zh": "放风安排"},
    "handling_rules": {"en": "Handling rules (comma-separated)", "zh": "接触规则（用逗号分隔）"},
    "donts": {"en": "Hard no or do-not rules (comma-separated)", "zh": "明确禁忌（用逗号分隔）"},
    "watch_items": {"en": "Health watch items (comma-separated)", "zh": "重点观察项（用逗号分隔）"},
    "primary_name": {"en": "Primary contact name", "zh": "主要联系人姓名"},
    "primary_phone": {"en": "Primary contact phone", "zh": "主要联系人电话"},
}
SECTION_ALIASES = {
    "profile": "profile",
    "basic": "profile",
    "基本信息": "profile",
    "档案": "profile",
    "traits": "traits",
    "persona": "traits",
    "个体画像": "traits",
    "性格": "traits",
    "喜好": "traits",
    "routine": "routine",
    "schedule": "routine",
    "作息": "routine",
    "日常": "routine",
    "care": "care",
    "照护": "care",
    "交接": "care",
    "health": "health",
    "medical": "health",
    "健康": "health",
    "contacts": "contacts",
    "contact": "contacts",
    "联系人": "contacts",
    "notes": "notes",
    "备注": "notes",
    "observations": "observations",
    "observation": "observations",
    "日志": "observations",
    "观察": "observations",
}
FIELD_ALIASES = {
    "name": ("profile", "name"),
    "名字": ("profile", "name"),
    "bird name": ("profile", "name"),
    "species": ("profile", "species"),
    "物种": ("profile", "species"),
    "breed": ("profile", "breed"),
    "mutation": ("profile", "breed"),
    "品种": ("profile", "breed"),
    "变异": ("profile", "breed"),
    "pronouns": ("profile", "pronouns"),
    "sex": ("profile", "pronouns"),
    "性别": ("profile", "pronouns"),
    "home name": ("profile", "home_name"),
    "昵称": ("profile", "home_name"),
    "home_name": ("profile", "home_name"),
    "owner": ("profile", "owner"),
    "主人": ("profile", "owner"),
    "preferred_language": ("profile", "preferred_language"),
    "language": ("profile", "preferred_language"),
    "输出语言": ("profile", "preferred_language"),
    "personality": ("traits", "personality"),
    "性格标签": ("traits", "personality"),
    "favorite foods": ("traits", "favorite_foods"),
    "favorite_foods": ("traits", "favorite_foods"),
    "喜欢的食物": ("traits", "favorite_foods"),
    "favorite activities": ("traits", "favorite_activities"),
    "favorite_activities": ("traits", "favorite_activities"),
    "喜欢的活动": ("traits", "favorite_activities"),
    "comfort signals": ("traits", "comfort_signals"),
    "comfort_signals": ("traits", "comfort_signals"),
    "放松信号": ("traits", "comfort_signals"),
    "stress signals": ("traits", "stress_signals"),
    "stress_signals": ("traits", "stress_signals"),
    "压力信号": ("traits", "stress_signals"),
    "wake time": ("routine", "wake_time"),
    "wake_time": ("routine", "wake_time"),
    "起床时间": ("routine", "wake_time"),
    "sleep time": ("routine", "sleep_time"),
    "sleep_time": ("routine", "sleep_time"),
    "睡觉时间": ("routine", "sleep_time"),
    "meals": ("routine", "meals"),
    "饮食安排": ("routine", "meals"),
    "free flight": ("routine", "free_flight"),
    "free_flight": ("routine", "free_flight"),
    "放风安排": ("routine", "free_flight"),
    "training": ("routine", "training"),
    "训练安排": ("routine", "training"),
    "bathing": ("routine", "bathing"),
    "洗澡习惯": ("routine", "bathing"),
    "handling rules": ("care", "handling_rules"),
    "handling_rules": ("care", "handling_rules"),
    "接触规则": ("care", "handling_rules"),
    "dos": ("care", "dos"),
    "建议这样做": ("care", "dos"),
    "donts": ("care", "donts"),
    "禁忌": ("care", "donts"),
    "不要这样做": ("care", "donts"),
    "habitat notes": ("care", "habitat_notes"),
    "habitat_notes": ("care", "habitat_notes"),
    "环境说明": ("care", "habitat_notes"),
    "cleaning schedule": ("care", "cleaning_schedule"),
    "cleaning_schedule": ("care", "cleaning_schedule"),
    "清洁安排": ("care", "cleaning_schedule"),
    "vet clinic": ("health", "vet_clinic"),
    "vet_clinic": ("health", "vet_clinic"),
    "医院": ("health", "vet_clinic"),
    "vet contact": ("health", "vet_contact"),
    "vet_contact": ("health", "vet_contact"),
    "医生联系方式": ("health", "vet_contact"),
    "allergies": ("health", "allergies"),
    "过敏": ("health", "allergies"),
    "medications": ("health", "medications"),
    "用药情况": ("health", "medications"),
    "watch items": ("health", "watch_items"),
    "watch_items": ("health", "watch_items"),
    "重点观察项": ("health", "watch_items"),
    "emergency notes": ("health", "emergency_notes"),
    "emergency_notes": ("health", "emergency_notes"),
    "紧急说明": ("health", "emergency_notes"),
    "primary name": ("contacts", "primary_name"),
    "primary_name": ("contacts", "primary_name"),
    "主要联系人姓名": ("contacts", "primary_name"),
    "primary phone": ("contacts", "primary_phone"),
    "primary_phone": ("contacts", "primary_phone"),
    "主要联系人电话": ("contacts", "primary_phone"),
    "backup name": ("contacts", "backup_name"),
    "backup_name": ("contacts", "backup_name"),
    "备用联系人姓名": ("contacts", "backup_name"),
    "backup phone": ("contacts", "backup_phone"),
    "backup_phone": ("contacts", "backup_phone"),
    "备用联系人电话": ("contacts", "backup_phone"),
}
LIST_FIELDS = {
    ("traits", "personality"),
    ("traits", "favorite_foods"),
    ("traits", "favorite_activities"),
    ("traits", "comfort_signals"),
    ("traits", "stress_signals"),
    ("routine", "meals"),
    ("care", "handling_rules"),
    ("care", "dos"),
    ("care", "donts"),
    ("care", "habitat_notes"),
    ("care", "cleaning_schedule"),
    ("health", "allergies"),
    ("health", "medications"),
    ("health", "watch_items"),
    ("health", "emergency_notes"),
}


def slugify(text: str) -> str:
    text = sanitize_text(text)
    slug = re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")
    if slug:
        return slug
    digest = hashlib.sha1(text.encode("utf-8")).hexdigest()[:8]
    return f"bird-{digest}"


def utc_timestamp() -> str:
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat()


def iso_today() -> str:
    return date.today().isoformat()


def translate(language: str, key: str) -> str:
    if language == "bilingual":
        return f"{TEXT['en'][key]} / {TEXT['zh'][key]}"
    return TEXT[language][key]


def normalize_list(value: Any) -> list[str]:
    if value is None:
        return []
    if isinstance(value, list):
        return [sanitize_text(str(item)) for item in value if sanitize_text(str(item))]
    if isinstance(value, str) and value.strip():
        return [sanitize_text(value)]
    return []


def split_items(value: str) -> list[str]:
    parts = re.split(r"[,\uFF0C;\uFF1B]\s*", value.strip())
    return [sanitize_text(part) for part in parts if sanitize_text(part)]


def sanitize_text(value: str) -> str:
    return value.encode("utf-8", "surrogatepass").decode("utf-8", "replace").strip()


def ensure_dict(value: Any) -> dict[str, Any]:
    if isinstance(value, dict):
        return value
    return {}


def write_yaml(path: Path, data: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(
        yaml.safe_dump(data, sort_keys=False, allow_unicode=True),
        encoding="utf-8",
    )


def load_yaml(path: Path) -> dict[str, Any]:
    if not path.exists():
        raise FileNotFoundError(f"Profile file not found: {path}")
    data = yaml.safe_load(path.read_text(encoding="utf-8")) or {}
    if not isinstance(data, dict):
        raise ValueError("Profile YAML must contain a top-level mapping.")
    return data


def default_profile(name: str, species: str, breed: str = "") -> dict[str, Any]:
    slug = slugify(name)
    return {
        "schema_version": 1,
        "profile": {
            "name": name,
            "slug": slug,
            "species": species,
            "breed": breed,
            "pronouns": "",
            "hatch_date": "",
            "adopted_on": "",
            "home_name": "",
            "owner": "",
            "preferred_language": "bilingual",
        },
        "traits": {
            "personality": [],
            "favorite_foods": [],
            "favorite_activities": [],
            "comfort_signals": [],
            "stress_signals": [],
        },
        "routine": {
            "wake_time": "",
            "sleep_time": "",
            "meals": [],
            "free_flight": "",
            "training": "",
            "bathing": "",
        },
        "care": {
            "handling_rules": [],
            "dos": [],
            "donts": [],
            "habitat_notes": [],
            "cleaning_schedule": [],
        },
        "health": {
            "vet_clinic": "",
            "vet_contact": "",
            "allergies": [],
            "medications": [],
            "watch_items": [],
            "emergency_notes": [],
        },
        "contacts": {
            "primary_name": "",
            "primary_phone": "",
            "backup_name": "",
            "backup_phone": "",
        },
        "notes": [],
        "observations": [],
    }


def profile_summary(data: dict[str, Any]) -> dict[str, Any]:
    profile = ensure_dict(data.get("profile"))
    traits = ensure_dict(data.get("traits"))
    observations = data.get("observations") if isinstance(data.get("observations"), list) else []
    return {
        "slug": profile.get("slug") or slugify(str(profile.get("name", "bird"))),
        "name": profile.get("name", ""),
        "species": profile.get("species", ""),
        "breed": profile.get("breed", ""),
        "personality_count": len(normalize_list(traits.get("personality"))),
        "observation_count": len(observations),
        "generated_at": utc_timestamp(),
    }


def merge_profile_defaults(data: dict[str, Any]) -> dict[str, Any]:
    profile = ensure_dict(data.get("profile"))
    name = str(profile.get("name") or "Bird")
    species = str(profile.get("species") or "bird")
    breed = str(profile.get("breed") or "")
    merged = default_profile(name=name, species=species, breed=breed)

    for key, value in data.items():
        if key not in merged:
            merged[key] = value
            continue
        if isinstance(merged[key], dict) and isinstance(value, dict):
            merged[key].update(value)
        else:
            merged[key] = value

    merged_profile = ensure_dict(merged.get("profile"))
    merged_profile["slug"] = merged_profile.get("slug") or slugify(str(merged_profile.get("name") or "bird"))
    merged["profile"] = merged_profile
    return merged


def section_lines(title: str, items: list[str]) -> list[str]:
    lines = [f"## {title}", ""]
    if items:
        lines.extend(f"- {item}" for item in items)
    else:
        lines.append("- Not recorded yet.")
    lines.append("")
    return lines


def compact_value(value: Any, fallback: str = "Not recorded") -> str:
    if isinstance(value, str) and value.strip():
        return value.strip()
    return fallback


def display_value(language: str, value: Any, fallback_key: str = "not_recorded") -> str:
    if isinstance(value, str) and value.strip():
        return value.strip()
    return translate(language, fallback_key)


def first_present(*values: Any) -> str:
    for value in values:
        if isinstance(value, str):
            cleaned = sanitize_text(value)
            if cleaned:
                return cleaned
    return ""


def resolve_language(data: dict[str, Any], override: str | None = None) -> str:
    if override:
        return override
    profile = ensure_dict(data.get("profile"))
    language = str(profile.get("preferred_language") or "bilingual").strip().lower()
    if language in SUPPORTED_LANGUAGES:
        return language
    return "bilingual"


def category_label(language: str, category: str) -> str:
    labels = {
        "vocalization": ("Vocalization", "叫声"),
        "feeding": ("Feeding", "饮食"),
        "social": ("Social", "社交"),
        "environment": ("Environment", "环境"),
        "health": ("Health", "健康"),
        "training": ("Training", "训练"),
        "other": ("Other", "其他"),
    }
    en, zh = labels.get(category, (category, category))
    if language == "bilingual":
        return f"{en} / {zh}"
    if language == "zh":
        return zh
    return en


def prompt_label(prompt_language: str, key: str) -> str:
    if prompt_language == "bilingual":
        return f"{PROMPTS[key]['en']} / {PROMPTS[key]['zh']}"
    return PROMPTS[key][prompt_language]


def prompt_input(prompt_language: str, key: str, default: str = "") -> str:
    suffix = f" [{default}]" if default else ""
    return sanitize_text(input(f"{prompt_label(prompt_language, key)}{suffix}: "))


def prompt_required(prompt_language: str, key: str) -> str:
    while True:
        value = prompt_input(prompt_language, key)
        if value:
            return value


def normalize_key(text: str) -> str:
    return sanitize_text(text).strip().lower()


def normalize_category(value: str) -> str:
    normalized = value.strip().lower()
    if normalized in CATEGORY_ALIASES:
        return CATEGORY_ALIASES[normalized]
    raise ValueError(
        "Unsupported category. Use one of: "
        + ", ".join(OBSERVATION_CATEGORIES)
        + " or Chinese aliases such as 叫声, 饮食, 社交, 环境, 健康, 训练, 其他."
    )


def normalize_language(value: str) -> str:
    candidate = normalize_key(value)
    if candidate in SUPPORTED_LANGUAGES:
        return candidate
    return "bilingual"


def dedupe_preserve(items: list[str]) -> list[str]:
    seen: set[str] = set()
    output: list[str] = []
    for item in items:
        if item not in seen:
            seen.add(item)
            output.append(item)
    return output


def parse_field_line(line: str) -> tuple[str, str] | None:
    stripped = sanitize_text(line)
    if not stripped:
        return None
    if stripped.startswith("- "):
        stripped = stripped[2:].strip()
    match = re.match(r"^([^:：]+)\s*[:：]\s*(.+)$", stripped)
    if not match:
        return None
    return sanitize_text(match.group(1)), sanitize_text(match.group(2))


def canonical_section(title: str) -> str | None:
    return SECTION_ALIASES.get(normalize_key(title))


def resolve_field(key: str, current_section: str | None) -> tuple[str, str] | None:
    normalized = normalize_key(key)
    if normalized in FIELD_ALIASES:
        return FIELD_ALIASES[normalized]
    if current_section == "notes":
        return ("notes", "notes")
    return None


def parse_observation_block(lines: list[str]) -> dict[str, Any] | None:
    data: dict[str, str] = {}
    raw_lines: list[str] = []
    for line in lines:
        stripped = sanitize_text(line)
        if not stripped:
            continue
        raw_lines.append(stripped)
        field = parse_field_line(stripped)
        if field:
            key, value = field
            data[normalize_key(key)] = value

    if not raw_lines:
        return None

    summary = (
        data.get("summary")
        or data.get("摘要")
        or data.get("event")
        or data.get("事件")
        or raw_lines[0].lstrip("- ").strip()
    )
    details = data.get("details") or data.get("详情") or ""
    raw_category = data.get("category") or data.get("分类") or "other"
    raw_date = data.get("date") or data.get("日期") or iso_today()
    tags_value = data.get("tags") or data.get("标签") or ""
    tags = split_items(tags_value) if tags_value else []

    return {
        "date": sanitize_text(raw_date),
        "category": normalize_category(raw_category),
        "summary": sanitize_text(summary),
        "details": sanitize_text(details),
        "tags": tags,
    }


def parse_notes_file(notes_path: Path) -> dict[str, Any]:
    text = notes_path.read_text(encoding="utf-8")
    return parse_notes_text(text)


def parse_notes_text(text: str) -> dict[str, Any]:
    lines = text.splitlines()
    parsed: dict[str, Any] = {"notes": [], "observations": []}
    current_section: str | None = None
    observation_lines: list[str] = []

    def flush_observation() -> None:
        nonlocal observation_lines
        observation = parse_observation_block(observation_lines)
        if observation:
            parsed.setdefault("observations", []).append(observation)
        observation_lines = []

    for raw_line in lines:
        line = raw_line.rstrip()
        stripped = sanitize_text(line)

        heading = re.match(r"^\s{0,3}#{1,6}\s+(.+?)\s*$", line)
        if heading:
            flush_observation()
            title = sanitize_text(heading.group(1))
            current_section = canonical_section(title)
            continue

        if current_section == "observations":
            if not stripped:
                flush_observation()
                continue
            observation_lines.append(stripped)
            continue

        if not stripped:
            continue

        field = parse_field_line(stripped)
        if field:
            key, value = field
            target = resolve_field(key, current_section)
            if target is None:
                parsed.setdefault("notes", []).append(stripped)
                continue

            section_name, field_name = target
            if section_name == "notes":
                parsed.setdefault("notes", []).append(value)
                continue

            bucket = parsed.setdefault(section_name, {})
            if (section_name, field_name) in LIST_FIELDS:
                bucket.setdefault(field_name, [])
                bucket[field_name].extend(split_items(value))
            elif section_name == "profile" and field_name == "preferred_language":
                bucket[field_name] = normalize_language(value)
            else:
                bucket[field_name] = value
            continue

        if stripped.startswith("- "):
            bullet_value = sanitize_text(stripped[2:])
            if current_section == "notes":
                parsed.setdefault("notes", []).append(bullet_value)
            elif current_section and current_section != "observations":
                bucket = parsed.setdefault(current_section, {})
                default_list_field = {
                    "traits": "personality",
                    "routine": "meals",
                    "care": "handling_rules",
                    "health": "watch_items",
                    "contacts": None,
                }.get(current_section)
                if default_list_field:
                    bucket.setdefault(default_list_field, [])
                    bucket[default_list_field].append(bullet_value)
                else:
                    parsed.setdefault("notes", []).append(bullet_value)
            else:
                parsed.setdefault("notes", []).append(bullet_value)
            continue

        parsed.setdefault("notes", []).append(stripped)

    flush_observation()
    return parsed


def text_to_observation(text: str, category: str, event_date: str, tags: list[str]) -> dict[str, Any]:
    cleaned = sanitize_text(text)
    sentences = [
        part.strip()
        for part in re.split(r"(?:\r?\n)+|(?<=[。！？!?])|(?<=[.!?])\s+", cleaned)
        if part.strip()
    ]
    summary = sentences[0] if sentences else cleaned[:80]
    details = cleaned if cleaned != summary else ""
    return {
        "date": sanitize_text(event_date),
        "category": normalize_category(category),
        "summary": sanitize_text(summary),
        "details": sanitize_text(details),
        "tags": normalize_list(tags),
    }


def guess_ingest_kind(source_name: str | None, text: str) -> str:
    normalized_name = source_name.lower() if source_name else ""
    suffix = Path(normalized_name).suffix.lower() if normalized_name else ""
    stripped = text.lstrip()

    if suffix == ".json":
        return "json"
    if suffix in {".md", ".markdown"}:
        return "notes"
    if suffix == ".txt":
        if stripped.startswith("{"):
            return "json"
        parsed = parse_notes_text(text)
        structured_sections = [
            key for key in ("profile", "traits", "routine", "care", "health", "contacts") if parsed.get(key)
        ]
        if structured_sections or parsed.get("observations"):
            return "notes"
        return "text"

    if stripped.startswith("{"):
        return "json"

    parsed = parse_notes_text(text)
    structured_sections = [
        key for key in ("profile", "traits", "routine", "care", "health", "contacts") if parsed.get(key)
    ]
    if structured_sections or parsed.get("observations"):
        return "notes"
    return "text"


def merge_notes_into_profile(profile: dict[str, Any], imported: dict[str, Any]) -> dict[str, Any]:
    merged = deepcopy(profile)

    for section_name in ("profile", "traits", "routine", "care", "health", "contacts"):
        incoming = ensure_dict(imported.get(section_name))
        if not incoming:
            continue
        target = ensure_dict(merged.get(section_name))
        for field_name, value in incoming.items():
            if (section_name, field_name) in LIST_FIELDS:
                target[field_name] = dedupe_preserve(
                    normalize_list(target.get(field_name)) + normalize_list(value)
                )
            else:
                existing = sanitize_text(str(target.get(field_name, ""))) if target.get(field_name) else ""
                if not existing:
                    target[field_name] = sanitize_text(str(value))
        merged[section_name] = target

    if imported.get("notes"):
        merged["notes"] = dedupe_preserve(
            normalize_list(merged.get("notes")) + normalize_list(imported.get("notes"))
        )

    existing_observations = merged.get("observations")
    if not isinstance(existing_observations, list):
        existing_observations = []
    seen_keys = {
        (
            str(item.get("date", "")),
            str(item.get("category", "")),
            str(item.get("summary", "")),
        )
        for item in existing_observations
        if isinstance(item, dict)
    }
    for item in imported.get("observations", []):
        key = (
            str(item.get("date", "")),
            str(item.get("category", "")),
            str(item.get("summary", "")),
        )
        if key not in seen_keys:
            existing_observations.append(item)
            seen_keys.add(key)
    merged["observations"] = existing_observations
    return merged


def normalize_import_payload(payload: dict[str, Any]) -> dict[str, Any]:
    if "bird_profile_import" in payload and isinstance(payload["bird_profile_import"], dict):
        payload = payload["bird_profile_import"]

    normalized: dict[str, Any] = {"notes": [], "observations": []}

    for section_name in ("profile", "traits", "routine", "care", "health", "contacts"):
        section = ensure_dict(payload.get(section_name))
        if not section:
            continue
        bucket: dict[str, Any] = {}
        for field_name, value in section.items():
            key = (section_name, str(field_name))
            if key in LIST_FIELDS:
                bucket[str(field_name)] = normalize_list(value)
            elif section_name == "profile" and str(field_name) == "preferred_language":
                bucket[str(field_name)] = normalize_language(str(value))
            else:
                bucket[str(field_name)] = sanitize_text(str(value)) if value is not None else ""
        normalized[section_name] = bucket

    normalized["notes"] = normalize_list(payload.get("notes"))

    observations = payload.get("observations")
    if isinstance(observations, list):
        normalized_items: list[dict[str, Any]] = []
        for item in observations:
            if not isinstance(item, dict):
                continue
            raw_category = str(item.get("category", "other"))
            normalized_items.append(
                {
                    "date": sanitize_text(str(item.get("date", iso_today()))),
                    "category": normalize_category(raw_category),
                    "summary": sanitize_text(str(item.get("summary", ""))),
                    "details": sanitize_text(str(item.get("details", ""))),
                    "tags": normalize_list(item.get("tags")),
                }
            )
        normalized["observations"] = normalized_items

    return normalized


def build_text_import_payload(text: str, target: str, category: str, event_date: str, tags: list[str]) -> dict[str, Any]:
    if target == "notes":
        return {"notes": [sanitize_text(text)], "observations": []}
    return {
        "notes": [],
        "observations": [text_to_observation(text, category, event_date, tags)],
    }


def load_json_payload_from_text(json_text: str) -> dict[str, Any]:
    if not sanitize_text(json_text):
        raise ValueError("No JSON provided. Pass a file path or pipe JSON through stdin.")

    try:
        payload = json.loads(json_text)
    except json.JSONDecodeError as exc:
        raise ValueError(f"Invalid JSON input: {exc}") from exc

    if not isinstance(payload, dict):
        raise ValueError("JSON input must be an object at the top level.")

    return normalize_import_payload(payload)


def apply_import_to_profile(
    profile_path: Path,
    imported: dict[str, Any],
    language_override: str | None,
    output_dir: str | None,
    no_render: bool,
    success_message: str,
) -> int:
    profile = merge_profile_defaults(load_yaml(profile_path))
    merged = merge_notes_into_profile(profile, imported)
    language = resolve_language(merged, language_override)
    merged["profile"]["preferred_language"] = language
    write_yaml(profile_path, merged)
    print(success_message)

    if not no_render:
        resolved_output_dir = infer_output_dir(profile_path, output_dir)
        rendered = write_outputs(merged, resolved_output_dir, language)
        for path in rendered:
            print(f"Rendered {path}")
    return 0


def render_persona(data: dict[str, Any], language: str) -> str:
    profile = ensure_dict(data.get("profile"))
    traits = ensure_dict(data.get("traits"))
    notes = normalize_list(data.get("notes"))

    title = display_value(language, profile.get("name"), "not_recorded")
    species = display_value(language, profile.get("species"))
    breed = display_value(language, profile.get("breed"), "unknown_or_mixed")
    pronouns = display_value(language, profile.get("pronouns"), "not_specified")

    lines = [
        f"# {title} - {translate(language, 'persona_title')}",
        "",
        f"- {translate(language, 'species')}: {species}",
        f"- {translate(language, 'breed')}: {breed}",
        f"- {translate(language, 'pronouns')}: {pronouns}",
        f"- {translate(language, 'home_name')}: {display_value(language, profile.get('home_name'))}",
        f"- {translate(language, 'owner')}: {display_value(language, profile.get('owner'))}",
        "",
    ]
    lines.extend(section_lines(translate(language, "personality"), normalize_list(traits.get("personality")) or [translate(language, "not_recorded_yet")]))
    lines.extend(section_lines(translate(language, "favorite_foods"), normalize_list(traits.get("favorite_foods")) or [translate(language, "not_recorded_yet")]))
    lines.extend(section_lines(translate(language, "favorite_activities"), normalize_list(traits.get("favorite_activities")) or [translate(language, "not_recorded_yet")]))
    lines.extend(section_lines(translate(language, "comfort_signals"), normalize_list(traits.get("comfort_signals")) or [translate(language, "not_recorded_yet")]))
    lines.extend(section_lines(translate(language, "stress_signals"), normalize_list(traits.get("stress_signals")) or [translate(language, "not_recorded_yet")]))
    lines.extend(section_lines(translate(language, "owner_notes"), notes or [translate(language, "not_recorded_yet")]))
    return "\n".join(lines).strip() + "\n"


def render_care(data: dict[str, Any], language: str) -> str:
    profile = ensure_dict(data.get("profile"))
    routine = ensure_dict(data.get("routine"))
    care = ensure_dict(data.get("care"))
    health = ensure_dict(data.get("health"))
    contacts = ensure_dict(data.get("contacts"))

    lines = [
        f"# {display_value(language, profile.get('name'))} - {translate(language, 'care_title')}",
        "",
        f"## {translate(language, 'daily_routine')}",
        "",
        f"- {translate(language, 'wake_time')}: {display_value(language, routine.get('wake_time'))}",
        f"- {translate(language, 'sleep_time')}: {display_value(language, routine.get('sleep_time'))}",
        f"- {translate(language, 'free_flight')}: {display_value(language, routine.get('free_flight'))}",
        f"- {translate(language, 'training')}: {display_value(language, routine.get('training'))}",
        f"- {translate(language, 'bathing')}: {display_value(language, routine.get('bathing'))}",
        "",
    ]
    lines.extend(section_lines(translate(language, "meals"), normalize_list(routine.get("meals")) or [translate(language, "not_recorded_yet")]))
    lines.extend(section_lines(translate(language, "handling_rules"), normalize_list(care.get("handling_rules")) or [translate(language, "not_recorded_yet")]))
    lines.extend(section_lines(translate(language, "dos"), normalize_list(care.get("dos")) or [translate(language, "not_recorded_yet")]))
    lines.extend(section_lines(translate(language, "donts"), normalize_list(care.get("donts")) or [translate(language, "not_recorded_yet")]))
    lines.extend(section_lines(translate(language, "habitat_notes"), normalize_list(care.get("habitat_notes")) or [translate(language, "not_recorded_yet")]))
    lines.extend(section_lines(translate(language, "cleaning_schedule"), normalize_list(care.get("cleaning_schedule")) or [translate(language, "not_recorded_yet")]))
    lines.extend(section_lines(translate(language, "allergies"), normalize_list(health.get("allergies")) or [translate(language, "not_recorded_yet")]))
    lines.extend(section_lines(translate(language, "medications"), normalize_list(health.get("medications")) or [translate(language, "not_recorded_yet")]))
    lines.extend(section_lines(translate(language, "watch_items"), normalize_list(health.get("watch_items")) or [translate(language, "not_recorded_yet")]))
    lines.extend(section_lines(translate(language, "emergency_notes"), normalize_list(health.get("emergency_notes")) or [translate(language, "not_recorded_yet")]))
    lines.extend(
        [
            f"## {translate(language, 'contacts')}",
            "",
            f"- {translate(language, 'primary')}: {display_value(language, contacts.get('primary_name'))} / {display_value(language, contacts.get('primary_phone'))}",
            f"- {translate(language, 'backup')}: {display_value(language, contacts.get('backup_name'))} / {display_value(language, contacts.get('backup_phone'))}",
            f"- {translate(language, 'vet_clinic')}: {display_value(language, health.get('vet_clinic'))}",
            f"- {translate(language, 'vet_contact')}: {display_value(language, health.get('vet_contact'))}",
            "",
        ]
    )
    return "\n".join(lines).strip() + "\n"


def render_handover(data: dict[str, Any], language: str) -> str:
    profile = ensure_dict(data.get("profile"))
    traits = ensure_dict(data.get("traits"))
    routine = ensure_dict(data.get("routine"))
    care = ensure_dict(data.get("care"))
    health = ensure_dict(data.get("health"))
    contacts = ensure_dict(data.get("contacts"))
    owner_name = first_present(contacts.get("primary_name"), profile.get("owner"))
    owner_phone = first_present(contacts.get("primary_phone"))

    lines = [
        f"# {display_value(language, profile.get('name'))} - {translate(language, 'handover_title')}",
        "",
        f"- {translate(language, 'species')}: {display_value(language, profile.get('species'))}",
        f"- {translate(language, 'breed')}: {display_value(language, profile.get('breed'), 'unknown_or_mixed')}",
        f"- {translate(language, 'temperament_summary')}: {', '.join(normalize_list(traits.get('personality'))) or translate(language, 'not_recorded_yet')}",
        "",
        f"## {translate(language, 'before_interact')}",
        "",
    ]
    lines.extend(f"- {item}" for item in normalize_list(care.get("handling_rules")) or [translate(language, "default_interaction_rule")])
    lines.extend(
        [
            "",
            f"## {translate(language, 'schedule')}",
            "",
            f"- {translate(language, 'wake_time')}: {display_value(language, routine.get('wake_time'))}",
            f"- {translate(language, 'sleep_time')}: {display_value(language, routine.get('sleep_time'))}",
            f"- {translate(language, 'free_flight')}: {display_value(language, routine.get('free_flight'))}",
            "",
        ]
    )
    lines.extend(section_lines(translate(language, "meals"), normalize_list(routine.get("meals")) or [translate(language, "not_recorded_yet")]))
    lines.extend(section_lines(translate(language, "favorite_foods"), normalize_list(traits.get("favorite_foods")) or [translate(language, "not_recorded_yet")]))
    lines.extend(section_lines(translate(language, "comfort_signals"), normalize_list(traits.get("comfort_signals")) or [translate(language, "not_recorded_yet")]))
    lines.extend(section_lines(translate(language, "stress_signals"), normalize_list(traits.get("stress_signals")) or [translate(language, "not_recorded_yet")]))
    lines.extend(section_lines(translate(language, "hard_no"), normalize_list(care.get("donts")) or [translate(language, "not_recorded_yet")]))
    lines.extend(section_lines(translate(language, "watch_closely"), normalize_list(health.get("watch_items")) or [translate(language, "not_recorded_yet")]))
    lines.extend(
        [
            f"## {translate(language, 'contacts')}",
            "",
            f"- {translate(language, 'owner')}: {display_value(language, owner_name)} / {display_value(language, owner_phone)}",
            f"- {translate(language, 'backup')}: {display_value(language, contacts.get('backup_name'))} / {display_value(language, contacts.get('backup_phone'))}",
            f"- {translate(language, 'vet')}: {display_value(language, health.get('vet_clinic'))} / {display_value(language, health.get('vet_contact'))}",
            "",
        ]
    )
    return "\n".join(lines).strip() + "\n"


def render_memory(data: dict[str, Any], language: str) -> str:
    profile = ensure_dict(data.get("profile"))
    observations = data.get("observations") if isinstance(data.get("observations"), list) else []

    def observation_sort_key(item: dict[str, Any]) -> tuple[str, str]:
        return (str(item.get("date", "")), str(item.get("summary", "")))

    ordered = sorted(
        [ensure_dict(item) for item in observations if isinstance(item, dict)],
        key=observation_sort_key,
        reverse=True,
    )

    lines = [f"# {display_value(language, profile.get('name'))} - {translate(language, 'memory_title')}", ""]
    if not ordered:
        lines.extend([f"- {translate(language, 'no_observations')}", ""])
        return "\n".join(lines).strip() + "\n"

    for item in ordered:
        tags = normalize_list(item.get("tags"))
        lines.append(
            f"## {display_value(language, item.get('date'))} - {category_label(language, str(item.get('category', 'other')))}"
        )
        lines.append("")
        lines.append(f"- {translate(language, 'summary')}: {display_value(language, item.get('summary'))}")
        lines.append(f"- {translate(language, 'details')}: {display_value(language, item.get('details'))}")
        lines.append(f"- {translate(language, 'tags')}: {', '.join(tags) if tags else translate(language, 'none')}")
        lines.append("")
    return "\n".join(lines).strip() + "\n"


def write_outputs(data: dict[str, Any], output_dir: Path, language: str) -> list[Path]:
    output_dir.mkdir(parents=True, exist_ok=True)
    meta = profile_summary(data)
    meta["language"] = language
    outputs = {
        "persona.md": render_persona(data, language),
        "care.md": render_care(data, language),
        "handover.md": render_handover(data, language),
        "memory.md": render_memory(data, language),
        "meta.json": json.dumps(meta, indent=2, ensure_ascii=False) + "\n",
    }
    written = []
    for name, content in outputs.items():
        path = output_dir / name
        path.write_text(content, encoding="utf-8")
        written.append(path)
    return written


def infer_output_dir(profile_path: Path, explicit_output_dir: str | None) -> Path:
    if explicit_output_dir:
        return Path(explicit_output_dir)
    return profile_path.parent


def create_init_parser(subparsers: argparse._SubParsersAction[argparse.ArgumentParser]) -> None:
    parser = subparsers.add_parser("init", help="Create a starter bird profile YAML file | 创建鸟类档案模板")
    parser.add_argument("--name", required=True, help="Bird name")
    parser.add_argument("--species", required=True, help="Bird species, such as cockatiel or budgie")
    parser.add_argument("--breed", default="", help="Breed, mutation, or color note")
    parser.add_argument("--output-dir", help="Directory for the new bird profile")
    parser.add_argument(
        "--language",
        choices=SUPPORTED_LANGUAGES,
        default="bilingual",
        help="Rendered output language: bilingual, en, or zh",
    )
    parser.add_argument("--force", action="store_true", help="Overwrite an existing profile.yaml")
    parser.set_defaults(handler=handle_init)


def create_intake_parser(subparsers: argparse._SubParsersAction[argparse.ArgumentParser]) -> None:
    parser = subparsers.add_parser(
        "intake",
        help="Create a bird profile through guided Q&A | 通过问答创建鸟类档案",
    )
    parser.add_argument("--output-dir", help="Directory for the new bird profile")
    parser.add_argument(
        "--language",
        choices=SUPPORTED_LANGUAGES,
        default="bilingual",
        help="Rendered output language: bilingual, en, or zh",
    )
    parser.add_argument(
        "--prompt-language",
        choices=SUPPORTED_LANGUAGES,
        default="bilingual",
        help="Prompt language shown during intake",
    )
    parser.add_argument("--force", action="store_true", help="Overwrite an existing profile.yaml")
    parser.set_defaults(handler=handle_intake)


def create_import_notes_parser(subparsers: argparse._SubParsersAction[argparse.ArgumentParser]) -> None:
    parser = subparsers.add_parser(
        "import-notes",
        help="Import structured Markdown or TXT notes into a bird profile | 导入 Markdown 或 TXT 笔记",
    )
    parser.add_argument("profile_path", help="Path to profile.yaml")
    parser.add_argument("notes_path", help="Path to a Markdown or TXT note file")
    parser.add_argument(
        "--no-render",
        action="store_true",
        help="Skip rendering artifacts after import",
    )
    parser.add_argument("--output-dir", help="Directory for rendered artifacts")
    parser.add_argument(
        "--language",
        choices=SUPPORTED_LANGUAGES,
        help="Override the stored profile language after import and persist it",
    )
    parser.set_defaults(handler=handle_import_notes)


def create_ingest_parser(subparsers: argparse._SubParsersAction[argparse.ArgumentParser]) -> None:
    parser = subparsers.add_parser(
        "ingest",
        help="Unified ingest entry for notes, text, and JSON | 统一导入入口",
    )
    parser.add_argument("profile_path", help="Path to profile.yaml")
    parser.add_argument(
        "source",
        nargs="?",
        help="Source file path. If omitted, use --text or read from stdin",
    )
    parser.add_argument("--text", help="Direct inline text input")
    parser.add_argument(
        "--kind",
        choices=INGEST_KINDS,
        default="auto",
        help="Source kind: auto, notes, text, or json",
    )
    parser.add_argument(
        "--target",
        choices=("notes", "observations"),
        default="notes",
        help="Where plain text should be stored",
    )
    parser.add_argument(
        "--category",
        default="other",
        help="Observation category when plain text is stored as observations",
    )
    parser.add_argument("--date", default=iso_today(), help="Observation date when target=observations")
    parser.add_argument("--tag", action="append", default=[], help="Repeatable tag when target=observations")
    parser.add_argument("--output-dir", help="Directory for rendered artifacts")
    parser.add_argument(
        "--language",
        choices=SUPPORTED_LANGUAGES,
        help="Override the stored profile language after ingest and persist it",
    )
    parser.add_argument(
        "--no-render",
        action="store_true",
        help="Skip rendering artifacts after ingest",
    )
    parser.set_defaults(handler=handle_ingest)


def create_import_text_parser(subparsers: argparse._SubParsersAction[argparse.ArgumentParser]) -> None:
    parser = subparsers.add_parser(
        "import-text",
        help="Import plain text or piped text into notes or observations | 导入纯文本或管道文本",
    )
    parser.add_argument("profile_path", help="Path to profile.yaml")
    parser.add_argument("--text", help="Direct text input. If omitted, read from stdin")
    parser.add_argument(
        "--target",
        choices=("notes", "observations"),
        default="notes",
        help="Where to store the imported text",
    )
    parser.add_argument(
        "--category",
        default="other",
        help="Observation category when target=observations. Supports English and Chinese aliases",
    )
    parser.add_argument("--date", default=iso_today(), help="Observation date when target=observations")
    parser.add_argument("--tag", action="append", default=[], help="Repeatable tag when target=observations")
    parser.add_argument("--output-dir", help="Directory for rendered artifacts")
    parser.add_argument(
        "--language",
        choices=SUPPORTED_LANGUAGES,
        help="Override the stored profile language after import and persist it",
    )
    parser.add_argument(
        "--no-render",
        action="store_true",
        help="Skip rendering artifacts after import",
    )
    parser.set_defaults(handler=handle_import_text)


def create_import_json_parser(subparsers: argparse._SubParsersAction[argparse.ArgumentParser]) -> None:
    parser = subparsers.add_parser(
        "import-json",
        help="Import structured JSON into a bird profile | 导入结构化 JSON",
    )
    parser.add_argument("profile_path", help="Path to profile.yaml")
    parser.add_argument("json_path", nargs="?", help="Path to a JSON file. If omitted, read from stdin")
    parser.add_argument("--output-dir", help="Directory for rendered artifacts")
    parser.add_argument(
        "--language",
        choices=SUPPORTED_LANGUAGES,
        help="Override the stored profile language after import and persist it",
    )
    parser.add_argument(
        "--no-render",
        action="store_true",
        help="Skip rendering artifacts after import",
    )
    parser.set_defaults(handler=handle_import_json)


def create_render_parser(subparsers: argparse._SubParsersAction[argparse.ArgumentParser]) -> None:
    parser = subparsers.add_parser("render", help="Render Markdown artifacts from a bird profile | 重新生成 Markdown 档案")
    parser.add_argument("profile_path", help="Path to profile.yaml")
    parser.add_argument("--output-dir", help="Directory for rendered artifacts")
    parser.add_argument(
        "--language",
        choices=SUPPORTED_LANGUAGES,
        help="Override the stored profile language for this render and persist it",
    )
    parser.set_defaults(handler=handle_render)


def create_log_parser(subparsers: argparse._SubParsersAction[argparse.ArgumentParser]) -> None:
    parser = subparsers.add_parser("log", help="Append one observation to a bird profile | 追加一条观察记录")
    parser.add_argument("profile_path", help="Path to profile.yaml")
    parser.add_argument(
        "--category",
        required=True,
        help="Observation category. Supports English and Chinese aliases",
    )
    parser.add_argument("--summary", required=True, help="Short factual summary")
    parser.add_argument("--details", default="", help="Longer note or owner interpretation")
    parser.add_argument("--date", default=iso_today(), help="Observation date in YYYY-MM-DD format")
    parser.add_argument("--tag", action="append", default=[], help="Repeatable tag")
    parser.add_argument("--render", action="store_true", help="Render artifacts after writing the log")
    parser.add_argument("--output-dir", help="Directory for rendered artifacts when using --render")
    parser.add_argument(
        "--language",
        choices=SUPPORTED_LANGUAGES,
        help="Override the stored profile language when used with --render and persist it",
    )
    parser.set_defaults(handler=handle_log)


def handle_init(args: argparse.Namespace) -> int:
    profile = default_profile(args.name, args.species, args.breed)
    profile["profile"]["preferred_language"] = args.language
    output_dir = Path(args.output_dir) if args.output_dir else DEFAULT_ROOT / profile["profile"]["slug"]
    profile_path = output_dir / DEFAULT_PROFILE_NAME
    if profile_path.exists() and not args.force:
        raise FileExistsError(f"Profile already exists: {profile_path}")

    write_yaml(profile_path, profile)
    rendered = write_outputs(profile, output_dir, args.language)
    print(f"Created {profile_path}")
    for path in rendered:
        print(f"Rendered {path}")
    return 0


def handle_intake(args: argparse.Namespace) -> int:
    prompt_language = args.prompt_language
    intro = PROMPTS["intro"][prompt_language] if prompt_language != "bilingual" else f"{PROMPTS['intro']['en']}\n{PROMPTS['intro']['zh']}"
    print(intro)

    name = prompt_required(prompt_language, "name")
    species = prompt_required(prompt_language, "species")
    breed = prompt_input(prompt_language, "breed")
    language_input = prompt_input(prompt_language, "language", args.language) or args.language
    language = language_input if language_input in SUPPORTED_LANGUAGES else args.language

    profile = default_profile(name, species, breed)
    profile["profile"]["preferred_language"] = language
    profile["profile"]["owner"] = prompt_input(prompt_language, "owner")
    profile["profile"]["home_name"] = prompt_input(prompt_language, "home_name")

    traits = ensure_dict(profile.get("traits"))
    traits["personality"] = split_items(prompt_input(prompt_language, "personality"))
    traits["favorite_foods"] = split_items(prompt_input(prompt_language, "favorite_foods"))
    traits["favorite_activities"] = split_items(prompt_input(prompt_language, "favorite_activities"))
    traits["comfort_signals"] = split_items(prompt_input(prompt_language, "comfort_signals"))
    traits["stress_signals"] = split_items(prompt_input(prompt_language, "stress_signals"))
    profile["traits"] = traits

    routine = ensure_dict(profile.get("routine"))
    routine["wake_time"] = prompt_input(prompt_language, "wake_time")
    routine["sleep_time"] = prompt_input(prompt_language, "sleep_time")
    routine["meals"] = split_items(prompt_input(prompt_language, "meals"))
    routine["free_flight"] = prompt_input(prompt_language, "free_flight")
    profile["routine"] = routine

    care = ensure_dict(profile.get("care"))
    care["handling_rules"] = split_items(prompt_input(prompt_language, "handling_rules"))
    care["donts"] = split_items(prompt_input(prompt_language, "donts"))
    profile["care"] = care

    health = ensure_dict(profile.get("health"))
    health["watch_items"] = split_items(prompt_input(prompt_language, "watch_items"))
    profile["health"] = health

    contacts = ensure_dict(profile.get("contacts"))
    contacts["primary_name"] = prompt_input(prompt_language, "primary_name")
    contacts["primary_phone"] = prompt_input(prompt_language, "primary_phone")
    profile["contacts"] = contacts

    output_dir = Path(args.output_dir) if args.output_dir else DEFAULT_ROOT / profile["profile"]["slug"]
    profile_path = output_dir / DEFAULT_PROFILE_NAME
    if profile_path.exists() and not args.force:
        raise FileExistsError(f"Profile already exists: {profile_path}")

    write_yaml(profile_path, profile)
    rendered = write_outputs(profile, output_dir, language)
    print(f"Created {profile_path}")
    for path in rendered:
        print(f"Rendered {path}")
    return 0


def handle_import_notes(args: argparse.Namespace) -> int:
    profile_path = Path(args.profile_path)
    notes_path = Path(args.notes_path)
    if notes_path.suffix.lower() not in {".md", ".markdown", ".txt"}:
        raise ValueError("Notes import currently supports .md, .markdown, and .txt files.")

    imported = parse_notes_file(notes_path)
    return apply_import_to_profile(
        profile_path=profile_path,
        imported=imported,
        language_override=args.language,
        output_dir=args.output_dir,
        no_render=args.no_render,
        success_message=f"Imported notes from {notes_path} into {profile_path}",
    )


def handle_import_text(args: argparse.Namespace) -> int:
    profile_path = Path(args.profile_path)

    raw_text = args.text if args.text is not None else sys.stdin.read()
    text = sanitize_text(raw_text)
    if not text:
        raise ValueError("No text provided. Use --text or pipe content through stdin.")

    imported = build_text_import_payload(text, args.target, args.category, args.date, args.tag)
    return apply_import_to_profile(
        profile_path=profile_path,
        imported=imported,
        language_override=args.language,
        output_dir=args.output_dir,
        no_render=args.no_render,
        success_message=f"Imported text into {profile_path}",
    )


def handle_import_json(args: argparse.Namespace) -> int:
    profile_path = Path(args.profile_path)

    if args.json_path:
        json_text = Path(args.json_path).read_text(encoding="utf-8")
    else:
        json_text = sys.stdin.read()

    imported = load_json_payload_from_text(json_text)
    return apply_import_to_profile(
        profile_path=profile_path,
        imported=imported,
        language_override=args.language,
        output_dir=args.output_dir,
        no_render=args.no_render,
        success_message=f"Imported JSON into {profile_path}",
    )


def handle_ingest(args: argparse.Namespace) -> int:
    profile_path = Path(args.profile_path)

    if args.source and args.text is not None:
        raise ValueError("Use either a source file or --text, not both.")

    source_name: str | None = None
    raw_text: str
    if args.text is not None:
        source_name = None
        raw_text = args.text
    elif args.source:
        source_path = Path(args.source)
        raw_text = source_path.read_text(encoding="utf-8")
        source_name = source_path.name
    else:
        raw_text = sys.stdin.read()
        source_name = None

    text = raw_text
    if not sanitize_text(text):
        raise ValueError("No input provided. Pass a source file, use --text, or pipe content through stdin.")

    kind = args.kind
    if kind == "auto":
        kind = guess_ingest_kind(source_name, text)

    if kind == "notes":
        imported = parse_notes_text(text)
    elif kind == "json":
        imported = load_json_payload_from_text(text)
    else:
        imported = build_text_import_payload(
            sanitize_text(text),
            args.target,
            args.category,
            args.date,
            args.tag,
        )

    origin = args.source if args.source else ("inline text" if args.text is not None else "stdin")
    return apply_import_to_profile(
        profile_path=profile_path,
        imported=imported,
        language_override=args.language,
        output_dir=args.output_dir,
        no_render=args.no_render,
        success_message=f"Ingested {kind} input from {origin} into {profile_path}",
    )


def handle_render(args: argparse.Namespace) -> int:
    profile_path = Path(args.profile_path)
    profile = merge_profile_defaults(load_yaml(profile_path))
    language = resolve_language(profile, args.language)
    profile["profile"]["preferred_language"] = language
    output_dir = infer_output_dir(profile_path, args.output_dir)
    write_yaml(profile_path, profile)
    rendered = write_outputs(profile, output_dir, language)
    for path in rendered:
        print(f"Rendered {path}")
    return 0


def handle_log(args: argparse.Namespace) -> int:
    profile_path = Path(args.profile_path)
    profile = merge_profile_defaults(load_yaml(profile_path))
    language = resolve_language(profile, args.language)
    updated = deepcopy(profile)
    updated["profile"]["preferred_language"] = language
    observations = updated.get("observations")
    if not isinstance(observations, list):
        observations = []
    observations.append(
        {
            "date": args.date,
            "category": normalize_category(args.category),
            "summary": args.summary.strip(),
            "details": args.details.strip(),
            "tags": normalize_list(args.tag),
        }
    )
    updated["observations"] = observations
    write_yaml(profile_path, updated)
    print(f"Updated {profile_path}")

    if args.render:
        output_dir = infer_output_dir(profile_path, args.output_dir)
        rendered = write_outputs(updated, output_dir, language)
        for path in rendered:
            print(f"Rendered {path}")
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="my-bird-skill",
        description="Create and maintain a household bird profile, care handoff, and behavior log. | 创建和维护家庭鸟类档案、照护交接卡与观察日志。",
    )
    subparsers = parser.add_subparsers(dest="command", required=True)
    create_init_parser(subparsers)
    create_intake_parser(subparsers)
    create_ingest_parser(subparsers)
    create_import_notes_parser(subparsers)
    create_import_text_parser(subparsers)
    create_import_json_parser(subparsers)
    create_render_parser(subparsers)
    create_log_parser(subparsers)
    return parser


def main(argv: list[str] | None = None) -> None:
    raw_args = list(argv if argv is not None else sys.argv[1:])
    if raw_args and raw_args[0] in COMMAND_ALIASES:
        raw_args[0] = COMMAND_ALIASES[raw_args[0]]
    parser = build_parser()
    args = parser.parse_args(raw_args)
    try:
        code = args.handler(args)
    except (FileExistsError, FileNotFoundError, ValueError) as exc:
        print(f"Error: {exc}", file=sys.stderr)
        raise SystemExit(1) from exc
    raise SystemExit(code)
