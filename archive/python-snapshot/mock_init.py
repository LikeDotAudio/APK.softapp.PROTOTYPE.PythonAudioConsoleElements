# Part of the APK.audio project — http://APK.audio — made by Anthony Kuzub
# MIT Licence. Free, for everyone, for ever. Full text in LICENSE at the root.
"""The ONE stand-in for the sibling packages this tree imports but does not hold.

`conftest.py` imports it for pytest, `Elements.py` for the showcase and
`test_reg.py` for its smoke import -- three users, one finder. Each of the two
scripts used to carry its own copy with different shapes, so the showcase and
the tests were exercising different fakes.
"""
import sys
import types
from importlib.abc import MetaPathFinder, Loader
from importlib.machinery import ModuleSpec
from unittest.mock import MagicMock

class _StubMeta(type):
    """Any CLASS attribute a stub class lacks resolves to a MagicMock.

    `CacheImageStore.save_to_cache(...)`, `EngineVisualEffects.apply_transparency(...)`
    -- the tree calls static methods on the sibling classes it imports, and an
    empty `type()` answered every one with AttributeError. The metaclass is a
    subclass of `type`, so the tree can still INHERIT from a stub (alone or
    beside `tk.Frame`) without a metaclass conflict.
    """

    def __getattr__(cls, name):
        if name.startswith("__"):
            raise AttributeError(name)
        value = MagicMock(name=f"{cls.__name__}.{name}")
        setattr(cls, name, value)
        return value


class _Stub(metaclass=_StubMeta):
    """A sibling class stand-in: constructible with any arguments, subclassable."""

    def __init__(self, *args, **kwargs):
        pass


def _stub_class(name, **attrs):
    return _StubMeta(name, (_Stub,), attrs)


class _BaseWidgetCreator(_Stub):
    """`oaGui`'s builder base: `build`/`make` construct and run `_assemble_ui`.

    Every builder in `oaGuiElements` calls `Cls.build(...)` or `self.build(...)`
    and implements only `_assemble_ui`; a base without `build` failed every one.
    `_assemble_ui` answers `(frame, canvas)` and callers of `make` use the answer
    as ONE widget (`vu_widget = BuilderMeterNeedleCreator.make(...)` in
    meter_knob_with_vu_meter.py), so `build` hands back the frame.
    """

    @classmethod
    def build(cls, parent_widget, element_configuration, context=None, **kwargs):
        instance = cls()
        if not hasattr(instance, "_assemble_ui"):
            return None
        result = instance._assemble_ui(parent_widget, element_configuration, context, **kwargs)
        return result[0] if isinstance(result, tuple) else result


class _DeferredTaskHandler:
    """Defers through Tk's own `after` when the host is a widget, else drops it.

    Never at once: a widget defers its first draw because its geometry is not
    set yet (the knob's `dims`), and running it inline raised KeyError.
    """

    def _init_deferred_handler(self):
        pass

    def defer(self, ms, func, *args):
        after = getattr(self, "after", None)
        if callable(after):
            return after(ms, func, *args)
        return None

    def safe_after_cancel(self, after_id):
        cancel = getattr(self, "after_cancel", None)
        if after_id and callable(cancel):
            try:
                cancel(after_id)
            except Exception:
                pass

    def _cleanup_deferred_tasks(self):
        pass


def _canvas_button():
    """`oaGui`'s CanvasButton: a Tk Canvas with an active state and a label.

    The buttons here inherit from it and call `bind`, `set_active` and
    `set_text` in their own `__init__`; a bare stub had none of the three.
    Imported lazily so a headless import of this file never needs Tk.
    """
    import tkinter as tk

    class CanvasButton(tk.Canvas):
        def __init__(self, parent, *args, text="", command=None, width=100, height=50, **kwargs):
            super().__init__(parent, width=width, height=height, highlightthickness=0)
            self.text, self.command, self.is_active = text, command, False

        def set_active(self, active):
            self.is_active = bool(active)

        def set_text(self, text):
            self.text = text

    return CanvasButton


