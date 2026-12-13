# type: ignore
import weakref

from com.exteragram.messenger.plugins import PluginsController
from hook_utils import find_class, get_private_field
from java import dynamic_proxy, jint
from ui.bulletin import BulletinHelper

from LiteGram.data.constants import Keys
from LiteGram.header import __icon__, __id__, __name__
from LiteGram.i18n.i18n import refresh_language, t
from LiteGram.utils.xposed_utils import BaseHook

_DEBUG_ICON = "feature_plugins/9"
_logo_long_click_cls = []


def _get_header_icon(plugin) -> str:
    if plugin is not None and bool(plugin.get_setting(Keys.enable_debug_logs, False)):
        return _DEBUG_ICON
    return __icon__


def _set_header_icon(imageView, icon_spec: str) -> None:
    if not icon_spec or "/" not in icon_spec:
        return
    try:
        pack_name, sticker_index_str = icon_spec.rsplit("/", 1)
        sticker_index = int(sticker_index_str.strip())

        MediaDataController = find_class("org.telegram.messenger.MediaDataController")
        UserConfig = find_class("org.telegram.messenger.UserConfig")
        Theme = find_class("org.telegram.ui.ActionBar.Theme")
        account = int(getattr(UserConfig, "selectedAccount", 0))

        if not MediaDataController:
            return
        mdc = MediaDataController.getInstance(account)
        if not mdc:
            return

        loaded = False
        try:
            mdc.setPlaceholderImageByIndex(imageView, pack_name, jint(sticker_index), "108_108")
            loaded = True
        except Exception:
            try:
                mdc.setPlaceholderImageByIndex(imageView, pack_name, sticker_index, "108_108")
                loaded = True
            except Exception:
                pass

        if not loaded:
            ss = mdc.getStickerSetByName(pack_name) or mdc.getStickerSetByEmojiOrName(pack_name)
            if ss and ss.documents and ss.documents.size() > 0:
                idx = min(sticker_index, ss.documents.size() - 1)
                doc = ss.documents.get(idx)
                if doc:
                    ImageLocation = find_class("org.telegram.messenger.ImageLocation")
                    DocumentObject = find_class("org.telegram.messenger.DocumentObject")
                    thumb = DocumentObject.getSvgThumb(doc, Theme.key_windowBackgroundWhiteGrayIcon, 0.2) if DocumentObject and Theme else None
                    if ImageLocation:
                        imageView.setImage(
                            ImageLocation.getForDocument(doc),
                            "108_108",
                            thumb,
                            0,
                            doc,
                        )
        try:
            imageView.invalidate()
        except Exception:
            pass
    except Exception:
        pass


def _toggle_debug_logs(plugin_ref, view=None) -> None:
    plugin = plugin_ref()
    if not plugin:
        return
    new_val = not bool(plugin.get_setting(Keys.enable_debug_logs, False))
    plugin.set_setting(Keys.enable_debug_logs, new_val, reload_settings=False)
    if view is not None:
        _set_header_icon(view, _DEBUG_ICON if new_val else __icon__)
    try:
        if view is not None:
            HapticFeedbackConstants = find_class("android.view.HapticFeedbackConstants")
            if HapticFeedbackConstants:
                view.performHapticFeedback(HapticFeedbackConstants.LONG_PRESS)
    except Exception:
        pass
    BulletinHelper.show_info(t("debug_logs_enabled") if new_val else t("debug_logs_disabled"))


def _make_logo_long_click_listener(plugin_ref):
    if not _logo_long_click_cls:
        OnLongClickListener = find_class("android.view.View$OnLongClickListener")
        if not OnLongClickListener:
            return None

        class _LogoLongClickListener(dynamic_proxy(OnLongClickListener)):
            def __init__(self, ref):
                super().__init__()
                self._plugin_ref = ref

            def onLongClick(self, view):
                try:
                    _toggle_debug_logs(self._plugin_ref, view)
                except Exception:
                    pass
                return True

        _logo_long_click_cls.append(_LogoLongClickListener)
    return _logo_long_click_cls[0](plugin_ref)


