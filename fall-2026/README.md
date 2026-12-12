# Fall 2026: revised pipeline (Sept–Dec 2026)

The final version of the computational side, using the 3 real drugs (fluoxetine, duloxetine, clomipramine) instead of the spring OTC analogs. All DFT calculations: ORCA 6.1.1, B3LYP-D3BJ/def2-SVP, CPCM(water), TightSCF.

Main model: Mg²⁺ + drug + explicit first-shell waters (`07_water/`), with binding measured as a water-exchange free energy (`10_exchange_energy/`). The bare-Mg²⁺ runs (`02_xtb/`–`05_bsse/`) picked the binding sites and serve as the baseline.

## Folders

- `01_structures/`: drug 3D structures + Mg placement (STEP 14)
- `02_xtb/`: GFN2-xTB binding-site screening (STEP 15)
- `03_dft_opt/`: DFT geometry optimizations, bare Mg²⁺ (STEP 16)
- `04_analysis/`: charges, Mg–donor distances (STEP 17)
- `05_bsse/`: counterpoise (BSSE) correction, fluoxetine only (STEP 18)
- `06_rdkit/`: TPSA / LogP with Mg bonded (STEPS 21 + 31)
- `07_water/`: explicit-water complexes: building, optimizations, frequencies (STEPS 24–29, 37–38)
- `08_calcium/`: Ca²⁺ versions, prepped but not run (STEP 22)
- `09_figures/`: PyMOL scripts + final structure images (STEPS 22 + 39)
- `10_exchange_energy/`: reference species (water, [Mg(H₂O)₆]²⁺, free drugs) for the exchange ΔG (STEPS 28 + 30)

Step numbers match my research notebook.