class _EventBus:
    """A real, minimal publish/subscribe bus with `oaComBroker`'s call shape."""

    def __init__(self):
        self._subs = {}

    def subscribe(self, topic, handler):
        self._subs.setdefault(topic, []).append(handler)

    def unsubscribe(self, topic, handler):
        if handler in self._subs.get(topic, []):
            self._subs[topic].remove(handler)

    def publish(self, topic, *args, **kwargs):
        for handler in list(self._subs.get(topic, [])):
            handler(*args, **kwargs)

    def reset(self):
        self._subs.clear()


class _Config(_Stub):
    """A configuration with nothing set: every `get` answers its default.

    A MagicMock here answered `config.get("width", 500)` with a MagicMock, and
    the first `max(…, 100)` on it raised TypeError.
    """

    _instance = None

    @classmethod
    def get_instance(cls):
        if cls._instance is None:
            cls._instance = cls()
        return cls._instance

    def get(self, key=None, default=None, *args, **kwargs):
        return default


class _WorkStealingPool(_Stub):
    """Runs a batch of (fn, args, kwargs) tasks in order, in this process."""

    def apply_batch(self, tasks):
        return [fn(*args, **kwargs) for fn, args, kwargs in tasks]


def _coerce_pixel_size(value, default):
    try:
        return int(float(value))
    except (TypeError, ValueError):
        return default


# The modules whose SHAPE the tree depends on -- a base class to inherit, a
# decorator that registers, a bus that delivers, a config that answers defaults.
# Everything not named here only has to exist (see `_any_attribute`).
def _get_text(value, default=""):
    """`oaGui`'s i18n lookup: a label answers ONE string, never a dict.

    The zoo writes labels as a pillar, `{"active": {"text": {"En": ..., "Fr":
    ...}}}`; once the normaliser has flattened it, `label_active` is the bare
    `{"En": ...}`. Answering the dict itself made `composite_horizontal_dial_value`
    call `.upper()` on it (45 Tk callback exceptions in a headless showcase run).
    Walk `active` -> `text`, then English (any case), else the first non-empty
    language, else the default.
    """
    for _ in range(4):
        if not isinstance(value, dict):
            break
        lowered = {str(k).lower(): v for k, v in value.items()}
        for key in ("active", "text", "en"):
            if lowered.get(key) not in (None, ""):
                value = lowered[key]
                break
        else:
            value = next((v for v in value.values() if v not in (None, "")), None)
    if isinstance(value, dict) or value in (None, ""):
        return default
    return value


def _value_to_pixel(value, min_val, max_val, span, reverse=False):
    """Linear value -> pixel offset inside `span`, clamped; `reverse` puts max at 0."""
    try:
        lo, hi, value, span = float(min_val), float(max_val), float(value), float(span)
    except (TypeError, ValueError):
        return 0.0
    ratio = 0.0 if hi == lo else min(1.0, max(0.0, (value - lo) / (hi - lo)))
    return span * (1.0 - ratio) if reverse else span * ratio


def _registry_store():
    def register(*names, **kwargs):
        def decorator(cls):
            for name in names:
                WIDGET_REGISTRY[name] = cls
            return cls
        return decorator
    return _stub_class("RegistryWidgetStore", register=staticmethod(register))


