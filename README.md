# AgriWater AI
Hackathon MVP based on the Shakargarh Water Companion PRD. No GPU or paid API needed.

## Run
Python 3.11 recommended. In VS Code terminal:
```
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
python -m streamlit run app.py
```
Click Fetch NASA POWER historical data. Network required. The endpoint has not been tested in the build environment. If unavailable, the PRD-only view still works, explicitly labelled provisional. POWER rainfall and temperature are additional context, not the original FLDAS/MODIS evidence.

## Original data
Export monthly regional series from NASA Giovanni (FLDAS) and AppEEARS (MODIS). Merge on date. CSV headers: date,soil_moisture,evapotranspiration,ndvi. Optional rainfall_mm_day,temperature_c. Use one row per month, consistent units and region. Do not fill missing data with invented values. Upload in sidebar. Confirm original dataset provenance and variables.

## Punjabi recordings
Record these draft prompts with a native speaker and save in audio/ as kharif.mp3, rabi.mp3, full_year.mp3. Expert review pending.
- Kharif: Khet vich kharhe paani te nikasi da jaiza lao.
- Rabi: Paani laun da faisla karan ton pehlan mitti di nami vekho.
- Full year: Mitti di nami te paani di nikasi da jaiza lao.

## Deploy
Push files to GitHub; create a Streamlit Community Cloud app pointing to app.py. Local SQLite is not durable on cloud. Do not upload feedback.db.

## Pitch
Problem: satellite evidence is difficult for farmers to interpret. Solution: seasonal regional evidence, accessible language, transparent statistical trends and observation prompts. Demo: switch Kharif/Rabi, switch language, fetch real POWER context, show researcher view, download PDF, submit feedback. Future: obtain original FLDAS/MODIS, agronomist review, Punjabi recording, Urdu PDF with QR, persistent feedback and field testing. No trained AI model or live field prediction is claimed.

## Version 3
Four separate views; local illustrated agricultural hero; NASA POWER GWETROOT/GWETTOP dimensionless wetness indices. Fetch again to populate new backup. Existing original FLDAS/MODIS data remain unavailable. Assistant is rule-based. Audio requires recordings. Runtime and API integration need local testing.

## Version 4: hybrid assistant
Default mode works without a model. Optional English explanation: install Ollama for Windows, run `ollama pull qwen2.5:3b`, then `ollama run qwen2.5:3b` to test. Exit the interactive prompt with /bye. Keep Ollama running and enable the checkbox in Kisan Assistant. The 3B model is chosen for 8 GB RAM; speed and memory are not guaranteed. The local endpoint is not available on ordinary Streamlit Cloud deployments; leave the checkbox off there. Urdu and Roman Urdu use templates. Questions use the selected sidebar season. AI output is experimental, not validated. Copy the existing nasa_power_v3_backup.csv into this folder for offline data or fetch again. Original FLDAS/MODIS and Punjabi recordings remain pending.

## Version 5
Top navigation replaces the sidebar. Open Data centre to fetch or import data. Copy nasa_power_v3_backup.csv from your previous version for offline use. The local Ollama model now selects one of three approved explanations; raw model text is never displayed. This prevents generated percentage claims but is not unrestricted generative chat. Punjabi audio remains user-recorded; QR code is not included. Background is a bundled SVG illustration. Runtime testing on your laptop is required.

## Version 5.1 UI
Compact header, four climate cards, shorter banner, quick Kisan navigation. Optional local photo: place a licensed farmland photograph at assets/farmland.jpg; otherwise the bundled illustration is used. Existing backend unchanged.
