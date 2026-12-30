# Project 2 decision note — Weeks 1–2

**Decision: Option A — simulated I–V curves using pvlib and CEC single-diode parameters.**

The option is appropriate for a reproducible proof of concept: pvlib supplies a physically grounded single-diode model and a broad set of public CEC module parameters; the project can create balanced, labeled fault examples with controlled severity; and simulation is feasible within the project schedule without requiring access to a PV plant or private sensor data. The simulator is useful for method development, but does not replace field validation.

## CEC modules and split

- **M1, training:** `Canadian_Solar_Inc__CS5T_130M` — monocrystalline silicon, 60 cells, approximately 130 W.
- **M2, training:** `Global_Solar_Energy_FG_4BTM_185` — thin-film, 72 cells, approximately 184 W.
- **M3, held-out test:** `Jinko_Solar_Co___Ltd_JKM220P_60` — multicrystalline silicon, 60 cells, approximately 220 W.

M1 and M2 differ in technology, cell count, and rating, so module-wise validation tests transfer across unlike simulated modules. M3 is another technology and rating and remains excluded from training, feature selection, threshold learning, and tuning. It is opened once for the final test.

## Classes and simulated conditions

The five classes are healthy, uniform soiling, partial shading, increased series resistance, and reduced shunt resistance. Each of three modules has 200 examples per class. Irradiance ranges from 200 to 1,000 W/m²; temperature ranges from 15 to 70 °C. Current noise is 0.5–1.0% of Isc with random seed 42.

## Updated model decision

The final model is the tuned Random Forest selected on M1/M2 module-wise validation after removing `r_Voc`, because the simulated healthy and series-resistance Voc ratios were exactly 1.0. Its validation macro-F1 is 0.872. The saved artifact is `data/modele_final.joblib`; it includes the nine feature names used at inference. M3 is reserved for the one-time final test in the weeks 9–12 notebook.

**Scope and limitation:** all results are simulated. The model and score do not establish performance on real installations.
