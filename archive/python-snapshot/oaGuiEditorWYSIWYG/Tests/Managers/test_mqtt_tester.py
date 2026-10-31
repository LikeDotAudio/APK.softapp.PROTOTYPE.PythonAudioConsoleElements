# Part of the APK.audio project — http://APK.audio — made by Anthony Kuzub
# MIT Licence. Free, for everyone, for ever. Full text in LICENSE at the root.
"""The rebuild request names a layout relatively, never by an absolute host path."""
import orjson

from oaGuiEditorWYSIWYG.Managers.runner.mqtt_tester import (
    REBUILD_TOPIC, SNAPSHOT_ROOT, layout_id, rebuild_payload,
)


def test_topic_is_named_once():
    assert REBUILD_TOPIC == "APK.audio/System/Control/UI/Rebuild"


def test_layout_inside_the_snapshot_is_relative(tmp_path):
    zoo = SNAPSHOT_ROOT / "9_Zoo" / "Petting_Zoo.json"
    assert layout_id(zoo) == "9_Zoo/Petting_Zoo.json"


def test_layout_outside_the_snapshot_is_its_name_only(tmp_path):
    outside = tmp_path / "deep" / "panel.json"
    assert layout_id(outside) == "panel.json"
    body = orjson.loads(rebuild_payload(outside, {"a": 1}))
    assert body == {"layout": "panel.json", "config": {"a": 1}}
    assert str(tmp_path) not in rebuild_payload(outside, {}).decode()
