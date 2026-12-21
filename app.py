from fastapi import FastAPI, Query
from fastapi.responses import HTMLResponse
from pydantic import BaseModel

from data.sample_net import build_punjab_corridor, t
from db import clear_live_delays, get_live_delays, init_db, set_live_delay
from engine.graph import fmt_time
from ml.predictor import DelayPredictor

app = FastAPI(title="RailPulse — Pathankot–Amritsar Station-to-Station Optimizer")

predictor = DelayPredictor()
model_r2 = predictor.train()
init_db()

MST_MONTHLY_COST = 230
STATION_COORDS = {
    "Pathankot": [32.2643, 75.6421],
    "Dinanagar": [32.1322, 75.4694],
    "Gurdaspur": [32.0419, 75.4053],
    "Batala": [31.8191, 75.2028],
    "Amritsar": [31.6330, 74.8670],
}


class DelayReport(BaseModel):
    trip_id: str
    delay_min: int


def serialize_leg(leg):
    return {
        "trip_id": leg.trip_id,
        "mode": leg.mode,
        "from_station": leg.from_station,
        "to_station": leg.to_station,
        "dep": fmt_time(leg.dep_min + leg.delay_min),
        "arr": fmt_time(leg.arr_min + leg.delay_min),
        "cost": leg.cost,
        "delay_min": leg.delay_min,
    }


@app.get("/api/optimize")
def optimize(
    from_station: str = Query("Pathankot"),
    to_station: str = Query("Amritsar"),
    start_hour: int = Query(4, ge=0, le=23),
    start_min: int = Query(15, ge=0, le=59),
    month: int = Query(12, ge=1, le=12),
    day_of_week: int = Query(0, ge=0, le=6),
    fog_level: str = Query("clear"),
    use_ml: bool = Query(True),
):
    g = build_punjab_corridor()

    ml_preds = {}
    if use_ml:
        ml_preds = predictor.predict_all_trips(month, day_of_week, fog_level)
        for trip_id, d in ml_preds.items():
            g.apply_delay(trip_id, d)

    live_delays = get_live_delays()
    for trip_id, d in live_delays.items():
        if d > 0:
            g.apply_delay(trip_id, d)

    start_time = t(start_hour, start_min)
    fastest = g.find_fastest_route(from_station, to_station, start_time)
    pareto = g.find_pareto_routes(from_station, to_station, start_time)

    fastest_data = None
    if fastest:
        arr, cost, path = fastest
        max_delay = max((leg.delay_min for leg in path), default=0)
        fastest_data = {
            "arrival": fmt_time(arr),
            "cost": cost,
            "max_delay": max_delay,
            "legs": [serialize_leg(leg) for leg in path],
        }

    pareto_data = []
    for arr, cost, transfers, path in pareto:
        trips = list(dict.fromkeys(leg.trip_id for leg in path))
        pareto_data.append({
            "arrival": fmt_time(arr),
            "cost": cost,
            "transfers": transfers,
            "trips": trips,
            "legs": [serialize_leg(leg) for leg in path],
        })

    return {
        "model_r2": round(model_r2, 3),
        "ml_predictions": ml_preds,
        "live_delays": live_delays,
        "mst_cost": MST_MONTHLY_COST,
        "coords": STATION_COORDS,
        "fastest": fastest_data,
        "pareto": pareto_data,
    }


@app.post("/api/report-delay")
def report_delay(report: DelayReport):
    set_live_delay(report.trip_id, report.delay_min)
    return {"status": "ok", "live_delays": get_live_delays()}


@app.post("/api/reset-delays")
def reset_delays():
    clear_live_delays()
    return {"status": "ok"}


