# Part of the APK.audio project — http://APK.audio — made by Anthony Kuzub
# MIT Licence. Free, for everyone, for ever. Full text in LICENSE at the root.
# Core/ui_components.py
# Author: Anthony Peter Kuzub
# Version: 1.0.0
#
# Description: Brief summary of purpose

import tkinter as tk
from tkinter import ttk


class CompositeUIComponents:
    """Builder methods for the sub-components of the composite fader."""

    @staticmethod
    def build_label(context):
        """Constructs the top-level label canvas."""
        f_label = tk.Canvas(context['sub_frame'], bd=0, highlightthickness=0, height=25, bg=context['p_bg'])
        f_label.grid(row=0, column=0, sticky="nsew", padx=5)
        context['trans_mgr'].apply_transparency(f_label, f_label, context['element_configuration'], context['builder_instance'])

        def draw_f_label(e=None):
            if not f_label.winfo_exists(): return
            f_label.delete("all")
            f_label.create_text(5, 23, text=context['label_text'].upper(), fill="#888888", font=("Helvetica", 8, "bold"), anchor="sw")
        f_label.bind("<Configure>", draw_f_label)
        return f_label, draw_f_label

    @staticmethod
    def build_entry(context):
        """Constructs the numeric entry field inside a container canvas."""
        value_container = tk.Canvas(context['sub_frame'], bd=0, highlightthickness=0, height=35, bg=context['p_bg'])
        value_container.grid(row=0, column=2, sticky="nsew", padx=5)

        v_config_exists = "value_config" in context['element_configuration']
        value_container._oca_path = f"{context['path']}.value_config" if v_config_exists else context['path']
        context['trans_mgr'].apply_transparency(value_container, value_container, context['element_configuration'], context['builder_instance'])

        clean_path = context['path'].replace('/', '_') if context['path'] else "default"
        style_name = f"CompVal.{clean_path}.TEntry"
        style = ttk.Style()

        def sync_entry_style():
            if not value_container.winfo_exists(): return
            background = value_container.cget("bg")
            style.configure(style_name, fieldbackground=background, foreground=context['v_text_color'],
                            insertcolor="white", font=("Helvetica", context['v_font_size']))

        entry = ttk.Entry(value_container, width=context['v_width'], style=style_name,
                          textvariable=context['entry_string_var'], justify=tk.CENTER)
        entry.place(relx=0.5, rely=0.5, anchor="center")

        entry.bind("<FocusOut>", context['on_manual_cb'])
        entry.bind("<Return>", context['on_manual_cb'])

        return value_container, entry, sync_entry_style

    @staticmethod
    def build_unit_label(context):
        """Constructs the units label canvas."""
        unit_label = tk.Canvas(context['sub_frame'], bd=0, highlightthickness=0, height=25, bg=context['p_bg'])
        unit_label.grid(row=1, column=2, sticky="nsew", padx=5)
        context['trans_mgr'].apply_transparency(unit_label, unit_label, context['element_configuration'], context['builder_instance'])

        def draw_unit_label(e=None):
            if not unit_label.winfo_exists(): return
            unit_label.delete("all")
            unit_label.create_text(unit_label.winfo_width()/2, 5, text=context['units_txt'],
                                   fill="#888888", font=("Helvetica", context['v_font_size']-1), anchor="n")
        unit_label.bind("<Configure>", draw_unit_label)
        return unit_label, draw_unit_label
