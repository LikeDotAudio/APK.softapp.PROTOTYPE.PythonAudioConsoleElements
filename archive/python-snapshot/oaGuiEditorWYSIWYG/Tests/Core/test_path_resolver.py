# Part of the APK.audio project — http://APK.audio — made by Anthony Kuzub
# MIT Licence. Free, for everyone, for ever. Full text in LICENSE at the root.
"""Both behaviours of the one normalize_path (it used to be two diverged copies)."""
from oaGuiEditorWYSIWYG.Methods.path_resolver import normalize_path


class FakeState:
    def __init__(self, state):
        self.state = state

    def get_state(self):
        return self.state

    def get_value_at_path(self, path):
        node = self.state
        for part in path.split('.'):
            if not isinstance(node, dict) or part not in node:
                return None
            node = node[part]
        return node


TWO_ROOTS = FakeState({"A": {"x": 1}, "B": {"y": 2}})
ONE_ROOT = FakeState({"A": {"x": 1}})


def test_blank_and_root_are_empty():
    for any_root in (True, False):
        assert normalize_path("", ONE_ROOT, any_root=any_root) == ""
        assert normalize_path(" .Root. ", ONE_ROOT, any_root=any_root) == ""


def test_any_root_keeps_a_valid_path_and_searches_every_root():
    assert normalize_path("A.x", TWO_ROOTS) == "A.x"
    assert normalize_path("y", TWO_ROOTS) == "B.y"
    assert normalize_path("nope", TWO_ROOTS) == "nope"


def test_single_root_mode_consults_only_a_single_root():
    assert normalize_path("x", ONE_ROOT, any_root=False) == "A.x"
    assert normalize_path("A.x", ONE_ROOT, any_root=False) == "A.x"
    # Two roots: Tree Refactor does not guess.
    assert normalize_path("y", TWO_ROOTS, any_root=False) == "y"
