# Line of Sight (LOS) Analysis

A Streamlit web application for evaluating terrain line-of-sight clearance between two geographic points using SRTM elevation data, interactive Folium maps, and Matplotlib cross-section profiles.

## Features

- **Interactive Map & Point Editing (`home.py`):**
  - Switch between **Edit Point 1**, **Edit Point 2**, and **Read Only (No Edit)** modes.
  - Click on the map to update coordinates for the active point, or enter latitude, longitude, and height above ground (in meters) directly.
  - Persists last-used coordinates to `last_settings.json` when running an analysis.
- **Line-of-Sight & Terrain Profile (`los_analysis.py`):**
  - `line_of_sight(...)` samples 101 points along the path between Point 1 and Point 2 using Haversine distance (`utils.py`) and checks whether terrain elevation exceeds the straight-line sightline between `start_elev + start_height` and `end_elev + end_height`.
  - `plot_cross_section(...)` renders a Folium map with markers and path polyline alongside a Matplotlib elevation profile and sightline overlay.
- **Cached Elevation & Utilities (`utils.py`):**
  - `get_elevation_data()` caches the SRTM elevation dataset via `@st.cache_resource` (`from srtm.main import get_data`).
  - `haversine_distance(...)` computes great-circle distance in kilometers.

## Repository Structure

- `home.py` — Main Streamlit UI, map click handler, point editor, and session/settings persistence.
- `los_analysis.py` — Line-of-sight clearance logic, Folium map builder, and Matplotlib elevation cross-section plot.
- `utils.py` — Cached SRTM elevation loader and Haversine distance calculation.
- `requirements.txt` — Python dependencies for local runs and Streamlit Community Cloud.
- `last_settings.json` — Saved point coordinates and heights from the most recent analysis (created/updated at runtime).

## Local Setup (Windows PowerShell)

1. Clone the repository and enter the directory:
   ```powershell
   git clone [https://github.com/StevoKeano/LOS.git](https://github.com/StevoKeano/LOS.git)
   Set-Location .\LOS
   Install dependencies:
   ```

PowerShell
python -m pip install -r requirements.txt
Run the Streamlit app:

PowerShell
streamlit run .\home.py
