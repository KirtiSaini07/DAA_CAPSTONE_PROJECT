# Phase 1 - Courier Problem Design and Planning

## 1. Problem
A courier van starts at the **depot (node 0)** with a list of pending parcels. Each parcel has a
destination in the city, a weight, a delivery deadline and a priority score. The van can carry only
`CAPACITY` kg per trip. The system must decide **(a)** which parcels go first, **(b)** which parcels
fit in this trip so that total priority is maximised, and **(c)** in what order to visit the
customers so the distance driven is small.

## 2. Data design
| Item          | Format |
|---------------|--------|
| Parcel        | `parcel_id, destination (node), weight (int kg), deadline (hours), priority_score (1-100)` - CSV |
| City graph    | Undirected weighted graph, adjacency list `{node: [(neighbour, km), ...]}` - JSON edge list |
| Depot         | Node `0` |
| Van capacity  | Integer kg (integer so it can index the DP table) |

## 3. Algorithm selection
| Sub-problem | Algorithm | Why this one | Complexity |
|---|---|---|---|
| Prioritise parcels | **Merge sort** (key = deadline asc, priority desc) | Guaranteed O(n log n), stable | O(n log n) time, O(n) space |
| Choose parcels for one trip | **0/1 Knapsack DP** | Parcels cannot be split; greedy by ratio is not always optimal | O(nW) time, O(nW) space |
| Shortest road distance between stops | **Dijkstra** (binary heap) | All road lengths are positive | O((V+E) log V) per source |
| Visiting order | **Nearest-neighbour TSP** | TSP is NP-hard; NN is a fast approximation | O(k^2) |
| Quality check | Brute force TSP (k <= 9 only) | Gives the optimum to measure approximation ratio | O(k!) |
| Baseline for benchmark | Insertion sort | Shows O(n^2) vs O(n log n) | O(n^2) |

## 4. How the pieces work together
```
 parcels.csv + graph.json
          |
          v
 [1] Merge sort ---------> parcels ordered by deadline / priority
          |
          v
 [2] Knapsack DP --------> subset that fits the van with max priority  (one trip)
          |
          v
 [3] Dijkstra x k -------> shortest-distance matrix between depot + customer stops
          |
          v
 [4] Nearest-neighbour --> stop order  depot -> ... -> depot, route length (km)
          |
          v
 remaining parcels go back to step 1 -> next trip, until all delivered
```

## 5. Route-planning logic
1. Stops = depot + the distinct destinations of the selected parcels.
2. Run Dijkstra from every stop to get the real road distance between every pair of stops.
3. Start at the depot; repeatedly drive to the closest unvisited stop; finally return to the depot.
4. Expand each stop-to-stop leg into the actual node-by-node road path using Dijkstra's predecessor map.

## 6. Assumptions
- Roads are two-way with positive km lengths; the graph is connected.
- One van, one trip at a time, always starting and ending at the depot.
- Parcels heavier than the van are reported as undeliverable.
- Priority score is the "value" in the knapsack; deadline decides the sort order (the knapsack sees the sorted list, so ties are broken in favour of urgent parcels).
