#!/usr/bin/env python3
"""
Parametric CAD generator for a 3D-printable flared magwell for the
HK MP5 / SP5 / SP5K / Zenith / MKE / Century AP5 / MAC 5 / POF-5 / PTR
9x19mm stamped steel receiver platform.

Inspired by monolithic split-clamp rear-bolted MP5 flared magwells:
  - 1-piece C-clamp collar with a two-stage rear split (wide upper paddle
    magazine release cutout + narrow full-height bottom flex/clamp slot).
  - Internal stepped retention shelf/lip that hooks above the MP5 stamped
    steel magwell's factory rolled bottom rim via a 43-degree inward ramp.
  - Bilaterally symmetric stepped top rim clearing the left-side stamped
    steel sling eyelet, plus a centered front weld-seam relief notch.
  - Twin cylindrical rear clamping bosses sized for 1x M3 x 30 mm T10 Torx
    or SHCS screw (left-rear counterbore) and 1x M3 DIN 985 nyloc locknut
    (right-rear captive hex pocket).
  - Compact 10.5 mm vertical drop below the steel magwell clears Magpul D50
    drums and standard curved/straight steel and polymer magazines while
    expanding the magazine catch mouth area by ~2.1x; slim flush rear wall
    and forward-tucked M3 bolt keep the paddle mag release completely behind
    the bolt with unobstructed forward travel.
  - 100% support-free upright printing (Z = 0 = wide bottom funnel rim on
    the build plate); continuous XY-plane filament perimeters wrap around
    the clamping hoop and screw bosses for maximum strength.

Coordinate Frame (mm):
  +X = Front (muzzle / handguard end, closed hooked collar)
  -X = Rear (trigger housing / paddle release end, split M3 clamp bosses)
  +Y = Left side of firearm (M3 screw counterbore & sling eyelet side)
  -Y = Right side of firearm (captive M3 hex locknut pocket side)
   Z = 0 is the wide bottom funnel rim resting flat on the build plate

Outputs:
  - mp5_magwell.3mf
  - mp5_magwell.step
  - images/mp5_magwell_standalone.png
  - images/mp5_magwell_installed_fit.png
"""

import math
import os
import zipfile
import xml.etree.ElementTree as ET
from build123d import (
    BuildPart,
    BuildSketch,
    Plane,
    Mode,
    Locations,
    RectangleRounded,
    Rectangle,
    Circle,
    RegularPolygon,
    Polygon,
    extrude,
    loft,
    chamfer,
    export_step,
    export_stl,
    Mesher,
    Unit,
)


# -----------------------------------------------------------------------------
# Shared Parametric Dimensions (all in mm) — tune here for clone variance
# -----------------------------------------------------------------------------
PARAMS = {
    # Receiver & magazine interface
    "throat_x": 37.6,        # Flush mag entry throat length (front-to-back)
    "throat_y": 24.6,        # Flush mag entry throat width (side-to-side)
    "throat_r": 2.6,         # Throat corner radius
    "recv_body_x": 40.2,     # Upper collar length above rolled steel lip
    "recv_body_y": 27.2,     # Upper collar width above rolled steel lip
    "recv_body_r": 3.2,      # Upper collar corner radius
    "recv_lip_x": 43.0,      # Capture pocket length around rolled steel lip
    "recv_lip_y": 30.2,      # Capture pocket width around rolled steel lip
    "recv_lip_r": 4.2,       # Capture pocket corner radius

    # Vertical zones (Z = 0 on build plate, funnel rim down)
    "z_seat": 10.5,          # Compact 10.5 mm drop (clears D50 drums)
    "z_lip_top": 15.2,       # Top of rolled-lip capture pocket (4.7 mm tall)
    "z_hook_top": 16.8,      # Top of ~43-deg inward retention hook transition
    "z_side_low": 19.0,      # Lowered mid-side rim (sling eyelet clearance)
    "z_rear_rim": 22.2,      # Rear corner boss shoulder height
    "z_front_rim": 23.0,     # Front wraparound collar height

    # Flared funnel bottom mouth (at Z = 0): bold front/side flare, slim rear
    "mouth_x": 47.5,         # X in [-20.0, +27.5] (+8.7 mm front, +1.2 mm rear)
    "mouth_y": 38.4,         # Y in [-19.2, +19.2] (+6.9 mm per side)
    "mouth_r": 6.0,          # Bottom catch mouth corner radius
    "mouth_x_off": 3.75,     # Shifts flare forward so rear stays compact

    # Outer body shell loft (compact vertical rear face at X ≈ -23.4 mm)
    "outer_bot_x": 55.2,     # X in [-23.4, +31.8]
    "outer_bot_y": 45.4,     # Y in [-22.7, +22.7]
    "outer_bot_r": 7.5,
    "outer_bot_x_off": 4.2,

    "outer_mid_x": 50.0,     # X in [-23.6, +26.4]
    "outer_mid_y": 38.2,     # Y in [-19.1, +19.1]
    "outer_mid_r": 5.8,
    "outer_mid_x_off": 1.4,

    "outer_top_x": 47.6,     # X in [-23.4, +24.2]
    "outer_top_y": 34.8,     # Y in [-17.4, +17.4]
    "outer_top_r": 4.8,
    "outer_top_x_off": 0.4,

    # Compact, high, forward-tucked twin rear M3 clamping bosses (-X corners)
    "boss_x": -23.0,         # M3 shaft X in [-24.5, -21.5], clears paddle behind it
    "boss_z": 18.0,          # High up beneath mag catch housing
    "boss_r": 4.25,          # Ø 8.5 mm boss (rear tangent -27.25 mm; beefy walls)
    "boss_y_outer": 17.4,    # Outer Y extent (±17.4 mm = 34.8 mm flush w/ collar)

    # Two-stage rear split & unobstructed paddle magazine release window
    "paddle_gap_y": 15.0,    # Upper open window width (Y in [-7.5, +7.5])
    "split_gap": 2.0,        # Full-height clamp slot width (Y in [-1.0, +1.0])

    # M3 hardware (1x M3 x 30 mm T10 Torx/SHCS + 1x M3 DIN 985 nyloc nut)
    "m3_hole_d": 3.4,        # M3 through-bore clearance diameter
    "m3_cbore_d": 6.0,       # Left (+Y) circular screw head counterbore
    "m3_cbore_depth": 3.8,   # Counterbore depth from Y = +17.4 to +13.6
    "m3_nut_af": 5.75,       # Right (-Y) M3 hex locknut pocket across-flats
    "m3_nut_depth": 4.6,     # Hex pocket depth from Y = -17.4 to -12.8

    # Front weld-seam relief notch
    "front_notch_r": 3.0,    # Centered semicircular notch radius
}


