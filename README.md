# fp-grafi

## Projekt 7 · Skupna geodetska razdalja kubičnih grafov

Projekt vsebuje popoln popis 556.471 povezanih enostavnih kubičnih grafov do 20 vozlišč. Pri 20 vozliščih je najmanjša skupna geodetska razdalja 495, največja pa 7.266. Na večjih grafih so bili opravljeni poskusi do 40 vozlišč. Dokaz za verigo poljubno mnogo diamantov je na zadnji strani poročila.

| Gradivo | Vsebina |
| --- | --- |
| [Poročilo](docs/porocilo.pdf) | Pet strani z algoritmom, rezultati, domnevama in dokazom. |
| [Opis in načrt](docs/nacrt.pdf) | Enostranski opis raziskovalnega vprašanja in poskusov. |
| [Atlas ekstremov](docs/atlas.pdf) | Označena risba vsakega minimizatorja in maksimizatorja tgd za vseh devet redov. |
| [Predstavitev](docs/zagovor.pdf) in [govorne opombe](docs/opombe.md) | Devet diapozitivov za približno 14 minut, s pojasnili za zagovor. |
| [Popis ekstremov](data/exact_summary.csv) in [rezultati iskanja](data/search_summary.csv) | Kratki tabeli za neposredno uporabo. |

### Izračun v SageMath

Popis in hevristično iskanje uporabljata isti izračun na objektih `Graph` v okolju SageMath. V korenu projekta lahko v konzoli `sage` izračunate indeksa za Petersenov graf.

```python
import sys
sys.path.insert(0, "scripts")
from sage_metrics import FIELDS, measure
meritve = dict(zip(FIELDS, measure(graphs.PetersenGraph())))
print(meritve["tgd"], meritve["wiener"])  # 75 75
```

V ukazni vrstici lahko obdelate tudi datoteko z enim zapisom graph6 na vrstico. Program podpira povezane enostavne kubične grafe sodih redov od 4 do 62.

```sh
echo 'Gl_XIS' | sage -python scripts/sage_metrics.py
sage -python scripts/sage_metrics.py < grafi.g6 > meritve.csv
```

Pri kocki dobite **tgd 132**, **wiener 48**, premer 3, ožino 4, šest 4-ciklov in največjo večkratnost 6.

### Ponovitev projekta

