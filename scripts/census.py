"""Enumerate simple connected cubic graphs up to isomorphism; score every graph."""
import argparse
import csv
import gzip
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import re
import resource
import subprocess
from tempfile import TemporaryDirectory

ROOT = Path(__file__).resolve().parents[1]
# Meringer's Regular Graphs Page, first table, column k=3.
EXPECTED = {4: 1, 6: 2, 8: 5, 10: 19, 12: 85, 14: 509, 16: 4060, 18: 41301, 20: 510489}


def generate(geng, folder, n, part):
    tag = str(n) if part is None else f"{n}-{part}"
    graphfile, logfile = folder / f"{tag}.g6", folder / f"{tag}.log"
    args = [geng, "-c", "-d3", "-D3", str(n)]
    if part is not None:
        args.append(f"{part}/3")
    with graphfile.open("wb") as out, logfile.open("w") as log:
        subprocess.run(args, stdout=out, stderr=log, check=True)


def collect(n, folder, measure):
    tags = [str(n)] if n < 20 else [f"20-{i}" for i in range(3)]
    elapsed, records = 0.0, []
    for tag in tags:
        logs = (folder / f"{tag}.log").read_text()
        match = re.search(r">Z (\d+) graphs generated in ([\d.]+) sec", logs)
        if not match:
            raise ValueError(f"incomplete geng log: {tag}")
        block = (folder / f"{tag}.g6").read_bytes()
        if block.count(b"\n") != int(match[1]):
            raise ValueError(f"short geng output: {tag}")
        elapsed += float(match[2])
        records.append(block)
    before = resource.getrusage(resource.RUSAGE_CHILDREN)
    result = subprocess.run([measure], input=b"".join(records), stdout=subprocess.PIPE, check=True)
    after = resource.getrusage(resource.RUSAGE_CHILDREN)
    metric_cpu = after.ru_utime + after.ru_stime - before.ru_utime - before.ru_stime
    header, rows = result.stdout.split(b"\n", 1)
    if rows.count(b"\n") != EXPECTED[n]:
        raise ValueError(f"unexpected census size at n={n}")
    return header, rows, (n, EXPECTED[n], f"{elapsed:.2f}", f"{metric_cpu:.4f}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--geng", default="geng", help="path to geng (Debian: nauty-geng)")
    parser.add_argument("--measure", default=ROOT / "build/measure", type=Path)
    parser.add_argument("--generated", type=Path, help="reuse completed .g6 and .log files")
    parser.add_argument("--output", type=Path, default=ROOT / "data")
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory() as tmp:
        folder = args.generated or Path(tmp)
        with (args.output / "census.csv.gz").open("wb") as raw, \
                gzip.GzipFile(filename="", fileobj=raw, mode="wb", mtime=0) as out, \
                (args.output / "timings.csv").open("w", newline="") as times:
            writer = csv.writer(times)
            writer.writerow(["n", "graphs", "geng_cpu_s", "metrics_cpu_s"])
            for n in EXPECTED:
                if args.generated is None:
                    parts = [None] if n < 20 else range(3)
                    with ThreadPoolExecutor(max_workers=3) as pool:
                        list(pool.map(lambda p: generate(args.geng, folder, n, p), parts))
                header, rows, timing = collect(n, folder, args.measure)
                if n == 4:
                    out.write(header + b"\n")
                out.write(rows)
                writer.writerow(timing)
                print(f"{n}: {EXPECTED[n]:,} graphs", flush=True)


if __name__ == "__main__":
    main()
