import re, numpy as np, pandas as pd, matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
p = pd.read_csv('results/polar_50c.csv')
g = []
for l in open('case/CL_Gregory_expdata.dat'):
    s=l.split()
    if len(s)==2:
        try: g.append([float(s[0]), float(s[1])])
        except ValueError: pass
g = np.array(g); g = g[g[:,0] <= 12.5]
fig, ax = plt.subplots(figsize=(7.5, 5), dpi=150)
ax.plot(p.alpha_deg, p.CL, '-o', color='#1f5f8b', ms=5, lw=1.8, label='CFD, OpenFOAM SA, Re = 3×10⁶')
ax.plot(g[:,0], g[:,1], 's', color='#d9772b', ms=6, label="Gregory & O'Reilly (tripped, Re = 3×10⁶)")
m = p.alpha_deg <= 6
s, b = np.polyfit(p.alpha_deg[m], p.CL[m], 1)
gm = g[:,0] <= 6; gs, gb = np.polyfit(g[gm,0], g[gm,1], 1)
ax.text(0.03, 0.97, f'Lift-curve slope (0–6° fit)\nCFD: {s:.4f} /deg\nExperiment: {gs:.4f} /deg\nDifference: {100*(s-gs)/gs:+.2f}%',
        transform=ax.transAxes, va='top', fontsize=9, bbox=dict(boxstyle='round', fc='white', ec='0.7'))
ax.set_xlabel('Angle of attack, α (deg)'); ax.set_ylabel('Lift coefficient, $C_L$')
ax.set_title('NACA 0012: $C_L$ against α', fontsize=12)
ax.set_xlim(-0.5, 13); ax.set_ylim(-0.1, 1.45); ax.grid(alpha=0.3)
ax.legend(loc='lower right', fontsize=9, frameon=True)
fig.tight_layout(); fig.savefig('docs/figures/cl_alpha.png'); plt.close(fig)
print(f'slope {s:.5f} greg {gs:.5f} diff {100*(s-gs)/gs:+.3f}%')
