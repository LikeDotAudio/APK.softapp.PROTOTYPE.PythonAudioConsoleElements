# Part of the APK.audio project — http://APK.audio — made by Anthony Kuzub
# MIT Licence. Free, for everyone, for ever. Full text in LICENSE at the root.
# knob_rotary_selector/knob_rotary_selector.py
# Author: Anthony Peter Kuzub
# Version: 20260223.Modernized.1
#
# Description: A specialized knob for multi-position rotary switching.

import inspect
import math
import tkinter as tk

from oaGui.Hooks.registry.registry_widget_store import RegistryWidgetStore
from oaGui.Methods.formatting.i18n_utils import get_text
from oaGui.Workers.compositing.engine_visual_effects import EngineVisualEffects
from oaGuiElements.Core.Knobs.knob.Core.knob import CustomKnobFrame

# --- Standard Debug Logging Setup ---
from oaLogging.Methods.matrix_gate import matrix_log
from oaStyle.Core.style import DEFAULT_THEME, THEMES

from ...knob.Core.knob_config import extract_knob_config

# Core Modules for Knob Rendering
from ...knob.Core.knob_renderer import _draw_body, _draw_pointer
from ...knob.Core.knob_state import create_knob_state


class RotarySelectorSwitch(CustomKnobFrame):
    """
    A specialized frame for a multi-position selector switch.
    Inherits from CustomKnobFrame to leverage common event handling and state.
    """
    def __init__(self, parent, variable, positions, continuous=False, path=None, state_mirror_engine=None, config=None, state=None, label_text="", **kwargs):
        self.positions = positions
        self.continuous = continuous
        self.number_positions = len(positions)

        super().__init__(
            parent, variable,
            config, state,
            path=path, state_mirror_engine=state_mirror_engine,
            label_text=label_text,
            **kwargs
        )

    def _draw_selector(self, canvas, width, height, current_idx, positions, colors, options):
        """Internal drawing pipeline for the selector switch."""
        self._prepare_canvas(canvas)

        layout = self._calculate_layout(width, height, options)
        angles = self._calculate_angles(len(positions), options.get("continuous", False))

        self._draw_track(canvas, layout, angles, colors['secondary'], options.get("continuous", False))
        self._draw_ticks_and_labels(canvas, layout, angles, current_idx, positions, colors)
        self._draw_knob_elements(canvas, layout, angles, current_idx, colors, options)
        self._draw_text_overlays(canvas, width, height, colors, options)

    def _prepare_canvas(self, canvas):
        """Preserve industrial transparency slice while clearing other elements."""
        for item in canvas.find_all():
            if "panel_bg_slice" not in canvas.gettags(item):
                canvas.delete(item)

        if hasattr(canvas, 'panel_bg_image') and not canvas.find_withtag("panel_bg_slice"):
            canvas.create_image(0, 0, image=canvas.panel_bg_image, anchor="nw", tags="panel_bg_slice")

    def _calculate_layout(self, width, height, options):
        """Calculate center points and usable radius."""
        cx, cy = width / 2, height / 2
        top_res = 20 if options.get("show_label") and options.get("main_label") else 0
        bottom_res = 20
        usable_h = height - top_res - bottom_res
        adj_cy = cy + (top_res - bottom_res) / 2
        radius = min(width, usable_h) / 2 - 25
        return {'cx': cx, 'cy': cy, 'adj_cy': adj_cy, 'radius': radius}

    def _calculate_angles(self, number_position, continuous):
        """Determine angular start, step, and total span."""
        start_angle, total_span = (90, 360) if continuous else (240, 300)
        angle_step = total_span / (number_position if continuous else max(1, number_position - 1))
        return {'start': start_angle, 'step': angle_step, 'span': total_span}

    def _draw_track(self, canvas, layout, angles, color, continuous):
        """Draw the circular or arc track."""
        cx, adj_cy, radius = layout['cx'], layout['adj_cy'], layout['radius']
        if continuous:
            canvas.create_oval(cx - radius, adj_cy - radius, cx + radius, adj_cy + radius, outline=color, width=2)
        else:
            canvas.create_arc(cx - radius, adj_cy - radius, cx + radius, adj_cy + radius,
                               start=angles['start'], extent=-angles['span'], style=tk.ARC, outline=color, width=2)

    def _draw_ticks_and_labels(self, canvas, layout, angles, current_idx, positions, colors):
        """Draw position ticks and labels around the track."""
        cx, adj_cy, radius = layout['cx'], layout['adj_cy'], layout['radius']
        for i, position_text in enumerate(positions):
            angle_deg = angles['start'] - (i * angles['step'])
            angle_rad = math.radians(angle_deg)
            ts_x, timestamp_y = cx + (radius + 2) * math.cos(angle_rad), adj_cy - (radius + 2) * math.sin(angle_rad)
            te_x, te_y = cx + (radius + 10) * math.cos(angle_rad), adj_cy - (radius + 10) * math.sin(angle_rad)
            tl_x, tl_y = cx + (radius + 24) * math.cos(angle_rad), adj_cy - (radius + 24) * math.sin(angle_rad)

            canvas.create_line(ts_x, timestamp_y, te_x, te_y, fill=colors['secondary'], width=1)
            canvas.create_text(
                tl_x, tl_y, text=str(position_text),
                fill=colors['indicator'] if i == current_idx else colors['fg'],
                font=("Helvetica", 8, "bold" if i == current_idx else "normal"),
                tags="industrial_text"
            )

    def _draw_knob_elements(self, canvas, layout, angles, current_idx, colors, options):
        """Draw the physical knob body and pointer."""
        cx, adj_cy, radius = layout['cx'], layout['adj_cy'], layout['radius']
        p_angle = angles['start'] - (current_idx * angles['step'])
        _draw_body(canvas, cx, adj_cy, radius - 5, options.get("shape", "circle"), colors['secondary'], 1,
                   rotation_angle=p_angle, outline_thickness=1, fill_color="", teeth=8)
        _draw_pointer(canvas, cx, adj_cy, radius - 5, 4, p_angle, options.get("pointer_style", "line"),
                      colors['indicator'], length=radius+14, offset=0, no_center=options.get("no_center", False))

    @property
    def selection_text(self):
        index = int(round(self.variable.get()))
        index = index % self.number_positions if self.continuous else max(0, min(self.number_positions - 1, index))
        return str(self.positions[index])

    def _draw_text_overlays(self, canvas, width, height, colors, options):
        """Draw the main title and selection value text."""
        cx = width / 2
        if options.get("show_label") and options.get("main_label"):
            canvas.create_text(cx, 10, text=options.get("main_label"), fill=colors['fg'],
                               font=("Helvetica", 9, "bold"), anchor="n", tags="industrial_text")
        if options.get("selection_text"):
            canvas.create_text(cx, height - 10, text=options.get("selection_text"), fill=colors['indicator'],
                               font=("Helvetica", 9, "bold"), anchor="s", tags="industrial_text")

