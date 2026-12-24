"""Jimmy Shower V2 - weld fabrication drawings, generated from the tank model.

    python weld/weld_drawings.py      (run from cad/jimmy-shower-v2/)

Produces, in weld/:
    JS2-W1_bottom_cap.svg    bottom cap + 1.5" TC ferrule
    JS2-W2_top_cap.svg       top cap (shower): MACHINING ONLY, 2 x #6-32 blind tapped at the centre
    JS2-W3_spool_18in.svg    18" spool (shower, VERTICAL) + 3 radial half couplings
    JS2-W4_spool_12in.svg    12" spool (sink, HORIZONTAL) + 3 offset horizontal couplings
    JS2-W5_sink_element_end_cap.svg   sink element-end cap + 1.5" ferrule in an OFFSET bore
    JS2-W6_sink_far_end_cap.svg       sink far-end cap, 2 x #6-32 blind tapped above centre
    jimmy_shower_v2_weld_drawings.pdf   all six sheets (rev C)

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
DATE, REV = "2026-12-24", "C"
LW_VIS, LW_HID, LW_DIM = 0.9, 0.5, 0.45
FS_DIM, FS_NOTE, FS_TITLE = 7.5, 7.0, 9.0

# ------------------------------------------------------------------ model data --
Z_SP0 = tu.CAP_T + tu.GASKET_T                 # spool bottom face above the bottom cap outer face
INLET_FROM_FACE = tu.INLET_H - tu.GASKET_T     # height from the spool's bottom ferrule face
SENSOR_FROM_FACE = tu.SENSOR_H - tu.GASKET_T
HC_FACE_R = tu.SPOOL_OD / 2 + tu.HC_LEN        # coupling outer face from the tube axis (as modelled)
BORE15 = tu.FER15_OD + 0.005                   # bore for the 1.500" ferrule (+.005/-.000)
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
    "GENERAL NOTES (all sheets)",
    "1. MATERIAL: all parts 316/316L stainless (shower couplings cast CF8M = 316; sink couplings forged A182 F316/F316L).",
    "2. PROCESS: GTAW (TIG). Filler ER316L.",
    "3. ARGON BACK-PURGE every wetted weld (the water side must not be exposed to air while hot). No sugaring.",
    "4. Wetted welds: FULL PENETRATION, smooth interior, no crevices, no undercut. NO weld spatter or",
    "   grinding debris inside. Dress the wetted side smooth and flush where noted.",
    "5. PASSIVATE all parts after welding and machining (e.g. citric per ASTM A967). Rinse tapped holes and threads.",
    "6. PROTECT THE TRI-CLAMP FERRULE SEALING FACES (gasket faces and grooves) from heat, arc strike and spatter:",
    "   cover them and heat-sink the ferrule. Both spools: the cold-inlet coupling is centred ~1.7\" from the bottom / element-end",
    "   ferrule face (weld toe ~1.0\" from it); the HOT OUTLET coupling is centred 1.25\" from the TOP / far ferrule face",
    "   (weld toe ~0.57\" from it). Heat-sink and cover BOTH ferrules; check both faces are flat after.",
    "7. LEAK TEST: hydrostatic with water to 70 psi (1.5 x ~45 psi house pressure), assembled on its caps, gaskets",
    "   and clamps with the ports plugged. Hold 10 min with no weeps and no pressure drop.",
    "8. 1/2\" NPT threads: protect during welding; chase after welding if distorted.",
    "9. Inches. Unless noted: linear +/-0.03, angles +/-1 deg. Values marked ASSUMED are the CAD model's assumptions;",
    "   measure the real part before cutting and tell the owner if it differs.",
    "QUANTITIES PER VARIANT (1 each):  shower (18\", VERTICAL): JS2-W1, W2, W3.   sink (12\", HORIZONTAL): JS2-W4, W5, W6.",
    "   Per unit: WELD-1/2 ferrule into the element-end cap (sink: OFFSET bore); WELD-3/4/5 cold inlet, sensor, hot outlet on the spool",
    "   (shower: 3 cast half couplings; sink: 3 cut from 1.88\" forged full couplings). JS2-W2 and W6: MACHINING ONLY, NO welding.",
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
            ("MATERIAL", "316/316L stainless steel; filler ER316L", 8, "normal"),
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
    fig.text(0.5 / SHEET_W, 2.55 / SHEET_H, "\n".join(GENERAL_NOTES), fontsize=FS_NOTE, va="top", ha="left",
             family="DejaVu Sans", linespacing=1.17)
    return fig


def box_text(fig, x, y, text, fs=FS_NOTE, title=None):
    t = (title + "\n" if title else "") + text
    fig.text(x / SHEET_W, y / SHEET_H, t, fontsize=fs, va="top", ha="left", linespacing=1.25,
             bbox=dict(fc="white", ec="black", lw=0.6, pad=4))


# =================================================================== W1 ===
def sheet_bottom_cap(pp):
    cap = pick(pp, "end_cap_bottom")
    fer = pick(pp, "ferrule_1.5in")
    wm = fuse(cap, fer)
    fig = sheet("W1", "BOTTOM CAP WELDMENT — 3\" TC end cap + 1.5\" TC weld ferrule (element port)",
                "1 per shower unit (the sink's offset cap is JS2-W5)", "scale as noted")
    r_flange = tu.TC3_FLANGE_OD / 2
    # ---- plan (inside face, looking down)
    v = View(fig, 0.6, 3.1, 6.0, 7.2, 0, 0.3, 1.0, "PLAN — INSIDE (WETTED) FACE UP")
    v.shape(wm, "top")
    v.centerline((-2.2, 0), (2.2, 0)); v.centerline((0, -2.2), (0, 2.2))
    v.hdim(-r_flange, r_flange, 0, 0, 2.25, f"Ø{tu.TC3_FLANGE_OD:.3f} 3\" TC flange (ref, Glacier 16AMP-R300)")
    v.hdim(-tu.FER15_OD / 2, tu.FER15_OD / 2, 0, 0, 1.0, f"BORE Ø{BORE15:.3f} +.005/-.000")
    v.leader((tu.CAP_FACE_R * math.cos(math.radians(-40)), tu.CAP_FACE_R * math.sin(math.radians(-40))), (0.9, -2.35),
             f"r {tu.CAP_FACE_R:.2f} edge of flat face / 3\" gasket ID (ref)")
    v.note(-2.6, -2.7, "Bore CONCENTRIC to the 3\" TC flange OD within 0.010 TIR.\n"
                       "Bore square to the cap face within 0.5 deg. Bore on a lathe.\n"
                       f"Ferrule tube OD {tu.FER15_OD:.3f} (Glacier 14AMP-R150) -> diametral\n"
                       "clearance 0.000-0.010 for TIG fit-up.")
    # ---- section A-A (XZ through the axis)
    half, faces = section_faces(wm)
    s = 2.0
    v2 = View(fig, 6.9, 3.1, 9.6, 7.2, 0.4, -0.25, s, "SECTION A-A (through the axis)")
    v2.shape(half, "front", hidden=False)
    v2.hatch(faces)
    v2.centerline((0, -1.15), (0, 0.55))
    z_bi, z_f0 = tu.CAP_T, tu.CAP_T - tu.FER15_LEN
    # welds: W1 inside face (flush), W2 outside fillet
    for sx in (-1, 1):
        x = sx * tu.FER15_OD / 2
        v2.weld_bead([(x - 0.035, z_bi), (x + 0.035, z_bi), (x + 0.035, z_bi - 0.05), (x - 0.035, z_bi - 0.05)])
        f = 0.10
        v2.weld_bead([(x, 0), (x + sx * f, 0), (x, -f)])
    v2.leader((-tu.FER15_OD / 2, z_bi - 0.02), (-2.55, 0.75),
              "WELD-1  WETTED: ferrule end to bore edge on the INSIDE face,\n"
              "      full-penetration fusion, FLUSH, dressed smooth, no crevice.\n"
              "      Back-purge the bore side.", ha="left")
    v2.leader((tu.FER15_OD / 2 + 0.07, -0.03), (1.2, -0.75),
              "WELD-2  outside: 3/32-1/8 fillet all round (strength/seal).\n"
              "      Keep it off the 1.5\" ferrule hub; see note 6.", ha="left")
    v2.vdim(0, z_bi, -r_flange, -r_flange, -r_flange - 0.25, f"{tu.CAP_T:.3f} cap (ref)")
    v2.vdim(z_f0, 0, -tu.FER15_FLANGE_OD / 2, -tu.FER15_OD / 2, -1.35,
            f"{-z_f0:.3f}\nferrule flange face\nbelow cap outer face")
    v2.vdim(z_f0, z_bi, tu.FER15_FLANGE_OD / 2, tu.FER15_OD / 2, 1.45, f"{tu.FER15_LEN:.3f} ferrule\n(ref, 28.6 mm)", left=False)
    v2.hdim(-tu.FER15_FLANGE_OD / 2, tu.FER15_FLANGE_OD / 2, z_f0, z_f0, z_f0 - 0.28,
            f"Ø{tu.FER15_FLANGE_OD:.3f} 1.5\" TC flange (ref)", above=False)
    v2.leader((tu.FER15_OD / 2, z_bi + 0.005), (0.95, 0.62), "ferrule end FLUSH with inside face\n(+0.000/-0.010)")
    v2.leader((-tu.FER15_FLANGE_OD / 2 + 0.05, z_f0), (-2.55, -1.05),
              "1.5\" TC SEALING FACE: protect (note 6).\nThe element's flange clamps here.")
    v2.leader((r_flange - 0.15, z_bi), (1.75, 0.38), "3\" TC SEALING FACE (inside face):\nprotect from spatter/arc strike")
    c15 = pick(pp, "clamp_1.5in")
    gap_clamp15 = c15.distance_to(cap) / IN
    box_text(fig, 6.95, 4.15,
             f"1.5\" element clamp (ASSUMED 0.50\" wide) to cap outer face: {gap_clamp15:.2f}\" -> WELD-2 must stay under ~0.12\".\n"
             f"3\" clamp lip on the cap's outer face reaches r {tu.CAP_FACE_R:.2f} (ASSUMED); WELD-2 outer toe at r ~{tu.FER15_OD / 2 + 0.12:.2f} "
             f"-> {tu.CAP_FACE_R - tu.FER15_OD / 2 - 0.12:.2f}\" clear.\n"
             f"Element (~9\" long) enters through the ferrule bore Ø{tu.FER15_ID:.2f}: keep the bore free of weld drop-through.\n"
             f"Element base (blade housing) below its flange: {tu.ELEM_HOUSING_L:.2f}\" ASSUMED - VERIFY ON RECEIPT (sets the L6-30R height;\n"
             "does not change this weldment).",
             title="CLEARANCES (from the model)")
    return fig


# =================================================================== W2 ===
def sheet_top_cap(pp):
    cap = pick(pp, "end_cap_top")
    z_tci = cap.bounding_box().min.Z / IN
    cap0 = shifted(cap, -z_tci)                     # inside face at z = 0, outer face at z = CAP_T
    fig = sheet("W2", "TOP CAP — MACHINING ONLY, NO WELDING — 3\" TC end cap 16AMP-R300 + 2 x #6-32 blind tapped (cutoff)",
                "1 per shower unit (the sink's far cap is JS2-W6)", "scale as noted")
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
             f"2 x #6-32 UNC-2B, BLIND, on a diameter, symmetric about centre\n#36 (Ø{tu.TAP6_D:.4f}) drill x {tu.TAP6_DEPTH:.2f} deep (full dia)\n"
             f"thread {tu.TAP6_THREAD:.2f} min full, bottoming tap\nDO NOT BREAK THROUGH (>= {tu.CAP_T - tu.TAP6_DEPTH:.2f} floor)")
    v.note(-2.6, 2.75, "NO WELDING ON THIS PART. The hot outlet is a side port on the spool (JS2-W3/W4).\n"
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
    v2.vdim(tu.CAP_T - tu.TAP6_DEPTH, tu.CAP_T, hx + tu.TAP6_D / 2, hx + tu.TAP6_D / 2, 0.75, f"{tu.TAP6_DEPTH:.2f} drill", left=False)
    v2.vdim(0, tu.CAP_T - tu.TAP6_DEPTH, -hx - tu.TAP6_D / 2, -hx - tu.TAP6_D / 2, -0.75,
            f"{tu.CAP_T - tu.TAP6_DEPTH:.2f} min floor\n(wetted side)")
    v2.ax.text(0, -0.08, "INSIDE (wetted) FACE - leave as supplied", fontsize=6.5, ha="center", va="top")
    v2.ax.text(0, tu.CAP_T + 0.06, "OUTER FACE - cutoff seats here (keep flat, no burrs)", fontsize=6.5, ha="center", va="bottom")
    co = pick(pp, "cutoff")
    box_text(fig, 6.95, 4.55,
             f"Cutoff bracket ends at r {tu.CO_BRACKET_L / 2:.3f}; 3\" clamp lip at r {tu.CAP_FACE_R:.2f} (ASSUMED):\n"
             f"{co.distance_to(pick(pp, 'clamp_3in_top')) / IN:.3f}\" clear in the model. No trim needed (the rev A fit fix is gone).\n"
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
    v.hdim(0, x_face, ydim, zc + sgn * tu.HC_OD / 2, ydim, f"{HC_FACE_R:.3f} axis to coupling face ({tu.HC_LEN:.3f} above OD crest, ASSUMED)",
           above=not top)
    v.vdim(zc - tu.WALL_HOLE_D / 2, zc + tu.WALL_HOLE_D / 2, r - tu.SPOOL_WALL, r - tu.SPOOL_WALL, 1.05,
           f"Ø{tu.WALL_HOLE_D:.2f} +.010/-.000\nradial hole\nthru wall")
    face_name = "TOP" if top else "BOTTOM"
    v.vdim(0, zc, 0.0, 0.0, 0.25, f"{abs(zc):.2f} from {face_name}\nferrule face", left=False)
    v.vdim(zc - tu.HC_OD / 2, zc + tu.HC_OD / 2, x_face, x_face, x_face + 0.2, f"Ø{tu.HC_OD:.2f}\nOD\n(ASSUMED)", left=False)
    edge = zc - sgn * tu.HC_OD / 2
    v.vdim(0, edge, r + 0.05, r + 0.05, r + 0.65, f"{abs(edge):.2f} coupling edge\nto ferrule face", left=False)
    v.leader((r + 0.04, zc + sgn * (tu.HC_OD / 2 + 0.03)), (1.3, zc + sgn * 0.85),
             f"{weld}  saddle-cut the coupling to the 3.000 OD\n"
             "      (gap <= 1/32), bevel, full-penetration groove\n"
             f"      + {tu.HC_FILLET:.2f} fillet all round. Fuse the root through\n"
             "      to the bore; back-purge the tube.", ha="right")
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
    fig = sheet(num, f"{L:g}\" SPOOL WELDMENT ({variant}) — 3\" TC spool {part_no} + 3 x 1/2\" NPT half couplings",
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
             "Coupling axes radial (through the tube axis) within 1°, square to it within 1°.\n"
             f"Inlet/sensor = {tu.INLET_H:.2f} / {tu.SENSOR_H:.2f} above the bottom cap's inner face with a {tu.GASKET_T:.2f} gasket (ASSUMED).\n"
             f"Hot outlet = {OUTLET_BELOW_TOP:.2f} below the TOP ferrule face (= {zo:.2f} from the bottom face).", fs=6.8)
    # ---- detail D (top end, outlet) and detail C (bottom end, inlet)
    rot = Rot(0, 0, 180 - tu.OUTLET_ANG)              # turn the outlet to -X so it lands on the right
    wmT = shifted(rot * wm, -L)
    _port_detail(fig, wmT, shifted(rot * clamp_t, -(Z_SP0 + L)), -OUTLET_BELOW_TOP, True,
                 (10.7, 6.85, 6.0, 3.75, -1.45), "DETAIL D — SECTION through the HOT OUTLET (top end)", "WELD-5")
    _port_detail(fig, wm, shifted(clamp_b, -Z_SP0), zi, False,
                 (10.7, 2.75, 6.0, 3.8, 1.25), "DETAIL C — SECTION through the COLD INLET (bottom end)",
                 "WELD-3")
    gap_cb = inl.distance_to(clamp_b) / IN
    gap_ct = out.distance_to(clamp_t) / IN
    wc1, wc2 = pick(pp, "wall_clamp_1"), pick(pp, "wall_clamp_2")
    box_text(fig, 4.95, 3.45,
             f"Inlet coupling to the 3\" bottom clamp {gap_cb:.3f}\"; hot outlet coupling to the 3\" top clamp {gap_ct:.3f}\" (clamps ASSUMED).\n"
             f"Outlet edge {OUTLET_BELOW_TOP - tu.HC_OD / 2:.2f}\" / weld toe ~{OUTLET_BELOW_TOP - tu.HC_OD / 2 - tu.HC_FILLET:.2f}\" below the top face. "
             "The spool's own ferrule-to-tube factory welds\nare in these zones and their position isn't published: find them first; don't land a saddle on one.\n"
             f"Sensor coupling (WELD-4) is identical to the inlet. Wall clamps (assembly): {inl.distance_to(wc1) / IN:.2f}\" above the inlet, "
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


# =================================================================== W5 ===
def sheet_sink_element_cap(pp):
    from build123d import Rot
    cap = _inv(pick(pp, "end_cap_element_end"))
    fer = _inv(pick(pp, "ferrule_1.5in_element_end"))
    wm = fuse(cap, fer)                               # tank frame: offset toward +X (= installed DOWN)
    e = tu.H_ELEM_OFFSET
    fig = sheet("W5", "SINK ELEMENT-END CAP WELDMENT (HORIZONTAL unit) — 3\" TC end cap + 1.5\" TC weld ferrule, OFFSET bore",
                "1 per sink unit", "scale as noted")
    r_flange = tu.TC3_FLANGE_OD / 2
    # ---- plan, inside face, installed UP at the top of the sheet
    wmP = Rot(0, 0, -90) * wm                         # tank -X (up) -> 2D +Y; offset -> 2D -Y; front -> 2D +X
    v = View(fig, 0.6, 3.1, 6.0, 7.2, 0, 0.15, 1.0, "PLAN — INSIDE (WETTED) FACE, as installed (UP at top)")
    v.shape(wmP, "top")
    v.centerline((-2.2, 0), (2.2, 0)); v.centerline((0, -2.3), (0, 2.2))
    v.centerline((-1.0, -e), (1.0, -e))
    v.hdim(-r_flange, r_flange, 0, 0, 2.25, f"Ø{tu.TC3_FLANGE_OD:.3f} 3\" TC flange (ref, Glacier 16AMP-R300)")
    v.hdim(-tu.FER15_OD / 2, tu.FER15_OD / 2, -e, -e, -e - 1.05, f"BORE Ø{BORE15:.3f} +.005/-.000", above=False)
    v.vdim(-e, 0, 0.8, 0.2, 2.05, f"{e:.3f} ±.005 OFFSET\n(bore centre below\nthe cap centre)", left=False)
    v.leader((tu.CAP_FACE_R * math.cos(math.radians(30)), tu.CAP_FACE_R * math.sin(math.radians(30))), (0.95, 1.55),
             f"r {tu.CAP_FACE_R:.2f} edge of flat face / 3\" clamp lip (ref)")
    _up_label(v.ax, -2.05, 1.2)
    v.ax.text(2.05, 0.75, "FRONT\n(room) →", fontsize=FS_DIM, ha="left", va="bottom")
    lig = tu.CAP_FACE_R - (e + BORE15 / 2)
    v.note(-2.6, -2.55, "Datum = the 3\" TC flange OD (cap centre). Bore Ø1.505 at 0.550 off centre,\n"
                        "square to the cap face within 0.5 deg (lathe 4-jaw offset or mill boring head).\n"
                        f"Thinnest ligament, bore edge to the flat-face edge: {lig:.3f}\" (bottom side).\n"
                        "SCRIBE a 'DOWN' mark on the flange rim on the offset side: the bore goes LOW.")
    # ---- section A-A through the axis and the offset (offset at 2D LEFT, installed UP at 2D right)
    half, faces = section_faces(wm)
    s = 2.0
    v2 = View(fig, 6.9, 3.1, 9.6, 7.2, 0.0, -0.25, s, "SECTION A-A (vertical, through the cap axis and the bore axis)")
    v2.shape(half, "front", hidden=False)
    v2.hatch(faces)
    xf = -e                                            # 2D x of the ferrule axis
    v2.centerline((0, -1.15), (0, 0.55)); v2.centerline((xf, -1.25), (xf, 0.45))
    z_bi, z_f0 = tu.CAP_T, tu.CAP_T - tu.FER15_LEN
    fl = tu.H_FILLET15
    for sx in (-1, 1):
        x = xf + sx * tu.FER15_OD / 2
        v2.weld_bead([(x - 0.035, z_bi), (x + 0.035, z_bi), (x + 0.035, z_bi - 0.05), (x - 0.035, z_bi - 0.05)])
        v2.weld_bead([(x, 0), (x + sx * fl, 0), (x, -fl)])
    v2.leader((xf + tu.FER15_OD / 2, z_bi - 0.02), (0.75, 0.80),
              "WELD-1  WETTED: ferrule end to bore edge on the INSIDE face,\n"
              "      full-penetration fusion, FLUSH, dressed smooth, no crevice.\n"
              "      Back-purge the bore side.", ha="left")
    v2.leader((xf - tu.FER15_OD / 2 - 0.06, -0.03), (-2.45, -1.2),
              f"WELD-2  outside: 3/32 ({fl:.3f}) fillet MAX all round.\n"
              f"      Low side toe at r {e + tu.FER15_OD / 2 + fl:.3f} from the cap centre:\n"
              f"      {tu.CAP_FACE_R - (e + tu.FER15_OD / 2 + fl):.3f} inside the 3\" clamp lip (r {tu.CAP_FACE_R:.2f}).", ha="left")
    v2.hdim(xf, 0, z_f0, 0.3, z_f0 - 0.30, f"{e:.3f} offset", above=False)
    v2.vdim(0, z_bi, r_flange, r_flange, r_flange + 0.25, f"{tu.CAP_T:.3f} cap (ref)", left=False)
    v2.vdim(z_f0, 0, xf - tu.FER15_FLANGE_OD / 2, xf - tu.FER15_OD / 2, xf - tu.FER15_FLANGE_OD / 2 - 0.25,
            f"{-z_f0:.3f}\nferrule flange face\nbelow cap outer face")
    v2.leader((xf + tu.FER15_OD / 2, z_bi + 0.005), (0.95, 0.40), "ferrule end FLUSH with inside face (+0.000/-0.010)")
    v2.leader((xf + tu.FER15_FLANGE_OD / 2 - 0.05, z_f0), (1.2, -1.05),
              "1.5\" TC SEALING FACE: protect (note 6).\nThe element's flange clamps here.")
    v2.leader((-r_flange + 0.15, z_bi), (-2.45, 0.62), "3\" TC SEALING FACE (inside face):\nprotect from spatter/arc strike")
    v2.ax.text(-r_flange - 0.05, 1.2, "← DOWN (installed)", fontsize=FS_DIM, ha="left", weight="bold")
    v2.ax.text(r_flange + 0.05, 1.2, "UP (installed) →", fontsize=FS_DIM, ha="right", weight="bold")
    c15, cl3 = pick(pp, "clamp_1.5in"), pick(pp, "clamp_3in_element_end")
    box_text(fig, 6.95, 4.15,
             f"Bore offset {e:.3f} (geometric max {(tu.SPOOL_ID - tu.FER15_OD) / 2:.3f} = bore tangent to the 2.870 tube ID). Limited by WELD-2: "
             f"toe r {e + tu.FER15_OD / 2 + fl:.3f}\nvs 3\" clamp lip r {tu.CAP_FACE_R:.2f} (ASSUMED). WELD-1 bead edge r {e + tu.FER15_OD / 2 + 0.035:.3f} "
             f"vs 3\" gasket ID r {tu.SPOOL_ID / 2:.3f}: {tu.SPOOL_ID / 2 - (e + tu.FER15_OD / 2 + 0.035):.3f} clear.\n"
             f"1.5\" element clamp to the 3\" clamp (model): {c15.distance_to(cl3) / IN:.2f}\" (they are axially separate). "
             f"Element legs to the tube ID: {pick(pp, 'element').distance_to(pick(pp, 'spool_3in')) / IN:.2f}\".\n"
             f"Element base below its flange {tu.ELEM_HOUSING_L:.2f}\" ASSUMED - VERIFY ON RECEIPT (does not change this weldment).",
             title="CLEARANCES (from the model)")
    return fig


# =================================================================== W6 ===
def sheet_sink_far_cap(pp):
    from build123d import Rot
    cap = _inv(pick(pp, "end_cap_far_end"))
    z_tci = cap.bounding_box().min.Z / IN
    cap0 = shifted(cap, -z_tci)                       # inside face z = 0, outer face z = CAP_T; UP = -X
    h = tu.H_CO_R
    hx = tu.CO_HOLE_CC / 2
    fig = sheet("W6", "SINK FAR-END CAP — MACHINING ONLY, NO WELDING — 3\" TC end cap 16AMP-R300 + 2 x #6-32 blind tapped, OFF CENTRE",
                "1 per sink unit", "scale as noted")
    r_flange = tu.TC3_FLANGE_OD / 2
    capP = Rot(0, 0, -90) * cap0                      # UP -> 2D +Y, front -> 2D +X (viewed from outside)
    v = View(fig, 0.6, 3.1, 6.2, 7.2, 0, 0.15, 1.0, "PLAN — OUTER FACE, as installed (UP at top)")
    v.shape(capP, "top")
    v.centerline((-2.2, 0), (2.2, 0)); v.centerline((0, -2.2), (0, 2.3))
    v.centerline((-1.0, h), (1.0, h))
    for sx in (-1, 1):
        v.centerline((sx * hx, h - 0.15), (sx * hx, h + 0.15))
    v.hdim(-hx, hx, h, h, h + 0.55, f"{tu.CO_HOLE_CC:.3f} (Senasys 432 bracket) ±0.005")
    v.vdim(0, h, -0.05, -hx, -0.2, f"{h:.3f} ±.010\nhole line\nABOVE centre")
    v.hdim(-r_flange, r_flange, 0, 0, -2.25, f"Ø{tu.TC3_FLANGE_OD:.3f} 3\" TC flange (ref)", above=False)
    v.leader((hx + 0.04, h - 0.04), (0.65, -0.75),
             f"2 x #6-32 UNC-2B, BLIND, hole line HORIZONTAL (installed)\n#36 (Ø{tu.TAP6_D:.4f}) drill x {tu.TAP6_DEPTH:.2f} deep (full dia)\n"
             f"thread {tu.TAP6_THREAD:.2f} min full, bottoming tap\nDO NOT BREAK THROUGH (>= {tu.CAP_T - tu.TAP6_DEPTH:.2f} floor)")
    _up_label(v.ax, -2.05, 1.2)
    v.ax.text(2.05, 0.08, "FRONT\n(room) →", fontsize=FS_DIM, ha="left", va="bottom")
    v.note(-2.6, 2.95, "NO WELDING ON THIS PART. Datum = the 3\" TC flange OD (cap centre).\n"
                       "SCRIBE an 'UP' mark on the flange rim on the hole side: holes go HIGH (hottest water).\n"
                       f"Hole spacing is the catalogue {tu.CO_HOLE_CC:.3f}\": check the real bracket first.")
    # ---- section B-B: horizontal plane through both holes (parallel to the axis)
    capS = Rot(0, 0, 90) * cap0                       # holes -> y = -h, x = -/+hx
    half, faces = section_faces(capS, plane_y=-h)
    v2 = View(fig, 6.9, 5.0, 9.6, 4.6, 0, 0.12, 2.0, f"SECTION B-B (through both tapped holes, {h:.2f} above centre)")
    v2.shape(half, "front", hidden=False)
    v2.hatch(faces)
    for sx in (-1, 1):
        v2.centerline((sx * hx, -0.1), (sx * hx, 0.4))
    xe = math.sqrt((tu.TC3_FLANGE_OD / 2) ** 2 - h * h)      # chord half-width of the section
    v2.vdim(0, tu.CAP_T, -xe, -xe, -xe - 0.15, f"{tu.CAP_T:.3f}")
    v2.vdim(tu.CAP_T - tu.TAP6_DEPTH, tu.CAP_T, hx + tu.TAP6_D / 2, hx + tu.TAP6_D / 2, xe + 0.15, f"{tu.TAP6_DEPTH:.2f} drill", left=False)
    v2.vdim(0, tu.CAP_T - tu.TAP6_DEPTH, hx + tu.TAP6_D / 2, hx + tu.TAP6_D / 2, xe + 0.15,
            f"{tu.CAP_T - tu.TAP6_DEPTH:.2f} min floor (wetted side)", left=False)
    v2.ax.text(0, -0.08, "INSIDE (wetted) FACE - leave as supplied", fontsize=6.5, ha="center", va="top")
    v2.ax.text(0, tu.CAP_T + 0.06, "OUTER FACE - cutoff seats here (keep flat, no burrs)", fontsize=6.5, ha="center", va="bottom")
    co = pick(pp, "cutoff")
    box_text(fig, 6.95, 4.55,
             f"Cutoff bracket on the far cap, centre {h:.2f} above the axis, long axis horizontal. Bracket to the 3\" clamp: "
             f"{co.distance_to(pick(pp, 'clamp_3in_far_end')) / IN:.3f}\" (model).\n"
             f"Geometric max height 0.98; held at {h:.2f} so the disc (top {h + tu.CO_DISC_D / 2:.2f}) stays wetted below the air that collects\n"
             f"above the hot outlet bore (top {tu.H_OUT_E + tu.WALL_HOLE_D / 2:.2f} above the axis). Deburr; passivate and rinse the threads (note 5).",
             title="CLEARANCES / FIT (from the model)")
    return fig


# =================================================================== W4 ===
def _offset_detail(fig, wm_sp, x_c, e, face, box, title, weld, label):
    """Cross-section (plane x = x_c) through one offset coupling, viewed from the far end:
    2D = (y: front to the right, z: up)."""
    from build123d import Rot
    left, bottom, w, h, sc = box
    piece = wm_sp & (Pos(x_c * IN, 0, 0) * Box(1.6 * IN, 8 * IN, 8 * IN))
    half, faces = section_faces(Rot(0, 0, 90) * piece, plane_y=x_c)
    v = View(fig, left, bottom, w, h, 0.85, 0.0, sc, title)
    v.shape(half, "front", hidden=False)
    v.hatch(faces)
    r = tu.SPOOL_OD / 2
    up = e > 0
    v.centerline((-1.65, 0), (face + 0.2, 0)); v.centerline((0, -1.7), (0, 1.7))
    v.centerline((r - 0.6, e), (face + 0.2, e))
    v.vdim(0, e, -0.1, r - 0.3, -0.45, f"{abs(e):.3f}\n{'ABOVE' if up else 'BELOW'}\naxis")
    yd = e + (0.85 if up else -0.85)
    v.hdim(0, face, yd, e + (1 if up else -1) * tu.FC_OD / 2, yd, f"{face:.3f} axis to face", above=up)
    v.vdim(e - tu.FC_OD / 2, e + tu.FC_OD / 2, face, face, face + 0.15, f"Ø{tu.FC_OD:.2f}", left=False)
    g_s, g_l = tu.coupling_generatrix(e, face)
    zt = -1.62 if up else 1.62                      # captions on the side away from the coupling
    v.ax.text(-1.6, zt, f"{label}\nblank 1.88 full coupling; after the saddle\ncut {g_s:.2f} short side / {g_l:.2f} long side\n"
              f"{weld}: groove + {tu.HC_FILLET:.2f} fillet all round",
              fontsize=6.3, ha="left", va="top" if up else "bottom")
    v.leader((r - 0.03, e - (1 if up else -1) * 0.2), (1.25, -1.75 if up else 1.75),
             f"Ø{tu.WALL_HOLE_D:.2f} +.010 thru FRONT wall\nalong the coupling axis", ha="left", fs=6.3)
    v.ax.text(-0.05, -0.08, "tube\naxis", fontsize=6, ha="right", va="top")
    return v


def sheet_spool_sink(pp, L=12.0, num="W4"):
    sp, inl, sen, out = (pick(pp, k) for k in ("spool_3in", "coupling_cold_inlet", "coupling_sensor", "coupling_hot_outlet"))
    x0 = sp.bounding_box().min.X / IN                 # element-end ferrule face
    wm = Pos(-x0 * IN, 0, 0) * fuse(sp, inl, sen, out)
    pi, ps, po = tu.H_IN_POS, tu.H_SN_POS, L - tu.H_OUT_FROM_FAR
    ei, es, eo = tu.H_IN_E, tu.H_SN_E, tu.H_OUT_E
    fi, fs_, fo = tu.H_PORT_FACE, tu.H_SENSOR_FACE, tu.H_PORT_FACE
    fig = sheet(num, f"{L:g}\" SPOOL WELDMENT (SINK, HORIZONTAL) — 3\" TC spool SP-R300-0{int(L):02d} + 3 x 1/2\" NPT OFFSET couplings",
                "1 per sink unit", "scale as noted")
    # ---- elevation from the front (+Y): 2D x = -X, so the ELEMENT END (datum) is on the right
    v = View(fig, 0.5, 7.25, 9.0, 3.3, -6.0, -0.55, 0.5, "ELEVATION — from the front (room side), as installed")
    v.shape(wm, "front")
    v.centerline((0.5, 0), (-L - 0.5, 0))
    yb = -2.0
    for i, (p, name) in enumerate(((0.0, "0.00 DATUM: ELEMENT-END\nferrule face"), (pi, f"{pi:.2f}\nCOLD INLET"),
                                   (ps, f"{ps:.2f}\nSENSOR"), (po, f"{po:.2f}\nHOT OUTLET"), (L, f"{L:.2f}\nFAR face (ref)"))):
        yl = yb - (0.75 if p in (0.0, L) else 0.0)
        v.ax.plot([-p, -p], [-1.6 if 0 < p < L else -tu.TC3_FLANGE_OD / 2, yl], color="black", lw=LW_DIM)
        v.ax.text(-p, yl - 0.08, name, fontsize=FS_DIM, ha="center", va="top", weight="bold" if 0 < p < L else "normal",
                  bbox=dict(fc="white", ec="none", pad=0.3))
    v.ax.text(-L / 2, 2.35, "ORDINATE positions along the axis from the ELEMENT-END ferrule face, ±1/32",
              fontsize=6.8, ha="center", va="bottom")
    v.ax.text(0.15, 1.95, "ELEMENT END →", fontsize=6.8, ha="left", weight="bold")
    v.ax.text(-L - 0.15, 1.95, "← FAR END (cutoff)", fontsize=6.8, ha="right", weight="bold")
    v.vdim(0, eo, -po + 0.6, -po + 0.6, -po + 0.95, f"{eo:.2f}", left=False)
    v.vdim(es, 0, -ps + 0.6, -ps + 0.6, -ps + 0.95, f"{abs(es):.2f}", left=False)
    v.vdim(ei, 0, -pi + 0.6, -pi + 0.6, -pi + 0.95, f"{abs(ei):.2f}", left=False)
    _up_label(v.ax, -L - 1.3, 0.1)
    # ---- end view from the FAR end: 2D = (Y: front right, Z: up)
    v2 = View(fig, 9.8, 6.95, 6.8, 3.6, 1.6, 0.0, 0.75, "END VIEW — looking from the FAR end (clocking)")
    v2.shape(wm, "end", hidden=False)
    v2.centerline((-2.0, 0), (3.2, 0)); v2.centerline((0, -2.1), (0, 2.1))
    ax = v2.ax
    for e_, f_, nm, zl in ((eo, fo, "HOT OUTLET", eo + 0.35), (es, fs_, "SENSOR", es + 0.05), (ei, fi, "COLD INLET", -1.75)):
        ax.plot([1.0, f_ + 0.15], [e_, e_], color="black", lw=0.35, ls=(0, (10, 2, 2, 2)))
        v2.leader((f_ + 0.02, e_), (3.35, zl), f"{nm}: axis {'+' if e_ > 0 else '-'}{abs(e_):.2f} from the\ntube axis, face {f_:.3f} out",
                  fs=6.5)
    ax.text(-1.95, -2.15, "← WALL (-Y)", fontsize=FS_DIM, ha="left", va="bottom", weight="bold")
    ax.text(3.3, 0.08, "FRONT (room) →", fontsize=6.5, ha="left", va="bottom")
    _up_label(ax, -2.3, 1.2)
    ang = {nm: math.degrees(math.acos(e_ / (tu.SPOOL_OD / 2))) for nm, e_ in (("out", eo), ("sn", es), ("in", ei))}
    box_text(fig, 12.2, 6.45,
             "All three coupling axes HORIZONTAL and PERPENDICULAR\n"
             "to the wall (pointing at the room), parallel within 1 deg,\n"
             "square to the tube axis within 1 deg. NOT radial: each axis\n"
             "is offset from the tube centreline by the height shown.\n"
             "Where each axis pierces the OD, measured from UP:\n"
             f"  hot outlet {ang['out']:.1f}, sensor {ang['sn']:.1f}, cold inlet {ang['in']:.1f} deg\n"
             f"  (= {180 - ang['out']:.1f} / {180 - ang['sn']:.1f} / {180 - ang['in']:.1f} deg from the wall side).\n"
             "Hand: the element end is on the RIGHT seen from the room.\n"
             "Left-hand install: mirror this sheet.", fs=6.5, title="CLOCKING")
    # ---- three cross-section details
    _offset_detail(fig, wm, po, eo, fo, (0.5, 3.05, 3.8, 3.4, 0.75), f"DETAIL D — HOT OUTLET at {po:.2f}", "WELD-5",
                   "HOT OUTLET (top edge 1.31, crest 1.50)")
    _offset_detail(fig, wm, ps, es, fs_, (4.4, 3.05, 3.8, 3.4, 0.75), f"DETAIL S — SENSOR at {ps:.2f}", "WELD-4",
                   "SENSOR (axis at element height)")
    _offset_detail(fig, wm, pi, ei, fi, (8.3, 3.05, 3.8, 3.4, 0.75), f"DETAIL C — COLD INLET at {pi:.2f}", "WELD-3",
                   "COLD INLET")
    cl_e, cl_f = pick(pp, "clamp_3in_element_end"), pick(pp, "clamp_3in_far_end")
    tw_gap = tu.H_SENSOR_FACE - tu.NPT12_ENGAGE - tu.TW_PEN - tu.ELEM_SHEATH_D / 2
    box_text(fig, 12.2, 4.35,
             f"Inlet to the element-end 3\" clamp {inl.distance_to(cl_e) / IN:.2f}\"; outlet to\n"
             f"the far 3\" clamp {out.distance_to(cl_f) / IN:.2f}\" (clamps ASSUMED). Coupling edges:\n"
             f"inlet {pi - tu.FC_OD / 2:.2f} from the element face (toe ~{pi - tu.FC_OD / 2 - tu.HC_FILLET:.2f}); outlet\n"
             f"{tu.H_OUT_FROM_FAR - tu.FC_OD / 2:.2f} from the far face (toe ~{tu.H_OUT_FROM_FAR - tu.FC_OD / 2 - tu.HC_FILLET:.2f}). "
             "Find the spool's\nfactory ferrule welds first; don't land a saddle on one.\n"
             f"Sensor face {tu.H_SENSOR_FACE:.2f}: the fixed 2\" thermowell tip then\n"
             f"stops {tw_gap:.2f}\" in front of the element legs.\n"
             "Outlet top side / inlet bottom side: the coupling runs\n"
             "nearly tangent there - shallow groove, fill it fully.", fs=6.5,
             title="CLEARANCES (from the model)")
    return fig


def main():
    out = HERE
    p18, p12 = parts(18), parts(12)
    figs = [("JS2-W1_bottom_cap", sheet_bottom_cap(p18)),
            ("JS2-W2_top_cap", sheet_top_cap(p18)),
            ("JS2-W3_spool_18in", sheet_spool(p18, 18.0, "W3")),
            ("JS2-W4_spool_12in", sheet_spool_sink(p12, 12.0, "W4")),
            ("JS2-W5_sink_element_end_cap", sheet_sink_element_cap(p12)),
            ("JS2-W6_sink_far_end_cap", sheet_sink_far_cap(p12))]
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
