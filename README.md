# AeroTwin: Physics-Informed Neural Networks (PINNs)

**Project Timeline:** 10 December 2026 – 10 January 2027  
**Domain:** Data Science & Machine Learning (Scientific ML / Aerodynamic Surrogate Modeling)

---

## Overview

**AeroTwin** is an aerodynamic digital twin project utilizing **Physics-Informed Neural Networks (PINNs)**. By combining observational/simulation data with governing physical laws (Partial Differential Equations and boundary conditions) via automatic differentiation, the model provides fast, physically consistent predictions of aerodynamic behavior.

---

## Team Members

* [@dhruv-sharma07](https://github.com/dhruv-sharma07)
* [@Umang205](https://github.com/Umang205)
* [@ShireeshaBochkari](https://github.com/ShireeshaBochkari)
* [@luckymay1256](https://github.com/luckymay1256)

---

## Repository Structure

```text
AeroTwin-PINNs/
├── backend/            # FastAPI server, thermal service, schemas, WebSocket, pytest suite
├── frontend/           # React + Vite + Three.js 3D turbine dashboard
├── Data/               # Inconel 718 material properties, collocation and sensor datasets
├── Mathematics/        # 3D heat conduction PDE and boundary condition definitions
├── Model/              # PyTorch AeroTwinPINN training script and saved weights
├── Validation/         # Dataset and physics residual validation scripts
├── docs/               # API contract, kickoff notes, and work distribution docs
├── src/                # General domain sampling utilities
└── README.md
```

---

## Quick Setup & Run

### 1. Backend (FastAPI)

```bash
git clone https://github.com/dhruv-sharma07/AeroTwin-PINNs.git
cd AeroTwin-PINNs

python -m venv venv
# Windows:
venv\Scripts\activate
# macOS/Linux:
# source venv/bin/activate

pip install -r backend/requirements.txt
uvicorn backend.app.main:app --reload
```

* API docs: `http://127.0.0.1:8000/docs`
* Run backend tests: `pytest backend/tests -v`

### 2. Frontend (React + Three.js)

```bash
cd frontend
npm install
npm run dev
```

* Dashboard URL: `http://localhost:5173`

---

## Project Docs

* [Backend API Contract](docs/api_contract.md)
* [Frontend Integration Guide](FRONTEND_INTEGRATION.md)
* [Team Work Distribution](docs/work_distribution.md)

---

## Team Git Workflow (Daily Collaboration)

To avoid merge conflicts while working together in one repository:

1. **Pull latest changes before starting:**
   ```bash
   git checkout main
   git pull origin main
   ```
2. **Create your own feature branch:**
   ```bash
   git checkout -b feature/<your-topic>
   ```
3. **Commit & push daily progress:**
   ```bash
   git add .
   git commit -m "Describe your update clearly"
   git push -u origin feature/<your-topic>
   ```
4. **Merge via Pull Request (PR)** on GitHub once a task is ready for `main`.
5. **Tip for Jupyter Notebooks:** Keep separate `.ipynb` files per task (e.g., `01_eda.ipynb`, `02_pinn_baseline.ipynb`) so two people never edit the same notebook simultaneously.

---

## Deliverables Checklist

- [ ] Source Code (clean, modular, version-controlled)
- [ ] Model Evaluation Results (loss curves & PINN vs. Baseline comparison)
- [ ] Project Documentation
- [ ] Project Report
- [ ] Presentation (PPT)
- [ ] Final Project Demonstration
