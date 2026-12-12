"""
plot_summary_figures.py
Quick summary figures from the DFT/RDKit/SwissADME results already logged
in the project docs. No RDKit dependency -- just matplotlib, so this can
run in plain python3, jupyterenv, or Google Colab.

Run: python3 plot_summary_figures.py   (writes PNGs into ./figures/)
"""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import os

os.makedirs("figures", exist_ok=True)

# --- Figure 1: Mg-donor distance across all five converged complexes ---
labels = ["Fluoxetine\nN1", "Fluoxetine\nO11", "Duloxetine\nN1",
          "Clomipramine\nN1", "Clomipramine\nN6"]
distances = [2.062, 1.966, 2.095, 2.111, 2.906]
colors = ["#4C72B0"] * 4 + ["#C44E52"]  # highlight the N6 outlier in red

fig, ax = plt.subplots(figsize=(7, 4.5))
bars = ax.bar(labels, distances, color=colors, edgecolor="black", linewidth=0.8)
ax.axhspan(2.0, 2.15, color="gray", alpha=0.15, label="typical Mg²⁺–N/O\ncoordination range")
ax.set_ylabel("Optimized Mg²⁺–donor distance (Å)")
ax.set_title("Mg²⁺ stays coordinated at every site except clomipramine N6")
for bar, d in zip(bars, distances):
    ax.text(bar.get_x() + bar.get_width()/2, d + 0.04, f"{d:.3f}", ha="center", fontsize=9)
ax.legend(loc="upper left", fontsize=8)
ax.set_ylim(0, 3.2)
fig.tight_layout()
fig.savefig("figures/mg_donor_distances.png", dpi=300)
print("Wrote figures/mg_donor_distances.png")

# --- Figure 2: Phase 7 RDKit descriptor shifts (TPSA vs LogP) upon Mg binding ---
sites = ["Fluoxetine N1", "Fluoxetine O11", "Duloxetine N1", "Clomipramine N1"]
d_tpsa = [-4.63, -6.53, -4.63, -3.24]
d_logp = [-0.3808, -0.3808, -0.3808, -0.3808]

fig, ax1 = plt.subplots(figsize=(7.5, 4.5))
x = range(len(sites))
width = 0.35
ax1.bar([i - width/2 for i in x], d_tpsa, width, label="ΔTPSA (Å²)", color="#55A868")
ax2 = ax1.twinx()
ax2.bar([i + width/2 for i in x], d_logp, width, label="ΔLogP", color="#8172B2")
ax1.set_xticks(list(x))
ax1.set_xticklabels(sites, rotation=15, ha="right")
ax1.set_ylabel("ΔTPSA (Å²)  —  ligand-side reclassification")
ax2.set_ylabel("ΔLogP  —  Mg's own fixed \"Me1\" contribution")
ax1.set_title("Mg binding shifts TPSA and LogP through two different mechanisms")
fig.legend(loc="lower center", bbox_to_anchor=(0.5, -0.05), ncol=2, fontsize=8)
fig.tight_layout()
fig.savefig("figures/phase7_tpsa_logp_shifts.png", dpi=300, bbox_inches="tight")
print("Wrote figures/phase7_tpsa_logp_shifts.png")

print("Done.")
