# Part of the APK.audio project — http://APK.audio — made by Anthony Kuzub
# MIT Licence. Free, for everyone, for ever. Full text in LICENSE at the root.
# fader_horizontal/fader_horizontal.py
# Author: Anthony Peter Kuzub
# Version: 20260315.Modular.1
#
# Description: Modularized Horizontal Fader.

import tkinter as tk

# --- Standard Debug Logging Setup ---
from oaConfigurationManager.FileReaders.config_reader import Config

app_constants = Config.get_instance()

from oaGui.Core.factory.base_widget_creator import BaseWidgetCreator
from oaGui.Hooks.registry.registry_widget_store import RegistryWidgetStore
from oaGui.Workers.compositing.engine_visual_effects import EngineVisualEffects
from oaGui.Workers.compositing.sync_behavior import SyncBehavior

# --- EXTRACTED CORE MODULES ---
from oaGuiElements.Core.faders.fader_horizontal.Core.horizontal_fader_renderer_mixin import HorizontalFaderRendererMixin

from .horizontal_fader_interaction_mixin import HorizontalFaderInteractionMixin


def _pillar(config, key):
    """A pillar is a dict or absent; anything else reads as an empty one."""
    value = config.get(key)
    return value if isinstance(value, dict) else {}


def read_fader_settings(config):
    """Range, default and size from the zoo's pillar shape or the flat one.

    The zoo writes `domain: {min, max}`, `value: {default_value}` and
    `layout: {W, H}`; older configs put `min`/`max`/`value`/`width`/`height` at
    the top. Reading only the flat keys handed `float()` the whole `value` dict.
    The value pillar may also arrive as `value_default` (the JsonSchemaNormalizer
    LEXICON renames it) or as a bare number.
    """
    domain, layout = _pillar(config, "domain"), _pillar(config, "layout")
    min_val = float(domain.get("min", config.get("min", config.get("value_min", 0.0))))
    max_val = float(domain.get("max", config.get("max", config.get("value_max", 100.0))))
    pillar = config.get("value", config.get("value_default"))
    if isinstance(pillar, dict):
        default = float(pillar.get("default_value", pillar.get("default", (min_val + max_val) / 2.0)))
    elif isinstance(pillar, (int, float, str)) and not isinstance(pillar, bool):
        default = float(pillar)
    else:
        default = (min_val + max_val) / 2.0
    width = float(config.get("width", layout.get("width", layout.get("W", 200))))
    height = float(config.get("height", layout.get("height", layout.get("H", 100))))
    return min_val, max_val, default, width, height


class CustomHorizontalFaderFrame(
    tk.Frame,
    HorizontalFaderRendererMixin,
    HorizontalFaderInteractionMixin
):
    def __init__(self, master, variable, config, path, state_mirror_engine):
        super().__init__(master, bd=0, highlightthickness=0)

        self.variable, self.path, self.element_configuration, self.state_mirror_engine = variable, path, config, state_mirror_engine

        # 1. Config
        self.min_val, self.max_val, _, self.width, self.height = read_fader_settings(config)
        self.log_exponent = float(config.get("log_exponent", 1.0))
        self.reff_point = float(config.get("reff_point", (self.min_val + self.max_val) / 2.0))

        self.track_hover_color = "#444444"

        # 2. State
        self.is_sliding = self.is_locked = self.is_hovered = False
        self._resize_timer = self.temp_entry = None

        # 3. Canvas
        self.canvas = tk.Canvas(self, highlightthickness=0, bd=0, bg=self.cget("bg"), width=int(self.width), height=int(self.height))
        self.canvas.pack(fill="both", expand=True)

        # 4. Bindings
        self.variable.trace_add("write", self._update_positions)
        self.canvas.bind("<Configure>", self._on_configure)
        self.canvas.bind("<Button-1>", self._start_sliding)
        self.canvas.bind("<B1-Motion>", self._on_drag)
        self.canvas.bind("<ButtonRelease-1>", self._stop_sliding)
        self.canvas.bind("<Button-2>", self._jump_to_reff_point)
        self.canvas.bind("<Alt-Button-1>", self._open_manual_entry)
        self.canvas.bind("<Enter>", lambda e: self._update_hover_state(True))
        self.canvas.bind("<Leave>", lambda e: self._update_hover_state(False))
        self.canvas.bind("<MouseWheel>", self._on_mousewheel)
        self.canvas.bind("<Button-4>", self._on_mousewheel)
        self.canvas.bind("<Button-5>", self._on_mousewheel)

        self.after(50, self.render)

    def _on_configure(self, event):
        if self._resize_timer: self.after_cancel(self._resize_timer)
        if event.width > 1: self._resize_timer = self.after(100, self.render)

    def _update_hover_state(self, h):
        self.is_hovered = h
        if self.canvas.find_withtag("track_slot"): self.canvas.itemconfig("track_slot", fill=self.track_hover_color if h else "#050505")

    def _draw(self): self.render()

@RegistryWidgetStore.register("_CustomHorizontalFader")
class BuilderFaderHorizontalCreator(BaseWidgetCreator, SyncBehavior):

    def _assemble_ui(self, parent_widget, element_configuration, context, **kwargs):
        """Assembles the Horizontal Fader UI."""
        ctx = context if context else type('obj', (object,), kwargs)()
        b_inst = getattr(ctx, 'builder_instance', None) or getattr(ctx, 'app_instance', None) or kwargs.get('builder_instance')

        val_var = tk.DoubleVar(master=parent_widget, value=read_fader_settings(element_configuration)[2])
        frame = CustomHorizontalFaderFrame(parent_widget, val_var, element_configuration, element_configuration.get("path"), getattr(ctx, 'state_mirror_engine', None) or kwargs.get('state_mirror_engine'))

        if hasattr(b_inst, '_apply_transparency'):
            EngineVisualEffects.apply_transparency(frame, frame.canvas, element_configuration, b_inst)
            EngineVisualEffects.apply_transparency(frame, frame, element_configuration, b_inst)

        path = element_configuration.get("path")
        engine = getattr(ctx, 'state_mirror_engine', None) or kwargs.get('state_mirror_engine')
        if path and engine:
            b_topic = getattr(ctx, 'base_mqtt_topic_from_path', None) or kwargs.get('base_mqtt_topic_from_path', "")
            topic = engine.register_widget(path, val_var, b_topic, element_configuration, instance=frame)
            if getattr(ctx, 'subscriber_router', None) and topic:
                ctx.subscriber_router.subscribe_to_topic(topic, engine.sync_incoming_mqtt_to_gui)
            engine.initialize_widget_state(path)

        return frame, frame.canvas

    @staticmethod
    def make(parent_widget, element_configuration, context=None, **kwargs):
        return BuilderFaderHorizontalCreator.build(parent_widget, element_configuration, context, **kwargs)

    def make_fader_horizontal(self, parent_widget, element_configuration, context=None, **kwargs):
        return BuilderFaderHorizontalCreator.build(parent_widget, element_configuration, context, **kwargs)
