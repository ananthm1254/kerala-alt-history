"""Map frames: one projected rectangle shared by the basemap PNG and the animation.

A MapFrame is saved as JSON next to its basemap PNG. Animation code converts lon/lat to pixels or to
manim scene units with it, so units, arrows and labels sit exactly on the rendered terrain.
"""
from __future__ import annotations

import json
from dataclasses import asdict, dataclass
from pathlib import Path

from functools import lru_cache

from pyproj import Transformer

DEFAULT_CRS = "EPSG:32643"  # UTM 43N: true shapes for Kerala, Canara and the Nilgiris


@lru_cache(maxsize=None)
def _transformer(crs: str) -> Transformer:
    """One Transformer per CRS. Building one is slow and leaks memory (pyproj 3.7 / PROJ 9.5), and the scenes call
    to_scene for every pinned label on every frame: a new Transformer per call grew a manim process to 6 GB."""
    return Transformer.from_crs("EPSG:4326", crs, always_xy=True)


@dataclass
class MapFrame:
    crs: str
    x0: float  # metres, left
    x1: float  # right
    y0: float  # bottom
    y1: float  # top
    width: int  # basemap pixels
    height: int

    @classmethod
    def around(cls, lon: float, lat: float, height_km: float, width: int = 5760, height: int = 3240,
               crs: str = DEFAULT_CRS) -> "MapFrame":
        """A frame centred on lon/lat, height_km tall, with the pixel aspect ratio (16:9 by default)."""
        cx, cy = _transformer(crs).transform(lon, lat)
        h = height_km * 1000
        w = h * width / height
        return cls(crs, cx - w / 2, cx + w / 2, cy - h / 2, cy + h / 2, width, height)

    @classmethod
    def load(cls, path: Path) -> "MapFrame":
        return cls(**json.loads(Path(path).read_text()))

    def save(self, path: Path) -> None:
        Path(path).write_text(json.dumps(asdict(self), indent=2))

    @property
    def _fwd(self) -> Transformer:
        return _transformer(self.crs)

    def to_xy(self, lon, lat):
        return self._fwd.transform(lon, lat)

    def to_px(self, lon, lat):
        x, y = self.to_xy(lon, lat)
        return ((x - self.x0) / (self.x1 - self.x0) * self.width,
                (self.y1 - y) / (self.y1 - self.y0) * self.height)

    def to_scene(self, lon, lat, scene_width: float = 16.0):
        """Manim coordinates when the basemap image is shown scene_width units wide, centred on ORIGIN."""
        x, y = self.to_xy(lon, lat)
        sw = scene_width
        sh = sw * self.height / self.width
        return ((x - self.x0) / (self.x1 - self.x0) * sw - sw / 2,
                (y - self.y0) / (self.y1 - self.y0) * sh - sh / 2, 0.0)

    def km_per_scene_unit(self, scene_width: float = 16.0) -> float:
        return (self.x1 - self.x0) / 1000 / scene_width
