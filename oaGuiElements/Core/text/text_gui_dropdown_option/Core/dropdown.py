# Part of the APK.audio project — http://APK.audio — made by Anthony Kuzub
# MIT Licence. Free, for everyone, for ever. Full text in LICENSE at the root.
# Core/dropdown.py
# Author: Anthony Peter Kuzub
# Version: 1.0.0
#
# Description: Brief summary of purpose

class DropdownDataManager:
    """Manages parsing, sorting, and initial state selection for Dropdown options."""

    @staticmethod
    def get_display_label(opt_data, default_key):
        return opt_data.get("label_active") or opt_data.get("label") or default_key

    @classmethod
    def parse_options(cls, config):
        options_map = config.get("options", {})
        if isinstance(options_map, list): options_map = {}

        sorted_options = sorted(options_map.items(), key=lambda item: str(item[1].get("value", item[0])))
        labels = [cls.get_display_label(option, key) for key, option in sorted_options]
        values = [option.get("value", key) for key, option in sorted_options]
        return options_map, labels, values

    @classmethod
    def determine_initial_state(cls, config, options_map, option_values):
        init_value = config.get("value_default")
        if init_value is None:
            selection_option = next((option for k, option in options_map.items() if str(option.get("selected", "no")).lower() in ["yes", "true"]), None)
            if selection_option: init_value = selection_option.get("value")

        if init_value is None and option_values: init_value = option_values[0]

        init_label = ""
        for k, option in options_map.items():
            if str(option.get("value", k)) == str(init_value):
                init_label = cls.get_display_label(option, k); break

        return init_value, init_label
