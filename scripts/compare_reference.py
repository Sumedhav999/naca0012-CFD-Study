"""Compare results/polar_50c.csv with the tripped wind-tunnel data in case/.

Lift: Gregory & O'Reilly (tripped, Re 3e6), case/CL_Gregory_expdata.dat
  - lift-curve slope from a least-squares line over 0-6 deg, for CFD and experiment
  - CL at each angle against Gregory interpolated at the same angle
Drag: Ladson, NASA TM 4074 (80 grit, Re 6e6), case/CLCD_Ladson_expdata.dat
  - Ladson CD interpolated at the CFD's CL (pre-stall points), scaled by 1.10
    (McCroskey: tripped CD0 at Re 3e6 is about 10% above Re 6e6)
  - CD = CD0 + k*CL^2, with CD0 the 0 deg value and k = (CD(12) - CD0) / CL(12)^2
Moment: aerodynamic centre from a least-squares fit of Cm(c/4) against CL, x_ac = 0.25 - dCm/dCL

Run from the repo root:  python scripts/compare_reference.py
"""
import pathlib
import sys

import numpy as np
import pandas as pd

repo = pathlib.Path(__file__).resolve().parent.parent
polar_file = repo / "results" / (sys.argv[1] if len(sys.argv) > 1 else "polar_50c.csv")


def read_zones(path):
    zones, current = {}, None
    for line in open(path):
        s = line.strip()
        if not s or s.startswith("#") or s.startswith("variables"):
            continue
        if s.startswith("zone"):
            current = s.split('"')[1]
            zones[current] = []
            continue
        zones[current].append([float(x) for x in s.split()])
    return {k: np.array(v) for k, v in zones.items()}


p = pd.read_csv(polar_file)
a, cl, cd, cm = p.alpha_deg.values, p.CL.values, p.CD.values, p.Cm_c4.values
greg = read_zones(repo / "case" / "CL_Gregory_expdata.dat")["Gregory digitized data"]
lad = read_zones(repo / "case" / "CLCD_Ladson_expdata.dat")["80 grit"]
lad = lad[lad[:, 0] < 17.5]          # pre-stall branch only
lad = lad[np.argsort(lad[:, 1])]     # sorted by CL for interpolation

print(f"Polar: {polar_file.relative_to(repo)}\n")

# Lift
m, gm = a <= 6, greg[:, 0] <= 6
s, b = np.polyfit(a[m], cl[m], 1)
gs, gb = np.polyfit(greg[gm, 0], greg[gm, 1], 1)
print("Lift-curve slope (0-6 deg fit)")
print(f"  CFD        {s:.5f} /deg   zero-lift angle {-b / s:+.4f} deg")
print(f"  Gregory    {gs:.5f} /deg   zero-lift angle {-gb / gs:+.4f} deg")
print(f"  Difference {100 * (s - gs) / gs:+.2f}%")
cl0 = cl.copy()
cl0[a == 0] = 0.0
s0 = np.polyfit(a[m], cl0[m], 1)[0]
print(f"  With CL(0 deg) set to 0: {s0:.5f} /deg ({100 * (s0 - gs) / gs:+.2f}%)\n")

g_at = np.interp(a, greg[:, 0], greg[:, 1])
lad_cd = 1.10 * np.interp(cl, lad[:, 1], lad[:, 2])
table = pd.DataFrame({
    "alpha": a, "CL": cl, "CL_Gregory": g_at,
    "CL_diff_%": np.where(a == 0, np.nan, 100 * (cl - g_at) / g_at),
    "CD": cd, "CD_Ladson_x1.10": lad_cd, "CD_diff_%": 100 * (cd - lad_cd) / lad_cd,
})
print(table.to_string(index=False, float_format=lambda x: f"{x:.5f}"), "\n")

# Drag polar terms
i0, i12 = a == 0, a == 12
cd0, cd0e = cd[i0][0], lad_cd[i0][0]
k = (cd[i12][0] - cd0) / cl[i12][0] ** 2
ke = (lad_cd[i12][0] - cd0e) / cl[i12][0] ** 2
print("Drag polar, CD = CD0 + k*CL^2")
print(f"  CD0  CFD {cd0:.5f}  Ladson x1.10 {cd0e:.5f}  ratio {cd0 / cd0e:.3f}")
print(f"  k    CFD {k:.5f}  Ladson x1.10 {ke:.5f}  ratio {k / ke:.2f}\n")

# Aerodynamic centre
dcm, cm0 = np.polyfit(cl, cm, 1)
print(f"Aerodynamic centre: dCm/dCL = {dcm:.5f}, x_ac = {0.25 - dcm:.4f} c, Cm at zero lift = {cm0:+.5f}")
ld = np.where(a == 0, np.nan, cl / cd)
print(f"Maximum L/D: {np.nanmax(ld):.2f} at {a[np.nanargmax(ld)]:.0f} deg")
