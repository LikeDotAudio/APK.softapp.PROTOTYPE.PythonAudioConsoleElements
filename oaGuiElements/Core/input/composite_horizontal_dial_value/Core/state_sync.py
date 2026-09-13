# Part of the APK.audio project — http://APK.audio — made by Anthony Kuzub
# MIT Licence. Free, for everyone, for ever. Full text in LICENSE at the root.
# Core/state_sync.py
# Author: Anthony Peter Kuzub
# Version: 1.0.0
#
# Description: Brief summary of purpose

import inspect
import math

from loguru import logger

from oaGuiElements.Constants.gui_constants import DEFAULT_DECIMAL_PLACES, DIAL_MAX_VALUE, DIAL_WRAP_THRESHOLD
from oaLogging.Methods.matrix_gate import matrix_log


class CompositeStateSync:
    """Manages the synchronization math between the main value, fader (coarse), and dial (fine)."""

    @staticmethod
    def get_format_string(step):
        step = float(step)
        if step == 0: return "{}"
        if step == int(step): return "{:.0f}"
        try:
            decimal_places = len(str(float(step)).split('.')[-1])
        except Exception as e:
            matrix_log("UI", "GUI_ELEMENTS", inspect.currentframe().f_code.co_name, f"Failed to calculate decimal places for step {step}: {e}", level="DEBUG")
            decimal_places = DEFAULT_DECIMAL_PLACES
        return f"{{:.{decimal_places}f}}"

    @staticmethod
    def calculate_initial_fine(initial_value, step_coarse, numerical_step):
        scaled_initial_fine = 0.0
        if numerical_step < step_coarse:
            fine_part = initial_value % step_coarse
            eff_range = step_coarse - numerical_step if (step_coarse - numerical_step) > 0 else step_coarse
            scaled_initial_fine = (fine_part / eff_range) * DIAL_MAX_VALUE
        return round(scaled_initial_fine)

    @staticmethod
    def sync_from_main(main_val, step_coarse, numerical_step, format_string, entry_variable, fader_var, dial_widget):
        try:
            entry_variable.set(format_string.format(main_val))
            coarse_value = math.floor(main_val / step_coarse) * step_coarse
            fader_var.set(coarse_value)
            if numerical_step < step_coarse:
                fine_part = main_val % step_coarse
                eff_range = step_coarse - numerical_step if (step_coarse - numerical_step) > 0 else step_coarse
                dial_disp = (fine_part / eff_range) * DIAL_MAX_VALUE
                dial_widget.variable.set(round(dial_disp))
                dial_widget._prev_dial_val_for_wrap_detection = round(dial_disp)
            else:
                dial_widget.variable.set(0)
        except Exception as e:
            logger.error(f"Error in sync_from_main: {e}")

    @staticmethod
    def calculate_from_fader(fader_value, main_val, step_coarse, numerical_step, min_val, max_val):
        try:
            f_value = round(fader_value / step_coarse) * step_coarse
            fine = main_val % step_coarse if numerical_step < step_coarse else 0
            new_val = round((f_value + fine) / numerical_step) * numerical_step
            return max(min_val, min(max_val, new_val))
        except Exception as e:
            logger.error(f"Error in calculate_from_fader: {e}")
            return main_val

    @staticmethod
    def calculate_from_dial(context):
        """Calculates the new main value based on dial rotation, handling wraps."""
        try:
            # Unpack context for readability
            curr_dial = context['curr_dial']
            main_val = context['main_val']
            fader_var = context['fader_var']
            dial_widget = context['dial_widget']
            step_coarse = context['step_coarse']
            numerical_step = context['numerical_step']
            min_val = context['min_val']
            max_val = context['max_val']

            if numerical_step < step_coarse:
                if hasattr(dial_widget, '_prev_dial_val_for_wrap_detection'):
                    if dial_widget._prev_dial_val_for_wrap_detection == DIAL_WRAP_THRESHOLD and curr_dial == 0:
                        fader_var.set(fader_var.get() + step_coarse)
                    elif dial_widget._prev_dial_val_for_wrap_detection == 0 and curr_dial == DIAL_WRAP_THRESHOLD:
                        fader_var.set(fader_var.get() - step_coarse)
                dial_widget._prev_dial_val_for_wrap_detection = curr_dial

                base = math.floor(main_val / step_coarse) * step_coarse
                eff_range = step_coarse - numerical_step if (step_coarse - numerical_step) > 0 else step_coarse
                new_fine = round(((curr_dial / DIAL_MAX_VALUE) * eff_range) / numerical_step) * numerical_step
                return max(min_val, min(max_val, round((base + new_fine) / numerical_step) * numerical_step))
        except Exception as e:
            logger.error(f"Error in calculate_from_dial: {e}")
        return main_val
