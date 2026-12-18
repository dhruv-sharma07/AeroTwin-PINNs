
# AeroTwin-PINNs Frontend Integration Guide

**Frontend Branch:** `feature/frontend-3d`  
**Repository:** https://github.com/dhruv-sharma07/AeroTwin-PINNs

## 1. Project Overview

The frontend provides an interactive 3D turbine visualization dashboard for the AeroTwin-PINNs project.

It allows users to visualize the turbine, control its animation, and monitor temperature distribution across different turbine regions.

### Implemented Features

- Interactive 3D turbine visualization.
- 3D camera rotation, zoom, and pan.
- Animated turbine rotor.
- Play, Pause, Reset, and Speed controls.
- Simulation time slider.
- Temperature-based color mapping.
- Multi-region turbine temperature heatmap.
- Temperature distribution analytics.
- Dynamic temperature color legend.
- Responsive dashboard for desktop, tablet, and mobile.

**Important:** The current temperature values are illustrative demo data. They are not actual outputs from the backend or PINN model. Backend integration is required to display real simulation results.

---

## 2. Frontend Architecture

The frontend implementation is organized into the following files:

| File | Responsibility |
|---|---|
| `frontend/src/App.jsx` | Main dashboard, application state, simulation controls, and temperature analytics |
| `frontend/src/components/TurbineScene.jsx` | 3D turbine model, rotor animation, and temperature-based component colors |
| `frontend/src/utils/temperatureColor.js` | Converts temperature values into HEX colors |
| `frontend/src/components/SimulationControls.jsx` | Simulation control interface |

### Component Responsibilities

**App.jsx**
- Manages dashboard state.
- Controls simulation time and playback.
- Manages temperature values.
- Displays temperature analytics and distribution.

**TurbineScene.jsx**
- Renders the 3D turbine.
- Handles rotor animation.
- Applies temperature-based colors to turbine components.
- Supports camera rotation and zoom.

**temperatureColor.js**
- Defines the temperature range.
- Defines temperature color stops.
- Converts numeric temperatures into HEX color values.

---

## 3. Temperature Color Mapping

The frontend uses a temperature range of 20°C to 100°C.

The following color stops are currently implemented:

| Temperature | Color | HEX Code |
|---|---|---|
| 20°C | Blue | `#2563EB` |
| 40°C | Cyan | `#06B6D4` |
| 60°C | Green | `#22C55E` |
| 80°C | Yellow | `#EAB308` |
| 100°C | Red | `#EF4444` |

Intermediate temperature values are calculated using color interpolation.

The utility exports:

- `MIN_TEMPERATURE`
- `MAX_TEMPERATURE`
- `TEMPERATURE_COLOR_STOPS`
- `getTemperatureColor(temperature)`

Values outside the configured range are clamped to the nearest endpoint.

**Integration Note:** The backend team must confirm whether temperature values are returned in Celsius or Kelvin. If the backend returns Kelvin, conversion must happen before applying the frontend color mapping.

---

## 4. Regional Temperature Visualization

The current frontend displays six turbine regions:

1. Main Casing
2. Front Ring
3. Rear Ring
4. Rotor Hub
5. Rotor Blades
6. Central Shaft

Each region displays a temperature value and corresponding heatmap color.

Currently, these values are generated using illustrative demo calculations based on a base temperature.

For real integration, the backend should provide actual temperature values for these regions, or the team should define how simulation output will be mapped to them.

---

## 5. Proposed Backend API Response

The following JSON is a proposed example for discussion. It is not an existing or confirmed backend API response.

```json
{
  "simulation_time": 12.5,
  "temperature_unit": "C",
  "regions": {
    "main_casing": 62.4,
    "front_ring": 58.1,
    "rear_ring": 67.2,
    "rotor_hub": 64.0,
    "rotor_blades": 71.3,
    "central_shaft": 55.8
  }
}
```

### Suggested Data Fields

| Field | Description |
|---|---|
| `simulation_time` | Current simulation timestamp |
| `temperature_unit` | Temperature unit, such as C or K |
| `regions` | Temperature values for individual turbine regions |
| `main_casing` | Main casing temperature |
| `front_ring` | Front ring temperature |
| `rear_ring` | Rear ring temperature |
| `rotor_hub` | Rotor hub temperature |
| `rotor_blades` | Rotor blades temperature |
| `central_shaft` | Central shaft temperature |

