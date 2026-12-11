
from collections import deque


def tgd(G):
    """
    Izračuna skupno geodetsko razdaljo povezanega neusmerjenega grafa G.

    Z iskanjem v širino (BFS) prešteje najkrajše poti brez naštevanja.
    Časovna zahtevnost je O(n * (n + m)).
    """

    if not G.is_connected():
        raise ValueError("Graf mora biti povezan.")

    vertices = list(G.vertices())
    n = len(vertices)

    # Z indeksi določimo vrstni red vozlišč v vsakem paru.
    index = {v: i for i, v in enumerate(vertices)}

    total = 0

    # Iz vsakega vozlišča izvedemo iskanje v širino.
    for source in vertices:

        dist = {v: -1 for v in vertices}
        sigma = {v: 0 for v in vertices}

        dist[source] = 0
        sigma[source] = 1

        queue = deque([source])

        while queue:
            u = queue.popleft()

            for v in G.neighbors(u):

                # Prvič odkrijemo vozlišče v.
                if dist[v] == -1:
                    dist[v] = dist[u] + 1
                    sigma[v] = sigma[u]
                    queue.append(v)

                # Našli smo dodatne najkrajše poti skozi vozlišče u.
                elif dist[v] == dist[u] + 1:
                    sigma[v] += sigma[u]

        # Vsak neurejen par upoštevamo samo enkrat.
        for v in vertices:
            if index[v] > index[source]:
                total += dist[v] * sigma[v]

    return total



def wiener_index(G):
    """
    Izračuna Wienerjev indeks povezanega grafa.
    """

    if not G.is_connected():
        raise ValueError("Graf mora biti povezan.")

    vertices = list(G.vertices())
    total = 0

    for i, source in enumerate(vertices):
        dist = {v: -1 for v in vertices}
        dist[source] = 0

        queue = deque([source])

        while queue:
            u = queue.popleft()

            for v in G.neighbors(u):
                if dist[v] == -1:
                    dist[v] = dist[u] + 1
                    queue.append(v)

        # Vsak neurejen par upoštevamo samo enkrat.
        for target in vertices[i + 1:]:
            total += dist[target]

    return total

def count_cycles(G, k):
    """
    Prešteje enostavne cikle dolžine k v grafu G. Vsak cikel upošteva samo enkrat.
    """
    vertices = sorted(G.vertices())
    count = 0

    for start in vertices:
        path = [start]
        visited = {start}

        def dfs(current):
            nonlocal count

            if len(path) == k:
                if G.has_edge(current, start) and path[1] < path[-1]:
                    count += 1
                return

            for v in G.neighbors(current):
                if v > start and v not in visited:
                    visited.add(v)
                    path.append(v)

                    dfs(v)

                    path.pop()
                    visited.remove(v)

        dfs(start)

    return count
