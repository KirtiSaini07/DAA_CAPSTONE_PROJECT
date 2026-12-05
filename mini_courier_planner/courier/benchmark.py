"""Phase 4 - Performance testing: runtimes, charts and a results CSV."""
import csv
import os
import time

import matplotlib
matplotlib.use("Agg")                      # draw to files, no window needed
import matplotlib.pyplot as plt

from .data_gen import generate_graph, generate_parcels
from .sorting import merge_sort, insertion_sort, deadline_priority_key
from .knapsack import knapsack
from .routing import dijkstra, build_distance_matrix, nearest_neighbor_tour
from .planner import plan_trip


def _time(fn, repeats=3):
    """Best-of-N wall-clock time in seconds (best-of reduces OS noise)."""
    best = float("inf")
    for _ in range(repeats):
        s = time.perf_counter()
        fn()
        best = min(best, time.perf_counter() - s)
    return best


def _save(fig, out_dir, name):
    path = os.path.join(out_dir, name)
    fig.tight_layout()
    fig.savefig(path, dpi=130)
    plt.close(fig)
    return path


def _line_chart(xs, series, title, xlabel, out_dir, name, logy=False):
    fig, ax = plt.subplots(figsize=(7, 4.2))
    for label, ys in series.items():
        ax.plot(xs, ys, marker="o", label=label)
    ax.set_title(title); ax.set_xlabel(xlabel); ax.set_ylabel("Runtime (seconds)")
    if logy:
        ax.set_yscale("log")
    ax.grid(alpha=.3); ax.legend()
    return _save(fig, out_dir, name)


