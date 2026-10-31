# Part of the APK.audio project — http://APK.audio — made by Anthony Kuzub
# MIT Licence. Free, for everyone, for ever. Full text in LICENSE at the root.
# Core/listbox_sync_engine.py
# Author: Anthony Peter Kuzub
# Version: 1.0.0
#
# Description: Brief summary of purpose

import time
import tkinter as tk

import orjson


class ListboxSyncEngine:
    """Orchestrates synchronization between tk.StringVar, the Listbox widget, and MQTT topics."""

    @staticmethod
    def sync_listbox_to_variable(listbox, variable, options_map):
        """Updates the Listbox selection highlight to match the StringVar value."""
        value = variable.get()
        listbox.select_clear(0, tk.END)
        if not value: return

        target_label = None
        for k, option in options_map.items():
            if str(option.get("value", k)) == str(value):
                target_label = option.get("label_active", k); option["selected"] = "true"
            else: option["selected"] = "false"

        if target_label and target_label in listbox.get(0, tk.END):
            idx = listbox.get(0, tk.END).index(target_label)
            listbox.select_set(idx); listbox.see(idx)

    @staticmethod
    def handle_selection(listbox, variable, options_map, path, engine, base_topic):
        """Processes a manual UI selection and broadcasts state to multiple MQTT topics."""
        selection = listbox.curselection()
        if not selection: return
        label = listbox.get(selection[0])

        selected_key = next((k for k, option in options_map.items() if option.get("label_active", k) == label), None)
        if not selected_key: return

        value = options_map[selected_key].get("value", selected_key)

        # 1. Update selection status for ALL options via MQTT
        for k, option in options_map.items():
            tp = engine.calculate_topic(f"{path}/options/{k}/selected", base_topic)
            engine.publish_command(tp, orjson.dumps({"value": k == selected_key, "timestamp": time.time()}).decode())

        # 2. Update main variable
        variable.set(value)
