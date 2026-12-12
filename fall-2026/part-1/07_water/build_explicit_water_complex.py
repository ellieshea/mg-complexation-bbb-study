#!/usr/bin/env python3
"""
Build an explicit-first-shell-water version of an existing Mg-donor complex,
then run a geometric clash check on the result before it ever reaches ORCA.

Usage:
    python3 build_explicit_water_complex.py duloxetine_N1_opt.xyz duloxetine_N1_waters.xyz

What it does:
  1. Reads an existing optimized Mg-donor complex (your Phase 4 .xyz output).
  2. Finds Mg automatically (by element symbol) and the donor atom automatically
     (whichever atom is closest to Mg — that's always the donor in these files).
  3. Builds an orthonormal octahedral frame around Mg, using the existing
     Mg-donor direction as one axis, and places 5 explicit water molecules at
     the remaining 5 octahedral positions (2.1 Å Mg-O starting distance, same
     starting-distance convention as the original Mg/Ca placements).
  4. Runs a clash check (covalent-radius based) on the FULL resulting structure
     and prints any problems found, so you see them before running anything
     expensive.
  5. Writes the combined structure to a new .xyz file, ready for an xTB
     pre-relaxation (see the printed instructions at the end) and then the
     real ORCA input.

Requires: numpy (already installed wherever RDKit is, i.e. jupyterenv).
"""

import sys
import numpy as np

# Covalent radii (Å), Cordero et al. 2008 — used only to flag clashes,
# not to assign real bonds.
COVALENT_RADII = {
    "H": 0.31, "C": 0.76, "N": 0.71, "O": 0.66, "F": 0.57,
    "S": 1.05, "Cl": 1.02, "Mg": 1.41, "Ca": 1.76,
}

MG_O_START_DIST = 2.10   # Å, same convention as the project's Mg placements
O_H_BOND = 0.96           # Å
H_O_H_HALF_ANGLE_DEG = 52.25   # half of 104.5 degrees


def read_xyz(path):
    with open(path) as f:
        lines = f.readlines()
    n = int(lines[0].strip())
    comment = lines[1].rstrip("\n")
    atoms = []
    for line in lines[2:2 + n]:
        parts = line.split()
        el = parts[0]
        xyz = np.array([float(parts[1]), float(parts[2]), float(parts[3])])
        atoms.append((el, xyz))
    return comment, atoms


def write_xyz(path, comment, atoms):
    with open(path, "w") as f:
        f.write(f"{len(atoms)}\n")
        f.write(f"{comment}\n")
        for el, xyz in atoms:
            f.write(f"{el:<3s} {xyz[0]:>14.8f} {xyz[1]:>14.8f} {xyz[2]:>14.8f}\n")


def orthonormal_frame(a1):
    """Given unit vector a1, return (a1, a2, a3) mutually orthonormal."""
    a1 = a1 / np.linalg.norm(a1)
    seed = np.array([1.0, 0.0, 0.0])
    if abs(np.dot(a1, seed)) > 0.9:
        seed = np.array([0.0, 1.0, 0.0])
    a2 = np.cross(a1, seed)
    a2 = a2 / np.linalg.norm(a2)
    a3 = np.cross(a1, a2)
    a3 = a3 / np.linalg.norm(a3)
    return a1, a2, a3


def build_water(o_pos, outward_dir, helper_dir):
    """Place O at o_pos; place 2 H's symmetric about outward_dir, in the
    plane spanned by outward_dir and helper_dir, both H's pointing outward
    (away from Mg), correct O-H length and H-O-H angle."""
    outward_dir = outward_dir / np.linalg.norm(outward_dir)
    # component of helper_dir perpendicular to outward_dir
    perp = helper_dir - np.dot(helper_dir, outward_dir) * outward_dir
    if np.linalg.norm(perp) < 1e-6:
        # degenerate; pick any other perpendicular
        alt = np.array([0.0, 0.0, 1.0])
        perp = alt - np.dot(alt, outward_dir) * outward_dir
    perp = perp / np.linalg.norm(perp)

    theta = np.radians(H_O_H_HALF_ANGLE_DEG)
    h1_dir = np.cos(theta) * outward_dir + np.sin(theta) * perp
    h2_dir = np.cos(theta) * outward_dir - np.sin(theta) * perp
    h1 = o_pos + O_H_BOND * h1_dir
    h2 = o_pos + O_H_BOND * h2_dir
    return [("O", o_pos), ("H", h1), ("H", h2)]


def clash_check(atoms, threshold_ratio=0.7):
    """Flag any pair of atoms closer than threshold_ratio * (sum of covalent radii)."""
    problems = []
    n = len(atoms)
    for i in range(n):
        el_i, xi = atoms[i]
        for j in range(i + 1, n):
            el_j, xj = atoms[j]
            d = np.linalg.norm(xi - xj)
            r_sum = COVALENT_RADII.get(el_i, 0.75) + COVALENT_RADII.get(el_j, 0.75)
            if d < threshold_ratio * r_sum:
                problems.append((i, el_i, j, el_j, d, threshold_ratio * r_sum))
    return problems


