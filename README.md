# Simulator pametnih naprav

Majhna aplikacija Python z grafičnim uporabniškim vmesnikom, ki temelji na brskalniku, in REST API-jem.

## Zahteve
- Python 3.10 ali novejša različica

## Zagon
```bash
python -m venv .venv
# macOS/Linux:
source .venv/bin/activate
# Windows PowerShell:
.venv\Scripts\Activate.ps1

pip install -r requirements.txt
python app.py
```
V brskalniku odprite naslov http://127.0.0.1:8008. Isti naslov se lahko uporabi tudi za povezavo na simulator (__SIM_URL__ pri [devices-service](https://github.com/rso-project-team04/home-energy-devices))

## REST API
Interaktivna dokumentacija API-ja: http://127.0.0.1:8008/docs

| Metoda | Končna točka | Namen |
|---|---|---|
| GET | `/api/devices` | Prikaže seznam naprav |
| POST | `/api/devices` | Doda napravo (`name`, neobvezni `power_usage_w`) |
| GET | `/api/devices/{id}` | Pridobi podatke o posamezni napravi |
| DELETE | `/api/devices/{id}` | Odstrani napravo |
| PUT | `/api/devices/{id}/on` | Vklopi napravo |
| PUT | `/api/devices/{id}/off` | Izklopi napravo |
| PUT | `/api/devices/{id}/state?is_on=true` | Izrecno nastavi stanje naprave (vklop/izklop) |
| PUT | `/api/devices/{id}/power` | Spremeni nastavljeno porabo energije (`power_usage_w`) |

Primer zahteve za ustvarjanje naprave:
```bash
curl -X POST http://127.0.0.1:8000/api/devices \
  -H "Content-Type: application/json" \
  -d '{"name":"Desk lamp","power_usage_w":8.5}'
```

## Model porabe energije
`power_rating` predstavlja nastavljeno porabo energije naprave med njenim delovanjem. `power_draw` predstavlja dejansko simulirano porabo energije: nastavljeno porabo, kadar je naprava vklopljena, sicer 0 W.

## Opombe
- ID-ji naprav so ustvarjeni kot UUID-ji in so enolični.
- Ta začetna različica aplikacije shranjuje naprave v pomnilnik. Ob ponovnem zagonu aplikacije se seznam naprav izbriše.
- Strežnik je privzeto dostopen samo prek lokalnega gostitelja (localhost) in ni dostopen prek vašega omrežja.