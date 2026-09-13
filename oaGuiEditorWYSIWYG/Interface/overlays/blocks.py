# Part of the APK.audio project — http://APK.audio — made by Anthony Kuzub
# MIT Licence. Free, for everyone, for ever. Full text in LICENSE at the root.
# layout_overlays/blocks.py
# Author: Anthony Peter Kuzub
# Version: 1.0.0
#
# Description: Brief summary of purpose

import tkinter as tk


def apply_design_overlay(layout, widget, path, is_focused, design_elements):
    """Handles tiered block shading using a background overlay."""

    background_overlay = tk.Frame(widget.master, bd=0, highlightthickness=0)
    background_overlay._is_design_overlay = True
    design_elements.append(background_overlay)

    def sync(x, y, width, height):
        if layout.show_blocks.get() and path:
            if ".fields." in path:
                # Nested Fields - Darker Shade
                background_overlay.config(bg="#1a1a1a")
            else:
                # Root Block - Base Shade
                background_overlay.config(bg="#3a3a3a")

            background_overlay.place(x=x, y=y, width=width, height=height)
            background_overlay.lower(widget) # Stay behind functional element
        else:
            background_overlay.place_forget()

    return sync
