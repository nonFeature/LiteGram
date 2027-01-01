from typing import Any

from ui.settings import Divider, Header, Text

from LiteGram.data.constants import (
    CHANNEL_PREVIEW,
    CHANNEL_URL,
    FORUM_PREVIEW,
    FORUM_URL,
    GITHUB_PREVIEW,
    GITHUB_URL,
    TR_PREVIEW,
    TR_URL,
    Keys,
)
from LiteGram.i18n.i18n import app_text, refresh_language, t
from LiteGram.main import LiteGramPlugin
from LiteGram.utils.dex_utils import dex_bridge
from LiteGram.utils.extera_utils import is_version_at_least, resolve_icon
from LiteGram.utils.settings_utils import (
    Selector,
    Switch,
    hide_group_rows,
    link_preview_row,
    normalize_settings_dividers,
    open_extera_tab,
)

SETTINGS_OPTION_ROWS = Keys.SETTINGS_OPTION_ROWS


def _on_communities_mode_change(val: Any) -> None:
    mode = int(val or 0)
    plugin = LiteGramPlugin.get_instance()
    plugin.set_setting(Keys.hide_communities, mode, reload_settings=False)
    dex_bridge.set_flag(Keys.hide_communities_badges, mode in (1, 2))
    dex_bridge.set_flag(Keys.hide_communities_profile, mode in (1, 3))
    dex_bridge.set_flag(Keys.hide_communities_cards, mode == 1)


def _on_hide_articles_editor_toggle(val: bool) -> None:
    plugin = LiteGramPlugin.get_instance()
    plugin.set_setting(Keys.hide_articles_editor, val, reload_settings=True)
    dex_bridge.set_flag(Keys.hide_articles_editor, val)


def _on_simplified_articles_toggle(val: bool) -> None:
    plugin = LiteGramPlugin.get_instance()
    plugin.set_setting(Keys.simplified_articles_editor, val, reload_settings=False)
    dex_bridge.set_flag(Keys.simplified_articles_editor, val)


def _chat_settings() -> list[Any]:
    plugin = LiteGramPlugin.get_instance()
    hide_articles = bool(plugin.get_setting(Keys.hide_articles_editor, False))

    settings: list[Any] = [
        Header(text=t("chat_list")),
        Selector(
            text=t("hide_communities"),
            key=Keys.hide_communities,
            default=0,
            items=[
                t("hide_communities_default"),
                t("hide_communities_all"),
                t("hide_communities_badges_only"),
                t("hide_communities_profile_only"),
            ],
            on_change=_on_communities_mode_change,
        ),
        *(
            [
                Text(
                    text=app_text("FeedTelegramNews", "Telegram News"),
                    link_alias=Keys.feed_settings,
                    on_click=open_extera_tab(Keys.feed_settings),
                    icon=resolve_icon("extera_outline"),
                    red=True,
                )
            ]
            if is_version_at_least(13, 4, 6)
            else []
        ),
        Text(
            text=app_text("HideStories", "Hide Stories"),
            link_alias=Keys.hide_stories,
            on_click=open_extera_tab(Keys.hide_stories),
            icon=resolve_icon("extera_outline"),
            red=True,
        ),
        Text(
            text=app_text("HideActionBarStatus", "Hide Status"),
            link_alias=Keys.hide_action_bar_status,
            on_click=open_extera_tab(Keys.hide_action_bar_status),
            icon=resolve_icon("extera_outline"),
            red=True,
        ),
        Divider(),
        Header(text=t("gifts")),
        Switch(text=t("hide_gift_cards"), key=Keys.hide_gift_cards),
        Switch(text=t("hide_giveaway_cards"), key=Keys.hide_giveaway_cards),
        Switch(text=t("hide_transfer_cards"), key=Keys.hide_transfer_cards),
        Switch(text=t("hide_star_reaction"), key=Keys.hide_star_reaction),
        Switch(text=t("hide_greeting_button"), key=Keys.hide_greeting_button, subtext=t("greeting_info")),
        Divider(),
        Header(text=t("chat_input")),
        Switch(text=t("hide_bottom_gift_button"), key=Keys.hide_bottom_gift_button),
        Switch(text=t("hide_todo_button"), key=Keys.hide_todo_button),
        Switch(text=t("hide_quoted", app_text("WalletAttachMoney", "Money")), key=Keys.hide_wallet_attach),
        Switch(text=t("hide_quoted", app_text("WalletSendMoney", "Send Money")), key=Keys.hide_chat_send_money),
        Switch(
            text=t("hide_articles_editor"),
            key=Keys.hide_articles_editor,
            on_change=_on_hide_articles_editor_toggle,
        ),
        *(
            [
                Switch(
                    text=t("simplified_articles_editor"),
                    key=Keys.simplified_articles_editor,
                    on_change=_on_simplified_articles_toggle,
                )
            ]
            if not hide_articles
            else []
        ),
        Divider(),
        Header(text=t("sticker_hide_header")),
        *hide_group_rows("action_bar_group", t("action_bar"), Keys.ACTION_BAR_ROWS),
        Divider(),
        Header(text=t("other_header")),
        Text(
            text=app_text("TelegramAIFeatures", "Telegram AI Features"),
            link_alias=Keys.ai_features,
            on_click=open_extera_tab(Keys.ai_features),
            icon=resolve_icon("extera_outline"),
            red=True,
        ),
    ]

    return normalize_settings_dividers(settings)


