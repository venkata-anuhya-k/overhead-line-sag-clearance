"""
02 - Conductor sag at several temperatures and ground clearance along the span.

What this script does
1. Reads the terrain profile from script 01 and the assumptions from config.py.
2. Reference state: horizontal tension H_REF at T_REF.
3. Change-of-state equation (parabolic approximation of the conductor length) gives the
   horizontal tension at every temperature in TEMPS:
       (L^2/24) * (gamma^2/sigma2^2 - gamma^2/sigma1^2) = alpha*(t2 - t1) + (sigma2 - sigma1)/E
4. Conductor curve as a catenary through both attachment points (towers at different heights).
5. Sag at mid-span (from the chord) per temperature -> a small stringing table.
6. Ground clearance along the span; minimum at T_MAX compared with CLEARANCE_MIN.
7. Saves data/processed/sag_table.csv, data/processed/clearance_profile.csv and
   figures/P2_sag_and_clearance.png.

Limits: no ice or wind loads, no creep, single conductor, horizontal span used in the
change-of-state equation (inclination ignored there). Learning exercise, not a design.

Run from the project folder:  python scripts/02_sag_clearance.py
"""
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import config as C
import sagtools as st

prof = pd.read_csv(C.PROC / "terrain_profile.csv")
x, ground = prof["distance_m"].to_numpy(), prof["terrain_m"].to_numpy()
L = float(x[-1])
zA, zB = ground[0] + C.ATTACH_A, ground[-1] + C.ATTACH_B
w = st.W
A = C.AREA_MM2

chord = zA + (zB - zA) * x / L
mid = np.argmin(np.abs(x - L / 2))
rows, curves = [], {}
for t in C.TEMPS:
    s = st.stress_at(t, L)
    H = s * A
    y, x0 = st.catenary(x, L, zA, zB, H)
    curves[t] = y
    clear = y - ground
    rows.append({"temp_C": t, "H_kN": H / 1000, "stress_N_mm2": s,
                 "sag_midspan_m": chord[mid] - y[mid],
                 "sag_parabola_m": w * L**2 / (8 * H),
                 "lowest_point_from_A_m": x0,
                 "min_clearance_m": clear.min(),
                 "min_clearance_at_m": x[clear.argmin()]})
tab = pd.DataFrame(rows)
tab.to_csv(C.PROC / "sag_table.csv", index=False, float_format="%.3f")

yT = curves[C.T_MAX]
cl = pd.DataFrame({"distance_m": x, "terrain_m": ground, f"conductor_{C.T_MAX}C_m": yT,
                   "clearance_m": yT - ground})
cl.to_csv(C.PROC / "clearance_profile.csv", index=False, float_format="%.3f")

print(f"Span {L:.1f} m, attachment heights {zA:.1f} m (A) and {zB:.1f} m (B), "
      f"height difference {zB - zA:+.1f} m")
print(f"Conductor {C.CONDUCTOR}: w = {w:.2f} N/m; reference H = {C.H_REF_N / 1000:.1f} kN at {C.T_REF:.0f} °C\n")
print(tab[["temp_C", "H_kN", "sag_midspan_m", "sag_parabola_m", "min_clearance_m",
           "min_clearance_at_m"]].round(2).to_string(index=False))
row = tab[tab.temp_C == C.T_MAX].iloc[0]
ok = row.min_clearance_m >= C.CLEARANCE_MIN
print(f"\nAt {C.T_MAX} °C the lowest clearance is {row.min_clearance_m:.2f} m at "
      f"{row.min_clearance_at_m:.0f} m from A -> "
      f"{'meets' if ok else 'does NOT meet'} the assumed {C.CLEARANCE_MIN:.1f} m.")

# Figure P2
cols = {-20: "#0072B2", -5: "#56B4E9", 10: "#009E73", 40: "#E69F00", 60: "#D55E00", 80: "#CC0000"}
fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(6.3, 5.2), sharex=True,
                               gridspec_kw={"height_ratios": [3, 1.4]})
base = ground.min() - 5
ax1.fill_between(x, base, ground, color="#c8b89a", label="Terrain (DGM1)")
ax1.plot(x, ground + C.CLEARANCE_MIN, color="grey", ls="--", lw=0.8,
         label=f"Terrain + {C.CLEARANCE_MIN:.0f} m (assumed limit)")
for t in C.TEMPS:
    ax1.plot(x, curves[t], color=cols.get(t, "k"), lw=1.1, label=f"{t} °C")
ax1.plot([0, L], [zA, zB], color="k", lw=0.5, ls=":")
ax1.plot([0, 0], [ground[0], zA], color="k", lw=2)
ax1.plot([L, L], [ground[-1], zB], color="k", lw=2)
ax1.set_ylabel("Height (m)")
ax1.set_ylim(base, max(zA, zB) + 5)
ax1.legend(fontsize=7.5, ncol=4, loc="lower center", bbox_to_anchor=(0.5, 1.0), frameon=False)
ax1.grid(alpha=0.3)
ax1.text(0.01, 0.97, "(a)", transform=ax1.transAxes, fontweight="bold", va="top")

ax2.plot(x, yT - ground, color=cols.get(C.T_MAX, "k"), lw=1.2, label=f"Clearance at {C.T_MAX} °C")
ax2.axhline(C.CLEARANCE_MIN, color="grey", ls="--", lw=0.8)
ax2.set_xlabel("Distance from tower A (m)")
ax2.set_ylabel("Clearance (m)")
ax2.set_xlim(0, L)
ax2.grid(alpha=0.3)
ax2.legend(fontsize=7.5, frameon=False, loc="upper right")
ax2.text(0.01, 0.95, "(b)", transform=ax2.transAxes, fontweight="bold", va="top")
fig.tight_layout()
fig.savefig(C.FIG / "P2_sag_and_clearance.png", dpi=300)
print("Saved data/processed/sag_table.csv, clearance_profile.csv and figures/P2_sag_and_clearance.png")
