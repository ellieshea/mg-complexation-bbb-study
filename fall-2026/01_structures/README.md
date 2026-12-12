# Building structures + placing Mg (notebook STEP 14)

- `fluoxetine.xyz`, `duloxetine.xyz`, `clomipramine.xyz`: drug 3D structures from the PubChem SMILES (RDKit, ETKDG)
- `*_mg_<site>.xyz`: Mg²⁺ placed 2.10 Å past each candidate donor atom, straight out from the molecule's centroid (fluoxetine N1/O11, duloxetine N1/O10, clomipramine N1/N6)

Atom labels = element + 0-based index in the SMILES atom order (not IUPAC numbering). The RDKit/placement script wasn't saved (interactive session); the placement rule was recovered from these files.
