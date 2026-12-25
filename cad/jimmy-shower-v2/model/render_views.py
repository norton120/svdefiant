"""3-view + iso PNG renderer for layered STL exports (orthographic, colour per layer).

    python model/render_views.py out/tank_unit_shower_18in.png out/stl/tank_unit_shower_18in_*.stl
Layer colour is picked from the STL file name suffix.
"""
import sys
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from mpl_toolkits.mplot3d.art3d import Poly3DCollection
from stl import mesh

COLORS = {"shell": "#9fb6cd", "ports": "#c0c0c0", "internals": "#b8860b", "safety": "#ff4500",
          "valve": "#555555", "electronics": "#e0c060", "mount": "#8fbc8f", "insulation": "#90ee90",
          "plate": "#f0f0f0", "box": "#d0a070", "display": "#202020", "buttons": "#4060c0", "boards": "#2e8b57"}
ALPHA = {"insulation": 0.25, "plate": 0.5, "box": 0.35}


def layer_of(path):
    stem = path.rsplit("/", 1)[-1][:-4]
    return stem.rsplit("_", 1)[-1]


def clipped(m, box):
    """Keep triangles whose centroid lies inside box = (xmin,xmax,ymin,ymax,zmin,zmax) in inches."""
    v = m.vectors
    if box is None:
        return v
    c = v.mean(1) / 25.4
    k = np.all([(c[:, i] >= box[2 * i]) & (c[:, i] <= box[2 * i + 1]) for i in range(3)], axis=0)
    return v[k]


def main(out, paths, title="", box=None, views=None, skip=(), grid=None):
    meshes = [(layer_of(p), mesh.Mesh.from_file(p)) for p in paths if layer_of(p) not in skip]
    meshes = [(n, type("M", (), {"vectors": clipped(m, box)})) for n, m in meshes]
    meshes = [(n, m) for n, m in meshes if len(m.vectors)]
    allp = np.concatenate([m.vectors.reshape(-1, 3) for _, m in meshes]) / 25.4
    lo, hi = allp.min(0), allp.max(0)
    views = views or [(20, -60, "iso"), (0, -90, "front (from +Y)"), (0, 0, "side (from +X)"), (90, -90, "plan (from above)")]
    rows, cols = grid or (1, len(views))
    fig = plt.figure(figsize=(5 * len(views), 10) if grid is None else (16, 10))
    for i, (el, az, t) in enumerate(views):
        ax = fig.add_subplot(rows, cols, i + 1, projection="3d")
        ax.set_proj_type("ortho")
        for name, m in meshes:
            pc = Poly3DCollection(m.vectors / 25.4, facecolor=COLORS.get(name, "lightsteelblue"),
                                  edgecolor="k", linewidths=0.03, alpha=ALPHA.get(name, 1.0))
            ax.add_collection3d(pc)
        ax.auto_scale_xyz(*[(lo[k], hi[k]) for k in range(3)])
        ax.set_box_aspect(np.maximum(hi - lo, 0.5))
        ax.view_init(el, az)
        ax.set_title(t, fontsize=9)
        ax.tick_params(labelsize=6)
        ax.set_xlabel("x in", fontsize=6); ax.set_ylabel("y in", fontsize=6); ax.set_zlabel("z in", fontsize=6)
    fig.suptitle(f"{title}   shown extent {hi[0]-lo[0]:.2f} x {hi[1]-lo[1]:.2f} x {hi[2]-lo[2]:.2f} in (X x Y x Z)", fontsize=10)
    if grid is None:
        plt.subplots_adjust(left=0.0, right=1.0, bottom=0.02, top=0.93, wspace=0.0)
    else:
        plt.subplots_adjust(left=0.02, right=0.98, bottom=0.03, top=0.94, wspace=0.05, hspace=0.08)
    plt.savefig(out, dpi=80)


if __name__ == "__main__":
    out = sys.argv[1]
    paths = [p for p in sys.argv[2:] if p.endswith(".stl")]
    box = None
    skip = ()
    for a in sys.argv[2:]:
        if a.startswith("--box="):
            box = [float(v) for v in a[6:].split(",")]
        if a.startswith("--skip="):
            skip = tuple(a[7:].split(","))
    views = None
    if "--wallbox" in sys.argv:   # control box: the face is +Z
        views = [(25, -60, "iso"), (90, -90, "face (from the room)"), (0, 0, "side (from +X)"), (0, -90, "bottom edge (from -Y)")]
    grid = (2, 2) if "--grid" in sys.argv else None   # long flat parts (horizontal sink): 2 x 2 panels
    main(out, paths, out.rsplit("/", 1)[-1][:-4], box=box, skip=skip, views=views, grid=grid)
