import json
from pathlib import Path


def _load_strings() -> dict[str, dict[str, str]]:
    """Loads localization dictionaries from JSON files in the locales directory."""
    locales_dir = Path(__file__).parent / "locales"
    strings: dict[str, dict[str, str]] = {}
    if not locales_dir.is_dir():
        return strings

    for path in sorted(locales_dir.glob("*.json")):
        lang = path.stem.lower().replace("_", "-")
        with path.open(encoding="utf-8") as f:
            data = json.load(f)
        if not isinstance(data, dict):
            continue
        entries = {str(k): str(v) for k, v in data.items() if v is not None and str(v) != ""}
        if entries:
            strings[lang] = entries

    return strings


STRINGS: dict[str, dict[str, str]] = _load_strings()
