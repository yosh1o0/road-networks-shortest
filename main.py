"""Shortest routes from dispatch hubs across up to 32 weighted maps.

Each map is answered with one multi-source Dijkstra run seeded with all
of its hubs at distance zero, which yields both the reachable-node count
and the sum of nearest-hub distances in a single pass. Parsing is one
bulk split of the whole input, adjacency is a list of (node, weight)
tuples per node, and the heap carries plain (distance, node) pairs.
Input is the single file in /input, answers go to the matching file in
/output, with a stdin/stdout fallback for local runs.
"""

import heapq
import os
import sys


def solve(data):
    nums = list(map(int, data.split()))
    if not nums:
        return b""
    pos = 0
    maps = nums[pos]
    pos += 1
    out_lines = []
    heappop = heapq.heappop
    heappush = heapq.heappush
    for _ in range(maps):
        n, m, s = nums[pos], nums[pos + 1], nums[pos + 2]
        pos += 3
        hubs = nums[pos : pos + s]
        pos += s
        adj = [[] for _ in range(n)]
        for _ in range(m):
            u = nums[pos]
            v = nums[pos + 1]
            w = nums[pos + 2]
            pos += 3
            if u < n:
                adj[u].append((v, w))
        dist = [-1] * n
        heap = []
        for h in hubs:
            if 0 <= h < n and dist[h] != 0:
                dist[h] = 0
                heap.append((0, h))
        heapq.heapify(heap)
        reachable = 0
        total = 0
        while heap:
            d, u = heappop(heap)
            if d != dist[u]:
                continue
            reachable += 1
            total += d
            for v, w in adj[u]:
                nd = d + w
                dv = dist[v]
                if dv < 0 or nd < dv:
                    dist[v] = nd
                    heappush(heap, (nd, v))
        out_lines.append(f"{reachable} {total}")
    return ("\n".join(out_lines) + "\n").encode()


def main():
    try:
        names = [name for name in os.listdir("/input") if name.endswith(".in")]
    except OSError:
        names = []
    if names:
        name = sorted(names)[0]
        with open(os.path.join("/input", name), "rb") as fh:
            data = fh.read()
        os.makedirs("/output", exist_ok=True)
        with open(os.path.join("/output", name[:-3] + ".out"), "wb") as fh:
            fh.write(solve(data))
    else:
        sys.stdout.buffer.write(solve(sys.stdin.buffer.read()))


if __name__ == "__main__":
    main()
