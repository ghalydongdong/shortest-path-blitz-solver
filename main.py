#!/usr/bin/env python3
"""Shortest Path Blitz solver for make.fun.

Single-source shortest path on a large sparse directed graph with
non-negative integer edge weights. Reads one case from /input/<id>.in
and writes one answer per query to /output/<id>.out.

Design (stdlib only):
- One Dijkstra (binary heap) run per distinct query source, stopping as
  soon as every target asked from that source is settled.
- Distances kept in one flat list with a generation stamp per source, so
  no O(N) list is allocated or cleared per source.
- Exact Python ints throughout (path totals can pass 2**53).
- Fast bulk parse: the whole file is split once and mapped to ints.
"""

import os
from heapq import heappush, heappop

INPUT_DIR = "/input"
OUTPUT_DIR = "/output"


def solve(data):
    nums = list(map(int, data.split()))
    n, m, q = nums[0], nums[1], nums[2]
    idx = 3
    adj = [[] for _ in range(n)]
    for _ in range(m):
        u = nums[idx]
        v = nums[idx + 1]
        w = nums[idx + 2]
        idx += 3
        adj[u].append((v, w))
    # Group query indices by source; group target indices per source.
    by_source = {}
    for i in range(q):
        s = nums[idx]
        t = nums[idx + 1]
        idx += 2
        by_source.setdefault(s, []).append((i, t))
    ans = [-1] * q
    if m == 0:
        # No edges: only s == t queries reach (answer 0, the rest -1).
        for s, qlist in by_source.items():
            for i, t in qlist:
                if s == t:
                    ans[i] = 0
        return "\n".join(str(a) for a in ans) + "\n"
    dist = [0] * n
    seen = [0] * n
    mark = 0
    for s, qlist in by_source.items():
        mark += 1
        targets = {}
        for i, t in qlist:
            if t == s:
                ans[i] = 0
            else:
                targets.setdefault(t, []).append(i)
        if not targets:
            continue
        dist[s] = 0
        seen[s] = mark
        heap = [(0, s)]
        remaining = len(targets)
        push = heappush
        pop = heappop
        adj_local = adj
        dist_local = dist
        seen_local = seen
        while heap and remaining:
            d, u = pop(heap)
            if seen_local[u] != mark or dist_local[u] != d:
                continue
            hit = targets.pop(u, None)
            if hit is not None:
                for i in hit:
                    ans[i] = d
                remaining -= 1
                if remaining == 0:
                    break
            for v, w in adj_local[u]:
                nd = d + w
                if seen_local[v] != mark or nd < dist_local[v]:
                    seen_local[v] = mark
                    dist_local[v] = nd
                    push(heap, (nd, v))
    return "\n".join(str(a) for a in ans) + "\n"


def main():
    names = os.listdir(INPUT_DIR)
    name = names[0]
    with open(os.path.join(INPUT_DIR, name), "rb") as f:
        data = f.read()
    out = solve(data)
    base = name[:-3] if name.endswith(".in") else name
    os.makedirs(OUTPUT_DIR, exist_ok=True)
    with open(os.path.join(OUTPUT_DIR, base + ".out"), "w") as f:
        f.write(out)


if __name__ == "__main__":
    main()
