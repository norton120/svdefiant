#!/usr/bin/env python3
"""Static route-map figure: one current point + ordered destinations → SVG.

The map is zoomed and centred so every point fits with a margin, OpenStreetMap
tiles covering the view are fetched once and embedded inline, and markers, a
dashed route, and attribution are drawn on top. The result is a single
self-contained SVG, so the site never loads tiles from the visitor's browser.
If tiles can't be fetched the map still renders on a plain water background.

Standard library only.

    python3 scripts/mapfigure.py --here 38.97,-76.49,Annapolis \
        --dest 38.78,-76.22,"St. Michaels" --dest 38.32,-76.45,Solomons \
        --out content/planner/map.svg

then place it on a page with the `map` shortcode: {{</* map src="map.svg" */>}}
"""
from __future__ import annotations

import argparse
import base64
import math
import sys
import urllib.request
from dataclasses import dataclass
from pathlib import Path
from typing import Callable
from xml.sax.saxutils import escape

TILE_SIZE = 256
TILE_URL = "https://tile.openstreetmap.org/{z}/{x}/{y}.png"
USER_AGENT = "svdefiant-mapfigure/0.1 (+https://svdefiant.com)"
ATTRIBUTION = "© OpenStreetMap contributors"
WATER = "#aad3df"


TileFetcher = Callable[[int, int, int], "bytes | None"]


@dataclass(frozen=True)
class View:
    zoom: int
    cx: float  # centre, world-pixel x at `zoom`
    cy: float
    width: int
    height: int

    @property
    def left(self) -> float:
        return self.cx - self.width / 2

    @property
    def top(self) -> float:
        return self.cy - self.height / 2

    def to_image(self, lat: float, lon: float) -> tuple[float, float]:
        x, y = lonlat_to_px(lat, lon, self.zoom)
        return x - self.left, y - self.top


def lonlat_to_px(lat: float, lon: float, zoom: int) -> tuple[float, float]:
    """Web Mercator world-pixel coordinates at `zoom`."""
    scale = TILE_SIZE * (2 ** zoom)
    lat = max(min(lat, 85.0511), -85.0511)
    x = (lon + 180.0) / 360.0 * scale
    s = math.sin(math.radians(lat))
    y = (0.5 - math.log((1 + s) / (1 - s)) / (4 * math.pi)) * scale
    return x, y


def fit_view(points: list[tuple[float, float]], width: int = 800, height: int = 450,
             padding: int = 48, min_zoom: int = 2, max_zoom: int = 12) -> View:
    """Largest zoom at which all (lat, lon) points plus padding fit the image."""
    inner_w, inner_h = width - 2 * padding, height - 2 * padding
    for zoom in range(max_zoom, min_zoom - 1, -1):
        xs, ys = zip(*(lonlat_to_px(lat, lon, zoom) for lat, lon in points))
        if max(xs) - min(xs) <= inner_w and max(ys) - min(ys) <= inner_h:
            break
    return View(zoom, (min(xs) + max(xs)) / 2, (min(ys) + max(ys)) / 2, width, height)


def tiles_for_view(view: View) -> list[tuple[int, int, float, float]]:
    """(tile_x, tile_y, image_x, image_y) for every tile overlapping the view."""
    n = 2 ** view.zoom
    tx0, tx1 = math.floor(view.left / TILE_SIZE), math.floor((view.left + view.width - 1) / TILE_SIZE)
    ty0, ty1 = math.floor(view.top / TILE_SIZE), math.floor((view.top + view.height - 1) / TILE_SIZE)
    out = []
    for ty in range(max(ty0, 0), min(ty1, n - 1) + 1):
        for tx in range(tx0, tx1 + 1):
            out.append((tx % n, ty, tx * TILE_SIZE - view.left, ty * TILE_SIZE - view.top))
    return out


def fetch_osm_tile(z: int, x: int, y: int) -> bytes | None:
    req = urllib.request.Request(TILE_URL.format(z=z, x=x, y=y),
                                 headers={"User-Agent": USER_AGENT})
    try:
        with urllib.request.urlopen(req, timeout=15) as r:
            return r.read()
    except Exception:  # network, HTTP, timeout: fall back to plain water
        return None


