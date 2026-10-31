# Part of the APK.audio project — http://APK.audio — made by Anthony Kuzub
# MIT Licence. Free, for everyone, for ever. Full text in LICENSE at the root.
# composite_horizontal_dial_value/composite_horizontal_dial_value.py
import inspect

# Author: Anthony Peter Kuzub
# Version: 20260315.Modular.1
#
# Description: Modularized Composite Horizontal Fader & Dial.
import tkinter as tk

from loguru import logger

from oaConfigurationManager.FileReaders.config_reader import Config
from oaGui.FileReaders.standardizers.schema_utils import coerce_pixel_size
from oaGui.Methods.formatting.i18n_utils import get_text

# --- Standard Debug Logging Setup ---
from oaLogging.Methods.matrix_gate import matrix_log

app_constants = Config.get_instance()

from oaGui.Core.factory.base_widget_creator import BaseWidgetCreator
from oaGui.Hooks.registry.registry_widget_store import RegistryWidgetStore
from oaGui.Workers.compositing.engine_visual_effects import EngineVisualEffects
from oaGui.Workers.compositing.sync_behavior import SyncBehavior
from oaGuiElements.Core.faders.fader_horizontal.Core.fader_horizontal import BuilderFaderHorizontalCreator
from oaGuiElements.Core.Knobs.knob.Core.knob import BuilderKnobCreator

# --- Standard Debug Logging Setup ---
from oaLogging.Methods.matrix_gate import is_debug_allowed

# --- EXTRACTED CORE MODULES ---
from .grid import GridManager
from .state_sync import CompositeStateSync
from .ui_components import CompositeUIComponents

BUILDER_DEBUG = is_debug_allowed(system="UI", element="GUI_BUILDER")

