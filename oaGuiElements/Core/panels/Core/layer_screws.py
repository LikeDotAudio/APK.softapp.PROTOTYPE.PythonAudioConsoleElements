# Part of the APK.audio project — http://APK.audio — made by Anthony Kuzub
# MIT Licence. Free, for everyone, for ever. Full text in LICENSE at the root.
# Core/layer_screws.py
# Author: Anthony Peter Kuzub
# Version: 1.0.0
#
# Description: Brief summary of purpose

import random

from PIL import Image

from oaGuiElements.Core.panels.panel_screw.Core.screw_generator import ScrewGenerator


class ScrewLayer:
    @staticmethod
    def generate_screws(width, height, config, fold_configuration=None):
        layer = Image.new('RGBA', (width, height), (0,0,0,0))
        size, margin = int(config.get("size_px", 24)), 30

        # 1. Determine enabled locations from config
        loc_configuration = config.get("locations", ["top", "bottom", "middle"])
        if isinstance(loc_configuration, str): loc_configuration = [loc_configuration]
        loc_configuration = [location.lower() for location in loc_configuration]

        positions = []
        if "top" in loc_configuration:
            positions.extend([(margin, margin), (width-margin, margin)])
        if "bottom" in loc_configuration:
            positions.extend([(margin, height-margin), (width-margin, height-margin)])
        if "middle" in loc_configuration:
            positions.extend([(width//2, margin), (width//2, height-margin)])

        # 2. Check for Metal Fold Repetition
        if fold_configuration and fold_configuration.get("enabled") and fold_configuration.get("repeat_screws"):
            for crease in fold_configuration.get("creases", []):
                orientation = crease.get("orientation", "vertical").lower()
                position_percent = float(crease.get("position_pct", 0.5))

                if orientation == "vertical":
                    x = int(width * position_percent)
                    if "top" in loc_configuration: positions.append((x, margin))
                    if "bottom" in loc_configuration: positions.append((x, height-margin))
                else:
                    # Horizontal Fold Repetition (Screws on Left and Right)
                    # We place them ABOVE and BELOW the fold to secure both panels.
                    y = int(height * position_percent)
                    # Screws in bottom of upper panel
                    positions.append((margin, y - margin))
                    positions.append((width - margin, y - margin))
                    # Screws in top of lower panel
                    positions.append((margin, y + margin))
                    positions.append((width - margin, y + margin))

        # 3. Draw Screws
        for cx, cy in positions:
            image = ScrewGenerator.generate_screw(size, {**config, "angle": random.randint(0, 90)})
            layer.alpha_composite(image, (cx - image.width // 2, cy - image.height // 2))

        return layer
