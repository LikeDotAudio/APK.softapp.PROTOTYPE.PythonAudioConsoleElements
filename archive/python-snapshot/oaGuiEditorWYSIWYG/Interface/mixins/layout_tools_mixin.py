# Part of the APK.audio project — http://APK.audio — made by Anthony Kuzub
# MIT Licence. Free, for everyone, for ever. Full text in LICENSE at the root.
# Interface/mixins/layout_tools_mixin.py
# Author: Anthony Peter Kuzub
# Version: 20260416.Interface.1
#
# Description: Quick Alignment and Sticky UI tools for the properties panel.

from ...Core.state import state_manager
from ..renderers.alignment_renderer import AlignmentRenderer
from ..renderers.sticky_renderer import StickyRenderer


class LayoutToolsMixin:
    """Provides Quick Alignment and Sticky UI tools for the properties panel."""

    def _render_alignment_quick_tools(self, data, container):
        layout = data.get("layout", {})
        align = str(layout.get("align", "")).lower()
        self._align_buttons = AlignmentRenderer.render(container, align, self._set_align)

    def _render_sticky_quick_tools(self, data, container):
        layout = data.get("layout", {})
        stretch = str(layout.get("stretch", "")).lower()
        self._sticky_buttons = StickyRenderer.render(container, stretch, self._set_sticky_preset)

    def _set_align(self, mode):
        current_data = state_manager.get_value_at_path(self.focused_path)
        curr_layout = current_data.get("layout", {})
        current_align = set(str(curr_layout.get("align", "")).lower().split())
        current_stretch = set(str(curr_layout.get("stretch", "")).lower().split())

        if mode == "L":
            if "left" in current_align: current_align.discard("left")
            else: current_align.discard("right"); current_align.add("left"); current_stretch.discard("width"); current_stretch.discard("both")
        elif mode == "R":
            if "right" in current_align: current_align.discard("right")
            else: current_align.discard("left"); current_align.add("right"); current_stretch.discard("width"); current_stretch.discard("both")
        elif mode == "T":
            if "top" in current_align: current_align.discard("top")
            else: current_align.discard("bottom"); current_align.add("top"); current_stretch.discard("height"); current_stretch.discard("both")
        elif mode == "B":
            if "bottom" in current_align: current_align.discard("bottom")
            else: current_align.discard("top"); current_align.add("bottom"); current_stretch.discard("height"); current_stretch.discard("both")
        elif mode == "C": current_align.clear()

        new_align = " ".join(sorted(list(current_align)))
        new_stretch = " ".join(sorted(list(current_stretch)))
        state_manager.update_state({"align": new_align, "stretch": new_stretch}, path=f"{self.focused_path}.layout", source=self)

        AlignmentRenderer.update_highlights(self._align_buttons, new_align)
        StickyRenderer.update_highlights(self._sticky_buttons, new_stretch)
        self._request_debounced_refresh()

    def _set_sticky_preset(self, mode):
        current_data = state_manager.get_value_at_path(self.focused_path)
        curr_layout = current_data.get("layout", {})
        current_align = set(str(curr_layout.get("align", "")).lower().split())
        current_stretch = set(str(curr_layout.get("stretch", "")).lower().split())

        new_mode = mode.lower()
        if new_mode == "width":
            if "width" in current_stretch: current_stretch.discard("width")
            elif "both" in current_stretch: current_stretch.discard("both"); current_stretch.add("height")
            else: current_stretch.add("width"); current_align.discard("left"); current_align.discard("right")
        elif new_mode == "height":
            if "height" in current_stretch: current_stretch.discard("height")
            elif "both" in current_stretch: current_stretch.discard("both"); current_stretch.add("width")
            else: current_stretch.add("height"); current_align.discard("top"); current_align.discard("bottom")
        elif new_mode == "both":
            if "both" in current_stretch: current_stretch.clear()
            else: current_stretch = {"both"}; current_align.clear()
        else: current_stretch.clear()

        new_align = " ".join(sorted(list(current_align)))
        new_stretch = " ".join(sorted(list(current_stretch)))
        state_manager.update_state({"align": new_align, "stretch": new_stretch}, path=f"{self.focused_path}.layout", source=self)

        AlignmentRenderer.update_highlights(self._align_buttons, new_align)
        StickyRenderer.update_highlights(self._sticky_buttons, new_stretch)
        self._request_debounced_refresh()
