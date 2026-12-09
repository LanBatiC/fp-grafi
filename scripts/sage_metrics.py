"""Measure connected simple cubic Sage graphs. Run with sage -python."""
import argparse
import csv
import sys

from sage.all import Graph

FIELDS = ["graph6", "n", "tgd", "wiener", "diameter", "girth", "c3", "c4",
          "c5", "c6", "overlap_edges", "peak_cycle_load", "bridges",
          "max_sigma", "multiple_pairs"]


def distance_sums(neighbors):
    """Count geodesics by their last edge, one BFS per source."""
    n = len(neighbors)
    tgd = wiener = diameter = max_sigma = multiple = 0
    for source in range(n):
        dist = [-1] * n
        sigma = [0] * n
        dist[source], sigma[source] = 0, 1
        queue = [source]
        for u in queue:
            layer = dist[u] + 1
            for v in neighbors[u]:
                if dist[v] < 0:
                    dist[v] = layer
                    queue.append(v)
                if dist[v] == layer:
                    sigma[v] += sigma[u]
        if len(queue) != n:
            raise ValueError("the graph must be connected")
        # Each pair contributes only from the source with the smaller label.
        for v in range(source + 1, n):
            d, paths = dist[v], sigma[v]
            tgd += d * paths
            wiener += d
            multiple += paths > 1
            if paths > max_sigma:
                max_sigma = paths
            if d > diameter:
                diameter = d
    return tgd, wiener, diameter, max_sigma, multiple


def short_cycles(neighbors):
    """Count simple cycles of lengths 3 to 6 and their edge incidences."""
    n = len(neighbors)
    counts = [0] * 7
    # Label an undirected edge by its two endpoints in increasing order.
    incident = [[(v, min(u, v) * n + max(u, v)) for v in row]
                for u, row in enumerate(neighbors)]
    loads = [0] * (n * n)
    path_edges = []

    def extend(start, second, u, visited):
        for v, e in incident[u]:
            # Start at the smallest vertex and select one of the two directions.
            if v == start and second < u:
                counts[len(path_edges) + 1] += 1
                loads[e] += 1
                for path_edge in path_edges:
                    loads[path_edge] += 1
            elif v > start and len(path_edges) < 5 and not (visited & (1 << v)):
                path_edges.append(e)
                extend(start, second, v, visited | (1 << v))
                path_edges.pop()

    for start, row in enumerate(incident):
        for second, e in row:
            if second > start:
                path_edges.append(e)
                extend(start, second, second, (1 << start) | (1 << second))
                path_edges.pop()
    return counts[3:], sum(load >= 2 for load in loads), max(loads)


def measure(graph):
    """Return one row in FIELDS order for a Sage Graph on 4 to 62 vertices.

    Existing labels 0,...,n-1 are preserved in graph6. Other vertex sets
    (including Sage's bit-string labels on cubes) are relabelled on a copy.
    """
    n = graph.order()
    if graph.is_directed() or not 4 <= n <= 62 or n % 2:
        raise ValueError("expected an undirected cubic graph of even order 4 to 62")
    if any(v not in graph for v in range(n)):
        graph = graph.relabel({v: i for i, v in enumerate(graph)}, inplace=False)
    code = graph.graph6_string()  # Sage also checks for loops and multiple edges.
    neighbors = [graph.neighbors(v) for v in range(n)]
    if any(len(row) != 3 for row in neighbors):
        raise ValueError("each vertex must have degree three")
    tgd, wiener, diameter, max_sigma, multiple = distance_sums(neighbors)
    cycles, overlap, peak = short_cycles(neighbors)
    girth = next((k for k, count in enumerate(cycles, 3) if count), None)
    if girth is None:
        girth = graph.girth()
    bridges = sum(1 for _ in graph.bridges(labels=False))
    return [code, n, tgd, wiener, diameter, girth, *cycles, overlap, peak,
            bridges, max_sigma, multiple]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.parse_args()
    out = csv.writer(sys.stdout, lineterminator="\n")
    out.writerow(FIELDS)
    for number, line in enumerate(sys.stdin, 1):
        code = line.strip().removeprefix(">>graph6<<")
        if code:
            try:
                out.writerow(measure(Graph(code, format="graph6")))
            except ValueError as error:
                raise SystemExit(f"graph6 line {number}: {error}") from error


if __name__ == "__main__":
    main()
