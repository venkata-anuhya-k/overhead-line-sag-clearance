# Overhead line sag and ground clearance over a real terrain profile (Python)

**Status:** first version complete (30.12.2026). Learning project, not a design tool.

How far does an overhead conductor sag between two towers, how does the sag change with
conductor temperature, and how close does it come to the ground along a real terrain profile?
This project works through the basics of conductor mechanics (Seilmechanik) for one span over
an open 1 m terrain model (DGM1) from Baden-Württemberg.

## Scope

1. **Terrain profile** between two tower positions from the LGL DGM1 (1 m grid, open data).
2. **Conductor curve** as a catenary for a typical high-voltage conductor at a reference state.
3. **Change of state:** horizontal tension and sag at other conductor temperatures (thermal
   elongation and elastic stretch, parabolic approximation of the conductor length).
4. **Ground clearance:** lowest distance between conductor and terrain along the span, compared
   with an assumed minimum clearance.
5. One figure (profile, conductor curves, clearance) and a short results table.

## Key results

Two hypothetical spans of about 350 m over real DGM1 terrain near Mühlacker / Ötisheim (Enz district),
conductor Al/St 265/35 (264-AL1/34-ST1A; area and mass from EN 50182 tables, E and α typical values), reference tension 20 kN at 10 °C, attachment height 40 m.

| | Result | Figure |
|---|---|---|
| 1 | Span 1 (350 m across a valley, about 24 m deep): the horizontal tension falls from 20.0 kN at 10 °C to 14.6 kN at 80 °C, and the mid-span sag rises from 7.5 m to 10.3 m (6.2 m at −20 °C). The exact catenary and the parabola w·L²/(8H) agree within 1 cm, because the sag is only about 3% of the span. | P2 |
| 2 | On the valley crossing, ground clearance is never critical: the lowest value at 80 °C is 39.5 m, next to the tower. | P2 |
| 3 | Span 2 (349 m over a rise about 18 m above the line between the tower feet): with 40 m attachment height, the conductor at 80 °C comes within 11.9 m of the ground at the crest (163 m from tower A). The lowest attachment height that keeps the assumed 8 m clearance is 36.1 m. | P3 |
| 4 | Higher stringing tension means less sag and lower towers: on span 2 the required attachment height falls from 38.2 m at 15 kN to 33.7 m at 30 kN. In practice, higher tension needs stronger conductors and towers, so this is a trade-off, not a free saving. | P3 |

![P2 sag and clearance, span 1](figures/P2_sag_and_clearance.png)

![P3 required tower height, both spans](figures/P3_tower_height_check.png)

## Method (short)

1. **Terrain profile:** DGM1 heights every 1 m on the straight line between the towers (bilinear interpolation).
2. **Change of state:** from the reference state (20 kN at 10 °C), the horizontal tension at each temperature follows from the balance of conductor length, thermal elongation and elastic stretch (parabolic length approximation), solved numerically.
3. **Conductor curve:** catenary y(x) = c·(cosh((x − x0)/c) − 1) with c = H/w, through both attachment points (towers at different heights).
4. **Clearance:** conductor height minus terrain along the span. Raising both attachment points by the same amount lifts the whole curve, so the required height is h + (limit − lowest clearance).

## What this project does not do

Real overhead-line design follows DIN EN 50341 with its German national annex and uses
dedicated software (for example PLS-CADD). This project leaves out ice and wind load cases,
creep, insulator strings, conductor bundles, short-circuit loads and swing-out. The conductor
values and the clearance limit are typical or assumed values, stated in `scripts/config.py`,
not taken from a real line.

Sensitivity: varying E between 70 and 77 kN/mm² or α up to 19.3e-6 /K changes the 80 °C sag and the required height by at most 0.1 m.

Further limits: the spans are hypothetical (not the real Birkenfeld–Ötisheim line); the change-of-state
equation uses the horizontal span and ignores the inclination; on a valley crossing the limit falls at the
tower itself, so the "required height" there is not meaningful, since real towers also keep distance to trees,
buildings and roads and have a minimum height.

## Data

- **DGM1**, Landesamt für Geoinformation und Landentwicklung Baden-Württemberg (LGL), open data
  portal https://opengeodata.lgl-bw.de: four 1 km XYZ tiles 32_487_5422, 32_487_5423, 32_488_5422 and
  32_488_5423, survey 2019, stated accuracy 0.15 m, ETRS89/UTM32, heights DHHN2016.
  Licence: Datenlizenz Deutschland. Tiles are not stored in this repository; download them yourself into `data/raw/`.

## How to run

```
pip install -r requirements.txt
python scripts/01_terrain_profile.py      # prints tile extents; set towers in config.py, run again
python scripts/02_sag_clearance.py        # sag table and P2 for span 1
python scripts/03_tower_height_check.py   # required tower height for both spans, P3
```

## Structure

```
data/raw/        DGM1 tiles (not in the repository)
data/processed/  terrain profile and results tables
figures/         plots
scripts/         config.py (all assumptions), sagtools.py (shared functions),
                 01 terrain profile, 02 sag and clearance, 03 tower height check
```

## Author

Venkata Anuhya Kavalakuntla · https://orcid.org/0009-0007-1109-9041 · MIT licence (code)
