# NACA 0012 CFD Validation in OpenFOAM

> **Correction (16 Dec 2026):** earlier versions of this repo stated Re = 3×10⁶, but the runs used ν = 1.5×10⁻⁵ m²/s, so they were at Re = 2×10⁶. All seven angles have been rerun at Re = 3×10⁶ (ν = 1×10⁻⁵ m²/s) on the same mesh, and the results below are from the **rerun**. The Re = 2×10⁶ runs are kept in `case/results_Re2e6/` and `results/polar_50c_Re2e6.csv`.

Steady RANS simulation of a NACA 0012 aerofoil at Re = 3×10⁶ in OpenFOAM 11,
built from CAD through post-processing and correlated against tripped wind-tunnel
data at the same Reynolds number.

![CL vs alpha](docs/figures/cl_alpha.png)

## Key Results

| Metric | CFD | Reference | Error |
|---|---|---|---|
| Lift-curve slope (0-6° fit) | 0.1091 /deg | 0.1082 /deg (Gregory) | +0.86% |
| CL @ 12° | 1.253 | 1.280 (Gregory, interpolated) | -2.1% |
| CL @ 0° | −0.0012 | 0 (symmetric) | ≈0 |
| CD @ 0° | 0.00942 | 0.00890 (Ladson ×1.10) | +5.8% |
| Maximum L/D | 64.84 (at 10°) | — | — |

## Validation

Compared against Gregory & O'Reilly (lift, tripped, Re = 3×10⁶) and Ladson, NASA TM 4074
(drag, tripped, Re = 6×10⁶, scaled ×1.10 to Re = 3×10⁶ following McCroskey). Both are
tripped datasets, matched to the fully-turbulent Spalart-Allmaras setup used here.

- Symmetry check: CL and Cm are near 0 (CL −0.0012, Cm −0.00018) at α = 0° on a symmetric section
- Aerodynamic centre: 0.2554c from a fit of Cm against CL over 0-12°, against 0.25c from thin-aerofoil theory
- y⁺: 1.17 to 1.30 average and 4.76 maximum (at 12°) across the seven angles
- Drag: CD₀ within 5.8% of Ladson ×1.10; the lift-dependent term is 1.91× experiment
- Grid independence (at Re = 2×10⁶): Refinement zone was extended from 24 mm to 100 mm from the wall, the CL and CD values changed by 0.015% and 3.8% respectively on the 10-Chord meshes.
- Domain sensitivity (at Re = 2×10⁶): 10 vs 50 chords changed CD by 26% — identified and corrected

## Post-processing

- How to run it: `python scripts/postprocess.py` from the repo root.
- What it does: reads all 7 runs, takes each run’s last row, compares it with results/polar_50c.csv, and checks convergence on Cl, Cd and Cm over the last 500 iterations (0.1% relative tolerance, 1e-6 absolute floor).
- Comparison: all 7 angles match to within 5e-7, which is the rounding limit of the 6-decimal CSV.
- Convergence: Cl converged from 2° to 12°. Cd fails the 0.1% check at every angle, but it is oscillating rather than drifting: the spread over the last 500 iterations is 0.12% to 0.48% of the value, while the net change is under 0.01% from 2° to 6° and 0.18% at 12°. Cm is still drifting from 4° upward (1.5% over the last 500 iterations at 12°).
- 0° run: stopped at iteration 2143 on residualControl, while Cl was still drifting towards zero (−0.0191 at iteration 1000, −0.0017 at 2000, −0.0012 at 2143). The effect on the 0° to 6° lift-curve slope is +0.69% to +0.86% against Gregory.
- The checks can fail: reading the wrong angle’s file fails the comparison, and a truncated 800-line file fails convergence on all three coefficients.
- `python scripts/compare_reference.py` recomputes the lift, drag, aerodynamic-centre and L/D figures above from the polar and the reference data. Add `polar_50c_Re2e6.csv` as an argument to get the Re = 2×10⁶ figures.

## Method

| | |
|---|---|
| Aerofoil | NACA 0012, 1 m chord |
| Reynolds number | 3×10⁶ (U = 30 m/s, ν = 1×10⁻⁵ m²/s) |
| Mesh | blockMesh + snappyHexMesh, 186,059 cells, 22 prism layers, 50-chord domain |
| Solver | OpenFOAM 11, incompressibleFluid, SIMPLE |
| Turbulence | Spalart-Allmaras, fully turbulent |

The sweep is run with `case/run_Re3e6.sh`, which sets each angle with `setAoA.sh`, runs the solver and saves the log, force coefficients and y⁺ for each angle to `case/results/`.

## Mesh

![mesh overview](docs/figures/mesh_overview.png)
![mesh leading edge](docs/figures/mesh_le.png)

## Flow Visualisation

### Pressure Contours (12° AoA)

From the Re = 2×10⁶ run; the rerun did not save flow fields. CL at 12° differs by 0.44% between the two Reynolds numbers.

![pressure](docs/figures/pressure_12deg.png)

## Limitations

- Lift is well-correlated; the lift-dependent drag term is not — still 1.91× experiment,
  candidates narrowed but not resolved
- Drag reference is at Re = 6×10⁶; the ×1.10 Reynolds correction is quantified only for CD₀
- Steady RANS only; the blunt trailing edge sheds, untested near/at stall
- Fully turbulent — no transition model
- 50-chord domain, short of the ~500-chord guidance for fully domain-independent drag
- Grid-independence and domain studies were done at Re = 2×10⁶ and not repeated at 3×10⁶
- Force coefficients have not fully settled: Cl converged from 2° to 12°, Cd oscillates by 0.12% to 0.48% at every angle, Cm still drifting from 4° upward (1.5% at 12°)
- The 0° run stopped at 2,143 iterations due to residualControl, with Cl still approaching 0. Its effect on the slope is +0.69% to +0.86%

## Debugging Highlights

Two implementation faults were found through physical-consistency checks rather
than solver diagnostics: force coefficients computed in the wrong reference frame
(caught via a symmetry argument — drag cannot fall with incidence on a symmetric
section) and a boundary layer left completely unresolved by the mesh (caught via
an order-of-magnitude L/D check). A third error was in the write-up rather than the
solver: the stated Reynolds number did not match the viscosity in the case files.
It was caught by checking the case file against the report, and fixed by rerunning
the sweep. [Full log →](docs/DEBUGGING_LOG.md)

## Run the checks

- Requires python with Pandas and NumPy (`pip install pandas numpy`), plus Matplotlib for the figure. From the repo root:

```bash
python scripts/postprocess.py
python scripts/compare_reference.py
python scripts/plot_cl_alpha.py
```

## References

1. Gregory, N. & O’Reilly, C.L. (1970) *Low-Speed Aerodynamic Characteristics of NACA 0012 Aerofoil Section, including the Effects of Upper-Surface Roughness Simulating Hoar Frost*, ARC R&M 3726.
2. Ladson, C.L. (1988) *Effects of Independent Variation of Mach and Reynolds Numbers on the Low-Speed Aerodynamic Characteristics of the NACA 0012 Airfoil Section*, NASA TM 4074.
3. OpenFOAM User Guide, OpenFOAM 11.
4. NASA Turbulence Modeling Resource, 2D NACA 0012 Airfoil Validation Case, <https://tmbwg.github.io/turbmodels/naca0012_val.html> (source of the digitised reference data and the McCroskey Reynolds correction).
