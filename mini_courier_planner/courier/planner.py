"""Integration: sort -> knapsack -> Dijkstra matrix -> nearest-neighbour route."""
import time

from .models import DEPOT
from .sorting import sort_parcels
from .knapsack import knapsack
from .routing import build_distance_matrix, nearest_neighbor_tour, expand_to_road_path


def plan_trip(parcels, graph, capacity, timings=None):
    """Plan ONE van trip from the given pending parcels.

    Returns a dict with sorted list, chosen parcels, route and distances.
    If `timings` (dict) is passed, per-stage runtimes in seconds are stored in it.
    """
    t = {}

    s = time.perf_counter()
    ordered = sort_parcels(parcels)
    t["1_sorting"] = time.perf_counter() - s

    s = time.perf_counter()
    best_value, chosen, dp = knapsack(ordered, capacity)
    t["2_knapsack_dp"] = time.perf_counter() - s

    stops = [DEPOT] + sorted({p.destination for p in chosen})

    s = time.perf_counter()
    matrix, prevs = build_distance_matrix(graph, stops)
    t["3_dijkstra_matrix"] = time.perf_counter() - s

    s = time.perf_counter()
    tour, length = nearest_neighbor_tour(matrix, DEPOT)
    t["4_nn_tsp"] = time.perf_counter() - s

    road_path = expand_to_road_path(tour, prevs)
    if timings is not None:
        timings.update(t)
    return {
        "sorted": ordered, "chosen": chosen, "best_value": best_value, "dp": dp,
        "stops": stops, "matrix": matrix, "tour": tour, "length": length,
        "road_path": road_path, "timings": t,
        "load": sum(p.weight for p in chosen),
    }


def plan_all_trips(parcels, graph, capacity):
    """Keep dispatching trips until every parcel is assigned.

    Parcels heavier than the van can never be loaded and are reported separately.
    """
    pending = [p for p in parcels if p.weight <= capacity]
    undeliverable = [p for p in parcels if p.weight > capacity]
    trips = []
    while pending:
        trip = plan_trip(pending, graph, capacity)
        if not trip["chosen"]:
            break
        trips.append(trip)
        done = {p.parcel_id for p in trip["chosen"]}
        pending = [p for p in pending if p.parcel_id not in done]
    return trips, undeliverable
