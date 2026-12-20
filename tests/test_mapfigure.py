import base64
import xml.etree.ElementTree as ET

import mapfigure
from conftest import FAKE_PNG

SVG = "{http://www.w3.org/2000/svg}"
ANNAPOLIS = {"lat": 38.9784, "lon": -76.4922, "name": "Annapolis"}
ST_MICHAELS = {"lat": 38.7854, "lon": -76.2244, "name": "St. Michaels"}
SOLOMONS = {"lat": 38.3218, "lon": -76.4547, "name": "Solomons"}
NEW_YORK = {"lat": 40.7003, "lon": -74.0170, "name": "New York"}
NORFOLK = {"lat": 36.8468, "lon": -76.2985, "name": "Norfolk"}


def _pts(*ps):
    return [(p["lat"], p["lon"]) for p in ps]


def test_fit_view_contains_all_points():
    pts = _pts(ANNAPOLIS, ST_MICHAELS, SOLOMONS, NEW_YORK)
    view = mapfigure.fit_view(pts, width=800, height=450, padding=48)
    for lat, lon in pts:
        x, y = view.to_image(lat, lon)
        assert 48 - 1e-6 <= x <= 800 - 48 + 1e-6
        assert 48 - 1e-6 <= y <= 450 - 48 + 1e-6
    # And it's the tightest fit: one zoom closer would overflow.
    closer = mapfigure.fit_view(pts, width=800, height=450, padding=48,
                                min_zoom=view.zoom + 1, max_zoom=view.zoom + 1)
    xs = [closer.to_image(lat, lon)[0] for lat, lon in pts]
    ys = [closer.to_image(lat, lon)[1] for lat, lon in pts]
    assert max(xs) - min(xs) > 800 - 96 or max(ys) - min(ys) > 450 - 96


def test_fit_view_closer_points_zoom_in():
    bay_hop = mapfigure.fit_view(_pts(ANNAPOLIS, ST_MICHAELS))
    passage = mapfigure.fit_view(_pts(NORFOLK, NEW_YORK))
    assert bay_hop.zoom > passage.zoom


def test_fit_view_single_point_clamped_to_max_zoom():
    view = mapfigure.fit_view(_pts(ANNAPOLIS), max_zoom=11)
    assert view.zoom == 11
    x, y = view.to_image(ANNAPOLIS["lat"], ANNAPOLIS["lon"])
    assert abs(x - 400) < 1e-6 and abs(y - 225) < 1e-6


def test_tiles_cover_view():
    view = mapfigure.fit_view(_pts(ANNAPOLIS, SOLOMONS))
    tiles = mapfigure.tiles_for_view(view)
    n = 2 ** view.zoom
    assert all(0 <= tx < n and 0 <= ty < n for tx, ty, _, _ in tiles)
    # Every corner and the centre of the image falls on some tile.
    for px, py in [(0, 0), (799, 0), (0, 449), (799, 449), (400, 225)]:
        assert any(ix <= px < ix + 256 and iy <= py < iy + 256 for _, _, ix, iy in tiles)
    assert len({(tx, ty) for tx, ty, _, _ in tiles}) == len(tiles)


def test_render_svg_has_markers_route_and_attribution(fake_tiles):
    svg = mapfigure.render_map_svg(ANNAPOLIS, [ST_MICHAELS, SOLOMONS], fetch_tile=fake_tiles)
    root = ET.fromstring(svg)
    assert root.get("width") == "800" and root.get("height") == "450"
    here = root.find(f"{SVG}g[@class='here']")
    assert here is not None and "Annapolis" in "".join(here.itertext())
    dests = root.findall(f"{SVG}g[@class='destination']")
    texts = ["".join(t.strip() for t in g.itertext()) for g in dests]
    assert texts == ["1St. Michaels", "2Solomons"]
    route = root.find(f"{SVG}polyline[@class='route']")
    assert route is not None and route.get("stroke-dasharray")
    assert len(route.get("points").split()) == 3
    assert "© OpenStreetMap contributors" in "".join(root.itertext())


def test_render_svg_embeds_fetched_tiles(fake_tiles):
    svg = mapfigure.render_map_svg(ANNAPOLIS, [ST_MICHAELS], fetch_tile=fake_tiles)
    images = ET.fromstring(svg).findall(f"{SVG}image")
    assert fake_tiles.calls and len(images) == len(fake_tiles.calls)
    expected = "data:image/png;base64," + base64.b64encode(FAKE_PNG).decode()
    assert all(img.get("href") == expected for img in images)
    assert "http" not in "".join(img.get("href") for img in images)


def test_render_svg_falls_back_when_tiles_fail(failing_tiles):
    svg = mapfigure.render_map_svg(ANNAPOLIS, [ST_MICHAELS], fetch_tile=failing_tiles)
    root = ET.fromstring(svg)
    assert failing_tiles.calls
    assert root.findall(f"{SVG}image") == []
    assert root.find(f"{SVG}rect").get("fill") == mapfigure.WATER
    assert root.find(f"{SVG}g[@class='here']") is not None
    assert root.find(f"{SVG}polyline[@class='route']") is not None


def test_cli_writes_svg(tmp_path, fake_tiles):
    out = tmp_path / "m.svg"
    rc = mapfigure.main(["--here", "38.9784,-76.4922,Annapolis",
                         "--dest", "38.7854,-76.2244,St. Michaels",
                         "--dest", "38.3218,-76.4547",
                         "--width", "600", "--height", "400", "--out", str(out)],
                        fetch_tile=fake_tiles)
    assert rc == 0
    root = ET.fromstring(out.read_text())
    assert root.get("width") == "600"
    assert len(root.findall(f"{SVG}g[@class='destination']")) == 2
    assert "St. Michaels" in "".join(root.itertext())
