# Part of the APK.audio project — http://APK.audio — made by Anthony Kuzub
# MIT Licence. Free, for everyone, for ever. Full text in LICENSE at the root.
# circular_motion_displacement_potentiometer/cmdp_file_handler.py
# Author: Anthony Peter Kuzub
# Version: 1.0.0
#
# Description: Brief summary of purpose

from datetime import datetime
from tkinter import filedialog

import orjson
from loguru import logger

from oaGui.Constants.project_paths import GLOBAL_PROJECT_ROOT


class CMDPFileHandler:
    """Handles importing and exporting CMDP configurations."""
    def __init__(self, widget_ref):
        self.w = widget_ref

    def import_json(self):
        p = filedialog.askopenfilename(filetypes=[("JSON", "*.json")])
        if not p: return
        try:
            with open(p, "rb") as f: data = orjson.loads(f.read())
            def find_data(d):
                if isinstance(d, dict):
                    if "channels" in d: return d
                    for v in d.values():
                        result = find_data(v)
                        if result: return result
                return None
            target = find_data(data)
            if not target: return

            # 1. Update Channels
            for ch_data in target.get("channels", []):
                index = ch_data.get("id", 0) - 1
                if 0 <= index < len(self.w.faders):
                    f = self.w.faders[index]
                    f.val_var.set(ch_data.get("depth", 50.0))
                    f.rot_var.set(ch_data.get("level", 50.0))
                    f.angle_var.set(ch_data.get("angle", 0.0))
                    f.mute_var.set(ch_data.get("mute", False))

                    if self.w.mixin_ref.state_mirror_engine:
                        sme = self.w.mixin_ref.state_mirror_engine
                        fp = f"{self.w.path}/ch{index}"
                        for p_name in ["value", "rot", "angle", "mute"]:
                            sme.broadcast_gui_change_to_mqtt(f"{fp}/{p_name}")
                    self.w.update_tree(f)

            # 2. Update Group Metadata
            for group_configuration in target.get("group_configs", []):
                gn = group_configuration.get("name")
                if gn in self.w.group_name_variables:
                    self.w.group_variables[gn].set(group_configuration.get("visible", True))
                    self.w.group_color_variables[gn].set(group_configuration.get("color", "#00FF00"))

            self.w.refresh_pop_tree()
        except Exception:
            logger.exception("❌ Error importing CMDP JSON")

    def export_json(self):
        group_configs = []
        for gn in self.w.group_name_variables:
            group_configs.append({
                "name": self.w.group_name_variables[gn].get(),
                "color": self.w.group_color_variables[gn].get(),
                "visible": self.w.group_variables[gn].get()
            })

        channels = []
        for f in self.w.faders:
            channels.append({
                "id": f.widget_id+1,
                "name": f.label,
                "group": f.group_name,
                "angle": f.angle_var.get(),
                "level": f.rot_var.get(),
                "depth": f.val_var.get(),
                "mute": f.mute_var.get()
            })

        inner = self.w.widget_config.copy()
        inner["group_configs"] = group_configs
        inner["channels"] = channels
        # Cleanup
        for k in ["state_mirror_engine", "subscriber_router"]: inner.pop(k, None)

        full_data = {
            "mdp_demo": {
                "type": "OcaBlock",
                "description": "Exported CMDP",
                "layout": {"sticky": "nsew", "weight_y": 1},
                "fields": {"cmdp_1": inner}
            }
        }

        # ⚡ OPTIMIZATION: Use GLOBAL_PROJECT_ROOT instead of Path.cwd()
        default_dir = GLOBAL_PROJECT_ROOT / "DATA" / "state"
        if not default_dir.exists(): default_dir.mkdir(parents=True, exist_ok=True)

        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        p = filedialog.asksaveasfilename(
            initialdir=str(default_dir),
            initialfile=f"CMDP_{timestamp}.json",
            defaultextension=".json",
            filetypes=[("JSON", "*.json")]
        )
        if p:
            try:
                with open(p, "wb") as f:
                    f.write(orjson.dumps(full_data, option=orjson.OPT_INDENT_2))
            except Exception:
                logger.exception("❌ Error exporting CMDP JSON")