def build_magwell(p=PARAMS):
    """Build the monolithic split-clamp flared HK MP5 magwell (v2 compact rear)."""
    z_seat = p["z_seat"]
    z_lip_top = p["z_lip_top"]
    z_hook_top = p["z_hook_top"]
    z_side_low = p["z_side_low"]
    z_rear_rim = p["z_rear_rim"]
    z_front_rim = p["z_front_rim"]

    boss_x = p["boss_x"]
    boss_z = p["boss_z"]
    boss_r = p["boss_r"]
    boss_y_outer = p["boss_y_outer"]
    boss_span_y = 2.0 * boss_y_outer

    with BuildPart() as mw:
        # ---------------------------------------------------------------------
        # 1. Outer Body Shell (2-stage loft: steep front/side flare, slim rear)
        #    All exterior walls lean inward or stay vertical -> zero overhang.
        # ---------------------------------------------------------------------
        with BuildSketch(Plane.XY.offset(0.0)) as sk_ob:
            with Locations((p["outer_bot_x_off"], 0.0)):
                RectangleRounded(p["outer_bot_x"], p["outer_bot_y"], p["outer_bot_r"])
        with BuildSketch(Plane.XY.offset(z_seat)) as sk_om:
            with Locations((p["outer_mid_x_off"], 0.0)):
                RectangleRounded(p["outer_mid_x"], p["outer_mid_y"], p["outer_mid_r"])
        loft([sk_ob.sketch, sk_om.sketch])

        with BuildSketch(Plane.XY.offset(z_seat)) as sk_om2:
            with Locations((p["outer_mid_x_off"], 0.0)):
                RectangleRounded(p["outer_mid_x"], p["outer_mid_y"], p["outer_mid_r"])
        with BuildSketch(Plane.XY.offset(z_front_rim)) as sk_ot:
            with Locations((p["outer_top_x_off"], 0.0)):
                RectangleRounded(p["outer_top_x"], p["outer_top_y"], p["outer_top_r"])
        loft([sk_om2.sketch, sk_ot.sketch])

        # ---------------------------------------------------------------------
        # 2. Compact Rear M3 Clamping Bosses (-X) with 45-deg Underside Gussets
        #    Gussets merge smoothly into the -23.4 mm rear wall above Z = 11.2
        #    so nothing protrudes behind the skirt in the paddle-swing zone.
        # ---------------------------------------------------------------------
        inv_sqrt2 = 1.0 / math.sqrt(2.0)
        bx_45 = boss_x - boss_r * inv_sqrt2
        bz_45 = boss_z - boss_r * inv_sqrt2
        gusset_z_bot = 11.2
        gusset_x_bot = bx_45 + (bz_45 - gusset_z_bot)  # exact 45-deg slope inward

        with BuildSketch(Plane.XZ.offset(-boss_y_outer)) as sk_boss_cyl:
            with Locations((boss_x, boss_z)):
                Circle(boss_r)
        extrude(sk_boss_cyl.sketch, amount=boss_span_y)

        with BuildSketch(Plane.XZ.offset(-boss_y_outer)) as sk_boss_gusset:
            Polygon(
                (bx_45, bz_45),
                (gusset_x_bot, gusset_z_bot),
                (-19.5, gusset_z_bot),
                (-19.5, boss_z + boss_r),
                (boss_x, boss_z + boss_r),
                (boss_x, boss_z),
            )
        extrude(sk_boss_gusset.sketch, amount=boss_span_y)

        # ---------------------------------------------------------------------
        # 3. Interior Cavity Cuts (0.04 mm overlaps prevent coplanar OCCT errors)
        # ---------------------------------------------------------------------
        # 3a. 4-sided flared funnel (bold front/side ramps, slim steep rear)
        with BuildSketch(Plane.XY.offset(-0.2)) as sk_fn_bot:
            with Locations((p["mouth_x_off"], 0.0)):
                RectangleRounded(p["mouth_x"], p["mouth_y"], p["mouth_r"])
        with BuildSketch(Plane.XY.offset(z_seat + 0.04)) as sk_fn_top:
            RectangleRounded(p["throat_x"], p["throat_y"], p["throat_r"])
        loft([sk_fn_bot.sketch, sk_fn_top.sketch], mode=Mode.SUBTRACT)

        # 3b. Rolled steel lip capture pocket (Z = z_seat -> z_lip_top)
        with BuildSketch(Plane.XY.offset(z_seat)) as sk_lip:
            RectangleRounded(p["recv_lip_x"], p["recv_lip_y"], p["recv_lip_r"])
        extrude(sk_lip.sketch, amount=(z_lip_top - z_seat) + 0.04, mode=Mode.SUBTRACT)

        # 3c. Support-free ~43-deg inward upper retention hook ramp
        with BuildSketch(Plane.XY.offset(z_lip_top)) as sk_hk0:
            RectangleRounded(p["recv_lip_x"], p["recv_lip_y"], p["recv_lip_r"])
        with BuildSketch(Plane.XY.offset(z_hook_top + 0.04)) as sk_hk1:
            RectangleRounded(p["recv_body_x"], p["recv_body_y"], p["recv_body_r"])
        loft([sk_hk0.sketch, sk_hk1.sketch], mode=Mode.SUBTRACT)

        # 3d. Upper receiver clamping collar above rolled steel lip
        with BuildSketch(Plane.XY.offset(z_hook_top)) as sk_rb:
            RectangleRounded(p["recv_body_x"], p["recv_body_y"], p["recv_body_r"])
        extrude(sk_rb.sketch, amount=10.0, mode=Mode.SUBTRACT)

        # ---------------------------------------------------------------------
        # 4. Top Rim Sculpting (Bilateral Stepped Side Rims + Rear Shoulder +
        #    Centered Front Weld-Seam Relief Notch)
        # ---------------------------------------------------------------------
        # 4a. Bilateral mid-side step-down (sling eyelet clearance, 45-deg ramps)
        with BuildSketch(Plane.XZ.offset(-26.0)) as sk_side_step:
            Polygon(
                (-11.0, z_side_low),
                (10.5, z_side_low),
                (14.5, z_side_low + 4.0),
                (14.5, z_front_rim + 6.0),
                (-15.0, z_front_rim + 6.0),
                (-15.0, z_side_low + 4.0),
            )
        extrude(sk_side_step.sketch, amount=52.0, mode=Mode.SUBTRACT)

        # 4b. Rear shoulder cap at Z = 22.2 (blends cleanly with Z = 22.25 bosses)
        with BuildSketch(Plane.XZ.offset(-26.0)) as sk_rear_cap:
            Polygon(
                (-32.0, z_rear_rim),
                (-13.0, z_rear_rim),
                (-13.0, z_front_rim + 6.0),
                (-32.0, z_front_rim + 6.0),
            )
        extrude(sk_rear_cap.sketch, amount=52.0, mode=Mode.SUBTRACT)

        # 4c. Centered front weld-seam relief notch (top of +X lip)
        with BuildSketch(Plane.YZ.offset(16.0)) as sk_notch:
            with Locations((0.0, z_front_rim + 0.3)):
                Circle(p["front_notch_r"])
        extrude(sk_notch.sketch, amount=12.0, mode=Mode.SUBTRACT)

        # ---------------------------------------------------------------------
        # 5. Two-Stage Rear Split & Paddle Mag Release Clearance (-X)
        # ---------------------------------------------------------------------
        paddle_half = p["paddle_gap_y"] / 2.0
        # 5a. Wide upper paddle/catch-housing window (Z >= z_seat)
        with BuildSketch(Plane.XY.offset(z_seat)) as sk_paddle:
            with Locations((-24.75, 0.0)):
                Rectangle(14.5, p["paddle_gap_y"])
        extrude(sk_paddle.sketch, amount=18.0, mode=Mode.SUBTRACT)

        # Gentle rear paddle-swing bevel below the bolt window (upward-facing)
        with BuildSketch(Plane.XZ.offset(-paddle_half)) as sk_paddle_bevel:
            Polygon(
                (-21.8, z_seat + 0.2),
                (-25.0, z_seat + 0.2),
                (-25.0, 8.8),
                (-24.2, 8.8),
            )
        extrude(sk_paddle_bevel.sketch, amount=p["paddle_gap_y"], mode=Mode.SUBTRACT)

        # 5b. Narrow full-height clamp split slot down through Z = 0 funnel rim
        with BuildSketch(Plane.XY.offset(-1.0)) as sk_split:
            with Locations((-24.75, 0.0)):
                Rectangle(14.5, p["split_gap"])
        extrude(sk_split.sketch, amount=30.0, mode=Mode.SUBTRACT)

        # ---------------------------------------------------------------------
        # 6. M3 Hardware Features along Y axis at (boss_x, boss_z)
        #    +Y (left boss)  = circular screw-head counterbore (T10 Torx / SHCS)
        #    -Y (right boss) = captive DIN 985 M3 hex locknut pocket
        # ---------------------------------------------------------------------
        with BuildSketch(Plane.XZ.offset(-(boss_y_outer + 1.0))) as sk_bolt:
            with Locations((boss_x, boss_z)):
                Circle(p["m3_hole_d"] / 2.0)
        extrude(sk_bolt.sketch, amount=boss_span_y + 2.0, mode=Mode.SUBTRACT)

        left_cb_plane = Plane(
            origin=(boss_x, boss_y_outer + 1.0, boss_z),
            x_dir=(-1, 0, 0),
            z_dir=(0, -1, 0),
        )
        with BuildSketch(left_cb_plane) as sk_cb:
            Circle(p["m3_cbore_d"] / 2.0)
        extrude(sk_cb.sketch, amount=p["m3_cbore_depth"] + 1.0, mode=Mode.SUBTRACT)

        # Vertex pointing +Z for clean support-free bridging across top of pocket
        nut_radius = p["m3_nut_af"] / math.sqrt(3.0)
        right_nut_plane = Plane(
            origin=(boss_x, -boss_y_outer - 1.0, boss_z),
            x_dir=(1, 0, 0),
            z_dir=(0, 1, 0),
        )
        with BuildSketch(right_nut_plane) as sk_nut:
            RegularPolygon(radius=nut_radius, side_count=6, rotation=30.0)
        extrude(sk_nut.sketch, amount=p["m3_nut_depth"] + 1.0, mode=Mode.SUBTRACT)

        # ---------------------------------------------------------------------
        # 7. Exterior Trapezoidal Styling Facets on Both Side Walls (±Y)
        #    0.85 mm recess tilted parallel to the lower flare wall
        # ---------------------------------------------------------------------
        slope_dy_dz = (p["outer_mid_y"] - p["outer_bot_y"]) / (2.0 * z_seat)  # -0.3429
        wall_ang_deg = math.degrees(math.atan(-slope_dy_dz))                   # 18.92 deg
        facet_depth = 0.85
        for side in (-1.0, 1.0):
            z_ref = 5.6
            y_surf = p["outer_bot_y"] / 2.0 + slope_dy_dz * z_ref
            ang = math.radians(wall_ang_deg)
            ny = math.cos(ang)
            nz = math.sin(ang)
            if side > 0:
                p_origin = (2.5, y_surf + 0.5 * ny, z_ref + 0.5 * nz)
                facet_plane = Plane(
                    origin=p_origin,
                    x_dir=(1.0, 0.0, 0.0),
                    z_dir=(0.0, ny, nz),
                )
            else:
                p_origin = (2.5, -(y_surf + 0.5 * ny), z_ref + 0.5 * nz)
                facet_plane = Plane(
                    origin=p_origin,
                    x_dir=(-1.0, 0.0, 0.0),
                    z_dir=(0.0, -ny, nz),
                )
            with BuildSketch(facet_plane) as sk_facet:
                Polygon(
                    (-11.0, -2.2),
                    (14.5, -2.2),
                    (12.0, 2.2),
                    (-9.5, 2.2),
                )
            extrude(sk_facet.sketch, amount=-(facet_depth + 0.5), mode=Mode.SUBTRACT)

        # ---------------------------------------------------------------------
        # 8. Bottom Rim Chamfers (anti-elephant's-foot outer + smooth lead-in)
        # ---------------------------------------------------------------------
        bot_outer_edges = [
            e for e in mw.edges()
            if abs(e.center().Z) < 0.05
            and e.bounding_box().size.Z < 0.1
            and not (abs(e.center().Y) < 1.2 and e.center().X < -19.0)
            and (
                abs(e.center().Y) > 21.0
                or e.center().X > 29.5
                or e.center().X < -22.2
            )
        ]
        if bot_outer_edges:
            try:
                chamfer(bot_outer_edges, length=0.7)
            except Exception as exc:
                print(f"Note: skipped partial bottom outer chamfer ({exc})")

        bot_inner_edges = [
            e for e in mw.edges()
            if abs(e.center().Z) < 0.05
            and e.bounding_box().size.Z < 0.1
            and not (abs(e.center().Y) < 2.2 and e.center().X < -18.5)
            and (
                (17.0 < abs(e.center().Y) < 20.4)
                or (25.5 < e.center().X < 28.8)
                or (-21.5 < e.center().X < -19.2)
            )
        ]
        if bot_inner_edges:
            try:
                chamfer(bot_inner_edges, length=0.5)
            except Exception as exc:
                print(f"Note: skipped partial bottom inner chamfer ({exc})")

    return mw.part


