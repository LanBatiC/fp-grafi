"""Use nauty countg to compute symmetry and independently check five census columns."""
import argparse
from pathlib import Path
import re
import subprocess
import pandas as pd
from sage.features.nauty import NautyExecutable

DATA = Path(__file__).resolve().parents[1] / "data"
PATTERN = re.compile(rb"Graph (\d+) : groupsize=(\d+); orbits=(\d+); diameter=(\d+); "
                     rb"girth=(\d+); triang=(\d+); squares=(\d+); pentagons=(\d+)")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--countg", help="override Sage’s nauty countg executable")
    args = parser.parse_args()
    countg = args.countg or NautyExecutable("countg").absolute_filename()
    parts, groups = [], []
    for chunk in pd.read_csv(DATA / "census.csv.gz", keep_default_na=False, chunksize=12000):
        codes = ("\n".join(chunk.graph6) + "\n").encode()
        proc = subprocess.run([countg, "-q", "-V", "--aoZgTWP"], input=codes,
                              stdout=subprocess.PIPE, check=True)
        parsed = [list(map(int, row.groups())) for row in PATTERN.finditer(proc.stdout)]
        cols = ["line", "automorphisms", "vertex_orbits", "diameter", "girth", "c3", "c4", "c5"]
        ref = pd.DataFrame(parsed, columns=cols, index=chunk.index)
        if ref.line.tolist() != list(range(1, len(chunk) + 1)):
            raise ValueError("countg output order or size mismatch")
        if not ref[cols[3:]].equals(chunk[cols[3:]]):
            raise ValueError("structural metric mismatch")
        parts.append(chunk[["graph6", "n", "tgd"]].join(ref[cols[1:3]]))
    full = pd.concat(parts, ignore_index=True)
    full[["graph6", "automorphisms", "vertex_orbits"]].to_csv(
        DATA / "symmetry.csv.gz", index=False, compression={"method": "gzip", "mtime": 0})
    for n, g in full.groupby("n"):
        vt = g[g.vertex_orbits == 1]
        groups.append([n, len(vt), vt.tgd.min(), vt.tgd.max(), g.automorphisms.max()])
    pd.DataFrame(groups, columns=["n", "vertex_transitive_count", "vt_tgd_min", "vt_tgd_max",
                                  "largest_group"]).to_csv(DATA / "symmetry_summary.csv", index=False)
    print(f"countg matched diameter, girth, c3, c4, c5 on {len(full):,} graphs.")


if __name__ == "__main__":
    main()
