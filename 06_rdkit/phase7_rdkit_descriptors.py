#!/usr/bin/env python3
"""
Phase 7 -- RDKit descriptor comparison: free ligand vs Mg2+-complexed ligand.

Purpose: quantify the "ligand-side atom reclassification effect" (see
neurochem-revision-plan.md, Key technical finding): RDKit's TPSA and Crippen
LogP are SMARTS/fragment-based -- they classify each atom against a table of
known organic patterns and assign ZERO contribution to anything not in that
table. Magnesium isn't in the table, so Mg itself never contributes to either
descriptor. Any change in TPSA/LogP between the free ligand and the
Mg-complexed form comes entirely from the donor atom (and possibly its
immediate neighbors) being reclassified into a different SMARTS bucket once
it gains a bond to Mg -- not from RDKit modeling Mg's actual electronic
effect. This script makes that mechanism visible atom-by-atom, not just as a
before/after total.

Donor atom indices below use the SAME 0-based convention as the DFT work
(element symbol + position in the atom list as RDKit parses the SMILES
in order, left to right) -- e.g. "N1" = nitrogen at index 1, "O11" = oxygen
at index 11. Verified by hand against each SMILES string; the script also
asserts the expected element at each index as a safety check.

Run with the jupyterenv interpreter (has RDKit installed):
    ~/jupyterenv/bin/python3 phase7_rdkit_descriptors.py
"""

import csv
from rdkit import Chem
from rdkit.Chem import rdMolDescriptors, Crippen

print("RDKit version:", Chem.rdBase.rdkitVersion)
print()

DRUGS = {
    "Fluoxetine": {
        "smiles": "CNCCC(c1ccccc1)Oc2ccc(cc2)C(F)(F)F",
        "cid": 3386,
        # Both candidates: DFT found these isoenergetic (Headline finding #1),
        # so both are reported rather than picking one "winner".
        "donors": {"N1": (1, "N"), "O11": (11, "O"),
                   # Final explicit-water DFT: Mg chelated by BOTH N1 and O11
                   "N1+O11": ((1, 11), ("N", "O"))},
    },
    "Duloxetine": {
        "smiles": "CNCC[C@@H](C1=CC=CS1)OC2=CC=CC3=CC=CC=C32",
        "cid": 60835,
        "donors": {"N1": (1, "N"),  # DFT-confirmed winner
                   # Final explicit-water DFT: Mg chelated by BOTH N1 and O10
                   "N1+O10": ((1, 10), ("N", "O"))},
    },
    "Clomipramine": {
        "smiles": "CN(C)CCCN1c2ccccc2CCc2ccc(Cl)cc21",
        "cid": 2801,
        "donors": {"N1": (1, "N")},  # DFT-confirmed winner only; N6 ruled out (Headline finding #2)
    },
}


def build_complex(mol, donor_idx):
    """Add an Mg2+ ion with a dative bond to the donor atom. DATIVE bond type
    is used so RDKit doesn't try to enforce standard organic valence rules on
    the donor atom (mirrors how the ORCA/DFT side treats this as coordination,
    not a covalent bond)."""
    rw = Chem.RWMol(mol)
    mg_idx = rw.AddAtom(Chem.Atom(12))  # Mg, Z=12
    rw.GetAtomWithIdx(mg_idx).SetFormalCharge(2)
    for d in (donor_idx if isinstance(donor_idx, tuple) else (donor_idx,)):
        rw.AddBond(d, mg_idx, Chem.BondType.DATIVE)
    complex_mol = rw.GetMol()
    Chem.SanitizeMol(complex_mol, catchErrors=True)
    return complex_mol, mg_idx


def atom_contribs(mol):
    """Return (per-atom LogP contribs, per-atom TPSA contribs), or (None, None)
    if RDKit's internal per-atom breakdown functions aren't available in this
    version."""
    try:
        logp_contribs = [c[0] for c in rdMolDescriptors._CalcCrippenContribs(mol)]
    except Exception as e:
        print(f"  (per-atom LogP contribs unavailable: {e})")
        logp_contribs = None
    try:
        tpsa_contribs = list(rdMolDescriptors._CalcTPSAContribs(mol))
    except Exception as e:
        print(f"  (per-atom TPSA contribs unavailable: {e})")
        tpsa_contribs = None
    return logp_contribs, tpsa_contribs


rows = []

