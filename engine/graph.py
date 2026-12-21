from dataclasses import dataclass, field
from typing import List, Dict, Tuple, Optional
import heapq


@dataclass(frozen=True)
class TransitNode:
    station: str
    time_min: int  # Minutes since midnight (e.g., 360 = 06:00 AM)


@dataclass
class TripLeg:
    trip_id: str          # e.g., "22430", "54612", "BUS-ASR-01"
    mode: str             # "train" or "bus"
    from_station: str
    to_station: str
    dep_min: int
    arr_min: int
    cost: float           # Ticket fare in INR
    delay_min: int = 0    # Live/predicted delay in minutes


@dataclass
class ConnectionRisk:
    missed: bool
    slack_min: int        # Minutes between arrival and next departure (negative = missed)
    new_arr_min: int
    next_trip_id: str
    next_dep_min: int


class TransitGraph:
    def __init__(self, min_transfer_min: int = 5):
        self.min_transfer_min = min_transfer_min
        self.legs: List[TripLeg] = []
        self.by_station: Dict[str, List[TripLeg]] = {}
        self.by_trip: Dict[str, List[TripLeg]] = {}

    def add_leg(self, leg: TripLeg) -> None:
        self.legs.append(leg)
        self.by_station.setdefault(leg.from_station, []).append(leg)
        self.by_trip.setdefault(leg.trip_id, []).append(leg)

    def apply_delay(self, trip_id: str, delay_min: int, from_station: Optional[str] = None) -> List[TripLeg]:
        """
        Propagates a delay forward along all subsequent stops of a trip.
        Returns the list of affected legs.
        """
        trip_legs = sorted(self.by_trip.get(trip_id, []), key=lambda x: x.dep_min)
        affected = []
        propagating = from_station is None

        for leg in trip_legs:
            if not propagating and leg.from_station == from_station:
                propagating = True
            if propagating:
                leg.delay_min = max(leg.delay_min, delay_min)
                affected.append(leg)
        return affected

    def check_connection(self, incoming: TripLeg, outgoing: TripLeg) -> ConnectionRisk:
        actual_arr = incoming.arr_min + incoming.delay_min
        actual_dep = outgoing.dep_min + outgoing.delay_min
        slack = actual_dep - actual_arr
        return ConnectionRisk(
            missed=slack < self.min_transfer_min,
            slack_min=slack,
            new_arr_min=actual_arr,
            next_trip_id=outgoing.trip_id,
            next_dep_min=actual_dep,
        )

    def find_fastest_route(
        self, start_station: str, end_station: str, start_time_min: int
    ) -> Optional[Tuple[int, float, List[TripLeg]]]:
        """
        Time-dependent Dijkstra that accounts for current delays and transfer buffers.
        Returns (arrival_time_min, total_cost, path_of_legs) or None.
        """
        # Priority queue: (current_time, total_cost, station, prev_trip_id, path)
        pq: List[Tuple[int, float, str, Optional[str], List[TripLeg]]] = [
            (start_time_min, 0.0, start_station, None, [])
        ]
        best_time: Dict[str, int] = {}

        while pq:
            curr_time, cost, station, prev_trip, path = heapq.heappop(pq)

            if station == end_station:
                return curr_time, cost, path

            if station in best_time and curr_time >= best_time[station]:
                continue
            best_time[station] = curr_time

            for leg in self.by_station.get(station, []):
                dep = leg.dep_min + leg.delay_min
                arr = leg.arr_min + leg.delay_min
                buffer = 0 if (prev_trip is None or prev_trip == leg.trip_id) else self.min_transfer_min

                if dep >= curr_time + buffer:
                    heapq.heappush(
                        pq,
                        (arr, cost + leg.cost, leg.to_station, leg.trip_id, path + [leg]),
                    )

        return None

    def find_pareto_routes(
        self, start_station: str, end_station: str, start_time_min: int
    ) -> List[Tuple[int, float, int, List[TripLeg]]]:
        """
        Finds non-dominated routes across (arrival_time, total_cost, transfers).
        """
        candidates: List[Tuple[int, float, int, List[TripLeg]]] = []
        # State: (arr_time, cost, transfers, station, prev_trip, path)
        stack: List[Tuple[int, float, int, str, Optional[str], List[TripLeg]]] = [
            (start_time_min, 0.0, 0, start_station, None, [])
        ]
        visited_stations = set()

        while stack:
            curr_time, cost, transfers, station, prev_trip, path = stack.pop()
            if station == end_station:
                candidates.append((curr_time, cost, transfers, path))
                continue

            if len(path) > 6:  # Prevent excessive hops
                continue

            for leg in self.by_station.get(station, []):
                if any(p.to_station == leg.to_station or p.trip_id == leg.trip_id for p in path if p.to_station == leg.to_station):
                    continue
                dep = leg.dep_min + leg.delay_min
                arr = leg.arr_min + leg.delay_min
                is_transfer = prev_trip is not None and prev_trip != leg.trip_id
                buffer = self.min_transfer_min if is_transfer else 0

                if dep >= curr_time + buffer:
                    stack.append((
                        arr,
                        cost + leg.cost,
                        transfers + (1 if is_transfer else 0),
                        leg.to_station,
                        leg.trip_id,
                        path + [leg],
                    ))

        # Filter to Pareto frontier
        pareto = []
        for c in candidates:
            t, cost, tr, _ = c
            dominated = any(
                (o[0] <= t and o[1] <= cost and o[2] <= tr) and
                (o[0] < t or o[1] < cost or o[2] < tr)
                for o in candidates
            )
            if not dominated and c not in pareto:
                pareto.append(c)

        return sorted(pareto, key=lambda x: (x[0], x[1]))


def fmt_time(minutes: int) -> str:
    h, m = divmod(minutes % (24 * 60), 60)
    return f"{h:02d}:{m:02d}"