def run_benchmarks(out_dir="outputs"):
    os.makedirs(out_dir, exist_ok=True)
    rows = []                                  # (experiment, size, algorithm, seconds)
    charts = []

    # 1) Sorting: merge sort vs insertion sort
    sizes = [100, 200, 400, 800, 1600, 3200]
    ms, ins = [], []
    for n in sizes:
        data = generate_parcels(n, 100, seed=n)
        ms.append(_time(lambda: merge_sort(data, deadline_priority_key)))
        ins.append(_time(lambda: insertion_sort(data, deadline_priority_key), repeats=1))
        rows += [("sorting", n, "merge_sort", ms[-1]), ("sorting", n, "insertion_sort", ins[-1])]
        print(f"  sorting   n={n:<5} merge={ms[-1]:.5f}s  insertion={ins[-1]:.5f}s")
    charts.append(_line_chart(sizes, {"Merge sort O(n log n)": ms, "Insertion sort O(n^2)": ins},
                              "Sorting runtime vs number of parcels", "Parcels (n)",
                              out_dir, "chart1_sorting.png"))

    # 2) Knapsack DP: grows with n * capacity
    ns = [50, 100, 200, 400, 800]
    cap = 300
    t_n = []
    for n in ns:
        data = generate_parcels(n, 100, seed=n)
        t_n.append(_time(lambda: knapsack(data, cap), repeats=2))
        rows.append(("knapsack_vs_n", n, f"capacity={cap}", t_n[-1]))
        print(f"  knapsack  n={n:<5} W={cap}  {t_n[-1]:.5f}s")
    caps = [100, 200, 400, 800, 1600]
    t_w = []
    data = generate_parcels(200, 100, seed=7)
    for c in caps:
        t_w.append(_time(lambda: knapsack(data, c), repeats=2))
        rows.append(("knapsack_vs_W", c, "n=200", t_w[-1]))
        print(f"  knapsack  n=200   W={c:<5} {t_w[-1]:.5f}s")
    fig, axes = plt.subplots(1, 2, figsize=(11, 4.2))
    axes[0].plot(ns, t_n, marker="o", color="tab:green")
    axes[0].set_title(f"Knapsack DP: runtime vs n (W={cap})"); axes[0].set_xlabel("Parcels (n)")
    axes[1].plot(caps, t_w, marker="o", color="tab:red")
    axes[1].set_title("Knapsack DP: runtime vs capacity (n=200)"); axes[1].set_xlabel("Capacity W (kg)")
    for ax in axes:
        ax.set_ylabel("Runtime (seconds)"); ax.grid(alpha=.3)
    charts.append(_save(fig, out_dir, "chart2_knapsack.png"))

    # 3) Dijkstra: vs number of nodes
    node_sizes = [100, 200, 400, 800, 1600, 3200]
    t_dij = []
    for v in node_sizes:
        g = generate_graph(v, seed=v)
        t_dij.append(_time(lambda: dijkstra(g, 0)))
        rows.append(("dijkstra", v, "heap_dijkstra", t_dij[-1]))
        print(f"  dijkstra  V={v:<5} {t_dij[-1]:.5f}s")
    charts.append(_line_chart(node_sizes, {"Dijkstra (heap) O((V+E) log V)": t_dij},
                              "Dijkstra runtime vs graph size", "Nodes (V)",
                              out_dir, "chart3_dijkstra.png"))

    # 4) Route building: distance matrix (k Dijkstras) and NN tour
    g = generate_graph(600, seed=11)
    ks = [10, 20, 40, 80, 160]
    t_mat, t_nn = [], []
    for k in ks:
        stops = [0] + list(range(1, k + 1))
        t_mat.append(_time(lambda: build_distance_matrix(g, stops), repeats=1))
        matrix, _ = build_distance_matrix(g, stops)
        t_nn.append(_time(lambda: nearest_neighbor_tour(matrix, 0)))
        rows += [("route", k, "distance_matrix", t_mat[-1]), ("route", k, "nearest_neighbor", t_nn[-1])]
        print(f"  route     stops={k:<4} matrix={t_mat[-1]:.5f}s  NN-tour={t_nn[-1]:.6f}s")
    charts.append(_line_chart(ks, {"Distance matrix (k x Dijkstra)": t_mat, "Nearest-neighbour tour O(k^2)": t_nn},
                              "Route building runtime vs number of stops (V=600)", "Delivery stops (k)",
                              out_dir, "chart4_route.png", logy=True))

    # 5) Full pipeline, small vs large dataset, stage by stage
    configs = {"Small (30 parcels, 15 nodes)": (30, 15, 60),
               "Large (1500 parcels, 400 nodes)": (1500, 400, 300)}
    stage_names = ["1_sorting", "2_knapsack_dp", "3_dijkstra_matrix", "4_nn_tsp"]
    stage_times = {}
    for label, (np_, nn_, capacity) in configs.items():
        parcels = generate_parcels(np_, nn_, seed=5)
        graph = generate_graph(nn_, seed=5)
        tm = {}
        plan_trip(parcels, graph, capacity, timings=tm)
        stage_times[label] = [tm[s] for s in stage_names]
        for s in stage_names:
            rows.append(("pipeline", label, s, tm[s]))
        print(f"  pipeline  {label}: " + "  ".join(f"{s[2:]}={tm[s]:.5f}s" for s in stage_names))
    fig, ax = plt.subplots(figsize=(9, 4.5))
    width = 0.38
    for i, (label, vals) in enumerate(stage_times.items()):
        pos = [x + (i - 0.5) * width for x in range(len(stage_names))]
        bars = ax.bar(pos, vals, width, label=label)
        ax.bar_label(bars, labels=[f"{v*1000:.3f} ms" for v in vals], fontsize=7, padding=2)
    ax.set_xticks(range(len(stage_names)))
    ax.set_xticklabels(["Sorting", "Knapsack DP", "Dijkstra matrix", "NN-TSP"])
    ax.set_yscale("log"); ax.set_ylabel("Runtime (seconds, log scale)")
    ax.set_title("Full pipeline: runtime of each stage"); ax.legend(); ax.grid(alpha=.3, axis="y")
    charts.append(_save(fig, out_dir, "chart5_pipeline_stages.png"))

    csv_path = os.path.join(out_dir, "benchmark_results.csv")
    with open(csv_path, "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["experiment", "size", "algorithm", "seconds"])
        w.writerows(rows)
    return charts, csv_path
