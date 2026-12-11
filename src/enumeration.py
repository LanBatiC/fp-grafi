
import subprocess
import csv
from sage.all import Graph


def analyze_cubic_graphs(n):
    """
    Ustvari vse povezane kubične grafe z n vozlišči in za vsakega
    izračuna skupno geodetsko razdaljo in Wienerjev indeks.
    """

    if n < 4 or n % 2 != 0:
        raise ValueError("Število vozlišč mora biti sodo in vsaj 4.")

    # Generiranje grafov z orodjem geng
    result = subprocess.run(
        ["geng", "-c", "-d3", "-D3", str(n)],
        capture_output=True,
        text=True,
        check=True
    )

    # Pretvorba zapisov graph6 v grafe v okolju SageMath
    graph_lines = result.stdout.splitlines()
    results = []

    for line in graph_lines:
        G = Graph(line.strip(), format="graph6")

        value_tgd = tgd(G)
        value_wiener = wiener_index(G)

        results.append({
            "graph": G,
            "tgd": value_tgd,
            "wiener": value_wiener
        })

    if not results:
        print("Ni bilo generiranih grafov.")
        return results

    # Iskanje najmanjših in največjih vrednosti
    min_tgd = min(r["tgd"] for r in results)
    max_tgd = max(r["tgd"] for r in results)

    min_wiener = min(r["wiener"] for r in results)
    max_wiener = max(r["wiener"] for r in results)

    print("Število vozlišč:", n)
    print("Število generiranih grafov:", len(results))

    print("\nMinimum tgd:", min_tgd)
    print("Maksimum tgd:", max_tgd)

    print("\nMinimum Wienerjevega indeksa:", min_wiener)
    print("Maksimum Wienerjevega indeksa:", max_wiener)

    # Shranjevanje rezultatov v glavno mapo projekta
    filename = f"/home/sage/project/results_{n}.csv"

    with open(filename, "w", newline="") as file:
        writer = csv.writer(file)
        writer.writerow(["tgd", "wiener"])

        for r in results:
            writer.writerow([r["tgd"], r["wiener"]])

    print("\nRezultati so shranjeni v:", filename)

    return results



def analyze_all_cubic_graphs(start_n=6, end_n=20):
    """
    Za vsako sodo število vozlišč od start_n do end_n
    analizira vse povezane kubične grafe.
    """

    summary = []

    for n in range(start_n, end_n + 1, 2):
        print("\n" + "=" * 40)
        print("ANALIZA ZA", n, "VOZLIŠČ")
        print("=" * 40)

        results = analyze_cubic_graphs(n)

        if results:
            summary.append({
                "n": n,
                "count": len(results),
                "min_tgd": min(r["tgd"] for r in results),
                "max_tgd": max(r["tgd"] for r in results),
                "min_wiener": min(r["wiener"] for r in results),
                "max_wiener": max(r["wiener"] for r in results)
            })

        # Sproščanje pomnilnika
        del results

    # Shranjevanje skupnega povzetka
    filename = "/home/sage/project/summary_6_20.csv"

    with open(filename, "w", newline="") as file:
        writer = csv.writer(file)

        writer.writerow([
            "vertices",
            "number_of_graphs",
            "min_tgd",
            "max_tgd",
            "min_wiener",
            "max_wiener"
        ])

        for r in summary:
            writer.writerow([
                r["n"],
                r["count"],
                r["min_tgd"],
                r["max_tgd"],
                r["min_wiener"],
                r["max_wiener"]
            ])

    print("\nSkupni rezultati:")
    for r in summary:
        print(r)

    print("\nPovzetek je shranjen v:", filename)

    return summary
