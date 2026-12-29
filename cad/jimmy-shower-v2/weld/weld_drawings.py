"""Jimmy Shower V2 - weld fabrication drawings, generated from the tank model.

    python weld/weld_drawings.py      (run from cad/jimmy-shower-v2/)

Produces, in weld/ (rev F, 2026-12-29: welder review - forged couplings, fillet welds, tight saddles,
drill depth to the point; rev E, 2026-12-24: the ONLY welds are plain radial 1/2" half couplings on a
stock spool; both end caps are bought, the element-end one with its 1.5" port built in):
    JS2-W1_spool_18in.svg    18" spool (shower, VERTICAL) + 3 radial half couplings
    JS2-W2_top_cap.svg       shower top cap: MACHINING ONLY, 2 x #6-32 blind tapped at the centre
    JS2-W3_spool_12in.svg    12" spool (sink, HORIZONTAL) + 2 radial half couplings
    JS2-W4_sink_element_end_cap.svg   sink element-end cap (stock eccentric cap reducer): MACHINING ONLY,
                             2 x #6-32 blind tapped above centre
    jimmy_shower_v2_weld_drawings.pdf   all four sheets

Geometry comes from model/tank_unit.py (build123d): views are hidden-line projections
of the model parts (Shape.project_to_viewport), sections are build123d splits, and
every dimension number is read from the model constants, not typed in here.
Values the model marks ASSUMED are flagged "ASSUMED" on the sheets.
"""
import math
import os
import sys
import warnings

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.backends.backend_pdf import PdfPages
from matplotlib.patches import PathPatch, Rectangle, Arc
from matplotlib.path import Path

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "model"))
import tank_unit as tu  # noqa: E402
from build123d import Box, Compound, Keep, Plane, Pos, GeomType, Align  # noqa: E402

warnings.filterwarnings("ignore", category=DeprecationWarning)
plt.rcParams.update({"svg.fonttype": "none", "font.family": "DejaVu Sans", "font.size": 7.5})

IN = tu.IN
SHEET_W, SHEET_H = 17.0, 11.0          # ANSI B landscape
DATE, REV = "2026-12-29", "F"
LW_VIS, LW_HID, LW_DIM = 0.9, 0.5, 0.45
FS_DIM, FS_NOTE, FS_TITLE = 7.5, 7.0, 9.0

# ------------------------------------------------------------------ model data --
Z_SP0 = tu.CAP_T + tu.GASKET_T                 # spool bottom face above the bottom cap outer face
INLET_FROM_FACE = tu.INLET_H - tu.GASKET_T     # height from the spool's bottom ferrule face
SENSOR_FROM_FACE = tu.SENSOR_H - tu.GASKET_T
HC_FACE_R = tu.SPOOL_OD / 2 + tu.HC_LEN        # coupling outer face from the tube axis (as modelled)
CLAMP_TOP_ABOVE_FACE = tu.CLAMP3_W / 2 - tu.GASKET_T / 2   # 3" clamp edge above the spool face
OUTLET_BELOW_TOP = tu.OUTLET_BELOW_TOP         # hot outlet centre below the spool's TOP ferrule face


def parts(L):
    unit, layers, info = tu.build(L, insulation=False)
    return {s.label: s for v in layers.values() for s in v}


def pick(pp, prefix):
    hits = [s for k, s in pp.items() if k.startswith(prefix)]
    assert hits, prefix
    return hits[0]


def fuse(*shapes):
    out = shapes[0]
    for s in shapes[1:]:
        out = out + s
    return out


def shifted(shape, dz_in):
    return Pos(0, 0, dz_in * IN) * shape


# --------------------------------------------------------------- projection --
VIEWS = {  # name: (viewport origin direction, up)  -> 2D: front=(-X, Z), top=(X, Y)
    "front": ((0, 1, 0), (0, 0, 1)),
    "top": ((0, 0, 1), (0, 1, 0)),
    "end": ((1, 0, 0), (0, 0, 1)),     # from +X: 2D = (Y, Z)
}


def _poly(edge, n_curve=64):
    if edge.geom_type == GeomType.LINE:
        ts = (0.0, 1.0)
    else:
        ts = [i / n_curve for i in range(n_curve + 1)]
    pts = [edge.position_at(t) for t in ts]
    return [(p.X / IN, p.Y / IN) for p in pts]


def project(shape, view):
    d, up = VIEWS[view]
    origin = tuple(10000 * c for c in d)
    vis, hid = shape.project_to_viewport(origin, up, (0, 0, 0))
    return [_poly(e) for e in vis], [_poly(e) for e in hid]


def section_faces(shape, plane_y=0.0):
    """Cut on the plane y = plane_y, keep y <= plane_y (the half away from a +Y viewer)."""
    pl = Plane(origin=(0, plane_y * IN, 0), x_dir=(1, 0, 0), z_dir=(0, -1, 0))
    half = shape.split(pl, keep=Keep.TOP)
    faces = [f for f in half.faces()
             if abs(f.center().Y - plane_y * IN) < 1e-3 and abs(abs(f.normal_at().Y) - 1) < 1e-6]
    return half, faces


def face_path(face):
    verts, codes = [], []
    for w in [face.outer_wire()] + list(face.inner_wires()):
        pts = []
        for e in w.edges():
            q = [(-p.X / IN, p.Z / IN) for p in
                 [e.position_at(t) for t in ((0, 1) if e.geom_type == GeomType.LINE else [i / 32 for i in range(33)])]]
            if pts and math.dist(pts[-1], q[-1]) < math.dist(pts[-1], q[0]):
                q = q[::-1]
            pts += q
        verts += pts + [pts[0]]
        codes += [Path.MOVETO] + [Path.LINETO] * (len(pts) - 1) + [Path.CLOSEPOLY]
    return Path(verts, codes)


