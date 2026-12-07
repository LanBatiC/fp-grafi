"""Write report tables and a one-row-per-order summary of the search log."""
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
DATA, TABLES = ROOT / "data", ROOT / "docs/tables"


def fmt(num):
    return f"{int(num):,}".replace(",", r"\,")


def with_ties(value, count):
    return fmt(value) + (rf"\,({count})" if count > 1 else "")


def tex_rows(name, rows):
    content = [" & ".join(map(str, row)) + r" \\" for row in rows]
    (TABLES / f"{name}.tex").write_text("\n".join(content) + "\n")


def main():
    TABLES.mkdir(parents=True, exist_ok=True)
    timings = pd.read_csv(DATA / "timings.csv").set_index("n")
    def seconds(column, precision):
        values = [f"{timings.loc[n, column]:.{precision}f}".replace(".", "{,}") for n in (16, 18, 20)]
        return f"${values[0]}$, ${values[1]}$ in ${values[2]}$"
    timing_text = (f"Pri $n=16,18,20$ je generator porabil zaporedoma {seconds('geng_cpu_s', 2)} "
                   f"sekunde procesorskega časa. Izračun obeh indeksov in strukturnih parametrov v C++ "
                   f"je porabil {seconds('metrics_cpu_s', 3)} sekunde. Pri $n=20$ je čas generatorja "
                   "vsota treh procesov. Meritev izključuje stiskanje tabel in neodvisne kontrole.")
    (TABLES / "timing.tex").write_text(timing_text + "\n")
    exact = pd.read_csv(DATA / "exact_summary.csv")
    tex_rows("exact", [[r.n, fmt(r.graphs), fmt(r.tgd_min), fmt(r.tgd_max),
                        with_ties(r.wiener_min, r.wiener_min_count),
                        with_ties(r.wiener_max, r.wiener_max_count), r.both_min, r.both_max]
                       for r in exact.itertuples()])
    trace = pd.read_csv(DATA / "search.csv.gz", keep_default_na=False)
    winners = pd.read_csv(DATA / "search_best.csv", keep_default_na=False)
    summary = []
    for n, g in trace.groupby("n", sort=True):
        candidates = winners[winners.n == n].set_index("extreme")
        if (g.tgd.min(), g.tgd.max()) != tuple(candidates.loc[["min","max"], "tgd"]):
            raise ValueError(f"search log and reported extrema differ at {n}")
        uniform = g[g.stage == "uniform"]
        q = uniform.tgd
        best_word = g.loc[(g.stage == "chain") & (g.tgd == g.tgd.max()), "origin"]
        summary.append({"n": n, "evaluations": len(g), "random_min": q.min(),
                        "random_median": q.median(), "random_max": q.max(),
                        "found_min": g.tgd.min(), "found_max": g.tgd.max(),
                        "min_diameter": candidates.loc["min", "diameter"],
                        "max_diameter": candidates.loc["max", "diameter"],
                        "max_word": best_word.iloc[0] if len(best_word) else ""})
    frame = pd.DataFrame(summary)
    frame.to_csv(DATA / "search_summary.csv", index=False)
    tex_rows("search", [[r.n, fmt(r.found_min), fmt(r.random_min) + "--" + fmt(r.random_max),
                         fmt(r.found_max), r.max_word, f"{r.min_diameter}/{r.max_diameter}"]
                        for r in frame[frame.n > 20].itertuples()])


if __name__ == "__main__":
    main()
