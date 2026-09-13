# Part of the APK.audio project — http://APK.audio — made by Anthony Kuzub
# MIT Licence. Free, for everyone, for ever. Full text in LICENSE at the root.
import pytest


def test_sum_as_string():
    try:
        from oaRustCore.metering_engine import sum_as_string
    except ImportError:
        try:
            from oaRustCore.metering_engine import sum_as_string
        except ImportError:
            pytest.skip("sum_as_string not found in apkaudio_meteringengine_rs")
            return

    assert sum_as_string(1, 1) == "2"
