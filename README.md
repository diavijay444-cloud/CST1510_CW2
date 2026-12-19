# CST1510_CW2

Multi-page Streamlit application for CST1510 Coursework 2 with SQLite storage, bcrypt authentication, data visualisations, and an AI assistant page (Ask AI).

## Project Structure
- main.py — Main Streamlit entry point (login & dashboard)
- fetch_data.py — Fetches raw dataset to DATA/raw.csv
- load_data.py — Loads CSV records into SQLite (DATA/app.db)
- pages/ — Streamlit pages (1_Data.py, 2_Dashboard.py, 3_Manage.py, 4_Ask_AI.py)
- app_model/ — Database, schema, session, auth, record, and AI helpers (ai.py)
- tests/test_project.py — Automated pytest checks
- .streamlit/secrets.toml.example — Template for API keys (do not commit secrets.toml)

## Setup & Run
```bash
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
copy .streamlit\secrets.toml.example .streamlit\secrets.toml
python fetch_data.py
python load_data.py
streamlit run main.py