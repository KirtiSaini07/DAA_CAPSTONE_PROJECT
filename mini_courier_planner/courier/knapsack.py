"""Phase 2b - Box filling with 0/1 Knapsack (Dynamic Programming).

Each parcel is an item: weight = parcel weight, value = priority_score.
Van capacity = knapsack capacity. We want the subset with the maximum total
priority that fits in the van. Every parcel is taken whole or not at all (0/1).

    dp[i][w] = best value using the first i parcels with capacity w
    dp[i][w] = dp[i-1][w]                                   if weight_i > w
             = max(dp[i-1][w], dp[i-1][w-weight_i] + value_i) otherwise

Time O(n*W), space O(n*W) (full table kept so we can trace back the chosen items).
"""


def knapsack(parcels, capacity):
    n = len(parcels)
    dp = [[0] * (capacity + 1) for _ in range(n + 1)]

    for i in range(1, n + 1):
        wt, val = parcels[i - 1].weight, parcels[i - 1].priority_score
        for w in range(capacity + 1):
            dp[i][w] = dp[i - 1][w]
            if wt <= w and dp[i - 1][w - wt] + val > dp[i][w]:
                dp[i][w] = dp[i - 1][w - wt] + val

    # trace back which parcels were chosen
    chosen, w = [], capacity
    for i in range(n, 0, -1):
        if dp[i][w] != dp[i - 1][w]:          # parcel i was taken
            chosen.append(parcels[i - 1])
            w -= parcels[i - 1].weight
    chosen.reverse()
    return dp[n][capacity], chosen, dp


def print_dp_table(parcels, dp, block=14):
    """Pretty-print the DP table in column blocks so it fits one screenshot.

    Use on small inputs only. Rows = parcels (in sorted order), columns = capacity in kg.
    """
    total = len(dp[0])
    for start in range(0, total, block):
        cols = range(start, min(start + block, total))
        header = "item\\cap " + " ".join(f"{w:>4}" for w in cols)
        print(header)
        print("-" * len(header))
        for i, row in enumerate(dp):
            label = "none" if i == 0 else parcels[i - 1].parcel_id
            print(f"{label:<8} " + " ".join(f"{row[w]:>4}" for w in cols))
        print()
