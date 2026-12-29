// Flat one-piece enclosure concept. Coordinates follow switch-centers.csv (mm).
// Provisional PCB stack, connector and hardware dimensions.
$fn = 48;
pcb_min = [-1, -1];
pcb_max = [229.6, 77.2];
paint_offset = 0.10; // Nominal allowance per painted face, subject to coupon validation.
fit_finished = 1.00;
fit = 1.10; // CAD opening clearance per side (leaves >=0.45 mm/side at 0.20 mm paint + -0.3% SLA).
wall = 3.25; // Raw wall. External and internal offsets are both included.
floor = 3.4;
pcb_under = 12.8;
pcb_thickness = 1.6;
lip = 21.80; // Nominal painted height is 22.00 mm.
chamfer = 1.10;
corner = 4.6;
mounts = [[2,0.5],[211.5,0.5],[1,75.5],[210.5,75.5]];
washer_compressed = 0.45;
collar_diameter = 5.0; // Radial wall (5.0 - 3.2)/2 = 0.90 mm (>0.8 mm 9600 Resin guidance).
insert_bore = 3.2;
insert_depth = 3.4;
boss_diameter = 7; // Keeps 0.255 mm clearance to nearest B.Cu SMD pad and 1.00 mm washer ring.
boss_root_diameter = 9;
boss_root_height = 1.3;

usb_x = 114.3;
usb_z = 7.8;
usb_window = [10.40, 4.40]; // Nominal painted throat 10.20 x 4.20; >=9.80 x 3.80 at worst-case 0.20 mm paint + -0.20 mm tolerance.
usb_chamfer = 0.35;
usb_inner_web = 1.40; // Min rear wall behind chamfer is 1.40 - 0.35 = 1.05 mm (>0.8 mm guidance).
usb_inner_relief = [19.20, 6.00]; // Hidden XIAO nose pocket, starts 0.10 mm ahead of XIAO PCB front.
usb_face_recess_raw = 0.65; // Mounting target: 5.90 mm nominal engagement, 5.60 mm worst-case (>=5.50 mm).
xiao_connector_overhang_study = 0.85;
plug_reach_study = 6.65;
min_usb_engagement = 5.5;

battery_xy = [143,19];
battery_wh = [66,38];
battery_z = 3.9;
battery_height = 5.5; // Maximum pack height allowed by the current bay.
shared_pack_wh = [50,30.5]; // SPINE mechanical review envelope, not SKU guaranteed maximum.
shared_pack_height = 5.3;
shared_pack_xy = battery_xy + (battery_wh-shared_pack_wh)/2;
xiao_wh = [17.8,21];
xiao_z = 5.1;
xiao_height = 4.5;  // Review envelope, includes module and onboard USB.
xiao_locating_gap = 0.50; // Raw clearance beside module; mask the pad seats during paint.
xiao_rail_width = 1.80; // Reinforced from 1.40 mm to reduce thin-feature SLA warning risk.
xiao_stopper_width = 2.80;
xiao_rail_top = 5.60; // Low ribs leave side solder joints accessible.
xiao_rail_start = 4.0;
xiao_rail_length = 10.0; // Stops short of the far end of the module.

inside_lo = [for (d = [0:1]) pcb_min[d]-fit];
inside_hi = [for (d = [0:1]) pcb_max[d]+fit];
outside_lo = [for (d = [0:1]) inside_lo[d]-wall];
outside_hi = [for (d = [0:1]) inside_hi[d]+wall];
usb_face_y = outside_lo[1]+usb_face_recess_raw;
usb_recess = usb_face_recess_raw+paint_offset;
nominal_engagement = plug_reach_study-usb_recess;
xiao_xy = [usb_x-xiao_wh[0]/2,usb_face_y+xiao_connector_overhang_study];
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

