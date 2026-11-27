# Decision note — Projet 2 (weeks 1-2)

**Option retained:** A — I-V curves simulated with pvlib (single-diode model, CEC database).
**Why:** <fill in: realism, licence, number of examples, effort — see comparison table>

**Modules (CEC database):**
- Training 1: JA_Solar_JAM6_k__BK__60_300_PR (Mono-c-Si, 300.0 W)
- Training 2: LG_Electronics_Inc__LG400N2K_A5 (Mono-c-Si, 400.2 W)
- Test (never seen in training): Centrosolar_America_BP6_270BB (Multi-c-Si, 270.0 W)
**Why these three:** <fill in: how they differ in power, cells, technology>

**Classes (5):** healthy; uniform soiling; partial shading; high series resistance; low shunt resistance.

**Figure:** figures/w2_healthy_vs_soiled.png (healthy vs soiled, -10 % irradiance).

**Limits:** simulated data, proof of concept; irradiance and temperature assumed measured.