SHAPES = {
    "oaGui.Core.factory.base_widget_creator": lambda: {"BaseWidgetCreator": _BaseWidgetCreator},
    "oaGui.Core.factory.cache_image_store": lambda: {"CacheImageStore": _stub_class(
        "CacheImageStore",
        load_from_cache=staticmethod(lambda *a, **k: None),
        save_to_cache=staticmethod(lambda *a, **k: None))},
    "oaGui.Core.factory.button_canvas_base": lambda: {"CanvasButton": _canvas_button()},
    "oaGui.Workers.compositing.sync_behavior": lambda: {"SyncBehavior": _stub_class("SyncBehavior")},
    "oaGui.Hooks.registry.registry_widget_store": lambda: {"RegistryWidgetStore": _registry_store()},
    "oaGui.Methods.processing.deferred_task_handler": lambda: {"DeferredTaskHandler": _DeferredTaskHandler},
    "oaGui.Methods.formatting.i18n_utils": lambda: {"get_text": _get_text},
    "oaGui.Interface.math.coordinate_transformer": lambda: {"CoordinateTransformer": _stub_class(
        "CoordinateTransformer", value_to_pixel=staticmethod(_value_to_pixel))},
    "oaGui.FileReaders.standardizers.schema_utils": lambda: {"coerce_pixel_size": _coerce_pixel_size},
    "oaStyle.Core.style": lambda: {"DEFAULT_THEME": "dark", "THEMES": {"dark": {"bg": "#1a1a1a", "fg": "#c9d1d9"}}},
    "oaConfigurationManager.FileReaders.config_reader": lambda: {"Config": _Config},
    "oaLogging.Methods.matrix_gate": lambda: {
        "is_debug_allowed": lambda *a, **k: False, "matrix_log": lambda *a, **k: None},
    "oaComBroker.Core.event_bus": lambda: {"event_bus": _EventBus()},
    "oaStateCache.Core.work_stealing_pool": lambda: {"WorkStealingPool": _WorkStealingPool},
}


class MockLoader(Loader):
    def create_module(self, specification):
        mod = types.ModuleType(specification.name)
        mod.__path__ = []
        # A package pytest walks needs a __file__ it can stat-adjacent reason
        # about. Without one, rootdir resolution raises AttributeError DURING
        # COLLECTION, which reads as a broken test rather than a stub package.
        mod.__file__ = f"<mock {specification.name}>"
        return mod

    def exec_module(self, mod):
        fullname = mod.__name__

        # ANY attribute of a mocked module resolves unless SHAPES names it.
        # A CapWords name is a class, and this tree INHERITS from the ones it
        # imports -- a MagicMock cannot be a base class ("metaclass conflict"),
        # so it gets a `_Stub` class. CapWords, but not SCREAMING_CASE:
        # `WYSIWYG_LOGGER` is a constant it calls `.bind()` on. Everything else
        # gets a MagicMock.
        def _any_attribute(name):
            if name.startswith("__"):
                raise AttributeError(name)
            if name[:1].isupper() and not name.isupper():
                value = _stub_class(name)
            else:
                value = MagicMock(name=f"{fullname}.{name}")
            setattr(mod, name, value)
            return value
        mod.__getattr__ = _any_attribute

        shape = SHAPES.get(fullname)
        if shape:
            for name, value in shape().items():
                setattr(mod, name, value)

class MockFinder(MetaPathFinder):
    """Stand in for the seven sibling packages that are not in this repository.

    MATCHES ON A PACKAGE BOUNDARY, not a string prefix. `startswith("oaGui")`
    also matches `oaGuiElements` and `oaGuiEditorWYSIWYG` -- THIS TREE'S OWN TWO
    PACKAGES -- so the finder mocked the code under test. Nothing showed it
    while `mock_init` was never imported; the moment a conftest.py loaded it,
    pytest reported `import file mismatch` on every test under `oaGuiElements/`
    and named a `__file__` reading `<mock oaGuiElements...>`.
    """

    MOCKED = ("oaGui", "oaConfigurationManager", "oaStyle", "oaLogging",
              "oaComBroker", "oaComProtocols", "oaStateCache", "loguru")

    def find_spec(self, fullname, path, target=None):
        root = fullname.split(".", 1)[0]
        if root not in self.MOCKED:
            return None
        # A NAME THE PARENT ALREADY HOLDS IS NOT A SUBMODULE. `patch(
        # "oaComBroker.Core.event_bus.event_bus.publish")` resolves its target
        # by trying to IMPORT `...event_bus.event_bus` first; answering that with
        # a fresh stub package made the patch land on a module nobody uses, and
        # the code under test kept calling the real bus object.
        parent, _, leaf = fullname.rpartition(".")
        held = sys.modules.get(parent)
        if held is not None and leaf in vars(held) and not isinstance(vars(held)[leaf], types.ModuleType):
            return None
        return ModuleSpec(fullname, MockLoader(), is_package=True)

WIDGET_REGISTRY = {}
if not any(isinstance(f, MockFinder) for f in sys.meta_path):
    sys.meta_path.insert(0, MockFinder())