module usb_type_c_cut() {
    // The outer aperture follows the Type-C plug outline. A coaxial taper
    // runs around its perimeter; the wide module relief is inside the case.
    rear_passage(usb_window, usb_window[1]/2, outside_lo[1]-eps, inside_lo[1]+eps);
    hull() {
        rear_passage(usb_window+[2*usb_chamfer,2*usb_chamfer],
                     usb_window[1]/2+usb_chamfer, outside_lo[1]-eps, outside_lo[1]);
        rear_passage(usb_window, usb_window[1]/2,
                     outside_lo[1]+usb_chamfer, outside_lo[1]+usb_chamfer+eps);
    }
    rear_passage(usb_inner_relief, 1.1, outside_lo[1]+usb_inner_web, inside_lo[1]+eps);
}

module tray() {
    difference() {
        outer_skin();
        translate([0,0,floor])
            linear_extrude(lip+1) rounded_profile(inside_lo, inside_hi, 1);
        usb_type_c_cut();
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

module xiao_location() {
    // Adhesive at the bottom retains the module vertically. Low polymer ribs
    // locate it at the USB-C end without adding fasteners or covering its far end.
    for (dx = [-xiao_locating_gap-xiao_rail_width, xiao_wh[0]+xiao_locating_gap])
        translate([xiao_xy[0]+dx,xiao_xy[1]+xiao_rail_start,floor-eps])
            cube([xiao_rail_width,xiao_rail_length,xiao_rail_top-floor+eps]);
    for (dx = [0.25, xiao_wh[0]-0.25-xiao_stopper_width])
        translate([xiao_xy[0]+dx,xiao_xy[1]+xiao_wh[1]+xiao_locating_gap,floor-eps])
            cube([xiao_stopper_width,xiao_rail_width,xiao_rail_top-floor+eps]);
}

module case_study() {
    assert(usb_recess >= 0 && nominal_engagement >= min_usb_engagement);
    assert(plug_reach_study - (usb_face_recess_raw + 0.20 + 0.20) >= min_usb_engagement);
    assert(abs(fit-paint_offset-fit_finished) < 0.0001);
    assert(usb_inner_web - usb_chamfer >= 1.0);
    assert(usb_inner_web <= usb_face_recess_raw + xiao_connector_overhang_study);
    assert(usb_window[0] >= 10.0 && usb_window[1] >= 4.2);
    assert((collar_diameter - insert_bore)/2 >= 0.85);
    assert(lip-chamfer-(usb_z+usb_inner_relief[1]/2) >= 0.7);
    assert(usb_z-usb_inner_relief[1]/2 > floor);
    assert(xiao_z >= floor && xiao_z+xiao_height < pcb_under);
    assert(battery_z >= floor && battery_z+battery_height < pcb_under);
    assert(shared_pack_height <= battery_height);
    assert(shared_pack_wh[0] <= battery_wh[0] && shared_pack_wh[1] <= battery_wh[1]);
    assert(insert_bore < collar_diameter && collar_diameter < boss_diameter);
    assert(pcb_under-insert_depth > floor);
    union() {
        tray();
        xiao_location();
        for (p = mounts) boss(p[0],p[1]);
    }
}

show_interfaces = false;
show_shared_pack = true;
color([0.31,0.38,0.42]) case_study();
if (show_interfaces) {
    // Non-solid guides are excluded from STL export.
    %translate([pcb_min[0],pcb_min[1],pcb_under])
        cube([pcb_max[0]-pcb_min[0],pcb_max[1]-pcb_min[1],pcb_thickness]);
    cell_xy = show_shared_pack ? shared_pack_xy : battery_xy;
    cell_wh = show_shared_pack ? shared_pack_wh : battery_wh;
    cell_height = show_shared_pack ? shared_pack_height : battery_height;
    %translate([cell_xy[0],cell_xy[1],battery_z])
        cube([cell_wh[0],cell_wh[1],cell_height]);
    %translate([xiao_xy[0],xiao_xy[1],xiao_z])
        cube([xiao_wh[0],xiao_wh[1],xiao_height]);
}

echo(case_width=outside_hi[0]-outside_lo[0], case_depth=outside_hi[1]-outside_lo[1],
     finished_width=outside_hi[0]-outside_lo[0]+2*paint_offset,
     finished_depth=outside_hi[1]-outside_lo[1]+2*paint_offset,
     typing_angle=0, floor=floor, usb_recess=usb_recess, usb_engagement_study=nominal_engagement);