@RegistryWidgetStore.register("SelectorSwitch", "_SelectorSwitch")
class BuilderKnobRotarySelectorCreator:
    """Factory for creating Rotary Selector Switch widgets."""

    @staticmethod
    def make(parent_widget, element_configuration, context=None, **kwargs):
        """Static factory method for the registry."""
        return BuilderKnobRotarySelectorCreator.make_knob_rotary_selector(
            parent_widget, element_configuration, context=context, **kwargs
        )

    @staticmethod
    def make_knob_rotary_selector(parent_widget, element_configuration, context=None, **kwargs):
        """Main entry point for creating a rotary selector."""
        matrix_log("UI", "GUI_ELEMENTS", inspect.currentframe().f_code.co_name, "🔬🏗️🎛️ [BUILDER] Entering make_knob_rotary_selector", level="TRACE")
        matrix_log("UI", "GUI_ELEMENTS", inspect.currentframe().f_code.co_name, f"📜📑💻 [CONFIG] Raw config received: {element_configuration}", level="DEBUG")

        label = get_text(element_configuration.get('label_active'))
        path = element_configuration.get("path")

        # ⚡ HARDENED INTERFACE: Extract from context if available
        matrix_log("UI", "GUI_ELEMENTS", inspect.currentframe().f_code.co_name, "🔗🗂️⚙️ [CONTEXT] Extracting engine and router context...", level="TRACE")
        if context:
            state_mirror_engine = context.state_mirror_engine
            subscriber_router = context.subscriber_router
            base_mqtt_topic_from_path = context.base_mqtt_topic_from_path
            builder_instance = context.builder_instance
            matrix_log("UI", "GUI_ELEMENTS", inspect.currentframe().f_code.co_name, "✅🆗💻 [CONTEXT] Successfully extracted from WidgetContext object.", level="DEBUG")
        else:
            state_mirror_engine = kwargs.get("state_mirror_engine")
            subscriber_router = kwargs.get("subscriber_router")
            base_mqtt_topic_from_path = kwargs.get("base_mqtt_topic_from_path")
            builder_instance = kwargs.get("builder_instance")
            matrix_log("UI", "GUI_ELEMENTS", inspect.currentframe().f_code.co_name, "⚠️🔔🖱️ [CONTEXT] Context missing; fell back to kwargs.", level="DEBUG")

        positions = element_configuration.get("positions", ["OFF", "ON"])
        continuous = element_configuration.get("continuous", False)
        number_position = len(positions)
        matrix_log("UI", "GUI_ELEMENTS", inspect.currentframe().f_code.co_name, f"🎛️🔀🔢 [STATE] Positions: {positions}, Continuous: {continuous}", level="DEBUG")

        width = element_configuration.get("width", 120)
        height = element_configuration.get("height", 140)
        matrix_log("UI", "GUI_ELEMENTS", inspect.currentframe().f_code.co_name, f"📐📏🔳 [LAYOUT] Dimensions: {width}x{height}", level="DEBUG")

        colors = THEMES.get(DEFAULT_THEME, THEMES["dark"])
        fg_color = colors.get("fg", "#dcdcdc")
        accent_color = colors.get("accent", "#33A1FD")
        secondary_color = colors.get("secondary", "#444444")
        indicator_color = element_configuration.get("indicator_color", accent_color)

        # Value Handling
        value_def = element_configuration.get("value_default", 0)
        if isinstance(value_def, str) and value_def in positions:
            value_def = positions.index(value_def)

        knob_value_var = tk.DoubleVar(value=float(value_def))
        matrix_log("UI", "GUI_ELEMENTS", inspect.currentframe().f_code.co_name, f"🔋🔢✨ [STATE] Initial position value: {value_def}", level="DEBUG")

        drag_state = {"start_y": None, "start_value": None}

        # 1. Container frame
        try:
            p_bg = parent_widget.cget("bg")
            if not p_bg or not p_bg.startswith("#"): p_bg = "#2b2b2b"
        except:
            p_bg = "#2b2b2b"

        # ⚡ SRP COMPLIANCE: Use extraction logic from CustomKnob's core
        knob_config = extract_knob_config(element_configuration)
        # Override min/max for selector behavior
        knob_config["min"] = 0
        knob_config["max"] = number_position - 1
        knob_config["reff_point"] = 0

        knob_state = create_knob_state(knob_config)

        matrix_log("UI", "GUI_ELEMENTS", inspect.currentframe().f_code.co_name, f"🏗️🪟🎨 [CONSTRUCT] Creating RotarySelectorSwitch for '{label}'", level="TRACE")
        frame = RotarySelectorSwitch(
            parent_widget, variable=knob_value_var,
            positions=positions, continuous=continuous,
            path=path, state_mirror_engine=state_mirror_engine,
            config=knob_config, state=knob_state,
            label_text=label,
            width=width, height=height,
            bg=p_bg
        )
        frame.pack_propagate(False)

        # 2. Canvas
        matrix_log("UI", "GUI_ELEMENTS", inspect.currentframe().f_code.co_name, "🏗️🪟🖼️ [CONSTRUCT] Creating drawing canvas for rotary selector.", level="TRACE")
        canvas = tk.Canvas(frame, width=width, height=height, highlightthickness=0, bd=0, relief="flat", bg=p_bg)
        canvas.pack(expand=True, fill=tk.BOTH)

        # ⚡ INDUSTRIAL TRANSPARENCY: Apply via Manager
        if hasattr(builder_instance, '_apply_transparency'):
            matrix_log("UI", "GUI_ELEMENTS", inspect.currentframe().f_code.co_name, f"👻🌀🪟 [ALPHA] Applying industrial transparency to rotary selector '{label}'", level="TRACE")
            EngineVisualEffects.apply_transparency(frame, canvas, element_configuration, builder_instance)
            EngineVisualEffects.apply_transparency(frame, frame, element_configuration, builder_instance)

        def update_visuals(*args):
            if not canvas.winfo_exists(): return

            index = int(round(knob_value_var.get()))
            index = index % number_position if continuous else max(0, min(number_position - 1, index))

            sel_text = str(positions[index])
            matrix_log("UI", "GUI_ELEMENTS", inspect.currentframe().f_code.co_name, f"🔄✨🎨 [REDRAW] Updating rotary selector '{label}' visuals to index {index} ('{sel_text}')", level="TRACE")

            colors = {
                "fg": fg_color,
                "accent": accent_color,
                "indicator": indicator_color,
                "secondary": secondary_color
            }
            options = {
                "shape": element_configuration.get("shape", "circle"),
                "pointer_style": element_configuration.get("pointer_style", "line"),
                "knob_style": element_configuration.get("knob_style", "standard"),
                "no_center": element_configuration.get("no_center", False),
                "continuous": continuous,
                "main_label": label,
                "selection_text": sel_text,
                "show_label": element_configuration.get("show_label", True)
            }

            frame._draw_selector(canvas, width, height, index, positions, colors, options)

        def sync_background():
            update_visuals()

        frame._draw = sync_background
        frame.render = sync_background

        # 3. Bindings
        def on_knob_drag(event):
            if drag_state["start_y"] is None: return
            new_val = drag_state["start_value"] + (drag_state["start_y"] - event.y) / 40.0
            knob_value_var.set(new_val % number_position if continuous else max(0.0, min(number_position - 1, new_val)))

        def on_knob_release(event):
            snapped = round(knob_value_var.get())
            final_index = snapped % number_position if continuous else max(0, min(number_position - 1, snapped))
            matrix_log("UI", "GUI_ELEMENTS", inspect.currentframe().f_code.co_name, f"🖱️🔙🎛️ [INPUT] Rotary selector '{label}' released at position {final_index}", level="INFO")
            knob_value_var.set(float(final_index))
            drag_state.update({"start_y": None, "start_value": None})
            if path and state_mirror_engine:
                matrix_log("UI", "GUI_ELEMENTS", inspect.currentframe().f_code.co_name, f"📡🔴📡 [MQTT] Broadcasting rotary selector change for '{path}'", level="TRACE")
                state_mirror_engine.broadcast_gui_change_to_mqtt(path)

        def on_mousewheel(event):
            delta = 1 if (event.num == 4 or event.delta > 0) else -1
            new_val = round(knob_value_var.get()) + delta
            final_index = new_val % number_position if continuous else max(0, min(number_position-1, new_val))
            matrix_log("UI", "GUI_ELEMENTS", inspect.currentframe().f_code.co_name, f"🖱️🔄🎛️ [INPUT] Rotary selector '{label}' wheel adjustment to {final_index}", level="INFO")
            knob_value_var.set(float(final_index))
            if path and state_mirror_engine:
                state_mirror_engine.broadcast_gui_change_to_mqtt(path)

        matrix_log("UI", "GUI_ELEMENTS", inspect.currentframe().f_code.co_name, f"🖱️👆🔗 [EVENTS] Binding input protocols for rotary selector '{label}'", level="TRACE")
        canvas.bind("<Button-1>", lambda e: setattr(frame, 'is_locked', True) or drag_state.update({"start_y": e.y, "start_value": knob_value_var.get()}))
        canvas.bind("<B1-Motion>", on_knob_drag)
        canvas.bind("<ButtonRelease-1>", lambda e: on_knob_release(e) or (state_mirror_engine.broadcast_gui_change_to_mqtt(path) if path and state_mirror_engine else None) or setattr(frame, 'is_locked', False))

        canvas.bind("<MouseWheel>", on_mousewheel)
        canvas.bind("<Button-4>", on_mousewheel)
        canvas.bind("<Button-5>", on_mousewheel)

        knob_value_var.trace_add("write", update_visuals)

        # 4. MQTT Registration
        if path and state_mirror_engine:
            matrix_log("UI", "GUI_ELEMENTS", inspect.currentframe().f_code.co_name, f"📡📶🔗 [MQTT] Registering rotary selector at path '{path}'", level="TRACE")
            # ⚡ LOCK REGISTRATION: Pass 'frame' as instance
            topic = state_mirror_engine.register_widget(path, knob_value_var, base_mqtt_topic_from_path, element_configuration, instance=frame)
            if subscriber_router and topic:
                matrix_log("UI", "GUI_ELEMENTS", inspect.currentframe().f_code.co_name, f"📥📶🔄 [MQTT] Subscribing to topic: {topic}", level="DEBUG")
                subscriber_router.subscribe_to_topic(topic, state_mirror_engine.sync_incoming_mqtt_to_gui)

            matrix_log("UI", "GUI_ELEMENTS", inspect.currentframe().f_code.co_name, f"🔄⏳🔋 [STATE] Initializing state from cache/broker for '{path}'", level="TRACE")
            state_mirror_engine.initialize_widget_state(path)

        # Initial Render
        update_visuals()

        matrix_log("UI", "GUI_ELEMENTS", inspect.currentframe().f_code.co_name, f"✅🆗🎛️ [SUCCESS] The rotary selector switch '{label}' has materialized!", level="SUCCESS")
        return frame