# --------------------------------------------------------------- sheet kit --
class View:
    """An axes placed on the sheet so that 1 model inch = `scale` sheet inches."""

    def __init__(self, fig, left, bottom, width, height, cx, cy, scale, title):
        self.ax = fig.add_axes([left / SHEET_W, bottom / SHEET_H, width / SHEET_W, height / SHEET_H])
        self.s = scale
        hw, hh = width / 2 / scale, height / 2 / scale
        self.ax.set_xlim(cx - hw, cx + hw)
        self.ax.set_ylim(cy - hh, cy + hh)
        self.ax.set_aspect("equal")
        self.ax.axis("off")
        sc = "1:1" if scale == 1 else (f"{scale:g}:1" if scale > 1 else f"1:{1 / scale:g}")
        if len(sc) > 7:   # e.g. 0.75 -> 3:4 (the shower sheets' scales print as before)
            from fractions import Fraction
            fr = Fraction(scale).limit_denominator(8)
            sc = f"{fr.numerator}:{fr.denominator}"
        fig.text((left + width / 2) / SHEET_W, (bottom - 0.05) / SHEET_H, f"{title}   (scale {sc})",
                 ha="center", va="top", fontsize=FS_TITLE, weight="bold")
        self.gap = 0.06 / scale          # extension-line gap in model inches
        self.tick = 0.12 / scale

    def lines(self, polys, hidden=False, color="black", lw=None, ls=None):
        for p in polys:
            xs, ys = zip(*p)
            self.ax.plot(xs, ys, color=color, lw=lw or (LW_HID if hidden else LW_VIS),
                         ls=ls or ((0, (4, 2)) if hidden else "-"), solid_capstyle="round")

    def shape(self, shape, view, hidden=True, **kw):
        vis, hid = project(shape, view)
        self.lines(vis, **kw)
        if hidden:
            self.lines(hid, hidden=True)

    def hatch(self, faces):
        for f in faces:
            self.ax.add_patch(PathPatch(face_path(f), facecolor="none", edgecolor="black", hatch="////", lw=0.0))

    def centerline(self, p1, p2):
        self.ax.plot(*zip(p1, p2), color="black", lw=0.35, ls=(0, (10, 2, 2, 2)))

    def _arrow(self, a, b):
        self.ax.annotate("", xy=b, xytext=a, arrowprops=dict(arrowstyle="<|-|>", lw=LW_DIM, color="black",
                                                             shrinkA=0, shrinkB=0, mutation_scale=7))

    def hdim(self, x1, x2, y_from1, y_from2, y_dim, text, above=True):
        g = self.gap if y_dim > max(y_from1, y_from2) else -self.gap
        for x, yf in ((x1, y_from1), (x2, y_from2)):
            self.ax.plot([x, x], [yf + g, y_dim + g], color="black", lw=LW_DIM)
        self._arrow((x1, y_dim), (x2, y_dim))
        self.ax.text((x1 + x2) / 2, y_dim + (self.gap if above else -self.gap), text, ha="center",
                     va="bottom" if above else "top", fontsize=FS_DIM,
                     bbox=dict(fc="white", ec="none", pad=0.6))

    def vdim(self, y1, y2, x_from1, x_from2, x_dim, text, left=True):
        g = self.gap if x_dim > max(x_from1, x_from2) else -self.gap
        for y, xf in ((y1, x_from1), (y2, x_from2)):
            self.ax.plot([xf + g, x_dim + g], [y, y], color="black", lw=LW_DIM)
        self._arrow((x_dim, y1), (x_dim, y2))
        self.ax.text(x_dim + (-self.gap if left else self.gap), (y1 + y2) / 2, text,
                     ha="right" if left else "left", va="center", fontsize=FS_DIM,
                     bbox=dict(fc="white", ec="none", pad=0.6))

    def leader(self, xy, xytext, text, ha="left", color="black", fs=FS_DIM):
        self.ax.annotate(text, xy=xy, xytext=xytext, fontsize=fs, ha=ha, va="center", color=color,
                         arrowprops=dict(arrowstyle="-|>", lw=LW_DIM, color=color, shrinkA=1, shrinkB=0,
                                         mutation_scale=7),
                         bbox=dict(fc="white", ec="none", pad=0.5))

    def weld_bead(self, pts, color="black"):
        self.ax.add_patch(plt.Polygon(pts, closed=True, fc=color, ec=color, lw=0.3))

    def note(self, x, y, text, ha="left", fs=FS_NOTE, **kw):
        self.ax.text(x, y, text, ha=ha, va="top", fontsize=fs, **kw)


GENERAL_NOTES = [
    # one entry per note; wrapped into two columns at render time
    "1. MATERIAL: spools 316 (Glacier SP-R300-018 / -012, 0.065\" wall). Couplings: 1/2\" NPT class 3000 FORGED half "
    "couplings, 316/316L, ASTM A182 / ASME B16.11 (BuyFittingsOnline 3034-P).",
    "2. PREP BEFORE WELDING (machining): drill the radial wall holes; saddle-cut each coupling to the 3.000 OD, fit-up "
    "gap <= .010\". First FIND THE SPOOL'S FACTORY FERRULE-TO-TUBE WELDS: if a fitting would land on one, move that "
    "fitting along the axis, AWAY from the end, until its weld toe clears the factory bead by >= 1/8\" (same clocking), "
    "and tell the owner the new position.",
    "3. PROCESS: GTAW (TIG), filler ER316L. ARGON BACK-PURGE every coupling weld (water side not exposed to air while "
    "hot; no sugaring).",
    "4. WELD: 0.12\" fillet all round, fused into both parts, from the OUTSIDE only. No bevel, groove or full "
    "penetration; do not weld through the tube wall. No undercut. NO spatter or grinding debris inside.",
    "5. PASSIVATE after welding and machining (e.g. citric per ASTM A967). Rinse tapped holes and threads.",
    "6. PROTECT THE TRI-CLAMP FERRULE SEALING FACES on both spool ends from heat, arc strike and spatter: cover them and "
    "heat-sink the ferrules. Nearest couplings: centred 1.69\" from the bottom / element-end face (weld toe ~1.0\") "
    "and, shower only, 1.25\" from the TOP face (toe ~0.57\"). Check both faces are flat after.",
    "7. 1/2\" NPT threads: protect during welding; chase after welding if distorted.",
    "8. Inches. Unless noted: linear +/-1/32, angles +/-2 deg; coupling axes radial and square to the tube within 2 deg. "
    "Values marked ASSUMED are the CAD model's: measure the real part and tell the owner if it differs.",
    "9. LEAK TEST (by the OWNER on the finished unit, not in the welding scope): water to 70 psi (1.5 x ~45 psi house "
    "pressure) on its caps, gaskets and clamps, ports plugged; 10 min, no weeps, no pressure drop.",
    "10. PRESSURE: no relief valve, by design. The cold inlet has no check valve and stays open to the house fresh-water "
    "accumulator (bladder tank), which takes the heat expansion (~45 mL even at 160 F), so the tank sees only house "
    "pressure (pump cut-off ~45 psi). A runaway heater is stopped by a 160 F manual-reset cutoff on the cap, wired in "
    "series with the element.",
    "QTY PER VARIANT (1 each): shower (18\", VERTICAL): JS2-W1, W2. Sink (12\", HORIZONTAL): JS2-W3, W4. WELDS: shower 3 "
    "couplings (cold inlet, sensor, hot outlet); sink 2 (cold inlet, sensor; its hot outlet is the bought far-end cap). "
    "NO welding on any cap: W2 and W4 are drilling and tapping only.",
]


