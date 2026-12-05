"""Phase 3 - Route maker: Dijkstra + nearest-neighbour TSP approximation."""
import heapq
import itertools


def dijkstra(graph, source):
    """Single-source shortest paths with a binary heap.

    Returns (dist, prev). Time O((V + E) log V), space O(V).
    """
    dist = {node: float("inf") for node in graph}
    prev = {node: None for node in graph}
    dist[source] = 0
    heap = [(0, source)]
    while heap:
        d, u = heapq.heappop(heap)
        if d > dist[u]:                 # stale heap entry
            continue
        for v, w in graph[u]:
            nd = d + w
            if nd < dist[v]:
                dist[v] = nd
                prev[v] = u
                heapq.heappush(heap, (nd, v))
    return dist, prev


def reconstruct_path(prev, source, target):
    path, node = [], target
    while node is not None:
        path.append(node)
        node = prev[node]
    path.reverse()
    return path if path and path[0] == source else []


def build_distance_matrix(graph, stops):
    """All-pairs shortest distances between the stops (one Dijkstra per stop).

    Returns (matrix, prevs): matrix[a][b] = shortest km, prevs[a] = predecessor map.
    """
    matrix, prevs = {}, {}
    for s in stops:
        dist, prev = dijkstra(graph, s)
        matrix[s] = {t: dist[t] for t in stops}
        prevs[s] = prev
    return matrix, prevs


def nearest_neighbor_tour(matrix, start):
    """Greedy TSP approximation: always drive to the closest unvisited stop,
    finally return to the depot. Time O(k^2) for k stops. No optimality
    guarantee in general (can be much worse than optimal in adversarial cases)."""
    unvisited = set(matrix) - {start}
    tour, current, length = [start], start, 0
    while unvisited:
        nxt = min(unvisited, key=lambda s: matrix[current][s])
        length += matrix[current][nxt]
        tour.append(nxt)
        unvisited.remove(nxt)
        current = nxt
    length += matrix[current][start]
    tour.append(start)
    return tour, length


def brute_force_tour(matrix, start):
    """Exact TSP by trying every order. O(k!) - only for <= ~9 stops.
    Used to measure how far the nearest-neighbour answer is from optimal."""
    others = [s for s in matrix if s != start]
    best_len, best = float("inf"), None
    for perm in itertools.permutations(others):
        order = (start, *perm, start)
        length = sum(matrix[a][b] for a, b in zip(order, order[1:]))
        if length < best_len:
            best_len, best = length, list(order)
    return best, best_len


def expand_to_road_path(tour, prevs):
    """Turn the stop-to-stop tour into the full node-by-node road path."""
    full = [tour[0]]
    for a, b in zip(tour, tour[1:]):
        full.extend(reconstruct_path(prevs[a], a, b)[1:])
    return full
