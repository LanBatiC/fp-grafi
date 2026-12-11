"""Išče kubične grafe z najmanjšo in največjo TGD ter zabeleži vse ocenjene grafe,
tudi zavrnjene predloge."""
import csv
import gzip
import io
import math
from pathlib import Path
import random
from tempfile import TemporaryDirectory

if __package__:
    from .cli import ArgumentParser
    from .graphs import chain, chain_words, decode, expansions, generalized_petersen, random_cubic, switch
    from .sage_metrics import FIELDS, measure
else:
    from cli import ArgumentParser
    from graphs import chain, chain_words, decode, expansions, generalized_petersen, random_cubic, switch
    from sage_metrics import FIELDS, measure

ROOT = Path(__file__).resolve().parents[1]
META = ["stage", "direction", "restart", "step", "origin", "accepted"]
SIDES = ("min", "max")


def score_graph(n, edges):
    """Sestavi označeni graf in ohrani vrstni red povezav za ponovljiv naključni izbor."""
    from sage.all import Graph

    graph = Graph([range(n), edges], format="vertices_and_edges")
    return measure(graph)


def exact_starts(order):
    result = {}
    with (ROOT / "data/extremizers.csv").open(newline="") as src:
        for row in csv.DictReader(src):
            if int(row["n"]) == order:
                for side in SIDES:
                    if row[f"tgd_{side}"] == "True":
                        result[side] = decode(row["graph6"])
    if set(result) != set(SIDES):
        raise ValueError(f"V popisu manjkajo začetni ekstremni grafi reda {order}.")
    return result


def search_order(n, previous, trace, rng, steps, samples):
    best = {}
    pools = {where: [] for where in ("uniform", "chain", "petersen", "grow_min", "grow_max")}

    def record(row, meta):
        trace.writerow(meta + row)
        for side in SIDES:
            sign = -1 if side == "min" else 1
            if side not in best or sign * row[2] > sign * best[side][1][2]:
                best[side] = (meta[:], row[:])

    def offer(graph, stage, index, origin, side="both"):
        row = score_graph(n, graph)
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
            row = score_graph(n, current)
            score = row[2]
            record(row, ["anneal", side, restart, 0, origin, 1])
            for step in range(1, steps + 1):
                proposal = switch(n, current, rng)
                row = score_graph(n, proposal)
                delta = sign * math.log(row[2] / score)
                temperature = high * (low / high) ** ((step - 1) / max(1, steps - 1))
                accept = delta >= 0 or rng.random() < math.exp(delta / temperature)
                if accept:
                    current, score = proposal, row[2]
                record(row, ["anneal", side, restart, step, origin, int(accept)])
    return best


def main():
    parser = ArgumentParser(__doc__)
    parser.options.add_argument("--seed", type=int, default=1707, metavar="SEME",
                                help="seme generatorja naključnih števil (privzeto 1707)")
    parser.options.add_argument("--steps", type=int, default=900, metavar="KORAKI",
                                help="število veljavnih zamenjav povezav na zagon (privzeto 900)")
    parser.options.add_argument("--samples", type=int, default=160, metavar="ŠTEVILO",
                                help="število naključnih označenih grafov za vsak red (privzeto 160)")
    parser.options.add_argument("--last", type=int, default=40, metavar="RED",
                                help="največje število vozlišč, sodo število od 18 do 62 (privzeto 40)")
    parser.options.add_argument("--output", type=Path, default=ROOT / "data", metavar="MAPA",
                                help="mapa za dnevnik iskanja in najboljše kandidate (privzeto data/)")
    args = parser.parse_args()
    if args.steps < 1 or args.samples < 1 or args.last % 2 or not 18 <= args.last <= 62:
        parser.error("Vrednosti --steps in --samples morata biti pozitivni, "
                     "--last pa mora biti sodo število od 18 do 62.")
    args.output.mkdir(parents=True, exist_ok=True)
    previous = exact_starts(16)
    # Prejšnji dnevnik in najboljše kandidate zamenjamo šele po končanem iskanju.
    with TemporaryDirectory(dir=args.output) as tmp:
        folder = Path(tmp)
        with (folder / "search.csv.gz").open("wb") as raw, \
                gzip.GzipFile(filename="", fileobj=raw, mode="wb", compresslevel=6, mtime=0) as compressed, \
                io.TextIOWrapper(compressed, newline="") as log, \
                (folder / "search_best.csv").open("w", newline="") as out:
            trace, winners = csv.writer(log), csv.writer(out)
            trace.writerow(META + list(FIELDS))
            winners.writerow(["extreme"] + META + list(FIELDS))
            for n in range(18, args.last + 1, 2):
                rng = random.Random(args.seed + 1009 * n)
                best = search_order(n, previous, trace, rng, args.steps, args.samples)
                for side, (meta, row) in best.items():
                    winners.writerow([side] + meta + row)
                    previous[side] = decode(row[0])
                out.flush()
                print(f"Red {n} | Najmanjša najdena TGD: {best['min'][1][2]} | "
                      f"Največja najdena TGD: {best['max'][1][2]}", flush=True)
        for name in ("search.csv.gz", "search_best.csv"):
            (folder / name).replace(args.output / name)


if __name__ == "__main__":
    main()