def build_reference_mp5_assembly(p=PARAMS):
    """
    Build simplified representative HK MP5 stamped steel magwell skirt,
    welded magazine catch housing, trigger-housing front push-pin shelf,
    sling eyelet, paddle release lever (positioned BEHIND the M3 bolt as on
    the real firearm), and M3 x 30 mm hardware for visual fit verification.
    """
    steel_in_x = 36.5
    steel_in_y = 23.5
    steel_in_r = 2.2
    steel_out_x = 38.9
    steel_out_y = 25.9
    steel_out_r = 3.0
    lip_out_x = 41.9
    lip_out_y = 28.9
    lip_out_r = 3.8

    z_seat = p["z_seat"]
    z_lip_top = p["z_lip_top"]

    with BuildPart() as steel:
        # Lower flared rolled rim (sits inside the capture pocket at Z = z_seat)
        with BuildSketch(Plane.XY.offset(z_seat + 0.15)) as sk_sl0:
            RectangleRounded(lip_out_x, lip_out_y, lip_out_r)
        with BuildSketch(Plane.XY.offset(z_lip_top - 0.15)) as sk_sl1:
            RectangleRounded(steel_out_x, steel_out_y, steel_out_r)
        loft([sk_sl0.sketch, sk_sl1.sketch])

        # Upper straight stamped steel magwell tube
        with BuildSketch(Plane.XY.offset(z_lip_top - 0.2)) as sk_st:
            RectangleRounded(steel_out_x, steel_out_y, steel_out_r)
        extrude(sk_st.sketch, amount=32.0)

        # Hollow steel interior magazine chute
        with BuildSketch(Plane.XY.offset(z_seat - 0.5)) as sk_sin:
            RectangleRounded(steel_in_x, steel_in_y, steel_in_r)
        extrude(sk_sin.sketch, amount=39.0, mode=Mode.SUBTRACT)

        # Left-side (+Y) stamped sling eyelet block clearing lowered stepped rim
        with BuildSketch(Plane.XY.offset(20.8)) as sk_sling:
            with Locations((2.0, steel_out_y / 2.0 + 2.8)):
                RectangleRounded(12.0, 5.6, 2.0)
        extrude(sk_sling.sketch, amount=10.5)
        with BuildSketch(Plane.YZ.offset(-3.0)) as sk_sl_hole:
            with Locations((steel_out_y / 2.0 + 2.8, 26.0)):
                Circle(2.2)
        extrude(sk_sl_hole.sketch, amount=10.0, mode=Mode.SUBTRACT)

        # Welded steel magazine catch housing above M3 bolt (X in [-28.5, -19.45])
        with BuildSketch(Plane.XY.offset(21.6)) as sk_ch:
            with Locations((-23.975, 0.0)):
                RectangleRounded(9.05, 12.4, 1.5)
        extrude(sk_ch.sketch, amount=11.4)

    # Trigger housing front push-pin shelf (X in [-36.0, -28.0], clears boss -27.25)
    with BuildPart() as lower_shelf:
        with BuildSketch(Plane.XY.offset(21.8)) as sk_ls:
            with Locations((-32.0, 0.0)):
                RectangleRounded(8.0, 27.0, 3.0)
        extrude(sk_ls.sketch, amount=11.7)

    # Paddle magazine release lever hanging COMPLETELY BEHIND (-X) the M3 bolt
    # (rear of Ø3.0 bolt is -24.5 mm; paddle front face rests at -26.4 to -26.6 mm)
    with BuildPart() as paddle:
        with BuildSketch(Plane.XZ.offset(-4.2)) as sk_pad:
            Polygon(
                (-26.4, 22.2),
                (-28.3, 22.2),
                (-28.5, 11.0),
                (-29.3, 6.2),
                (-27.4, 6.0),
                (-26.6, 11.0),
            )
        extrude(sk_pad.sketch, amount=8.4)

    # M3 x 30 mm screw (head on left +Y boss, shaft bridging tucked behind steel wall)
    with BuildPart() as bolt:
        bolt_plane = Plane(
            origin=(p["boss_x"], p["boss_y_outer"] - p["m3_cbore_depth"] + 3.0, p["boss_z"]),
            x_dir=(-1, 0, 0),
            z_dir=(0, -1, 0),
        )
        with BuildSketch(bolt_plane) as sk_head:
            Circle(2.75)
        extrude(sk_head.sketch, amount=3.0)

        shaft_plane = Plane(
            origin=(p["boss_x"], p["boss_y_outer"] - p["m3_cbore_depth"], p["boss_z"]),
            x_dir=(-1, 0, 0),
            z_dir=(0, -1, 0),
        )
        with BuildSketch(shaft_plane) as sk_shaft:
            Circle(1.5)
        extrude(sk_shaft.sketch, amount=30.0)

    # M3 DIN 985 nyloc locknut seated in right (-Y) captive hex pocket
    with BuildPart() as nut:
        nut_plane = Plane(
            origin=(p["boss_x"], -p["boss_y_outer"] + p["m3_nut_depth"] - 4.0, p["boss_z"]),
            x_dir=(1, 0, 0),
            z_dir=(0, 1, 0),
        )
        with BuildSketch(nut_plane) as sk_n:
            RegularPolygon(radius=5.5 / math.sqrt(3.0), side_count=6, rotation=30.0)
        extrude(sk_n.sketch, amount=4.0)
        with BuildSketch(nut_plane) as sk_nh:
            Circle(1.5)
        extrude(sk_nh.sketch, amount=4.2, mode=Mode.SUBTRACT)

    return steel.part, lower_shelf.part, paddle.part, bolt.part, nut.part


