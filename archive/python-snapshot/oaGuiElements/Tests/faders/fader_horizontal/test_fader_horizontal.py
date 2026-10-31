# Part of the APK.audio project — http://APK.audio — made by Anthony Kuzub
# MIT Licence. Free, for everyone, for ever. Full text in LICENSE at the root.
# fader_horizontal/test_fader_horizontal.py
# Author: Anthony Peter Kuzub
# Version: 1.0.0
#
# Description: Brief summary of purpose

import tkinter as tk
import unittest
from unittest.mock import MagicMock

from oaGuiElements.Core.faders.fader_horizontal.Core.fader_horizontal import (
    BuilderFaderHorizontalCreator,
    CustomHorizontalFaderFrame,
)


class TestFaderHorizontal(unittest.TestCase):
    def setUp(self):
        try:
            self.root = tk.Tk()
            self.root.withdraw()
        except:
            self.root = MagicMock()

        self.variable = tk.DoubleVar(master=self.root, value=50.0)
        self.config = {
            "label_active": "Test Horizontal Fader",
            "path": "test/horizontal_fader",
            "value_min": 0,
            "value_max": 100
        }
        self.mirror_engine = MagicMock()

        self.context = MagicMock()
        self.context.state_mirror_engine = self.mirror_engine
        self.context.base_mqtt_topic_from_path = "test/topic"

    def test_horizontal_fader_initialization(self):
        """Goal: Verify that CustomHorizontalFaderFrame initializes correctly."""
        fader = CustomHorizontalFaderFrame(
            master=self.root,
            variable=self.variable,
            config=self.config,
            path="test/horizontal_fader",
            state_mirror_engine=self.mirror_engine
        )
        self.assertEqual(fader.path, "test/horizontal_fader")
        self.assertEqual(fader.min_val, 0.0)

    def test_builder_creator_make(self):
        """Goal: Verify that BuilderFaderHorizontalCreator creates a horizontal fader frame."""
        fader = BuilderFaderHorizontalCreator.make(
            parent_widget=self.root,
            element_configuration=self.config,
            context=self.context
        )
        self.assertIsInstance(fader, CustomHorizontalFaderFrame)

    def tearDown(self):
        if hasattr(self.root, "destroy"):
            self.root.destroy()

if __name__ == "__main__":
    unittest.main()


class TestHorizontalFaderSettings(unittest.TestCase):
    """The zoo's pillar shape: `float()` used to receive the `value` dict."""

    def test_reads_the_zoo_pillars(self):
        import json
        from pathlib import Path
        from oaGuiElements.Core.faders.fader_horizontal.Core.fader_horizontal import read_fader_settings

        zoo = Path(__file__).resolve().parents[4] / "9_Zoo/0_Faders/6_horizontal/0_classic/horizontal.json"
        fields = json.loads(zoo.read_text())["Zoo_Faders_horizontal_classic"]["blocks"]["elements1"]["fields"]
        self.assertEqual(read_fader_settings(fields["pan_classic"]), (-100.0, 100.0, 0.0, 400.0, 80.0))

    def test_flat_keys_and_bare_value_still_read(self):
        from oaGuiElements.Core.faders.fader_horizontal.Core.fader_horizontal import read_fader_settings

        self.assertEqual(read_fader_settings({"value_min": 0, "value_max": 10, "value": 3}), (0.0, 10.0, 3.0, 200.0, 100.0))
        self.assertEqual(read_fader_settings({}), (0.0, 100.0, 50.0, 200.0, 100.0))
