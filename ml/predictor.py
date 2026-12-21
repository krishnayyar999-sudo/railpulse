import random
from dataclasses import dataclass
from typing import Dict
import pandas as pd
from sklearn.ensemble import RandomForestRegressor


@dataclass
class DelayContext:
    trip_id: str
    month: int
    dep_hour: int
    day_of_week: int
    fog_level: str


FOG_MAP = {"clear": 0, "light_fog": 1, "dense_fog": 2}

TRIP_MAP = {
    "74672 PTK-ASR DMU": 0,
    "54612 PTK-ASR PASS": 1,
    "22430 PTK-DLI EXP (GN)": 2,
    "54614 PTK-ASR PASS": 3,
    "14804 JAT-BGKT EXP (GN)": 4,
    "19416 SVDK-SBIB EXP (GN)": 5,
    "18310 JAT-SBP EXP (GN)": 6,
    "54616 PTK-ASR PASS": 7,
    "74676 PTK-ASR DMU": 8,
    "74671 ASR-PTK DMU": 9,
    "54611 ASR-PTK PASS": 10,
    "54613 ASR-PTK PASS": 11,
    "22429 DLI-PTK EXP (GN)": 12,
    "54615 ASR-PTK PASS": 13,
    "74675 ASR-PTK DMU": 14,
}


def generate_synthetic_history(n_samples: int = 1600, seed: int = 42) -> pd.DataFrame:
    rng = random.Random(seed)
    rows = []
    trips = list(TRIP_MAP.keys())

    base_delays = {
        "74672 PTK-ASR DMU": 6,
        "54612 PTK-ASR PASS": 10,
        "22430 PTK-DLI EXP (GN)": 8,
        "54614 PTK-ASR PASS": 12,
        "14804 JAT-BGKT EXP (GN)": 14,
        "19416 SVDK-SBIB EXP (GN)": 12,
        "18310 JAT-SBP EXP (GN)": 11,
        "54616 PTK-ASR PASS": 10,
        "74676 PTK-ASR DMU": 7,
        "74671 ASR-PTK DMU": 7,
        "54611 ASR-PTK PASS": 10,
        "54613 ASR-PTK PASS": 9,
        "22429 DLI-PTK EXP (GN)": 14,
        "54615 ASR-PTK PASS": 11,
        "74675 ASR-PTK DMU": 8,
    }

    for _ in range(n_samples):
        trip = rng.choice(trips)
        month = rng.randint(1, 12)
        dep_hour = rng.choice([4, 5, 7, 8, 11, 13, 14, 16, 17, 19])
        dow = rng.randint(0, 6)

        is_winter = month in (12, 1, 2)
        is_morning = dep_hour <= 8
        r = rng.random()
        if is_winter and is_morning:
            fog = "dense_fog" if r < 0.45 else ("light_fog" if r < 0.85 else "clear")
        elif is_winter:
            fog = "light_fog" if r < 0.4 else "clear"
        else:
            fog = "light_fog" if r < 0.1 else "clear"

        base = base_delays[trip]
        fog_penalty = {"clear": 0, "light_fog": 10, "dense_fog": 28}[fog]

        if "JAT-" in trip or "SVDK-" in trip or "DLI-PTK" in trip:
            base += 5
        if dep_hour in (4, 5, 7, 8):
            fog_penalty += 4
        if dow in (0, 5):
            base += 3

        delay = max(0, int(base + fog_penalty + rng.gauss(0, 4)))
        rows.append({
            "trip_code": TRIP_MAP[trip],
            "month": month,
            "dep_hour": dep_hour,
            "day_of_week": dow,
            "fog_code": FOG_MAP[fog],
            "delay_min": delay,
        })

    return pd.DataFrame(rows)


class DelayPredictor:
    def __init__(self):
        self.model = RandomForestRegressor(n_estimators=120, max_depth=8, random_state=42)
        self.trained = False

    def train(self) -> float:
        df = generate_synthetic_history()
        features = ["trip_code", "month", "dep_hour", "day_of_week", "fog_code"]
        X = df[features]
        y = df["delay_min"]
        self.model.fit(X, y)
        self.trained = True
        return float(self.model.score(X, y))

    def predict_delay(self, ctx: DelayContext) -> int:
        if not self.trained:
            self.train()
        trip_code = TRIP_MAP.get(ctx.trip_id, 0)
        fog_code = FOG_MAP.get(ctx.fog_level, 0)
        X = pd.DataFrame([{
            "trip_code": trip_code,
            "month": ctx.month,
            "dep_hour": ctx.dep_hour,
            "day_of_week": ctx.day_of_week,
            "fog_code": fog_code,
        }])
        pred = self.model.predict(X)[0]
        return max(0, int(round(pred)))

    def predict_all_trips(self, month: int, day_of_week: int, fog_level: str) -> Dict[str, int]:
        default_hours = {
            "74672 PTK-ASR DMU": 4,
            "54612 PTK-ASR PASS": 5,
            "22430 PTK-DLI EXP (GN)": 7,
            "54614 PTK-ASR PASS": 7,
            "14804 JAT-BGKT EXP (GN)": 11,
            "19416 SVDK-SBIB EXP (GN)": 14,
            "18310 JAT-SBP EXP (GN)": 16,
            "54616 PTK-ASR PASS": 17,
            "74676 PTK-ASR DMU": 19,
            "74671 ASR-PTK DMU": 5,
            "54611 ASR-PTK PASS": 8,
            "54613 ASR-PTK PASS": 13,
            "22429 DLI-PTK EXP (GN)": 16,
            "54615 ASR-PTK PASS": 17,
            "74675 ASR-PTK DMU": 19,
        }
        return {
            trip_id: self.predict_delay(DelayContext(trip_id, month, hr, day_of_week, fog_level))
            for trip_id, hr in default_hours.items()
        }