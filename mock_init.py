# Part of the APK.audio project — http://APK.audio — made by Anthony Kuzub
# MIT Licence. Free, for everyone, for ever. Full text in LICENSE at the root.
import sys
import types
from importlib.abc import MetaPathFinder, Loader
from importlib.machinery import ModuleSpec
from unittest.mock import MagicMock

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

        # ANY attribute of a mocked module resolves, to a MagicMock, unless one
        # of the branches below names it explicitly.
        #
        # Without this the loader produced an EMPTY module for every name it did
        # not have a branch for, so `from oaGui.X import Y` traded a
        # ModuleNotFoundError for an AttributeError and the file still failed to
        # collect. The named branches below are the ones whose SHAPE a test
        # depends on -- a base class to inherit, a decorator that registers, a
        # theme dict to read. Everything else only has to exist.
        def _any_attribute(name):
            if name.startswith("__"):
                raise AttributeError(name)
            # A CapWords name is a class, and this tree INHERITS from the ones it
            # imports. A MagicMock cannot be a base class -- Python raises
            # "metaclass conflict" -- so a name that looks like a class gets a
            # real empty type, which is what the explicit branches below do by
            # hand. Everything else gets a MagicMock.
            # CapWords, but not SCREAMING_CASE: `ActuatorButton` is a class this
            # tree subclasses; `WYSIWYG_LOGGER` is a constant it calls `.bind()`
            # on, and a bare type has no `.bind`.
            if name[:1].isupper() and not name.isupper():
                value = type(name, (object,), {})
            else:
                value = MagicMock(name=f"{fullname}.{name}")
            setattr(mod, name, value)
            return value
        mod.__getattr__ = _any_attribute

        if fullname == "oaGui.Core.factory.base_widget_creator":
            mod.BaseWidgetCreator = type("BaseWidgetCreator", (object,), {})
        elif fullname == "oaGui.Workers.compositing.sync_behavior":
            mod.SyncBehavior = type("SyncBehavior", (object,), {})
        elif fullname == "oaGui.Hooks.registry.registry_widget_store":
            def dummy_register(*args, **kwargs):
                def decorator(cls):
                    for name in args:
                        import sys
                        sys.modules['mock_init'].WIDGET_REGISTRY[name] = cls
                    return cls
                return decorator
            mod.RegistryWidgetStore = type("RegistryWidgetStore", (object,), {"register": dummy_register})
        elif fullname == "oaGui.Methods.processing.deferred_task_handler":
            class DummyDeferredTaskHandler:
                def _init_deferred_handler(self): pass
                def defer(self, ms, func, *args): pass
            mod.DeferredTaskHandler = DummyDeferredTaskHandler
        elif fullname == "oaGui.Methods.formatting.i18n_utils":
            mod.get_text = lambda x, default="": x or default
        elif fullname == "oaStyle.Core.style":
            mod.DEFAULT_THEME = "dark"
            mod.THEMES = {"dark": {}}
        elif fullname == "oaConfigurationManager.FileReaders.config_reader":
            class ConfigMock:
                @staticmethod
                def get_instance(): return MagicMock()
            mod.Config = ConfigMock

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
        if root in self.MOCKED:
            return ModuleSpec(fullname, MockLoader(), is_package=True)
        return None

WIDGET_REGISTRY = {}
sys.meta_path.insert(0, MockFinder())

print("MockImporter initialized successfully")