def render_map_svg(here: dict, destinations: list[dict], width: int = 800,
                   height: int = 450, fetch_tile: TileFetcher = fetch_osm_tile) -> str:
    """SVG for `here` ({lat, lon, name?}) and ordered `destinations` (same shape)."""
    points = [(here["lat"], here["lon"])] + [(d["lat"], d["lon"]) for d in destinations]
    view = fit_view(points, width, height)
    parts = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" '
        f'viewBox="0 0 {width} {height}" font-family="system-ui, sans-serif">',
        f'<rect width="{width}" height="{height}" fill="{WATER}"/>',
    ]
    for tx, ty, ix, iy in tiles_for_view(view):
        data = fetch_tile(view.zoom, tx, ty)
        if not data:
            continue
        uri = "data:image/png;base64," + base64.b64encode(data).decode()
        parts.append(f'<image x="{ix:.1f}" y="{iy:.1f}" width="{TILE_SIZE}" '
                     f'height="{TILE_SIZE}" href="{uri}"/>')

    xy = [view.to_image(lat, lon) for lat, lon in points]
    if len(xy) > 1:
        path = " ".join(f"{x:.1f},{y:.1f}" for x, y in xy)
        parts.append(f'<polyline class="route" points="{path}" fill="none" stroke="#1e3a8a" '
                     'stroke-width="3" stroke-dasharray="8 6" stroke-linecap="round"/>')

    for i, ((x, y), d) in enumerate(zip(xy[1:], destinations), start=1):
        parts.append(f'<g class="destination"><circle cx="{x:.1f}" cy="{y:.1f}" r="11" '
                     'fill="#b91c1c" stroke="#fff" stroke-width="2"/>'
                     f'<text x="{x:.1f}" y="{y + 4:.1f}" text-anchor="middle" font-size="12" '
                     f'font-weight="700" fill="#fff">{i}</text>')
        if d.get("name"):
            parts.append(_label(x + 15, y + 4, d["name"]))
        parts.append('</g>')

    hx, hy = xy[0]
    parts.append(f'<g class="here"><circle cx="{hx:.1f}" cy="{hy:.1f}" r="9" fill="#2563eb" '
                 'stroke="#fff" stroke-width="3"/>')
    parts.append(_label(hx + 15, hy + 4, here.get("name") or "Here"))
    parts.append('</g>')

    parts.append(f'<text x="{width - 6}" y="{height - 6}" text-anchor="end" font-size="11" '
                 f'fill="#334155" stroke="#fff" stroke-width="3" paint-order="stroke">'
                 f'{escape(ATTRIBUTION)}</text>')
    parts.append('</svg>')
    return "\n".join(parts) + "\n"


def _label(x: float, y: float, text: str) -> str:
    return (f'<text x="{x:.1f}" y="{y:.1f}" font-size="13" font-weight="600" fill="#0f172a" '
            f'stroke="#fff" stroke-width="3" paint-order="stroke">{escape(text)}</text>')


def parse_point(spec: str) -> dict:
    """"LAT,LON[,LABEL]" → {lat, lon, name}."""
    lat, lon, *rest = spec.split(",", 2)
    return {"lat": float(lat), "lon": float(lon), "name": rest[0] if rest else None}


def main(argv: list[str] | None = None, fetch_tile: TileFetcher = fetch_osm_tile) -> int:
    p = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    p.add_argument("--here", required=True, type=parse_point, help="LAT,LON[,LABEL]")
    p.add_argument("--dest", action="append", default=[], type=parse_point,
                   help="LAT,LON[,LABEL]; repeat in visit order")
    p.add_argument("--width", type=int, default=800)
    p.add_argument("--height", type=int, default=450)
    p.add_argument("--out", required=True, type=Path)
    args = p.parse_args(argv)

    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(render_map_svg(args.here, args.dest, args.width, args.height,
                                       fetch_tile=fetch_tile))
    print(f"wrote {args.out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
