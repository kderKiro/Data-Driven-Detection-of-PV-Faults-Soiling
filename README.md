# Data-Driven Detection of PV Faults and Soiling

This project explores whether machine-learning models can identify photovoltaic module conditions from current–voltage (I–V) curves. It uses `pvlib` to simulate curves for five classes: healthy, uniformly soiled, partially shaded, high series resistance, and low shunt resistance.

The workflow covers curve simulation, feature extraction, model comparison, and evaluation. It compares simple baselines with classifiers such as logistic regression, k-nearest neighbors, SVM, Random Forest, and Gradient Boosting. To test generalization, models are trained on two PV module models and evaluated on a third, unseen module.

This is a proof of concept based on simulated data—not evidence of performance in real-world solar installations.
