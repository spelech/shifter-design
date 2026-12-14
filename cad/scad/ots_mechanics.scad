// ============================================================================
// OFF-THE-SHELF (OTS) HARDWARE & PROTECTED INTERNAL 20-22 AWG WIRE HARNESSES
// ============================================================================

module wire_polyline(pts, d=2.15) {
    for (i = [0 : len(pts) - 2]) {
        if (norm(pts[i+1] - pts[i]) > 0.001)
            hull() {
                translate(pts[i])   sphere(d=d, $fn=14);
                translate(pts[i+1]) sphere(d=d, $fn=14);
            }
    }
}

function v_unit(v) = v / norm(v);

function bezier_pts(p0, p1, p2, p3, n=16) =
    [for (k = [0 : n]) let(t = k / n, u = 1 - t)
        u*u*u*p0 + 3*u*u*t*p1 + 3*u*t*t*p2 + t*t*t*p3];

function bezier5_pts(p0, p1, p2, p3, p4, n=22) =
    [for (k = [0 : n]) let(t = k / n, u = 1 - t)
        u*u*u*u*p0 + 4*u*u*u*t*p1 + 6*u*u*t*t*p2 + 4*u*t*t*t*p3 + t*t*t*t*p4];

function _corner_arc(a, b, c, r, n_arc, frac=0.46) =
    let(v1 = a - b, v2 = c - b,
        l1 = norm(v1), l2 = norm(v2),
        u1 = v1 / l1, u2 = v2 / l2,
        cphi = max(-0.999999, min(0.999999, u1 * u2)),
        phi = acos(cphi))
    phi > 177.5
        ? [b]
        : let(d_eff = min(r / tan(phi / 2), frac * min(l1, l2)),
              r_eff = d_eff * tan(phi / 2),
              t1 = b + d_eff * u1,
              t2 = b + d_eff * u2,
              bis = v_unit(u1 + u2),
              ctr = b + (r_eff / sin(phi / 2)) * bis,
              rv1 = t1 - ctr,
              rv2 = t2 - ctr,
              th = 180 - phi,
              sth = sin(th))
          [for (k = [0 : n_arc]) let(t = k / n_arc)
              ctr + (sin((1 - t) * th) * rv1 + sin(t * th) * rv2) / sth];

function fillet_path_3d(pts, r=5.9, n_arc=8) =
    len(pts) <= 2
        ? pts
        : let(fr = len(pts) == 3 ? 0.92 : 0.46)
          concat(
            [pts[0]],
            [for (i = [1 : len(pts) - 2], p = _corner_arc(pts[i-1], pts[i], pts[i+1], r, n_arc, fr)) p],
            [pts[len(pts) - 1]]
          );

module ots_simlab() {
    color([0.24, 0.27, 0.32])
    difference() {
        translate([-20.0, -88.0, -80.0])
            cube([40.0, 224.2, 80.0]);
        translate([-4.0, -89.0, -4.5])
            cube([8.0, 226.2, 4.6]);
        translate([-8.4, -89.0, -12.0])
            cube([16.8, 226.2, 7.55]);
        for (sx = [-1, 1], zz = [-20.0, -60.0]) {
            x_th = sx > 0 ? 15.5 : -20.1;
            x_cv = sx > 0 ? 8.0 : -15.55;
            translate([x_th, -89.0, zz - 4.0]) cube([4.6, 226.2, 8.0]);
            translate([x_cv, -89.0, zz - 8.4]) cube([7.55, 226.2, 16.8]);
        }
    }
}

module ots_tnuts() {
    color([0.82, 0.68, 0.28]) {
        for (ym = [rear_bolt_y, front_bolt_y]) {
            difference() {
                translate([-6.8, ym - 10.0, -8.8]) cube([13.6, 20.0, 4.3]);
                translate([0, ym, -10.0]) cylinder(d=6.8, h=6.0);
            }
        }
        for (sx = [-1, 1], zz = [-20.0, -60.0]) {
            xt = sx > 0 ? 11.2 : -15.5;
            difference() {
                translate([xt, -10.0, zz - 6.8]) cube([4.3, 20.0, 13.6]);
                translate([sx * 13.0, 0, zz]) rotate([0, 90, 0]) cylinder(d=6.8, h=8.0, center=true);
            }
        }
    }
}