def _emoji_settings() -> list[Any]:
    return normalize_settings_dividers(
        [
            Header(text=t("sticker_hide_header")),
            *hide_group_rows("premium_emoji_group", t("premium_emoji_settings_header"), Keys.PREMIUM_EMOJI_ROWS),
            *hide_group_rows("premium_stickers_group", t("premium_stickers_settings_header"), Keys.PREMIUM_STICKERS_ROWS),
            Divider(),
            Header(text=t("sticker_panel_header")),
            Switch(text=t("hide_group_stickers"), key=Keys.hide_group_stickers),
            Switch(text=t("hide_emoji_search"), key=Keys.hide_emoji_search, subtext=t("emoji_search_info")),
            Divider(),
        ]
    )


def _on_premium_badge_toggle(val: bool) -> None:
    plugin = LiteGramPlugin.get_instance()
    plugin.set_setting(Keys.hide_premium_badge, val, reload_settings=True)


def _on_hide_gifts_tab_toggle(val: bool) -> None:
    plugin = LiteGramPlugin.get_instance()
    plugin.set_setting(Keys.hide_gifts_tab, val, reload_settings=True)


def _on_colorful_bg_toggle(val: bool) -> None:
    plugin = LiteGramPlugin.get_instance()
    plugin.set_setting(Keys.hide_profile_colorful_background, val, reload_settings=True)


