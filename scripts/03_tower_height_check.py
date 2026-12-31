"""
03 - How tall must the towers be? Ground clearance on two spans.

Planning question: what is the lowest conductor attachment height (same at both towers) that keeps
the assumed minimum ground clearance at the highest conductor temperature, and how does it
depend on the stringing tension?

What this script does
1. Builds terrain profiles for span 1 (TOWER_A-TOWER_B, across a valley) and span 2
   (TOWER2_A-TOWER2_B, over a rise) from the DGM1 tiles.
2. For each span: conductor curve at T_MAX with the attachment height from config.py,
   lowest clearance and where it occurs.
3. Required attachment height. Raising both attachment points by the same amount lifts the whole
   conductor curve by that amount (span, tension and height difference stay the same), so
       h_required = h_current + (CLEARANCE_MIN - lowest clearance).
4. Repeats step 3 for the reference tensions in H_REF_TESTS.
5. Saves data/processed/tower_height_check.csv and figures/P3_tower_height_check.png.

Run from the project folder:  python scripts/03_tower_height_check.py
"""
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import config as C
import sagtools as st

tiles = st.load_tiles(verbose=False)
spans = {"Span 1 (valley)": (C.TOWER_A, C.TOWER_B), "Span 2 (rise)": (C.TOWER2_A, C.TOWER2_B)}
h0 = C.ATTACH_A                      # same attachment height at both towers in this script

rows, plot = [], {}
for name, (a, b) in spans.items():
    prof = st.profile(tiles, a, b)
    x, g = prof.distance_m.to_numpy(), prof.terrain_m.to_numpy()
    L = float(x[-1])
    for href in C.H_REF_TESTS:
        H = st.stress_at(C.T_MAX, L, h_ref=href) * C.AREA_MM2
        y, _ = st.catenary(x, L, g[0] + h0, g[-1] + h0, H)
        clear = y - g
        h_req = h0 + (C.CLEARANCE_MIN - clear.min())
        rows.append({"span": name, "span_m": L, "ground_diff_m": g[-1] - g[0],
                     "H_ref_kN": href / 1000, f"H_{C.T_MAX}C_kN": H / 1000,
                     "sag_midspan_m": float(np.interp(L / 2, x, (g[0] + h0) + (g[-1] - g[0]) * x / L - y)),
                     "min_clearance_m": clear.min(), "min_clearance_at_m": x[clear.argmin()],
                     "required_attach_height_m": h_req})
        if href == C.H_REF_N:
            plot[name] = (x, g, y, y + (h_req - h0), h_req, L)

tab = pd.DataFrame(rows)
C.PROC.mkdir(parents=True, exist_ok=True)
tab.to_csv(C.PROC / "tower_height_check.csv", index=False, float_format="%.3f")

print(f"Conductor at {C.T_MAX} °C, attachment height {h0:.0f} m at both towers, "
      f"assumed clearance limit {C.CLEARANCE_MIN:.0f} m\n")
show = tab[["span", "span_m", "H_ref_kN", "sag_midspan_m", "min_clearance_m",
            "min_clearance_at_m", "required_attach_height_m"]]
print(show.round(2).to_string(index=False))
for name in spans:
    r = tab[(tab.span == name) & (tab.H_ref_kN == C.H_REF_N / 1000)].iloc[0]
    print(f"\n{name}: lowest clearance {r.min_clearance_m:.1f} m at {r.min_clearance_at_m:.0f} m from A; "
          f"required attachment height {r.required_attach_height_m:.1f} m (reference tension {C.H_REF_N / 1000:.0f} kN)")

# Figure P3
fig = plt.figure(figsize=(6.3, 6.6))
gs = fig.add_gridspec(3, 2, height_ratios=[2.2, 2.2, 1.8], hspace=0.55, wspace=0.35)
for k, name in enumerate(spans):
    x, g, y, yreq, hreq, L = plot[name]
    ax = fig.add_subplot(gs[k, :])
    base = g.min() - 5
    ax.fill_between(x, base, g, color="#c8b89a", label="Terrain (DGM1)")
    ax.plot(x, g + C.CLEARANCE_MIN, color="grey", ls="--", lw=0.8, label=f"Terrain + {C.CLEARANCE_MIN:.0f} m")
    ax.plot(x, y, color="#CC0000", lw=1.2, label=f"{C.T_MAX} °C, towers {h0:.0f} m")
    ax.plot(x, yreq, color="#0072B2", lw=1.2, ls="-.", label=f"{C.T_MAX} °C, required attachment height")
    ax.set_xlim(0, L)
    ax.set_ylim(base, max(y.max(), yreq.max()) + 4)
    ax.set_ylabel("Height (m)")
    ax.set_xlabel("Distance from tower A (m)")
    ax.set_title(f"({'ab'[k]}) {name}: required attachment height {hreq:.1f} m", loc="left", fontsize=9.5, fontweight="bold")
    ax.grid(alpha=0.3)
    if k == 0:
        ax.legend(fontsize=7.5, ncol=2, loc="lower center", bbox_to_anchor=(0.5, 1.12), frameon=False)
ax = fig.add_subplot(gs[2, :])
for name, col in zip(spans, ["#009E73", "#E69F00"]):
    t = tab[tab.span == name]
    ax.plot(t.H_ref_kN, t.required_attach_height_m, "o-", color=col, label=name)
ax.set_xlabel(f"Reference tension at {C.T_REF:.0f} °C (kN)")
ax.set_ylabel("Required\nheight (m)")
ax.set_title("(c) Required attachment height vs stringing tension", loc="left", fontsize=9.5, fontweight="bold")
ax.grid(alpha=0.3)
ax.legend(fontsize=7.5, frameon=False)
fig.savefig(C.FIG / "P3_tower_height_check.png", dpi=300, bbox_inches="tight")
print("\nSaved data/processed/tower_height_check.csv and figures/P3_tower_height_check.png")
