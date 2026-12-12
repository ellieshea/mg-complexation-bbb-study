# Water-exchange free energies (notebook STEPS 28 + 30)

Reference species, each `Opt Freq` at the same level of theory (B3LYP-D3BJ/def2-SVP, CPCM water):

- `water_optfreq.*`: H₂O
- `mg_hexaaqua_optfreq2.*`: [Mg(H₂O)₆]²⁺ (`mg_hexaaqua_optfreq.*` was the first try, a saddle point with 6 imaginary frequencies; kept for the record)
- `<drug>_free_optfreq.*`: each free drug

Binding is measured by the exchange reaction

[Mg(H₂O)₆]²⁺ + drug → [Mg(H₂O)₅(drug)]²⁺ + H₂O

ΔG = G(complex) + G(H₂O) − G([Mg(H₂O)₆]²⁺) − G(drug), using the "Final Gibbs free energy" line (298.15 K, 1 atm) of each output, with the complexes' values from the NumFreq jobs in `07_water/`.
