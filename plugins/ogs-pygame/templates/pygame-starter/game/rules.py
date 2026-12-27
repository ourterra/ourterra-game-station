"""Game rules only: no pygame here, so tests run anywhere."""
import math
import random
from dataclasses import dataclass


@dataclass
class Config:
    """Numbers you tune while playing."""

    width: int = 800
    height: int = 600
    player_speed: float = 260.0
    player_size: float = 32.0
    gem_size: float = 18.0
    gem_count: int = 5
    round_seconds: float = 45.0
    seed: int = 7


class Round:
    """One round. Positions are centres in arena pixels, y grows downwards."""

    def __init__(self, config=None):
        self.config = config or Config()
        self.rng = random.Random(self.config.seed)
        self.restart()

    def restart(self):
        self.score = 0
        self.time_left = self.config.round_seconds
        self.player = [self.config.width / 2, self.config.height / 2]
        self.gems = [self._free_spot() for _ in range(self.config.gem_count)]

    @property
    def finished(self):
        return self.time_left <= 0

    def step(self, dt, intent=(0.0, 0.0)):
        """Advance by dt seconds. intent is the wanted direction, length 0..1."""
        if self.finished:
            return
        dx, dy = intent
        length = math.hypot(dx, dy)
        if length > 1:
            dx, dy = dx / length, dy / length
        half = self.config.player_size / 2
        speed = self.config.player_speed * dt
        self.player[0] = min(max(self.player[0] + dx * speed, half), self.config.width - half)
        self.player[1] = min(max(self.player[1] + dy * speed, half), self.config.height - half)
        self._collect()
        self.time_left = max(0.0, self.time_left - dt)

    def _collect(self):
        reach = (self.config.player_size + self.config.gem_size) / 2
        for index, (x, y) in enumerate(self.gems):
            if abs(x - self.player[0]) < reach and abs(y - self.player[1]) < reach:
                self.score += 1
                self.gems[index] = self._free_spot()

    def _free_spot(self):
        margin = self.config.gem_size
        spot = (self.config.width / 2, self.config.height / 2)
        for _ in range(16):
            spot = (self.rng.uniform(margin, self.config.width - margin),
                    self.rng.uniform(margin, self.config.height - margin))
            if math.dist(spot, self.player) > self.config.player_size * 4:
                break
        return spot


def autopilot(round_):
    """Direction toward the nearest gem. Used by the self-play run and the tests."""
    px, py = round_.player
    gx, gy = min(round_.gems, key=lambda gem: math.dist(gem, (px, py)))
    length = math.hypot(gx - px, gy - py)
    return ((gx - px) / length, (gy - py) / length) if length else (0.0, 0.0)