The final API response structure must be agreed upon by the frontend and backend teams.

---

## 6. Backend Integration Workflow

The expected integration workflow is:

1. Backend executes the simulation or retrieves solver results.
2. Backend exposes simulation data through an API.
3. Frontend requests the latest simulation data.
4. Frontend validates the received response.
5. Temperature values are converted into the required unit if necessary.
6. Regional temperatures are updated in the frontend state.
7. `getTemperatureColor()` calculates the corresponding HEX colors.
8. The 3D turbine heatmap and analytics dashboard update dynamically.

The frontend should use the same validated temperature data for both the 3D visualization and analytics panels.

---

## 7. Information Required from Backend Team

Before implementing API integration, the following details are required:

| Requirement | Information Needed |
|---|---|
| API Base URL | Backend server URL |
| API Endpoint | Exact simulation data endpoint |
| HTTP Method | GET or POST |
| Response Format | Final JSON response structure |
| Temperature Unit | Celsius or Kelvin |
| Region Mapping | Mapping between solver output and turbine regions |
| Simulation Time | Unit and meaning of simulation timestamp |
| Update Frequency | Continuous updates or periodic requests |
| Communication Method | REST API, WebSocket, or Server-Sent Events |
| Authentication | Whether API authentication is required |
| CORS Configuration | Permission for frontend origin |
| Error Handling | Expected API error response |

No API endpoint or response schema should be assumed until it is confirmed by the backend team.

---

## 8. Frontend Integration Requirements

When connecting the backend API, the frontend should:

- Separate API communication from 3D rendering components where practical.
- Validate incoming temperature values.
- Handle missing or invalid temperature data.
- Convert temperature units when necessary.
- Update the heatmap and analytics dynamically.
- Display loading and error states.
- Handle unavailable simulation results safely.
- Avoid replacing valid data with malformed API responses.
- Keep demo data clearly separated from real simulation data.

### Simulation Controls

The current Play, Pause, Reset, and Speed controls demonstrate frontend animation behavior.

Their connection to actual backend simulation execution must be agreed upon by the team.

They should not be considered backend simulation controls until the integration is implemented and tested.

---

## 9. Running the Frontend Locally

From the repository root, execute:

```bash
cd frontend
npm install
npm run dev
```

Open the local URL displayed in the terminal.

The default Vite development URL is commonly:

`http://localhost:5173`

### Production Build

Run:

```bash
npm run build
```

These commands should be executed from the `frontend` directory.

---

## 10. Git Collaboration

The frontend implementation is maintained on:

`feature/frontend-3d`

To get the latest changes:

```bash
git switch feature/frontend-3d
git pull origin feature/frontend-3d
```

Check the current Git status:

```bash
git status
```

### Collaboration Guidelines

- Coordinate changes to shared frontend files.
- Avoid overwriting other teammates' changes.
- Pull the latest branch before starting integration work.
- Commit meaningful changes.
- Push changes to the appropriate branch.
- Use Pull Requests according to the team's workflow.

Never commit API keys, passwords, tokens, or other secrets.

---

## 11. Current Implementation Status

### Completed Frontend Work

- Interactive 3D turbine model.
- Turbine rotor animation.
- Camera rotation and zoom controls.
- Temperature-to-color mapping utility.
- Multi-region temperature heatmap.
- Temperature distribution analytics.
- Temperature legend.
- Simulation dashboard controls.
- Responsive layout testing.

### Pending Backend Integration

- Real backend API connection.
- Actual PINN or solver temperature predictions.
- Final API endpoint and response schema.
- Mapping of solver output to turbine regions.
- Backend-driven simulation controls.
- Live simulation data updates.
- Production integration testing.

---

## 12. Next Steps

1. Backend team shares the API endpoint and sample response.
2. Frontend and backend teams finalize the API contract.
3. Agree on temperature units and turbine region mapping.
4. Implement frontend API communication.
5. Replace illustrative demo temperatures with actual simulation values.
6. Test the integrated 3D heatmap using real simulation results.
7. Validate performance and error handling.

---

## Important Note

This frontend is currently a functional visualization dashboard with illustrative temperature data.

The proposed JSON structure is only a starting point for backend discussion. Actual PINN predictions and live simulation integration are pending.

The objective is to connect real simulation outputs to the existing 3D turbine visualization without unnecessarily changing the established frontend architecture.
