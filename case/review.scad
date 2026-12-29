// Flat one-piece enclosure concept. Coordinates follow switch-centers.csv (mm).
// Provisional PCB stack, connector and hardware dimensions.
$fn = 48;
pcb_min = [-1, -1];
pcb_max = [229.6, 77.2];
fit = 0.55;
wall = 3.6;
floor = 3.4;
pcb_under = 12.8;
pcb_thickness = 1.6;
lip = 22;
chamfer = 1.10;
corner = 4.6;
mounts = [[7.5,2.75],[221.1,2.75],[7.5,73.45],[216.35,73.45]];
washer_compressed = 0.45;
collar_diameter = 4.2;
insert_bore = 3.2;
insert_depth = 3.4;
boss_diameter = 7;
boss_root_diameter = 9;
boss_root_height = 1.3;

usb_x = 114.3;
usb_z = 7.8;
usb_window = [10, 4.8];
usb_boot_window = [16, 7.8];
usb_wall_web = 0.9;
usb_face_overhang = 0.65;  // Required location target, not a verified PCB measurement.
plug_reach_study = 6.65;
min_usb_engagement = 5.5;

battery_xy = [153,20];
battery_wh = [54,34];
battery_z = 3.9;
battery_height = 5.5;
xiao_wh = [17.8,21];
xiao_z = 5.1;
xiao_height = 4.5;  // Review envelope, includes module and onboard USB.
xiao_xy = [usb_x-xiao_wh[0]/2,pcb_min[1]];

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

module rear_passage(size, radius, y_start, y_end) {
    translate([usb_x,y_end,usb_z])
        rotate([90,0,0])
            linear_extrude(y_end-y_start)
                rounded_profile(-size/2, size/2, radius);
}

module tray() {
    difference() {
        outer_skin();
        translate([0,0,floor])
            linear_extrude(lip+1) rounded_profile(inside_lo, inside_hi, 1);
        // The boot pocket and plug throat share a centerline and form one opening.
        rear_passage(usb_boot_window, 1.35, outside_lo[1]-eps, usb_boot_stop_y);
        rear_passage(usb_window, 1, usb_boot_stop_y-eps, inside_lo[1]+eps);

    }
}

module boss(cx,cy) {
    seat = pcb_under-washer_compressed;
    translate([cx,cy,0])
        difference() {
            union() {
                translate([0,0,floor-eps]) {
                    cylinder(h=seat-floor+eps,d=boss_diameter);
                    cylinder(h=boss_root_height,d1=boss_root_diameter,d2=boss_diameter);
                }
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
    assert(lip-chamfer-(usb_z+usb_boot_window[1]/2) >= 0.7);
    assert(usb_z-usb_boot_window[1]/2 > floor);
    assert(xiao_z >= floor && xiao_z+xiao_height < pcb_under);
    assert(battery_z >= floor && battery_z+battery_height < pcb_under);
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
    %translate([battery_xy[0],battery_xy[1],battery_z])
        cube([battery_wh[0],battery_wh[1],battery_height]);
    %translate([xiao_xy[0],xiao_xy[1],xiao_z])
        cube([xiao_wh[0],xiao_wh[1],xiao_height]);
}

echo(case_width=outside_hi[0]-outside_lo[0], case_depth=outside_hi[1]-outside_lo[1],
     typing_angle=0, floor=floor, usb_recess=usb_recess, usb_engagement_study=nominal_engagement);
