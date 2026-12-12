# render_water_complexes.pml
# Renders the 4 final explicit-water Mg2+ complexes (the main model).
# Run from inside the NeurochemComputational folder:
#   pymol -cq render_water_complexes.pml
# Output PNGs land in ./figures/  (every Mg-N/O contact within 2.6 A is dashed; distances go in the figure caption/table)

bg_color white
set ray_shadows, 0
set antialias, 2
set stick_radius, 0.14
set sphere_scale, 0.22
set label_position, (0, 0.6, 2)
set label_outline_color, white
set label_font_id, 7
set valence, 0
set dash_gap, 0.3
set dash_radius, 0.07
set dash_color, black
set label_size, 26
set label_color, black
set label_distance_digits, 2
set depth_cue, 0
set ray_opaque_background, 1

python
import os
os.makedirs("figures", exist_ok=True)
structures = [
    ("fluoxetine_N1_waters",   "Fluoxetine/fluoxetine_N1_waters_opt.xyz"),
    ("fluoxetine_O11_waters",  "Fluoxetine/fluoxetine_O11_waters_opt3.xyz"),
    ("duloxetine_N1_waters",   "Duloxetine/duloxetine_N1_waters_opt2.xyz"),
    ("clomipramine_N1_waters", "Clomipramine/clomipramine_N1_waters_opt.xyz"),
]
for name, path in structures:
    cmd.delete("all")
    cmd.load(path, name)
    cmd.hide("everything", name)
    cmd.show("sticks", name)
    cmd.show("spheres", f"{name} and elem Mg+N+O")
    cmd.hide("sticks", f"{name} and elem H and neighbor elem C")
    cmd.color("gray70", f"{name} and elem C")
    cmd.color("white",  f"{name} and elem H")
    cmd.color("blue",   f"{name} and elem N")
    cmd.color("red",    f"{name} and elem O")
    cmd.color("yellow", f"{name} and elem S")
    cmd.color("green",  f"{name} and elem Cl")
    cmd.color("skyblue",f"{name} and elem F")
    cmd.color("magenta",f"{name} and elem Mg")
    cmd.select("bound", f"({name} and elem N+O) within 2.6 of ({name} and elem Mg)")
    cmd.distance("mg_bonds", f"{name} and elem Mg", "bound", cutoff=2.6)
    cmd.hide("labels", "mg_bonds")
    cmd.color("black", "mg_bonds")
    cmd.orient(f"{name} and (elem Mg or bound)")
    cmd.zoom(name, buffer=1.0)
    cmd.turn("x", -20)
    cmd.ray(1600, 1200)
    cmd.png(f"figures/{name}.png", dpi=300)
    print(f"Rendered figures/{name}.png")
cmd.delete("all")
print("Done. 4 renders in figures/.")
python end
