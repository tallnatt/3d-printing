# HK MP5 (9×19mm) Flared Magwell

3D-printable, 1-piece split-clamp flared magwell for **HK MP5 / SP5 / SP5K** and MP5-pattern 9×19mm stamped steel receivers (Zenith ZF-5, MKE / Century AP5 & AP5-P, MAC 5 / MAC 5P, POF-5, PTR 9CT/9KT, and clones), inspired by the [AppleSauce Engineering MP5 Magwell](https://applesauceengineering.com/shop/p/mp5magwell).

> **Compatibility Notes:** Compatible with standard curved and straight MP5 steel and polymer magazines as well as **Magpul D50 drums** thanks to the compact `10.5 mm` lower drop. Magpul SL lower/trigger housings have a thicker forward lip and may require minor trimming at the rear clamping boss interface.

## Files
- [`mp5_magwell.3mf`](mp5_magwell.3mf) — Ready-to-slice 3MF mesh (millimeters, watertight manifold, flat on `Z = 0`)
- [`mp5_magwell.step`](mp5_magwell.step) — Editable B-Rep STEP CAD model
- [`generate_mp5_magwell.py`](generate_mp5_magwell.py) — Parametric `build123d` CAD generator & fit-validation renderer script

## Design Features
- **Asymmetric Flared Catch Funnel (`2.10×` Area Gain):** Expands the `36.5 × 23.5 mm` (`853.6 mm²`) stock steel magwell opening into a `47.5 × 38.4 mm` (`R 6.0 mm`, `1,793.1 mm²`) catch mouth over a compact `10.5 mm` vertical drop — concentrating generous flare on the **front (`+8.7 mm`) and both sides (`+6.9 mm`/side)** while keeping the **rear wall slim and nearly vertical (`+1.2 mm` steep bevel)** to preserve trigger-housing and paddle-release clearance. The `37.6 × 24.6 mm` (`R 2.6 mm`) entry throat sits `0.55 mm` proud per side to prevent magazine snagging on the steel lip.
- **1-Piece Split-Clamp Retention (No Permanent Modification):** A recessed `43.0 × 30.2 mm` (`R 4.2 mm`) capture pocket seats around the stamped steel magwell's factory rolled bottom rim (`Z = 10.5 → 15.2 mm`), and a ~`43°` inward ramp (`Z = 15.2 → 16.8 mm`) hooks cleanly above the lip before pinching tight via a single rear M3 fastener.
- **Unobstructed Paddle Release & Receiver Clearances:**
  - **Forward-Tucked M3 Bolt & Slim Rear Skirt:** Twin compact `Ø 8.5 mm` rear corner bosses (`boss_x = -23.0 mm`, `boss_z = 18.0 mm`) tuck the transverse `Ø 3.0 mm` M3 bolt shaft directly behind the stamped steel magwell lip (`X ∈ [-24.5, -21.5]`), while the `15.0 mm` wide upper central cutout (`Y ∈ [-7.5, +7.5]`, `Z ≥ 10.5 mm`) and flush rear skirt (`X ≈ -23.4 mm`) ensure the **MP5 paddle magazine release lever hangs completely behind the bolt and skirt** with unobstructed forward swing travel.
  - **Full-Height Rear Split Slot:** Below the paddle cutout, a `2.0 mm` wide vertical flex/clamp slot runs cleanly through the bottom rim (`Z = 0`), paired with a gentle rear bevel below the bolt window.
  - **Bilateral Stepped Top Rim:** Front wraparound collar (`23.0 mm`) steps down symmetrically via `45°` ramps to `19.0 mm` along both mid-sides to clear the left-side stamped steel sling eyelet, then rises back to `22.2 mm` at the rear shoulders.
  - **Front Weld-Seam Relief Notch:** Centered `R = 3.0 mm` semicircular notch on the top front lip clears receiver weld beads.
- **Overall Dimensions & Mesh Specs:** `58.75 × 44.98 × 23.00 mm` (`14.48 cm³`, `7,867` vertices, `15,738` faces, single watertight manifold body).

## Recommended Hardware
- **1× `M3 × 30 mm`** blackened stainless **T10 Torx** (button/socket head) or **Socket Head Cap Screw** (DIN 912) — seats flush in the left-rear (`+Y`) `Ø 6.0 × 3.8 mm` circular counterbore.
- **1× `M3` Nylon-Insert Locknut** (DIN 985, `5.5 mm` across-flats, `4.0 mm` thick) — drops into the right-rear (`-Y`) `5.75 mm` AF × `4.6 mm` deep captive hex pocket.

## Clone Fitment Tuning
Stamped MP5 receivers vary slightly between HK, MKE, POF, PTR, and flat-bent builds. Adjust the `PARAMS` dictionary at the top of [`generate_mp5_magwell.py`](generate_mp5_magwell.py) and re-run to regenerate `.3mf` and `.step` files:

| Parameter | Default (mm) | What It Adjusts |
| :--- | :--- | :--- |
| `recv_body_x` / `recv_body_y` | `40.2` / `27.2` | Upper clamping collar clearance above the rolled steel lip (tighten/loosen for clone width variance) |
| `recv_lip_x` / `recv_lip_y` | `43.0` / `30.2` | Capture pocket fit around the flared/rolled bottom steel rim |
| `split_gap` | `2.0` | Unclamped rear split width (widen slightly for extra clamping travel on narrow receivers) |

## Recommended Print Settings
- **Material:** **PA12-CF / PA6-CF / Nylon**, **ASA**, **ABS**, or **PETG-CF** (avoid standard PLA for heat resistance and clamping creep)
- **Orientation:** **Funnel-rim down (`Z = 0` on build plate)** — **zero supports needed**; continuous XY-plane perimeters wrap around the C-clamp hoop and rear screw bosses for maximum clamping strength
- **Walls / Infill:** `5–6` perimeters (`0.4 mm` nozzle), `35–50%` gyroid infill, `0.16–0.20 mm` layer height
- **Estimated Weight:** `~12.1 g` (PA12 / Nylon) or `~14.8 g` (PETG-CF) at 5 walls / 40% infill (`14.8 g` / `18.1 g` at 100% solid)

## Installation
1. **Safety check:** Unload the firearm, remove the magazine, lock the bolt back, and visually/physically confirm the chamber is empty.
2. **Hook front first:** Angle the magwell's closed front upper hook lip over the front rolled edge of the steel magwell, then pivot the rear upward until the steel rim seats firmly on the internal shelf.
3. **Install hardware:** Press the `M3` DIN 985 locknut into the right-rear hex pocket, insert the `M3 × 30 mm` screw through the left-rear counterbore (passing *ahead* of the paddle release lever), and tighten until snug and free of play (do not over-torque).
4. **Function check:** Verify smooth magazine insertion/drop-free behavior and confirm the paddle magazine release lever hangs freely behind the M3 bolt with full forward swing travel.

## Previews
![HK MP5 Flared Magwell Standalone Views](images/mp5_magwell_standalone.png)
![HK MP5 Flared Magwell Reference Fit and Cutaway](images/mp5_magwell_installed_fit.png)
