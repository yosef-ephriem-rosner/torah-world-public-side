import cadquery as cq, sys
w = cq.Workplane().box(260, 26, 190, centered=False).cut(cq.Workplane().box(96, 28, 151, centered=False).translate((82, -1, -1))).union(cq.Workplane().box(112, 34, 8, centered=False).translate((74, -4, 0)))
for p, s in (((68, -2, 78), (8, 2, 26)), ((184, -2, 78), (8, 2, 26)), ((116, -2, 158), (28, 2, 8))): w = w.union(cq.Workplane().box(*s, centered=False).translate(p))
cq.exporters.export(w, sys.argv[1] + '.stl'); cq.exporters.export(w, sys.argv[1] + '.svg', opt={'projectionDir': (-.6, -1, .5), 'showHidden': False, 'width': 600, 'height': 500})
