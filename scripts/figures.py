"""Generate the report figures and the labelled atlas from the computed rows."""
from pathlib import Path
import subprocess
import numpy as np
import pandas as pd
import networkx as nx
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.backends.backend_pdf import PdfPages
from matplotlib.colors import LinearSegmentedColormap

from graphs import CAPS, BLOCKS, chain

ROOT = Path(__file__).resolve().parents[1]
OUT, DATA = ROOT / "figures", ROOT / "data"
INK, TEAL, ORANGE, GRAY = "#192f40", "#00776e", "#ae501b", "#526571"
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 8, "text.color": INK,
                     "axes.labelcolor": INK, "axes.edgecolor": "#a7b3b8",
                     "xtick.color": GRAY, "ytick.color": GRAY, "pdf.fonttype": 42,
                     "axes.spines.top": False, "axes.spines.right": False})
MAX_WORDS = {10: "EE", 14: "EDE", 16: "EFE", 18: "EFP", 20: "EDFE"}


def save(fig, name):
    fig.savefig(OUT / name, bbox_inches="tight", pad_inches=.07, facecolor="white")
    plt.close(fig)


def chain_layout(word):
    shape = {
        "E": [(1, .59), (1, -.59), (0, 0), (.79, 0), (1.66, 0)],
        "P": [(1.37, .64), (1.37, -.64), (.8, .01), (.22, .61),
              (.22, -.61), (0, 0), (1.99, 0)],
        "D": [(0, 0), (1.55, 0), (.775, .55), (.775, -.55)],
        "F": [(0, 0), (1.48, .50), (1.48, -.50), (2.18, 0), (.70, .50), (.70, -.50)]}
    pos, letters, x, offset = {}, [], 0.0, 0
    for i, letter in enumerate(word):
        points = shape[letter]
        width = max(a for a, _ in points)
        for k, (a, b) in enumerate(points):
            pos[offset + k] = (x + (width - a if i == len(word)-1 else a), b)
        letters.append((x + width / 2, letter))
        x += width + .9
        offset += (CAPS | BLOCKS)[letter][0]
    return pos, letters


def layout(g):
    text = "graph G {" + " ".join(f"{u} -- {v};" for u, v in g.edges) + "}"
    result = subprocess.run(["neato", "-Gstart=17", "-Goverlap=false", "-Tplain"],
                            input=text, capture_output=True, check=True, text=True)
    pos = {}
    for line in result.stdout.splitlines():
        p = line.split()
        if p and p[0] == "node":
            pos[int(p[1])] = (float(p[2]), float(p[3]))
    return pos


def draw(ax, g, pos, numbered=False):
    bridges = {tuple(sorted(e)) for e in nx.bridges(g)}
    for u, v in g.edges:
        bridge = tuple(sorted((u, v))) in bridges
        p, q = pos[u], pos[v]
        ax.plot([p[0], q[0]], [p[1], q[1]], color=ORANGE if bridge else "#526872",
                lw=1.8 if bridge else 1.05, zorder=1, solid_capstyle="round")
    xy = np.array([pos[v] for v in g])
    ax.scatter(*xy.T, s=51 if numbered else 28, c=TEAL, edgecolors="white", linewidths=.5, zorder=2)
    if numbered:
        for v, (x, y) in pos.items():
            ax.text(x, y, str(v), ha="center", va="center", fontsize=4.8, color="white", zorder=3)
    ax.set_aspect("equal")
    ax.margins(.10, .23)
    ax.axis("off")


def chains_figure():
    fig, axes = plt.subplots(2, 1, figsize=(7.1, 2.45), layout="constrained")
    for ax, word, title in zip(axes, ["EDDE", "EFP"],
                               ["Največji W  ·  W = 699,  tgd = 3 259",
                                "Največji tgd  ·  W = 623,  tgd = 3 665"]):
        pos, labels = chain_layout(word)
        draw(ax, nx.Graph(chain(word)), pos)
        for x, symbol in labels:
            ax.text(x, -.79, symbol, color=GRAY, ha="center", va="center", fontsize=8)
        ax.set_ylim(-1.0, .85)
        ax.set_title(title, fontsize=9, loc="left", fontweight="bold", color=INK, pad=2)
    save(fig, "chains18.pdf")