@app.get("/", response_class=HTMLResponse)
def index():
    return """<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0"/>
  <title>RailPulse — Pathankot–Amritsar Station-to-Station Optimizer</title>
  <link rel="stylesheet" href="https://unpkg.com/leaflet@1.9.4/dist/leaflet.css" />
  <script src="https://unpkg.com/leaflet@1.9.4/dist/leaflet.js"></script>
  <style>
    :root {
      --bg: #0f172a;
      --card: #1e293b;
      --border: #334155;
      --text: #f8fafc;
      --muted: #94a3b8;
      --accent: #38bdf8;
      --ok: #22c55e;
      --warn: #f59e0b;
      --bad: #ef4444;
    }
    * { box-sizing: border-box; font-family: system-ui, -apple-system, sans-serif; }
    body { margin: 0; background: var(--bg); color: var(--text); padding: 24px; }
    .container { max-width: 1020px; margin: 0 auto; }
    header { display: flex; justify-content: space-between; align-items: center; margin-bottom: 16px; flex-wrap: wrap; gap: 10px; }
    h1 { margin: 0; font-size: 1.6rem; }
    .badge { background: #0ea5e922; color: var(--accent); border: 1px solid #0ea5e955; padding: 4px 10px; border-radius: 999px; font-size: 0.8rem; }
    .banner { background: #ef444422; border: 1px solid #ef444466; color: #fca5a5; padding: 10px 14px; border-radius: 10px; margin-bottom: 14px; display: none; justify-content: space-between; align-items: center; gap: 10px; font-size: 0.9rem; }
    .grid { display: grid; grid-template-columns: repeat(auto-fit, minmax(150px, 1fr)); gap: 12px; margin-bottom: 16px; align-items: end; }
    .two-col { display: grid; grid-template-columns: 1.15fr 0.85fr; gap: 16px; }
    @media (max-width: 820px) { .two-col { grid-template-columns: 1fr; } }
    .card { background: var(--card); border: 1px solid var(--border); border-radius: 12px; padding: 16px; margin-bottom: 16px; }
    label { display: block; font-size: 0.8rem; color: var(--muted); margin-bottom: 6px; }
    select, input, button {
      width: 100%; padding: 9px 11px; border-radius: 8px;
      border: 1px solid var(--border); background: #0f172a; color: var(--text); font-size: 0.9rem;
    }
    input[type="range"] { padding: 0; }
    button { cursor: pointer; background: var(--accent); color: #0f172a; font-weight: 600; border: none; }
    button:hover { opacity: 0.9; }
    button.secondary { background: transparent; color: var(--muted); border: 1px solid var(--border); }
    .row { display: flex; gap: 10px; align-items: center; flex-wrap: wrap; }
    .leg { display: flex; justify-content: space-between; padding: 8px 12px; border-radius: 8px; background: #0f172a; margin-top: 8px; border-left: 3px solid var(--ok); }
    .leg.delayed { border-left-color: var(--bad); }
    .leg.minor { border-left-color: var(--warn); }
    .delay-pill { color: var(--bad); font-size: 0.8rem; font-weight: 600; }
    .meta { color: var(--muted); font-size: 0.85rem; }
    table { width: 100%; border-collapse: collapse; margin-top: 8px; }
    th, td { text-align: left; padding: 10px 8px; border-bottom: 1px solid var(--border); font-size: 0.9rem; }
    th { color: var(--muted); font-weight: 500; }
    #map { height: 290px; border-radius: 10px; border: 1px solid var(--border); }
    .savings-box { background: #0f172a; border: 1px solid var(--border); border-radius: 10px; padding: 12px; margin-top: 10px; }
    .ok-text { color: var(--ok); font-weight: 600; }
    .warn-text { color: var(--warn); font-weight: 600; }
  </style>
</head>
<body>
  <div class="container">
    <header>
      <div>
        <h1>RailPulse</h1>
        <div class="meta">Pathankot &harr; Amritsar Station-to-Station General/Unreserved Optimizer</div>
      </div>
      <span class="badge" id="r2Badge">ML Model Ready</span>
    </header>

    <div class="banner" id="delayBanner">
      <div id="delayBannerText">Active Live Delays</div>
      <button class="secondary" style="width:auto; padding:5px 12px; color:#fca5a5;" onclick="resetDelays()">Clear All</button>
    </div>

    <div class="card">
      <div class="grid">
        <div>
          <label>From Station</label>
          <select id="fromStation" onchange="refresh()">
            <option value="Pathankot" selected>Pathankot (PTK)</option>
            <option value="Dinanagar">Dinanagar (DNN)</option>
            <option value="Gurdaspur">Gurdaspur (GSP)</option>
            <option value="Batala">Batala (BAT)</option>
            <option value="Amritsar">Amritsar (ASR)</option>
          </select>
        </div>
        <div style="max-width:72px;">
          <label>&nbsp;</label>
          <button class="secondary" onclick="swapStations()" title="Swap From &amp; To">&#8646; Swap</button>
        </div>
        <div>
          <label>To Station</label>
          <select id="toStation" onchange="refresh()">
            <option value="Pathankot">Pathankot (PTK)</option>
            <option value="Dinanagar">Dinanagar (DNN)</option>
            <option value="Gurdaspur">Gurdaspur (GSP)</option>
            <option value="Batala">Batala (BAT)</option>
            <option value="Amritsar" selected>Amritsar (ASR)</option>
          </select>
        </div>
        <div>
          <label>Departure Time</label>
          <input type="time" id="depTime" value="04:45" onchange="refresh()" />
        </div>
        <div>
          <label>Month (Season)</label>
          <select id="month" onchange="refresh()">
            <option value="1">January (Fog Season)</option>
            <option value="2">February</option>
            <option value="4">April</option>
            <option value="7">July (Monsoon)</option>
            <option value="10">October</option>
            <option value="12" selected>December (Fog Season)</option>
          </select>
        </div>
        <div>
          <label>Fog / Visibility</label>
          <select id="fog" onchange="refresh()">
            <option value="clear">Clear</option>
            <option value="light_fog">Light Fog</option>
            <option value="dense_fog">Dense Fog</option>
          </select>
        </div>
        <div>
          <label>ML Delay Forecast</label>
          <select id="useMl" onchange="refresh()">
            <option value="true" selected>On (Seasonal ML)</option>
            <option value="false">Off (Timetable Only)</option>
          </select>
        </div>
      </div>

      <div class="row">
        <div style="flex:1.4; min-width:220px;">
          <label>Inject Live Delay (Real General/Unreserved Train)</label>
          <select id="delayTrip">
            <optgroup label="Pathankot → Amritsar (Down)">
              <option value="74672 PTK-ASR DMU">74672 PTK-ASR DMU (04:30)</option>
              <option value="54612 PTK-ASR PASS">54612 PTK-ASR Passenger (05:00)</option>
              <option value="22430 PTK-DLI EXP (GN)" selected>22430 PTK-DLI Superfast GN (07:00)</option>
              <option value="54614 PTK-ASR PASS">54614 PTK-ASR Passenger (07:20)</option>
              <option value="14804 JAT-BGKT EXP (GN)">14804 JAT-BGKT Express GN (11:40)</option>
              <option value="19416 SVDK-SBIB EXP (GN)">19416 SVDK-SBIB Express GN (14:45)</option>
              <option value="18310 JAT-SBP EXP (GN)">18310 JAT-SBP Express GN (16:57)</option>
              <option value="54616 PTK-ASR PASS">54616 PTK-ASR Passenger (17:30)</option>
              <option value="74676 PTK-ASR DMU">74676 PTK-ASR DMU (19:00)</option>
            </optgroup>
            <optgroup label="Amritsar → Pathankot (Return)">
              <option value="74671 ASR-PTK DMU">74671 ASR-PTK DMU (05:30 Return)</option>
              <option value="54611 ASR-PTK PASS">54611 ASR-PTK Passenger (08:30 Return)</option>
              <option value="54613 ASR-PTK PASS">54613 ASR-PTK Passenger (13:30 Return)</option>
              <option value="22429 DLI-PTK EXP (GN)">22429 DLI-PTK Superfast GN (16:15 Return)</option>
              <option value="54615 ASR-PTK PASS">54615 ASR-PTK Passenger (17:40 Return)</option>
              <option value="74675 ASR-PTK DMU">74675 ASR-PTK DMU (19:15 Return)</option>
            </optgroup>
          </select>
        </div>
        <div style="flex:0.7; min-width:110px;">
          <label>Delay (min)</label>
          <input type="number" id="delayMin" value="25" min="0" max="180" />
        </div>
        <div style="flex:0.7; min-width:130px; padding-top:22px;">
          <button onclick="reportDelay()">Apply Delay</button>
        </div>
        <div style="flex:0.5; min-width:100px; padding-top:22px;">
          <button class="secondary" onclick="resetDelays()">Reset</button>
        </div>
      </div>
    </div>

    <div class="two-col">
      <div>
        <div class="card">
          <div style="display:flex; justify-content:space-between; align-items:center;">
            <h3 style="margin:0;">Fastest Optimal Route</h3>
            <span class="meta" id="fastestSummary">—</span>
          </div>
          <div id="fastestLegs" style="margin-top:10px;"></div>
        </div>

        <div class="card">
          <h3 style="margin:0 0 8px 0;">Pareto Frontier (Time vs. Cost vs. Transfers)</h3>
          <table>
            <thead>
              <tr><th>Arrival</th><th>Cost</th><th>Transfers</th><th>Trips</th></tr>
            </thead>
            <tbody id="paretoBody"></tbody>
          </table>
        </div>
      </div>

      <div>
        <div class="card">
          <h3 style="margin:0 0 10px 0;">Corridor Map (Live Delay Status)</h3>
          <div id="map"></div>
          <div class="meta" style="margin-top:8px;">Green: on time &bull; Amber: &le;15m delay &bull; Red: &gt;15m delay</div>
        </div>

        <div class="card">
          <h3 style="margin:0 0 6px 0;">Pass (MST) vs. Daily Ticket</h3>
          <div class="meta">Pathankot &harr; Amritsar (~107 km, 2nd Class MST approx. ₹<span id="mstCostLabel">230</span>/month)</div>
          <label style="margin-top:12px;">One-way rides per month: <strong id="rideCountVal">24</strong></label>
          <input type="range" id="rideSlider" min="2" max="60" value="24" oninput="updatePassCalc()" />
          <label style="margin-top:10px;">Ticket type</label>
          <select id="ticketType" onchange="updatePassCalc()">
            <option value="25" selected>Passenger / DMU Unreserved (₹25/ride)</option>
            <option value="55">Express General GS (₹55/ride)</option>
            <option value="70">Superfast 22430/22429 General (₹70/ride)</option>
          </select>
          <div class="savings-box" id="passVerdict"></div>
        </div>
      </div>
    </div>
  </div>

  <script>
    let map, routeLayer, markerLayer;
    let currentMstCost = 230;

    function initMap() {
      map = L.map('map').setView([31.95, 75.25], 9);
      L.tileLayer('https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png', {
        maxZoom: 18,
        attribution: '&copy; OpenStreetMap'
      }).addTo(map);
      routeLayer = L.layerGroup().addTo(map);
      markerLayer = L.layerGroup().addTo(map);
    }

    function swapStations() {
      const fromEl = document.getElementById('fromStation');
      const toEl = document.getElementById('toStation');
      const tmp = fromEl.value;
      fromEl.value = toEl.value;
      toEl.value = tmp;
      refresh();
    }

    function updatePassCalc() {
      const rides = parseInt(document.getElementById('rideSlider').value, 10);
      const fare = parseInt(document.getElementById('ticketType').value, 10);
      document.getElementById('rideCountVal').textContent = rides;

      const dailyTotal = rides * fare;
      const diff = dailyTotal - currentMstCost;
      const breakeven = Math.ceil(currentMstCost / fare);
      const el = document.getElementById('passVerdict');

      if (diff > 0) {
        el.innerHTML = `Daily tickets: <strong>₹${dailyTotal}</strong> vs. MST: <strong>₹${currentMstCost}</strong><br><span class="ok-text">Buy the MST — saves ~₹${diff}/month</span> (breaks even at ${breakeven} rides).`;
      } else {
        el.innerHTML = `Daily tickets: <strong>₹${dailyTotal}</strong> vs. MST: <strong>₹${currentMstCost}</strong><br><span class="warn-text">Stick to daily tickets — saves ~₹${Math.abs(diff)}/month</span> (MST pays off after ${breakeven} rides).`;
      }
    }

    function drawMap(coords, fastest) {
      routeLayer.clearLayers();
      markerLayer.clearLayers();

      for (const [name, latlng] of Object.entries(coords)) {
        L.circleMarker(latlng, {
          radius: 6,
          color: '#0f172a',
          weight: 2,
          fillColor: '#38bdf8',
          fillOpacity: 1
        }).bindPopup(`<strong>${name}</strong>`).addTo(markerLayer);
      }

      if (!fastest || !fastest.legs) return;
      for (const leg of fastest.legs) {
        const a = coords[leg.from_station];
        const b = coords[leg.to_station];
        if (!a || !b) continue;
        const color = leg.delay_min > 15 ? '#ef4444' : (leg.delay_min > 0 ? '#f59e0b' : '#22c55e');
        L.polyline([a, b], { color, weight: 5, opacity: 0.9 })
          .bindTooltip(`${leg.trip_id}: ${leg.dep}→${leg.arr}${leg.delay_min ? ` (+${leg.delay_min}m)` : ''}`)
          .addTo(routeLayer);
      }
    }

    async function refresh() {
      const fromStation = document.getElementById('fromStation').value;
      const toStation = document.getElementById('toStation').value;
      const [hh, mm] = document.getElementById('depTime').value.split(':').map(Number);
      const month = document.getElementById('month').value;
      const fog = document.getElementById('fog').value;
      const useMl = document.getElementById('useMl').value;

      const res = await fetch(`/api/optimize?from_station=${encodeURIComponent(fromStation)}&to_station=${encodeURIComponent(toStation)}&start_hour=${hh}&start_min=${mm}&month=${month}&fog_level=${fog}&use_ml=${useMl}`);
      const data = await res.json();

      currentMstCost = data.mst_cost || 230;
      document.getElementById('mstCostLabel').textContent = currentMstCost;
      document.getElementById('r2Badge').textContent = `ML R²: ${data.model_r2}`;

      const banner = document.getElementById('delayBanner');
      const liveEntries = Object.entries(data.live_delays || {});
      if (liveEntries.length > 0) {
        banner.style.display = 'flex';
        document.getElementById('delayBannerText').innerHTML =
          `<strong>Active Live Delays:</strong> ` + liveEntries.map(([k, v]) => `${k} (+${v}m)`).join(' &bull; ');
      } else {
        banner.style.display = 'none';
      }

      const sumEl = document.getElementById('fastestSummary');
      const legsEl = document.getElementById('fastestLegs');

      if (!data.fastest) {
        sumEl.textContent = 'No route available after this time';
        legsEl.innerHTML = '';
      } else {
        sumEl.textContent = `Arrives ${data.fastest.arrival} • ₹${data.fastest.cost}`;
        legsEl.innerHTML = data.fastest.legs.map(l => {
          const cls = l.delay_min > 15 ? 'delayed' : (l.delay_min > 0 ? 'minor' : '');
          return `
            <div class="leg ${cls}">
              <div>
                <strong>[${l.trip_id}]</strong> ${l.from_station} (${l.dep}) &rarr; ${l.to_station} (${l.arr})
                ${l.delay_min > 0 ? `<span class="delay-pill"> +${l.delay_min}m</span>` : ''}
              </div>
              <div class="meta">₹${l.cost}</div>
            </div>
          `;
        }).join('');
      }

      const pBody = document.getElementById('paretoBody');
      pBody.innerHTML = data.pareto.map(p => `
        <tr>
          <td><strong>${p.arrival}</strong></td>
          <td>₹${p.cost}</td>
          <td>${p.transfers}</td>
          <td>${p.trips.join(' &rarr; ')}</td>
        </tr>
      `).join('');

      drawMap(data.coords, data.fastest);
      updatePassCalc();
    }

    async function reportDelay() {
      const trip_id = document.getElementById('delayTrip').value;
      const delay_min = parseInt(document.getElementById('delayMin').value || '0', 10);
      await fetch('/api/report-delay', {
        method: 'POST',
        headers: {'Content-Type': 'application/json'},
        body: JSON.stringify({ trip_id, delay_min })
      });
      refresh();
    }

    async function resetDelays() {
      await fetch('/api/reset-delays', { method: 'POST' });
      refresh();
    }

    initMap();
    refresh();
  </script>
</body>
</html>"""