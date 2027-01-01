GITHUB_URL = "https://github.com/nonFeature/LiteGram"
CHANNEL_URL = "https://t.me/nonPlugins"
FORUM_URL = "https://t.me/nonForum"
TR_URL = "https://simplelocalize.io/community/?id=875374bde2f94aba99924a092317b3cc"
CHANNEL_PREVIEW = "@nonPlugins"
FORUM_PREVIEW = "@nonForum"
TR_PREVIEW = "SimpleLocalize"
GITHUB_PREVIEW = "GitHub"
WALLET_BOT_ID = 1985737506


# Even though camelCase isn't like python
# But it's looks overall better and etg uses the same format (consistency)
class Keys:
    # --- Settings Options ---
    hide_premium_row = "hidePremiumRow"
    hide_stars_row = "hideStarsRow"
    hide_wallet_row = "hideWalletRow"
    hide_business_row = "hideBusinessRow"
    hide_send_a_gift_row = "hideSendAGiftRow"
    hide_gift_market_row = "hideGiftMarketRow"
    hide_help_section = "hideHelpSection"

    # --- Wallet / Money Features Hiding ---
    hide_wallet_attach = "hideWalletAttach"
    hide_profile_balance = "hideProfileBalance"
    hide_profile_send_money = "hideProfileSendMoney"
    hide_chat_send_money = "hideChatSendMoney"

    # --- Category Link Aliases (deep links) ---
    chatSettings = "chatSettings"
    chatElementsSettings = "chatElementsSettings"
    emojiSettings = "emojiSettings"
    profileSettings = "profileSettings"
    interfaceSettings = "interfaceSettings"
    aboutSettings = "aboutSettings"

    # --- Drawer Options ---
    drawer_options = "drawerSettings"  # ETG
    hide_profile_actions_stream_button = "hideProfileActionsStreamButton"
    hide_profile_create_group_button = "hideProfileCreateGroupButton"

    # --- Chat List ---
    hide_stories = "hideStories"  # ETG
    hide_action_bar_status = "hideActionBarStatus"  # ETG
    hide_greeting_button = "hideGreetingButton"
    hide_group_stickers = "hideGroupStickers"
    hide_communities = "hideCommunities"
    hide_communities_badges = "hideCommunitiesBadges"
    hide_communities_profile = "hideCommunitiesProfile"
    hide_communities_cards = "hideCommunitiesCards"

    # --- Profile Buttons ---
    hide_profile_actions_stories_button = "hideProfileActionsStoriesButton"
    hide_profile_actions_gift_button = "hideProfileActionsGiftButton"

    # --- Profile Tabs ---
    hide_stories_tab = "hideStoriesTab"
    hide_gifts_tab = "hideGiftsTab"

    # --- Profile Appearance ---
    reply_elements = "replyElements"  # ETG
    hide_profile_background_emoji = "hideProfileBackgroundEmoji"
    hide_profile_pinned_gifts = "hideProfilePinnedGifts"
    hide_profile_colorful_background = "hideProfileColorfulBackground"
    hide_profile_editor_gifts = "hideProfileEditorGifts"
    hide_boost_badge = "hideBoostBadge"
    hide_profile_music = "hideProfileMusic"
    hide_profile_business = "hideProfileBusiness"

    hide_premium_emoji_keyboard = "hidePremiumEmojiKeyboard"
    hide_premium_emoji_reactions = "hidePremiumEmojiReactions"
    hide_premium_search = "hidePremiumSearch"
    hide_premium_suggestions = "hidePremiumSuggestions"
    PREMIUM_EMOJI_ROWS = (
        (hide_premium_emoji_keyboard, "hide_premium_emoji_keyboard"),
        (hide_premium_emoji_reactions, "hide_premium_emoji_reactions"),
        (hide_premium_search, "hide_premium_search"),
        (hide_premium_suggestions, "hide_premium_suggestions"),
    )

    hide_premium_stickers_recent = "hidePremiumStickersRecent"
    hide_premium_stickers_search = "hidePremiumStickersSearch"
    hide_premium_stickers_grid = "hidePremiumStickersGrid"
    PREMIUM_STICKERS_ROWS = (
        (hide_premium_stickers_recent, "hide_premium_stickers_recent"),
        (hide_premium_stickers_search, "hide_premium_stickers_search"),
        (hide_premium_stickers_grid, "hide_premium_stickers_grid"),
    )

    hide_premium_badge = "hidePremiumBadge"
    hide_bot_verification = "hideBotVerification"

    # --- Premium Features Hiding ---
    hide_premium_features = "hidePremiumFeatures"
    hide_articles_editor = "hideArticlesEditor"
    simplified_articles_editor = "simplifiedArticlesEditor"
    hide_todo_button = "hideTodoButton"

    # --- AI Features ---
    ai_features = "aiFeatures"  # ETG
    feed_settings = "feedTelegramNews"  # ETG

    # --- Action Bar ---
    hide_action_bar_live_stream = "hideActionBarLiveStream"
    hide_action_bar_archived_stories = "hideActionBarArchivedStories"
    hide_action_bar_send_gift = "hideActionBarSendGift"
    hide_action_bar_boost_group = "hideActionBarBoostGroup"
    hide_action_bar_add_shortcut = "hideActionBarAddShortcut"
    hide_action_bar_report = "hideActionBarReport"
    hide_action_bar_clear_history = "hideActionBarClearHistory"

    # --- Gifts ---
    hide_bottom_gift_button = "hideBottomGiftButton"
    hide_gift_cards = "hideGiftCards"
    hide_giveaway_cards = "hideGiveawayCards"
    hide_transfer_cards = "hideTransferCards"
    hide_collectible_status = "hideCollectibleStatus"
    hide_stars_rating = "hideStarsRating"
    hide_star_reaction = "hideStarReaction"

    # --- Emoji Search Options ---
    hide_emoji_search = "hideEmojiSearch"

    # --- Debug Logging ---
    enable_debug_logs = "enableDebugLogs"

    # --- Settings Option Rows (shared between ui/settings and utils/settings_utils) ---
    # (setting key, locale text key); locale key is None when the label comes from
    # the app itself (see APP_STRING_ROWS).
    SETTINGS_OPTION_ROWS = (
        (hide_wallet_row, None),
        (hide_premium_row, None),
        (hide_stars_row, None),
        (hide_business_row, None),
        (hide_send_a_gift_row, None),
        (hide_help_section, "hide_help_section"),
    )
    # hide_gift_market_row is added on 13.5.0+ only (see ui/settings.py).

    # --- Labels taken from the app's own localization ---
    # Rows that mirror an app UI entry: the label is the app's string resource, shown
    # quoted, so it always matches the app language and is not translated by LiteGram.
    # (setting key, string resource, English fallback for clients without the resource)
    APP_STRING_ROWS = (
        (hide_wallet_row, "WalletAttachMoney", "Money"),
        (hide_premium_row, "TelegramPremium", "Telegram Premium"),
        (hide_stars_row, "TelegramStars", "Telegram Stars"),
        (hide_business_row, "TelegramBusiness", "Telegram Business"),
        (hide_send_a_gift_row, "SendAGift", "Send a Gift"),
        (hide_gift_market_row, "WalletOnchainGiftTitle", "Gift Market"),
        (hide_action_bar_archived_stories, "OpenChannelArchiveStories", "Archived Stories"),
        (hide_action_bar_send_gift, "SendAGift", "Send a Gift"),
        (hide_action_bar_boost_group, "BoostingBoostGroupMenu", "Boost Group"),
        (hide_action_bar_add_shortcut, "AddShortcut", "Add to Home screen"),
        (hide_action_bar_report, "ReportChat", "Report"),
        (hide_action_bar_clear_history, "ClearHistory", "Clear history"),
        (hide_stories, "HideStories", "Hide Stories"),
        (hide_action_bar_status, "HideActionBarStatus", "Hide Status"),
        (feed_settings, "FeedTelegramNews", "Telegram News"),
        (ai_features, "TelegramAIFeatures", "Telegram AI Features"),
    )

    # Locale text of these rows is a format string whose {0}, {1}... are filled with
    # the app's own localized strings: (setting key, (resource, ...), (fallback, ...)).
    APP_STRING_TEMPLATE_ROWS = (
        (hide_help_section, ("SettingsHelp",), ("Help",)),
        (hide_action_bar_live_stream, ("VoipChannelStartVoiceChat", "VoipGroupVideoChat"), ("Start Live Stream", "Video Chat")),
    )

    ACTION_BAR_ROWS = (
        (hide_action_bar_live_stream, "hide_action_bar_live_stream"),
        (hide_action_bar_archived_stories, None),
        (hide_action_bar_send_gift, None),
        (hide_action_bar_boost_group, None),
        (hide_action_bar_add_shortcut, None),
        (hide_action_bar_report, None),
        (hide_action_bar_clear_history, None),
    )

    # --- Keys edited via the checkbox sheets (stored as bool) ---
    HIDE_GROUP_KEYS = tuple(key for key, _ in SETTINGS_OPTION_ROWS + PREMIUM_EMOJI_ROWS + PREMIUM_STICKERS_ROWS + ACTION_BAR_ROWS)