def write_clean_3mf(part, out_3mf_path):
    """Export build123d part to a standards-compliant 3MF file (millimeters)."""
    mesher = Mesher(unit=Unit.MM)
    part.label = "HK_MP5_Flared_Magwell"
    mesher.add_shape(part)
    mesher.add_meta_data(
        name_space="http://schemas.microsoft.com/3dmanufacturing/core/2015/02",
        name="Title",
        value="HK MP5 / SP5 / AP5 Flared Magwell (Split-Clamp M3)",
        metadata_type="xs:string",
        must_preserve=False,
    )
    mesher.add_meta_data(
        name_space="http://schemas.microsoft.com/3dmanufacturing/core/2015/02",
        name="Description",
        value=(
            "1-piece support-free flared magwell for HK MP5 / SP5 / SP5K / Zenith / "
            "MKE AP5 / MAC 5 / POF-5 / PTR 9x19mm stamped steel receivers. Hooks "
            "over the factory rolled bottom rim with a 43-deg internal ramp, "
            "bilateral stepped sling-eyelet clearance rims, front weld-seam relief "
            "notch, unobstructed rear paddle-release cutout, and rear M3 x 30 mm "
            "split clamp (left counterbore + right captive DIN 985 hex locknut)."
        ),
        metadata_type="xs:string",
        must_preserve=False,
    )
    mesher.write(out_3mf_path)


