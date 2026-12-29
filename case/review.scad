// Flat one-piece enclosure concept. Coordinates follow switch-centers.csv (mm).
// Provisional PCB stack, connector and hardware dimensions.
$fn = 48;
pcb_min = [-3, -24];
pcb_max = [231.6, 82.2];
fit = 0.55;
wall = 2.6;
floor = 2.6;
pcb_under = 11.2;
pcb_thickness = 1.6;
lip = 18;
chamfer = 0.8;
corner = 3.2;
mounts = [[3.5,-18],[225.1,-18],[3.5,78],[225.1,78]];
washer_compressed = 0.45;
collar_diameter = 4.2;
insert_bore = 3.2;
insert_depth = 3.4;
boss_diameter = 7;

usb_x = 114.5;
usb_z = 14.6;
usb_window = [10, 5];
usb_boot_window = [16, 8];
usb_wall_web = 0.9;
usb_face_overhang = 0.65;  // Required location target, not a verified PCB measurement.
plug_reach_study = 6.65;
min_usb_engagement = 5.5;

power_x = 219;
power_z = 8.5;
reset_xy = [83, -9.5];
battery_xy = [153,-22.5];
battery_wh = [54,34];

inside_lo = [for (d = [0:1]) pcb_min[d]-fit];
inside_hi = [for (d = [0:1]) pcb_max[d]+fit];
outside_lo = [for (d = [0:1]) inside_lo[d]-wall];
outside_hi = [for (d = [0:1]) inside_hi[d]+wall];
usb_face_y = pcb_min[1]-usb_face_overhang;
usb_boot_stop_y = outside_lo[1]+wall-usb_wall_web;
usb_recess = usb_face_y-usb_boot_stop_y;
nominal_engagement = plug_reach_study-usb_recess;
eps = 0.03;

module rounded_profile(lo, hi, r) {
    hull()
        for (x = [lo[0]+r, hi[0]-r], y = [lo[1]+r, hi[1]-r])
            translate([x,y]) circle(r=r);
}

module outer_skin() {
    linear_extrude(lip-chamfer+eps)
        rounded_profile(outside_lo, outside_hi, corner);
    hull() {
        translate([0,0,lip-chamfer-eps])
            linear_extrude(eps) rounded_profile(outside_lo, outside_hi, corner);
        translate([0,0,lip-eps])
            linear_extrude(eps)
                rounded_profile(outside_lo+[chamfer,chamfer],
                                outside_hi-[chamfer,chamfer],corner-chamfer);
    }
}

module tray() {
    difference() {
        union() {
            outer_skin();
            // Integral rear wall rise keeps material over the stepped USB-C port.
            translate([usb_x-12, outside_lo[1], floor])
                cube([24, wall+0.1, 20.5-floor]);
        }
        translate([0,0,floor])
            linear_extrude(22) rounded_profile(inside_lo, inside_hi, 0.6);
        translate([usb_x-usb_window[0]/2, outside_lo[1]-eps, usb_z-usb_window[1]/2])
            cube([usb_window[0], wall+2*eps, usb_window[1]]);
        translate([usb_x-usb_boot_window[0]/2, outside_lo[1]-eps, usb_z-usb_boot_window[1]/2])
            cube([usb_boot_window[0], wall-usb_wall_web+eps, usb_boot_window[1]]);
        // The selected slide switch should protrude directly through this opening.
        translate([power_x-4, outside_lo[1]-eps, power_z-1.35])
            cube([8, wall+2*eps, 2.7]);
        translate([reset_xy[0],reset_xy[1],-eps]) {
            cylinder(h=floor+2*eps,d=3.2);
            cylinder(h=0.85,d1=4.8,d2=3.2);
        }
    }
}

module boss(cx,cy) {
    seat = pcb_under-washer_compressed;
    translate([cx,cy,0])
        difference() {
            union() {
                translate([0,0,floor-eps]) cylinder(h=seat-floor+eps,d=boss_diameter);
                // Integral collar sets the final PCB height and limits washer compression.
                translate([0,0,seat-eps])
                    cylinder(h=washer_compressed+eps,d=collar_diameter);
            }
            translate([0,0,pcb_under-insert_depth])
                cylinder(h=insert_depth+eps,d=insert_bore);
        }
}

module case_study() {
    assert(usb_recess >= 0 && nominal_engagement >= min_usb_engagement);
    assert(insert_bore < collar_diameter && collar_diameter < boss_diameter);
    assert(pcb_under-insert_depth > floor);
    union() {
        tray();
        for (p = mounts) boss(p[0],p[1]);
    }
}

show_interfaces = false;
color([0.31,0.38,0.42]) case_study();
if (show_interfaces) {
    // Non-solid guides are excluded from STL export.
    %translate([pcb_min[0],pcb_min[1],pcb_under])
        cube([pcb_max[0]-pcb_min[0],pcb_max[1]-pcb_min[1],pcb_thickness]);
    %translate([battery_xy[0],battery_xy[1],floor+0.5])
        cube([battery_wh[0],battery_wh[1],5.5]);
}

echo(case_width=outside_hi[0]-outside_lo[0], case_depth=outside_hi[1]-outside_lo[1],
     typing_angle=0, floor=floor, usb_recess=usb_recess, usb_engagement_study=nominal_engagement);
