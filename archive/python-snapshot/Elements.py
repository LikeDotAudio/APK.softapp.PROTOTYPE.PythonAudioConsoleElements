# Part of the APK.audio project — http://APK.audio — made by Anthony Kuzub
# MIT Licence. Free, for everyone, for ever. Full text in LICENSE at the root.
import os
import sys
import tkinter as tk
from tkinter import ttk
from pathlib import Path
import subprocess
import orjson

# Run as `python3 Elements.py` from this folder: Python puts the script's own
# folder first on sys.path, so the bare `oaGui*` imports resolve without a hack.
PROJECT_ROOT = Path(__file__).parent.absolute()

ZOO_DIRECTORY = PROJECT_ROOT / "9_Zoo"
GUI_ELEMENTS_DIRECTORY = PROJECT_ROOT / "oaGuiElements"
WYSIWYG_ENTRY = PROJECT_ROOT / "oaGuiEditorWYSIWYG" / "Entry.py"

def launch_wysiwyg(json_path):
    print(f"Launching editor for: {json_path} in current process")
    try:
        from oaGuiEditorWYSIWYG.Entry import launch_editor
        top = tk.Toplevel()
        top.title(f"WYSIWYG Editor - {json_path.name}")
        top.geometry("1200x800")
        launch_editor(top, json_filepath=str(json_path))
    except Exception as e:
        print(f"Failed to launch editor: {e}")
        import traceback
        traceback.print_exc()

# ==========================================
# MOCK ENVIRONMENT FOR RENDERER
# ==========================================
# The sibling packages (oaGui, oaStyle, ...) are not in this repository; the ONE
# stand-in for them is mock_init.py, shared with conftest.py and the tests.
import mock_init
from mock_init import WIDGET_REGISTRY

try:
    import oaGuiElements.Entry
except Exception as e:
    print(f"Failed to load oaGuiElements: {e}")
    import traceback
    traceback.print_exc()

# ==========================================

class ElementsShowcase(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("GUI Elements Showcase - Standalone Rendering")
        self.geometry("1400x800")
        
        title_label = tk.Label(self, text="Python Audio Console Elements Showcase", font=("Helvetica", 16, "bold"))
        title_label.pack(pady=10)

        self.main_frame = ttk.Frame(self)
        self.main_frame.pack(fill="both", expand=True, padx=5, pady=5)
        
        if not ZOO_DIRECTORY.exists():
            tk.Label(self.main_frame, text=f"Presentations directory not found: {ZOO_DIRECTORY}").pack()
        else:
            self.build_notebook_tree(self.main_frame, ZOO_DIRECTORY)

    def build_notebook_tree(self, parent_widget, current_dir):
        subdirs = sorted([d for d in current_dir.iterdir() if d.is_dir() and d.name != '__pycache__'])
        jsons = sorted([f for f in current_dir.iterdir() if f.is_file() and f.suffix == '.json'])
        
        if not subdirs and not jsons:
            return
            
        notebook = ttk.Notebook(parent_widget)
        notebook.pack(fill='both', expand=True, padx=2, pady=2)
        
        for d in subdirs:
            frame = ttk.Frame(notebook)
            notebook.add(frame, text=d.name)
            self.build_notebook_tree(frame, d)
            
        for j in jsons:
            frame = ttk.Frame(notebook)
            notebook.add(frame, text=j.name)
            
            frame.json_path = j
            frame.is_rendered = False
        
        # Bind the notebook tab changed event instead of frame visibility
        notebook.bind("<<NotebookTabChanged>>", self.on_tab_changed)
        
        # Trigger an initial render for the first tab that gets selected by default
        self.after(100, lambda n=notebook: self.on_tab_changed(type('Event', (), {'widget': n})))

    def on_tab_changed(self, event):
        notebook = event.widget
        try:
            tab_id = notebook.select()
            if not tab_id: return
            frame = notebook.nametowidget(tab_id)
            if hasattr(frame, 'json_path') and not getattr(frame, 'is_rendered', False):
                self.lazy_render(frame)
        except Exception:
            pass

    def lazy_render(self, frame):
        if not getattr(frame, 'is_rendered', False):
            frame.is_rendered = True
            
            # Create UI elements lazily
            btn_frame = ttk.Frame(frame)
            btn_frame.pack(fill='x', pady=5)
            ttk.Button(btn_frame, text="Edit in WYSIWYG", command=lambda p=frame.json_path: launch_wysiwyg(p)).pack(side='right', padx=10)
            
            canvas = tk.Canvas(frame, bg="#1a1a1a", highlightthickness=0)
            scrollbar_y = ttk.Scrollbar(frame, orient="vertical", command=canvas.yview)
            scrollbar_x = ttk.Scrollbar(frame, orient="horizontal", command=canvas.xview)
            
            scrollable_frame = tk.Frame(canvas, bg="#1a1a1a")
            scrollable_frame.bind("<Configure>", lambda e, c=canvas: c.configure(scrollregion=c.bbox("all")))
            canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
            canvas.configure(yscrollcommand=scrollbar_y.set, xscrollcommand=scrollbar_x.set)
            
            scrollbar_y.pack(side="right", fill="y")
            scrollbar_x.pack(side="bottom", fill="x")
            canvas.pack(side="left", fill="both", expand=True)
            
            # Use after() to ensure the UI updates before the heavy rendering
            self.after(10, lambda: self.preview_json_inline(frame.json_path, scrollable_frame))

    def preview_json_inline(self, json_path, parent_widget):
        print(f"Loading: {json_path}")
        try:
            with open(json_path, 'rb') as f:
                data = orjson.loads(f.read())
            
            self._render_node(data, parent_widget)
        except Exception as e:
            print(f"Preview failed for {json_path}: {e}")
            import traceback
            traceback.print_exc()

    def _render_node(self, node_data, parent_widget):
        if not isinstance(node_data, dict):
            return

        node_type = node_data.get("type")
        
        if node_type and node_type in WIDGET_REGISTRY:
            builder_class = WIDGET_REGISTRY[node_type]
            try:
                builder_instance = builder_class()
                
                class SimpleMock:
                    def __getattr__(self, name): return SimpleMock()
                    def __call__(self, *args, **kwargs): return SimpleMock()

                class DummyContext: 
                    def __init__(self):
                        self.builder_instance = SimpleMock()
                        self.state_mirror_engine = SimpleMock()
                        self.subscriber_router = SimpleMock()
                        self.base_mqtt_topic_from_path = "mock/topic"
                        self.app_instance = SimpleMock()
                
                if hasattr(builder_class, 'make'):
                    result = builder_class.make(parent_widget, node_data, context=DummyContext())
                else:
                    builder_instance = builder_class()
                    result = builder_instance._assemble_ui(parent_widget, node_data, context=DummyContext())
                
                if isinstance(result, tuple):
                    frame = result[0]
                else:
                    frame = result
                
                if frame and hasattr(frame, 'pack'):
                    frame.pack(side="left", anchor="nw", padx=5, pady=5)
            except Exception as e:
                print(f"Failed to render {node_type}: {e}")
                import traceback
                traceback.print_exc()
        else:
            container = tk.Frame(parent_widget, bg="#1a1a1a")
            container.pack(side="left", fill="both", expand=True)
            for key, value in node_data.items():
                if isinstance(value, dict):
                    self._render_node(value, container)
                elif isinstance(value, list):
                    for item in value:
                        self._render_node(item, container)

if __name__ == "__main__":
    app = ElementsShowcase()
    app.lift()
    app.attributes('-topmost', True)
    app.after_idle(app.attributes, '-topmost', False)
    app.mainloop()
