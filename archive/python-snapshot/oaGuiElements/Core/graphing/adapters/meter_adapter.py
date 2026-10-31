# Part of the APK.audio project — http://APK.audio — made by Anthony Kuzub
# MIT Licence. Free, for everyone, for ever. Full text in LICENSE at the root.
# adapters/meter_adapter.py
# Author: Anthony Peter Kuzub
# Version: 1.0.0
#
# Description: Brief summary of purpose

import inspect

from oaGuiElements.Core.graphing.Meter_to_display_units import (
    HorizontalMeterWithText,
    VerticalMeter,
)
from oaLogging.Methods.matrix_gate import matrix_log


class MeterAdapter:
    """Adapter for creating Meter widgets."""

    @staticmethod
    def create_horizontal(parent_widget, element_configuration, **kwargs):
        widget_id = element_configuration.get("id", "h_meter")
        matrix_log("UI", "GUI_ELEMENTS", inspect.currentframe().f_code.co_name, f"🔬🏗️📊 [BUILDER] meter_adapter: Instantiating HorizontalMeter '{widget_id}'.", level="DEBUG")

        return HorizontalMeterWithText(
            parent=parent_widget,
            config=element_configuration,
            base_mqtt_topic_from_path=element_configuration.get("base_mqtt_topic_from_path"),
            widget_id=widget_id,
            state_mirror_engine=element_configuration.get("state_mirror_engine"),
            subscriber_router=element_configuration.get("subscriber_router"),
        )

    @staticmethod
    def create_vertical(parent_widget, element_configuration, **kwargs):
        widget_id = element_configuration.get("id", "v_meter")
        matrix_log("UI", "GUI_ELEMENTS", inspect.currentframe().f_code.co_name, f"🔬🏗️📊 [BUILDER] meter_adapter: Instantiating VerticalMeter '{widget_id}'.", level="DEBUG")

        return VerticalMeter(
            parent=parent_widget,
            config=element_configuration,
            base_mqtt_topic_from_path=element_configuration.get("base_mqtt_topic_from_path"),
            widget_id=widget_id,
            state_mirror_engine=element_configuration.get("state_mirror_engine"),
            subscriber_router=element_configuration.get("subscriber_router"),
        )
