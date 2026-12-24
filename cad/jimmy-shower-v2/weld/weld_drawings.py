"""Jimmy Shower V2 - weld fabrication drawings, generated from the tank model.

    python weld/weld_drawings.py      (run from cad/jimmy-shower-v2/)

Produces, in weld/:
    JS2-W1_bottom_cap.svg    bottom cap + 1.5" TC ferrule
    JS2-W2_top_cap.svg       top cap + centre 1/2" half coupling + 2 x #6-32 blind tapped
    JS2-W3_spool_18in.svg    18" spool (shower) + inlet / sensor half couplings
    JS2-W4_spool_12in.svg    12" spool (sink)   + inlet / sensor half couplings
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
DATE, REV = "2026-12-24", "A"
LW_VIS, LW_HID, LW_DIM = 0.9, 0.5, 0.45
FS_DIM, FS_NOTE, FS_TITLE = 7.5, 7.0, 9.0

# ------------------------------------------------------------------ model data --
Z_SP0 = tu.CAP_T + tu.GASKET_T                 # spool bottom face above the bottom cap outer face
INLET_FROM_FACE = tu.INLET_H - tu.GASKET_T     # height from the spool's bottom ferrule face
SENSOR_FROM_FACE = tu.SENSOR_H - tu.GASKET_T
HC_FACE_R = tu.SPOOL_OD / 2 + tu.HC_LEN        # coupling outer face from the tube axis (as modelled)
BORE15 = tu.FER15_OD + 0.005                   # bore for the 1.500" ferrule (+.005/-.000)
CLAMP_TOP_ABOVE_FACE = tu.CLAMP3_W / 2 - tu.GASKET_T / 2   # 3" clamp edge above the spool face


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
    "1. MATERIAL: all parts 316/316L stainless (couplings cast CF8M = 316). No other alloy touches a weld.",
    "2. PROCESS: GTAW (TIG). Filler ER316L.",
    "3. ARGON BACK-PURGE every wetted weld (the water side must not be exposed to air while hot). No sugaring.",
    "4. Wetted welds: FULL PENETRATION, smooth interior, no crevices, no undercut. NO weld spatter or",
    "   grinding debris inside. Dress the wetted side smooth and flush where noted.",
    "5. PASSIVATE all parts after welding and machining (e.g. citric per ASTM A967). Rinse tapped holes and threads.",
    "6. PROTECT THE TRI-CLAMP FERRULE SEALING FACES (gasket faces and grooves) from heat, arc strike and spatter:",
    "   cover them and heat-sink the ferrule. The spool's cold-inlet coupling is centred only ~1.75\" from the bottom",
    "   ferrule (coupling edge ~1.1\", weld toe ~1.0\" from the sealing face). Check the face is still flat after welding.",
    "7. LEAK TEST: hydrostatic with water to 70 psi (1.5 x ~45 psi house pressure), assembled on its caps, gaskets",
    "   and clamps with the ports plugged. Hold 10 min with no weeps and no pressure drop.",
    "8. 1/2\" NPT threads: protect during welding; chase after welding if distorted.",
    "9. Inches. Unless noted: linear +/-0.03, angles +/-1 deg. Values marked ASSUMED are the CAD model's assumptions;",
    "   measure the real part before cutting and tell the owner if it differs.",
    "QUANTITIES PER VARIANT:  shower unit (18\"): sheets JS2-W1, W2, W3 (1 each).   sink unit (12\"): JS2-W1, W2, W4 (1 each).",
    "   Per unit: WELD-1/2 (ferrule), WELD-3 (top coupling), WELD-4/5 (spool couplings) = 3 half couplings; 2 tapped holes.",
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
             family="DejaVu Sans", linespacing=1.25)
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
                "1 per unit (shower and sink)", "scale as noted")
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
             f"Element (~9\" long) enters through the ferrule bore Ø{tu.FER15_ID:.2f}: keep the bore free of weld drop-through.",
             title="CLEARANCES (from the model)")
    return fig


# =================================================================== W2 ===
def sheet_top_cap(pp):
    cap = pick(pp, "end_cap_top")
    cpl = pick(pp, "coupling_top_outlet")
    z_tci = cap.bounding_box().min.Z / IN
    wm = shifted(fuse(cap, cpl), -z_tci)            # inside face at z = 0, outer face at z = CAP_T
    cap0 = shifted(cap, -z_tci)
    fig = sheet("W2", "TOP CAP WELDMENT — 3\" TC end cap + centre 1/2\" NPT half coupling + 2 x #6-32 blind tapped",
                "1 per unit (shower and sink)", "scale as noted")
    r_flange = tu.TC3_FLANGE_OD / 2
    hx = tu.CO_HOLE_CC / 2
    hy = tu.CO_R
    # ---- plan from outside
    v = View(fig, 0.6, 3.1, 6.2, 7.2, 0, 0.25, 1.0, "PLAN — OUTER FACE UP")
    v.shape(wm, "top")
    v.centerline((-2.2, 0), (2.2, 0)); v.centerline((0, -2.2), (0, 2.2))
    for sx in (-1, 1):
        v.centerline((sx * hx - 0.15, hy), (sx * hx + 0.15, hy)); v.centerline((sx * hx, hy - 0.15), (sx * hx, hy + 0.15))
    v.hdim(-hx, hx, hy, hy, 2.15, f"{tu.CO_HOLE_CC:.3f} (Senasys 432 bracket)")
    v.vdim(0, hy, -0.2, hx, -2.2, f"{hy:.3f}")
    v.hdim(-r_flange, r_flange, 0, 0, -2.25, f"Ø{tu.TC3_FLANGE_OD:.3f} 3\" TC flange (ref)", above=False)
    v.leader((hx + 0.04, hy + 0.04), (0.9, 1.75),
             f"2 x #6-32 UNC-2B, BLIND\n#36 (Ø{tu.TAP6_D:.4f}) drill x {tu.TAP6_DEPTH:.2f} deep (full dia)\n"
             f"thread {tu.TAP6_THREAD:.2f} min full, bottoming tap\nDO NOT BREAK THROUGH (>= {tu.CAP_T - tu.TAP6_DEPTH:.2f} floor)")
    v.leader((tu.HC_OD / 2 * 0.707, -tu.HC_OD / 2 * 0.707), (0.95, -1.25),
             f"1/2\" NPT half coupling, centred within 0.015\nOD {tu.HC_OD:.2f} (ASSUMED, 34-P OD not published)")
    v.note(-2.6, -2.7, "Holes sit on a chord parallel to X, offset toward the\n"
                       "front (+Y). The cap is round: clock it at assembly so the\n"
                       "cutoff faces the service side. Drill/tap AFTER welding.\n"
                       f"Hole spacing is the catalogue {tu.CO_HOLE_CC:.3f}\": check the real bracket first.")
    # ---- section A-A through the coupling
    half, faces = section_faces(wm)
    v2 = View(fig, 6.8, 6.0, 5.8, 4.3, 0, 0.55, 2.0, "SECTION A-A (through the axis)")
    v2.shape(half, "front", hidden=False)
    v2.hatch(faces)
    v2.centerline((0, -0.15), (0, 1.25))
    zc = tu.CAP_T
    for sx in (-1, 1):
        x = sx * tu.HC_OD / 2
        v2.weld_bead([(x, zc), (x + sx * tu.HC_FILLET, zc), (x, zc + tu.HC_FILLET)])
    v2.vdim(0, zc, -1.25, -1.25, -1.3, f"{tu.CAP_T:.3f}")
    v2.vdim(zc, zc + tu.HC_LEN, tu.HC_OD / 2, tu.HC_OD / 2, 0.95, f"{tu.HC_LEN:.3f}\n(ASSUMED)", left=False)
    v2.hdim(-tu.HC_OD / 2, tu.HC_OD / 2, zc + tu.HC_LEN, zc + tu.HC_LEN, zc + tu.HC_LEN + 0.15, f"Ø{tu.HC_OD:.2f} (ASSUMED)")
    v2.hdim(-tu.WALL_HOLE_D / 2, tu.WALL_HOLE_D / 2, 0, 0, -0.22, f"Ø{tu.WALL_HOLE_D:.2f} +.010/-.000 THRU (= 1/2\" pipe ID)", above=False)
    v2.leader((tu.HC_OD / 2 + 0.05, zc + 0.04), (0.75, -0.45),
              f"WELD-3  set-on coupling: bevel the coupling end, full-penetration\n"
              f"      groove + {tu.HC_FILLET:.2f} fillet all round. Fuse the root\n"
              f"      through to the coupling bore (no crevice on the cap face\n"
              f"      inside the bore). Back-purge from the inside face.")
    # ---- section B-B through the tapped holes (cap only)
    halfb, facesb = section_faces(cap0, plane_y=hy)
    v3 = View(fig, 6.8, 3.0, 5.8, 2.6, 0, 0.12, 2.0, f"SECTION B-B (through the tapped holes, {hy:.3f} off centre)")
    v3.shape(halfb, "front", hidden=False)
    v3.hatch(facesb)
    for sx in (-1, 1):
        v3.centerline((sx * hx, -0.1), (sx * hx, 0.4))
    v3.vdim(tu.CAP_T - tu.TAP6_DEPTH, tu.CAP_T, hx + tu.TAP6_D / 2, hx + tu.TAP6_D / 2, 0.75, f"{tu.TAP6_DEPTH:.2f} drill", left=False)
    v3.vdim(0, tu.CAP_T - tu.TAP6_DEPTH, -hx - tu.TAP6_D / 2, -hx - tu.TAP6_D / 2, -0.75,
            f"{tu.CAP_T - tu.TAP6_DEPTH:.2f} min floor\n(wetted side)")
    v3.note(-1.4, -0.12, "Section shows the drill depth; the #6-32 thread is 0.15 min full depth.", fs=6.5)
    co = pick(pp, "cutoff")
    box_text(fig, 12.9, 10.3,
             f"Outlet coupling + {tu.HC_FILLET:.2f} fillet -> keep-out r {tu.HC_OD / 2 + tu.HC_FILLET:.2f}.\n"
             f"Cutoff bracket inner edge at r {tu.CO_R - tu.CO_BRACKET_W / 2:.2f}: "
             f"{co.distance_to(cpl) / IN:.3f}\" to the coupling (model).\n"
             f"3\" clamp lip at r {tu.CAP_FACE_R:.2f} (ASSUMED): bracket filed\n"
             f"to r {tu.CO_TRIM_R:.2f} -> {co.distance_to(pick(pp, 'clamp_3in_top')) / IN:.3f}\" clear (model).\n"
             "=> WELD-3 fillet must not exceed 0.12\" leg, and the\n"
             "coupling OD must be <= 1.10\". MEASURE the coupling\n"
             "before welding; if it is bigger, stop and tell the owner.\n"
             f"Thread makeup of the 1/2\" nipple: {tu.NPT12_ENGAGE:.2f} (ASSUMED).",
             title="CLEARANCES / FIT (from the model)")
    return fig


# =============================================================== W3 / W4 ===
def sheet_spool(pp, L, num):
    sp = pick(pp, "spool_3in")
    inl = pick(pp, "coupling_cold_inlet")
    sen = pick(pp, "coupling_sensor")
    clamp_b = pick(pp, "clamp_3in_bottom")
    wm = shifted(fuse(sp, inl, sen), -Z_SP0)
    clampb0 = shifted(clamp_b, -Z_SP0)
    variant = "SHOWER" if L >= 15 else "SINK"
    part_no = f"SP-R300-0{int(L):02d}"
    fig = sheet(num, f"{L:g}\" SPOOL WELDMENT ({variant}) — 3\" TC spool {part_no} + 2 x 1/2\" NPT half couplings",
                f"1 per {variant.lower()} unit", "scale as noted")
    r = tu.SPOOL_OD / 2
    zi, zs = INLET_FROM_FACE, SENSOR_FROM_FACE
    # ---- elevation from the front (+Y): 2D x = -X, so the inlet (-X) is on the right
    s_el = 0.4 if L > 13 else 0.5
    v = View(fig, 0.6, 2.9, 4.0, 7.7, 0.0, L / 2, s_el, "ELEVATION — from the front (+Y)")
    v.shape(wm, "front")
    v.centerline((0, -0.4), (0, L + 0.4))
    v.centerline((-0.7, zs), (0.7, zs)); v.centerline((r - 0.2, zi), (HC_FACE_R + 0.3, zi))
    v.vdim(0, L, -tu.TC3_FLANGE_OD / 2, -tu.TC3_FLANGE_OD / 2, -3.4, f"{L:.2f}\nface to\nface (ref)")
    v.vdim(0, zs, -tu.TC3_FLANGE_OD / 2, -0.55, -2.2, f"{zs:.2f}\nSENSOR\n±1/32")
    v.vdim(0, zi, tu.TC3_FLANGE_OD / 2, HC_FACE_R, HC_FACE_R + 0.45, f"{zi:.2f}\nINLET\n±1/32", left=False)
    v.leader((0.3, zs + 0.3), (1.0, zs + 2.5), "SENSOR coupling\n(faces the viewer)")
    v.leader((HC_FACE_R - 0.2, zi + 0.55), (1.1, zi + 4.0), "COLD INLET\ncoupling")
    v.ax.text(0, -0.15, "BOTTOM (datum)", fontsize=6.5, ha="center", va="top", weight="bold")
    v.ax.text(0, L + 0.15, "TOP", fontsize=6.5, ha="center", va="bottom", weight="bold")
    # ---- plan from the top end (+Z): 2D = (X, Y)
    v2 = View(fig, 4.9, 4.9, 5.6, 5.6, 0.0, 0.0, 1.0, "PLAN — looking down from the TOP end (clocking)")
    v2.shape(wm, "top", hidden=False)
    v2.centerline((-2.7, 0), (2.7, 0)); v2.centerline((0, -2.7), (0, 2.7))
    ax = v2.ax
    a_s, a_i, a_w = tu.SENSOR_ANG, tu.INLET_ANG, 270.0
    ax.text(1.95, -0.08, "0°\nENCLOSURE\nside (+X)", fontsize=FS_DIM, ha="left", va="top")
    ax.text(0.1, -2.05, "270°  WALL / MOUNT side (-Y)", fontsize=FS_DIM, ha="left", va="top")
    ax.text(0.65, 2.3, f"{a_s:.0f}°  SENSOR\n(front, +Y)", fontsize=FS_DIM, ha="left", va="center", weight="bold")
    ax.text(-2.0, 0.75, f"{a_i:.0f}°  COLD INLET (-X)", fontsize=FS_DIM, ha="center", va="bottom", weight="bold")
    ax.add_patch(Arc((0, 0), 4.2, 4.2, theta1=a_s, theta2=a_i, lw=LW_DIM))
    ax.text(-1.55, 1.55, f"{a_i - a_s:.0f}°", fontsize=FS_DIM + 1.5, ha="center", va="center", weight="bold",
            bbox=dict(fc="white", ec="none", pad=0.5))
    ax.add_patch(Arc((0, 0), 4.2, 4.2, theta1=a_i, theta2=a_w, lw=LW_DIM))
    ax.text(-1.55, -1.55, f"{a_w - a_i:.0f}°", fontsize=FS_DIM + 1.5, ha="center", va="center",
            bbox=dict(fc="white", ec="none", pad=0.5))
    box_text(fig, 4.95, 4.55,
             "CLOCKING (from the model): angles CCW looking down from the TOP end, 0° = enclosure side.\n"
             f"Inlet {a_i:.0f}°: {a_w - a_i:.0f}° from the wall side, opposite the enclosure. Sensor {a_s:.0f}°: straight out\n"
             f"the front, {abs(a_w - a_s):.0f}° from the wall. Sensor-to-inlet {a_i - a_s:.0f}°. The inlet end is the BOTTOM.\n"
             "Coupling axes radial (through the tube axis) within 1°, square to it within 1°.\n"
             f"Heights from the BOTTOM ferrule face = {tu.INLET_H:.2f} / {tu.SENSOR_H:.2f} above the bottom cap's\n"
             f"inner face with a {tu.GASKET_T:.2f} compressed gasket (ASSUMED).", fs=6.8)
    # ---- detail C: section of the lower end through the inlet (XZ plane)
    lower = wm & (Pos(0, 0, -0.2 * IN) * Box(8 * IN, 8 * IN, 3.6 * IN, align=(Align.CENTER, Align.CENTER, Align.MIN)))
    half, faces = section_faces(lower)
    _, cfaces = section_faces(clampb0)
    s_d = 1.5
    v3 = View(fig, 10.7, 3.0, 6.0, 7.4, 1.55, 1.45, s_d, "DETAIL C — SECTION through the inlet (XZ plane)")
    v3.shape(half, "front", hidden=False)
    v3.hatch(faces)
    for f in cfaces:
        pth = face_path(f)
        if pth.vertices[:, 0].mean() > 0:
            v3.ax.add_patch(PathPatch(pth, fc="none", ec="dimgray", lw=0.6, ls=(0, (6, 2, 1, 2))))
    v3.centerline((0, -0.3), (0, 3.6))
    v3.centerline((r - 0.4, zi), (HC_FACE_R + 0.25, zi))
    x_face = HC_FACE_R
    for sy in (-1, 1):
        y = zi + sy * tu.HC_OD / 2
        v3.weld_bead([(r, y), (r, y + sy * 0.10), (r + 0.10, y)])
    v3.hdim(0, x_face, 3.2, zi + tu.HC_OD / 2, 3.35, f"{HC_FACE_R:.3f} axis to coupling face\n({tu.HC_LEN:.3f} above the OD crest, ASSUMED)")
    v3.vdim(zi - tu.WALL_HOLE_D / 2, zi + tu.WALL_HOLE_D / 2, r - tu.SPOOL_WALL, r - tu.SPOOL_WALL, 1.05,
            f"Ø{tu.WALL_HOLE_D:.2f} +.010/-.000\nradial hole\nthru wall")
    v3.vdim(0, zi, 0.0, 0.0, 0.25, f"{zi:.2f}", left=False)
    v3.vdim(zi - tu.HC_OD / 2, zi + tu.HC_OD / 2, x_face, x_face, x_face + 0.2, f"Ø{tu.HC_OD:.2f}\nOD\n(ASSUMED)", left=False)
    v3.vdim(0, zi - tu.HC_OD / 2, r + 0.05, r + 0.05, r + 0.65, f"{zi - tu.HC_OD / 2:.2f} coupling edge\nto ferrule face", left=False)
    v3.leader((r + 0.04, zi + tu.HC_OD / 2 + 0.03), (1.3, 2.75),
              "WELD-4  saddle-cut the coupling to the 3.000 OD\n"
              "      (gap <= 1/32), bevel, full-penetration groove\n"
              "      + 0.12 fillet all round. Fuse the root through\n"
              "      to the bore; back-purge the tube.\n"
              "      Sensor coupling identical (WELD-5).", ha="right")
    v3.leader((tu.TC3_FLANGE_OD / 2 - 0.05, -0.01), (1.2, -0.55), "BOTTOM FERRULE SEALING FACE:\nprotect (note 6)", ha="right")
    v3.leader((tu.CLAMP3_OD / 2 - 0.02, CLAMP_TOP_ABOVE_FACE - 0.05), (3.1, -0.55),
              f"3\" clamp, phantom\n(ASSUMED Ø{tu.CLAMP3_OD:.2f} x {tu.CLAMP3_W:.2f})", ha="center", color="dimgray")
    v3.ax.text(-0.35, -0.12, "tube axis", fontsize=6.5, ha="right", va="top")
    gap_clamp = inl.distance_to(clamp_b) / IN
    wc1 = pick(pp, "wall_clamp_1")
    box_text(fig, 4.95, 3.5,
             f"Inlet coupling to the 3\" bottom clamp: {gap_clamp:.3f}\" (clamp ASSUMED). Coupling edge to the\n"
             f"bottom ferrule face {zi - tu.HC_OD / 2:.2f}\", weld toe ~{zi - tu.HC_OD / 2 - 0.12:.2f}\". The spool's own ferrule-to-tube\n"
             "factory weld is in this zone and its position isn't published: find it first; don't land the\n"
             f"saddle on it. Inlet coupling to the lower wall clamp {inl.distance_to(wc1) / IN:.2f}\" (assembly). "
             f"Sensor coupling\ntop edge to the top ferrule face {L - zs - tu.HC_OD / 2:.2f}\".", fs=6.8,
             title="CLEARANCES (from the model)")
    return fig


def main():
    out = HERE
    p18, p12 = parts(18), parts(12)
    figs = [("JS2-W1_bottom_cap", sheet_bottom_cap(p18)),
            ("JS2-W2_top_cap", sheet_top_cap(p18)),
            ("JS2-W3_spool_18in", sheet_spool(p18, 18.0, "W3")),
            ("JS2-W4_spool_12in", sheet_spool(p12, 12.0, "W4"))]
    with PdfPages(os.path.join(out, "jimmy_shower_v2_weld_drawings.pdf")) as pdf:
        for name, fig in figs:
            fig.savefig(os.path.join(out, name + ".svg"))
            if "--png" in sys.argv:
                fig.savefig(os.path.join("/tmp", name + ".png"), dpi=110)
            pdf.savefig(fig)
            plt.close(fig)
            print("wrote", name)


if __name__ == "__main__":
    main()
