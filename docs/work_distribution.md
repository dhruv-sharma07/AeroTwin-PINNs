# Work Distribution Document - AeroTwin (PINNs)

**Batch:** Batch-24.1 (Data Science & Machine Learning)  
**Team:** Team Group No. 10  
**Project:** AeroTwin: Physics-Informed Neural Networks (PINNs) (`ITS/DSML/1934`)  
**Repository:** https://github.com/dhruv-sharma07/AeroTwin-PINNs

---

## 1. Team Roles and Module Ownership

| Member | GitHub | Branch | Owned Area | Primary Tasks |
| :--- | :--- | :--- | :--- | :--- |
| **Dhruv Sharma** | `@dhruv-sharma07` | `feature/backend-integration` | `backend/`, `docs/` | FastAPI server, REST/WebSocket APIs, Pydantic validation, automated `pytest` tests, repo setup, PR reviews, API integration |
| **Ananthula Ananya** | `@luckymay1256` | `feature/frontend-3d` | `frontend/`, `FRONTEND_INTEGRATION.md` | React + Vite dashboard, Three.js 3D turbine model, simulation playback controls, 6-region color heatmap, legend & analytics |
| **Bochkari Shireesha** | `@ShireeshaBochkari` | `feature/data-physics` | `Data/`, `Mathematics/`, `Model/`, `Validation/` | Inconel 718 material setup, collocation & sensor data generation, 3D heat-equation physics & boundary conditions, PINN training & validation |
| **Umang Sharma** | `@Umang205` | Fork (`pinn-model`) | `src/pinn/model.py` (fork) | Initial PINN & heat-equation residual prototype on personal fork; assigned to sync onto team repo for inverse problem / model tuning |

---

## 2. Week-Wise Execution Split

### Weeks 1 & 2 (Mid Review Scope: `09 Dec - 22 Dec 2026`)
* **Backend & Integration (`Dhruv`):**
  * Initialized GitHub repo, branch workflow, and `docs/api_contract.md`.
  * Built FastAPI endpoints (`/health`, `/api/v1/predict`, `/api/v1/simulate`, `/api/v1/model-info`, `/api/v1/simulate-timeline`, `/api/v1/alerts`, `/api/v1/regions`, `/api/v1/benchmarks`, `WS /ws/simulate`) with `16` passing `pytest` tests.
* **Frontend 3D Dashboard (`Ananya`):**
  * Built React + Three.js turbine scene, camera controls, 0-60s timeline controls, speed selector, and 6-region thermal color mapping; merged into `main` via PR #9 and documented backend requirements in `FRONTEND_INTEGRATION.md`.
* **Data, Physics & Core PINN (`Shireesha`):**
  * Added Inconel 718 thermal properties, collocation/sensor generators, 3D heat conduction equations, `AeroTwinPINN` checkpoint, and dataset/physics validation scripts; merged into `main` via PR #10.
* **Integration Next Step (`Dhruv`):**
  * Connect `frontend/` React components to the FastAPI backend APIs and verify end-to-end Mid Review demo.

### Weeks 3 & 4 (Final Review Scope: `23 Dec 2026 - 10 Jan 2027`)
* **Model & Physics:** Replace backend placeholder calculations with the trained PyTorch PINN (`Model/aerotwin_trained.pth` + `normalization.json`), implement inverse thermal conductivity estimation, and finalize PINN vs. CFD validation metrics (`Validation/metrics.py`).
* **Frontend & API Wiring:** Display real PINN regional temperatures, live alerts, and model accuracy metrics on the 3D dashboard.
* **Testing, Deployment & Final Deliverables:** Run end-to-end integration tests, deploy frontend and backend, and compile the final Report, PPT, and live demo.
