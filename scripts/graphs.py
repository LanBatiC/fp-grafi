"""Množice povezav označenih grafov, zapis graph6 in konstrukcije grafov za iskanje ekstremov."""
from itertools import combinations


def edge(u, v):
    return (u, v) if u < v else (v, u)


def edges(pairs):
    return tuple(sorted(edge(u, v) for u, v in pairs))


def encode(n, graph):
    """Zapiše zgornji trikotnik matrike sosednosti po stolpcih v obliki graph6.

    Graf ima lahko največ 62 vozlišč.
    """
    data = bytearray((n * (n - 1) // 2 + 5) // 6)
    for u, v in graph:
        i = v * (v - 1) // 2 + u
        data[i // 6] |= 1 << (5 - i % 6)
    return chr(n + 63) + bytes(v + 63 for v in data).decode("ascii")


def decode(code):
    n = ord(code[0]) - 63
    values = [ord(ch) - 63 for ch in code[1:]]
    pairs = []
    for v in range(1, n):
        for u in range(v):
            i = v * (v - 1) // 2 + u
            if values[i // 6] & (1 << (5 - i % 6)):
                pairs.append((u, v))
    return edges(pairs)


def connected(n, graph):
    adj = [[] for _ in range(n)]
    for u, v in graph:
        adj[u].append(v)
        adj[v].append(u)
    stack, seen = [0], {0}
    while stack:
        for v in adj[stack.pop()]:
            if v not in seen:
                seen.add(v)
                stack.append(v)
    return len(seen) == n


def random_cubic(n, rng):
    # Vsa parjenja polpovezav so enako verjetna. Sprejmemo le enostavne povezane grafe.
    stubs = [v for v in range(n) for _ in range(3)]
    while True:
        rng.shuffle(stubs)
        graph = {edge(u, v) for u, v in zip(stubs[::2], stubs[1::2])}
        if len(graph) == 3 * n // 2 and all(u != v for u, v in graph) and connected(n, graph):
            return tuple(sorted(graph))


def switch(n, graph, rng):
    # Izberemo prvo veljavno zamenjavo. Pred vrednotenjem preverimo povezanost grafa.
    while True:
        first, second = rng.sample(graph, 2)
        a, b = first
        c, d = second
        if len({a, b, c, d}) != 4:
            continue
        if rng.randrange(2):
            c, d = d, c
        x, y = edge(a, c), edge(b, d)
        if x in graph or y in graph:
            continue
        candidate = tuple(sorted(set(graph).difference((first, second)).union((x, y))))
        if connected(n, candidate):
            return candidate


def expansions(n, graph):
    """Podrazdeli dve različni povezavi in poveže novi vozlišči. Tako dobi graf reda n + 2."""
    for e, f in combinations(graph, 2):
        new = [(e[0], n), (e[1], n), (f[0], n + 1), (f[1], n + 1), (n, n + 1)]
        yield tuple(sorted(set(graph).difference((e, f)).union(new)))


def generalized_petersen(q, k):
    return edges([(i, (i + 1) % q) for i in range(q)]
                 + [(i, i + q) for i in range(q)]
                 + [(i + q, (i + k) % q + q) for i in range(q)])


K4 = edges(combinations(range(4), 2))
K33 = edges((i, j) for i in range(3) for j in range(3, 6))
PRISM = generalized_petersen(3, 1)


def cap(graph, removed):
    n = max(v for _, v in graph) + 1
    return n + 1, edges((set(graph) - {removed}) | {(removed[0], n), (removed[1], n)}), n, n


def block(graph, removed):
    return max(v for _, v in graph) + 1, edges(set(graph) - {removed}), *removed


# Vsak zapis vsebuje red grafa, povezave ter levo in desno priključno vozlišče.
CAPS = {"E": cap(K4, (0, 1)), "P": cap(PRISM, (0, 1)),
        "R": cap(PRISM, (0, 3)), "B": cap(K33, (0, 3))}
BLOCKS = {"D": block(K4, (0, 1)), "F": block(K33, (0, 3))}


def chain(word):
    graph, offset, previous = [], 0, None
    for letter in word:
        size, local, left, right = (CAPS | BLOCKS)[letter]
        graph.extend((u + offset, v + offset) for u, v in local)
        if previous is not None:
            graph.append((previous, offset + left))
        previous = offset + right
        offset += size
    return edges(graph)


def chain_words(n):
    def interiors(left):
        if left == 0:
            yield ""
        for letter, (size, *_) in BLOCKS.items():
            if size <= left:
                for rest in interiors(left - size):
                    yield letter + rest

    for a in CAPS:
        for b in CAPS:
            for body in interiors(n - CAPS[a][0] - CAPS[b][0]):
                word = a + body + b
                if word <= word[::-1]:
                    yield word