def sheet(num, part, qty, scale_note):
    fig = plt.figure(figsize=(SHEET_W, SHEET_H))
    fig.patches.append(Rectangle((0.3 / SHEET_W, 0.3 / SHEET_H), (SHEET_W - 0.6) / SHEET_W, (SHEET_H - 0.6) / SHEET_H,
                                 transform=fig.transFigure, fill=False, lw=1.2))
    # title block (bottom right)
    x0, y0, w, h = SHEET_W - 0.3 - 6.6, 0.3, 6.6, 2.0
    fig.patches.append(Rectangle((x0 / SHEET_W, y0 / SHEET_H), w / SHEET_W, h / SHEET_H, transform=fig.transFigure,
                                 fill=False, lw=1.0))
    rows = [("", "S/V Defiant — Jimmy Shower V2", 12, "bold"),
            ("PART", part, 8.5, "bold"),
            ("MATERIAL", "316 spool + forged 316/316L couplings, filler ER316L (caps: as bought)", 8, "normal"),
            ("QTY", qty, 8, "normal"),
            ("DWG", f"JS2-{num}    REV {REV}    DATE {DATE}    UNITS: inches    {scale_note}", 8, "normal"),
            ("SOURCE", "cad/jimmy-shower-v2/weld/weld_drawings.py from model/tank_unit.py (svdefiant)", 6.5, "normal")]
    import textwrap
    rows[1] = ("PART", "\n".join(textwrap.wrap(part, 62)), 8.5, "bold")
    rh = h / len(rows)
    for i, (k, v, fs, wt) in enumerate(rows):
        yy = y0 + h - (i + 0.5) * rh
        if i:
            fig.lines.append(plt.Line2D([x0 / SHEET_W, (x0 + w) / SHEET_W], [(y0 + h - i * rh) / SHEET_H] * 2,
                                        transform=fig.transFigure, lw=0.5, color="black"))
        if k:
            fig.text((x0 + 0.08) / SHEET_W, yy / SHEET_H, k, fontsize=6, va="center", color="dimgray")
        fig.text((x0 + (0.95 if k else w / 2)) / SHEET_W, yy / SHEET_H, v, fontsize=fs, weight=wt, va="center",
                 ha="left" if k else "center")
    # general notes (bottom left)
    lines = []
    for n in GENERAL_NOTES:
        lines.append(textwrap.wrap(n, 84, subsequent_indent="    "))
    total = sum(len(l) for l in lines)
    cols, acc = [[], []], 0
    for l in lines:                                   # split at a note boundary near half
        cols[0 if acc + len(l) / 2 <= total / 2 else 1].extend(l)
        acc += len(l)
    fig.text(0.5 / SHEET_W, 2.6 / SHEET_H, "GENERAL NOTES (all sheets)", fontsize=FS_NOTE, va="top", ha="left",
             weight="bold")
    for i, col in enumerate(cols):
        fig.text((0.5 + i * 4.75) / SHEET_W, 2.45 / SHEET_H, "\n".join(col), fontsize=6.3, va="top", ha="left",
                 family="DejaVu Sans", linespacing=1.12)
    return fig


def box_text(fig, x, y, text, fs=FS_NOTE, title=None):
    t = (title + "\n" if title else "") + text
    fig.text(x / SHEET_W, y / SHEET_H, t, fontsize=fs, va="top", ha="left", linespacing=1.25,
             bbox=dict(fc="white", ec="black", lw=0.6, pad=4))


# =================================================================== W2 ===
def sheet_top_cap(pp):
    cap = pick(pp, "end_cap_top")
    z_tci = cap.bounding_box().min.Z / IN
    cap0 = shifted(cap, -z_tci)                     # inside face at z = 0, outer face at z = CAP_T
    fig = sheet("W2", "TOP CAP — MACHINING ONLY, NO WELDING — 3\" TC end cap 16AMP-R300 + 2 x #6-32 blind tapped (cutoff)",
                "1 per shower unit", "scale as noted")
    r_flange = tu.TC3_FLANGE_OD / 2
    hx = tu.CO_HOLE_CC / 2
    # ---- plan from outside
    v = View(fig, 0.6, 3.1, 6.2, 7.2, 0, 0.25, 1.0, "PLAN — OUTER FACE UP")
    v.shape(cap0, "top")
    v.centerline((-2.2, 0), (2.2, 0)); v.centerline((0, -2.2), (0, 2.2))
    for sx in (-1, 1):
        v.centerline((sx * hx, -0.15), (sx * hx, 0.15))
    v.hdim(-hx, hx, 0, 0, 0.75, f"{tu.CO_HOLE_CC:.3f} (Senasys 432 bracket), centred ±0.005")
    v.hdim(-r_flange, r_flange, 0, 0, -2.25, f"Ø{tu.TC3_FLANGE_OD:.3f} 3\" TC flange (ref)", above=False)
    v.leader((hx + 0.04, -0.04), (0.75, -1.0),
             f"2 x #6-32 UNC-2B, BLIND, on a diameter, symmetric about centre\n#36 (Ø{tu.TAP6_D:.4f}) drill {tu.TAP6_TIP:.2f} MAX TO THE DRILL POINT\n"
             f"({tu.TAP6_DEPTH:.3f} full dia); thread {tu.TAP6_THREAD:.2f} min full, bottoming tap\n"
             f"DO NOT BREAK THROUGH (>= {tu.CAP_T - tu.TAP6_TIP:.2f} floor under the point)")
    v.note(-2.6, 2.75, "NO WELDING ON THIS PART. The hot outlet is a side port on the spool (JS2-W1).\n"
                       "The cutoff bracket sits at the centre; hole line goes parallel to the wall at assembly.\n"
                       f"Hole spacing is the catalogue {tu.CO_HOLE_CC:.3f}\": check the real bracket first.")
    # ---- section A-A through the axis and both holes
    half, faces = section_faces(cap0)
    v2 = View(fig, 6.8, 5.0, 5.8, 4.6, 0, 0.12, 2.0, "SECTION A-A (through the axis and both tapped holes)")
    v2.shape(half, "front", hidden=False)
    v2.hatch(faces)
    v2.centerline((0, -0.15), (0, 0.5))
    for sx in (-1, 1):
        v2.centerline((sx * hx, -0.1), (sx * hx, 0.4))
    v2.vdim(0, tu.CAP_T, -1.25, -1.25, -1.3, f"{tu.CAP_T:.3f}")
    v2.vdim(tu.CAP_T - tu.TAP6_TIP, tu.CAP_T, hx + tu.TAP6_D / 2, hx + tu.TAP6_D / 2, 0.75, f"{tu.TAP6_TIP:.2f} max to point", left=False)
    v2.vdim(0, tu.CAP_T - tu.TAP6_TIP, -hx - tu.TAP6_D / 2, -hx - tu.TAP6_D / 2, -0.75,
            f"{tu.CAP_T - tu.TAP6_TIP:.2f} min floor\n(wetted side)")
    v2.ax.text(0, -0.08, "INSIDE (wetted) FACE - leave as supplied", fontsize=6.5, ha="center", va="top")
    v2.ax.text(0, tu.CAP_T + 0.06, "OUTER FACE - cutoff seats here (keep flat, no burrs)", fontsize=6.5, ha="center", va="bottom")
    co = pick(pp, "cutoff")
    box_text(fig, 6.95, 4.55,
             f"Cutoff bracket ends at r {tu.CO_BRACKET_L / 2:.3f}; 3\" clamp lip at r {tu.CAP_FACE_R:.2f} (ASSUMED):\n"
             f"{co.distance_to(pick(pp, 'clamp_3in_top')) / IN:.3f}\" clear in the model. No trim needed.\n"
             "Deburr the tapped holes; passivate and rinse the threads (note 5).",
             title="CLEARANCES / FIT (from the model)")
    return fig


