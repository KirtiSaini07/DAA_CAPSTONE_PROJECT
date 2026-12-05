"""Dataset generation + CSV/JSON loading and saving."""
import csv
import json
import random

from .models import Parcel, DEPOT


def generate_graph(n_nodes, seed=1, extra_edge_factor=1.5):
    """Random connected, undirected, weighted graph.

    A random spanning tree guarantees connectivity; extra random roads are
    then added so that several alternative routes exist.
    """
    rng = random.Random(seed)
    graph = {i: [] for i in range(n_nodes)}
    seen = set()

    def add_edge(u, v, w):
        key = (min(u, v), max(u, v))
        if u == v or key in seen:
            return
        seen.add(key)
        graph[u].append((v, w))
        graph[v].append((u, w))

    nodes = list(range(n_nodes))
    rng.shuffle(nodes)
    for i in range(1, n_nodes):                      # spanning tree
        add_edge(nodes[i], nodes[rng.randrange(i)], rng.randint(1, 20))
    for _ in range(int(n_nodes * extra_edge_factor)):  # extra roads
        add_edge(rng.randrange(n_nodes), rng.randrange(n_nodes), rng.randint(1, 20))
    return graph


def generate_parcels(n_parcels, n_nodes, seed=1, max_weight=15, max_deadline=48):
    """Random parcels; destinations are customer nodes 1..n_nodes-1."""
    rng = random.Random(seed)
    return [
        Parcel(
            parcel_id=f"P{i + 1:04d}",
            destination=rng.randint(1, n_nodes - 1),
            weight=rng.randint(1, max_weight),
            deadline=rng.randint(1, max_deadline),
            priority_score=rng.randint(1, 100),
        )
        for i in range(n_parcels)
    ]


# ---------------------------------------------------------------- file I/O
def save_parcels_csv(parcels, path):
    with open(path, "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["parcel_id", "destination", "weight", "deadline", "priority_score"])
        for p in parcels:
            w.writerow([p.parcel_id, p.destination, p.weight, p.deadline, p.priority_score])


def load_parcels_csv(path):
    with open(path, newline="") as f:
        return [
            Parcel(r["parcel_id"], int(r["destination"]), int(r["weight"]),
                   int(r["deadline"]), int(r["priority_score"]))
            for r in csv.DictReader(f)
        ]


def save_graph_json(graph, path):
    edges = sorted({(min(u, v), max(u, v), w) for u, nbrs in graph.items() for v, w in nbrs})
    with open(path, "w") as f:
        json.dump({"n_nodes": len(graph), "depot": DEPOT,
                   "edges": [{"u": u, "v": v, "km": w} for u, v, w in edges]}, f, indent=1)


def load_graph_json(path):
    with open(path) as f:
        data = json.load(f)
    graph = {i: [] for i in range(data["n_nodes"])}
    for e in data["edges"]:
        graph[e["u"]].append((e["v"], e["km"]))
        graph[e["v"]].append((e["u"], e["km"]))
    return graph
