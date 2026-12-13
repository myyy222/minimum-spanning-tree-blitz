"""Minimum Spanning Tree Blitz solver: Kruskal with lazy bucket sort.

Edges are bucketed by weight magnitude and buckets are processed
lightest first, each sorted only when reached, so the heaviest edges
are usually never sorted at all. Dense graphs bucket by weight digit
count instead and convert a weight to int only when its edge joins
the tree. Union-find uses path halving and union by size; weights and
the total are exact Python integers.
"""

import json
import os

_TABLE = bytes(44 if i in (10, 32) else i for i in range(256))


def solve(data):
    nl = data.find(b"\n")
    head = data[:nl].split()
    n = int(head[0])
    m = int(head[1])
    if n == 1:
        return "0\n"
    if m < n - 1:
        return "-1\n"
    if m > 12 * n:
        return _solve_dense(data, n)
    # Input is plain decimal integers separated by single spaces and
    # newlines, with no leading zeros, so turning the separators into
    # commas makes it a JSON array, which the C json parser reads
    # faster than map(int, data.split()).
    try:
        nums = json.loads(b"[" + data.rstrip().translate(_TABLE) + b"]")
    except ValueError:
        nums = list(map(int, data.split()))
    us = nums[2::3]
    vs = nums[3::3]
    ws = nums[4::3]
    # Small weights bucket by value and need no sort at all; larger
    # weights bucket by their top bits (w >> 52 is monotone in w).
    wmax = max(ws)
    if wmax < 65536:
        buckets = [[] for _ in range(wmax + 1)]
        for i, w in enumerate(ws):
            buckets[w].append(i)
        presorted = True
    else:
        buckets = [[] for _ in range(1024)]
        for i, w in enumerate(ws):
            buckets[w >> 52].append(i)
        presorted = False
    parent = list(range(n))
    size = [1] * n
    total = 0
    taken = 0
    need = n - 1
    for bucket in buckets:
        if not bucket:
            continue
        if not presorted:
            bucket.sort(key=ws.__getitem__)
        for i in bucket:
            u = us[i]
            v = vs[i]
            pu = parent[u]
            pv = parent[v]
            if pu == pv:
                continue
            if pu == u and pv == v:
                ru, rv = u, v
            else:
                ru = u
                while parent[ru] != ru:
                    parent[ru] = parent[parent[ru]]
                    ru = parent[ru]
                rv = v
                while parent[rv] != rv:
                    parent[rv] = parent[parent[rv]]
                    rv = parent[rv]
                if ru == rv:
                    continue
            if size[ru] < size[rv]:
                ru, rv = rv, ru
            parent[rv] = ru
            size[ru] += size[rv]
            total += ws[i]
            taken += 1
            if taken == need:
                return str(total) + "\n"
    return "-1\n"


def _solve_dense(data, n):
    toks = data.split()
    us = list(map(int, toks[2::3]))
    vs = list(map(int, toks[3::3]))
    ws = toks[4::3]
    buckets = [[] for _ in range(20)]
    for i, w in enumerate(ws):
        buckets[len(w)].append(i)
    parent = list(range(n))
    size = [1] * n
    total = 0
    taken = 0
    need = n - 1
    for bucket in buckets:
        if not bucket:
            continue
        bucket.sort(key=ws.__getitem__)
        for i in bucket:
            u = us[i]
            v = vs[i]
            pu = parent[u]
            pv = parent[v]
            if pu == pv:
                continue
            if pu == u and pv == v:
                ru, rv = u, v
            else:
                ru = u
                while parent[ru] != ru:
                    parent[ru] = parent[parent[ru]]
                    ru = parent[ru]
                rv = v
                while parent[rv] != rv:
                    parent[rv] = parent[parent[rv]]
                    rv = parent[rv]
                if ru == rv:
                    continue
            if size[ru] < size[rv]:
                ru, rv = rv, ru
            parent[rv] = ru
            size[ru] += size[rv]
            total += int(ws[i])
            taken += 1
            if taken == need:
                return str(total) + "\n"
    return "-1\n"


def main():
    name = os.listdir("/input")[0]
    with open("/input/" + name, "rb") as f:
        data = f.read()
    out_name = name[:-3] + ".out" if name.endswith(".in") else name + ".out"
    with open("/output/" + out_name, "w") as f:
        f.write(solve(data))


if __name__ == "__main__":
    main()
