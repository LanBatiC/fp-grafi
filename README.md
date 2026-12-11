# Skupna geodetska razdalja kubičnih grafov

Pri projektu za Finančni praktikum primerjamo skupno geodetsko razdaljo (TGD)
z Wienerjevim indeksom (W). Za vsak povezan kubični graf s 4 do 20 vozlišči
smo izračunali obe vrednosti. Za grafe z 22 do 40 vozlišči smo s hevrističnim
iskanjem poiskali kandidate za najmanjšo in največjo TGD.

[Poročilo](docs/porocilo.pdf) · [Predstavitev za zagovor](docs/zagovor.pdf) · [Atlas ekstremnih grafov](docs/atlas.pdf)

## Priprava okolja

Za izračune potrebujete SageMath in GNU Make. Pri projektu smo uporabili
SageMath 10.10. Za popis grafov potrebujete še program `geng`, za analizo
simetrij pa `countg`. Oba sta del zbirke nauty. Za pripravo poročila in
predstavitve iz izvornih datotek potrebujete tudi pdfLaTeX s paketom Beamer.

Vse ukaze zaženite v korenski mapi projekta. Izberite postopek glede na
namestitev SageMath.

**Če vaša namestitev podpira `sage -python`**, namestite knjižnice s tem ukazom.

```sh
sage -python -m pip install -r requirements.txt
```

**Če uporabljate okolje Conda s SageMath**, ga najprej aktivirajte.
Nato namestite knjižnice in nastavite `make` tako, da bo uporabljal Python
iz aktivnega okolja.

```sh
python -m pip install -r requirements.txt
export SAGE_PYTHON=python
```

V vsaki novi terminalski seji po aktivaciji okolja ponovite ukaz `export`.
V spodnjih primerih v tem okolju zamenjajte `sage -python` s `python`.
Ukazi `make` ostanejo enaki.

## Prvi izračun

Za primer s Petersenovim grafom zaženite `make`. Enak izračun lahko
zaženete neposredno z zapisom grafa v obliki graph6.

```sh
echo 'ICOf@pSb?' | sage -python scripts/sage_metrics.py
```

Program izpiše glavo tabele CSV in vrstico z meritvami. Pri Petersenovem
grafu so prve štiri vrednosti `ICOf@pSb?,10,75,75`. Graf ima 10 vozlišč,
TGD in Wienerjev indeks pa sta oba enaka 75.

Za svoj primer zamenjajte `ICOf@pSb?` z zapisom povezanega kubičnega grafa.
Če imate v datoteki `grafi.g6` po en zapis v vsaki vrstici, lahko vse grafe
obdelate z enim ukazom.

```sh
sage -python scripts/sage_metrics.py < grafi.g6 > meritve.csv
```

## Preverjanje priloženih rezultatov

```sh
make verify
```

Ukaz preveri meritve iz popisa in hevrističnega iskanja ter obe formuli za
verige diamantov. Pri tem uporabi priložene podatke iz mape [data](data/).
Povzetka sta v datotekah [exact_summary.csv](data/exact_summary.csv) in
[search_summary.csv](data/search_summary.csv).

## Ponovitev izračunov

Za kratek preizkus popišite grafe z največ 10 vozlišči. Z možnostjo
`--output` shranite rezultate v ločeno mapo in ohranite celoten popis.

```sh
sage -python scripts/census.py --last 10 --output build/primer
```

Posamezne korake lahko izvedete tudi ločeno. **Ti ukazi prepišejo ustrezne
rezultate v projektu.**

| Ukaz | Kaj naredi |
| --- | --- |
| `make census` | Popiše grafe do 20 vozlišč, določi ekstreme in izračuna korelacije. |
| `make search` | Preizkusi iskanje pri 18 in 20 vozliščih ter ga nadaljuje do 40 vozlišč. |
| `make symmetry` | Izračuna velikosti grup avtomorfizmov in število orbit vozlišč. |
| `make analysis` | Pripravi tabele za poročilo, slike in atlas ekstremnih grafov. |
| `make docs` | Iz datotek LaTeX sestavi poročilo in predstavitev za zagovor. |

Če SageMath ne najde programa `countg`, podajte njegovo pot z ukazom
`make symmetry COUNTG=/pot/do/countg`. Za opis možnosti posamezne skripte
uporabite na primer `sage -python scripts/search.py --help`.

Za ponovitev vseh korakov, vključno s preverjanjem rezultatov, zaženite
`make reproduce`. Celoten izračun je časovno zahteven.

## Izvorna koda in gradivo

- [scripts/](scripts/) vsebuje programe, ki jih poganja `make`.
- [docs/](docs/) vsebuje dokumente in izvorne datoteke LaTeX, [figures/](figures/) pa slike za poročilo in predstavitev.
- [Opis projektne naloge](Opis%20projektne%20naloge) vsebuje definicije in raziskovalna vprašanja.
- V [src/](src/) je začetna različica izračunov. [Delovni dnevnik](tests/results/experiments/opis_pisanja_projekta.text) opisuje njen razvoj in ročne preizkuse.