def distribution(census):
    g = census[census.n == 20]
    fig, (a, b) = plt.subplots(1, 2, figsize=(7.15, 2.57), width_ratios=(1.25, 1),
                               layout="constrained")
    cmap = LinearSegmentedColormap.from_list("mass", ["#d0e3e3", "#50a39c", "#064f57"])
    a.hexbin(g.wiener, g.tgd, yscale="log", gridsize=(68, 46), bins="log", mincnt=1,
             cmap=cmap, linewidths=0, rasterized=True)
    a.set(xlim=(424, 990), ylim=(420, 10500), xlabel="Wienerjev indeks W", ylabel="tgd (logaritemska os)")
    a.set_yticks([500, 1000, 2000, 4000, 8000], labels=["500", "1 000", "2 000", "4 000", "8 000"])
    a.minorticks_off()
    for x, y, text, offset, color in [(450,495,"min tgd in W",(7,5),TEAL),
                                      (920,7266,"max tgd",(-51,4),TEAL),
                                      (936,4222,"max W",(-38,-13),ORANGE)]:
        a.scatter(x, y, marker="D", s=18, c=color, edgecolors="white", linewidths=.45)
        a.annotate(text, (x, y), xytext=offset, textcoords="offset points", fontsize=7,
                   color=color, fontweight="bold")
    a.set_title("Vseh 510 489 grafov pri n = 20", loc="left", fontsize=9, fontweight="bold")
    names = {"multiple_pairs":"pari z več geodetkami", "wiener":"Wienerjev indeks",
             "diameter":"premer", "c4":"4-cikli", "overlap_edges":"prekrivanje ciklov",
             "c6":"6-cikli", "girth":"ožina"}
    values = g[list(names)].corrwith(g.tgd)
    y = np.arange(len(values))[::-1]
    b.barh(y, values, height=.54, color=[TEAL if v >= 0 else ORANGE for v in values])
    for yy, v in zip(y, values):
        b.text(v+.025 if v >= 0 else .03, yy, f"{v:.2f}".replace(".",","), va="center", fontsize=7)
    b.axvline(0, color=GRAY, lw=.6)
    b.set_yticks(y, names.values(), fontsize=7)
    b.tick_params(axis="y", length=0)
    b.set_xlim(-.12, 1)
    b.set_xticks([0,.5,1], labels=["0","0,5","1"])
    b.set_xlabel("Pearsonov koeficient r")
    b.set_title("Povezanost s tgd pri istem redu", loc="left", fontsize=9, fontweight="bold")
    b.spines["left"].set_visible(False)
    save(fig, "structure20.pdf")


def search_figure():
    ss = pd.read_csv(DATA / "search_summary.csv")
    ss = ss[ss.n > 20]
    fig, ax = plt.subplots(figsize=(6.3, 2.7), layout="constrained")
    ax.fill_between(ss.n, ss.random_min, ss.random_max, color="#c7d4da",
                    label="razpon 160 naključnih grafov")
    ax.plot(ss.n, ss.found_max, "o-", color=ORANGE, label="največji najdeni tgd", markersize=4)
    ax.plot(ss.n, ss.found_min, "o-", color=TEAL, label="najmanjši najdeni tgd", markersize=4)
    ax.set_yscale("log")
    ax.set_xticks(ss.n)
    ax.set_xlabel("Število vozlišč")
    ax.set_ylabel("tgd (logaritemska os)")
    ax.legend(loc="upper left", frameon=False, fontsize=8)
    ax.grid(axis="y", alpha=.17)
    save(fig, "search.pdf")


def atlas(extremes):
    with PdfPages(ROOT / "docs/atlas.pdf") as pdf:
        orders = list(range(4, 21, 2))
        for page in range(3):
            fig, axes = plt.subplots(3, 2, figsize=(8.27, 11.69))
            fig.subplots_adjust(left=.06, right=.95, top=.88, bottom=.08, hspace=.45, wspace=.23)
            fig.text(.07, .948, "Ekstremni kubični grafi", fontsize=21, fontweight="bold", color=INK)
            fig.text(.07, .917, "Oznake vozlišč ustrezajo zapisu graph6 v datoteki extremizers.csv.",
                     fontsize=9, color=GRAY)
            for pair, n in zip(axes, orders[3*page:3*page+3]):
                for ax, side, title in zip(pair, ("min", "max"), ("Minimum", "Maksimum")):
                    row = extremes[(extremes.n == n) & extremes["tgd_" + side]].iloc[0]
                    g = nx.from_graph6_bytes(row.graph6.encode())
                    if side == "max" and n in MAX_WORDS:
                        word = MAX_WORDS[n]
                        h = nx.Graph(chain(word))
                        iso = next(nx.isomorphism.GraphMatcher(h, g).isomorphisms_iter())
                        pos = {iso[k]: p for k, p in chain_layout(word)[0].items()}
                    else:
                        pos = layout(g)
                    draw(ax, g, pos, numbered=True)
                    ax.set_title(f"{title}  ·  n = {n}\ntgd = {row.tgd}     W = {row.wiener}"
                                 f"     premer {row.diameter}     ožina {row.girth}",
                                 loc="left", fontsize=9, color=INK, pad=7, linespacing=1.6)
            fig.text(.07, .04, "Oranžna povezava označuje most.", color=GRAY, fontsize=8)
            fig.text(.92, .04, f"{page+1} / 3", color=GRAY, fontsize=8, ha="right")
            pdf.savefig(fig)
            plt.close(fig)


if __name__ == "__main__":
    OUT.mkdir(exist_ok=True)
    chains_figure()
    distribution(pd.read_csv(DATA / "census.csv.gz", keep_default_na=False))
    search_figure()
    atlas(pd.read_csv(DATA / "extremizers.csv", keep_default_na=False))
