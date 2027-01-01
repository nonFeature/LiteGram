from hook_utils import find_class

from LiteGram.i18n.locales import LANG_ALIASES, STRINGS

_DEFAULT_LANG = "en"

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
    alias = LANG_ALIASES.get(normalized)
    if alias and alias in STRINGS:
        return alias
    base = normalized.split("-", 1)[0]
    if base in STRINGS:
        return base
    return None


def _detect_language() -> str:
    global _LocaleController, _Locale

    # A custom pack may have an arbitrary short name but a supported base language.
    try:
        if _LocaleController is None:
            _LocaleController = find_class("org.telegram.messenger.LocaleController")
        if _LocaleController:
            controller = _LocaleController.getInstance()
            info = controller.getCurrentLocaleInfo()
            if info:
                code = _resolve_lang(str(info.getLangCode())) or _resolve_lang(str(info.getBaseLangCode())) or _resolve_lang(str(info.pluralLangCode or ""))
                if code is not None:
                    return code

            # Telegram sets Locale.getDefault() to the app locale when applying a pack.
            system_locale = controller.getSystemDefaultLocale()
            if system_locale:
                return _resolve_lang(str(system_locale.toLanguageTag())) or _DEFAULT_LANG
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


def refresh_language() -> bool:
    """Update the menu's language once per rebuild, avoiding Java calls for each label."""
    global _cached_lang
    previous = _cached_lang
    _cached_lang = _detect_language()
    return previous is not None and previous != _cached_lang


def get_system_language() -> str:
    if _cached_lang is None:
        refresh_language()
    return _cached_lang or _DEFAULT_LANG


def t(key: str, *args) -> str:
    """Translates and replaces {0}, {1} placeholders with provided arguments"""
    lang = get_system_language()
    result = STRINGS.get(lang, {}).get(key)
    if result is None and lang != _DEFAULT_LANG:
        result = STRINGS.get(_DEFAULT_LANG, {}).get(key)
    if result is None:
        return f"MISSING: {key}"

    return result.format(*args)


def app_string(res_name: str) -> str | None:
    """The app's own localized text for a string resource name (e.g. WalletAttachMoney)."""
    try:
        LocaleController = find_class("org.telegram.messenger.LocaleController")
        if not LocaleController:
            return None
        value = LocaleController.getString(res_name)
        if value is None:
            return None
        value = str(value)
        if not value or value.startswith("LOC_ERR"):
            return None
        return value
    except Exception:
        return None


def app_text(res_name: str, fallback: str) -> str:
    """The app's localized text for a string resource, or fallback when the app has none."""
    return app_string(res_name) or fallback
