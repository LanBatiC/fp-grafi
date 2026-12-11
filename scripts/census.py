"""Popiše vse povezane enostavne kubične grafe do 20 vozlišč in izračuna njihove lastnosti."""
import csv
import gzip
from concurrent.futures import ProcessPoolExecutor
from multiprocessing import get_context
from pathlib import Path
import shutil
from tempfile import TemporaryDirectory
from time import perf_counter

if __package__:
    from .cli import ArgumentParser
    from .sage_metrics import FIELDS, measure
else:
    from cli import ArgumentParser
    from sage_metrics import FIELDS, measure

ROOT = Path(__file__).resolve().parents[1]
# Število grafov po Meringerjevi prvi tabeli regularnih grafov (stolpec k = 3).
EXPECTED = {4: 1, 6: 2, 8: 5, 10: 19, 12: 85, 14: 509, 16: 4060, 18: 41301, 20: 510489}


def write_part(n, part, folder):
    """Obdelaj en razred generatorja nauty ali vse grafe reda n, če je part enak None."""
    from sage.all import graphs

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
    # Tudi pri zaporednem izvajanju ohranimo vse tri razrede in njihov vrstni red.
    if workers == 1:
        return [write_part(n, i, folder) for i in range(3)]
    with ProcessPoolExecutor(max_workers=workers, mp_context=get_context("spawn")) as pool:
        futures = [pool.submit(write_part, n, i, folder) for i in range(3)]
        return [f.result() for f in futures]


def main():
    parser = ArgumentParser(__doc__)
    parser.options.add_argument("--last", type=int, choices=EXPECTED, default=20,
                                help="največje število vozlišč v popisu (privzeto 20)")
    parser.options.add_argument("--workers", type=int, choices=(1, 2, 3), default=3,
                                help="število vzporednih procesov pri 20 vozliščih (privzeto 3)")
    parser.options.add_argument("--output", type=Path, default=ROOT / "data", metavar="MAPA",
                                help="mapa za rezultate popisa (privzeto data/)")
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=True)
    # Prejšnje rezultate zamenjamo šele po uspešnem koncu celotnega popisa.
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
                    raise RuntimeError(f"Pri redu {n} smo pričakovali {expected} grafov, dobili pa {count}.")
                for path, _ in parts:
                    with path.open("rb") as rows:
                        shutil.copyfileobj(rows, out)
                    path.unlink()
                timing.writerow([n, count, f"{elapsed:.4f}"])
                print(f"Red {n} | Število grafov: {count} | Čas: {elapsed:.2f} s", flush=True)
        for filename in ("census.csv.gz", "timings.csv"):
            (folder / filename).replace(args.output / filename)


if __name__ == "__main__":
    main()
