# Magwells

Parametric `build123d` CAD designs for 3D-printable flared magwells complete with ready-to-slice `.3mf` and `.step` files, Python CAD generator scripts, preview and cutaway validation renders, and recommended print settings.

## Available Magwells

| Platform | Folder | Compatible Firearms | Extents (X × Y × Z) | Catch Area Gain | Weight (PETG-CF / PA12) |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **HK MP5 (9×19mm)** | [`hk-mp5/`](hk-mp5/README.md) | HK MP5, SP5, SP5K, Zenith ZF-5, MKE / Century AP5 & AP5-P, MAC 5 / MAC 5P, POF-5, PTR 9CT/9KT, clones | `62.6 × 45.6 × 23.5 mm` | `2.44×` (`54.3 × 39.0 mm` mouth) | ~17.6 g / ~14.3 g |

## Shared Architecture
- **1-Piece Split-Clamp Collar:** Monolithic C-clamp geometry hooks directly above the receiver's factory magwell rim and cinches shut with a single transverse fastener — no permanent firearm modifications required.
- **Support-Free XY-Plane Orientation:** Prints wide funnel-rim down (`Z = 0` on the build plate) with zero supports so continuous XY-plane filament perimeters reinforce the clamping hoop and screw bosses.
- **Parametric Clone Tuning:** Receiver pocket and split-gap clearances are exposed in each generator script's `PARAMS` dictionary to accommodate manufacturing tolerances across clones.

## Recommended Hardware
Each design specifies exact metric fasteners in its platform README:
- **HK MP5:** 1× `M3 × 30 mm` blackened stainless T10 Torx / SHCS + 1× `M3` DIN 985 nylon-insert locknut (`5.5 mm` AF).

## Recommended Print Settings
- **Material:** PA12-CF / PA6-CF / Nylon, ASA, ABS, or PETG-CF (avoid standard PLA for clamping creep and heat resistance)
- **Orientation:** Funnel-rim down (`Z = 0` on build plate), **no supports needed**
- **Walls / Infill:** 5–6 perimeters (`0.4 mm` nozzle), 35–50% gyroid infill, `0.16–0.20 mm` layer height

## Repository Structure

Each magwell lives in its own subfolder containing:
- Ready-to-slice `.3mf` and editable `.step` model files
- Parametric Python `build123d` generator script
- Preview and fit-validation cutaway render images
- Platform-specific `README.md` with dimensions, hardware details, fitment tuning, and print settings
