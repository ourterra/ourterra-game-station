"""Building blocks shared by the surface generators: colours, ambient occlusion, courses of blocks."""
import numpy as np

import ogs_noise as noise


def color(rgb):
    return np.array(rgb, dtype=np.float32) / 255.0


def mix(a, b, t):
    t = np.clip(t, 0, 1)
    if np.ndim(a) and np.shape(a)[-1] == 3 and np.ndim(t) == 2:
        t = t[..., None]
    return a * (1 - t) + b * t


def box_blur(image, radius):
    """Wrap-around box blur, so tiling is preserved."""
    total = np.zeros_like(image)
    for shift in range(-radius, radius + 1):
        total += np.roll(image, shift, axis=0)
    result = np.zeros_like(image)
    for shift in range(-radius, radius + 1):
        result += np.roll(total, shift, axis=1)
    return result / (2 * radius + 1) ** 2


def occlusion(height, size, strength):
    blurred = box_blur(height, max(2, size // 96))
    return np.clip(1.0 - np.clip(blurred - height, 0, None) * strength, 0.0, 1.0)


def field(size, period, seed, octaves=4, gain=0.5, stretch=1):
    """Tileable fBm in about [-1, 1]; stretch > 1 draws it out along x."""
    x, y = noise.grid(size, size, period, period * stretch)
    return noise.fbm(x, y, period, period * stretch, seed, octaves, gain)


class Blocks:
    """Courses of blocks (bricks, cut stones, setts, slates, planks) that tile without seams.

    u and v run from 0 to 1 inside each block, width and height are its share of the tile, tone and
    mood are two random numbers per block. warp_x and warp_y bend the joints (in shares of the tile).
    """

    def __init__(self, size, seed, rows, columns, shift=0.5, vary=0.0, warp_x=0.0, warp_y=0.0):
        rng = np.random.default_rng(seed)
        axis = (np.arange(size, dtype=np.float32) + 0.5) / size
        x, y = np.meshgrid(axis, axis)
        across = (y + warp_y) % 1.0 * rows
        row = np.minimum(np.floor(across).astype(np.int64), rows - 1)
        self.v = (across - row).astype(np.float32)
        self.height = 1.0 / rows
        self.u, self.width, self.tone, self.mood = (np.zeros((size, size), np.float32) for _ in range(4))
        along = (x + warp_x) % 1.0
        for index in range(rows):
            widths = 1 + vary * rng.uniform(-1, 1, columns)
            widths /= widths.sum()
            ends = np.cumsum(widths)
            starts = ends - widths
            tone, mood = rng.random(columns), rng.random(columns)
            here = row == index
            place = (along[here] - shift * (index % 2) / columns - rng.uniform(-0.5, 0.5) * vary / columns) % 1.0
            block = np.minimum(np.searchsorted(ends, place, side="right"), columns - 1)
            self.u[here] = (place - starts[block]) / widths[block]
            self.width[here] = widths[block]
            self.tone[here] = tone[block]
            self.mood[here] = mood[block]

    def inside(self, radius):
        """Distance to the edge of the block in shares of the tile, with rounded corners."""
        qx = np.abs(self.u - 0.5) * self.width - (self.width / 2 - radius)
        qy = np.abs(self.v - 0.5) * self.height - (self.height / 2 - radius)
        return radius - np.hypot(np.maximum(qx, 0), np.maximum(qy, 0)) - np.minimum(np.maximum(qx, qy), 0)