def main():
    if len(sys.argv) != 3:
        print(f"Usage: python3 {sys.argv[0]} <input.xyz> <output.xyz>")
        sys.exit(1)

    in_path, out_path = sys.argv[1], sys.argv[2]
    comment, atoms = read_xyz(in_path)

    mg_indices = [i for i, (el, _) in enumerate(atoms) if el in ("Mg", "MG", "mg")]
    if len(mg_indices) != 1:
        print(f"Expected exactly one Mg atom, found {len(mg_indices)}. Aborting.")
        sys.exit(1)
    mg_idx = mg_indices[0]
    mg_pos = atoms[mg_idx][1]

    # donor atom = closest other atom to Mg
    dists = [(i, np.linalg.norm(xyz - mg_pos)) for i, (el, xyz) in enumerate(atoms) if i != mg_idx]
    donor_idx, donor_dist = min(dists, key=lambda t: t[1])
    donor_el = atoms[donor_idx][0]
    print(f"Mg found at atom index {mg_idx}.")
    print(f"Donor atom auto-detected: index {donor_idx} ({donor_el}), {donor_dist:.3f} Å from Mg.")
    if donor_dist > 2.5:
        print("  WARNING: that's farther than a typical Mg-donor bond (~2.0-2.3 Å) — "
              "double check this is really the intended donor atom before proceeding.")

    a1, a2, a3 = orthonormal_frame(atoms[donor_idx][1] - mg_pos)

    # The equatorial directions (a2/a3) are arbitrary around the donor axis a1 —
    # search for a rotation around a1 that keeps the 4 equatorial waters clear
    # of the actual ligand, rather than just accepting whatever a2/a3 fell out of
    # the generic frame construction.
    best_angle, best_new_atoms, best_problems = None, None, None
    for deg in range(0, 360, 15):
        theta = np.radians(deg)
        a2r = np.cos(theta) * a2 + np.sin(theta) * a3
        a3r = -np.sin(theta) * a2 + np.cos(theta) * a3
        directions = [-a1, a2r, -a2r, a3r, -a3r]
        candidate = list(atoms)
        for k, d in enumerate(directions):
            o_pos = mg_pos + MG_O_START_DIST * d
            helper = a2r if k >= 1 else a3r
            candidate.extend(build_water(o_pos, d, helper))
        problems = clash_check(candidate)
        if best_problems is None or len(problems) < len(best_problems):
            best_angle, best_new_atoms, best_problems = deg, candidate, problems
        if not problems:
            break

    new_atoms, problems = best_new_atoms, best_problems
    print(f"\nTried rotating the water positions around the donor axis; "
          f"best orientation found at {best_angle}° "
          f"({len(problems)} clash(es) remaining).")

    # Any clash remaining at this point involves a water whose position doesn't
    # change with rotation around a1 — i.e. the trans (-a1) water, or an
    # equatorial water that clashes at every rotation angle. Fix these by
    # pushing just that water further out from Mg (along its own direction)
    # until it clears, rather than handing DFT a bad starting guess.
    n_orig = len(atoms)
    theta_best = np.radians(best_angle)
    a2r = np.cos(theta_best) * a2 + np.sin(theta_best) * a3
    a3r = -np.sin(theta_best) * a2 + np.cos(theta_best) * a3
    water_dirs = [-a1, a2r, -a2r, a3r, -a3r]
    water_helpers = [a3r, a2r, a2r, a3r, a3r]
    water_dists = [MG_O_START_DIST] * 5

    def rebuild(dists):
        result = list(atoms)
        for w in range(5):
            o_pos = mg_pos + dists[w] * water_dirs[w]
            result.extend(build_water(o_pos, water_dirs[w], water_helpers[w]))
        return result

    for _ in range(20):
        candidate = rebuild(water_dists)
        problems = clash_check(candidate)
        offending_waters = set()
        for i, el_i, j, el_j, d, cutoff in problems:
            for idx in (i, j):
                if idx >= n_orig:
                    offending_waters.add((idx - n_orig) // 3)
        if not offending_waters:
            new_atoms = candidate
            break
        for w in offending_waters:
            water_dists[w] += 0.15
        new_atoms = candidate
    else:
        problems = clash_check(new_atoms)

    if any(d > MG_O_START_DIST + 0.01 for d in water_dists):
        print("Nudged these waters further from Mg to clear a steric clash with the "
              "ligand (starting guess only — DFT Opt will still relax the final distance):")
        for w, d in enumerate(water_dists):
            if d > MG_O_START_DIST + 0.01:
                print(f"  water {w}: {MG_O_START_DIST:.2f} Å -> {d:.2f} Å")

    print(f"\nBuilt structure: {len(atoms)} original atoms + {len(new_atoms) - len(atoms)} "
          f"new atoms (5 waters) = {len(new_atoms)} total.")
    if problems:
        print(f"\n*** {len(problems)} POTENTIAL CLASH(ES) FOUND — fix before running xTB/ORCA ***")
        for i, el_i, j, el_j, d, cutoff in problems:
            print(f"  atom {i} ({el_i}) <-> atom {j} ({el_j}): {d:.3f} Å (cutoff {cutoff:.3f} Å)")
    else:
        print("\nNo clashes found (all non-bonded pairs above the covalent-radius cutoff).")

    write_xyz(out_path, comment + " + 5 explicit first-shell waters", new_atoms)
    print(f"\nWrote {out_path}.")
    print("\nNext step — pre-relax with xTB before the real ORCA job:")
    print(f"  xtb {out_path} --opt --chrg 2 > {out_path.replace('.xyz', '_xtbopt.out')}")
    print("  (uhf defaults to 0 / singlet, matching charge 2 / mult 1 used throughout this project)")
    print("  Check the output geometry (xtbopt.xyz) looks sane — waters still near Mg, nothing")
    print("  drifted away — before converting it into the final ORCA .inp file.")


if __name__ == "__main__":
    main()
