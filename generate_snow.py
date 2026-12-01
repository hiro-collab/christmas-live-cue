"""Draw the Christmas Live Cue sixfold crystal from geometry alone.

Python 3, Pillow and NumPy. Run: python generate_snow.py OUTPUT_DIRECTORY
Each cell is drawn at 768 x 768 before filtering coverage to 128 x 128.
The 30 poses form a seamless 60-degree turn of the same sixfold crystal.
No input images, fonts, random seeds, Internet connection or asset files.
"""
import argparse
import json
import math
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter


CELL, PAD, FRAMES, COLS, OVERSAMPLE = 128, 16, 30, 6, 6
GLOW_CELL = CELL + 2 * PAD


def crystal_mask(frame):
    """Stroke tapered pairs of opposite facets in a 64-unit design space."""
    extent = CELL * OVERSAMPLE
    mask = Image.new("L", (extent, extent))
    draw = ImageDraw.Draw(mask)
    phase = frame * 2 * math.pi / FRAMES

    def project(x, y):
        # A shallow, periodic tilt keeps the open branches readable.
        return ((32 + x + .045 * math.sin(phase) * y) * extent / 64,
                (32 + y * (.93 + .035 * math.cos(phase))) * extent / 64)

    def tapered(x, y, end_x, end_y, width, end_width, turn):
        dx, dy = end_x - x, end_y - y
        length = math.hypot(dx, dy)
        nx, ny = -dy / length / 2, dx / length / 2
        ca, sa = math.cos(turn), math.sin(turn)
        points = []
        for u, v, spread in ((x, y, width), (end_x, end_y, end_width),
                             (end_x, end_y, -end_width), (x, y, -width)):
            u, v = u + nx * spread, v + ny * spread
            points.append(project(u * ca - v * sa, u * sa + v * ca))
        draw.polygon(points, fill=255)

    for arm in range(6):
        angle = arm * math.pi / 3 + phase / 6 - math.pi / 2
        tapered(0, 0, 28.0, 0, 2.0, .86, angle)
        # Open central hexagon, then three graduated pairs of dendrites.
        tapered(5.0, 0, 2.5, 4.33, 1.40, 1.40, angle)
        for side in (-1, 1):
            for root, reach, height, width in ((8.0, 7.0, 8.0, 1.48),
                                                (14.0, 6.5, 6.4, 1.38),
                                                (20.2, 4.9, 4.6, 1.28)):
                tapered(root, 0, root + reach, side * height, width, .80, angle)
            # A side spur on the innermost pair, broad enough to survive reduction.
            tapered(11.7, side * 4.2, 12.25, side * 8.0, 1.13, .70, angle)
    return mask.resize((CELL, CELL), Image.Resampling.LANCZOS)


def u8(values):
    return np.rint(np.clip(values, 0, 1) * 255).astype(np.uint8)


def straight_rgba(alpha, rgb):
    # Keep unassociated light RGB, including pixels with zero coverage.
    pixels = np.empty((*alpha.shape, 4), dtype=np.uint8)
    pixels[:, :, :3] = rgb
    pixels[:, :, 3] = u8(alpha)
    return Image.fromarray(pixels)


def generate(destination):
    destination.mkdir(parents=True, exist_ok=True)
    names = {"crystal-white": CELL, "crystal-ice": CELL,
             "crystal-ice-glow": GLOW_CELL, "crystal-light-lookup": GLOW_CELL}
    sheets = {name: Image.new("RGBA", (side * COLS, side * (FRAMES // COLS)),
                              (255, 255, 255, 0)) for name, side in names.items()}
    crops = []
    for frame in range(FRAMES):
        core = crystal_mask(frame)
        extended = Image.new("L", (GLOW_CELL, GLOW_CELL))
        extended.paste(core, (PAD, PAD))
        alpha = np.asarray(extended, dtype=float) / 255
        center = alpha[PAD:-PAD, PAD:-PAD]
        near, far = (np.asarray(extended.filter(ImageFilter.GaussianBlur(r)), dtype=float) / 255
                     for r in (3.50, 6.30))
        halo = (1 - np.minimum(1, alpha / .7)) ** 1.6 * (.36 * near + .17 * far)
        scatter = (1 - alpha) * halo
        coverage = alpha + scatter
        t = np.clip((alpha - .045) / .65, 0, 1)
        ambient = np.divide(alpha * (.81 + .186 * t * t * (3 - 2 * t)), coverage,
                            out=np.zeros_like(alpha), where=coverage > 0)
        lookup = np.stack([np.ones_like(alpha), coverage, ambient, u8(coverage) > 0], axis=2)
        # This is numeric lighting data. The three artwork sheets are ordinary RGBA.
        lookup_image = Image.fromarray(u8(lookup))
        ice = np.stack([.82 + .15 * center, .91 + .08 * center, np.ones_like(center)], axis=2)
        ice_glow = np.stack([.79 + .18 * alpha, .90 + .09 * alpha, np.ones_like(alpha)], axis=2)
        images = [straight_rgba(center, (255, 255, 255)), straight_rgba(center, u8(ice)),
                  straight_rgba(coverage, u8(ice_glow)), lookup_image]
        crops.append(list(images[2].getchannel("A").getbbox()))
        for (name, side), tile in zip(names.items(), images):
            sheets[name].paste(tile, ((frame % COLS) * side, (frame // COLS) * side))
    for name, sheet in sheets.items():
        sheet.save(destination / (name + ".png"), optimize=True)
    layout = {"cell": CELL, "glowCell": GLOW_CELL, "columns": COLS, "glowCrops": crops}
    (destination / "layout.json").write_text(json.dumps(layout, separators=(",", ":")) + "\n",
                                              encoding="utf-8")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output_directory", type=Path)
    generate(parser.parse_args().output_directory)
