# Explicit first-shell water complexes (notebook STEPS 24–29, 37–38)

Main model: Mg²⁺ + drug + 5 explicit waters, CPCM water around everything. ORCA 6.1.1, B3LYP-D3BJ/def2-SVP, TightSCF.

- `build_explicit_water_complex.py`: places the 5 waters (2.1 Å, octahedral) and checks for clashes
- `*_waters.xyz`: starting structures
- `*_waters_xtbopt.out`: xTB pre-relaxation attempts (crashed, xtb 6.7.1 bug)
- `*_waters_opt*.{inp,out,xyz}`: optimizations (duloxetine converged as `opt2`; fluoxetine O11 finished as `opt3`)
- `*_waters_freq.*`: analytic frequency attempts (crashed, most likely out of memory)
- `*_waters_numfreq.*` + `.hess`: numerical frequencies, used for the final Gibbs free energies
- `duloxetine_N1_waters_displaced.xyz`, `duloxetine_N1_waters_fix.*`: cleanup run, displaced along the −44 cm⁻¹ mode, re-optimized + NumFreq