module ots_pillars() {
    // Genuine `mcmaster_5537T951.step` aluminum plate (36 x 156 x 6.0 mm, solid #12) + 4x backside 7.8 x 5.0 x 2.10 mm Slot-8 tabs!
    color([0.82, 0.85, 0.90])
    for (sx = [-1, 1]) {
        xb = sx > 0 ? (20.0 - pillar_tab_d) : -20.0;
        translate([sx * 23.0, 0, 0])
            rotate([0, 90, 0])
            rotate([0, 0, 90])
            vendor_mcmaster_5537T951_plate();
        difference() {
            for (zh = [-60.0, -20.0, 20.0, 60.0]) {
                translate([xb, -3.90, zh - 2.50])
                    cube([pillar_tab_d, 7.80, 5.00]);
            }
            for (zh = [-60.0, -20.0, 20.0, 60.0]) {
                translate([sx * 21.95, 0, zh])
                    rotate([0, 90, 0])
                    cylinder(d=pillar_hole_d, h=10.5, center=true);
            }
        }
    }
}

module ots_detent_washers() {
    // Genuine `mcmaster_98023A114.step` #10 SAE Grade-8 washers (Ø12.70 OD x Ø5.59 ID x 0.914 mm)
    color([0.92, 0.74, 0.24])
    for (wa = [-pocket_deg, 0.0, pocket_deg]) {
        translate([0, 0, pivot_z])
            rotate([-wa, 0, 0])
            translate([0, 0, -r_det - 0.4572])
            rotate([90, 0, 0])
            vendor_mcmaster_98023A114();
    }
}

module ots_yoke() {
    // Genuine `mcmaster_47065T259.step` geometry: 7/8" (22.225 mm) x 4.00" (101.60 mm) x 3/16" (4.775 mm), 4x Ø6.53 mm holes
    color([0.62, 0.68, 0.76])
    translate([0, 0, spr_top0_z + spine_t / 2])
        vendor_mcmaster_47065T259();
}

module ots_ball_plunger(ang=0, dual_nut=false) {
    // Photo- & STEP-verified McMaster `3408A87` (`5/8"-11` w/ threadlocker, 24.99 mm full-thread body + 2.44 mm ball nose)
    // + Unmodified McMaster `94846A213.step` Grade-5 steel thin hex jam nut (`23.825 mm` AF x `9.830 mm` H) @ `Z = 20.20..30.03 mm` (100% engaged!)
    // + Optional 2nd `94846A213` lower external jam nut @ `Z = 8.37..18.20 mm` (clamps `Z = 18.20..20.20` CF-PLA flange!).
    zb = ball_local_z(ang);
    color([0.76, 0.72, 0.58])
        translate([0, 0, 5.35])
        vendor_3408A125_body();
    color([0.85, 0.68, 0.22]) {
        translate([0, 0, 21.05]) vendor_94846A213_nut();
        if (dual_nut) translate([0, 0, 9.20]) vendor_94846A213_nut();
    }
    color([0.96, 0.98, 1.00])
        translate([0, 0, zb])
        sphere(d=ball_d, $fn=36);
}

module ots_couplings() {
    // 2x Genuine `mcmaster_50785K92.step`: Machined Brass 1/4" NPTF Hex Couplings (`16.51 mm` AF x `22.35 mm` L)
    color([0.85, 0.68, 0.22])
    for (zc = [cpl_bot_z0, cpl_top_z0]) {
        translate([0, 0, zc + cpl_len / 2])
            rotate([0, 0, 90])
            vendor_mcmaster_50785K92();
    }
}

module ots_spring_pins() {
    // 2x Genuine `mcmaster_91259A617.step`: Black-Oxide Alloy Steel Shoulder Screws (`3/8"` Shoulder x `3/8"` L, `28.58 mm` OAL)
    color([0.20, 0.22, 0.26])
    for (sy = [-1, 1]) {
        translate([0, sy * spr_y, pin_z_bot + 6.35])
            rotate([180, 0, 0])
            vendor_mcmaster_91259A617();
    }
}

module ots_stick() {
    // Genuine `mcmaster_4830K138.step`: 1/4" NPT x 6" 304 Stainless Pipe Shaft
    color([0.88, 0.91, 0.95])
    translate([0, 0, shaft_z0 + shaft_len / 2])
        rotate([0, 90, 0])
        vendor_mcmaster_4830K138();
}

