# RDKit descriptors with Mg bonded (notebook STEPS 21 + 31)

- `phase7_rdkit_descriptors.py`: TPSA (N/O only, and with S/P via `includeSandP=True`), Wildman–Crippen LogP, HBD/HBA, MW for each free drug and its Mg²⁺ complex (Mg attached by dative bonds, no waters). Includes the N + O chelate forms that the water-complex DFT found for fluoxetine and duloxetine.
- `phase7_results.csv`: the output (final run, Dec 9, 2026, RDKit 2026.03.2)
