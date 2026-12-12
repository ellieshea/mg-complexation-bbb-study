# Mg²⁺ binding to OCD medications: a computational study

Ellie Shea · computational side of a joint project with Sen Partan (wet lab)

**Final results are in `fall-2026/`.** `spring-2026-first-attempt/` is my first version, kept for the record. It used single-point calculations and had a bug that dropped Mg (see Known issues).

## Research question

To what extent does magnesium‑induced complexation modify the geometry and electronic properties of SSRIs, SNRIs, and TCAs, and how do these computationally and spectroscopically observed changes affect their predicted ability to permeate the blood–brain barrier?

## Molecules

- SSRI: Fluoxetine (OTC analog: Diphenhydramine)
- SNRI: Duloxetine (OTC analog: Phenylephrine)
- TCA: Clomipramine (OTC analog: Chlorpheniramine)

## Folders

- `spring-2026-first-attempt/`: first pass (May–June 2026), all 6 molecules
  - `orca/`: ORCA 5 single-point inputs and outputs for all 6 molecules (B3LYP/6-31G(d)), the input template, and the Colab export `rdkit_analysis_colab.py` (notebook STEPS 4, 6 + 8)
  - `spring-2026-paper-draft/`: our spring paper draft and figures, as written
- `fall-2026/`: revised pipeline (Sept–Dec 2026), the 3 real drugs
  - `01_structures/`: 3D structures + Mg placement (STEP 14)
  - `02_xtb/`: GFN2-xTB screening (STEP 15)
  - `03_dft_opt/`: ORCA 6.1.1 DFT geometry optimizations, bare Mg²⁺ (STEP 16)
  - `04_analysis/`: charges, Mg–donor distances (STEP 17)
  - `05_bsse/`: counterpoise (BSSE) correction (STEP 18)
  - `06_rdkit/`: TPSA / LogP with Mg bonded, final run incl. S/P TPSA and N+O chelates (STEPS 21 + 31)
  - `07_water/`: explicit first-shell water complexes: building, optimizations, frequencies (STEPS 24–29, 37–38)
  - `08_calcium/`: Ca²⁺ versions, prepped but not run (STEP 22)
  - `09_figures/`: PyMOL scripts and the final structure images (STEPS 22 + 39)
  - `10_exchange_energy/`: reference species (water, [Mg(H₂O)₆]²⁺, free drugs) for the water-exchange free energies (STEPS 28 + 30)

All fall calculations: ORCA 6.1.1, B3LYP-D3BJ/def2-SVP, CPCM(water), TightSCF. The full story (decisions, problems, readings) is in my research notebook.

## Tools

- Python 3, RDKit, pandas, NumPy, SciPy, matplotlib, seaborn, scikit-learn
- ORCA 5.0.4 (spring), ORCA 6.1.1 (fall)
- xtb (GFN2-xTB)
- PyMOL 3.1.0 (figures)

## Known issues in the spring code

- The ORCA → RDKit loader skips any atom not in `ORGANIC_ELEMENTS`, so Mg was dropped from every complex. That is why ΔTPSA came out as 0.00 for most molecules in the spring results. Fixed in the fall RDKit analysis.
- `rdkit_analysis_colab.py` is the Colab export exactly as it was. `load_orca_minimal` and `remove_stray_hydrogens` are called but not defined in this export, so the file doesn't run top to bottom as-is.
- The first ORCA runs were single points, not geometry optimizations. AutoDock Vina docking was tried and abandoned (the header comment still mentions it).

## AI Note
Generative AI was used for the organization of these files in GitHub and the making of ReadMe outlines. Everything was reviewed prior to committing.
