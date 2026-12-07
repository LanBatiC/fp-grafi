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

### Izračun enega grafa

Potrebujete prevajalnik C++17 in GNU Make. Program bere po en niz graph6 na vrstico. Podpira povezane enostavne kubične grafe sodih redov od 4 do 62. Spodnji primer izračuna metrike za kocko.

```sh
make
echo 'Gl_XIS' | ./build/measure
```

Pričakovani izhod ima **tgd 132**, **wiener 48**, premer 3, ožino 4, šest 4-ciklov in največjo večkratnost 6. Za seznam grafov preusmerite datoteko z `./build/measure < grafi.g6 > meritve.csv`. V Pythonu lahko zapis preberete z `nx.from_graph6_bytes(koda.encode("ascii"))`.

### Ponovitev projekta

Uporabljeni so bili Python 3.12.14, GCC 14.2.0, nauty 2.8.9, Graphviz (`neato`) in pdfLaTeX. Na sistemu z Debianom zagotovi paket `nauty` programa `nauty-geng` in `nauty-countg`. Različico 2.8.9 lahko tudi prevedete iz uradnega arhiva z `./configure` in `make geng countg`. Potrebujete še LaTeX s paketi beamer, TikZ, booktabs, microtype in Latin Modern. [nauty in Traces](https://pallini.di.uniroma1.it/)

V razpakirani mapi projekta zaženite spodnje ukaze. Ukaz za ponovitev znova izvede poskuse in zapiše rezultate v `data/`, `figures/` in `docs/`. Datoteka `timings.csv` vsebuje čase na računalniku, na katerem izvedete popis.

```sh
python3 -m venv .venv
. .venv/bin/activate
python -m pip install -r requirements.txt
make reproduce
```

Make sam poišče običajna imena nautyjevih programov. Če sta prevedena lokalno, uporabite na primer `make reproduce GENG=/opt/nauty/geng COUNTG=/opt/nauty/countg`. V okolju brez nameščenega nautyja lahko vnaprej izračunane tabele preverite z `make verify`. Za ponovno izdelavo treh besedilnih PDF-jev iz priloženih tabel in slik zadošča `make docs`.

| Cilj | Izvedba |
| --- | --- |
| `make census` | Generiranje z `geng`, izračun v C++, povzetek, vsi izenačeni ekstremi in Pearsonove korelacije pri fiksnem redu. |
| `make search` | Kalibracija pri 18 in 20 vozliščih ter iskanje pri 22 do 40. Uporablja izračunana ekstrema reda 16 v `extremizers.csv`. |
| `make symmetry` | Velikost grupe avtomorfizmov in število orbit vozlišč za vsak graf popisa. `countg` preveri še pet strukturnih parametrov. |
| `make analysis` | Tabele za poročilo, tri slike in označeni atlas iz meritev. |
| `make verify` | Neodvisni izračun z matrikami, preverjanje ciklov, izomorfizmov in formul za verige. |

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
| `timings.csv` | Procesorski časi generatorja in merilnika. Pri treh procesih za red 20 se časi generatorja seštejejo. |

V vrsticah meritev pomenita `tgd` in `wiener` vsoti po **neurejenih parih različnih vozlišč**. `diameter` je največja razdalja, `girth` je dolžina najkrajšega cikla. `c3` do `c6` štejejo enostavne cikle po dolžinah, vsakega enkrat, tudi če ima tetivo. Za vsako povezavo preštejemo vse cikle dolžin od 3 do 6, ki jo vsebujejo. `overlap_edges` šteje povezave z vsaj dvema zadetkoma, `peak_cycle_load` pa je največje število zadetkov na povezavi. `bridges` šteje mostove, `max_sigma` je največje število geodetk med parom, `multiple_pairs` pa število parov z več kot eno geodetko.

### Program in zasnova iskanja

V `src/measure.cpp` vsak izvor sproži BFS s štetjem najkrajših poti. Cikle naštejemo z omejenim iskanjem v globino, mostove pa z vrstnim redom obiska in najnižjim dosegljivim prednikom. Za podprte rede zadoščajo 64-bitna nenegativna cela števila. Pri paru vozlišč je število geodetk omejeno s produktom velikosti notranjih plasti, katerih vsota je največ 60, zato ne preseže 3²⁰. Tudi vsota vseh prispevkov ostane znotraj obsega.

Za iskanje skrbi `scripts/search.py`, za generiranje označenih grafov, zamenjave in konstrukcije pa `scripts/graphs.py`. Pri vsakem redu uporabimo seme `1707 + 1009*n`. Ocenimo 160 neodvisnih naključnih grafov, vse obravnavane verige do zrcaljenja, posplošene Petersenove grafe in vse razširitve najboljših grafov prejšnjega reda. Pri razširitvi podrazdelimo dve različni povezavi in povežemo novi vozlišči. Pri verigah pomenita `D` in `F` grafa K₄−e in K₃,₃−e. Možne kapice so `E` iz K₄, `P` iz trikotne prizme (povezava trikotnika), `R` iz iste prizme (povezava med trikotnikoma) in `B` iz K₃,₃. Pri vsaki kapici podrazdelimo izbrano povezavo.

Vsaka smer simuliranega ohlajanja ima osem začetkov in 900 veljavnih predlogov na začetek. Izberemo dve disjunktni povezavi in naključno eno od dveh novih parjenj krajišč. Predloge, ki bi podvojili povezavo ali razklopili graf, ponovno žrebamo pred ocenjevanjem. Za premik z izgubo Δ v logaritmu ciljne funkcije je verjetnost sprejema exp(−Δ/T). Temperatura geometrijsko pade od 0,045 pri minimumu oziroma 0,08 pri maksimumu do 0,0007. V dnevniku `stage` določa vrsto predloga, `direction` smer, `restart` številko zagona, `step` korak, `origin` začetno konstrukcijo in `accepted` sprejem pri ohlajanju. Pri neodvisno ocenjenih konstrukcijah je to zadnje polje prazno.

### Kaj je bilo preverjeno

Števila izomorfnostnih razredov so bila preverjena z objavljeno tabelo. Neodvisne potence matrik sosednosti so pri **vseh 752.573 vrsticah** potrdile tgd, W, premer, največjo večkratnost in število parov z več geodetkami. NetworkX je pri 185 izbranih grafih preveril števila kratkih ciklov, ožino, mostove in prekrivanje. Na vseh grafih popisa je `countg` potrdil premer, ožino in števila 3-, 4- in 5-ciklov. Preverjeni so bili tudi izomorfizmi opisanih ekstremov in obe formuli za diamantne verige pri vseh 14 programskih velikostih verige. [Meringerjeva tabela](https://www.mathe2.uni-bayreuth.de/markus/reggraphs.html)