# =============================================================== W3 / W4 ===
def _port_detail(fig, wm, clamp, zc, top, box, title, weld):
    """Section through one coupling. Model already turned so the port is at -X (2D right) and the
    relevant ferrule face is at z = 0 (bottom: part above, top: part below)."""
    left, bottom, w, h, cy = box
    sgn = -1 if top else 1                       # direction from the face into the tube
    z0 = -3.6 if top else -0.4
    piece = wm & (Pos(0, 0, z0 * IN) * Box(8 * IN, 8 * IN, 4.0 * IN, align=(Align.CENTER, Align.CENTER, Align.MIN)))
    half, faces = section_faces(piece)
    _, cfaces = section_faces(clamp)
    v = View(fig, left, bottom, w, h, 1.55, cy, 1.0, title)
    v.shape(half, "front", hidden=False)
    v.hatch(faces)
    for f in cfaces:
        pth = face_path(f)
        if pth.vertices[:, 0].mean() > 0:
            v.ax.add_patch(PathPatch(pth, fc="none", ec="dimgray", lw=0.6, ls=(0, (6, 2, 1, 2))))
    r = tu.SPOOL_OD / 2
    v.centerline((0, min(0, sgn * 3.3) - 0.2), (0, max(0, sgn * 3.3) + 0.2))
    v.centerline((r - 0.4, zc), (HC_FACE_R + 0.25, zc))
    x_face = HC_FACE_R
    for sy in (-1, 1):
        y = zc + sy * tu.HC_OD / 2
        v.weld_bead([(r, y), (r, y + sy * 0.10), (r + 0.10, y)])
    ydim = zc + sgn * 1.25
    v.hdim(0, x_face, ydim, zc + sgn * tu.HC_OD / 2, ydim, f"{HC_FACE_R:.3f} axis to coupling face ({tu.HC_LEN:.3f} above OD crest, saddled)",
           above=not top)
    v.vdim(zc - tu.WALL_HOLE_D / 2, zc + tu.WALL_HOLE_D / 2, r - tu.SPOOL_WALL, r - tu.SPOOL_WALL, 1.05,
           f"Ø{tu.WALL_HOLE_D:.2f} +.010/-.000\nradial hole\nthru wall")
    face_name = "TOP" if top else "BOTTOM"
    v.vdim(0, zc, 0.0, 0.0, 0.25, f"{abs(zc):.2f} from {face_name}\nferrule face", left=False)
    v.vdim(zc - tu.HC_OD / 2, zc + tu.HC_OD / 2, x_face, x_face, x_face + 0.2, f"Ø{tu.HC_OD:.2f}\nOD\n(B16.11)", left=False)
    edge = zc - sgn * tu.HC_OD / 2
    v.vdim(0, edge, r + 0.05, r + 0.05, r + 0.65, f"{abs(edge):.2f} coupling edge\nto ferrule face", left=False)
    v.leader((r + 0.04, zc + sgn * (tu.HC_OD / 2 + 0.03)), (1.3, zc + sgn * 0.85),
             f"{weld}  coupling saddle-cut to the 3.000 OD\n"
             f"      (fit-up gap <= {tu.SADDLE_GAP:.3f}, note 2). {tu.HC_FILLET:.2f} fillet\n"
             "      all round from the outside (note 4);\n"
             "      back-purge the tube.", ha="right")
    v.leader((tu.TC3_FLANGE_OD / 2 - 0.05, -sgn * 0.01), (1.2, -sgn * 0.45), f"{face_name} FERRULE SEALING FACE:\nprotect (note 6)", ha="right")
    v.leader((tu.CLAMP3_OD / 2 - 0.02, -sgn * (CLAMP_TOP_ABOVE_FACE - 0.05)), (3.3, -sgn * 0.45),
             f"3\" clamp, phantom\n(ASSUMED Ø{tu.CLAMP3_OD:.2f} x {tu.CLAMP3_W:.2f})", ha="center", color="dimgray")
    v.ax.text(-0.35, sgn * 0.12, "tube axis", fontsize=6.5, ha="right", va="bottom" if top else "top")
    return v


