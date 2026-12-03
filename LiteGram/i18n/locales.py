from pathlib import Path

import yaml

# Language codes that mean one of our locale files. SimpleLocalize and Telegram
# spell Chinese differently, so both sides go through this table.
LANG_ALIASES = {
    "zh": "zh-hans",
    "zh-cn": "zh-hans",
    "zh-sg": "zh-hans",
    "zh-hans-cn": "zh-hans",
    "zh-hans-sg": "zh-hans",
    "zh-tw": "zh-hant",
    "zh-hk": "zh-hant",
    "zh-mo": "zh-hant",
    "zh-hant-tw": "zh-hant",
    "zh-hant-hk": "zh-hant",
}

# Languages we ship: a regional file (ru-RU.yaml, uk-UA.yaml) still means the base locale.
BASE_LANGS = ("en", "ru", "uk")


def locale_key(stem: str) -> str:
    """File stem or language code -> canonical locale key used in STRINGS."""
    lang = stem.lower().replace("_", "-")
    if lang in LANG_ALIASES:
        return LANG_ALIASES[lang]
    base = lang.split("-", 1)[0]
    if base in BASE_LANGS:
        return base
    return lang


def _load_strings() -> dict[str, dict[str, str]]:
    """Loads localization dictionaries from YAML files in the locales directory."""
    locales_dir = Path(__file__).parent / "locales"
    strings: dict[str, dict[str, str]] = {}
    if not locales_dir.is_dir():
        return strings

    for path in sorted(locales_dir.glob("*.yaml")):
        lang = locale_key(path.stem)
        with path.open(encoding="utf-8") as f:
            data = yaml.safe_load(f)
        if not isinstance(data, dict):
            continue
        entries = {str(k): str(v) for k, v in data.items() if v is not None and str(v) != ""}
        if entries:
            strings[lang] = entries

    return strings


STRINGS: dict[str, dict[str, str]] = _load_strings()
