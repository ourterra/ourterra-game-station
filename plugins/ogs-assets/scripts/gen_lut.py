#!/usr/bin/env python3
"""Generate colour-grading LUTs ("movie looks") in every engine's layout.

<name>.cube            three.js LUTCubeLoader, video tools
<name>_godot.png       1024x32, green downwards; import as Texture3D with 32 horizontal slices
<name>_unity.png       1024x32, green upwards; URP Color Lookup (import with sRGB off, LUT size 32)
<name>_unreal.png      256x16, green downwards; Post Process > Color Grading > Misc > LUT
LUTs act on display (sRGB) values after tone mapping. Needs numpy and Pillow.
"""
import argparse
import os
import sys

import numpy as np
from PIL import Image

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from ledger import record  # noqa: E402

LUMA = np.array([0.2126, 0.7152, 0.0722], np.float32)

# contrast, saturation, shadow tint, highlight tint, lifted black, gamma per channel
LOOKS = {
    "neutral": (0.0, 1.0, (0, 0, 0), (0, 0, 0), 0.0, (1, 1, 1)),
    "storm": (0.28, 0.82, (-0.02, 0.02, 0.05), (0.05, 0.015, -0.035), 0.012, (1.02, 1.0, 0.97)),
    "warm": (0.18, 1.08, (0.01, 0.0, 0.015), (0.06, 0.025, -0.05), 0.01, (0.97, 1.0, 1.04)),
    "cold": (0.2, 0.85, (-0.02, 0.0, 0.05), (-0.03, 0.0, 0.035), 0.0, (1.04, 1.0, 0.95)),
    "noir": (0.45, 0.0, (0, 0, 0), (0, 0, 0), 0.0, (1, 1, 1)),
}


def grade(rgb, look):
    contrast, saturation, shadows, highlights, lift, gamma = LOOKS[look]
    out = np.clip(rgb, 0, 1) ** np.array(gamma, np.float32)
    curve = out * out * (3 - 2 * out)  # S-curve around mid grey
    out = out + (curve - out) * contrast
    luma = (out @ LUMA)[..., None]
    out = luma + (out - luma) * saturation
    luma = np.clip(out @ LUMA, 0, 1)[..., None]
    out = out + np.array(shadows, np.float32) * (1 - luma) ** 2 + np.array(highlights, np.float32) * luma ** 2
    return np.clip(lift + out * (1 - lift), 0, 1)


def lattice(size):
    """Array [b, g, r, 3] of input colours."""
    axis = np.linspace(0, 1, size, dtype=np.float32)
    b, g, r = np.meshgrid(axis, axis, axis, indexing="ij")
    return np.stack([r, g, b], axis=-1)


def write_cube(path, look, size=33):
    table = grade(lattice(size), look).reshape(-1, 3)  # red changes fastest
    with open(path, "w", encoding="ascii", newline="\n") as handle:
        handle.write(f'TITLE "{look}"\nLUT_3D_SIZE {size}\n')
        for r, g, b in table:
            handle.write(f"{r:.6f} {g:.6f} {b:.6f}\n")


def strip(look, size, green_up):
    table = grade(lattice(size), look)  # [b, g, r]
    if green_up:
        table = table[:, ::-1, :, :]
    image = np.concatenate(list(table), axis=1)  # blue slices left to right
    return Image.fromarray((image * 255 + 0.5).astype(np.uint8))


def generate(look, out):
    os.makedirs(out, exist_ok=True)
    cube = os.path.join(out, f"{look}.cube")
    write_cube(cube, look)
    files = [cube]
    for suffix, size, green_up in (("godot", 32, False), ("unity", 32, True), ("unreal", 16, False)):
        path = os.path.join(out, f"{look}_{suffix}.png")
        strip(look, size, green_up).save(path)
        files.append(path)
    return files


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("looks", nargs="+", choices=sorted(LOOKS) + ["all"])
    parser.add_argument("--out", default="assets/lut")
    args = parser.parse_args(argv)
    looks = sorted(LOOKS) if "all" in args.looks else args.looks
    written = []
    for look in looks:
        files = generate(look, args.out)
        record(files, "generated: ogs-assets gen_lut.py", f"look={look}")
        written += files
        print(f"{look}: " + ", ".join(os.path.basename(f) for f in files))
    print(f"{len(written)} file(s) in {args.out}")
    return 0


if __name__ == "__main__":
    for stream in (sys.stdout, sys.stderr):  # Windows pipes default to a legacy code page
        stream.reconfigure(encoding="utf-8", errors="replace")
    sys.exit(main())
