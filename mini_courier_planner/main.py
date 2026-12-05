"""Mini-Courier Planner - command line entry point.

    python main.py generate     create sample datasets in data/
    python main.py plan         run the full pipeline on the small dataset (screenshots!)
    python main.py benchmark    run runtime experiments, save charts to outputs/
    python main.py test         run correctness checks
    python main.py all          generate + plan + test + benchmark
"""
import argparse
import os
import subprocess
import sys

from courier.data_gen import (generate_graph, generate_parcels, save_parcels_csv,
                              save_graph_json, load_parcels_csv, load_graph_json)
from courier.knapsack import print_dp_table
from courier.planner import plan_trip, plan_all_trips
from courier.routing import brute_force_tour, nearest_neighbor_tour

DATA = "data"
VAN_CAPACITY_SMALL = 40      # kg
VAN_CAPACITY_LARGE = 300


def banner(text):
    print("\n" + "=" * 70 + f"\n {text}\n" + "=" * 70)


def cmd_generate():
    os.makedirs(DATA, exist_ok=True)
    save_graph_json(generate_graph(12, seed=3), f"{DATA}/small_graph.json")
    save_parcels_csv(generate_parcels(12, 12, seed=3, max_weight=15), f"{DATA}/small_parcels.csv")
    save_graph_json(generate_graph(400, seed=5), f"{DATA}/large_graph.json")
    save_parcels_csv(generate_parcels(1500, 400, seed=5), f"{DATA}/large_parcels.csv")
    print("Datasets written to data/ (small: 12 parcels / 12 nodes, large: 1500 parcels / 400 nodes)")


def cmd_plan(parcels_file=None, graph_file=None, capacity=VAN_CAPACITY_SMALL):
    parcels = load_parcels_csv(parcels_file or f"{DATA}/small_parcels.csv")
    graph = load_graph_json(graph_file or f"{DATA}/small_graph.json")

    banner("PHASE 1 - INPUT DATA")
    print(f"Parcels: {len(parcels)} | City nodes: {len(graph)} (node 0 = depot) | Van capacity: {capacity} kg")
    small = len(parcels) <= 20          # big tables are skipped for large datasets
    if small:
        print(f"\n{'ID':<7}{'Dest':>5}{'Wt(kg)':>8}{'Deadline(h)':>13}{'Priority':>10}")
        for p in parcels:
            print(f"{p.parcel_id:<7}{p.destination:>5}{p.weight:>8}{p.deadline:>13}{p.priority_score:>10}")
        print("\nGraph adjacency list (node: [(neighbour, km), ...])")
        for u in sorted(graph):
            print(f"  {u:>2}: {sorted(graph[u])}")

    trip = plan_trip(parcels, graph, capacity)

    banner("PHASE 2a - PARCELS SORTED BY DEADLINE (then priority)  [merge sort]")
    print(f"{'#':<4}{'ID':<7}{'Deadline(h)':>12}{'Priority':>10}{'Wt(kg)':>8}")
    for i, p in enumerate(trip["sorted"][:15], 1):
        print(f"{i:<4}{p.parcel_id:<7}{p.deadline:>12}{p.priority_score:>10}{p.weight:>8}")

    banner("PHASE 2b - 0/1 KNAPSACK DP TABLE (rows = parcels, cols = capacity kg)")
    if small:
        print_dp_table(trip["sorted"], trip["dp"])
    else:
        print("(table skipped: too large to print - use the small dataset for DP evidence)")

    banner("PHASE 2b - PACKING PLAN FOR TRIP 1")
    print(f"Best total priority value : {trip['best_value']}")
    print(f"Total load                : {trip['load']} / {capacity} kg")
    print("Selected parcels          :")
    for p in trip["chosen"]:
        print(f"   {p.parcel_id}  -> node {p.destination:<3} wt={p.weight:<3} deadline={p.deadline:<3} priority={p.priority_score}")
    left = [p.parcel_id for p in trip["sorted"] if p not in trip["chosen"]]
    print(f"Left for later trips      : {left}")

    banner("PHASE 3 - SHORTEST PATHS (Dijkstra) BETWEEN STOPS")
    stops = trip["stops"]
    print("Stops (depot + customers): ", stops)
    print("\nShortest-distance matrix (km)")
    print("      " + "".join(f"{s:>5}" for s in stops))
    for a in stops:
        print(f"{a:>5} " + "".join(f"{trip['matrix'][a][b]:>5}" for b in stops))

    banner("PHASE 3 - DELIVERY ROUTE (nearest-neighbour TSP)")
    print("Stop order     :", " -> ".join(map(str, trip["tour"])))
    print("Road path      :", " -> ".join(map(str, trip["road_path"])))
    print(f"Route length   : {trip['length']} km")
    if len(stops) <= 9:
        best, best_len = brute_force_tour(trip["matrix"], 0)
        ratio = trip["length"] / best_len if best_len else 1.0
        print(f"Optimal (brute force) : {' -> '.join(map(str, best))}  = {best_len} km")
        print(f"Approximation ratio   : {ratio:.3f}  (1.000 = nearest-neighbour found the optimum)")

    banner("ALL TRIPS NEEDED TO CLEAR EVERY PARCEL")
    trips, bad = plan_all_trips(parcels, graph, capacity)
    for i, t in enumerate(trips, 1):
        print(f"Trip {i}: {len(t['chosen'])} parcels, load {t['load']}/{capacity} kg, "
              f"value {t['best_value']}, route {t['length']} km")
    if bad:
        print("Too heavy for van:", [p.parcel_id for p in bad])
    print(f"Total distance over all trips: {sum(t['length'] for t in trips)} km")

    banner("RUNTIME OF EACH STAGE (this run)")
    for k, v in trip["timings"].items():
        print(f"  {k[2:]:<18} {v * 1000:.4f} ms")


def cmd_benchmark():
    from courier.benchmark import run_benchmarks
    banner("PHASE 4 - PERFORMANCE TESTING")
    charts, csv_path = run_benchmarks("outputs")
    print("\nCharts saved:")
    for c in charts:
        print("  ", c)
    print("Raw numbers :", csv_path)


def cmd_test():
    banner("CORRECTNESS TESTS")
    sys.exit(subprocess.call([sys.executable, "-m", "unittest", "discover", "-s", "tests", "-v"]))


def main():
    ap = argparse.ArgumentParser(description="Mini-Courier Planner")
    ap.add_argument("command", choices=["generate", "plan", "benchmark", "test", "all", "plan-large"])
    args = ap.parse_args()
    if args.command == "generate":
        cmd_generate()
    elif args.command == "plan":
        cmd_plan()
    elif args.command == "plan-large":
        cmd_plan(f"{DATA}/large_parcels.csv", f"{DATA}/large_graph.json", VAN_CAPACITY_LARGE)
    elif args.command == "benchmark":
        cmd_benchmark()
    elif args.command == "test":
        cmd_test()
    else:
        cmd_generate(); cmd_plan(); cmd_benchmark(); cmd_test()


if __name__ == "__main__":
    main()