def sheet_spool(pp, L, num):
    from build123d import Rot
    sp = pick(pp, "spool_3in")
    inl = pick(pp, "coupling_cold_inlet")
    sen = pick(pp, "coupling_sensor")
    out = pick(pp, "coupling_hot_outlet")
    clamp_b = pick(pp, "clamp_3in_bottom")
    clamp_t = pick(pp, "clamp_3in_top")
    wm = shifted(fuse(sp, inl, sen, out), -Z_SP0)
    variant = "SHOWER" if L >= 15 else "SINK"
    part_no = f"SP-R300-0{int(L):02d}"
    fig = sheet(num, f"{L:g}\" SPOOL WELDMENT ({variant}) — stock 3\" TC spool {part_no} + 3 x 1/2\" NPT half couplings (WELD-1/2/3)",
                f"1 per {variant.lower()} unit", "scale as noted")
    r = tu.SPOOL_OD / 2
    zi, zs, zo = INLET_FROM_FACE, SENSOR_FROM_FACE, L - OUTLET_BELOW_TOP
    # ---- elevation from the front (+Y): 2D x = -X, so the inlet (-X) is on the right
    s_el = 0.4 if L > 13 else 0.5
    v = View(fig, 0.6, 2.9, 4.0, 7.7, 0.0, L / 2, s_el, "ELEVATION — from the front (+Y)")
    v.shape(wm, "front")
    v.centerline((0, -0.4), (0, L + 0.4))
    # ordinate dimensions from the bottom ferrule face (datum 0)
    xo = -tu.TC3_FLANGE_OD / 2 - 0.25
    for z, name in ((0.0, "0.00  DATUM: BOTTOM\nferrule face"), (zi, f"{zi:.2f}  COLD INLET"), (zs, f"{zs:.2f}  SENSOR"),
                    (zo, f"{zo:.2f}  HOT OUTLET"), (L, f"{L:.2f}  TOP face (ref)")):
        v.ax.plot([-tu.HC_OD / 2 - 0.1 if 0 < z < L else -tu.TC3_FLANGE_OD / 2, xo - 0.4], [z, z], color="black", lw=LW_DIM)
        v.ax.text(xo - 0.5, z, name, fontsize=FS_DIM, ha="right", va="center", weight="bold" if 0 < z < L else "normal",
                  bbox=dict(fc="white", ec="none", pad=0.4))
    v.ax.text(xo - 0.5, (zi + zs) / 2, "ORDINATE heights\nfrom the BOTTOM\nferrule face, ±1/32", fontsize=6.5, ha="right", va="center")
    v.leader((0.3, zs + 0.3), (1.0, zs + 2.5), "SENSOR coupling\n(faces the viewer)")
    v.leader((0.3, zo - 0.3), (1.0, zo - 2.2), "HOT OUTLET coupling\n(faces the viewer)")
    v.leader((HC_FACE_R - 0.2, zi + 0.55), (1.1, zi + 3.0), "COLD INLET\ncoupling")
    v.ax.text(0, -0.15, "BOTTOM (datum)", fontsize=6.5, ha="center", va="top", weight="bold")
    v.ax.text(0, L + 0.15, "TOP", fontsize=6.5, ha="center", va="bottom", weight="bold")
    # ---- plan from the top end (+Z): 2D = (X, Y)
    v2 = View(fig, 4.9, 4.9, 5.6, 5.6, 0.0, 0.0, 1.0, "PLAN — looking down from the TOP end (clocking)")
    v2.shape(wm, "top", hidden=False)
    v2.centerline((-2.7, 0), (2.7, 0)); v2.centerline((0, -2.7), (0, 2.7))
    ax = v2.ax
    a_s, a_i, a_o, a_w = tu.SENSOR_ANG, tu.INLET_ANG, tu.OUTLET_ANG, 270.0
    ax.text(1.95, -0.08, "0°\nENCLOSURE\nside (+X)", fontsize=FS_DIM, ha="left", va="top")
    ax.text(0.1, -2.05, "270°  WALL / MOUNT side (-Y)", fontsize=FS_DIM, ha="left", va="top")
    ax.text(0.65, 2.3, f"{a_s:.0f}°  SENSOR + HOT OUTLET\n(front / room side, +Y)", fontsize=FS_DIM, ha="left", va="center", weight="bold")
    ax.text(-2.0, 0.75, f"{a_i:.0f}°  COLD INLET (-X)", fontsize=FS_DIM, ha="center", va="bottom", weight="bold")
    ax.add_patch(Arc((0, 0), 4.2, 4.2, theta1=a_s, theta2=a_i, lw=LW_DIM))
    ax.text(-1.55, 1.55, f"{a_i - a_s:.0f}°", fontsize=FS_DIM + 1.5, ha="center", va="center", weight="bold",
            bbox=dict(fc="white", ec="none", pad=0.5))
    ax.add_patch(Arc((0, 0), 4.2, 4.2, theta1=a_i, theta2=a_w, lw=LW_DIM))
    ax.text(-1.55, -1.55, f"{a_w - a_i:.0f}°", fontsize=FS_DIM + 1.5, ha="center", va="center",
            bbox=dict(fc="white", ec="none", pad=0.5))
    box_text(fig, 4.95, 4.55,
             "CLOCKING (from the model): angles CCW looking down from the TOP end, 0° = enclosure side, 270° = wall.\n"
             f"Inlet {a_i:.0f}°: {a_w - a_i:.0f}° from the wall side, opposite the enclosure. Sensor {a_s:.0f}° and hot outlet {a_o:.0f}°:\n"
             f"both straight out the front (room side), {abs(a_w - a_s):.0f}° from the wall, IN LINE with each other. Inlet end = BOTTOM.\n"
             "Coupling axes radial (through the tube axis) within 2°, square to it within 2°.\n"
             f"Inlet/sensor = {tu.INLET_H:.2f} / {tu.SENSOR_H:.2f} above the bottom cap's inner face with a {tu.GASKET_T:.2f} gasket (ASSUMED).\n"
             f"Hot outlet = {OUTLET_BELOW_TOP:.2f} below the TOP ferrule face (= {zo:.2f} from the bottom face).", fs=6.8)
    # ---- detail D (top end, outlet) and detail C (bottom end, inlet)
    rot = Rot(0, 0, 180 - tu.OUTLET_ANG)              # turn the outlet to -X so it lands on the right
    wmT = shifted(rot * wm, -L)
    _port_detail(fig, wmT, shifted(rot * clamp_t, -(Z_SP0 + L)), -OUTLET_BELOW_TOP, True,
                 (10.7, 6.85, 6.0, 3.75, -1.45), "DETAIL D — SECTION through the HOT OUTLET (top end)", "WELD-3")
    _port_detail(fig, wm, shifted(clamp_b, -Z_SP0), zi, False,
                 (10.7, 2.75, 6.0, 3.8, 1.25), "DETAIL C — SECTION through the COLD INLET (bottom end)",
                 "WELD-1")
    gap_cb = inl.distance_to(clamp_b) / IN
    gap_ct = out.distance_to(clamp_t) / IN
    wc1, wc2 = pick(pp, "wall_clamp_1"), pick(pp, "wall_clamp_2")
    box_text(fig, 4.95, 3.45,
             f"Inlet coupling to the 3\" bottom clamp {gap_cb:.3f}\"; hot outlet coupling to the 3\" top clamp {gap_ct:.3f}\" (clamps ASSUMED).\n"
             f"Outlet edge {OUTLET_BELOW_TOP - tu.HC_OD / 2:.2f}\" / weld toe ~{OUTLET_BELOW_TOP - tu.HC_OD / 2 - tu.HC_FILLET:.2f}\" below the top face. "
             "The spool's own ferrule-to-tube factory welds\nare in these zones and their position isn't published: find them first (note 2).\n"
             f"Sensor coupling (WELD-2) is identical to the inlet. Wall clamps (assembly): {inl.distance_to(wc1) / IN:.2f}\" above the inlet, "
             f"{out.distance_to(wc2) / IN:.2f}\" below the outlet.", fs=6.8,
             title="CLEARANCES (from the model)")
    return fig


