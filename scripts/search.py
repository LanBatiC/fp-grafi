"""Reproducible cubic graph search. Record every scored proposal, including rejections."""
import argparse
import csv
import gzip
import io
import math
from pathlib import Path
import random
import subprocess

from graphs import chain, chain_words, decode, encode, expansions, generalized_petersen, random_cubic, switch

ROOT = Path(__file__).resolve().parents[1]
META = ["stage", "direction", "restart", "step", "origin", "accepted"]
SIDES = ("min", "max")


class Evaluator:
    def __init__(self, binary):
        self.proc = subprocess.Popen([binary, "--interactive"], stdin=subprocess.PIPE,
                                     stdout=subprocess.PIPE, text=True, bufsize=1)
        self.fields = self.proc.stdout.readline().strip().split(",")
        if self.fields[:3] != ["graph6", "n", "tgd"]:
            raise RuntimeError("unexpected evaluator header")

    def __call__(self, n, graph):
        self.proc.stdin.write(encode(n, graph) + "\n")
        self.proc.stdin.flush()
        row = self.proc.stdout.readline().rstrip("\n").split(",")
        if len(row) != len(self.fields):
            raise RuntimeError("incomplete evaluator response")
        return [row[0], *map(int, row[1:])]

    def close(self):
        self.proc.stdin.close()
        if self.proc.wait() != 0:
            raise RuntimeError("metric evaluator failed")


def exact_starts(order):
    result = {}
    with (ROOT / "data/extremizers.csv").open(newline="") as src:
        for row in csv.DictReader(src):
            if int(row["n"]) == order:
                for side in SIDES:
                    if row[f"tgd_{side}"] == "True":
                        result[side] = decode(row["graph6"])
    if set(result) != set(SIDES):
        raise ValueError(f"missing exact starting graphs at {order}")
    return result


def search_order(n, previous, evaluator, trace, rng, steps, samples):
    best = {}
    pools = {where: [] for where in ("uniform", "chain", "petersen", "grow_min", "grow_max")}

    def record(row, meta):
        trace.writerow(meta + row)
        for side in SIDES:
            sign = -1 if side == "min" else 1
            if side not in best or sign * row[2] > sign * best[side][1][2]:
                best[side] = (meta[:], row[:])

    def offer(graph, stage, index, origin, side="both"):
        row = evaluator(n, graph)
        record(row, [stage, side, "", index, origin, ""])
        pools[stage].append((row[2], row[0], origin))

    for idx in range(samples):
        offer(random_cubic(n, rng), "uniform", idx, "pairing")
    for idx, word in enumerate(chain_words(n)):
        offer(chain(word), "chain", idx, word)
    for k in range(1, (n // 2 + 1) // 2):
        offer(generalized_petersen(n // 2, k), "petersen", k, f"GP({n // 2},{k})")
    for side in SIDES:
        for idx, graph in enumerate(expansions(n - 2, previous[side])):
            offer(graph, "grow_" + side, idx, f"order-{n-2}-{side}", side)

    for side in SIDES:
        rank = min if side == "min" else max
        sign = -1 if side == "min" else 1
        def choose(entries):
            return rank(entries, key=lambda entry: entry[0])
        growth, uniform = pools["grow_" + side], pools["uniform"]
        structured = pools["chain"] + pools["petersen"]
        starts = [("best", choose(growth + structured + uniform)),
                  ("growth", choose(growth)), ("structured", choose(structured)),
                  ("best_uniform", choose(uniform)), ("uniform", rng.choice(uniform)),
                  ("uniform", rng.choice(uniform)), ("growth", rng.choice(growth)),
                  ("uniform", rng.choice(uniform))]
        high, low = (0.045 if side == "min" else 0.08), 0.0007
        for restart, (origin, (_, code, _)) in enumerate(starts, 1):
            current = decode(code)
            row = evaluator(n, current)
            score = row[2]
            record(row, ["anneal", side, restart, 0, origin, 1])
            for step in range(1, steps + 1):
                proposal = switch(n, current, rng)
                row = evaluator(n, proposal)
                delta = sign * math.log(row[2] / score)
                temperature = high * (low / high) ** ((step - 1) / max(1, steps - 1))
                accept = delta >= 0 or rng.random() < math.exp(delta / temperature)
                if accept:
                    current, score = proposal, row[2]
                record(row, ["anneal", side, restart, step, origin, int(accept)])
    return best


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--measure", type=Path, default=ROOT / "build/measure")
    parser.add_argument("--seed", type=int, default=1707)
    parser.add_argument("--steps", type=int, default=900, help="valid switches per restart")
    parser.add_argument("--samples", type=int, default=160, help="uniform labelled baselines per order")
    parser.add_argument("--last", type=int, default=40)
    parser.add_argument("--output", type=Path, default=ROOT / "data")
    args = parser.parse_args()
    if args.steps < 1 or args.samples < 1 or args.last % 2 or not 18 <= args.last <= 62:
        parser.error("positive sample sizes and an even last order from 18 to 62 are required")
    args.output.mkdir(parents=True, exist_ok=True)
    evaluator = Evaluator(args.measure)
    previous = exact_starts(16)
    try:
        with (args.output / "search.csv.gz").open("wb") as raw, \
                gzip.GzipFile(filename="", fileobj=raw, mode="wb", compresslevel=6, mtime=0) as compressed, \
                io.TextIOWrapper(compressed, newline="") as log, \
                (args.output / "search_best.csv").open("w", newline="") as out:
            trace, winners = csv.writer(log), csv.writer(out)
            trace.writerow(META + evaluator.fields)
            winners.writerow(["extreme"] + META + evaluator.fields)
            for n in range(18, args.last + 1, 2):
                rng = random.Random(args.seed + 1009 * n)
                best = search_order(n, previous, evaluator, trace, rng, args.steps, args.samples)
                for side, (meta, row) in best.items():
                    winners.writerow([side] + meta + row)
                    previous[side] = decode(row[0])
                out.flush()
                print(f"{n}: {best['min'][1][2]} .. {best['max'][1][2]}", flush=True)
    finally:
        evaluator.close()


if __name__ == "__main__":
    main()
