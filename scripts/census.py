"""Generate and score every connected simple cubic graph through order 20 in SageMath."""
import argparse
import csv
import gzip
from concurrent.futures import ProcessPoolExecutor
from multiprocessing import get_context
from pathlib import Path
import shutil
from tempfile import TemporaryDirectory
from time import perf_counter

ROOT = Path(__file__).resolve().parents[1]
# Meringer's Regular Graphs Page, first table, column k=3.
EXPECTED = {4: 1, 6: 2, 8: 5, 10: 19, 12: 85, 14: 509, 16: 4060, 18: 41301, 20: 510489}


def write_part(n, part, folder):
    """Use one disjoint nauty residue, or the whole order when part is None."""
    from sage.all import graphs
    from sage_metrics import measure

    options = f"-c -d3 -D3 {n}"
    if part is not None:
        options += f" {part}/3"
    path = folder / f"{n}-{part}.csv"
    count = 0
    with path.open("w", newline="", encoding="ascii") as output:
        writer = csv.writer(output, lineterminator="\n")
        for graph in graphs.nauty_geng(options):
            writer.writerow(measure(graph))
            count += 1
    return path, count


def enumerate_order(n, folder, workers):
    if n < 20:
        return [write_part(n, None, folder)]
    # Preserve the three residue classes and their order even in a serial run.
    if workers == 1:
        return [write_part(n, i, folder) for i in range(3)]
    with ProcessPoolExecutor(max_workers=workers, mp_context=get_context("spawn")) as pool:
        futures = [pool.submit(write_part, n, i, folder) for i in range(3)]
        return [f.result() for f in futures]


def main():
    from sage_metrics import FIELDS

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--last", type=int, choices=EXPECTED, default=20,
                        help="last even order to enumerate (default 20)")
    parser.add_argument("--workers", type=int, choices=(1, 2, 3), default=3,
                        help="number of parallel nauty residues at order 20")
    parser.add_argument("--output", type=Path, default=ROOT / "data")
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=True)
    # Stage a complete run before replacing the output files.
    with TemporaryDirectory(dir=args.output) as tmp:
        folder = Path(tmp)
        with (folder / "census.csv.gz").open("wb") as raw, \
                gzip.GzipFile(filename="", fileobj=raw, mode="wb", mtime=0) as out, \
                (folder / "timings.csv").open("w", newline="") as times:
            out.write((",".join(FIELDS) + "\n").encode("ascii"))
            timing = csv.writer(times, lineterminator="\n")
            timing.writerow(["n", "graphs", "elapsed_s"])
            for n, expected in EXPECTED.items():
                if n > args.last:
                    break
                start = perf_counter()
                parts = enumerate_order(n, folder, args.workers)
                elapsed = perf_counter() - start
                count = sum(size for _, size in parts)
                if count != expected:
                    raise RuntimeError(f"order {n}: expected {expected} graphs, obtained {count}")
                for path, _ in parts:
                    with path.open("rb") as rows:
                        shutil.copyfileobj(rows, out)
                    path.unlink()
                timing.writerow([n, count, f"{elapsed:.4f}"])
                print(f"{n}: {count:,} graphs in {elapsed:.2f} s", flush=True)
        for filename in ("census.csv.gz", "timings.csv"):
            (folder / filename).replace(args.output / filename)


if __name__ == "__main__":
    main()
