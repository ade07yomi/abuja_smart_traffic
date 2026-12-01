# Abuja Smart Traffic & Congestion System
Sophisticated dark interface prototype for Abuja/FCT journey planning, alternative routes, incident reporting and route alerts.


## Run
Python 3.10+ recommended.\n```bash
python -m venv .venv
# Windows: .venv\\Scripts\\activate
# macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
python app.py
```
Open http://127.0.0.1:5000


## Features
- Abuja/FCT interactive OSM map with darkened map styling.
- Location search using Nominatim (bounded approximate Abuja viewbox).
- Driving route alternatives from OSRM, route cards, estimated distances and durations.
- Community incident markers: congested, blocked, unavailable, hazard.
- Submit incident by clicking map to set coordinates.
- Route incident scoring and status summary.
- Polling reports every 15 seconds and browser notification on selected route changes.
- Flask API and SQLite incident store.


## API
- GET `/api/health`
- GET `/api/geocode?q=Gwarinpa`
- GET `/api/route?start_lat=9.08&start_lon=7.40&end_lat=9.06&end_lon=7.49`
- GET `/api/incidents`; `?all=1` includes resolved
- POST `/api/incidents` JSON: `{"title":"Accident report","category":"blocked","latitude":9.05,"longitude":7.49,"severity":3,"description":"..."}`
- PATCH `/api/incidents/<id>` JSON: `{"active":false}` to resolve


## Accuracy note
This prototype is not connected to an official live Abuja traffic data feed. Traffic states are based on community reports and demo seed records. OSRM duration is a route estimate, not congestion-aware live ETA. Demo records can be disabled with `SEED_DEMO_INCIDENTS=0`. Public OSM/Nominatim/OSRM services are best-effort and should not be used for high-volume production workloads. Production requires an appropriate traffic-data source, report verification/moderation, authentication, rate limiting, CSRF protections, persistent database, backups and HTTPS.
