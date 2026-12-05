# Mini-Courier Planner (DAA Capstone)

Python prototype that prioritises parcels, packs a van optimally, finds shortest paths on a
city graph and builds a delivery route. Integrates **merge sort, 0/1 knapsack (DP), Dijkstra and
nearest-neighbour TSP**, and benchmarks each stage.

## Project structure
```
mini_courier_planner/
|-- main.py                  command line entry point
|-- courier/
|   |-- models.py            Parcel dataclass, graph format
|   |-- data_gen.py          dataset generation, CSV/JSON load/save
|   |-- sorting.py           merge sort (+ insertion sort baseline)
|   |-- knapsack.py          0/1 knapsack DP with trace-back
|   |-- routing.py           Dijkstra, distance matrix, NN-TSP, brute-force TSP
|   |-- planner.py           integrates all stages; multi-trip planning
|   `-- benchmark.py         runtime experiments + charts
|-- tests/test_courier.py    correctness checks vs reference solutions
|-- data/                    sample datasets (small + large)
|-- docs/DESIGN.md           Phase 1 design
`-- outputs/                 charts, benchmark_results.csv, run traces
```

## How to run
Requires Python 3.8+ and `matplotlib` (only for charts).
```bash
pip install -r requirements.txt
python main.py generate      # create datasets in data/
python main.py plan          # full pipeline on small dataset (12 parcels)
python main.py plan-large    # same on 1500 parcels / 400 nodes
python main.py test          # correctness tests
python main.py benchmark     # runtime charts -> outputs/
python main.py all           # everything
```

## Results (small dataset: 12 parcels, 12 nodes, van 40 kg)
- Sorting puts the most urgent parcels first (P0003 / P0009, 5 h deadline).
- Knapsack picks 6 parcels, load 39/40 kg, total priority **473**.
- Dijkstra gives the shortest-distance matrix between depot and stops 8, 9, 10, 11.
- Nearest-neighbour route: `0 -> 10 -> 11 -> 9 -> 8 -> 0` = **48 km**; brute-force optimum is 47 km
  (**ratio 1.021**), so the greedy route is within about 2% of optimal here.
- Three trips clear all 12 parcels, 101 km in total.

## Performance findings (see outputs/chart*.png)
| Experiment | Observation | Matches theory |
|---|---|---|
| Sorting 100 -> 3200 parcels | Merge sort ~0.007 s vs insertion sort ~0.34 s at n=3200 | O(n log n) vs O(n^2) |
| Knapsack | Runtime doubles when n or capacity W doubles | O(nW) |
| Dijkstra up to 3200 nodes | Near-linear growth, under 5 ms | O((V+E) log V) |
| Route building | Distance matrix (k Dijkstras) dominates; NN tour is microseconds | O(k(V+E)logV) vs O(k^2) |
| Full pipeline, large data | Dijkstra matrix and knapsack are the bottlenecks; sorting is negligible | - |

## Optimisation ideas
1. **Knapsack memory**: keep a 1-D array (O(W) space) when the chosen list is not needed, or store a keep-bitmap.
2. **Dijkstra matrix**: stop each Dijkstra early once all k stops are settled; run in parallel (multiprocessing).
3. **Better TSP**: add 2-opt improvement after nearest-neighbour, or use Christofides (1.5-approximation).
4. **Sorting**: Python's built-in Timsort is faster in practice; keep merge sort to demonstrate the algorithm.
5. **Time windows**: check that the route reaches each parcel before its deadline (future work).

## Limitations
Nearest-neighbour has no worst-case guarantee; one van; static data; deadlines only affect order, not route feasibility.
