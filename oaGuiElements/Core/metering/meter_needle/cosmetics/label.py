# Part of the APK.audio project — http://APK.audio — made by Anthony Kuzub
# MIT Licence. Free, for everyone, for ever. Full text in LICENSE at the root.
# cosmetics/label.py
# Author: Anthony Peter Kuzub
# Version: 1.0.0
#
# Description: Brief summary of purpose


class BezelLabel:
    @staticmethod
    def draw(canvas, cx, cy, cosmetics, current_value=None):
        """
        Draws custom text labels on the meter face.
        Labels are defined in cosmetics['labels'] as a list of dictionaries.
        """
        labels = cosmetics.get("labels", [])
        if not labels:
            return

        default_color = cosmetics.get("colors", {}).get("foreground", "white")

        for label_configuration in labels:
            text = label_configuration.get("text", "")

            # --- Implement Value Overlay Logic ---
            if label_configuration.get("value_overlay", False) and current_value is not None:
                sig_fig = label_configuration.get("sig_fig", 3)
                try:
                    text = f"{float(current_value):.{sig_fig}f}"
                except (ValueError, TypeError):
                    text = str(current_value)

            if not text:
                continue

            # Position relative to pivot (cx, cy)
            rel_x = label_configuration.get("x", 0)
            rel_y = label_configuration.get("y", 0)

            x = cx + rel_x
            y = cy + rel_y

            # Style
            font_family = label_configuration.get("font", "Helvetica")
            font_size = label_configuration.get("size", 10)
            font_weight = label_configuration.get("weight", "normal")
            color = label_configuration.get("color", default_color)
            anchor = label_configuration.get("anchor", "center")

            font_specification = (font_family, font_size, font_weight)

            canvas.create_text(x, y, text=text, fill=color, font=font_specification, anchor=anchor, tags="nextgen_foreground")
