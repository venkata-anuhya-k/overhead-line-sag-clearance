"""
All assumptions of the sag and clearance project in one place.

The conductor values are TYPICAL values for an aluminium-steel conductor Al/St 265/35
(a common single conductor in German 380 kV bundles). They must be checked against the
conductor table in DIN EN 50182 / a manufacturer data sheet before the project is published.
The clearance limit is an ASSUMED value for this exercise, not the value from DIN EN 50341-2-4.
"""
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw"
PROC = ROOT / "data" / "processed"
FIG = ROOT / "figures"

# ---------------------------------------------------------------
# 1. Tower positions (ETRS89 / UTM zone 32N, EPSG:25832, metres)
#    Pick them in QGIS on the DGM1 tiles. Leave as None to let
#    script 01 print the extent of your tiles first.
# ---------------------------------------------------------------
TOWER_A = (487655.0, 5422199.0)   # chosen across the deepest part of the valley
TOWER_B = (487908.0, 5422441.0)

# Second span for script 03: over a rise, where ground clearance matters
TOWER2_A = (487129.0, 5423378.0)
TOWER2_B = (487119.0, 5423727.0)

# Height of the lowest conductor attachment above the ground at each tower (m)
ATTACH_A = 40.0
ATTACH_B = 40.0

PROFILE_STEP = 1.0      # m between profile points (DGM1 grid is 1 m)

# ---------------------------------------------------------------
# 2. Conductor: Al/St 265/35
# ---------------------------------------------------------------
# Checked 30.12.2026: area and mass from manufacturer tables for 264-AL1/34-ST1A (265/35),
# EN 50182 German sizes (24 x 3.74 mm Al, 7 x 2.49 mm steel, 22.4 mm, 994.4 kg/km, 81.04 kN).
# E and alpha are typical values for this Al/St ratio (not found in a free data sheet);
# a sensitivity test (E 70-77 kN/mm2, alpha 18.9-19.3e-6) changes the sag at 80 C by at most 0.1 m.
CONDUCTOR = "Al/St 265/35 (264-AL1/34-ST1A)"
AREA_MM2 = 297.7        # total cross-section (mm2), EN 50182 table value
MASS_KG_M = 0.9944      # mass per metre (kg/m), EN 50182 table value
E_N_MM2 = 74000.0       # final modulus of elasticity (N/mm2), typical value
ALPHA_PER_K = 18.9e-6   # coefficient of thermal expansion (1/K), typical value
G = 9.81                # m/s2

# ---------------------------------------------------------------
# 3. Reference state and temperatures
# ---------------------------------------------------------------
T_REF = 10.0            # reference conductor temperature (deg C), e.g. stringing
H_REF_N = 20000.0       # horizontal tension at the reference state (N), assumed
TEMPS = [-20, -5, 10, 40, 60, 80]   # conductor temperatures to evaluate (deg C)
T_MAX = 80              # highest conductor temperature used for the clearance check

# Reference tensions tested in script 03 (N): higher tension = less sag = lower towers
H_REF_TESTS = [15000.0, 20000.0, 25000.0, 30000.0]

# ---------------------------------------------------------------
# 4. Clearance check
# ---------------------------------------------------------------
CLEARANCE_MIN = 8.0     # assumed minimum ground clearance (m) for this exercise
