#!/usr/bin/env python3
"""Generate an equirectangular HDR sky (Radiance .hdr) with a sun and layered clouds.

Writes <name>.hdr, <name>_preview.png and <name>.json (sun direction and colour).
Directions follow three.js: image centre = +X, rows go from zenith to nadir,
azimuth increases from +X towards +Z. Needs numpy and Pillow.
"""
import argparse
import json
import math
import os
import sys

import numpy as np
from PIL import Image

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import ogs_noise as noise  # noqa: E402
from ledger import record  # noqa: E402

PRESETS = {
    # colours are linear HDR; cover is the share of sky under cloud, gloom darkens large masses
    "storm": dict(zenith=(0.06, 0.085, 0.14), horizon=(0.36, 0.39, 0.43), ground=(0.045, 0.04, 0.035),
                  shade=(0.022, 0.027, 0.04), light=(0.40, 0.42, 0.47), sun=(1.0, 0.86, 0.66),
                  sun_power=55.0, cover=0.82, gloom=0.65, elevation=24.0),
    "overcast": dict(zenith=(0.32, 0.36, 0.42), horizon=(0.55, 0.57, 0.6), ground=(0.08, 0.075, 0.065),
                     shade=(0.24, 0.26, 0.3), light=(0.72, 0.73, 0.75), sun=(1.0, 0.97, 0.92),
                     sun_power=6.0, cover=0.9, gloom=0.2, elevation=45.0),
    "sunset": dict(zenith=(0.09, 0.13, 0.30), horizon=(1.05, 0.48, 0.20), ground=(0.05, 0.03, 0.025),
                   shade=(0.16, 0.08, 0.12), light=(1.1, 0.62, 0.38), sun=(1.0, 0.55, 0.22),
                   sun_power=70.0, cover=0.45, gloom=0.2, elevation=7.0),
    "clear": dict(zenith=(0.12, 0.27, 0.62), horizon=(0.62, 0.72, 0.86), ground=(0.09, 0.08, 0.065),
                  shade=(0.55, 0.6, 0.68), light=(1.05, 1.05, 1.07), sun=(1.0, 0.95, 0.86),
                  sun_power=90.0, cover=0.25, gloom=0.0, elevation=48.0),
}


def directions(width, height):
    u = (np.arange(width, dtype=np.float32) + 0.5) / width
    v = (np.arange(height, dtype=np.float32) + 0.5) / height
    azimuth = (u - 0.5) * 2 * np.pi
    latitude = (0.5 - v) * np.pi
    azimuth, latitude = np.meshgrid(azimuth, latitude)
    return np.stack([np.cos(latitude) * np.cos(azimuth), np.sin(latitude), np.cos(latitude) * np.sin(azimuth)],
                    axis=-1).astype(np.float32)


def sun_vector(azimuth_deg, elevation_deg):
    az, el = math.radians(azimuth_deg), math.radians(elevation_deg)
    return np.array([math.cos(el) * math.cos(az), math.sin(el), math.cos(el) * math.sin(az)], dtype=np.float32)


def sky(width, preset, azimuth, elevation, seed):
    p = PRESETS[preset]
    height = width // 2
    d = directions(width, height)
    x, y, z = d[..., 0], d[..., 1], d[..., 2]
    sun = sun_vector(azimuth, elevation)
    angle = np.arccos(np.clip(d @ sun, -1, 1))

    up = np.clip(y, 0, 1)
    colour = np.array(p["horizon"], np.float32) + (np.array(p["zenith"], np.float32)
                                                   - np.array(p["horizon"], np.float32)) * (up ** 0.55)[..., None]

    # Clouds live on a flat layer, so they shrink towards the horizon.
    height_on_layer = np.maximum(y, 0.0) + 0.14
    cx, cz = x / height_on_layer * 1.3, z / height_on_layer * 1.3
    zero = np.zeros_like(cx)
    warp = noise.fbm3(cx * 0.7, cz * 0.7, zero, seed + 1, octaves=4) - 0.5
    shape = noise.fbm3(cx + warp * 1.6, cz - warp * 1.2, zero + 3.1, seed + 2, octaves=6, gain=0.55)
    detail = noise.fbm3(cx * 3.1, cz * 3.1, zero + 7.7, seed + 3, octaves=4)
    field = shape + 0.22 * (detail - 0.5)
    threshold = 0.68 - 0.4 * p["cover"]
    # A gap around the sun keeps a readable key light even under heavy cloud.
    field = field - 0.16 * noise.smoothstep(0.55, 0.05, angle)
    density = noise.smoothstep(threshold, threshold + 0.16, field)
    thickness = noise.smoothstep(threshold + 0.03, threshold + 0.26, field)

    shade = np.array(p["shade"], np.float32)
    light = np.array(p["light"], np.float32)
    bright = noise.fbm3(cx * 1.7 + 11.0, cz * 1.7, zero, seed + 4, octaves=5)
    lit = np.clip((1 - thickness) * 0.75 + (bright - 0.45) * 1.4, 0, 1)
    cloud = shade + (light - shade) * lit[..., None]
    mass = noise.fbm3(cx * 0.42 + 5.0, cz * 0.42, zero + 1.3, seed + 5, octaves=4)
    cloud = cloud * (1 - p["gloom"] * noise.smoothstep(0.42, 0.66, mass))[..., None]
    sun_colour = np.array(p["sun"], np.float32)
    silver = 4 * density * (1 - density) * np.exp(-angle / 0.22)
    cloud = cloud + sun_colour * (silver * 2.2 + (1 - thickness) * np.exp(-angle / 0.35) * 0.45)[..., None]
    fade = noise.smoothstep(-0.01, 0.12, y)[..., None]
    colour = colour + (cloud - colour) * (density[..., None] * fade)

    visible = 1 - np.clip(thickness * 0.985 + density * 0.6, 0, 0.995)
    disk = noise.smoothstep(math.radians(1.6), math.radians(1.1), angle)
    glow = np.exp(-angle / 0.12) * 0.55 + np.exp(-angle / 0.5) * 0.12
    colour = colour + sun_colour * (disk * p["sun_power"] * np.maximum(visible, 0.12) + glow * (1 - 0.6 * density))[..., None]

    ground = np.array(p["ground"], np.float32)
    below = noise.smoothstep(0.02, -0.08, y)[..., None]
    colour = colour * (1 - below) + ground * below
    return np.maximum(colour, 0).astype(np.float32), sun


