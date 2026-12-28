// The doorway of Shemos 12:7. Units: the drawing's own, no measure is stated in the sources.
module mark(p, s) translate(p) color("#8d3b36") cube(s);
inside = true; y = inside ? -2 : 26;
difference() { cube([260, 26, 190]); translate([82, -1, -1]) cube([96, 28, 151]); }
translate([74, -4, 0]) cube([112, 34, 8]);                         // saf
for (x = [62, 178]) mark([x + 6, y, 78], [8, 2, 26]);              // two doorposts
mark([116, y, 158], [28, 2, 8]);                                   // lintel
