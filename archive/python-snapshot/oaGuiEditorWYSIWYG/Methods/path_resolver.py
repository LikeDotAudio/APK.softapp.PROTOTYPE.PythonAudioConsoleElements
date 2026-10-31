# Part of the APK.audio project — http://APK.audio — made by Anthony Kuzub
# MIT Licence. Free, for everyone, for ever. Full text in LICENSE at the root.
# oaGuiEditorWYSIWYG/Methods/path_resolver.py
#
# Description: The ONE normalize_path for the editor's tabs.
#
# There used to be two diverged copies, one under each tab's Methods/. They
# differ on purpose in one place, and that place is now a keyword:
#   any_root=True  (Element Properties) -- a path already valid is returned as
#                   is; otherwise the first root under which it resolves wins.
#   any_root=False (Tree Refactor)      -- only a single-root state is
#                   consulted, and a path already under that root is left alone.


def normalize_path(path, state_manager, *, any_root=True):
    """Standardizes path strings for internal resolution."""
    if not path:
        return ""
    normalized = str(path).strip().strip('.')
    if normalized.lower() == "root":
        return ""

    if any_root and state_manager.get_value_at_path(normalized) is not None:
        return normalized

    full_state = state_manager.get_state()
    if not full_state:
        return normalized
    root_keys = list(full_state.keys())

    if any_root:
        for root in root_keys:
            candidate = f"{root}.{normalized}"
            if state_manager.get_value_at_path(candidate) is not None:
                return candidate
        return normalized

    if len(root_keys) == 1:
        root_name = root_keys[0]
        if not normalized.startswith(root_name):
            candidate = f"{root_name}.{normalized}"
            if state_manager.get_value_at_path(candidate) is not None:
                return candidate
    return normalized
