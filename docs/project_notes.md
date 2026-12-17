# Project Kickoff Notes — AeroTwin (PINNs)

**Start Date:** 10 December 2026  
**Target Completion:** 10 January 2027  

## 1. Initial Alignment Checklist (To Update After Mentor Briefing)
- [ ] Confirm exact aerodynamic scenario / geometry (e.g., airfoil, channel flow, cylinder flow)
- [ ] Confirm governing PDE(s) and boundary/initial conditions
- [ ] Confirm dataset source (provided dataset vs. benchmark/synthetic generation)
- [ ] Confirm preferred deep learning framework (`PyTorch` / `TensorFlow` / `DeepXDE`)
- [ ] Assign team workstreams across Data/EDA, Physics/PINN Modeling, Evaluation/Demo, and Docs/Reporting

## 2. Planned Workstreams
1. **Data Engineering & EDA:** Dataset loading, normalization, domain/boundary coordinate sampling, and exploratory plots.
2. **Physics Formulation & Core PINN:** Standard ML baseline + PINN with automatic differentiation for PDE residual & boundary losses.
3. **Evaluation & Demo:** Hyperparameter tuning, baseline vs. PINN benchmarking, flow/error visualizations, and interactive demo.
4. **Documentation & Reporting:** Repository hygiene, weekly mentor updates, Project Documentation, Report, and PPT.