# ====================================================== SINK (12", HORIZONTAL) ===
# The sink model is built in the world frame with the tube axis along X (see tank_unit.py H_*).
# INV turns a sink part back to the tank frame: axis = Z, element-end cap outer face at z = 0,
# installed UP = -X, installed FRONT = +Y.
def _inv(shape):
    from build123d import Rot
    return Rot(0, -90, 0) * shape


def _up_label(ax, x, y, text="UP (installed)", rot=90, ha="center"):
    ax.annotate(text, xy=(x, y + 0.45), xytext=(x, y), fontsize=FS_DIM, ha=ha, va="top", weight="bold",
                arrowprops=dict(arrowstyle="-|>", lw=0.8, color="black", mutation_scale=9))


# ====================================================== SINK (12", HORIZONTAL) ===
# The sink model is built in the world frame with the tube axis along X (see tank_unit.py H_*):
# x = 0 at the element-end cap's outer face, +Y = front (room), Z = up.
def _inv(shape):
    from build123d import Rot
    return Rot(0, -90, 0) * shape


def _up_label(ax, x, y, text="UP (installed)", rot=90, ha="center"):
    ax.annotate(text, xy=(x, y + 0.45), xytext=(x, y), fontsize=FS_DIM, ha=ha, va="top", weight="bold",
                arrowprops=dict(arrowstyle="-|>", lw=0.8, color="black", mutation_scale=9))


def _below_horiz(tank_polar):
    """tank polar angle (0 = installed DOWN, 90 = front, 180 = UP) -> degrees below horizontal."""
    return 90.0 - tank_polar


def _radial_detail(fig, wm_sp, x_c, polar, box, title, weld, label):
    """Cross-section (plane x = x_c) through one radial coupling, viewed from the far end:
    2D = (y: front to the right, z: up)."""
    from build123d import Rot
    left, bottom, w, h, sc = box
    piece = wm_sp & (Pos(x_c * IN, 0, 0) * Box(1.6 * IN, 8 * IN, 8 * IN))
    half, faces = section_faces(Rot(0, 0, 90) * piece, plane_y=x_c)
    v = View(fig, left, bottom, w, h, 0.85, -0.3, sc, title)
    v.shape(half, "front", hidden=False)
    v.hatch(faces)
    r = tu.SPOOL_OD / 2
    dn = math.radians(_below_horiz(polar))
    ux, uz = math.cos(dn), -math.sin(dn)              # coupling axis direction in 2D
    v.centerline((-1.65, 0), (2.9, 0)); v.centerline((0, -1.8), (0, 1.7))
    v.centerline((0, 0), ((HC_FACE_R + 0.3) * ux, (HC_FACE_R + 0.3) * uz))
    if dn > 1e-6:
        v.ax.add_patch(Arc((0, 0), 2.2, 2.2, theta1=-math.degrees(dn), theta2=0, lw=LW_DIM))
        v.ax.text(1.2, -0.25, f"{math.degrees(dn):.0f}° below\nhorizontal", fontsize=6.5, ha="left", va="top")
    fx, fz = HC_FACE_R * ux, HC_FACE_R * uz
    v.leader((fx, fz), (2.0, 1.25 if dn < 0.3 else 0.9), f"coupling face {HC_FACE_R:.3f} from the\ntube axis ({tu.HC_LEN:.3f} above the OD crest, saddled)", fs=6.3)
    v.ax.text(-1.6, -1.65, f"{label}\n{weld}: saddle-cut to the 3.000 OD (fit-up gap <= {tu.SADDLE_GAP:.3f}),\n"
              f"{tu.HC_FILLET:.2f} fillet all round from the outside (note 4).\n"
              f"Ø{tu.WALL_HOLE_D:.2f} +.010 radial hole thru the wall, on the coupling axis.",
              fontsize=6.3, ha="left", va="top")
    v.ax.text(-0.05, 0.08, "tube\naxis", fontsize=6, ha="right", va="bottom")
    return v


