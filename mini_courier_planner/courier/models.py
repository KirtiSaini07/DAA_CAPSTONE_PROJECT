"""Data design (Phase 1): what a parcel is and how the city graph is stored."""
from dataclasses import dataclass


@dataclass(frozen=True)
class Parcel:
    """One parcel to be delivered.

    parcel_id      : unique id, e.g. "P001"
    destination    : node id in the city graph (0 is always the depot)
    weight         : integer kg (integer so it can index the DP table)
    deadline       : hours from now by which it must be delivered (smaller = more urgent)
    priority_score : business value of delivering it in this trip (1..100)
    """
    parcel_id: str
    destination: int
    weight: int
    deadline: int
    priority_score: int


# Graph format: adjacency list  {node: [(neighbour, distance_km), ...]}
# The graph is undirected, so every road appears in both directions.
DEPOT = 0
