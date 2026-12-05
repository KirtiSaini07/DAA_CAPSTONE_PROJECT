"""Correctness evidence for Phase 4: every algorithm is checked against a trusted reference."""
import itertools
import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from courier.data_gen import generate_graph, generate_parcels
from courier.sorting import merge_sort, insertion_sort, sort_parcels, deadline_priority_key
from courier.knapsack import knapsack
from courier.routing import (dijkstra, reconstruct_path, build_distance_matrix,
                             nearest_neighbor_tour, brute_force_tour)
from courier.planner import plan_trip, plan_all_trips


class TestSorting(unittest.TestCase):
    def test_merge_sort_matches_python_sorted(self):
        for seed in range(5):
            parcels = generate_parcels(200, 30, seed=seed)
            self.assertEqual(merge_sort(parcels, deadline_priority_key),
                             sorted(parcels, key=deadline_priority_key))

    def test_insertion_sort_matches(self):
        parcels = generate_parcels(100, 30, seed=9)
        self.assertEqual(insertion_sort(parcels, deadline_priority_key),
                         sorted(parcels, key=deadline_priority_key))

    def test_edge_cases(self):
        self.assertEqual(merge_sort([]), [])
        self.assertEqual(merge_sort([5]), [5])
        self.assertEqual(merge_sort([3, 1, 2]), [1, 2, 3])

    def test_most_urgent_first(self):
        out = sort_parcels(generate_parcels(50, 20, seed=2))
        self.assertTrue(all(a.deadline <= b.deadline for a, b in zip(out, out[1:])))


class TestKnapsack(unittest.TestCase):
    @staticmethod
    def brute(parcels, cap):
        best = 0
        for r in range(len(parcels) + 1):
            for combo in itertools.combinations(parcels, r):
                if sum(p.weight for p in combo) <= cap:
                    best = max(best, sum(p.priority_score for p in combo))
        return best

    def test_matches_brute_force(self):
        for seed in range(8):
            parcels = generate_parcels(10, 15, seed=seed)
            for cap in (10, 25, 40):
                value, chosen, _ = knapsack(parcels, cap)
                self.assertEqual(value, self.brute(parcels, cap))
                self.assertLessEqual(sum(p.weight for p in chosen), cap)
                self.assertEqual(sum(p.priority_score for p in chosen), value)

    def test_zero_capacity(self):
        value, chosen, _ = knapsack(generate_parcels(5, 10), 0)
        self.assertEqual((value, chosen), (0, []))


class TestRouting(unittest.TestCase):
    @staticmethod
    def bellman_ford(graph, src):
        dist = {n: float("inf") for n in graph}
        dist[src] = 0
        for _ in range(len(graph) - 1):
            for u in graph:
                for v, w in graph[u]:
                    if dist[u] + w < dist[v]:
                        dist[v] = dist[u] + w
        return dist

    def test_dijkstra_matches_bellman_ford(self):
        for seed in range(5):
            g = generate_graph(40, seed=seed)
            self.assertEqual(dijkstra(g, 0)[0], self.bellman_ford(g, 0))

    def test_path_length_equals_distance(self):
        g = generate_graph(30, seed=4)
        dist, prev = dijkstra(g, 0)
        w = {(u, v): c for u in g for v, c in g[u]}
        for target in g:
            path = reconstruct_path(prev, 0, target)
            self.assertEqual(sum(w[(a, b)] for a, b in zip(path, path[1:])), dist[target])

    def test_nn_never_beats_optimal_and_visits_all(self):
        g = generate_graph(25, seed=6)
        for stops in ([0, 3, 7, 12, 18], [0, 2, 5, 9, 14, 20, 22]):
            m, _ = build_distance_matrix(g, stops)
            tour, length = nearest_neighbor_tour(m, 0)
            _, best = brute_force_tour(m, 0)
            self.assertGreaterEqual(length, best)
            self.assertEqual(sorted(set(tour)), sorted(stops))
            self.assertEqual(tour[0], tour[-1])


class TestPipeline(unittest.TestCase):
    def test_trip_respects_capacity_and_covers_all_parcels(self):
        parcels, graph = generate_parcels(60, 20, seed=1), generate_graph(20, seed=1)
        trip = plan_trip(parcels, graph, 50)
        self.assertLessEqual(trip["load"], 50)
        trips, bad = plan_all_trips(parcels, graph, 50)
        delivered = sum(len(t["chosen"]) for t in trips)
        self.assertEqual(delivered + len(bad), 60)


if __name__ == "__main__":
    unittest.main()
