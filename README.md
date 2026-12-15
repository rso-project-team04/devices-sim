# Smart Device Simulator

A small Python app with a browser-based graphical interface and a REST API.

## Requirements
- Python 3.10+

## Run
```bash
python -m venv .venv
# macOS/Linux:
source .venv/bin/activate
# Windows PowerShell:
.venv\Scripts\Activate.ps1

pip install -r requirements.txt
python app.py
```
Open http://127.0.0.1:8000 in your browser.

## REST API
Interactive API documentation: http://127.0.0.1:8000/docs

| Method | Endpoint | Purpose |
|---|---|---|
| GET | `/api/devices` | List devices |
| POST | `/api/devices` | Add device (`name`, optional `power_usage_w`) |
| GET | `/api/devices/{id}` | Get one device |
| DELETE | `/api/devices/{id}` | Remove device |
| PUT | `/api/devices/{id}/toggle` | Flip on/off state |
| PUT | `/api/devices/{id}/state?is_on=true` | Set on/off state explicitly |
| PUT | `/api/devices/{id}/power` | Change configured power usage (`power_usage_w`) |

Example create request:
```bash
curl -X POST http://127.0.0.1:8000/api/devices \
  -H "Content-Type: application/json" \
  -d '{"name":"Desk lamp","power_usage_w":8.5}'
```

## Power model
`power_usage_w` is the configured draw while a device is on. `current_power_w` is the actual simulated draw: configured usage when on, otherwise 0 W.

## Notes
- Device IDs are generated UUIDs and are unique.
- This starter version stores devices in memory. Restarting the app clears the device list.
- The server binds to localhost by default; it is not exposed to your network.
