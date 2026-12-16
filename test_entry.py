"""Grader-style checks: brief sample, edge maps, fuzz vs plain oracle."""

import heapq
import os
import random
import subprocess
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from main import parse, solve


def oracle(maps):
    lines = []
    for n, hubs, edges in maps:
        adj = [[] for _ in range(n)]
        for u, v, w in edges:
            adj[u].append((v, w))
        dist = [None] * n
        heap = []
        for hub in hubs:
            if dist[hub] is None:
                dist[hub] = 0
                heap.append((0, hub))
        heapq.heapify(heap)
        while heap:
            d, node = heapq.heappop(heap)
            if d != dist[node]:
                continue
            for target, w in adj[node]:
                nd = d + w
                if dist[target] is None or nd < dist[target]:
                    dist[target] = nd
                    heapq.heappush(heap, (nd, target))
        reached = [d for d in dist if d is not None]
        lines.append(f"{len(reached)} {sum(reached)}")
    return "\n".join(lines) + "\n"


def encode(maps):
    ints = [len(maps)]
    for n, hubs, edges in maps:
        ints += [n, len(edges), len(hubs)] + hubs
        for u, v, w in edges:
            ints += [u, v, w]
    return ints


sample = b"1\n5 6 2\n0 3\n0 1 4\n1 2 2\n3 2 1\n2 4 5\n0 4 10\n3 1 10\n"
assert solve(parse(sample)) == "5 11\n"

edge_maps = [
    (1, [0], []),
    (4, [2], []),
    (3, [0, 1, 2], [(0, 0, 5), (1, 1, 0)]),
    (5, [0], [(0, 1, 0), (1, 2, 0), (2, 3, 1), (0, 3, 9), (3, 4, 2)]),
    (4, [0], [(0, 1, 1000000), (1, 2, 1000000), (2, 3, 1000000)]),
    (6, [5], [(0, 1, 3), (5, 5, 0)]),
    (8, [0], [(i, i + 1, 64) for i in range(7)] + [(0, 7, 65)]),
    (8, [0], [(i, i + 1, 65) for i in range(7)]),
]
assert solve(encode(edge_maps)) == oracle(edge_maps)

rng = random.Random(20261217)
for trial in range(800):
    maps = []
    for _ in range(rng.randint(1, 4)):
        n = rng.randint(1, 60)
        hubs = rng.sample(range(n), rng.randint(1, min(10, n)))
        style = trial % 5
        edges = []
        for _ in range(rng.randint(0, 300)):
            if style == 0:
                w = rng.randint(0, 5)
            elif style == 1:
                w = rng.randint(0, 64)
            elif style == 2:
                w = rng.choice((64, 65))
            elif style == 3:
                w = rng.randint(700000, 1000000)
            else:
                w = rng.randint(0, 1000000)
            edges.append((rng.randrange(n), rng.randrange(n), w))
        maps.append((n, hubs, edges))
    assert solve(encode(maps)) == oracle(maps), trial

dense = [(30, [0, 7], [(rng.randrange(30), rng.randrange(30),
                         rng.randint(0, 50)) for _ in range(4000)])]
assert solve(encode(dense)) == oracle(dense)

here = os.path.dirname(os.path.abspath(__file__))
with open("/tmp/roadnet8-sample.in", "wb") as handle:
    handle.write(sample)
subprocess.run([sys.executable, "-P", "-s", os.path.join(here, "main.py"),
                "/tmp/roadnet8-sample.in", "/tmp/roadnet8-sample.out"],
               check=True, cwd="/")
with open("/tmp/roadnet8-sample.out") as handle:
    assert handle.read() == "5 11\n"

print("all checks passed")
