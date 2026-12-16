"""Nearest-hub distances for up to 32 directed road maps, tuned for CPU.

Parse: the input is integers separated by spaces and newlines, so one
bytes.translate turns both separators into commas and the C scanner
from _json reads the whole token stream in a single pass. Decoding as
latin1 skips UTF-8 validation the digits never need, and importing
only C pieces of the standard library keeps startup near an empty
program.

Build: strided slices of the token list hand the C zip iterator the
three road columns at once, so the adjacency walk unpacks one road
per step instead of doing index arithmetic per field. Each road is
one packed integer, target node in the high bits and length in the
low twenty. A map dense enough that parallel roads outnumber node
pairs two to one collapses through a dict first, keeping only the
shortest road per pair, so the search relaxes pairs, not duplicates.
Self roads never improve a distance; the dense collapse drops them.

Search: all hubs seed one Dijkstra, and reachable count and distance
sum accrue as nodes settle, stopping once every node has settled.
Maps whose sampled road lengths are small track their exact longest
road while building; when it stays at most 64 a Dial bucket ring
replaces the heap, storing bare node ids because every entry in a
bucket shares the bucket's distance, and jumping straight to the
nearest pending distance whenever the current bucket runs dry.
Larger lengths use packed-integer heap entries,
distance shifted past the node id, with stale entries recognised
against the distance table.

Distances are exact Python integers, so sums past 2**32 stay correct.
"""

from _heapq import heappop, heappush, heapify
from _json import make_scanner
from posix import O_CREAT, O_RDONLY, O_TRUNC, O_WRONLY, close, listdir
from posix import open as _open
from posix import read as _read
from posix import write as _write
from sys import argv


class _Context:
    """Attributes the C scanner expects on its context object."""

    object_hook = None
    parse_float = float
    parse_int = int
    parse_constant = float
    strict = True
    object_pairs_hook = None
    memo = {}


_scan = make_scanner(_Context())
_TABLE = bytes.maketrans(b" \n", b",,")


def parse(data):
    """Every integer in the input from one C scan.

    The trailing 0 absorbs the final separator-turned-comma; the
    solver walks by the map counts, so that extra value is unused.
    """
    return _scan("[" + data.translate(_TABLE).decode("latin1") + "0]", 0)[0]


def solve(ints):
    lines = []
    i = 1
    push = heappush
    pop = heappop
    for _ in range(ints[0]):
        n = ints[i]
        m = ints[i + 1]
        s = ints[i + 2]
        i += 3
        hubs = ints[i:i + s]
        i += s
        end = i + 3 * m
        adj = [[] for _ in range(n)]
        longest = 10 ** 9
        if m > 2 * n * n and n <= 400:
            best = {}
            for u, v, w in zip(ints[i:end:3], ints[i + 1:end:3],
                               ints[i + 2:end:3]):
                if u != v:
                    key = (u << 13) | v
                    if w < best.get(key, 1 << 30):
                        best[key] = w
            for key, w in best.items():
                adj[key >> 13].append(((key & 8191) << 20) | w)
        else:
            sample = max(ints[i + 2:min(end, i + 192):3], default=0)
            if sample <= 64:
                longest = 0
                for u, v, w in zip(ints[i:end:3], ints[i + 1:end:3],
                                   ints[i + 2:end:3]):
                    if w > longest:
                        longest = w
                    adj[u].append((v << 20) | w)
            else:
                for u, v, w in zip(ints[i:end:3], ints[i + 1:end:3],
                                   ints[i + 2:end:3]):
                    adj[u].append((v << 20) | w)
        i = end
        dist = [1 << 62] * n
        count = 0
        total = 0
        if longest <= 64:
            width = longest + 1
            buckets = [[] for _ in range(width)]
            pending = 0
            for hub in hubs:
                if dist[hub]:
                    dist[hub] = 0
                    buckets[0].append(hub)
                    pending += 1
            current = 0
            while pending:
                bucket = buckets[current % width]
                if not bucket:
                    step = 1
                    while not buckets[(current + step) % width]:
                        step += 1
                    current += step
                    continue
                while bucket:
                    node = bucket.pop()
                    pending -= 1
                    if dist[node] != current:
                        continue
                    count += 1
                    total += current
                    for road in adj[node]:
                        target = road >> 20
                        nd = current + (road & 1048575)
                        if nd < dist[target]:
                            dist[target] = nd
                            buckets[nd % width].append(target)
                            pending += 1
                if count == n:
                    break
                current += 1
        else:
            heap = []
            for hub in hubs:
                if dist[hub]:
                    dist[hub] = 0
                    heap.append(hub)
            heapify(heap)
            while heap:
                key = pop(heap)
                d = key >> 13
                node = key & 8191
                if d != dist[node]:
                    continue
                count += 1
                total += d
                if count == n:
                    break
                for road in adj[node]:
                    target = road >> 20
                    nd = d + (road & 1048575)
                    if nd < dist[target]:
                        dist[target] = nd
                        push(heap, (nd << 13) | target)
        lines.append(f"{count} {total}")
    return "\n".join(lines) + "\n"


def _slurp(path):
    fd = _open(path, O_RDONLY)
    chunks = []
    while True:
        chunk = _read(fd, 1 << 20)
        if not chunk:
            break
        chunks.append(chunk)
    close(fd)
    return b"".join(chunks)


def _dump(path, text):
    fd = _open(path, O_WRONLY | O_CREAT | O_TRUNC, 0o644)
    data = text.encode()
    while data:
        data = data[_write(fd, data):]
    close(fd)


def main():
    try:
        name = listdir("/input")[0]
    except OSError:
        _dump(argv[2], solve(parse(_slurp(argv[1]))))
        return
    answer = solve(parse(_slurp("/input/" + name)))
    out_name = name[:-3] + ".out" if name.endswith(".in") else name + ".out"
    _dump("/output/" + out_name, answer)


if __name__ == "__main__":
    main()