def _rasterize_multi(items, elev_deg, azim_deg, width=680, height=580, clip_y_lt=None):
    """
    Fast pure-NumPy Z-buffered orthographic triangle rasterizer supporting
    multiple colored meshes and optional longitudinal half-section clipping.
    items: list of (verts, faces, normals, rgb_tuple)
    """
    import numpy as np

    elev = math.radians(elev_deg)
    azim = math.radians(azim_deg)
    cam_dir = np.array([
        math.cos(elev) * math.cos(azim),
        math.cos(elev) * math.sin(azim),
        math.sin(elev),
    ])
    world_up = np.array([0.0, 0.0, 1.0])
    if abs(np.dot(cam_dir, world_up)) > 0.98:
        world_up = np.array([0.0, 1.0, 0.0])
    right = np.cross(world_up, cam_dir)
    right /= np.linalg.norm(right)
    up = np.cross(cam_dir, right)
    up /= np.linalg.norm(up)

    all_v = np.vstack([it[0] for it in items])
    center = (all_v.min(axis=0) + all_v.max(axis=0)) * 0.5
    v_all_c = all_v - center
    u_all = v_all_c @ right
    v_all = v_all_c @ up
    span = max(u_all.max() - u_all.min(), v_all.max() - v_all.min()) * 1.18
    scale = min(width, height) / span

    l_key = right * 0.45 + up * 0.55 + cam_dir * 0.70
    l_key /= np.linalg.norm(l_key)
    l_fill = -right * 0.60 + up * 0.30 + cam_dir * 0.50
    l_fill /= np.linalg.norm(l_fill)

    img = np.full((height, width, 3), (20, 24, 31), dtype=np.uint8)
    zbuf = np.full((height, width), -1e9, dtype=np.float32)

    for verts, faces, normals, base_rgb in items:
        if clip_y_lt is not None:
            tri_cy = verts[faces, 1].mean(axis=1)
            keep = tri_cy < clip_y_lt
            faces = faces[keep]
            normals = normals[keep]
            if len(faces) == 0:
                continue

        v_c = verts - center
        u = v_c @ right
        v = v_c @ up
        d = v_c @ cam_dir

        if clip_y_lt is not None:
            # Render both sides on cutaway so cut interior looks solid & readable
            n_dot = normals @ cam_dir
            n_eff = np.where((n_dot < 0)[:, None], -normals, normals)
            f_vis = faces
            n_vis = n_eff
        else:
            vis = (normals @ cam_dir) > -0.02
            f_vis = faces[vis]
            n_vis = normals[vis]

        if len(f_vis) == 0:
            continue

        shade = (
            0.25
            + 0.60 * np.clip(n_vis @ l_key, 0.0, 1.0)
            + 0.24 * np.clip(n_vis @ l_fill, 0.0, 1.0)
        )
        rgb = np.array(base_rgb, dtype=np.float64)
        colors = np.clip(rgb[None, :] * (shade[:, None] * 1.42), 0, 255).astype(np.uint8)

        px = (u * scale + width * 0.5).astype(np.float32)
        py = (-v * scale + height * 0.5).astype(np.float32)
        pz = d.astype(np.float32)

        x0 = px[f_vis[:, 0]]; y0 = py[f_vis[:, 0]]; z0 = pz[f_vis[:, 0]]
        x1 = px[f_vis[:, 1]]; y1 = py[f_vis[:, 1]]; z1 = pz[f_vis[:, 1]]
        x2 = px[f_vis[:, 2]]; y2 = py[f_vis[:, 2]]; z2 = pz[f_vis[:, 2]]
        area = (x1 - x0) * (y2 - y0) - (y1 - y0) * (x2 - x0)

        for i in range(len(f_vis)):
            a = area[i]
            if abs(a) < 1e-4:
                continue
            min_x = max(0, int(math.floor(min(x0[i], x1[i], x2[i]))))
            max_x = min(width - 1, int(math.ceil(max(x0[i], x1[i], x2[i]))))
            min_y = max(0, int(math.floor(min(y0[i], y1[i], y2[i]))))
            max_y = min(height - 1, int(math.ceil(max(y0[i], y1[i], y2[i]))))
            if min_x > max_x or min_y > max_y:
                continue

            xs = np.arange(min_x, max_x + 1, dtype=np.float32)[None, :] + 0.5
            ys = np.arange(min_y, max_y + 1, dtype=np.float32)[:, None] + 0.5

            w0 = ((x1[i] - xs) * (y2[i] - ys) - (y1[i] - ys) * (x2[i] - xs)) / a
            w1 = ((x2[i] - xs) * (y0[i] - ys) - (y2[i] - ys) * (x0[i] - xs)) / a
            w2 = 1.0 - w0 - w1

            mask = (w0 >= -1e-4) & (w1 >= -1e-4) & (w2 >= -1e-4)
            if not np.any(mask):
                continue

            z_interp = w0 * z0[i] + w1 * z1[i] + w2 * z2[i]
            sub_z = zbuf[min_y : max_y + 1, min_x : max_x + 1]
            upd = mask & (z_interp > sub_z)
            if np.any(upd):
                sub_z[upd] = z_interp[upd]
                img[min_y : max_y + 1, min_x : max_x + 1][upd] = colors[i]

    return img