def sheet_spool_sink(pp, L=12.0, num="W3"):
    sp, inl, sen = (pick(pp, k) for k in ("spool_3in", "coupling_cold_inlet", "coupling_sensor"))
    x0 = sp.bounding_box().min.X / IN                 # element-end ferrule face
    wm = Pos(-x0 * IN, 0, 0) * fuse(sp, inl, sen)
    pi, ps = tu.INLET_H - tu.GASKET_T, tu.SINK_SENSOR_POS
    fig = sheet(num, f"{L:g}\" SPOOL WELDMENT (SINK, HORIZONTAL) — stock 3\" TC spool SP-R300-0{int(L):02d} + 2 x 1/2\" NPT half couplings (WELD-1/2)",
                "1 per sink unit", "scale as noted")
    # ---- elevation from the front (+Y): 2D x = -X, so the ELEMENT END (datum) is on the right
    v = View(fig, 0.5, 7.25, 9.0, 3.3, -6.0, -0.55, 0.5, "ELEVATION — from the front (room side), as installed")
    v.shape(wm, "front")
    v.centerline((0.5, 0), (-L - 0.5, 0))
    yb = -2.0
    for p, name in ((0.0, "0.00 DATUM: ELEMENT-END\nferrule face"), (pi, f"{pi:.2f}\nCOLD INLET"),
                    (ps, f"{ps:.2f}\nSENSOR"), (L, f"{L:.2f}\nFAR face (ref)")):
        yl = yb - (0.75 if p in (0.0, L) else 0.0)
        v.ax.plot([-p, -p], [-1.6 if 0 < p < L else -tu.TC3_FLANGE_OD / 2, yl], color="black", lw=LW_DIM)
        v.ax.text(-p, yl - 0.08, name, fontsize=FS_DIM, ha="center", va="top", weight="bold" if 0 < p < L else "normal",
                  bbox=dict(fc="white", ec="none", pad=0.3))
    v.ax.text(-L / 2, 2.35, "ORDINATE positions along the axis from the ELEMENT-END ferrule face, ±1/32",
              fontsize=6.8, ha="center", va="bottom")
    v.ax.text(0.15, 1.95, "ELEMENT END →", fontsize=6.8, ha="left", weight="bold")
    v.ax.text(-L - 0.15, 1.95, "← FAR END (hot outlet cap)", fontsize=6.8, ha="right", weight="bold")
    v.note(-L + 0.2, -3.3, "Nothing welded beyond the sensor: the far 6.5\" of tube is plain.", fs=6.5)
    _up_label(v.ax, -L - 1.3, 0.1)
    # ---- end view from the FAR end: 2D = (Y: front right, Z: up)
    v2 = View(fig, 9.8, 6.95, 6.8, 3.6, 1.6, 0.0, 0.75, "END VIEW — looking from the FAR end (clocking)")
    v2.shape(wm, "end", hidden=False)
    v2.centerline((-2.0, 0), (3.2, 0)); v2.centerline((0, -2.1), (0, 2.1))
    ax = v2.ax
    for pol, nm, zl in ((tu.H_SN_ANG, "SENSOR", 0.9), (tu.H_IN_ANG, "COLD INLET", -1.9)):
        dn = math.radians(_below_horiz(pol))
        fx, fz = HC_FACE_R * math.cos(dn), -HC_FACE_R * math.sin(dn)
        ax.plot([0, fx + 0.15 * math.cos(dn)], [0, fz - 0.15 * math.sin(dn)], color="black", lw=0.35, ls=(0, (10, 2, 2, 2)))
        v2.leader((fx, fz), (3.35, zl), f"{nm}: radial, {math.degrees(dn):.0f}° below horizontal,\ntoward the room", fs=6.5)
    ax.text(-1.95, -2.15, "← WALL (-Y)", fontsize=FS_DIM, ha="left", va="bottom", weight="bold")
    ax.text(3.3, 0.08, "FRONT (room) →", fontsize=6.5, ha="left", va="bottom")
    _up_label(ax, -2.3, 1.2)
    box_text(fig, 12.2, 6.45,
             "Both coupling axes RADIAL (through the tube axis)\n"
             "within 2 deg, square to the tube axis within 2 deg.\n"
             f"Sensor: horizontal, pointing at the room.\n"
             f"Cold inlet: {_below_horiz(tu.H_IN_ANG):.0f} deg below horizontal, toward the room\n"
             f"(= {180 - tu.H_IN_ANG:.0f} deg from straight UP).\n"
             "The two are in the same half of the tube, so the\n"
             "spool has an obvious FRONT. Scribe 'UP' on the far\n"
             "flange rim, opposite the inlet.\n"
             "Hand: the element end is on the RIGHT seen from the\n"
             "room. Left-hand install: mirror this sheet.", fs=6.5, title="CLOCKING")
    # ---- two cross-section details
    _radial_detail(fig, wm, ps, tu.H_SN_ANG, (0.5, 3.05, 5.6, 3.6, 0.75), f"DETAIL S — SENSOR at {ps:.2f}", "WELD-2",
                   "SENSOR (horizontal)")
    _radial_detail(fig, wm, pi, tu.H_IN_ANG, (6.2, 3.05, 5.6, 3.6, 0.75), f"DETAIL C — COLD INLET at {pi:.2f}", "WELD-1",
                   "COLD INLET (30 deg below horizontal)")
    cl_e = pick(pp, "clamp_3in_element_end")
    tw_gap = tu.H_ELEM_OFFSET - tu.ELEM_SHEATH_D / 2 - tu.TW_TUBE_OD / 2
    box_text(fig, 12.2, 4.35,
             f"Inlet coupling to the element-end 3\" clamp:\n{inl.distance_to(cl_e) / IN:.2f}\" (clamp ASSUMED). Inlet coupling edge\n"
             f"{pi - tu.HC_OD / 2:.2f}\" from the element face (weld toe ~{pi - tu.HC_OD / 2 - tu.HC_FILLET:.2f}).\n"
             "Find the spool's factory ferrule welds first;\nif one is under a fitting, see note 2.\n"
             f"The fixed 2\" thermowell reaches the tube axis and\npasses {tw_gap:.2f}\" above the element legs (the element\n"
             "sits low in the bought eccentric cap).", fs=6.5,
             title="CLEARANCES (from the model)")
    return fig