for name, info in DRUGS.items():
    print("=" * 70)
    print(name, f"(PubChem CID {info['cid']})")
    print("SMILES:", info["smiles"])

    mol = Chem.MolFromSmiles(info["smiles"])
    if mol is None:
        print("  !! FAILED TO PARSE SMILES -- skipping")
        continue

    # Safety check: confirm donor indices point at the expected element
    for label, (idxs, els) in info["donors"].items():
        idxs = idxs if isinstance(idxs, tuple) else (idxs,)
        els = els if isinstance(els, tuple) else (els,)
        for idx, expected_el in zip(idxs, els):
            actual_el = mol.GetAtomWithIdx(idx).GetSymbol()
            assert actual_el == expected_el, (
                f"{name} {label}: expected {expected_el} at index {idx}, "
                f"found {actual_el} -- atom indexing convention mismatch!"
            )

    tpsa_free = rdMolDescriptors.CalcTPSA(mol)
    tpsa_sp_free = rdMolDescriptors.CalcTPSA(mol, includeSandP=True)
    logp_free = Crippen.MolLogP(mol)
    hbd_free = rdMolDescriptors.CalcNumHBD(mol)
    hba_free = rdMolDescriptors.CalcNumHBA(mol)
    mw_free = rdMolDescriptors.CalcExactMolWt(mol)

    print(f"\n  Free ligand:  TPSA = {tpsa_free:.4f} A^2   LogP = {logp_free:.4f}"
          f"   HBD = {hbd_free}   HBA = {hba_free}   MW = {mw_free:.3f}")
    print(f"                TPSA incl. S,P = {tpsa_sp_free:.4f} A^2")

    logp_contribs_free, tpsa_contribs_free = atom_contribs(mol)

    rows.append({
        "drug": name, "form": "free_ligand", "donor_label": "",
        "TPSA": round(tpsa_free, 4), "TPSA_SP": round(tpsa_sp_free, 4), "LogP": round(logp_free, 4),
        "HBD": hbd_free, "HBA": hba_free, "MW": round(mw_free, 3),
    })

    for label, (idx, _el) in info["donors"].items():
        complex_mol, mg_idx = build_complex(mol, idx)

        tpsa_c = rdMolDescriptors.CalcTPSA(complex_mol)
        tpsa_sp_c = rdMolDescriptors.CalcTPSA(complex_mol, includeSandP=True)
        logp_c = Crippen.MolLogP(complex_mol)
        hbd_c = rdMolDescriptors.CalcNumHBD(complex_mol)
        hba_c = rdMolDescriptors.CalcNumHBA(complex_mol)
        mw_c = rdMolDescriptors.CalcExactMolWt(complex_mol)

        d_tpsa = tpsa_c - tpsa_free
        d_logp = logp_c - logp_free

        print(f"\n  + Mg at {label} (idx {idx}):")
        print(f"    TPSA = {tpsa_c:.4f} A^2  (delta = {d_tpsa:+.4f})")
        print(f"    TPSA incl. S,P = {tpsa_sp_c:.4f} A^2  (delta = {tpsa_sp_c - tpsa_sp_free:+.4f})")
        print(f"    LogP = {logp_c:.4f}      (delta = {d_logp:+.4f})")
        print(f"    HBD = {hbd_c}  HBA = {hba_c}  MW = {mw_c:.3f}")

        logp_contribs_c, tpsa_contribs_c = atom_contribs(complex_mol)

        if logp_contribs_free is not None and logp_contribs_c is not None:
            print(f"    Per-atom LogP contribution changes (free ligand atoms only, Mg excluded):")
            any_changed = False
            for i in range(len(logp_contribs_free)):
                before = logp_contribs_free[i]
                after = logp_contribs_c[i]
                if abs(after - before) > 1e-6:
                    any_changed = True
                    sym = mol.GetAtomWithIdx(i).GetSymbol()
                    tag = " <-- donor" if i in (idx if isinstance(idx, tuple) else (idx,)) else ""
                    print(f"      atom {i} ({sym}): {before:+.4f} -> {after:+.4f}{tag}")
            if not any_changed:
                print("      (no per-atom LogP contributions changed)")
            print(f"    Mg atom (idx {mg_idx}) LogP contribution: {logp_contribs_c[mg_idx]:+.4f}"
                  f"  (Wildman-Crippen 'Me1' metal type; expected -0.3808)")

        rows.append({
            "drug": name, "form": f"Mg_complex_{label}", "donor_label": label,
            "TPSA": round(tpsa_c, 4), "TPSA_SP": round(tpsa_sp_c, 4), "LogP": round(logp_c, 4),
            "HBD": hbd_c, "HBA": hba_c, "MW": round(mw_c, 3),
        })

print("\n" + "=" * 70)
csv_path = "phase7_results.csv"
with open(csv_path, "w", newline="") as f:
    writer = csv.DictWriter(f, fieldnames=["drug", "form", "donor_label", "TPSA", "TPSA_SP", "LogP", "HBD", "HBA", "MW"])
    writer.writeheader()
    writer.writerows(rows)
print(f"Wrote {csv_path}")
