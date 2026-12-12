# render_complexes.pml
# Publication-quality renders of the converged Mg2+ complex geometries.
# Run from inside the NeurochemComputational folder:
#   pymol -cq render_complexes.pml
# (or open PyMOL -> File > Run Script... and pick this file)
# Output PNGs land in ./figures/

bg_color white
set ray_shadows, 0
set antialias, 2
set ray_trace_mode, 0
set stick_radius, 0.14
set sphere_scale, 0.30, not elem Mg+Ca
set sphere_scale, 0.55, elem Mg+Ca
set dash_gap, 0.3
set dash_radius, 0.07
set dash_color, black
set label_size, 22
set label_color, black
set label_distance_digits, 2
set depth_cue, 0
set ray_opaque_background, 1

python
structures = [
    ("fluoxetine_N1",    "Fluoxetine/fluoxetine_N1_opt2.xyz"),
    ("fluoxetine_O11",   "Fluoxetine/fluoxetine_O11_opt3.xyz"),
    ("duloxetine_N1",    "Duloxetine/duloxetine_N1_opt.xyz"),
    ("clomipramine_N1",  "Clomipramine/clomipramine_N1_opt.xyz"),
    ("clomipramine_N6",  "Clomipramine/clomipramine_N6_opt.xyz"),
]

for name, path in structures:
    cmd.delete("all")
    cmd.load(path, name)
    cmd.hide("everything", name)
    cmd.show("sticks", name)
    cmd.show("spheres", f"{name} and elem Mg+Ca")
    cmd.color("gray70", f"{name} and elem C")
    cmd.color("blue",   f"{name} and elem N")
    cmd.color("red",    f"{name} and elem O")
    cmd.color("yellow", f"{name} and elem S")
    cmd.color("green",  f"{name} and elem Cl")
    cmd.color("skyblue",f"{name} and elem F")
    cmd.color("magenta",f"{name} and elem Mg+Ca")
    cmd.select("donor", f"({name} and elem N+O) within 2.7 of ({name} and elem Mg+Ca)")
    cmd.distance("mg_bond", f"{name} and elem Mg+Ca", "donor")
    cmd.orient(name)
    cmd.zoom(name, buffer=2.5)
    cmd.ray(1600, 1200)
    cmd.png(f"figures/{name}.png", dpi=300)
    print(f"Rendered figures/{name}.png")

cmd.delete("all")
print("Done. All five renders are in the figures/ folder.")
python end