def write_hdr(path, rgb):
    """Radiance RGBE with new-style scanline encoding (literal runs only)."""
    height, width, _ = rgb.shape
    brightest = rgb.max(axis=-1)
    mantissa, exponent = np.frexp(brightest)
    scale = np.where(brightest > 1e-32, mantissa * 256.0 / np.maximum(brightest, 1e-32), 0.0)
    rgbe = np.zeros((height, width, 4), dtype=np.uint8)
    rgbe[..., :3] = np.clip(rgb * scale[..., None], 0, 255).astype(np.uint8)
    rgbe[..., 3] = np.where(brightest > 1e-32, exponent + 128, 0)
    with open(path, "wb") as handle:
        handle.write(b"#?RADIANCE\nFORMAT=32-bit_rle_rgbe\n\n")
        handle.write(f"-Y {height} +X {width}\n".encode())
        for row in rgbe:
            line = bytearray((2, 2, width >> 8, width & 0xFF))
            for channel in range(4):
                data = row[:, channel].tobytes()
                for start in range(0, width, 128):
                    chunk = data[start:start + 128]
                    line.append(len(chunk))
                    line += chunk
            handle.write(line)


def preview(rgb, exposure=1.0):
    mapped = rgb * exposure / (1 + rgb * exposure)
    return Image.fromarray((np.clip(mapped, 0, 1) ** (1 / 2.2) * 255 + 0.5).astype(np.uint8))


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--preset", choices=sorted(PRESETS), default="storm")
    parser.add_argument("--out", default="assets/sky")
    parser.add_argument("--name", help="file name without extension (default: preset_sky)")
    parser.add_argument("--width", type=int, default=2048)
    parser.add_argument("--azimuth", type=float, default=35.0, help="sun azimuth in degrees from +X")
    parser.add_argument("--elevation", type=float, help="sun elevation in degrees (default from preset)")
    parser.add_argument("--seed", type=int, default=3)
    args = parser.parse_args(argv)
    if not 256 <= args.width <= 8192 or args.width % 2:
        parser.error("--width must be an even number between 256 and 8192")
    elevation = PRESETS[args.preset]["elevation"] if args.elevation is None else args.elevation
    rgb, sun = sky(args.width, args.preset, args.azimuth, elevation, args.seed)
    os.makedirs(args.out, exist_ok=True)
    name = args.name or f"{args.preset}_sky"
    hdr = os.path.join(args.out, f"{name}.hdr")
    png = os.path.join(args.out, f"{name}_preview.png")
    meta = os.path.join(args.out, f"{name}.json")
    write_hdr(hdr, rgb)
    preview(rgb).save(png)
    info = {"preset": args.preset, "seed": args.seed, "azimuth_deg": args.azimuth, "elevation_deg": elevation,
            "sun_direction": [round(float(v), 4) for v in sun], "sun_color": PRESETS[args.preset]["sun"],
            "horizon_color": PRESETS[args.preset]["horizon"]}
    with open(meta, "w", encoding="utf-8") as handle:
        json.dump(info, handle, indent=2)
    record([hdr, png, meta], "generated: ogs-assets gen_sky.py", f"preset={args.preset} seed={args.seed}")
    print(f"Wrote {hdr}, {png}, {meta}")
    return 0


if __name__ == "__main__":
    for stream in (sys.stdout, sys.stderr):  # Windows pipes default to a legacy code page
        stream.reconfigure(encoding="utf-8", errors="replace")
    sys.exit(main())