Poskuse smo izvedli v uradni sliki `sagemath/sagemath:10.10` s Pythonovim interpreterjem, ki je del SageMath. Za lokalno ponovitev namestite SageMath 10.10 z nautyjevima programoma `geng` in `countg`. Uporabljene različice knjižnic za statistiko, neodvisne preglede in slike so zapisane v `requirements.txt`. Za gradnjo dokumentov potrebujete GNU Make in pdfLaTeX s paketi beamer, TikZ, booktabs, microtype in Latin Modern. [Namestitev SageMath](https://doc.sagemath.org/html/en/installation/) · [Uradna slika SageMath](https://hub.docker.com/r/sagemath/sagemath)

```sh
sage --version
sage -pip install -r requirements.txt
make reproduce
```

Ukaz najprej izvede izčrpni popis, nato iskanje, analizo simetrije, izdelavo slik, neodvisne kontrole in gradnjo PDF-jev. Izračun ponovi iz začetka in zapiše rezultate v `data/`, `figures/` in `docs/`. Za hiter poskus do reda 12 uporabite `sage -python scripts/census.py --last 12 --output /tmp/projekt7-12`. Za simbolni dokaz rekurzij zaženite `sage scripts/chains.sage`. Če izvršljiva datoteka ni na poti, lahko navedete `make reproduce SAGE=/pot/do/sage`.

| Cilj | Izvedba |
| --- | --- |
| `make census` | Sageov generator `graphs.nauty_geng`, izračun obeh indeksov in strukturnih meritev, povzetek, vsi izenačeni ekstremi in Pearsonove korelacije pri fiksnem redu. |
| `make search` | Kalibracija pri 18 in 20 vozliščih ter iskanje pri 22 do 40. Uporablja izračunana ekstrema reda 16 v `extremizers.csv`. |
| `make symmetry` | Velikost grupe avtomorfizmov in število orbit vozlišč za vsak graf popisa. `countg` preveri še pet strukturnih parametrov. |
| `make analysis` | Tabele za poročilo, tri slike in označeni atlas iz meritev. |
| `make verify` | Pregled z NumPy, neodvisnimi Sageovimi matrikami in grupami, preverjanje ciklov in izomorfizmov ter simbolni izračun za verige. |

### Podatki

Vse tabele imajo glavo in so zapisane v CSV. Stisnjene datoteke neposredno odpre `pandas.read_csv`. Stolpec `graph6` enolično določa označeno predstavitev grafa. Pri primerjanju različnih izvorov lahko izomorfna grafa dobita različna niza.

| Datoteka v mapi `data/` | Enota zapisa |
| --- | --- |
| `census.csv.gz` | Ena vrstica za vsak izomorfnostni razred, v naraščajočem redu števila vozlišč. |
| `extremizers.csv` | Vsak ekstrem katerega koli od obeh indeksov. Logični stolpci označujejo pripadnost četverici ekstremnih množic. |
| `exact_summary.csv` | Velikosti popisov, ekstremne vrednosti, število izenačenih grafov in preseki ekstremnih množic za isti tip ekstrema. |
| `correlations.csv` | Pearsonov koeficient s tgd za posamezni parameter in red. Prazno polje pomeni, da je vsaj ena spremenljivka konstantna. |
| `symmetry.csv.gz`, `symmetry_summary.csv` | Velikost grupe in število orbit po grafih ter obseg tgd med grafi z eno orbito. Pridruževanje popisu po `graph6`. |
| `search.csv.gz` | Vseh 196.102 ocen. Vključuje ponovljena stanja, začetke in veljavne zavrnjene predloge. |
| `search_best.csv`, `search_summary.csv` | Dosežena ekstrema z grafoma, podatki o uspešnem koraku in razpon naključnega vzorca. |
| `timings.csv` | Pretečeni čas novega Sageovega popisa pri vsakem redu, vključno z generiranjem, meritvami in zapisom vrstic pred končnim stiskanjem. Pri redu 20 se trije razredi obdelujejo vzporedno. |

V vrsticah meritev pomenita `tgd` in `wiener` vsoti po **neurejenih parih različnih vozlišč**. `diameter` je največja razdalja, `girth` je dolžina najkrajšega cikla. `c3` do `c6` štejejo enostavne cikle po dolžinah, vsakega enkrat, tudi če ima tetivo. Za vsako povezavo preštejemo vse cikle dolžin od 3 do 6, ki jo vsebujejo. `overlap_edges` šteje povezave z vsaj dvema zadetkoma, `peak_cycle_load` pa je največje število zadetkov na povezavi. `bridges` šteje mostove, `max_sigma` je največje število geodetk med parom, `multiple_pairs` pa število parov z več kot eno geodetko.

### Program in zasnova iskanja

V `scripts/sage_metrics.py` preberemo sosednosti Sageovega grafa in iz vsakega izvora izvedemo BFS s štetjem najkrajših poti. Cikle naštejemo z iskanjem v globino do dolžine 6. Za ožino uporabimo dolžino najkrajšega najdenega cikla oziroma Sageovo metodo `girth()`, če so vsi cikli daljši. Mostove določi `Graph.bridges()`. Starejši merilnik v C++ je še dosegljiv z ukazom `make build/measure` za primerjavo s prvo različico projekta.

Za iskanje skrbi `scripts/search.py`, za generiranje označenih grafov, zamenjave in konstrukcije pa `scripts/graphs.py`. Pri vsakem redu uporabimo seme `1707 + 1009*n`. Ocenimo 160 neodvisnih naključnih grafov, vse obravnavane verige do zrcaljenja, posplošene Petersenove grafe in vse razširitve najboljših grafov prejšnjega reda. Pri razširitvi podrazdelimo dve različni povezavi in povežemo novi vozlišči. Pri verigah pomenita `D` in `F` grafa K₄−e in K₃,₃−e. Možne kapice so `E` iz K₄, `P` iz trikotne prizme (povezava trikotnika), `R` iz iste prizme (povezava med trikotnikoma) in `B` iz K₃,₃. Pri vsaki kapici podrazdelimo izbrano povezavo.

Vsaka smer simuliranega ohlajanja ima osem začetkov in 900 veljavnih predlogov na začetek. Izberemo dve disjunktni povezavi in naključno eno od dveh novih parjenj krajišč. Predloge, ki bi podvojili povezavo ali razklopili graf, ponovno žrebamo pred ocenjevanjem. Za premik z izgubo Δ v logaritmu ciljne funkcije je verjetnost sprejema exp(−Δ/T). Temperatura geometrijsko pade od 0,045 pri minimumu oziroma 0,08 pri maksimumu do 0,0007. V dnevniku `stage` določa vrsto predloga, `direction` smer, `restart` številko zagona, `step` korak, `origin` začetno konstrukcijo in `accepted` sprejem pri ohlajanju. Pri neodvisno ocenjenih konstrukcijah je to zadnje polje prazno.

### Kaj je bilo preverjeno

Števila izomorfnostnih razredov so bila preverjena z objavljeno tabelo. Neodvisne potence matrik sosednosti so pri **vseh 752.573 vrsticah** potrdile tgd, W, premer, največjo večkratnost in število parov z več geodetkami. NetworkX je pri 185 izbranih grafih preveril števila kratkih ciklov, ožino, mostove in prekrivanje. Na vseh grafih popisa je `countg` potrdil premer, ožino in števila 3-, 4- in 5-ciklov. Preverjeni so bili tudi izomorfizmi opisanih ekstremov in obe formuli za diamantne verige pri vseh 14 programskih velikostih verige. [Meringerjeva tabela](https://www.mathe2.uni-bayreuth.de/markus/reggraphs.html)

Pri ponovitvi s SageMath 10.10 smo primerjali vsako vrstico popisa in dnevnika iskanja s prvo objavljeno različico (revizija `890908f`). Vseh 752.573 vrstic se ujema. Za vseh 39 ekstremnih predstavnikov smo s Sageovo grupo avtomorfizmov preverili red grupe in število orbit. Datoteka `scripts/chains.sage` preveri začetne pogoje in vsak indukcijski korak v polinomskem kolobarju nad racionalnimi števili.
