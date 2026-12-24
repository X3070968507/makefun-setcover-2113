import os
import sys
sys.setrecursionlimit(10000)


def solve_one(U, masks):
    full = (1 << U) - 1
    # Deduplicate, drop empty sets.
    masks = list({m for m in masks if m})
    union = 0
    for m in masks:
        union |= m
    if union != full:
        return -1
    if full in masks:
        return 1
    # Drop dominated sets: a set contained in another is never needed
    # in some optimal cover (swap it for the larger set).
    masks.sort(key=int.bit_count, reverse=True)
    keep = []
    for m in masks:
        dominated = False
        for big in keep:
            if m & ~big == 0:
                dominated = True
                break
        if not dominated:
            keep.append(m)
    masks = keep
    max_size = masks[0].bit_count()

    # Greedy upper bound.
    uncovered = full
    ub = 0
    while uncovered:
        best = max(masks, key=lambda m: (m & uncovered).bit_count())
        uncovered &= ~best
        ub += 1
    lb = -(-U // max_size)
    if lb == ub:
        return ub

    # Sets covering each element, elements ordered by fewest choices.
    elem_sets = [[] for _ in range(U)]
    for m in masks:
        mm = m
        while mm:
            low = mm & -mm
            elem_sets[low.bit_length() - 1].append(m)
            mm ^= low
    elem_order = sorted(range(U), key=lambda e: len(elem_sets[e]))

    # Decision search: can `uncovered` be covered with k more sets?
    # Branch on an uncovered element: some chosen set must contain it.
    failed = {}

    def dfs(uncovered, k):
        if not uncovered:
            return True
        if k == 0:
            return False
        if -(-uncovered.bit_count() // max_size) > k:
            return False
        prev = failed.get(uncovered)
        if prev is not None and prev >= k:
            return False
        # Uncovered element with fewest covering sets.
        for e in elem_order:
            if uncovered >> e & 1:
                break
        cands = sorted(elem_sets[e],
                       key=lambda m: (m & uncovered).bit_count(),
                       reverse=True)
        for m in cands:
            if dfs(uncovered & ~m, k - 1):
                return True
        if prev is None or k > prev:
            failed[uncovered] = k
        return False

    for k in range(lb, ub):
        if dfs(full, k):
            return k
    return ub


def solve(data):
    nums = list(map(int, data.split()))
    if not nums:
        return b""
    t = nums[0]
    pos = 1
    out = []
    for _ in range(t):
        U = nums[pos]
        M = nums[pos + 1]
        pos += 2
        masks = []
        for _ in range(M):
            k = nums[pos]
            pos += 1
            mask = 0
            for _ in range(k):
                mask |= 1 << nums[pos]
                pos += 1
            masks.append(mask)
        out.append(str(solve_one(U, masks)))
    return ("\n".join(out) + "\n").encode()


def main():
    # Grader mode: one file in /input, answer to /output with same id.
    try:
        names = os.listdir("/input")
    except OSError:
        names = []
    name = None
    for n in names:
        if n.endswith(".in"):
            name = n
            break
    if name is not None:
        with open(os.path.join("/input", name), "rb") as f:
            data = f.read()
        result = solve(data)
        os.makedirs("/output", exist_ok=True)
        with open(os.path.join("/output", name[:-3] + ".out"), "wb") as f:
            f.write(result)
    else:
        sys.stdout.buffer.write(solve(sys.stdin.buffer.read()))


if __name__ == "__main__":
    main()
