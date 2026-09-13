# Part of the APK.audio project — http://APK.audio — made by Anthony Kuzub
# MIT Licence. Free, for everyone, for ever. Full text in LICENSE at the root.
# Core/layout/ruler.py
# Author: Anthony Peter Kuzub
# Version: 1.0.0
#
# Description: Horizontal and Vertical rulers for the WYSIWYG editor.

import tkinter as tk

from oaLogging.Methods.matrix_gate import matrix_log


class Ruler(tk.Canvas):
    """A ruler widget that displays measurements in pixels."""
    def __init__(self, parent, orient="horizontal", **kwargs):
        self.orient = orient
        kwargs.setdefault("bg", "#1a1a1a")
        kwargs.setdefault("highlightthickness", 0)
        kwargs.setdefault("bd", 0)

        if self.orient == "horizontal":
            kwargs.setdefault("height", 20)
        else:
            kwargs.setdefault("width", 20)

        super().__init__(parent, **kwargs)
        self.offset = 0
        self.scale = 1.0
        self.grid_size = 100
        self.center_value = None
        self.bind("<Configure>", lambda e: self.redraw())

    def set_offset(self, offset):
        """Sets the scroll offset of the ruler."""
        self.offset = offset
        self.redraw()

    def set_center(self, value):
        """Sets the center point value to mark on the ruler."""
        self.center_value = value
        self.redraw()

    def redraw(self):
        """Redraws the ruler markings based on the current orientation."""
        try:
            self.delete("all")
            width, height = int(self.winfo_width()), int(self.winfo_height())

            if self.orient == "horizontal":
                self._draw_horizontal(width, height)
            else:
                self._draw_vertical(width, height)
        except Exception as e:
            matrix_log("ui", "wysiwyg", "redraw", f"Ruler redraw failed: {e}", "ERROR")

    def _draw_horizontal(self, width, height):
        """Draws the horizontal scale, markings, and center guide."""
        self.create_line(0, height-1, width, height-1, fill="#555555")
        start = int(-(self.offset % self.grid_size))
        step = max(1, int(self.grid_size // 10))

        for x in range(start, width, step):
            value = int(x + self.offset)
            self._draw_horizontal_tick(x, value, height)

        if self.center_value is not None:
            self._draw_horizontal_center(width, height)

    def _draw_horizontal_tick(self, x, value, height):
        """Draws a single horizontal tick mark and text if applicable."""
        if value % self.grid_size == 0:
            self.create_line(x, height-10, x, height, fill="#888888")
            self.create_text(x + 2, 2, text=str(value), anchor="nw", fill="#888888", font=("Arial", 6))
        elif value % (self.grid_size // 2) == 0:
            self.create_line(x, height-6, x, height, fill="#555555")
        else:
            self.create_line(x, height-3, x, height, fill="#333333")

    def _draw_horizontal_center(self, w, height):
        """Draws the magenta center marker for horizontal rulers."""
        cx = int(self.center_value - self.offset)
        if 0 <= cx <= w:
            self.create_polygon(cx-5, 0, cx+5, 0, cx, 8, fill="#FF00FF", tags="center_marker")
            self.create_line(cx, 8, cx, height, fill="#FF00FF", width=1, dash=(2, 2))

    def _draw_vertical(self, width, height):
        """Draws the vertical scale, markings, and center guide."""
        self.create_line(width-1, 0, width-1, height, fill="#555555")
        start = int(-(self.offset % self.grid_size))
        step = max(1, int(self.grid_size // 10))

        for y in range(start, height, step):
            value = int(y + self.offset)
            self._draw_vertical_tick(y, value, width)

        if self.center_value is not None:
            self._draw_vertical_center(width, height)

    def _draw_vertical_tick(self, y, value, width):
        """Draws a single vertical tick mark and text if applicable."""
        if value % self.grid_size == 0:
            self.create_line(width-10, y, width, y, fill="#888888")
            self.create_text(2, y + 2, text=str(value), anchor="nw", fill="#888888", font=("Arial", 6))
        elif value % (self.grid_size // 2) == 0:
            self.create_line(width-6, y, width, y, fill="#555555")
        else:
            self.create_line(width-3, y, width, y, fill="#333333")

    def _draw_vertical_center(self, width, h):
        """Draws the magenta center marker for vertical rulers."""
        cy = int(self.center_value - self.offset)
        if 0 <= cy <= h:
            self.create_polygon(0, cy-5, 0, cy+5, 8, cy, fill="#FF00FF", tags="center_marker")
            self.create_line(8, cy, width, cy, fill="#FF00FF", width=1, dash=(2, 2))
