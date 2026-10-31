# Part of the APK.audio project — http://APK.audio — made by Anthony Kuzub
# MIT Licence. Free, for everyone, for ever. Full text in LICENSE at the root.
# button_trapezoid/button_trapezoid.py
# Author: Anthony Peter Kuzub
# Version: 20260315.Modular.1
#
# Description: Modularized dynamic, theme-aware trapezoidal button.

import inspect
import tkinter as tk

from oaConfigurationManager.FileReaders.config_reader import Config

# --- Standard Debug Logging Setup ---
from oaLogging.Methods.matrix_gate import matrix_log

app_constants = Config.get_instance()

from oaGui.Core.factory.base_widget_creator import BaseWidgetCreator
from oaGui.Hooks.registry.registry_widget_store import RegistryWidgetStore
from oaGui.Methods.formatting.i18n_utils import get_text
from oaGui.Workers.compositing.sync_behavior import SyncBehavior

from .trapezoid_interaction_mixin import TrapezoidInteractionMixin

# --- EXTRACTED CORE MODULES ---
from .trapezoid_renderer_mixin import TrapezoidRendererMixin


class TrapezoidButton(tk.Canvas, TrapezoidRendererMixin, TrapezoidInteractionMixin):
    """
    A self-contained Trapezoid Button widget that manages its own state and interaction.
    Refactored to eliminate redundant parameter passing (Data Trampolining).
    """
    def __init__(self, parent, variable, config, label, path, state_mirror_engine,
                 base_mqtt_topic_from_path, subscriber_router, **kwargs):
        self.element_configuration = config
        self.variable = variable
        self.label = label
        self.path = path
        self.state_mirror_engine = state_mirror_engine
        self.base_mqtt_topic_from_path = base_mqtt_topic_from_path
        self.subscriber_router = subscriber_router
        self.is_latching = config.get("latching", False)
        self._is_pressed = False

        # Extract dimensions
        width = config.get("width", 80)
        height = config.get("height", 50)
        full_height = height + (25 if label else 0)

        # Background handling
        p_bg = kwargs.pop("bg", None)
        if p_bg is None:
            try: p_bg = parent.cget("bg")
            except: p_bg = "#2b2b2b"
        if not p_bg or not p_bg.startswith("#"): p_bg = "#2b2b2b"

        super().__init__(parent, bd=0, highlightthickness=0, relief="flat",
                         width=width, height=full_height, bg=p_bg, **kwargs)

        # Bindings
        self.bind("<Button-1>", self._on_press)
        self.bind("<ButtonRelease-1>", self._on_release)
        self.bind("<Configure>", lambda e: self.render(), add="+")

        # State Sync
        self.variable.trace_add("write", lambda *a: self.render_and_broadcast())

        if self.path and self.state_mirror_engine:
            topic = self.state_mirror_engine.register_widget(
                self.path, self.variable, self.base_mqtt_topic_from_path, self.element_configuration)
            if self.subscriber_router and topic:
                self.subscriber_router.subscribe_to_topic(topic, self.state_mirror_engine.sync_incoming_mqtt_to_gui)
            self.state_mirror_engine.initialize_widget_state(self.path)

        # Rendering API
        self._draw = self.render
        self.render()

    def render(self):
        """Orchestrates the drawing process."""
        self._trigger_redraw()

    def render_and_broadcast(self):
        """Redraws the button and announces the change to MQTT."""
        self.render()
        if self.state_mirror_engine:
            self.state_mirror_engine.broadcast_gui_change_to_mqtt(self.path)

    def _trigger_redraw(self):
        """Prepares state and calls the renderer mixin."""
        current_face = self.element_configuration.get("color", "#8B0000")

        # Attempt to sample parent background for transparency-like feel
        try:
            p_bg = self.master.cget("bg")
            sampled_background = self.cget("bg")
            if current_face == p_bg and sampled_background.startswith("#"):
                current_face = sampled_background
        except: pass

        current_state = {
            "pressed": self._is_pressed,
            "lit": self.variable.get(),
            "base_color": current_face,
            "led_color": self.element_configuration.get("led_color", self.element_configuration.get("indicator_color", "#FF0000")),
            "label": self.label
        }
        self.render_trapezoid_button(self, self.element_configuration, current_state)

@RegistryWidgetStore.register("_TrapezoidButton")
class BuilderButtonTrapezoidCreator(BaseWidgetCreator, SyncBehavior):
    """Factory for creating TrapezoidButton instances."""

    def _assemble_ui(self, parent_widget, element_configuration, context, **kwargs):
        """Implementation of the Template Method for Trapezoid Button assembly."""
        matrix_log("UI", "GUI_ELEMENTS", inspect.currentframe().f_code.co_name, "🔬🏗️🔘 [BUILDER] Entering _assemble_ui", level="TRACE")

        label = get_text(get_text(element_configuration.get('label_active')), get_text(element_configuration.get('label'), ""))
        button_text = element_configuration.get("button_text", "")
        if button_text: element_configuration["button_text"] = button_text[:3]

        path = element_configuration.get("path")

        # Context Extraction
        ctx = context if context else type('obj', (object,), kwargs)()
        state_mirror_engine = getattr(ctx, 'state_mirror_engine', None) or kwargs.get('state_mirror_engine')
        subscriber_router = getattr(ctx, 'subscriber_router', None) or kwargs.get('subscriber_router')
        base_mqtt_topic_from_path = getattr(ctx, 'base_mqtt_topic_from_path', None) or kwargs.get('base_mqtt_topic_from_path')
        builder_instance = getattr(ctx, 'builder_instance', None) or getattr(ctx, 'app_instance', None) or kwargs.get('builder_instance')

        initial_state = bool(element_configuration.get("value_default", False))
        state_variable = kwargs.get("variable") or tk.BooleanVar(master=parent_widget, value=initial_state)

        # Instantiate the specialized widget class
        button = TrapezoidButton(
            parent_widget, state_variable, element_configuration, label, path,
            state_mirror_engine, base_mqtt_topic_from_path, subscriber_router
        )

        return button, button

    @staticmethod
    def make(parent_widget, element_configuration, context=None, **kwargs):
        return BuilderButtonTrapezoidCreator.build(parent_widget, element_configuration, context, **kwargs)

    def make_button_trapezoid(self, parent_widget, element_configuration, context=None, **kwargs):
        """Legacy compatibility wrapper."""
        return self.build(parent_widget, element_configuration, context, **kwargs)
