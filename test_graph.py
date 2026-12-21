from data.sample_net import build_punjab_corridor, t
from engine.graph import fmt_time


def print_route(label, result):
    if result is None:
        print(f"{label}: No route found.")
        return
    arr, cost, path = result
    print(f"\n{label} -> Arrives {fmt_time(arr)} | Cost: ₹{cost:.0f}")
    for leg in path:
        delay_tag = f" (+{leg.delay_min}m delay)" if leg.delay_min else ""
        print(
            f"  [{leg.trip_id}] {leg.from_station} ({fmt_time(leg.dep_min + leg.delay_min)}) "
            f"-> {leg.to_station} ({fmt_time(leg.arr_min + leg.delay_min)}){delay_tag}"
        )


def main():
    g = build_punjab_corridor()

    # 1. Normal morning (no delays)
    print("=== BEFORE DELAY (Normal Morning) ===")
    normal = g.find_fastest_route("Pathankot", "GNDU", start_time_min=t(5, 15))
    print_route("Fastest Route", normal)

    # 2. Inject a 25-min fog delay on Train 22430 starting at Gurdaspur
    print("\n=== INJECTING +25 MIN FOG DELAY ON TRAIN 22430 AT GURDASPUR ===")
    affected = g.apply_delay("22430", delay_min=25, from_station="Gurdaspur")
    print(f"Propagated delay across {len(affected)} downstream legs.")

    # 3. Check if the original shuttle connection at Amritsar is missed
    batala_leg = g.by_trip["22430"][-1]
    original_shuttle = g.by_trip["AUTO-ASR-1"][0]
    risk = g.check_connection(batala_leg, original_shuttle)
    print(
        f"Connection to {original_shuttle.trip_id} at Amritsar: "
        f"{'MISSED' if risk.missed else 'OK'} (slack: {risk.slack_min} min)"
    )

    # 4. Recalculate optimal route with live delay
    rerouted = g.find_fastest_route("Pathankot", "GNDU", start_time_min=t(5, 15))
    print_route("Rerouted Fastest", rerouted)

    # 5. Show all Pareto-optimal options (time vs cost vs transfers)
    print("\n=== PARETO FRONTIER (Time vs Cost vs Transfers) ===")
    pareto = g.find_pareto_routes("Pathankot", "GNDU", start_time_min=t(5, 15))
    for i, (arr, cost, transfers, path) in enumerate(pareto, 1):
        trips = " -> ".join(dict.fromkeys(leg.trip_id for leg in path))
        print(f"  Option {i}: Arrive {fmt_time(arr)} | ₹{cost:.0f} | {transfers} transfer(s) | Trips: {trips}")


if __name__ == "__main__":
    main()