<div align="center">

# RailPulse — Pathankot ↔ Amritsar Transit Optimizer

**A station-to-station commuter optimization dashboard for the ~107 km Pathankot – Dinanagar – Gurdaspur – Batala – Amritsar railway corridor, built for General / Unreserved (GN) daily travel.**

<p>
  <img src="https://img.shields.io/badge/Python-3.10%2B-3776AB?style=for-the-badge&logo=python&logoColor=white" alt="Python" />
  <img src="https://img.shields.io/badge/FastAPI-Backend-009688?style=for-the-badge&logo=fastapi&logoColor=white" alt="FastAPI" />
  <img src="https://img.shields.io/badge/Scikit--Learn-Random%20Forest-F7931E?style=for-the-badge&logo=scikit-learn&logoColor=white" alt="Scikit-Learn" />
  <img src="https://img.shields.io/badge/SQLite-Persistent%20State-003B57?style=for-the-badge&logo=sqlite&logoColor=white" alt="SQLite" />
  <img src="https://img.shields.io/badge/Leaflet.js-Live%20Map-199900?style=for-the-badge&logo=leaflet&logoColor=white" alt="Leaflet" />
</p>

<p>
  <a href="https://github.com/krishnayyar999-sudo/railpulse"><strong>GitHub Repository</strong></a> &bull;
  <a href="http://127.0.0.1:8000"><strong>Local App (after run)</strong></a> &bull;
  <a href="#-run-locally"><strong>Quick Start</strong></a> &bull;
  <a href="#-author"><strong>Author</strong></a>
</p>

</div>

---

## Built for Daily Commuters

Daily travel between **Pathankot (PTK)** and **Amritsar (ASR)**—for university, work, or regular errands—often means dealing with unpredictable winter fog delays, varying fares across train categories, and tight transfer windows. **RailPulse** turns those variables into clear decisions:

- **Beat the Delay:** See which train actually arrives first after factoring in live reported delays and seasonal fog forecasts—not just the printed timetable.
- **Stop Overpaying:** Compare **Passenger/DMU (~₹25)** vs. **Express GS (~₹55)** vs. **Superfast GN (~₹70)** side by side before stepping onto the platform.
- **Smart Pass Math:** Check how many rides per month you need to break even on a **2nd Class Monthly Season Ticket (MST, ~₹230)** compared to buying daily unreserved tickets.

---

## Key Features

| Feature | What It Does |
| :--- | :--- |
| **Two-Way Corridor Routing** | Time-expanded graph supporting both **Down (`PTK → ASR`)** and **Return (`ASR → PTK`)** directions across General/Unreserved trains (including commuter staples like `22430` and `54612`) with a one-click station swap. |
| **Pareto Frontier Optimization** | Simultaneously optimizes **arrival time**, **ticket cost**, and **transfer count**—filtering out strictly worse route options. |
| **Seasonal Fog & Delay ML** | Uses a Scikit-learn `RandomForestRegressor` trained on synthetic winter fog and corridor variance patterns to estimate expected delays. |
| **Persistent Live Delays (SQLite)** | Reported or injected delays are saved in `railpulse.db` and persist across server restarts so corridor state is never lost on reload. |
| **Interactive Corridor Map** | Leaflet.js map rendering corridor legs with color-coded live status: **Green** (On time), **Amber** (Minor delay, ≤ 15 min), and **Red** (Major delay, > 15 min). |
| **MST vs. Daily Calculator** | Computes monthly single-ticket spend vs. a ~₹230 MST and highlights the exact breakeven ride count. |

---

## Tech Stack & Project Structure

| Layer | Technologies |
| :--- | :--- |
| **Backend & API** | FastAPI, Uvicorn, Pydantic |
| **Database / State** | SQLite (`sqlite3` via `db.py`) |
| **ML & Data Processing** | Scikit-learn (`RandomForestRegressor`), Pandas |
| **Frontend & Mapping** | Vanilla HTML / CSS / JS, Leaflet.js |

    railpulse/
    ├── app.py              # FastAPI server, time-expanded graph, ML delay model & dashboard UI
    ├── db.py               # SQLite schema initialization & persistent live-delay CRUD helpers
    ├── requirements.txt    # Python package dependencies
    ├── .gitignore          # Excludes railpulse.db, __pycache__, and virtual environments
    └── README.md           # Project documentation

---

## Run Locally

    # 1. Clone the repository
    git clone https://github.com/krishnayyar999-sudo/railpulse.git
    cd railpulse

    # 2. Install dependencies
    pip install -r requirements.txt

    # 3. Start the FastAPI server
    py -m uvicorn app:app --reload

Open **http://127.0.0.1:8000** in your browser to launch the dashboard.

> **Quick Persistence Test:** Inject a **30-minute delay** on a train (e.g., `22430 PTK-DLI EXP (GN)`), stop the server with `Ctrl + C`, restart it with `py -m uvicorn app:app --reload`, and refresh the browser—the **Active Live Delays** banner remains live via `railpulse.db`.

---

## Author

**Krish Nayyar**  
B.Tech in Computer Science & Engineering (2025–2029)  
Guru Nanak Dev University (GNDU), Amritsar  

<p>
  <a href="https://github.com/krishnayyar999-sudo">
    <img src="https://img.shields.io/badge/GitHub-krishnayyar999--sudo-181717?style=for-the-badge&logo=github&logoColor=white" alt="GitHub" />
  </a>
  <a href="https://www.linkedin.com/in/krish-nayyar-071240420">
    <img src="https://img.shields.io/badge/LinkedIn-Krish%20Nayyar-0A66C2?style=for-the-badge&logo=linkedin&logoColor=white" alt="LinkedIn" />
  </a>
  <a href="https://www.kaggle.com/krishnayyar27">
    <img src="https://img.shields.io/badge/Kaggle-krishnayyar27-20BEFF?style=for-the-badge&logo=kaggle&logoColor=white" alt="Kaggle" />
  </a>
</p>

- **GitHub:** https://github.com/krishnayyar999-sudo
- **LinkedIn:** https://www.linkedin.com/in/krish-nayyar-071240420
- **Kaggle:** https://www.kaggle.com/krishnayyar27
- **Repository:** https://github.com/krishnayyar999-sudo/railpulse

---

<div align="center">
  <sub>Built to make daily Pathankot–Amritsar commuting more predictable, transparent, and data-driven.</sub>
</div>