@RegistryWidgetStore.register("_Horizontal_with_dial_Value", "OcaCompositeFaderKnob")
class BuilderCompositeHorizontalDialValueCreator(
    BaseWidgetCreator, SyncBehavior
):
    is_composite = True

    @staticmethod
    def make(parent_widget, element_configuration, context=None, **kwargs):
        """Unified entry point for composite horizontal dial value."""
        return BuilderCompositeHorizontalDialValueCreator.build(parent_widget, element_configuration, context, **kwargs)

    def _assemble_ui(self, parent_widget, element_configuration, context, **kwargs):
        matrix_log("UI", "GUI_ELEMENTS", inspect.currentframe().f_code.co_name, "🔬🏗️🔀 [BUILDER] Creating composite horizontal dial value.", level="TRACE")

        label, path = get_text(element_configuration.get("label_active"), get_text(element_configuration.get("label"), "Composite")), element_configuration.get("path", "")

        # Context extraction
        state_mirror_engine = getattr(context, 'state_mirror_engine', None)
        subscriber_router = getattr(context, 'subscriber_router', None)
        base_mqtt_topic = getattr(context, 'base_mqtt_topic_from_path', None)
        builder_instance = getattr(context, 'builder_instance', None)

        try:
            p_bg = parent_widget.cget("bg") if hasattr(parent_widget, 'cget') and parent_widget.cget("bg").startswith("#") else "#2b2b2b"

            # 1. Container Setup
            l_configuration = element_configuration.get("layout", {})
            w_request = coerce_pixel_size(element_configuration.get("width", l_configuration.get("width", 400)), 400)
            h_request = coerce_pixel_size(element_configuration.get("height", l_configuration.get("height", 100)), 100)

            sub_frame = tk.Canvas(parent_widget, bd=0, highlightthickness=0, relief="flat", bg=p_bg, width=w_request, height=h_request)
            sub_frame._oca_path = path

            # ⚡ PROPAGATION SAFETY: If we are in ghost/preview mode, we MUST propagate
            # otherwise the container collapses to 1x1 if width/height were stripped.
            render_tier = getattr(builder_instance, '_render_tier', 'high_res')
            if render_tier in ['ghost', 'fast'] or not (w_request and h_request):
                sub_frame.grid_propagate(True)
            else:
                sub_frame.grid_propagate(False)

            EngineVisualEffects.apply_transparency(sub_frame, sub_frame, element_configuration, builder_instance)

            safe_knob_dim, v_width_limit = GridManager.configure(sub_frame, element_configuration, w_request)

            # 2. Config Parsing — pillar-aware (mirrors the web schema).
            #   domain.{min,max,step_coarse,step_fine,units} live inside the
            #   `domain` pillar; value.default_value lives in the `value` pillar.
            #   The JsonSchemaNormalizer's LEXICON renames `value` -> `value_default`,
            #   so the value pillar may show up under either key. Top-level
            #   min/max/etc. are accepted as legacy fallbacks.
            _domain = element_configuration.get("domain") if isinstance(element_configuration.get("domain"), dict) else {}
            _value_pillar = element_configuration.get("value", element_configuration.get("value_default"))

            min_val = float(_domain.get("min", element_configuration.get("min", "0")))
            max_val = float(_domain.get("max", element_configuration.get("max", "100")))
            step_coarse = float(_domain.get("step_coarse", element_configuration.get("step_coarse", "1.0")))
            step_fine = float(_domain.get("step_fine", element_configuration.get("step_fine", element_configuration.get("step", "0.01"))))
            numerical_step = step_fine
            format_str = CompositeStateSync.get_format_string(numerical_step)

            if isinstance(_value_pillar, dict):
                _raw_default = _value_pillar.get("default_value", _value_pillar.get("default", element_configuration.get("default_value", "0")))
            elif isinstance(_value_pillar, (int, float, str)):
                _raw_default = _value_pillar
            else:
                _raw_default = element_configuration.get("default_value", "0")
            try:
                init_value = float(_raw_default)
            except (TypeError, ValueError):
                init_value = 0.0
            main_value_variable, entry_string_var = tk.DoubleVar(value=init_value), tk.StringVar(value=format_str.format(init_value))

            v_configuration = element_configuration.get("value_config", {}).copy()
            v_font_size = int(float(v_configuration.get("font", v_configuration.get("font_size", 9))))
            v_text_color = v_configuration.get("colour", v_configuration.get("text_color", "#ffffff"))
            v_width = max(3, min(int(float(v_configuration.get("width", 6))), v_width_limit))

            # 3. Component Creation
            ui_context = {
                'sub_frame': sub_frame, 'p_bg': p_bg, 'trans_mgr': EngineVisualEffects,
                'builder_instance': builder_instance, 'element_configuration': element_configuration,
                'label_text': label, 'path': path, 'v_width': v_width,
                'v_font_size': v_font_size, 'v_text_color': v_text_color,
                'entry_string_var': entry_string_var, 'on_manual_cb': None,
                'units_txt': _domain.get("units", element_configuration.get("units", ""))
            }

            f_label, draw_f_label = CompositeUIComponents.build_label(ui_context)

            # Fader
            f_configuration = element_configuration.copy()
            f_configuration.update(element_configuration.get("fader_config", {}))
            f_configuration.update({"value_min": str(min_val), "value_max": str(max_val), "value_default": str(init_value), "label_active": "", "show_label": False, "tick_interval": f_configuration.get("tick_interval", step_coarse), "path": f"{path}.fader_config" if "fader_config" in element_configuration else path, "width": w_request * 0.8 if w_request > 0 else 320, "height": h_request * 0.7 if h_request > 0 else 70, "cap_height": f_configuration.get("cap_height", 55)})
            fader_widget = self.make_fader_horizontal(sub_frame, f_configuration, context=context)
            fader_widget.grid(row=1, column=0, sticky="nsew", padx=(5, 0), pady=(0, 5)); fader_widget._oca_path = f_configuration["path"]

            # Dial
            d_configuration = element_configuration.copy()
            d_configuration.update(element_configuration.get("dial_config", {}))
            d_configuration.update({"label_active": "", "show_label": False, "min": "0", "max": "999", "knob_style": d_configuration.get("knob_style", "dial"), "path": f"{path}.dial_config" if "dial_config" in element_configuration else path, "width": safe_knob_dim, "height": safe_knob_dim})
            dial_widget = self.make_knob(sub_frame, d_configuration, context=context)
            dial_widget.grid(row=0, column=1, rowspan=2, sticky="nsew", padx=5); dial_widget._oca_path = d_configuration["path"]

            def on_manual(e):
                try:
                    value = round(float(entry_string_var.get()) / numerical_step) * numerical_step
                    main_value_variable.set(max(min_val, min(max_val, value)))
                except: entry_string_var.set(format_str.format(main_value_variable.get()))

            ui_context['on_manual_cb'] = on_manual
            value_container, entry, sync_entry_style = CompositeUIComponents.build_entry(ui_context)
            unit_label, draw_unit_label = CompositeUIComponents.build_unit_label(ui_context)

            # 4. State Synchronization
            # ⚡ GHOST AWARENESS: Only wire up synchronization if sub-widgets are fully functional (have .variable)
            is_ghost = not hasattr(fader_widget, 'variable') or not hasattr(dial_widget, 'variable')

            if not is_ghost:
                dial_widget._prev_dial_val_for_wrap_detection = CompositeStateSync.calculate_initial_fine(init_value, step_coarse, numerical_step)

                def update_from_main(*args): CompositeStateSync.sync_from_main(main_value_variable.get(), step_coarse, numerical_step, format_str, entry_string_var, fader_widget.variable, dial_widget)
                def on_f_change(*args): main_value_variable.set(CompositeStateSync.calculate_from_fader(fader_widget.variable.get(), main_value_variable.get(), step_coarse, numerical_step, min_val, max_val))
                def on_d_change(*args):
                    sync_context = {
                        'curr_dial': dial_widget.variable.get(), 'main_val': main_value_variable.get(),
                        'fader_var': fader_widget.variable, 'dial_widget': dial_widget,
                        'step_coarse': step_coarse, 'numerical_step': numerical_step,
                        'min_val': min_val, 'max_val': max_val
                    }
                    main_value_variable.set(CompositeStateSync.calculate_from_dial(sync_context))

                fader_widget.variable.trace_add("write", on_f_change)
                dial_widget.variable.trace_add("write", on_d_change)
                main_value_variable.trace_add("write", update_from_main)
                update_from_main()

            def sync_background():
                sync_entry_style(); draw_f_label(); draw_unit_label()
                if hasattr(fader_widget, "render"): fader_widget.render()
                if hasattr(dial_widget, "render"): dial_widget.render()

            sub_frame.render = sub_frame._draw = sync_background

            sub_frame.variable = main_value_variable
            return sub_frame, sub_frame
        except Exception:
            if BUILDER_DEBUG: logger.exception(f"❌🚫🛑 [ERROR] Critical failure creating composite '{label}'")
            return None, None

    def make_knob(self, parent_widget, element_configuration, context=None, **kwargs):
        """Internal factory call for knob component."""
        return BuilderKnobCreator.build(parent_widget, element_configuration, context=context, **kwargs)

    def make_fader_horizontal(self, parent_widget, element_configuration, context=None, **kwargs):
        """Internal factory call for fader component."""
        return BuilderFaderHorizontalCreator.build(parent_widget, element_configuration, context=context, **kwargs)
