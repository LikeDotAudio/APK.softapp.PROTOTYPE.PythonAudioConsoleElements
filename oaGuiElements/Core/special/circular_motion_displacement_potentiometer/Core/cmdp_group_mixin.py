# Part of the APK.audio project — http://APK.audio — made by Anthony Kuzub
# MIT Licence. Free, for everyone, for ever. Full text in LICENSE at the root.
# Core/cmdp_group_mixin.py
# Author: Anthony Peter Kuzub
# Version: 1.0.0
#
# Description: Brief summary of purpose

from tkinter import colorchooser, simpledialog

ACCENT_COLOR = "#f4902c"

class CMDPGroupMixin:
    """Handles visibility, soloing, coloring, and batch transformations for fader groups."""

    def click_group_vis(self, group_index):
        variable = self.group_variables[group_index]
        variable.set(not variable.get())
        self.update_group_btn_style(group_index)
        self._sync_group_visibility(group_index)

    def update_group_btn_style(self, group_index):
        is_vis = self.group_variables[group_index].get()
        self.group_buttons[group_index].config(bg=ACCENT_COLOR if is_vis else "#555", fg="black" if is_vis else "#888")

    def pick_group_color(self, group_index):
        current = self.groups[group_index]["color"]
        color = colorchooser.askcolor(initialcolor=current, title=f"Color: {self.groups[group_index]['name']}")
        if color[1]:
            new_column = color[1]
            self.groups[group_index]["color"] = new_column
            self.group_labels[group_index].config(fg=new_column)
            for f in self.faders:
                if f.group_index == group_index:
                    f.color_highlight = new_column; f.render()

    def solo_group(self, group_index):
        for i, variable in enumerate(self.group_variables):
            is_target = (i == group_index); variable.set(is_target); self.update_group_btn_style(i)
            self._sync_group_visibility(i)

    def rename_group(self, group_index, label):
        new = simpledialog.askstring("Rename", "New Name:", initialvalue=label.cget("text"))
        if new: label.config(text=new); self.groups[group_index]["name"] = new

    def select_group(self, group_index):
        self.selected_group = -1 if self.selected_group == group_index else group_index
        for i, label in enumerate(self.group_labels):
            label.config(bg=ACCENT_COLOR if i == self.selected_group else "#333",
                       fg="black" if i == self.selected_group else self.groups[i]["color"])
        self._refresh_table_view()

    def on_group_drag_start(self, event, group_index):
        self.group_drag_state = { "index": group_index, "startX": event.x_root }

    def on_group_drag_move(self, event):
        if self.group_drag_state:
            dx = event.x_root - self.group_drag_state["startX"]
            for f in self.faders:
                if f.group_index == self.group_drag_state["index"]:
                    f.angle += dx * 0.5; f.update_position(); f.render()
            self.group_drag_state["startX"] = event.x_root

    def _sync_group_visibility(self, group_index):
        visible = self.group_variables[group_index].get()
        for f in self.faders:
            if f.group_index == group_index: f.visible = visible; f.render()

    def _refresh_table_view(self):
        for item in self.tree.get_children(): self.tree.delete(item)
        for f in self.faders:
            if self.selected_group == -1 or f.group_index == self.selected_group:
                self.tree.insert("", "end", iid=str(f.widget_id),
                                 values=(f.widget_id+1, f.label, int(f.val_current), int(f.rot_current), int(f.angle)))
