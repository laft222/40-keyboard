// Enclosure concept. Coordinates follow switch-centers.csv (mm).
// Preview geometry uses provisional stack heights and hardware envelopes.
$fn = 48;
pcb_min = [-3, -24];
pcb_max = [231.6, 82.2];
fit = 0.55;
wall = 2.6;
floor = 2.6;
pcb_under = 11.2;
pcb_thickness = 1.6;
lip_choices = [13.5, 16, 18];
lip_index = 2;
lip = lip_choices[lip_index];
slope_degrees = 5;
front_floor_lift = 1.2;
underside = "feet"; // "feet" or "wedge" study
edge_finish = "chamfer"; // "round", "chamfer", or "square"
edge_size = 0.8;
corner = 3.2;
mounts = [[3.5,-18],[225.1,-18],[3.5,78],[225.1,78]];
usb_x = 114.5;
usb_z = 14.6;
usb_window = [10, 5];
usb_boot_window = [16, 8];
usb_wall_web = 0.9;
power_x = 219;
power_z = 8.5;
reset_xy = [83, -9.5];
battery_xy = [153,-18];
battery_wh = [54,34];

inside_lo = [for (d = [0:1]) pcb_min[d]-fit];
inside_hi = [for (d = [0:1]) pcb_max[d]+fit];
outside_lo = [for (d = [0:1]) inside_lo[d]-wall];
outside_hi = [for (d = [0:1]) inside_hi[d]+wall];
case_length = outside_hi[1]-outside_lo[1];
foot_lift = case_length*sin(slope_degrees);
z_shift = front_floor_lift + outside_hi[1]*sin(slope_degrees);
eps = 0.03;

module rounded_profile(lo, hi, r) {
    hull()
        for (x = [lo[0]+r, hi[0]-r], y = [lo[1]+r, hi[1]-r])
            translate([x,y]) circle(r=r);
}

module outer_skin() {
    if (edge_finish == "square") {
        linear_extrude(lip) rounded_profile(outside_lo, outside_hi, corner);
    } else {
        linear_extrude(lip-edge_size+eps)
            rounded_profile(outside_lo, outside_hi, corner);
        profile_steps = edge_finish == "round" ? 6 : 1;
        for (i = [0:profile_steps-1]) {
            hull()
                for (j = [i:i+1]) {
                    a = 90*j/profile_steps;
                    inset = edge_finish == "round" ? edge_size*(1-cos(a)) : edge_size*j/profile_steps;
                    z = edge_finish == "round" ? lip-edge_size+edge_size*sin(a) : lip-edge_size+edge_size*j/profile_steps;
                    translate([0,0,z-eps]) linear_extrude(eps)
                        rounded_profile(outside_lo+[inset,inset],outside_hi-[inset,inset],corner-inset);
                }
        }
    }
}

module tray() {
    difference() {
        union() {
            outer_skin();
            // Local rear wall above the low rim for the USB-C window.
            translate([usb_x-12, outside_lo[1], floor])
                cube([24, wall+0.1, 21-floor]);
        }
        translate([0,0,floor])
            linear_extrude(22) rounded_profile(inside_lo, inside_hi, 0.6);
        translate([usb_x-usb_window[0]/2, outside_lo[1]-eps, usb_z-usb_window[1]/2])
            cube([usb_window[0], wall+2*eps, usb_window[1]]);
        // Stepped pocket allows a plug boot to enter part of the rear wall.
        translate([usb_x-usb_boot_window[0]/2, outside_lo[1]-eps, usb_z-usb_boot_window[1]/2])
            cube([usb_boot_window[0], wall-usb_wall_web+eps, usb_boot_window[1]]);
        // Rear-facing actuator study. PCB switch still needs to move to meet it.
        translate([power_x-4, outside_lo[1]-eps, power_z-1.35])
            cube([8, wall+2*eps, 2.7]);
        translate([reset_xy[0],reset_xy[1],-eps])
            cylinder(h=floor+2*eps,d=3.2);
    }
}

module boss(cx,cy) {
    seat = pcb_under-0.65;
    difference() {
        translate([cx,cy,floor-eps]) cylinder(h=seat-floor+eps,d=7);
        // Nominal blind hole for the M2 insert study, pending selected insert.
        translate([cx,cy,seat-3.4]) cylinder(h=3.4+eps,d=3.2);
    }
}

module case_study() {
    assert(lip_index >= 0 && lip_index < len(lip_choices));
    assert(slope_degrees >= 0 && slope_degrees <= 5);
    union() {
        tray();
        for (p = mounts) boss(p[0],p[1]);
    }
}

module desk_support() {
    if (underside == "feet") {
        for (dx = [12, -12], dy = [9, -9]) {
            x = dx > 0 ? outside_lo[0]+dx : outside_hi[0]+dx;
            y = dy > 0 ? outside_lo[1]+dy : outside_hi[1]+dy;
            height = z_shift - y*sin(slope_degrees) + 0.65;
            translate([x,y*cos(slope_degrees),0]) cylinder(h=height,d=8);
        }
    } else {
        // Slightly inset wedge avoids a raised perimeter catching the desk.
        inset = 1;
        lo = outside_lo+[inset,inset];
        hi = outside_hi-[inset,inset];
        intersection() {
            linear_extrude(25)
                rounded_profile([lo[0],lo[1]*cos(slope_degrees)],
                                [hi[0],hi[1]*cos(slope_degrees)],corner-inset);
            translate([0,0,z_shift]) rotate([-slope_degrees,0,0])
                translate([outside_lo[0]-2,outside_lo[1]-2,-25])
                cube([outside_hi[0]-outside_lo[0]+4,case_length+4,25.6]);
        }
    }
}

show_interfaces = false;
color([0.31,0.38,0.42]) desk_support();
translate([0,0,z_shift]) rotate([-slope_degrees,0,0]) {
    color([0.31,0.38,0.42]) case_study();
    if (show_interfaces) {
        // Non-solid guide objects are intentionally kept out of STL export.
        %translate([pcb_min[0],pcb_min[1],pcb_under])
            cube([pcb_max[0]-pcb_min[0],pcb_max[1]-pcb_min[1],pcb_thickness]);
        %translate([battery_xy[0],battery_xy[1],floor+0.5])
            cube([battery_wh[0],battery_wh[1],5.5]);
    }
}

echo(case_width=outside_hi[0]-outside_lo[0], case_depth=case_length, rear_foot_lift=foot_lift);
