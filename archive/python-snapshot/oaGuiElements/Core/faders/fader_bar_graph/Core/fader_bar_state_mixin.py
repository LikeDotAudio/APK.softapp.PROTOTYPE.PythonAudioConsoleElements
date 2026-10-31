# Part of the APK.audio project — http://APK.audio — made by Anthony Kuzub
# MIT Licence. Free, for everyone, for ever. Full text in LICENSE at the root.
# Core/fader_bar_state_mixin.py
# Author: Anthony Peter Kuzub
# Version: 1.0.0
#
# Description: Brief summary of purpose

import inspect

from oaLogging.Methods.matrix_gate import matrix_log

# --- Standard Debug Logging Setup ---

class FaderBarStateMixin:
    """Handles multi-variable registration and MQTT synchronization for fader/meters."""

    def _register_variables(self):
        if not self.path: return
        matrix_log("UI", "GUI_ELEMENTS", inspect.currentframe().f_code.co_name, f"📡 Registering multi-state for '{self.path}'", level="TRACE")
        self._register_component(self.fader_var, f"{self.path}/fader")
        self._register_component(self.left_variable, f"{self.path}/left_meter")
        self._register_component(self.right_variable, f"{self.path}/right_meter")

    def _register_component(self, variable, path):
        if not self.state_mirror_engine: return
        topic = self.state_mirror_engine.register_widget(path, variable, self.base_mqtt_topic, self.widget_config)
        if self.subscriber_router and topic:
            self.subscriber_router.subscribe_to_topic(topic, self.state_mirror_engine.sync_incoming_mqtt_to_gui)
        self.state_mirror_engine.initialize_widget_state(path)
        variable.trace_add("write", lambda *a: self.state_mirror_engine.broadcast_gui_change_to_mqtt(path))
