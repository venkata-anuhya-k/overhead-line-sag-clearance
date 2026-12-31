"""Shared functions for the sag and clearance scripts (terrain tiles, profile, conductor mechanics)."""
import numpy as np
import pandas as pd
import config as C


# ---------------- terrain ----------------
def read_xyz(path):
    """XYZ text (x y z per line, 1 m grid) -> (z grid, x coords ascending, y coords descending)."""
    d = pd.read_csv(path, sep=r"\s+", header=None, usecols=[0, 1, 2], comment="#").to_numpy()
    xs, ys = np.unique(d[:, 0]), np.unique(d[:, 1])[::-1]
    z = np.full((len(ys), len(xs)), np.nan)
    ix = np.searchsorted(xs, d[:, 0])
    iy = len(ys) - 1 - np.searchsorted(ys[::-1], d[:, 1])
    z[iy, ix] = d[:, 2]
    return z, xs, ys


def read_tif(path):
    import rasterio
    with rasterio.open(path) as src:
        z = src.read(1).astype(float)
        if src.nodata is not None:
            z[z == src.nodata] = np.nan
        t = src.transform
        xs = t.c + t.a * (np.arange(src.width) + 0.5)
        ys = t.f + t.e * (np.arange(src.height) + 0.5)
    return z, xs, ys


def load_tiles(verbose=True):
    files = sorted(p for p in C.RAW.rglob("*") if p.suffix.lower() in (".tif", ".tiff", ".xyz"))
    tiles = []
    for p in files:
        z, xs, ys = read_tif(p) if p.suffix.lower() in (".tif", ".tiff") else read_xyz(p)
        tiles.append((p.name, z, xs, ys))
        if verbose:
            print(f"Tile {p.name}: x {xs.min():.0f}-{xs.max():.0f}, y {ys.min():.0f}-{ys.max():.0f}, "
                  f"height {np.nanmin(z):.1f}-{np.nanmax(z):.1f} m")
    return tiles


def height(tiles, x, y):
    """Bilinear interpolation of the terrain height at (x, y)."""
    for _, z, xs, ys in tiles:
        if xs[0] <= x <= xs[-1] and ys[-1] <= y <= ys[0]:
            i = max(np.searchsorted(xs, x) - 1, 0)
            j = max(np.searchsorted(-ys, -y) - 1, 0)
            fx = (x - xs[i]) / (xs[i + 1] - xs[i])
            fy = (y - ys[j]) / (ys[j + 1] - ys[j])
            return (z[j, i] * (1 - fx) * (1 - fy) + z[j, i + 1] * fx * (1 - fy)
                    + z[j + 1, i] * (1 - fx) * fy + z[j + 1, i + 1] * fx * fy)
    return np.nan


def profile(tiles, a, b, step=None):
    """Terrain profile on the straight line a -> b. Returns a DataFrame."""
    step = step or C.PROFILE_STEP
    (xa, ya), (xb, yb) = a, b
    span = float(np.hypot(xb - xa, yb - ya))
    dist = np.arange(0, span + 1e-9, step)
    if dist[-1] < span:
        dist = np.append(dist, span)
    xp, yp = xa + (xb - xa) * dist / span, ya + (yb - ya) * dist / span
    zp = np.array([height(tiles, x, y) for x, y in zip(xp, yp)])
    return pd.DataFrame({"distance_m": dist, "easting": xp, "northing": yp, "terrain_m": zp})


# ---------------- conductor mechanics ----------------
W = C.MASS_KG_M * C.G            # weight per metre (N/m)
GAMMA = W / C.AREA_MM2           # specific weight (N/(m mm2))


def stress_at(t, L, h_ref=None):
    """Change-of-state equation (parabolic conductor length, horizontal span L):
    (L^2/24)(gamma^2/s2^2 - gamma^2/s1^2) = alpha (t - t_ref) + (s2 - s1)/E  -> s2 in N/mm2."""
    from scipy.optimize import brentq
    s1 = (h_ref or C.H_REF_N) / C.AREA_MM2

    def f(s2):
        return (L**2 / 24) * (GAMMA**2 / s2**2 - GAMMA**2 / s1**2) \
               - C.ALPHA_PER_K * (t - C.T_REF) - (s2 - s1) / C.E_N_MM2
    return brentq(f, 0.5, 2000.0)


def catenary(x, L, zA, zB, H):
    """Conductor height along x for horizontal tension H through (0, zA) and (L, zB)."""
    c = H / W
    x0 = L / 2 - c * np.arcsinh((zB - zA) / (2 * c * np.sinh(L / (2 * c))))
    return zA + c * (np.cosh((x - x0) / c) - np.cosh(x0 / c)), x0