# =================================================================== W4 ===
def sheet_sink_element_cap(pp):
    from build123d import Rot
    cap = _inv(pick(pp, "end_cap_element_end"))       # tank frame: outer face z = 0, UP = -X
    fer = _inv(pick(pp, "ferrule_1.5in_element_end"))
    # flip so the inside face is z = 0 and the OUTER face z = CAP_T, UP = +X
    flip = lambda s_: Pos(0, 0, tu.CAP_T * IN) * Rot(0, 180, 0) * s_
    cap0, fer0 = flip(cap), flip(fer)
    h = tu.H_CO_R
    hx = tu.CO_HOLE_CC / 2
    e = tu.H_ELEM_OFFSET
    fig = sheet("W4", "SINK ELEMENT-END CAP — DRILL + TAP ONLY — stock eccentric cap B3155MP-G300-150-OFFSET, 2 x #6-32 above centre",
                "1 per sink unit", "scale as noted")
    r_flange = tu.TC3_FLANGE_OD / 2
    capP = Rot(0, 0, 90) * fuse(cap0, fer0)          # UP -> 2D +Y (viewed from outside)
    v = View(fig, 0.6, 3.1, 6.2, 7.2, 0, 0.15, 1.0, "PLAN — OUTER FACE, as installed (UP at top)")
    v.shape(capP, "top")
    v.centerline((-2.2, 0), (2.2, 0)); v.centerline((0, -2.2), (0, 2.3))
    v.centerline((-1.0, h), (1.0, h))
    for sx in (-1, 1):
        v.centerline((sx * hx, h - 0.15), (sx * hx, h + 0.15))
    v.hdim(-hx, hx, h, h, h + 0.55, f"{tu.CO_HOLE_CC:.3f} (Senasys 432 bracket) ±0.005")
    v.vdim(0, h, -0.05, -hx, -0.2, f"{h:.3f} ±.010\nhole line\nABOVE centre")
    v.hdim(-r_flange, r_flange, 0, 0, -2.25, f"Ø{tu.TC3_FLANGE_OD:.3f} 3\" TC flange (ref)", above=False)
    v.leader((hx + 0.04, h - 0.04), (0.65, 1.75),
             f"2 x #6-32 UNC-2B, BLIND, hole line HORIZONTAL (installed)\n#36 (Ø{tu.TAP6_D:.4f}) drill {tu.TAP6_TIP:.2f} MAX TO THE DRILL POINT\n"
             f"({tu.TAP6_DEPTH:.3f} full dia); thread {tu.TAP6_THREAD:.2f} min full, bottoming tap\n"
             f"DO NOT BREAK THROUGH (>= {tu.CAP_T - tu.TAP6_TIP:.2f} floor under the point)")
    v.leader((0.0, -e - tu.FER15_OD / 2 + 0.05), (0.9, -1.6),
             f"built-in 1.5\" TC port (bought), offset ~{e:.2f} LOW (ASSUMED).\nThe element clamps here. Do not touch.", fs=6.5)
    _up_label(v.ax, -2.05, 1.2)
    v.note(-2.6, 2.95, "NO WELDING ON THIS PART. Datum = the 3\" TC flange OD (cap centre).\n"
                       "Clock the cap with its 1.5\" port straight DOWN; the holes go in the flat face ABOVE it.\n"
                       f"Hole spacing is the catalogue {tu.CO_HOLE_CC:.3f}\": check the real bracket first.\n"
                       f"Cap face thickness {tu.CAP_T:.2f}\" ASSUMED: measure first; keep >= {tu.CAP_T - tu.TAP6_TIP:.2f}\" floor under the drill point.")
    # ---- section B-B: horizontal plane through both holes (parallel to the axis)
    capS = Rot(0, 0, -90) * cap0                      # holes -> y = -h
    half, faces = section_faces(capS, plane_y=-h)
    v2 = View(fig, 6.9, 5.0, 9.6, 4.6, 0, 0.12, 2.0, f"SECTION B-B (through both tapped holes, {h:.2f} above centre)")
    v2.shape(half, "front", hidden=False)
    v2.hatch(faces)
    for sx in (-1, 1):
        v2.centerline((sx * hx, -0.1), (sx * hx, 0.4))
    xe = math.sqrt((tu.TC3_FLANGE_OD / 2) ** 2 - h * h)
    v2.vdim(0, tu.CAP_T, -xe, -xe, -xe - 0.15, f"{tu.CAP_T:.3f} (ASSUMED)")
    v2.vdim(tu.CAP_T - tu.TAP6_TIP, tu.CAP_T, hx + tu.TAP6_D / 2, hx + tu.TAP6_D / 2, xe + 0.15, f"{tu.TAP6_TIP:.2f} max to point", left=False)
    v2.vdim(0, tu.CAP_T - tu.TAP6_TIP, hx + tu.TAP6_D / 2, hx + tu.TAP6_D / 2, xe + 0.15,
            f"{tu.CAP_T - tu.TAP6_TIP:.2f} min floor (wetted side)", left=False)
    v2.ax.text(0, -0.08, "INSIDE (wetted) FACE - leave as supplied", fontsize=6.5, ha="center", va="top")
    v2.ax.text(0, tu.CAP_T + 0.06, "OUTER FACE - cutoff seats here (keep flat, no burrs)", fontsize=6.5, ha="center", va="bottom")
    co = pick(pp, "cutoff")
    box_text(fig, 6.95, 4.55,
             f"Cutoff bracket on the element-end cap, centre {h:.2f} above the axis, long axis horizontal.\n"
             f"Bracket to the 3\" clamp {co.distance_to(pick(pp, 'clamp_3in_element_end')) / IN:.3f}\", to the 1.5\" element clamp "
             f"{co.distance_to(pick(pp, 'clamp_1.5in_element')) / IN:.3f}\" (model).\n"
             f"The disc (top {h + tu.CO_DISC_D / 2:.2f} above the axis) stays wetted: air can only sit above the far outlet bore\n"
             f"(top ~{tu.H_OUT_OFFSET + tu.FER15_ID / 2:.2f}). Deburr; passivate and rinse the threads (note 5).",
             title="CLEARANCES / FIT (from the model)")
    return fig

def main():
    out = HERE
    p18, p12 = parts(18), parts(12)
    figs = [("JS2-W1_spool_18in", sheet_spool(p18, 18.0, "W1")),
            ("JS2-W2_top_cap", sheet_top_cap(p18)),
            ("JS2-W3_spool_12in", sheet_spool_sink(p12, 12.0, "W3")),
            ("JS2-W4_sink_element_end_cap", sheet_sink_element_cap(p12))]
    with PdfPages(os.path.join(out, "jimmy_shower_v2_weld_drawings.pdf")) as pdf:
        for name, fig in figs:
            fig.savefig(os.path.join(out, name + ".svg"))
            if "--png" in sys.argv:
                fig.savefig(os.path.join("/tmp", name + ".png"), dpi=int(os.environ.get("WELD_PNG_DPI", "110")))
            pdf.savefig(fig)
            plt.close(fig)
            print("wrote", name)


if __name__ == "__main__":
    main()
