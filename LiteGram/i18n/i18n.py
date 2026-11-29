from hook_utils import find_class

from LiteGram.i18n.locales import STRINGS

_DEFAULT_LANG = "en"

_LANG_ALIASES = {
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

_LocaleController = None
_Locale = None
_cached_lang = None


def _resolve_lang(code: str) -> str | None:
    # "pt-BR" -> "pt-br" or "pt", "ru-raw" -> "ru", "zh-CN" -> "zh-hans"
    normalized = (code or "").lower().replace("_", "-").replace("-raw", "").strip()
    if not normalized:
        return None
    if normalized in STRINGS:
        return normalized
    alias = _LANG_ALIASES.get(normalized)
    if alias and alias in STRINGS:
        return alias
    base = normalized.split("-", 1)[0]
    if base in STRINGS:
        return base
    return None


def _detect_language() -> str:
    global _LocaleController, _Locale

    # Telegram's own language setting first, the OS locale second
    try:
        if _LocaleController is None:
            _LocaleController = find_class("org.telegram.messenger.LocaleController")
        if _LocaleController:
            info = _LocaleController.getInstance().getCurrentLocaleInfo()
            if info:
                code = _resolve_lang(str(info.getLangCode()))
                if code is not None:
                    return code
    except Exception:
        pass

    try:
        if _Locale is None:
            _Locale = find_class("java.util.Locale")
        if _Locale:
            default_locale = _Locale.getDefault()
            code = _resolve_lang(str(default_locale.toLanguageTag())) or _resolve_lang(str(default_locale.getLanguage()))
            if code is not None:
                return code
    except Exception:
        pass

    return _DEFAULT_LANG


def get_system_language() -> str:
    global _cached_lang
    if _cached_lang is None:
        _cached_lang = _detect_language()
    return _cached_lang


def t(key: str, *args) -> str:
    """Translates and replaces {0}, {1} placeholders with provided arguments"""
    lang = get_system_language()
    result = STRINGS.get(lang, {}).get(key)
    if result is None and lang != _DEFAULT_LANG:
        result = STRINGS.get(_DEFAULT_LANG, {}).get(key)
    if result is None:
        return f"MISSING: {key}"

    return result.format(*args)
