# Part of the APK.audio project — http://APK.audio — made by Anthony Kuzub
# MIT Licence. Free, for everyone, for ever. Full text in LICENSE at the root.
# Core/gca_asset_generator.py
# Author: Anthony Peter Kuzub
# Version: 1.0.0
#
# Description: Brief summary of purpose

import inspect

from PIL import Image, ImageDraw, ImageFilter, ImageTk

from oaLogging.Methods.matrix_gate import matrix_log

# --- Standard Debug Logging Setup ---

_GCA_ASSET_CACHE = {}

class GCAAssetGenerator:
    """Generates photorealistic 3D 'Bridge' caps for GCA arrays with caching."""

    @classmethod
    def get_3d_bridge(cls, width, height, body_color, outline_color):
        cache_key = (width, height, body_color, outline_color)
        if cache_key in _GCA_ASSET_CACHE:
            return _GCA_ASSET_CACHE[cache_key]

        matrix_log("UI", "GUI_ELEMENTS", inspect.currentframe().f_code.co_name, f"🏗️🖼️🎨 [ASSET] Generating NEW 3D GCA bridge: {width}x{height}", level="TRACE")
        pad = 15
        full_w, full_h = width + pad*2, height + pad*2
        base = Image.new("RGBA", (full_w, full_h), (0,0,0,0))

        # 1. Drop Shadow
        shadow = Image.new("RGBA", (full_w, full_h), (0,0,0,0))
        drawing_surface = ImageDraw.Draw(shadow)
        drawing_surface.rounded_rectangle((pad+2, pad+4, pad+width+2, pad+height+4), radius=8, fill=(0,0,0,120))
        shadow = shadow.filter(ImageFilter.GaussianBlur(radius=6))
        base = Image.alpha_composite(base, shadow)

        # 2. Main Body
        body = Image.new("RGBA", (full_w, full_h), (0,0,0,0))
        b_draw = ImageDraw.Draw(body)
        b_draw.rounded_rectangle((pad, pad, pad+width, pad+height), radius=8, fill=body_color, outline=outline_color, width=1)

        # Metallic Glint
        b_draw.line((pad+6, pad+1, pad+width-6, pad+1), fill=(255,255,255,100), width=1)
        b_draw.line((pad+1, pad+6, pad+1, pad+height-6), fill=(255,255,255,50), width=1)
        b_draw.line((pad+6, pad+height-1, pad+width-6, pad+height-1), fill=(0,0,0,80), width=1)

        # 3. Inner Screen Area
        screen_pad = 4
        b_draw.rounded_rectangle((pad+screen_pad, pad+screen_pad, pad+width-screen_pad, pad+height-screen_pad), radius=4, fill="#000000")
        b_draw.line((pad+screen_pad+1, pad+screen_pad+1, pad+width-screen_pad-1, pad+screen_pad+1), fill=(40,40,40,255), width=1)

        base = Image.alpha_composite(base, body)

        # 4. Gloss
        gloss = Image.new("RGBA", (full_w, full_h), (0,0,0,0))
        drawing_surface = ImageDraw.Draw(gloss)
        drawing_surface.rounded_rectangle((pad+2, pad+2, pad+width-2, pad+height//2), radius=6, fill=(255,255,255,15))
        base = Image.alpha_composite(base, gloss)

        photo = ImageTk.PhotoImage(base)
        _GCA_ASSET_CACHE[cache_key] = photo
        return photo
