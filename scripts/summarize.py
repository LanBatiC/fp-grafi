"""Za vsak red grafa določi ekstreme, prešteje grafe, ki jih dosežejo,
zapiše njihove strukturne lastnosti in izračuna korelacije s TGD.
"""
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"


def main():
    census = pd.read_csv(DATA / "census.csv.gz", keep_default_na=False)
    extrema, summary, correlations = [], [], []
    for n, g in census.groupby("n", sort=True):
        flags = pd.DataFrame(index=g.index)
        record = {"n": n, "graphs": len(g)}
        for name in ("tgd", "wiener"):
            for side in ("min", "max"):
                label = f"{name}_{side}"
                value = getattr(g[name], side)()
                flags[label] = g[name].eq(value)
                record[label] = value
                record[f"{label}_count"] = int(flags[label].sum())
        for side in ("min", "max"):
            record[f"both_{side}"] = int((flags[f"tgd_{side}"] & flags[f"wiener_{side}"]).sum())
        select = flags.any(axis=1)
        extrema.append(g[select].join(flags[select]))
        for metric in g.columns.difference(["graph6", "n", "tgd"]):
            rho = g[metric].corr(g.tgd) if g[metric].nunique() > 1 and g.tgd.nunique() > 1 else None
            correlations.append({"n": n, "metric": metric, "pearson_r": rho})
        summary.append(record)
    pd.DataFrame(summary).to_csv(DATA / "exact_summary.csv", index=False)
    pd.concat(extrema).to_csv(DATA / "extremizers.csv", index=False)
    pd.DataFrame(correlations).to_csv(DATA / "correlations.csv", index=False, float_format="%.8f")


if __name__ == "__main__":
    main()
