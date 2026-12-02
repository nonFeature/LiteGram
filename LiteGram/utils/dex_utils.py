import base64
import hashlib
import threading
import traceback
import zlib
from typing import Any

from hook_utils import find_class

from LiteGram.data.dex import DEX_DATA, DEX_HASH
from LiteGram.utils.log_utils import log_debug, log_error, log_info

ENTRY_CLASS = "non.feature.litegram.core.LiteGramBridge"


class NativeBridge:
    def __init__(self, entry_class: str = ENTRY_CLASS):
        self.entry_class = entry_class
        self.clazz: Any = None
        self.loader: Any = None
        self.loaded: bool = False
        self._method_cache: dict[tuple[str, int], Any] = {}
        self._lock = threading.RLock()
        self._generation = 0
        self._loading = False
        self._pending: list[tuple[str, tuple[Any, ...]]] = []

    def load(self, plugin: Any = None, force: bool = False) -> None:
        """Unpacks and loads the DEX in a background thread; returns immediately."""
        if not DEX_DATA:
            return
        with self._lock:
            if self._loading:
                return
            if self.loaded:
                if not force:
                    return
                self._stop_core()
            self._generation += 1
            generation = self._generation
            self._loading = True
        threading.Thread(target=self._load_worker, args=(plugin, generation), daemon=True).start()

    def _load_worker(self, plugin: Any, generation: int) -> None:
        try:
            ApplicationLoader = find_class("org.telegram.messenger.ApplicationLoader")
            if not ApplicationLoader:
                return
            context = getattr(ApplicationLoader, "applicationContext", None)
            parent_loader = None
            if context:
                try:
                    parent_loader = context.getClassLoader()
                except Exception:
                    parent_loader = None
            if parent_loader is None and hasattr(ApplicationLoader, "getClass"):
                try:
                    parent_loader = ApplicationLoader.getClass().getClassLoader()
                except Exception:
                    parent_loader = None
            if not parent_loader:
                return

            try:
                dex_bytes = zlib.decompress(base64.b64decode(DEX_DATA), -15)
            except Exception as decode_error:
                if plugin:
                    plugin.log(f"[LiteGram] Failed to unpack DEX: {decode_error}")
                return

            if hashlib.sha256(dex_bytes).hexdigest() != DEX_HASH:
                if plugin:
                    plugin.log("[LiteGram] Security Error: DEX hash mismatch!")
                return

            ByteBuffer = find_class("java.nio.ByteBuffer")
            InMemoryDexClassLoader = find_class("dalvik.system.InMemoryDexClassLoader")
            clazz = None
            loader = None
            if InMemoryDexClassLoader and ByteBuffer:
                try:
                    loader = InMemoryDexClassLoader(ByteBuffer.wrap(dex_bytes), parent_loader)
                    clazz = loader.loadClass(self.entry_class)
                except Exception:
                    clazz = None
                    loader = None

            if clazz is None and context:
                cache_dir = context.getCacheDir().getAbsolutePath()
                code_cache = context.getCodeCacheDir().getAbsolutePath()
                dex_path = f"{cache_dir}/litegram_{DEX_HASH[:12]}.dex"
                with open(dex_path, "wb") as f:
                    f.write(dex_bytes)
                DexClassLoader = find_class("dalvik.system.DexClassLoader")
                if DexClassLoader:
                    loader = DexClassLoader(dex_path, code_cache, None, parent_loader)
                    clazz = loader.loadClass(self.entry_class)

            if clazz is None:
                return

            with self._lock:
                if generation != self._generation:
                    return
                self.clazz = clazz
                self.loader = loader
                self._method_cache.clear()

            self._invoke("load", parent_loader, clazz=clazz)

            pending: list[tuple[str, tuple[Any, ...]]] = []
            with self._lock:
                stale = generation != self._generation
                if not stale:
                    self.loaded = True
                    pending, self._pending = self._pending, []

            if stale:
                with self._lock:
                    if self.clazz is clazz:
                        self.clazz = None
                        self.loader = None
                        self._method_cache.clear()
                        orphaned = True
                    else:
                        orphaned = self.clazz is None and not self._loading
                if orphaned:
                    try:
                        self._invoke("unload", clazz=clazz)
                    except Exception:
                        pass
                return

            log_info("DEX", "Core DEX bridge loaded successfully.")
            if plugin:
                plugin.log("[LiteGram] Core DEX bridge loaded successfully.")
            for method_name, call_args in pending:
                self._dispatch(method_name, *call_args)
        except Exception as e:
            with self._lock:
                current = generation == self._generation
                if current:
                    try:
                        self._invoke("unload")
                    except Exception:
                        pass
                    self.loaded = False
                    self.clazz = None
                    self.loader = None
                    self._method_cache.clear()
            if current:
                log_error("DEX", f"Failed to load Core DEX bridge: {e}")
                if plugin:
                    plugin.log(f"[LiteGram] Failed to load Core DEX bridge: {e}\n{traceback.format_exc()}")
        finally:
            with self._lock:
                if generation == self._generation:
                    self._loading = False

    def _stop_core(self) -> None:
        if self.clazz is not None and self.loaded:
            try:
                self._invoke("unload")
            except Exception:
                pass
        self.loaded = False
        self.clazz = None
        self.loader = None
        self._method_cache.clear()
        self._pending.clear()
        self._generation += 1
        self._loading = False

    def _dispatch(self, method_name: str, *args: Any) -> None:
        with self._lock:
            if self.clazz is None or not self.loaded:
                if self._loading:
                    self._pending.append((method_name, args))
                return
        try:
            self._invoke(method_name, *args)
        except Exception as e:
            log_error("DEX", f"{method_name} failed: {e}")

    def unload(self) -> None:
        with self._lock:
            was_loaded = self.loaded
            self._stop_core()
        if was_loaded:
            log_info("DEX", "Core DEX bridge unloaded.")

    def set_flag(self, name: str, enabled: bool) -> None:
        self._dispatch("setFlag", str(name), bool(enabled))
        log_debug("DEX", f"set_flag({name}, {enabled})")

    def is_loaded(self) -> bool:
        return self.loaded and self.clazz is not None

    def _invoke(self, method_name: str, *args: Any, clazz: Any = None) -> Any:
        target_clazz = clazz if clazz is not None else self.clazz
        if target_clazz is None:
            raise RuntimeError("DEX class is not loaded")
        cache_key = (method_name, len(args))
        cached = self._method_cache.get(cache_key)
        if not cached:
            for method in target_clazz.getDeclaredMethods():
                if str(method.getName()) == method_name and len(method.getParameterTypes()) == len(args):
                    method.setAccessible(True)
                    param_type_names = [str(pt.getName()) for pt in method.getParameterTypes()]
                    cached = (method, param_type_names)
                    self._method_cache[cache_key] = cached
                    break
            if not cached:
                raise RuntimeError(f"method not found: {method_name}/{len(args)}")

        method, param_type_names = cached
        converted_args = []
        BooleanClass = find_class("java.lang.Boolean")
        IntegerClass = find_class("java.lang.Integer")
        LongClass = find_class("java.lang.Long")

        for i, arg in enumerate(args):
            pt = param_type_names[i]
            if pt in ("boolean", "java.lang.Boolean") and BooleanClass:
                converted_args.append(BooleanClass.valueOf(bool(arg)))
            elif pt in ("int", "java.lang.Integer") and IntegerClass:
                converted_args.append(IntegerClass.valueOf(int(arg)))
            elif pt in ("long", "java.lang.Long") and LongClass:
                converted_args.append(LongClass.valueOf(int(arg)))
            elif pt in ("java.lang.String", "str"):
                converted_args.append(str(arg))
            else:
                converted_args.append(arg)

        target = None
        try:
            target = target_clazz.getField("INSTANCE").get(None)
        except Exception:
            pass
        return method.invoke(target, *converted_args)


dex_bridge = NativeBridge(ENTRY_CLASS)


def get_dex_class_loader(plugin: Any = None) -> Any:
    if not dex_bridge.is_loaded():
        dex_bridge.load(plugin)
    return dex_bridge.loader


def load_dex_class(class_name: str, plugin: Any = None) -> Any | None:
    loader = get_dex_class_loader(plugin)
    if not loader:
        return None
    try:
        return loader.loadClass(class_name)
    except Exception:
        return None


def unload_all_dex() -> None:
    dex_bridge.unload()
