# Opombe za zagovor

Predvideno trajanje je približno 14 minut. Številke ustrezajo diapozitivom v datoteki `zagovor.pdf`.

| Diapozitiv | Čas | Kaj razložiti |
| --- | --- | --- |
| 1 · Izhodišče | 0:45 | Na istem redu največja vsota razdalj in največja skupna dolžina geodetk pripadata različnima grafoma. Razliko 406 bomo pojasnili z majhnimi bloki. |
| 2 · Antipodni par v kocki | 1:15 | Oglišča označi s tremi biti. Na poti od 000 do 111 moramo vsako koordinato spremeniti enkrat. Šest vrstnih redov da šest geodetk dolžine tri. Pojasni, zakaj vzamemo neurejene pare. |
| 3 · BFS | 1:45 | Pri obisku soseda prvič določimo njegovo razdaljo. Vsakič, ko vanj vstopimo iz prejšnje plasti, prištejemo število poti do predhodnika. Pred obdelavo naslednje plasti so vsi ti prispevki že znani. Za neodvisno kontrolo smo šteli sprehode s potencami matrike sosednosti. |
| 4 · Popis | 1:45 | Pojasni omejitve generatorja in pojem izomorfnostnega razreda. Pri šestih vozliščih je W obeh grafov enak, tgd se razlikuje. Pri 14 vozliščih ima W sedem minimizatorjev in nobeden ni minimizator tgd. Pri 20 vozliščih je minimum skupen. |
| 5 · Struktura | 1:30 | V levem grafu je vsaka meritev pri istem redu. Temnejše polje pomeni več grafov. Desno primerjaj 4-cikle z ožino. Dodekaedrski in Desarguesov graf dasta konkretni primer istega premera in W ter različnega števila najkrajših poti. |
| 6 · Primer pri 18 vozliščih | 1:30 | Na sliki pokaži obe prosti vozlišči diamanta in obe poti. V bloku F lahko najprej izbereš enega od dveh sosedov in nato enega od dveh naslednjih vozlišč. Čez most so izbire v posameznih blokih neodvisne. |
| 7 · Večji redi | 1:30 | Opiši eno veljavno zamenjavo povezav, sprejem slabšega kandidata in geometrijsko ohlajanje. Pokaži razpon naključnega vzorca in kandidate iz vodenega iskanja. Rezultata pri 40 vozliščih sta doseženi vrednosti konkretnih grafov. |
| 8 · Dokaz | 2:30 | Za pot čez most zapiši dolžino kot vsoto dveh razdalj in 1. Število poti je produkt obeh večkratnosti. Po razmnožitvi dobiš tri člene na diapozitivu. Za kapico so začetne vrednosti (7, 10, 21). Za diamant so (5, 6, 9). Nato razloži faktor 2 in prirastek 3 v rekurziji. |
| 9 · Domnevi | 1:15 | Minimum je pri izmerjenih redih brez mostov, od 14 naprej tudi brez 4-ciklov. Maksimum v poskusih sledi trem ostankom po modulu 6. Povej, katera trditev ima dokaz za vsa števila blokov in pri katerih trditvah se dokaz konča pri 20 vozliščih. |

## Vprašanja za pogovor

**Zakaj ne naštejemo vseh najkrajših poti?** Njihovo število lahko s številom blokov raste eksponentno. BFS vsako število geodetk predstavi z enim celim številom. V kubičnem grafu imajo seznami sosedov skupaj samo 3n vnosov.

**Kdaj sta tgd in W enaka?** Če ima vsak par natanko eno geodetko. Primer je Petersenov graf. Za dve različni sekajoči se dvoelementni podmnožici petčlenske množice je njun edini skupni sosed komplement njune unije.

**Kako štejemo kratke cikle in prekrivanje?** V ciklu začnemo pri najmanjši oznaki vozlišča in sprejmemo eno od dveh smeri. Ob sprejemu povečamo števec vsake povezave na ciklu. V prvi meri prekrivanja preštejemo povezave s števcem vsaj 2, v drugi meri vzamemo največji števec.

**Zakaj je vzorec naključnih grafov enakomeren na označenih grafih?** Za vsak enostaven označen kubični graf je natanko (3!)ⁿ načinov, da njegove tri povezave pri vsakem vozlišču priredimo trem označenim polpovezavam. Po pogojevanju na enostavnost in povezanost imajo vsi veljavni označeni grafi enako verjetnost. V popisu ima vsak izomorfnostni razred težo 1.

**Kaj varuje pred lokalnim optimumom?** Različne začetne konstrukcije, več zagonov in pozitivna verjetnost sprejema slabšega koraka. Zanje imamo empirično kontrolo na redih 18 in 20. Kandidati med sestavljenimi verigami so bili vključeni načrtno, zato iz uspeha teh verig ne sledi dokaz maksimalnosti.

**Kako iz zapisa graph6 ponovno dobimo imenovani graf?** Datoteka `extremizers.csv` vsebuje vse predstavnike in njihove oznake za štiri vrste ekstrema. Program `verify.py` z NetworkX preveri izomorfizem izbranih zapisov z neodvisno opisanimi grafi. Vse grafe na ekstremih tgd je mogoče pokazati v označenem atlasu.
