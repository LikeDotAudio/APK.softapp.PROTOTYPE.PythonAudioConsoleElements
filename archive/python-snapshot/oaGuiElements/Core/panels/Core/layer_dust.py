# Part of the APK.audio project — http://APK.audio — made by Anthony Kuzub
# MIT Licence. Free, for everyone, for ever. Full text in LICENSE at the root.
# Core/layer_dust.py
# Author: Anthony Peter Kuzub
# Version: 1.0.0
#
# Description: Brief summary of purpose

import numpy as np
from PIL import Image


class DustLayer:
    @staticmethod
    def generate_dust(width, height, intensity):
        """⚡ VECTORIZED: NumPy dust generation."""
        number = int((width * height) * 0.0005 * intensity)
        if number <= 0: return Image.new('RGBA', (width, height), (0,0,0,0))
        xs, ys = np.random.randint(0, width, number), np.random.randint(0, height, number)
        cols, alphas = np.random.randint(180, 241, number, dtype=np.uint8), np.random.randint(50, 151, number, dtype=np.uint8)
        array = np.zeros((height, width, 4), dtype=np.uint8)
        array[ys, xs, :3], array[ys, xs, 3] = cols[:, np.newaxis], alphas
        return Image.fromarray(array, mode='RGBA')
