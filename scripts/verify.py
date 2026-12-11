"""V okolju SageMath preveri popis grafov, hevristično iskanje in formuli za verige diamantov."""
from collections import Counter
from itertools import combinations
from pathlib import Path
import pandas as pd
import numpy as np
import networkx as nx
from sage.all import Graph

from graphs import chain
from census import EXPECTED

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"
CHECK = ["tgd", "wiener", "diameter", "max_sigma", "multiple_pairs"]


def matrix_check(block):
    n = int(block.n.iloc[0])
    size = len(block)
    dtype = np.int32 if n <= 20 else (np.int64 if n <= 40 else object)
    v, u = np.tril_indices(n, -1)  # Zapis graph6 obravnava pare po vrsti (0,1), (0,2), (1,2), ...
    order = np.arange(len(u))
    codes = np.frombuffer("".join(block.graph6).encode(), dtype=np.uint8).reshape(size, -1)
    if not np.all(codes[:, 0] == n + 63):
        raise AssertionError("Shranjeni red grafa se ne ujema z zapisom graph6.")
    bits = ((codes[:, 1 + order // 6] - 63) >> (5 - order % 6)) & 1
    adj = np.zeros((size, n, n), dtype=dtype)
    adj[:, v, u] = bits
    adj[:, u, v] = bits
    if not np.all(adj.sum(axis=2) == 3):
        raise AssertionError("Vsaj eno vozlišče nima stopnje 3.")
    unseen = np.zeros_like(adj, dtype=bool)
    unseen[:, u, v] = True
    result = np.zeros((size, len(CHECK)), dtype=np.int64)
    walks, d = adj, 1
    # (A^d)[u,v] šteje sprehode dolžine d med u in v.
    # Pri najmanjšem d, za katerega je ta vrednost pozitivna, so vsi ti sprehodi geodetke.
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
            raise AssertionError("Graf ni povezan.")
        walks = walks @ adj
        d += 1
    if not np.array_equal(result, block[CHECK].to_numpy()):
        raise AssertionError("Izračun s potencami matrike sosednosti se ne ujema z iskanjem v širino.")


def check_file(filename):
    seen = Counter()
    cols = ["graph6", "n"] + CHECK
    for part in pd.read_csv(DATA / filename, keep_default_na=False, usecols=cols, chunksize=12000):
        for n, g in part.groupby("n", sort=False):
            for i in range(0, len(g), 192):
                matrix_check(g.iloc[i:i + 192])
            seen[n] += len(g)
    print(f"Izračun s potencami matrike sosednosti je potrdil vseh {sum(seen.values())} "
          f"zapisov v datoteki {filename}.", flush=True)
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
        raise AssertionError(f"Strukturni podatki grafa {row.graph6} se ne ujemajo z izračunom knjižnice NetworkX.")


def sage_pair_check(graph):
    """Preštej geodetke s celoštevilskimi matrikami in razdaljami, ki jih izračuna SageMath."""
    distance = graph.distance_matrix()
    diameter = int(graph.diameter())
    pairs = [[] for _ in range(diameter + 1)]
    for u, v in combinations(range(graph.order()), 2):
        pairs[distance[u, v]].append((u, v))
    adjacency = graph.adjacency_matrix(sparse=False)
    walks = adjacency
    tgd, max_sigma, multiple = 0, 0, 0
    for d in range(1, diameter + 1):
        for u, v in pairs[d]:
            sigma = int(walks[u, v])
            if sigma < 1:
                raise AssertionError("Za par vozlišč s pozitivno razdaljo ni nobene geodetke.")
            tgd += d * sigma
            max_sigma = max(max_sigma, sigma)
            multiple += sigma > 1
        if d < diameter:
            walks = walks * adjacency
    return tgd, int(graph.wiener_index()), diameter, max_sigma, multiple


def check_symmetry(extreme):
    columns = ["graph6", "automorphisms", "vertex_orbits"]
    reference = pd.read_csv(DATA / "symmetry.csv.gz", usecols=columns, keep_default_na=False)
    joined = extreme[["graph6"]].merge(reference, on="graph6", validate="one_to_one", how="left")
    for row in joined.itertuples():
        group = Graph(row.graph6, format="graph6").automorphism_group()
        if (group.order(), len(group.orbits())) != (row.automorphisms, row.vertex_orbits):
            raise AssertionError(f"SageMath in countg sta za simetrije grafa {row.graph6} dobila različne rezultate.")
    print("SageMath je potrdil velikost grupe avtomorfizmov in število orbit "
          f"za {len(joined)} ekstremnih grafov.")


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
            raise AssertionError(f"Ekstremni graf reda {n} ({side}) ni izomorfen pričakovanemu grafu.")
    print(f"S preverjanjem izomorfizma smo prepoznali {len(named)} ekstremnih grafov.")


def main():
    if check_file("census.csv.gz") != EXPECTED:
        raise AssertionError("Število grafov po redih se ne ujema s pričakovanim.")
    check_file("search.csv.gz")
    # Cikle neodvisno preštejemo v vseh majhnih in ekstremnih grafih ter v stalnem vzorcu večjih grafov.
    census = pd.read_csv(DATA / "census.csv.gz", keep_default_na=False)
    sample = census[census.n >= 14].groupby("n", group_keys=False).sample(n=6, random_state=1707)
    extreme = pd.read_csv(DATA / "extremizers.csv", keep_default_na=False)
    check_identifications(extreme)
    check_symmetry(extreme)
    best = pd.read_csv(DATA / "search_best.csv", keep_default_na=False)
    structural = pd.concat([census[census.n <= 12], sample, extreme, best]).drop_duplicates("graph6")
    for row in structural.itertuples():
        cycle_check(row)
        actual = sage_pair_check(Graph(row.graph6, format="graph6"))
        if actual != tuple(getattr(row, field) for field in CHECK):
            raise AssertionError(f"Meritve za graf {row.graph6} se ne ujemajo z izračunom v okolju SageMath.")
    for n in (18, 20):
        for side in ("min", "max"):
            a = extreme.loc[(extreme.n == n) & extreme[f"tgd_{side}"], "graph6"].item()
            b = best.loc[(best.n == n) & (best.extreme == side), "graph6"].item()
            if not nx.is_isomorphic(nx.from_graph6_bytes(a.encode()), nx.from_graph6_bytes(b.encode())):
                raise AssertionError("Kontrolni zagon iskanja je dal drugačen ekstremni graf kot izčrpni popis.")
    print(f"NetworkX je za {len(structural)} grafov potrdil število kratkih ciklov, "
          "njihovo prekrivanje, ožino in število mostov.")
    print(f"SageMath je za {len(structural)} grafov potrdil izračune s potencami "
          "celoštevilskih matrik, Wienerjev indeks in premer.")
    for k in range(14):
        graph = Graph(list(chain("E" + "D" * k + "E")), format="list_of_edges")
        tgd, wiener, *_ = sage_pair_check(graph)
        if tgd != (432*k - 192)*2**k + 74*k + 423 or wiener != 8*k**3 + 60*k**2 + 142*k + 111:
            raise AssertionError(f"Izračun za verigo diamantov se pri k = {k} ne ujema s formulama.")
    print("SageMath je potrdil obe formuli za verige diamantov pri k od 0 do 13 (redi od 10 do 62).")


if __name__ == "__main__":
    main()
