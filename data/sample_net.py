from engine.graph import TransitGraph, TripLeg


def t(hh: int, mm: int) -> int:
    """Convert HH:MM (24-hour) to minutes since midnight."""
    return hh * 60 + mm


def build_punjab_corridor() -> TransitGraph:
    g = TransitGraph(min_transfer_min=5)

    # ==========================================================
    # PATHANKOT -> AMRITSAR (DOWN)
    # ==========================================================

    # --- 74672 PTK-ASR DMU (Unreserved GN: ₹25 total) ---
    g.add_leg(TripLeg("74672 PTK-ASR DMU", "train", "Pathankot", "Dinanagar", t(4, 30), t(4, 58), cost=10))
    g.add_leg(TripLeg("74672 PTK-ASR DMU", "train", "Dinanagar", "Gurdaspur", t(5, 0), t(5, 22), cost=5))
    g.add_leg(TripLeg("74672 PTK-ASR DMU", "train", "Gurdaspur", "Batala", t(5, 24), t(6, 15), cost=5))
    g.add_leg(TripLeg("74672 PTK-ASR DMU", "train", "Batala", "Amritsar", t(6, 17), t(7, 20), cost=5))

    # --- 54612 PTK-ASR Passenger (Unreserved GN: ₹25 total) ---
    g.add_leg(TripLeg("54612 PTK-ASR PASS", "train", "Pathankot", "Dinanagar", t(5, 0), t(5, 25), cost=10))
    g.add_leg(TripLeg("54612 PTK-ASR PASS", "train", "Dinanagar", "Gurdaspur", t(5, 27), t(5, 50), cost=5))
    g.add_leg(TripLeg("54612 PTK-ASR PASS", "train", "Gurdaspur", "Batala", t(5, 52), t(6, 55), cost=5))
    g.add_leg(TripLeg("54612 PTK-ASR PASS", "train", "Batala", "Amritsar", t(6, 57), t(8, 15), cost=5))

    # --- 22430 PTK-DLI Superfast (General GN: ₹70 total) ---
    g.add_leg(TripLeg("22430 PTK-DLI EXP (GN)", "train", "Pathankot", "Dinanagar", t(7, 0), t(7, 27), cost=15))
    g.add_leg(TripLeg("22430 PTK-DLI EXP (GN)", "train", "Dinanagar", "Gurdaspur", t(7, 29), t(7, 39), cost=10))
    g.add_leg(TripLeg("22430 PTK-DLI EXP (GN)", "train", "Gurdaspur", "Batala", t(7, 41), t(8, 21), cost=20))
    g.add_leg(TripLeg("22430 PTK-DLI EXP (GN)", "train", "Batala", "Amritsar", t(8, 23), t(9, 0), cost=25))

    # --- 54614 PTK-ASR Passenger (Unreserved GN: ₹25 total) ---
    g.add_leg(TripLeg("54614 PTK-ASR PASS", "train", "Pathankot", "Gurdaspur", t(7, 20), t(8, 25), cost=10))
    g.add_leg(TripLeg("54614 PTK-ASR PASS", "train", "Gurdaspur", "Batala", t(8, 27), t(9, 30), cost=10))
    g.add_leg(TripLeg("54614 PTK-ASR PASS", "train", "Batala", "Amritsar", t(9, 32), t(10, 45), cost=5))

    # --- 14804 JAT-BGKT Express (General GS coach: ~₹55) ---
    g.add_leg(TripLeg("14804 JAT-BGKT EXP (GN)", "train", "Pathankot", "Amritsar", t(11, 40), t(14, 50), cost=55))

    # --- 19416 SVDK-SBIB Express (General GS coach: ~₹55) ---
    g.add_leg(TripLeg("19416 SVDK-SBIB EXP (GN)", "train", "Pathankot", "Amritsar", t(14, 45), t(17, 10), cost=55))

    # --- 18310 JAT-SBP Express (General GS coach: ~₹55) ---
    g.add_leg(TripLeg("18310 JAT-SBP EXP (GN)", "train", "Pathankot", "Amritsar", t(16, 57), t(20, 0), cost=55))

    # --- 54616 PTK-ASR Passenger (Unreserved GN: ₹25 total) ---
    g.add_leg(TripLeg("54616 PTK-ASR PASS", "train", "Pathankot", "Amritsar", t(17, 30), t(20, 30), cost=25))

    # --- 74676 PTK-ASR DMU (Unreserved GN: ₹25 total) ---
    g.add_leg(TripLeg("74676 PTK-ASR DMU", "train", "Pathankot", "Amritsar", t(19, 0), t(21, 35), cost=25))

    # ==========================================================
    # AMRITSAR -> PATHANKOT (UP / RETURN)
    # ==========================================================

    # --- 74671 ASR-PTK DMU (Morning return, Unreserved GN: ₹25) ---
    g.add_leg(TripLeg("74671 ASR-PTK DMU", "train", "Amritsar", "Batala", t(5, 30), t(6, 25), cost=5))
    g.add_leg(TripLeg("74671 ASR-PTK DMU", "train", "Batala", "Gurdaspur", t(6, 27), t(7, 15), cost=5))
    g.add_leg(TripLeg("74671 ASR-PTK DMU", "train", "Gurdaspur", "Dinanagar", t(7, 17), t(7, 40), cost=5))
    g.add_leg(TripLeg("74671 ASR-PTK DMU", "train", "Dinanagar", "Pathankot", t(7, 42), t(8, 10), cost=10))

    # --- 54611 ASR-PTK Passenger (Unreserved GN: ₹25) ---
    g.add_leg(TripLeg("54611 ASR-PTK PASS", "train", "Amritsar", "Batala", t(8, 30), t(9, 40), cost=5))
    g.add_leg(TripLeg("54611 ASR-PTK PASS", "train", "Batala", "Gurdaspur", t(9, 42), t(10, 40), cost=5))
    g.add_leg(TripLeg("54611 ASR-PTK PASS", "train", "Gurdaspur", "Dinanagar", t(10, 42), t(11, 5), cost=5))
    g.add_leg(TripLeg("54611 ASR-PTK PASS", "train", "Dinanagar", "Pathankot", t(11, 7), t(11, 35), cost=10))

    # --- 54613 ASR-PTK Passenger (Afternoon, Unreserved GN: ₹25) ---
    g.add_leg(TripLeg("54613 ASR-PTK PASS", "train", "Amritsar", "Batala", t(13, 30), t(14, 35), cost=5))
    g.add_leg(TripLeg("54613 ASR-PTK PASS", "train", "Batala", "Gurdaspur", t(14, 37), t(15, 30), cost=5))
    g.add_leg(TripLeg("54613 ASR-PTK PASS", "train", "Gurdaspur", "Dinanagar", t(15, 32), t(15, 55), cost=5))
    g.add_leg(TripLeg("54613 ASR-PTK PASS", "train", "Dinanagar", "Pathankot", t(15, 57), t(16, 25), cost=10))

    # --- 22429 DLI-PTK Superfast (Evening return, General GN: ₹70) ---
    g.add_leg(TripLeg("22429 DLI-PTK EXP (GN)", "train", "Amritsar", "Batala", t(16, 15), t(16, 52), cost=25))
    g.add_leg(TripLeg("22429 DLI-PTK EXP (GN)", "train", "Batala", "Gurdaspur", t(16, 54), t(17, 30), cost=20))
    g.add_leg(TripLeg("22429 DLI-PTK EXP (GN)", "train", "Gurdaspur", "Dinanagar", t(17, 32), t(17, 45), cost=10))
    g.add_leg(TripLeg("22429 DLI-PTK EXP (GN)", "train", "Dinanagar", "Pathankot", t(17, 47), t(18, 15), cost=15))

    # --- 54615 ASR-PTK Passenger (Evening, Unreserved GN: ₹25) ---
    g.add_leg(TripLeg("54615 ASR-PTK PASS", "train", "Amritsar", "Batala", t(17, 40), t(18, 45), cost=5))
    g.add_leg(TripLeg("54615 ASR-PTK PASS", "train", "Batala", "Gurdaspur", t(18, 47), t(19, 40), cost=5))
    g.add_leg(TripLeg("54615 ASR-PTK PASS", "train", "Gurdaspur", "Dinanagar", t(19, 42), t(20, 5), cost=5))
    g.add_leg(TripLeg("54615 ASR-PTK PASS", "train", "Dinanagar", "Pathankot", t(20, 7), t(20, 35), cost=10))

    # --- 74675 ASR-PTK DMU (Late evening, Unreserved GN: ₹25) ---
    g.add_leg(TripLeg("74675 ASR-PTK DMU", "train", "Amritsar", "Batala", t(19, 15), t(20, 10), cost=5))
    g.add_leg(TripLeg("74675 ASR-PTK DMU", "train", "Batala", "Gurdaspur", t(20, 12), t(21, 0), cost=5))
    g.add_leg(TripLeg("74675 ASR-PTK DMU", "train", "Gurdaspur", "Dinanagar", t(21, 2), t(21, 25), cost=5))
    g.add_leg(TripLeg("74675 ASR-PTK DMU", "train", "Dinanagar", "Pathankot", t(21, 27), t(21, 55), cost=10))

    return g