def _load_part_mesh(part, tmp_path):
    import numpy as np
    import trimesh

    export_stl(part, tmp_path, tolerance=0.02, angular_tolerance=0.05)
    mesh = trimesh.load(tmp_path)
    verts = np.asarray(mesh.vertices, dtype=np.float64)
    faces = np.asarray(mesh.faces, dtype=np.int64)
    v0, v1, v2 = verts[faces[:, 0]], verts[faces[:, 1]], verts[faces[:, 2]]
    normals = np.cross(v1 - v0, v2 - v0)
    normals /= np.maximum(np.linalg.norm(normals, axis=1, keepdims=True), 1e-12)
    return verts, faces, normals


def validate_and_render(part, out_3mf_path, standalone_png, installed_png, scratch_dir):
    import numpy as np
    import trimesh
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    # 1. Verify 3MF archive XML structure & unit
    with zipfile.ZipFile(out_3mf_path, "r") as zf:
        names = zf.namelist()
        print("3MF archive contents:", names)
        model_xml = [n for n in names if n.endswith(".model")][0]
        root = ET.fromstring(zf.read(model_xml))
        unit_attr = root.attrib.get("unit", "unknown")
        print(f"3MF model XML: {model_xml}, unit={unit_attr}")
        assert unit_attr == "millimeter", f"Unexpected 3MF unit: {unit_attr}"

    # 2. Load 3MF back with trimesh and verify manifold geometry
    loaded = trimesh.load(out_3mf_path)
    if isinstance(loaded, trimesh.Scene):
        mesh = trimesh.util.concatenate(list(loaded.geometry.values()))
    else:
        mesh = loaded

    bounds = mesh.bounds
    extents = mesh.extents
    vol_cm3 = mesh.volume / 1000.0
    parts = mesh.split(only_watertight=False)
    print(f"Mesh vertices: {len(mesh.vertices):,}, faces: {len(mesh.faces):,}")
    print(f"Connected components: {len(parts)}")
    print(f"Bounding box min: {np.round(bounds[0], 2)} mm")
    print(f"Bounding box max: {np.round(bounds[1], 2)} mm")
    print(f"Overall extents (X x Y x Z): {extents[0]:.2f} x {extents[1]:.2f} x {extents[2]:.2f} mm")
    print(f"Watertight: {mesh.is_watertight}")
    print(f"Winding consistent: {mesh.is_winding_consistent}")
    print(f"Volume: {vol_cm3:.2f} cm^3")

    est_pa12_solid = vol_cm3 * 1.02
    est_petgcf_solid = vol_cm3 * 1.25
    print(
        f"Estimated print weight (5 walls / 40% infill, ~0.82 solid factor): "
        f"PA12/Nylon ~{est_pa12_solid * 0.82:.1f} g | PETG-CF ~{est_petgcf_solid * 0.82:.1f} g "
        f"(100% solid: {est_pa12_solid:.1f} g / {est_petgcf_solid:.1f} g)"
    )

    # Check mouth area expansion ratio vs stock MP5 steel magwell opening
    stock_area = 36.5 * 23.5 - (4.0 - math.pi) * (2.2 ** 2)
    mouth_area = PARAMS["mouth_x"] * PARAMS["mouth_y"] - (4.0 - math.pi) * (PARAMS["mouth_r"] ** 2)
    print(f"Catch opening area: mouth {mouth_area:.1f} mm^2 vs stock {stock_area:.1f} mm^2 ({mouth_area / stock_area:.2f}x)")

    assert mesh.is_watertight, "ERROR: Mesh is not watertight!"
    assert mesh.is_winding_consistent, "ERROR: Mesh winding is not consistent!"
    assert abs(bounds[0][2]) < 0.05, f"ERROR: Model does not rest on Z=0 (min Z={bounds[0][2]})"
    assert len(parts) == 1, f"ERROR: Expected 1 connected body, found {len(parts)}!"

    # 3. Render standalone 4-panel preview
    os.makedirs(os.path.dirname(standalone_png), exist_ok=True)
    verts = np.asarray(mesh.vertices, dtype=np.float64)
    faces = np.asarray(mesh.faces, dtype=np.int64)
    v0, v1, v2 = verts[faces[:, 0]], verts[faces[:, 1]], verts[faces[:, 2]]
    normals = np.cross(v1 - v0, v2 - v0)
    normals /= np.maximum(np.linalg.norm(normals, axis=1, keepdims=True), 1e-12)

    polymer_rgb = (86.0, 100.0, 118.0)
    standalone_views = [
        ("Top-Rear-Left 3/4 (M3 Counterbore, Stepped Rim & Split Clamp)", 30, 140),
        ("Top-Front-Right 3/4 (Front Seam Notch & Captive M3 Hex Pocket)", 28, -38),
        ("Bottom-Up 3/4 (4-Sided Flared Funnel & Full-Height Rear Split)", -48, 138),
        ("Top-Down (Lip Capture Channel, Paddle Cutout & Boss Alignment)", 78, 155),
    ]
    fig, axes = plt.subplots(2, 2, figsize=(13, 11.2), dpi=150, facecolor="#14181f")
    for ax, (title, elev, azim) in zip(axes.flat, standalone_views):
        img = _rasterize_multi([(verts, faces, normals, polymer_rgb)], elev, azim, width=680, height=580)
        ax.imshow(img)
        ax.set_title(title, color="#e6edf3", fontsize=11, pad=8, fontweight="bold")
        ax.axis("off")
    plt.suptitle(
        "HK MP5 / SP5 / AP5 Flared Magwell (Split-Clamp M3 Design)",
        color="#ffffff",
        fontsize=14,
        fontweight="bold",
        y=0.98,
    )
    plt.tight_layout(rect=[0, 0, 1, 0.96])
    plt.savefig(standalone_png, dpi=150, facecolor="#14181f")
    plt.close(fig)
    print(f"Saved standalone render: {standalone_png}")

    # 4. Render installed-fit & longitudinal cutaway 4-panel preview
    steel_p, lower_shelf_p, paddle_p, bolt_p, nut_p = build_reference_mp5_assembly()
    steel_m = _load_part_mesh(steel_p, os.path.join(scratch_dir, "ref_steel.stl"))
    lower_m = _load_part_mesh(lower_shelf_p, os.path.join(scratch_dir, "ref_lower.stl"))
    paddle_m = _load_part_mesh(paddle_p, os.path.join(scratch_dir, "ref_paddle.stl"))
    bolt_m = _load_part_mesh(bolt_p, os.path.join(scratch_dir, "ref_bolt.stl"))
    nut_m = _load_part_mesh(nut_p, os.path.join(scratch_dir, "ref_nut.stl"))

    items_full = [
        (verts, faces, normals, (72.0, 84.0, 98.0)),                 # Magwell (slate polymer)
        (steel_m[0], steel_m[1], steel_m[2], (142.0, 148.0, 156.0)), # Stamped steel receiver + catch housing
        (lower_m[0], lower_m[1], lower_m[2], (52.0, 56.0, 62.0)),    # Trigger housing front shelf
        (paddle_m[0], paddle_m[1], paddle_m[2], (196.0, 118.0, 62.0)), # Paddle release (behind bolt!)
        (bolt_m[0], bolt_m[1], bolt_m[2], (208.0, 214.0, 222.0)),    # M3 x 30 screw
        (nut_m[0], nut_m[1], nut_m[2], (208.0, 214.0, 222.0)),       # M3 nyloc locknut
    ]

    # Build true solid CAD half-section (remove Y > 0) for Panel 4 cutaway
    with BuildPart() as half_cut_box:
        with BuildSketch(Plane.XY.offset(-15.0)):
            with Locations((0.0, 25.0)):
                Rectangle(120.0, 50.0)
        extrude(amount=80.0)
    cut_box = half_cut_box.part

    mw_cut = _load_part_mesh(part - cut_box, os.path.join(scratch_dir, "cut_mw.stl"))
    steel_cut = _load_part_mesh(steel_p - cut_box, os.path.join(scratch_dir, "cut_steel.stl"))
    lower_cut = _load_part_mesh(lower_shelf_p - cut_box, os.path.join(scratch_dir, "cut_lower.stl"))
    paddle_cut = _load_part_mesh(paddle_p - cut_box, os.path.join(scratch_dir, "cut_paddle.stl"))
    bolt_cut = _load_part_mesh(bolt_p - cut_box, os.path.join(scratch_dir, "cut_bolt.stl"))
    items_cut = [
        (mw_cut[0], mw_cut[1], mw_cut[2], (72.0, 84.0, 98.0)),
        (steel_cut[0], steel_cut[1], steel_cut[2], (142.0, 148.0, 156.0)),
        (lower_cut[0], lower_cut[1], lower_cut[2], (52.0, 56.0, 62.0)),
        (paddle_cut[0], paddle_cut[1], paddle_cut[2], (196.0, 118.0, 62.0)),
        (bolt_cut[0], bolt_cut[1], bolt_cut[2], (208.0, 214.0, 222.0)),
        (nut_m[0], nut_m[1], nut_m[2], (208.0, 214.0, 222.0)),
    ]

    fig, axes = plt.subplots(2, 2, figsize=(13, 11.2), dpi=150, facecolor="#14181f")
    fit_panels = [
        ("Left-Rear 3/4 Installed (Sling Eyelet & M3 Head Clearance)", 20, 130, items_full),
        ("Right-Rear 3/4 Installed (Hex Locknut & Paddle Behind Bolt)", 18, -132, items_full),
        ("Bottom-Rear 3/4 Installed (Funnel Mouth & Paddle Swing Gap)", -38, 142, items_full),
        ("Solid Y=0 Cutaway (Paddle Completely Behind M3 Bolt & Skirt)", 4, 90, items_cut),
    ]
    for ax, (title, elev, azim, scene_items) in zip(axes.flat, fit_panels):
        img = _rasterize_multi(scene_items, elev, azim, width=680, height=580)
        ax.imshow(img)
        ax.set_title(title, color="#e6edf3", fontsize=11, pad=8, fontweight="bold")
        ax.axis("off")

    plt.suptitle(
        "HK MP5 Flared Magwell — Reference Receiver Fit & Cutaway Check",
        color="#ffffff",
        fontsize=14,
        fontweight="bold",
        y=0.98,
    )
    plt.tight_layout(rect=[0, 0, 1, 0.96])
    plt.savefig(installed_png, dpi=150, facecolor="#14181f")
    plt.close(fig)
    print(f"Saved installed-fit render: {installed_png}")


if __name__ == "__main__":
    print("Building HK MP5 Flared Magwell CAD model...")
    part = build_magwell()

    out_dir = os.path.dirname(os.path.abspath(__file__))
    out_step = os.path.join(out_dir, "mp5_magwell.step")
    out_3mf = os.path.join(out_dir, "mp5_magwell.3mf")
    standalone_png = os.path.join(out_dir, "images", "mp5_magwell_standalone.png")
    installed_png = os.path.join(out_dir, "images", "mp5_magwell_installed_fit.png")
    scratch_dir = "/tmp/mp5_magwell_scratch"
    os.makedirs(scratch_dir, exist_ok=True)

    export_step(part, out_step)
    print(f"Exported STEP: {out_step}")

    write_clean_3mf(part, out_3mf)
    print(f"Exported 3MF:  {out_3mf}")

    validate_and_render(part, out_3mf, standalone_png, installed_png, scratch_dir)
    print("ALL CHECKS PASSED!")
