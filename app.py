from __future__ import annotations

from threading import Lock
from uuid import uuid4
from typing import Dict

from fastapi import FastAPI, HTTPException
from fastapi.responses import HTMLResponse
from pydantic import BaseModel, Field, ConfigDict
import uvicorn

app = FastAPI(title="Smart Device Simulator", version="1.0.0")
# _devices: dict[str, Device] = {}
_lock = Lock()

class DeviceCreate(BaseModel):
    name: str = Field(min_length=1, max_length=80)
    power_rating: float = Field(default=10.0, ge=0)


class PowerUpdate(BaseModel):
    power_rating: float = Field(ge=0)


class Device(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: str
    name: str
    room: int
    power_rating: float
    power_draw: float
    is_on: bool
    online: bool


def as_device(device_id: str, name: str, power_rating: float, is_on: bool) -> Device:
    return Device(
        id=device_id,
        name=name,
        room=0,
        power_rating=power_rating,
        power_draw=power_rating if is_on else 0.0,
        is_on=is_on,
        online=True,
    )


_SEED = {
    "devices": {
        "10":Device(
            id="10",
            name="Living Room Light 1",
            room=1,
            power_rating=5.0,
            power_draw=0.0,
            is_on=False,
            online=True,
        ),
        "20":Device(
            id="20",
            name="Heater",
            room=1,
            power_rating=2000.0,
            power_draw=0.0,
            is_on=False,
            online=True,
        ),
        "30":Device(
            id="30",
            name="AC",
            room=1,
            power_rating=1500.0,
            power_draw=0.0,
            is_on=False,
            online=True,
        ),
        "40":Device(
            id="40",
            name="Kitchen Light 1",
            room=2,
            power_rating=5.0,
            power_draw=0.0,
            is_on=False,
            online=True,
        ),
        "50":Device(
            id="50",
            name="Kitchen Light 2",
            room=2,
            power_rating=5.0,
            power_draw=0.0,
            is_on=False,
            online=True,
        ),
        "60":Device(
            id="60",
            name="Heater",
            room=2,
            power_rating=2000.0,
            power_draw=0.0,
            is_on=False,
            online=True,
        ),
        "70":Device(
            id="70",
            name="Refrigerator",
            room=2,
            power_rating=1000.0,
            power_draw=1000.0,
            is_on=True,
            online=True,
        ),
        "80":Device(
            id="80",
            name="Bedroom Light 1",
            room=3,
            power_rating=5.0,
            power_draw=0.0,
            is_on=False,
            online=True,
        ),
    },
}

_devices = {dev_id:dev for dev_id,dev in _SEED["devices"].items()}


@app.get("/", response_class=HTMLResponse)
def dashboard():
    return HTML


@app.get("/api/devices", response_model=list[Device])
def list_devices():
    with _lock:
        return list(_devices.values())


class Devices:
    _DEVICE_ID = uuid4()

    @staticmethod
    def getId():
        return uuid4()

    #  def getId():
    #     id = Devices._DEVICE_ID
    #     Devices._DEVICE_ID += 10
    #     return id


@app.post("/api/devices", response_model=Device, status_code=201)
def create_device(payload: DeviceCreate):
    # device_id = str(uuid4())
    device_id = str(Devices.getId())

    device = as_device(device_id, payload.name.strip(), payload.power_rating, False)
    with _lock:
        _devices[device_id] = device
    return device


@app.get("/api/devices/{device_id}", response_model=Device)
def get_device(device_id: str):
    with _lock:
        device = _devices.get(device_id)
    if device is None:
        raise HTTPException(status_code=404, detail="Device not found")
    return device


@app.delete("/api/devices/{device_id}", status_code=204)
def delete_device(device_id: str):
    with _lock:
        if _devices.pop(device_id, None) is None:
            raise HTTPException(status_code=404, detail="Device not found")


@app.put("/api/devices/{device_id}/power", response_model=Device)
def update_power(device_id: str, payload: PowerUpdate):
    with _lock:
        old = _devices.get(device_id)
        if old is None:
            raise HTTPException(status_code=404, detail="Device not found")
        updated = as_device(
            old.id,
            old.name,
            payload.power_rating,
            old.is_on
            )
        _devices[device_id] = updated
        return updated


@app.put("/api/devices/{device_id}/on", response_model=Device)
def device_turn_on(device_id: str):
    with _lock:
        old = _devices.get(device_id)
        if old is None:
            raise HTTPException(status_code=404, detail="Device not found")
        updated = as_device(old.id, old.name, old.power_rating, True)
        _devices[device_id] = updated
        return updated


@app.put("/api/devices/{device_id}/off", response_model=Device)
def device_turn_off(device_id: str):
    with _lock:
        old = _devices.get(device_id)
        if old is None:
            raise HTTPException(status_code=404, detail="Device not found")
        updated = as_device(old.id, old.name, old.power_rating, False)
        _devices[device_id] = updated
        return updated


@app.put("/api/devices/{device_id}/state", response_model=Device)
def set_device_state(device_id: str, is_on: bool):
    with _lock:
        old = _devices.get(device_id)
        if old is None:
            raise HTTPException(status_code=404, detail="Device not found")
        updated = as_device(old.id, old.name, old.power_rating, is_on)
        _devices[device_id] = updated
        return updated


HTML = r"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>Smart Device Simulator</title>
<style>
:root{font-family:Inter,system-ui,sans-serif;color:#172033;background:#f3f6fb}
*{box-sizing:border-box}body{margin:0}.wrap{max-width:1000px;margin:40px auto;padding:0 20px}
h1{margin-bottom:6px}.sub{color:#667085;margin-top:0}
.grid{display:grid;grid-template-columns: minmax(260px, .8fr) 1.4fr;gap:20px;margin-top:24px}
.card{background:white;border:1px solid #e3e8f0;border-radius:14px;padding:20px;box-shadow:0 5px 20px #1c31500a}
.row{display:flex;gap:8px}.row input{min-width:0;flex:1}
input,button{font:inherit;border-radius:8px;padding:10px 12px;border:1px solid #d0d5dd}
button{cursor:pointer;background:#253b70;color:white;border:0}button.secondary{background:#edf1f8;color:#253b70}
button.danger{background:#b42318}.device{width:100%;text-align:left;background:#f8faff;color:#172033;border:1px solid #e5eaf2;margin-top:8px}
.device.active{border-color:#456bd8;background:#eef3ff}.device small{display:block;color:#667085;margin-top:4px}
.muted{color:#667085}.hidden{display:none}.stat{font-size:28px;font-weight:700;margin:5px 0 18px}
label{display:block;font-size:14px;color:#475467;margin:16px 0 6px}
.switchline{display:flex;align-items:center;gap:12px;margin:14px 0}
#status{font-weight:600}.pill{padding:4px 9px;border-radius:20px;background:#ecfdf3;color:#027a48;font-size:12px}
.pill.off{background:#f2f4f7;color:#475467}
.note{font-size:13px;color:#667085;margin-top:16px}
@media(max-width:700px){.grid{grid-template-columns:1fr}.wrap{margin:24px auto}}
</style></head>
<body><main class="wrap">
<h1>Smart Device Simulator</h1><p class="sub">Manage simulated devices and monitor their live power draw.</p>
<div class="grid">
<section class="card"><h2>Devices</h2>
<div class="row"><input id="newName" placeholder="Device name" maxlength="80"><button onclick="addDevice()">Add</button></div>
<div id="devices"></div><p class="note">New devices start switched off.</p>
</section>
<section class="card"><div id="empty"><h2>Device details</h2><p class="muted">Select a device from the list to view and manage it.</p></div>
<div id="details" class="hidden"><div class="row" style="justify-content:space-between;align-items:center"><h2 id="name" style="margin:0"></h2><button class="danger" onclick="removeDevice()">Remove</button></div>
<p class="muted" id="id"></p><div class="muted">Current power consumption</div><div class="stat"><span id="current">0</span> W</div>
<div class="switchline"><input type="checkbox" id="powerSwitch" onchange="setState(this.checked)" style="width:20px;height:20px"><span id="status">Off</span></div>
<label for="usage">Configured power usage (watts)</label><div class="row"><input id="usage" type="number" min="0" step="0.1"><button onclick="savePower()">Save</button></div>
<p class="note">Configured usage is the device's draw when on. Current consumption is 0 W while off.</p>
</div></section></div></main>
<script>
let devices=[], selected=null;
async function api(path, options={}) {
 const r=await fetch('/api'+path,{headers:{'Content-Type':'application/json'},...options});
 if(!r.ok){let e='Request failed';try{e=(await r.json()).detail||e}catch{};throw Error(e)}
 if(r.status===204)return null;return r.json();
}
function esc(s){return String(s).replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));}
async function refresh(){
 devices=await api('/devices');
 document.getElementById('devices').innerHTML=devices.length?devices.map(d=>
 `<button class="device ${d.id===selected?'active':''}" onclick="selectDevice('${d.id}')">${esc(d.name)}<small>${d.is_on?'On':'Off'} · ${d.power_draw} W</small></button>`).join(''):'<p class="muted">No devices yet.</p>';
 if(selected){let d=devices.find(x=>x.id===selected);if(d)show(d);else{selected=null;document.getElementById('details').classList.add('hidden');document.getElementById('empty').classList.remove('hidden')}}
}
function show(d){
 document.getElementById('empty').classList.add('hidden');document.getElementById('details').classList.remove('hidden');
 document.getElementById('name').textContent=d.name;document.getElementById('id').textContent='ID: '+d.id;
 document.getElementById('current').textContent=d.power_draw;
 document.getElementById('powerSwitch').checked=d.is_on;
 document.getElementById('status').textContent=d.is_on?'On':'Off';
 document.getElementById('usage').value=d.power_rating;
}
function selectDevice(id){selected=id;refresh()}
async function addDevice(){
 const name=document.getElementById('newName').value.trim();if(!name)return alert('Enter a device name.');
 try{const d=await api('/devices',{method:'POST',body:JSON.stringify({name,power_rating:10})});selected=d.id;document.getElementById('newName').value='';await refresh()}catch(e){alert(e.message)}
}
async function removeDevice(){if(!selected||!confirm('Remove this device?'))return;try{await api('/devices/'+selected,{method:'DELETE'});selected=null;await refresh()}catch(e){alert(e.message)}}
async function setState(on){try{await api('/devices/'+selected+'/state?is_on='+on,{method:'PUT'});await refresh()}catch(e){alert(e.message)}}
async function savePower(){
 const value=Number(document.getElementById('usage').value);if(!Number.isFinite(value)||value<0)return alert('Power usage must be zero or greater.');
 try{await api('/devices/'+selected+'/power',{method:'PUT',body:JSON.stringify({power_rating:value})});await refresh()}catch(e){alert(e.message)}
}
refresh();setInterval(refresh,3000);
</script></body></html>"""


if __name__ == "__main__":
    # init devices:
    # _devices = {dev_id:dev for dev_id,dev in _SEED["devices"].items()}
    
    uvicorn.run("app:app", host="127.0.0.1", port=8008, reload=True)
