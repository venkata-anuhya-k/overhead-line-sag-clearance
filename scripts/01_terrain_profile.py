"""
01 - Terrain profile between two tower positions from the LGL DGM1 (1 m).

What this script does
1. Reads every DGM1 tile in data/raw/ and its subfolders (GeoTIFF .tif or XYZ text .xyz; unzip first).
2. If TOWER_A / TOWER_B in config.py are not set yet: prints the extent of the tiles and stops.
3. Samples the terrain every PROFILE_STEP metres on the straight line A -> B (bilinear interpolation).
4. Saves data/processed/terrain_profile.csv and a check plot figures/P1_terrain_profile.png.

Run from the project folder:  python scripts/01_terrain_profile.py
"""
import sys
import matplotlib.pyplot as plt
import config as C
import sagtools as st

tiles = st.load_tiles()
if not tiles:
    sys.exit("No DGM1 tiles in data/raw/ (expected .tif or .xyz; unzip downloads first).")
if C.TOWER_A is None or C.TOWER_B is None:
    sys.exit("\nSet TOWER_A and TOWER_B in scripts/config.py (inside the extents above), then run again.")

prof = st.profile(tiles, C.TOWER_A, C.TOWER_B)
if prof.terrain_m.isna().any():
    sys.exit(f"{int(prof.terrain_m.isna().sum())} profile points lie outside the tiles. Move the towers or add tiles.")
C.PROC.mkdir(parents=True, exist_ok=True)
prof.to_csv(C.PROC / "terrain_profile.csv", index=False, float_format="%.3f")

dist, zp = prof.distance_m.to_numpy(), prof.terrain_m.to_numpy()
span = dist[-1]
print(f"\nSpan A-B: {span:.1f} m (horizontal), {len(dist)} profile points")
print(f"Ground at tower A: {zp[0]:.1f} m, at tower B: {zp[-1]:.1f} m (difference {zp[-1] - zp[0]:+.1f} m)")
print(f"Lowest ground: {zp.min():.1f} m at {dist[zp.argmin()]:.0f} m from A")

C.FIG.mkdir(parents=True, exist_ok=True)
fig, ax = plt.subplots(figsize=(6.3, 2.6))
ax.fill_between(dist, zp.min() - 5, zp, color="#c8b89a")
ax.plot(dist, zp, color="#6b5a3c", lw=1)
ax.set_xlabel("Distance from tower A (m)")
ax.set_ylabel("Terrain height (m)")
ax.set_xlim(0, span)
ax.set_ylim(zp.min() - 5, None)
ax.grid(alpha=0.3)
fig.tight_layout()
fig.savefig(C.FIG / "P1_terrain_profile.png", dpi=300)
print("Saved data/processed/terrain_profile.csv and figures/P1_terrain_profile.png")