class LiteGramSettingsHeaderHook(BaseHook):
    def __init__(self, plugin):
        super().__init__(plugin)
        self._plugin_ref = weakref.ref(plugin)

    def after_hooked_method(self, param):
        try:
            plugin = self._plugin_ref()
            if not plugin:
                return

            activity = param.thisObject
            items = param.args[0]
            if not items or items.size() == 0:
                return

            plugin_obj = get_private_field(activity, "plugin")
            if not plugin_obj or str(plugin_obj.getId()) != __id__:
                return

            # exteraGram reuses the last list returned by create_settings().
            if refresh_language():
                PluginsController.getInstance().loadPluginSettings(__id__)

            if get_private_field(activity, "createSubFragmentCallback") is not None:
                return

            header = _create_litegram_settings_header(activity.getContext(), self._plugin_ref)
            if header:
                from com.exteragram.messenger.plugins.models import HeaderSetting
                from org.telegram.ui.Components import UItem

                item = UItem.asCustom(header)
                item.settingItem = HeaderSetting("litegram_header")
                try:
                    item.setTransparent(True)
                except Exception:
                    pass
                items.add(0, item)
                items.add(1, UItem.asShadow())
        except Exception:
            pass


def _create_litegram_settings_header(context, plugin_ref=None):
    try:
        FrameLayout = find_class("android.widget.FrameLayout")
        container = FrameLayout(context)

        Theme = find_class("org.telegram.ui.ActionBar.Theme")
        AndroidUtilities = find_class("org.telegram.messenger.AndroidUtilities")
        LayoutHelper = find_class("org.telegram.ui.Components.LayoutHelper")
        Gravity = find_class("android.view.Gravity")

        BackupImageView = find_class("org.telegram.ui.Components.BackupImageView")
        imageView = BackupImageView(context)
        imageView.setRoundRadius(AndroidUtilities.dp(16))

        try:
            receiver = imageView.getImageReceiver()
            if receiver:
                receiver.setAutoRepeat(1)
        except Exception:
            pass

        plugin = plugin_ref() if plugin_ref is not None else None
        _set_header_icon(imageView, _get_header_icon(plugin))

        if plugin_ref is not None:
            listener = _make_logo_long_click_listener(plugin_ref)
            if listener is not None:
                try:
                    imageView.setClickable(True)
                    imageView.setLongClickable(True)
                    imageView.setOnLongClickListener(listener)
                except Exception:
                    pass

        container.addView(imageView, LayoutHelper.createFrame(108, 108, Gravity.CENTER | Gravity.TOP, 0, 20, 0, 0))

        TextView = find_class("android.widget.TextView")
        TypedValue = find_class("android.util.TypedValue")

        title = TextView(context)
        title.setTextColor(Theme.getColor(Theme.key_windowBackgroundWhiteBlackText))
        title.setTypeface(AndroidUtilities.getTypeface(AndroidUtilities.TYPEFACE_ROBOTO_MEDIUM))
        title.setTextSize(TypedValue.COMPLEX_UNIT_DIP, 22)
        title.setText(__name__)
        title.setSingleLine(True)
        title.setGravity(Gravity.CENTER)
        container.addView(title, LayoutHelper.createFrame(-2, -2, Gravity.CENTER | Gravity.TOP, 50, 145, 50, 0))

        subtitle = TextView(context)
        subtitle.setTextColor(Theme.getColor(Theme.key_windowBackgroundWhiteGrayText))
        subtitle.setTextSize(TypedValue.COMPLEX_UNIT_DIP, 14)
        subtitle.setText(t("plugin_description"))
        subtitle.setGravity(Gravity.CENTER)
        container.addView(subtitle, LayoutHelper.createFrame(-2, -2, Gravity.CENTER | Gravity.TOP, 60, 180, 60, 27))

        return container
    except Exception:
        return None


def register_settings_header(plugin):
    PSA = find_class("com.exteragram.messenger.plugins.ui.PluginSettingsActivity")
    if PSA:
        try:
            method = PSA.getClass().getDeclaredMethod("fillItems", find_class("java.util.ArrayList"), find_class("org.telegram.ui.Components.UniversalAdapter"))
            method.setAccessible(True)
            plugin.hook_method(method, LiteGramSettingsHeaderHook(plugin))
        except Exception:
            pass
