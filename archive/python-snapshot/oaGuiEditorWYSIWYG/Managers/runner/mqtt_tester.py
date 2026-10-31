# Part of the APK.audio project — http://APK.audio — made by Anthony Kuzub
# MIT Licence. Free, for everyone, for ever. Full text in LICENSE at the root.
# oaGuiEditorWYSIWYG/Managers/runner/mqtt_tester.py
# Author: Anthony Peter Kuzub
#
# Description: The editor's "Test" button -- asks a running app to rebuild a layout.
#
# NO SUBSCRIBER TODAY. Nothing under PODS/ subscribes to REBUILD_TOPIC; this is
# an archived snapshot (see archive/README.md). It used to open its own raw
# paho client and put the editor machine's ABSOLUTE file path in the payload.
# It now goes through the bus adapter the rest of the tree uses
# (oaComProtocols' publish_payload) and names the layout by its path relative
# to the snapshot root, which means the same thing on every machine.

from pathlib import Path

import orjson

from oaLogging.Core.logger import WYSIWYG_LOGGER
from oaLogging.Methods.matrix_gate import matrix_log

logger = WYSIWYG_LOGGER.bind(protocol="WYSIWYG")

# The one place this topic is spelled.
REBUILD_TOPIC = "APK.audio/System/Control/UI/Rebuild"

# The snapshot root: archive/python-snapshot/.
SNAPSHOT_ROOT = Path(__file__).resolve().parents[3]


def layout_id(json_filepath, root=SNAPSHOT_ROOT):
    """A layout's name on the wire: its POSIX path relative to `root`, else its file name."""
    path = Path(json_filepath).resolve()
    try:
        return path.relative_to(Path(root).resolve()).as_posix()
    except ValueError:
        return path.name


def rebuild_payload(json_filepath, new_data, root=SNAPSHOT_ROOT):
    """The bytes published on REBUILD_TOPIC."""
    return orjson.dumps({"layout": layout_id(json_filepath, root), "config": new_data})


class MqttTester:
    """Publishes the editor state for a live rebuild."""

    @staticmethod
    def publish_rebuild(json_filepath, new_data):
        matrix_log("ui", "gui_builder", "test",
                   f"🚦 [PIPELINE] Standalone Builder: 'Test' triggered for {Path(json_filepath).name}", "INFO")
        try:
            from oaComProtocols.oaComMQTT.Core.mqtt_publisher_service import publish_payload
            publish_payload(REBUILD_TOPIC, rebuild_payload(json_filepath, new_data).decode())
            matrix_log("ui", "gui_builder", "test",
                       "✅ Standalone Builder: Rebuild request published.", "SUCCESS")
        except Exception as e:
            logger.error(f"Standalone Builder: rebuild publish failed: {e}")
