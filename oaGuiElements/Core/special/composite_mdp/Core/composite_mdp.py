# Part of the APK.audio project — http://APK.audio — made by Anthony Kuzub
# MIT Licence. Free, for everyone, for ever. Full text in LICENSE at the root.
# composite_mdp/composite_mdp.py
# Author: Anthony Peter Kuzub
# Version: 20260315.Modular.1
#
# Description: Modularized Motion Draggable Potentiometer (MDP).

import inspect
import tkinter as tk

# --- Standard Debug Logging Setup ---
from oaConfigurationManager.FileReaders.config_reader import Config
from oaLogging.Methods.matrix_gate import matrix_log

app_constants = Config.get_instance()

from oaGui.Core.factory.base_widget_creator import BaseWidgetCreator
from oaGui.Hooks.registry.registry_widget_store import RegistryWidgetStore
from oaGui.Workers.compositing.sync_behavior import SyncBehavior
from oaGuiElements.Core.graphing.Methods.dynamic_graph import GraphPlotter

from .mdp_interaction_mixin import MDPInteractionMixin

# --- EXTRACTED CORE MODULES ---
from .mdp_ltp_component import MDPLTPComponent


class MDPFrame(tk.Frame, SyncBehavior):
    def __init__(self, master, builder_instance=None, config=None, **kwargs):
        super().__init__(master, **kwargs)
        self.widget_config, self.faders = config, []
        self.active_fader = self.hovered_fader = None

@RegistryWidgetStore.register("_MDP")
class BuilderCompositeMdpCreator(BaseWidgetCreator, SyncBehavior, MDPInteractionMixin):

    is_composite = True

    def _assemble_ui(self, parent_widget, element_configuration, context, **kwargs):
        """Assembles the MDP UI."""
        matrix_log("UI", "GUI_ELEMENTS", inspect.currentframe().f_code.co_name, "🔬🏗️🕹️ [BUILDER] Creating MDP widget.", level="TRACE")

        ctx = context if context else type('obj', (object,), kwargs)()
        b_inst = getattr(ctx, 'builder_instance', None) or getattr(ctx, 'app_instance', None) or kwargs.get('builder_instance')

        mdp_frame = MDPFrame(parent_widget, builder_instance=b_inst, config=element_configuration)

        # 1. Graph Background
        group_configuration = element_configuration.get("graph", {"show_grid": True, "xlim": [0, 10], "ylim": [0, 10]})

        engine = getattr(ctx, 'state_mirror_engine', None) or kwargs.get('state_mirror_engine')
        b_topic = getattr(ctx, 'base_mqtt_topic_from_path', None) or kwargs.get('base_mqtt_topic_from_path', "")
        router = getattr(ctx, 'subscriber_router', None) or kwargs.get('subscriber_router')

        plotter = GraphPlotter(mdp_frame, group_configuration, b_topic, f"{element_configuration.get('path')}/graph",
                              subscriber_router=router, state_mirror_engine=engine, builder_instance=b_inst)
        plotter.pack(fill=tk.BOTH, expand=True)

        tk_canvas = plotter.canvas.get_tk_widget()
        if hasattr(b_inst, '_apply_transparency'): b_inst._apply_transparency(mdp_frame, tk_canvas, element_configuration, b_inst)

        def redraw():
            for item in tk_canvas.find_all():
                if "panel_bg_slice" not in tk_canvas.gettags(item): tk_canvas.delete(item)
            for f in mdp_frame.faders: f.render()
        mdp_frame._draw = redraw

        # 2. Floating LTP Vector
        ltp_configuration = element_configuration.get("ltp", {}); path = element_configuration.get("path", ""); ltp_path = f"{path}/ltp"
        lin_variable = tk.DoubleVar(value=float(ltp_configuration.get("value_default", 50.0)))
        rot_var = tk.DoubleVar(value=float(ltp_configuration.get("rotation_default", 0.0)))

        if engine:
            engine.register_widget(ltp_path, lin_variable, b_topic, ltp_configuration)
            engine.initialize_widget_state(ltp_path)
            lin_variable.trace_add("write", lambda *a: engine.broadcast_gui_change_to_mqtt(ltp_path))

            r_path = f"{ltp_path}/rotation"
            engine.register_widget(r_path, rot_var, b_topic, ltp_configuration)
            engine.initialize_widget_state(r_path)
            rot_var.trace_add("write", lambda *a: engine.broadcast_gui_change_to_mqtt(r_path))

        fader = MDPLTPComponent(tk_canvas, "0", element_configuration.get("initial_x", 150), element_configuration.get("initial_y", 150), lin_variable, rot_var, ltp_configuration)
        mdp_frame.faders.append(fader)

        # 3. Bindings
        tk_canvas.bind("<Button-1>", lambda e: BuilderCompositeMdpCreator._mdp_on_click(e, mdp_frame), add="+")
        tk_canvas.bind("<B1-Motion>", lambda e: BuilderCompositeMdpCreator._mdp_on_drag(e, mdp_frame), add="+")
        tk_canvas.bind("<ButtonRelease-1>", lambda e: BuilderCompositeMdpCreator._mdp_on_release(e, mdp_frame), add="+")
        tk_canvas.bind("<Button-2>", lambda e: BuilderCompositeMdpCreator._mdp_on_mid_click(e, mdp_frame), add="+")
        tk_canvas.bind("<B2-Motion>", lambda e: BuilderCompositeMdpCreator._mdp_on_mid_drag(e, mdp_frame), add="+")
        tk_canvas.bind("<ButtonRelease-2>", lambda e: BuilderCompositeMdpCreator._mdp_on_release(e, mdp_frame), add="+")
        tk_canvas.bind("<MouseWheel>", lambda e: BuilderCompositeMdpCreator._mdp_on_scroll(e, mdp_frame), add="+")
        tk_canvas.bind("<Button-4>", lambda e: BuilderCompositeMdpCreator._mdp_on_scroll(e, mdp_frame), add="+")
        tk_canvas.bind("<Button-5>", lambda e: BuilderCompositeMdpCreator._mdp_on_scroll(e, mdp_frame), add="+")
        tk_canvas.bind("<Motion>", lambda e: BuilderCompositeMdpCreator._mdp_on_motion(e, mdp_frame), add="+")

        return mdp_frame, tk_canvas

    @staticmethod
    def make(parent_widget, element_configuration, context=None, **kwargs):
        return BuilderCompositeMdpCreator.build(parent_widget, element_configuration, context, **kwargs)

    def make_composite_mdp(self, parent_widget, element_configuration, context=None, **kwargs):
        return BuilderCompositeMdpCreator.build(parent_widget, element_configuration, context, **kwargs)
