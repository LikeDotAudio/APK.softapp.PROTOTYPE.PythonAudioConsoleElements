# Part of the APK.audio project — http://APK.audio — made by Anthony Kuzub
# MIT Licence. Free, for everyone, for ever. Full text in LICENSE at the root.
"""Importing the element package registers its builders.

The sibling packages are stood in for by `mock_init.py` (installed by
`conftest.py`); this file used to carry its own copy of that finder, installed
at import time, so merely COLLECTING it changed what every later test imported.
"""
import mock_init


def test_entry_import_registers_builders():
    import oaGuiElements.Entry  # noqa: F401 -- imported for its registrations
    assert mock_init.WIDGET_REGISTRY, "no builder registered itself on import"