def _profile_settings() -> list[Any]:
    plugin = LiteGramPlugin.get_instance()
    hide_premium = bool(plugin.get_setting(Keys.hide_premium_badge, False))
    hide_gifts_tab = bool(plugin.get_setting(Keys.hide_gifts_tab, False))
    hide_colorful_bg = bool(plugin.get_setting(Keys.hide_profile_colorful_background, False))

    elements: list[Any] = [
        Header(text=t("profile_appearance")),
        Switch(
            text=t("hide_profile_colorful_background"),
            on_change=_on_colorful_bg_toggle,
            key=Keys.hide_profile_colorful_background,
        ),
        *([Switch(text=t("hide_profile_background_emoji"), key=Keys.hide_profile_background_emoji)] if not hide_colorful_bg else []),
        *([Switch(text=t("hide_profile_pinned_gifts"), key=Keys.hide_profile_pinned_gifts)] if not hide_gifts_tab else []),
        Text(
            text=t("manage_reply_elements"),
            link_alias=Keys.reply_elements,
            on_click=open_extera_tab(Keys.reply_elements),
            icon=resolve_icon("extera_outline"),
            red=True,
        ),
        Switch(text=t("hide_profile_editor_gifts"), key=Keys.hide_profile_editor_gifts, subtext=t("profile_editor_gifts_info")),
        Divider(),
        Header(text=t("profile_badges")),
        Switch(text=t("hide_boost_badge"), key=Keys.hide_boost_badge),
        Switch(text=t("hide_stars_rating"), key=Keys.hide_stars_rating),
        Switch(text=t("hide_bot_verification"), key=Keys.hide_bot_verification),
        Switch(text=t("hide_premium_badge"), on_change=_on_premium_badge_toggle, key=Keys.hide_premium_badge, subtext=t("premium_badge_info")),
        *([Switch(text=t("hide_collectible_status"), key=Keys.hide_collectible_status, subtext=t("collectible_status_info"))] if not hide_premium else []),
        Divider(),
        Header(text=t("profile_buttons")),
        Switch(text=t("hide_quoted", app_text("Story", "Story")), key=Keys.hide_profile_actions_stories_button),
        Switch(text=t("hide_quoted", app_text("ProfileActionsGift", "Gift")), key=Keys.hide_profile_actions_gift_button),
        Switch(
            text=t(
                "hide_quoted",
                f"{app_text('ProfileActionsLiveStream', 'Live Stream')}/{app_text('ProfileActionsVoiceChat', 'Voice Chat')}",
            ),
            key=Keys.hide_profile_actions_stream_button,
        ),
        *(
            [
                Switch(
                    text=t("hide_quoted", app_text("CreateGroupWith", "Create Group with %1$s").replace("%1$s", "…")),
                    key=Keys.hide_profile_create_group_button,
                )
            ]
            if is_version_at_least(13, 2, 2)
            else []
        ),
        Divider(),
        Header(text=t("profile_info")),
        Switch(text=t("hide_profile_music"), key=Keys.hide_profile_music),
        Switch(text=t("hide_profile_balance"), key=Keys.hide_profile_balance),
        Switch(text=t("hide_quoted", app_text("WalletSendMoney", "Send Money")), key=Keys.hide_profile_send_money),
        Switch(text=t("hide_profile_business"), key=Keys.hide_profile_business, subtext=t("profile_business_info")),
        Divider(),
        Header(text=t("profile_tabs")),
        Switch(text=t("hide_quoted", app_text("ProfileStories", "Posts")), key=Keys.hide_stories_tab),
        Switch(text=t("hide_quoted", app_text("ProfileGifts", "Gifts")), on_change=_on_hide_gifts_tab_toggle, key=Keys.hide_gifts_tab),
    ]

    return normalize_settings_dividers(elements)


def _settings_option_rows() -> list[tuple[str, str | None]]:
    rows: list[tuple[str, str | None]] = list(SETTINGS_OPTION_ROWS)
    if is_version_at_least(13, 5, 0):
        rows.append((Keys.hide_gift_market_row, None))
    return rows


def _interface_settings() -> list[Any]:
    items: list[Any] = [
        Header(text=t("settings_header")),
        *hide_group_rows("settings_menu_group", t("settings_options"), _settings_option_rows()),
        Divider(),
        Header(text=t("drawer_options")),
        Text(
            text=t("manage_drawer_options"),
            link_alias=Keys.drawer_options,
            on_click=open_extera_tab(Keys.drawer_options),
            icon=resolve_icon("extera_outline"),
            red=True,
        ),
        Divider(),
        Header(text=t("premium_features_header")),
        Switch(text=t("hide_premium_features"), key=Keys.hide_premium_features, subtext=t("premium_features_info")),
        Divider(),
    ]

    return normalize_settings_dividers(items)


def get_main_settings_list() -> list[Any]:
    refresh_language()
    return normalize_settings_dividers(
        [
            Header(text=t("settings_header")),
            Text(text=t("category_interface"), icon="msg_media", create_sub_fragment=_interface_settings, link_alias=Keys.interfaceSettings),
            Text(text=t("category_profile"), icon="msg_contacts", create_sub_fragment=_profile_settings, link_alias=Keys.profileSettings),
            Text(text=t("category_chat"), icon="msg_discussion", create_sub_fragment=_chat_settings, link_alias=Keys.chatSettings),
            Text(text=t("category_emoji"), icon="msg_reactions", create_sub_fragment=_emoji_settings, link_alias=Keys.emojiSettings),
            Divider(),
            Header(text=t("other_header")),
            link_preview_row("channel_link", t("channel_link"), CHANNEL_PREVIEW, "msg_channel", CHANNEL_URL),
            link_preview_row("forum_link", t("forum_link"), FORUM_PREVIEW, "msg_viewchats", FORUM_URL),
            link_preview_row("translate_link", t("translate_link"), TR_PREVIEW, "msg_translate", TR_URL),
            link_preview_row("github_repository", t("github_repository"), GITHUB_PREVIEW, "msg_delete", GITHUB_URL),
        ]
    )
