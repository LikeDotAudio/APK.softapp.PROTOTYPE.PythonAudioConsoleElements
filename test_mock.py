# Part of the APK.audio project — http://APK.audio — made by Anthony Kuzub
# MIT Licence. Free, for everyone, for ever. Full text in LICENSE at the root.
"""The knob builder assembles its UI against the stand-in siblings.

This file used to overwrite `sys.modules['oaGui']` and seven more with bare
MagicMocks at import time. pytest imports every test file during collection,
so those entries replaced `mock_init.py`'s shaped stubs for the WHOLE run --
the meter-bar tests then failed only when run with everything else. It now
uses the one stand-in, `mock_init.py`, through `conftest.py`.
"""
import tkinter as tk

import pytest


def test_knob_assembles_ui():
    try:
        root = tk.Tk()
    except tk.TclError as e:
        pytest.skip(f"no display: {e}")
    try:
        from oaGuiElements.Core.Knobs.knob.Core.knob import BuilderKnobCreator
        frame, canvas = BuilderKnobCreator()._assemble_ui(root, {
            "width": 100, "height": 100, "value_default": 50,
            "value_min": 0, "value_max": 100, "label": "Test Knob",
        }, context=None)
        assert frame is not None and canvas is not None
    finally:
        root.destroy()
