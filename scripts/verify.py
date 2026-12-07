"""Independent adjacency-power and NetworkX checks of the delivered graphs and results."""
import subprocess
from collections import Counter
from csv import DictReader
from pathlib import Path
import pandas as pd
import numpy as np
import networkx as nx

from graphs import chain, encode
from census import EXPECTED

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"
CHECK = ["tgd", "wiener", "diameter", "max_sigma", "multiple_pairs"]


def matrix_check(block):
    n = int(block.n.iloc[0])
    size = len(block)
    dtype = np.int32 if n <= 20 else (np.int64 if n <= 40 else object)
    v, u = np.tril_indices(n, -1)  # graph6 visits (0,1), (0,2), (1,2), ...
    order = np.arange(len(u))
    codes = np.frombuffer("".join(block.graph6).encode(), dtype=np.uint8).reshape(size, -1)
    if not np.all(codes[:, 0] == n + 63):
        raise AssertionError("incorrect stored order")
    bits = ((codes[:, 1 + order // 6] - 63) >> (5 - order % 6)) & 1
    adj = np.zeros((size, n, n), dtype=dtype)
    adj[:, v, u] = bits
    adj[:, u, v] = bits
    if not np.all(adj.sum(axis=2) == 3):
        raise AssertionError("degree error")
    unseen = np.zeros_like(adj, dtype=bool)
    unseen[:, u, v] = True
    result = np.zeros((size, len(CHECK)), dtype=np.int64)
    walks, d = adj, 1
    # (A^d)[u,v] counts walks. At the first positive d, every such walk is a geodesic.
    while True:
        new = unseen & (walks > 0)
        sigma = np.where(new, walks, 0)
        count = new.sum(axis=(1, 2))
        result[:, 0] += d * sigma.sum(axis=(1, 2), dtype=np.int64)
        result[:, 1] += d * count
        result[:, 2] = np.where(count > 0, d, result[:, 2])
        result[:, 3] = np.maximum(result[:, 3], sigma.max(axis=(1, 2)))
        result[:, 4] += (sigma > 1).sum(axis=(1, 2))
        unseen &= ~new
        if not unseen.any():
            break
        if d == n - 1:
            raise AssertionError("disconnected graph")
        walks = walks @ adj
        d += 1
    if not np.array_equal(result, block[CHECK].to_numpy()):
        raise AssertionError("adjacency-power result disagrees with BFS")


def check_file(filename):
    seen = Counter()
    cols = ["graph6", "n"] + CHECK
    for part in pd.read_csv(DATA / filename, keep_default_na=False, usecols=cols, chunksize=12000):
        for n, g in part.groupby("n", sort=False):
            for i in range(0, len(g), 192):
                matrix_check(g.iloc[i:i + 192])
            seen[n] += len(g)
    print(f"{filename}: adjacency powers matched all {sum(seen.values()):,} records.", flush=True)
    return seen


def cycle_check(row):
    g = nx.from_graph6_bytes(row.graph6.encode())
    cycles = Counter()
    loads = Counter()
    for c in nx.simple_cycles(g, length_bound=6):
        cycles[len(c)] += 1
        for u, v in zip(c, c[1:] + c[:1]):
            loads[tuple(sorted((u, v)))] += 1
    expected = [cycles[k] for k in range(3, 7)] + [
        sum(x >= 2 for x in loads.values()), max(loads.values(), default=0),
        len(list(nx.bridges(g))), nx.girth(g)]
    actual = [row.c3, row.c4, row.c5, row.c6, row.overlap_edges, row.peak_cycle_load,
              row.bridges, row.girth]
    if expected != actual:
        raise AssertionError(f"NetworkX structural check failed on {row.graph6}")


def check_identifications(extreme):
    triangle = nx.complete_bipartite_graph(3, 3)
    neighbors = list(triangle[0])
    triangle.remove_node(0)
    triangle.add_edges_from([(6, 7), (7, 8), (8, 6), *zip([6, 7, 8], neighbors)])
    ring = nx.cycle_graph(5)
    ring.add_edges_from((5+i, 5+(i+1) % 10) for i in range(10))
    for i in range(5):
        ring.add_edges_from([(15+i, i), (15+i, 5+(2*i) % 10), (15+i, 5+(2*i+5) % 10)])
    named = {(6, "min"): nx.circular_ladder_graph(3), (6, "max"): nx.complete_bipartite_graph(3, 3),
             (8, "min"): triangle, (8, "max"): nx.cubical_graph(), (10, "min"): nx.petersen_graph(),
             (12, "max"): nx.circular_ladder_graph(6), (20, "min"): ring}
    for n, word in [(10, "EE"), (14, "EDE"), (16, "EFE"), (18, "EFP"), (20, "EDFE")]:
        named[n, "max"] = nx.Graph(chain(word))
    for (n, side), graph in named.items():
        code = extreme.loc[(extreme.n == n) & extreme[f"tgd_{side}"], "graph6"].item()
        if not nx.is_isomorphic(graph, nx.from_graph6_bytes(code.encode())):
            raise AssertionError(f"identification failed for {n} {side}")
    print(f"Confirmed {len(named)} named or explicitly constructed extremizers by isomorphism.")


def main():
    if check_file("census.csv.gz") != EXPECTED:
        raise AssertionError("census mismatch")
    check_file("search.csv.gz")
    # Compare independent cycle enumeration on all small graphs, all extrema and a fixed sample.
    census = pd.read_csv(DATA / "census.csv.gz", keep_default_na=False)
    sample = census[census.n >= 14].groupby("n", group_keys=False).sample(n=6, random_state=1707)
    extreme = pd.read_csv(DATA / "extremizers.csv", keep_default_na=False)
    check_identifications(extreme)
    best = pd.read_csv(DATA / "search_best.csv", keep_default_na=False)
    structural = pd.concat([census[census.n <= 12], sample, extreme, best]).drop_duplicates("graph6")
    for row in structural.itertuples():
        cycle_check(row)
    for n in (18, 20):
        for side in ("min", "max"):
            a = extreme.loc[(extreme.n == n) & extreme[f"tgd_{side}"], "graph6"].item()
            b = best.loc[(best.n == n) & (best.extreme == side), "graph6"].item()
            if not nx.is_isomorphic(nx.from_graph6_bytes(a.encode()), nx.from_graph6_bytes(b.encode())):
                raise AssertionError("calibration extremizer mismatch")
    print(f"NetworkX matched cycles, overlap, girth and bridges on {len(structural)} graphs.")
    codes = [encode(4*k + 10, chain("E" + "D"*k + "E")) for k in range(14)]
    out = subprocess.run([ROOT / "build/measure"], input="\n".join(codes) + "\n",
                         text=True, capture_output=True, check=True)
    for k, row in enumerate(DictReader(out.stdout.splitlines())):
        assert int(row["tgd"]) == (432*k - 192)*2**k + 74*k + 423
        assert int(row["wiener"]) == 8*k**3 + 60*k**2 + 142*k + 111
    print("Both diamond-chain formulas matched for k=0,...,13 (orders 10 through 62).")


if __name__ == "__main__":
    main()
