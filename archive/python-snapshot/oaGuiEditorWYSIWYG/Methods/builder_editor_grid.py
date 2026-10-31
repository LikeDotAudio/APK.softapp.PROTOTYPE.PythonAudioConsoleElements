# Part of the APK.audio project — http://APK.audio — made by Anthony Kuzub
# MIT Licence. Free, for everyone, for ever. Full text in LICENSE at the root.
# oaGuiEditorWYSIWYG/Methods/builder_editor_grid.py
# Author: Anthony Peter Kuzub
# Version: 20260501.1000.1
#
# Description: Diagnostic grid drawing for the WYSIWYG Editor.

class BuilderEditorGrid:
    """Diagnostic grid drawing for WYSIWYG alignment."""
    @staticmethod
    def draw(canvas, scroll_frame, is_editor=False):
        """Draws a 100px diagnostic grid for WYSIWYG alignment."""
        if not is_editor or not canvas.winfo_exists(): return
        canvas.delete("editor_grid")

        width = max(canvas.winfo_width(), scroll_frame.winfo_reqwidth())
        height = max(canvas.winfo_height(), scroll_frame.winfo_reqheight())

        # ⚡ OPTIMIZATION: Use batch line creation if needed, but for editor mode this is fine.
        for x in range(0, width, 100):
            canvas.create_line(x, 0, x, height, fill="#333333", dash=(2, 4), tags="editor_grid")
        for y in range(0, height, 100):
            canvas.create_line(0, y, width, y, fill="#333333", dash=(2, 4), tags="editor_grid")

        # Center Axis
        canvas.create_line(width//2, 0, width//2, height, fill="#FF9900", width=1, dash=(5, 5), tags="editor_grid")
        canvas.create_line(0, height//2, width, height//2, fill="#FF00FF", width=1, dash=(5, 5), tags="editor_grid")
        canvas.tag_lower("editor_grid")
