"""Phase 2a - Parcel prioritisation.

Merge sort is used as the production sorter: O(n log n) in best, average AND
worst case, and it is stable (parcels with equal keys keep their input order).
Insertion sort is kept only as a slow O(n^2) baseline for the benchmark.
"""


def deadline_priority_key(parcel):
    """Earliest deadline first; if tied, higher priority_score first."""
    return (parcel.deadline, -parcel.priority_score)


def merge_sort(items, key=lambda x: x):
    """Stable merge sort. Time O(n log n), extra space O(n)."""
    if len(items) <= 1:
        return list(items)
    mid = len(items) // 2
    left = merge_sort(items[:mid], key)
    right = merge_sort(items[mid:], key)

    merged, i, j = [], 0, 0
    while i < len(left) and j < len(right):
        if key(left[i]) <= key(right[j]):      # <= keeps the sort stable
            merged.append(left[i]); i += 1
        else:
            merged.append(right[j]); j += 1
    merged.extend(left[i:])
    merged.extend(right[j:])
    return merged


def insertion_sort(items, key=lambda x: x):
    """Baseline for comparison. Time O(n^2) worst/avg, O(n) best, space O(1)."""
    arr = list(items)
    for i in range(1, len(arr)):
        cur = arr[i]
        j = i - 1
        while j >= 0 and key(arr[j]) > key(cur):
            arr[j + 1] = arr[j]
            j -= 1
        arr[j + 1] = cur
    return arr


def sort_parcels(parcels):
    """Return parcels ordered by (deadline asc, priority_score desc)."""
    return merge_sort(parcels, key=deadline_priority_key)
