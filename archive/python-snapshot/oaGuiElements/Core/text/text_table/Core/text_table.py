# Part of the APK.audio project — http://APK.audio — made by Anthony Kuzub
# MIT Licence. Free, for everyone, for ever. Full text in LICENSE at the root.
# text_table/text_table.py
import inspect

# Author: Anthony Peter Kuzub
# Version: 20260315.Modular.1
#
# Description: Modularized Editable Table Widget.
import tkinter as tk
from tkinter import ttk

import orjson

from oaConfigurationManager.FileReaders.config_reader import Config
from oaGui.Methods.formatting.i18n_utils import get_text

# --- Standard Debug Logging Setup ---
from oaLogging.Core.logger import builder_logger
from oaLogging.Methods.matrix_gate import matrix_log

app_constants = Config.get_instance()

from oaComProtocols.oaComMQTT.Core import mqtt_publisher_service
from oaGui.Workers.compositing.sync_behavior import SyncBehavior

# --- EXTRACTED CORE MODULES ---
from .table_csv_service import TableCSVService
from .table_editing import TableEditingManager
from .table_sync_engine import TableSyncEngine


class BuilderTextTableCreator(SyncBehavior):
    """Mixin for creating an editable table widget with CSV backup and MQTT sync."""

    @staticmethod
    def make(parent_widget, element_configuration, context=None, **kwargs):
        creator = BuilderTextTableCreator()
        return creator.make_text_table(parent_widget, element_configuration, context, **kwargs)

    def make_text_table(self, parent_widget, element_configuration, context=None, **kwargs):
        matrix_log("UI", "GUI_ELEMENTS", inspect.currentframe().f_code.co_name, "🔬🏗️📑 [BUILDER] Creating Table widget.", level="TRACE")

        ctx = context if context else type('obj', (object,), kwargs)()
        b_inst = ctx.builder_instance if hasattr(ctx, 'builder_instance') else ctx.app_instance

        # 1. Container & Scaffolding
        container = tk.Canvas(parent_widget, bd=0, highlightthickness=0, relief="flat")
        container.grid_rowconfigure(0, weight=1); container.grid_columnconfigure(0, weight=1)

        if hasattr(self, '_apply_transparency'): self._apply_transparency(container, container, element_configuration, b_inst)

        # ⚡ Path Resolution: Use config or passed kwargs
        path = element_configuration.get("path") or kwargs.get("path")
        abs_topic = ctx.state_mirror_engine.calculate_topic(path, ctx.base_mqtt_topic_from_path)
        csv_svc = TableCSVService(get_text(element_configuration.get("label_active"), "Table"))

        # 2. Treeview
        headers = element_configuration.get("headers", [])
        tree = ttk.Treeview(container, show="headings", columns=headers, height=element_configuration.get("height", 10), style="Custom.Treeview")
        for h in headers:
            tree.heading(h, text=h)
            tree.column(h, width=element_configuration.get("column_width", 120), anchor="w")

        vsb = ttk.Scrollbar(container, orient="vertical", command=tree.yview)
        hsb = ttk.Scrollbar(container, orient="horizontal", command=tree.xview)
        tree.configure(yscrollcommand=vsb.set, xscrollcommand=hsb.set)
        tree.grid(row=0, column=0, sticky="nsew"); vsb.grid(row=0, column=1, sticky="ns"); hsb.grid(row=1, column=0, sticky="ew")

        # 3. State & Sync
        item_map, device_key_map = {}, {}
        sync = TableSyncEngine(tree, item_map, device_key_map, abs_topic, csv_svc, builder_logger)
        tree.editor = TableEditingManager(tree, ctx.state_mirror_engine, abs_topic,
                                          allow_sort=element_configuration.get("allow_sort", True), allow_undo=element_configuration.get("allow_undo", True))

        def _on_csv_read():
            sync.is_reading_csv = True
            data = csv_svc.load()
            if data: sync.update_full(data)
            sync.is_reading_csv = False

        # 4. Buttons
        bf = tk.Frame(container); bf.grid(row=2, column=0, columnspan=2, sticky="ew", pady=(5,0))
        btns = [("Write CSV", lambda: csv_svc.save(tree["columns"], item_map)), ("Read CSV", _on_csv_read),
                ("Add Row", tree.editor.add_row), ("Delete Row", tree.editor.delete_selection), ("Undo", tree.editor.undo)]
        for label, command in btns:
            if element_configuration.get(label.replace(" ", "_"), True): ttk.Button(bf, text=label, command=command).pack(side=tk.LEFT, padx=2)

        def sync_background():
            background = container.cget("bg"); bf.config(bg=background); ttk.Style().configure("Custom.Treeview", background=background, fieldbackground=background)
        container._draw = sync_background

        # 5. Events & Registration
        def _on_select(e):
            sel = tree.selection()
            if sel and path:
                sd = item_map.get(sel[0]); tp = context.state_mirror_engine.calculate_topic(f"{path}/selected", context.base_mqtt_topic_from_path)
                mqtt_publisher_service.publish_payload(tp, orjson.dumps({"value": sd}).decode())
        tree.bind("<<TreeviewSelect>>", _on_select)

        if path:
            ctx.state_mirror_engine.register_widget(path, tk.StringVar(), ctx.base_mqtt_topic_from_path, element_configuration, update_callback=sync.update_full)
            if abs_topic: ctx.subscriber_router.subscribe_to_topic(abs_topic + "/#", sync.update_incremental)

            def _cleanup(e):
                if e.widget == str(container): context.subscriber_router.unsubscribe_from_topic(abs_topic + "/#", sync.update_incremental)
            container.bind("<Destroy>", _cleanup)

            if not ctx.state_mirror_engine.initialize_widget_state(path):
                if element_configuration.get("data"): sync.update_full(element_configuration.get("data"), suppress_mqtt=True)
                else: csv_svc.save(tree["columns"], item_map)

        return container
