# Part of the APK.audio project — http://APK.audio — made by Anthony Kuzub
# MIT Licence. Free, for everyone, for ever. Full text in LICENSE at the root.
# Core/wink_state.py
# Author: Anthony Peter Kuzub
# Version: 1.0.0
#
# Description: Brief summary of purpose


def create_wink_state(config, initial_value):
    """Initializes the state for a Wink Button."""
    return {
        "target_open": 1.0 if initial_value else 0.0,
        "current_open": 1.0 if initial_value else 0.0,
        "is_pressed": False,
        "is_latched": initial_value,
        "is_locked": config.get("is_locked_init", False),
        "is_hovering": False,
        "shutter_ids": [],
        "animating": False,
        "blink_open": True,
        "is_blinking_active": False,
        "last_click_was_alt": False,
        "dims": {"w": config.get("width"), "h": config.get("height")},
        "_resize_timer": None
    }
