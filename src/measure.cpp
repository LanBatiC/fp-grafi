// Read one connected cubic graph per graph6 line and write its exact metrics.
#include <algorithm>
#include <array>
#include <cstdint>
#include <iostream>
#include <stdexcept>
#include <string>

constexpr int limit = 62;  // Single-byte graph6 orders, compatible with a vertex bit mask.
struct Edge { int to, id; };
using Wide = std::uint64_t;
struct Graph {
    int n = 0, m = 0;
    std::array<std::array<Edge, 3>, limit> adj{};
};

Graph decode(const std::string& code) {
    if (code.empty()) throw std::runtime_error("empty graph6 record");
    Graph g;
    g.n = static_cast<unsigned char>(code[0]) - 63;
    if (g.n < 4 || g.n > limit || g.n % 2)
        throw std::runtime_error("expected an even order from 4 to 62");
    const int bits = g.n * (g.n - 1) / 2;
    if (static_cast<int>(code.size()) != 1 + (bits + 5) / 6)
        throw std::runtime_error("incorrect graph6 length");
    for (unsigned char ch : code)
        if (ch < 63 || ch > 126) throw std::runtime_error("invalid graph6 byte");
    if (bits % 6 && ((code.back() - 63) & ((1 << (6 - bits % 6)) - 1)))
        throw std::runtime_error("nonzero graph6 padding");
    std::array<int, limit> degree{};
    int bit = 0;
    for (int v = 1; v < g.n; ++v) {
        for (int u = 0; u < v; ++u, ++bit) {
            if (((code[1 + bit / 6] - 63) >> (5 - bit % 6) & 1) == 0) continue;
            if (degree[u] == 3 || degree[v] == 3) throw std::runtime_error("degree exceeds 3");
            g.adj[u][degree[u]++] = {v, g.m};
            g.adj[v][degree[v]++] = {u, g.m++};
        }
    }
    if (std::count(degree.begin(), degree.begin() + g.n, 3) != g.n)
        throw std::runtime_error("graph is not cubic");
    return g;
}

struct Metrics {
    Wide tgd = 0, wiener = 0, max_sigma = 0;
    int diameter = 0, girth = limit + 1, multiple_pairs = 0, bridges = 0;
    std::array<int, 7> cycles{};
    std::array<int, 3 * limit / 2> edge_load{};
};

void distances(const Graph& g, Metrics& m) {
    for (int source = 0; source < g.n; ++source) {
        std::array<int, limit> dist, parent, queue;
        std::array<Wide, limit> sigma{};
        std::fill_n(dist.begin(), g.n, -1);
        dist[source] = 0;
        parent[source] = -1;
        sigma[source] = 1;
        queue[0] = source;
        int tail = 1;
        for (int head = 0; head < tail; ++head) {
            int u = queue[head];
            for (Edge e : g.adj[u]) {
                int v = e.to;
                if (dist[v] < 0) {
                    dist[v] = dist[u] + 1;
                    parent[v] = u;
                    queue[tail++] = v;
                }
                // All predecessors of v occur in the previous BFS layer.
                if (dist[v] == dist[u] + 1) sigma[v] += sigma[u];
                // A non-tree edge and the two tree paths give a closed walk.
                if (parent[u] != v && parent[v] != u)
                    m.girth = std::min(m.girth, dist[u] + dist[v] + 1);
            }
        }
        if (tail != g.n) throw std::runtime_error("disconnected graph");
        for (int v = source + 1; v < g.n; ++v) {
            m.wiener += dist[v];
            m.tgd += dist[v] * sigma[v];
            m.diameter = std::max(m.diameter, dist[v]);
            m.max_sigma = std::max(m.max_sigma, sigma[v]);
            m.multiple_pairs += sigma[v] > 1;
        }
    }
}

// Fix the smallest vertex and select one orientation of each simple 3- to 6-cycle.
void short_cycles(const Graph& g, Metrics& m, int start, int second, int u,
                  int vertices, Wide seen, std::array<int, 6>& path) {
    for (Edge e : g.adj[u]) {
        if (e.to == start && vertices >= 3 && second < u) {
            ++m.cycles[vertices];
            ++m.edge_load[e.id];
            for (int i = 0; i < vertices - 1; ++i) ++m.edge_load[path[i]];
        }
        if (vertices == 6 || e.to <= start || (seen & (Wide{1} << e.to))) continue;
        path[vertices - 1] = e.id;
        short_cycles(g, m, start, second, e.to, vertices + 1, seen | (Wide{1} << e.to), path);
    }
}

// A child's DFS subtree has no route above its tree edge exactly when that edge is a bridge.
int bridges_dfs(const Graph& g, int u, int incoming, std::array<int, limit>& order,
                int& clock, int& count) {
    int low = order[u] = ++clock;
    for (Edge e : g.adj[u]) {
        if (e.id == incoming) continue;
        if (order[e.to]) {
            low = std::min(low, order[e.to]);
        } else {
            int child_low = bridges_dfs(g, e.to, e.id, order, clock, count);
            count += child_low > order[u];
            low = std::min(low, child_low);
        }
    }
    return low;
}

void row(const std::string& code) {
    Graph g = decode(code);
    Metrics m;
    distances(g, m);
    std::array<int, 6> path{};
    for (int s = 0; s < g.n; ++s) {
        for (Edge e : g.adj[s]) {
            if (e.to < s) continue;
            path[0] = e.id;
            short_cycles(g, m, s, e.to, e.to, 2, (Wide{1} << s) | (Wide{1} << e.to), path);
        }
    }
    std::array<int, limit> order{};
    int clock = 0;
    bridges_dfs(g, 0, -1, order, clock, m.bridges);
    int overlap = 0, peak = 0;
    for (int i = 0; i < g.m; ++i) {
        overlap += m.edge_load[i] >= 2;
        peak = std::max(peak, m.edge_load[i]);
    }
    std::cout << code << ',' << g.n << ',' << m.tgd << ',' << m.wiener << ','
              << m.diameter << ',' << m.girth;
    for (int k = 3; k <= 6; ++k) std::cout << ',' << m.cycles[k];
    std::cout << ',' << overlap << ',' << peak << ',' << m.bridges << ','
              << m.max_sigma << ',' << m.multiple_pairs << '\n';
}

int main(int argc, char** argv) {
    const bool interactive = argc == 2 && std::string(argv[1]) == "--interactive";
    if (argc > 1 && !interactive) {
        std::cerr << "usage: measure [--interactive] < input.g6 > metrics.csv\n";
        return 2;
    }
    std::ios::sync_with_stdio(false);
    std::cin.tie(nullptr);
    std::cout << "graph6,n,tgd,wiener,diameter,girth,c3,c4,c5,c6,overlap_edges,"
                 "peak_cycle_load,bridges,max_sigma,multiple_pairs\n";
    if (interactive) std::cout.flush();
    std::string code;
    std::size_t line = 0;
    try {
        while (std::getline(std::cin, code)) {
            ++line;
            if (!code.empty() && code.back() == '\r') code.pop_back();
            if (code.compare(0, 10, ">>graph6<<") == 0) code.erase(0, 10);
            if (code.empty()) continue;
            row(code);
            if (interactive) std::cout.flush();
        }
    } catch (const std::exception& e) {
        std::cerr << "input line " << line << ": " << e.what() << '\n';
        return 1;
    }
    return std::cin.bad() || !std::cout ? 1 : 0;
}
