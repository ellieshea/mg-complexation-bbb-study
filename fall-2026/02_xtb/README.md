# GFN2-xTB screening (notebook STEP 15)

- `*_mg_<site>_xtb.*`: GFN2-xTB optimizations (through ORCA's `XTB2`) of each candidate site for duloxetine and clomipramine
- `fluoxetine_dock.*`, `fluoxetine_N1_opt.*`, `fluoxetine_O11_opt.inp`: first xTB attempts on fluoxetine, which crashed (`otool_xtb not available`); fluoxetine went straight to DFT instead

Duloxetine N1 stopped at the 123-cycle limit; its geometry was still used as the DFT starting point. xTB picked clomipramine N6, which DFT reversed (see `03_dft_opt/`).
