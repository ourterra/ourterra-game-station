"""Seeded, vectorized noise: tileable 2D Perlin, fBm and Worley, plus 3D value noise.

Coordinates are in lattice units. A 2D function with period (px, py) repeats every px
units in x and py units in y, so textures built from it tile without seams.
"""
import numpy as np


def grid(width, height, period_x, period_y):
    """Pixel-centre coordinates covering exactly one period."""
    x = (np.arange(width, dtype=np.float32) + 0.5) * period_x / width
    y = (np.arange(height, dtype=np.float32) + 0.5) * period_y / height
    return np.meshgrid(x, y)


def _fade(t):
    return t * t * t * (t * (t * 6 - 15) + 10)


def perlin(x, y, period_x, period_y, seed=0):
    """Gradient noise in about [-1, 1], periodic with the given integer periods."""
    rng = np.random.default_rng(seed)
    angles = rng.uniform(0, 2 * np.pi, (period_y, period_x)).astype(np.float32)
    gx, gy = np.cos(angles), np.sin(angles)
    x0 = np.floor(x).astype(np.int64)
    y0 = np.floor(y).astype(np.int64)
    fx = (x - x0).astype(np.float32)
    fy = (y - y0).astype(np.float32)
    x0 %= period_x
    y0 %= period_y
    x1 = (x0 + 1) % period_x
    y1 = (y0 + 1) % period_y

    def corner(iy, ix, dy, dx):
        return gx[iy, ix] * dx + gy[iy, ix] * dy

    u = _fade(fx)
    top = corner(y0, x0, fy, fx) * (1 - u) + corner(y0, x1, fy, fx - 1) * u
    bottom = corner(y1, x0, fy - 1, fx) * (1 - u) + corner(y1, x1, fy - 1, fx - 1) * u
    v = _fade(fy)
    return (top * (1 - v) + bottom * v) * 1.41421356


def fbm(x, y, period_x, period_y, seed=0, octaves=4, gain=0.5):
    """Sum of octaves, normalized to about [-1, 1]. Stays tileable."""
    total = np.zeros(np.broadcast(x, y).shape, dtype=np.float32)
    amplitude, norm = 1.0, 0.0
    for octave in range(octaves):
        scale = 2 ** octave
        total += amplitude * perlin(x * scale, y * scale, period_x * scale, period_y * scale, seed + octave * 101)
        norm += amplitude
        amplitude *= gain
    return total / norm


def worley(x, y, period_x, period_y, seed=0, jitter=0.9):
    """Cellular noise: distances to the nearest and second nearest feature point, and the cell id."""
    rng = np.random.default_rng(seed)
    px = (0.5 + (rng.random((period_y, period_x)) - 0.5) * jitter).astype(np.float32)
    py = (0.5 + (rng.random((period_y, period_x)) - 0.5) * jitter).astype(np.float32)
    ids = rng.random((period_y, period_x)).astype(np.float32)
    cx = np.floor(x).astype(np.int64)
    cy = np.floor(y).astype(np.int64)
    shape = np.broadcast(x, y).shape
    first = np.full(shape, 1e9, dtype=np.float32)
    second = np.full(shape, 1e9, dtype=np.float32)
    nearest_id = np.zeros(shape, dtype=np.float32)
    for dy in (-1, 0, 1):
        for dx in (-1, 0, 1):
            ix, iy = cx + dx, cy + dy
            wx, wy = ix % period_x, iy % period_y
            distance = np.hypot(ix + px[wy, wx] - x, iy + py[wy, wx] - y)
            closer = distance < first
            second = np.where(closer, first, np.minimum(second, distance))
            nearest_id = np.where(closer, ids[wy, wx], nearest_id)
            first = np.where(closer, distance, first)
    return first, second, nearest_id


def value3(x, y, z, seed=0):
    """Smooth value noise in [0, 1] for points in 3D (not periodic)."""
    rng = np.random.default_rng(seed)
    table = rng.random(1 << 16).astype(np.float32)
    ix, iy, iz = (np.floor(a).astype(np.int64) for a in (x, y, z))
    fx, fy, fz = ((a - b).astype(np.float32) for a, b in ((x, ix), (y, iy), (z, iz)))
    u, v, w = _fade(fx), _fade(fy), _fade(fz)

    def at(dx, dy, dz):
        key = ((ix + dx) * 73856093) ^ ((iy + dy) * 19349663) ^ ((iz + dz) * 83492791)
        return table[key & 0xFFFF]

    x00 = at(0, 0, 0) * (1 - u) + at(1, 0, 0) * u
    x10 = at(0, 1, 0) * (1 - u) + at(1, 1, 0) * u
    x01 = at(0, 0, 1) * (1 - u) + at(1, 0, 1) * u
    x11 = at(0, 1, 1) * (1 - u) + at(1, 1, 1) * u
    y0 = x00 * (1 - v) + x10 * v
    y1 = x01 * (1 - v) + x11 * v
    return y0 * (1 - w) + y1 * w


def fbm3(x, y, z, seed=0, octaves=5, gain=0.5):
    total, amplitude, norm = 0.0, 1.0, 0.0
    for octave in range(octaves):
        scale = 2.0 ** octave
        total = total + amplitude * value3(x * scale, y * scale, z * scale, seed + octave * 31)
        norm += amplitude
        amplitude *= gain
    return total / norm


def smoothstep(edge0, edge1, value):
    t = np.clip((value - edge0) / (edge1 - edge0), 0.0, 1.0)
    return t * t * (3 - 2 * t)
