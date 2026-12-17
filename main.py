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
        max_w = 0
        for _ in range(m):
            u = nums[pos]
            v = nums[pos + 1]
            w = nums[pos + 2]
            pos += 3
            if u < n and u != v:
                adj[u].append((v, w))
                if w > max_w:
                    max_w = w
        dist = [-1] * n
        reachable = 0
        total = 0
        if max_w <= 64:
            # Dial's algorithm: integer weights bounded by max_w keep every
            # pending distance inside a circular bucket window, so queue
            # operations are O(1) list appends/pops instead of heap sifts.
            width = max_w + 1
            buckets = [[] for _ in range(width)]
            pending = 0
            for h in hubs:
                if 0 <= h < n and dist[h] != 0:
                    dist[h] = 0
                    buckets[0].append(h)
                    pending += 1
            d = 0
            while pending:
                bucket = buckets[d % width]
                if not bucket:
                    d += 1
                    continue
                u = bucket.pop()
                pending -= 1
                if d != dist[u]:
                    continue
                reachable += 1
                total += d
                for v, w in adj[u]:
                    nd = d + w
                    dv = dist[v]
                    if dv < 0 or nd < dv:
                        dist[v] = nd
                        buckets[nd % width].append(v)
                        pending += 1
        else:
            heap = []
            for h in hubs:
                if 0 <= h < n and dist[h] != 0:
                    dist[h] = 0
                    heap.append((0, h))
            heapq.heapify(heap)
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
