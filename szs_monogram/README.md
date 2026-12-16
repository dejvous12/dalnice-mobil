# SZS monogram – 100 návrhů

Monogram **SZS** (Svět ze shora) ve stylu předlohy: lomená písmena S-Z-S ze silných rovných tahů.
**20 konstrukcí × 5 barevných kombinací = 100 návrhů.** Všechny barvy jsou převzaté z CSS webu svetzeshora.cz.

## Barevné kombinace
| Kód | Název | Pozadí | Hlavní | Akcent |
|---|---|---|---|---|
| A | Tmavá (jako web) | #0c0c0b | #f2eee6 | #ff6b2c |
| B | Tmavá + oranžová | #0c0c0b | #ff6b2c | #f2eee6 |
| C | Oranžová | #ff6b2c | #140a04 | #f2eee6 |
| D | Světlá krémová | #f2eee6 | #0c0c0b | #ff6b2c |
| E | Tlumená šedá | #1c1b19 | #a29d93 | #ff6b2c |

## Konstrukce
01 Klasik · 02 Tenký · 03 Těžký · 04 Spojitý · 05 Zaoblený · 06 Obrys · 07 Kurzíva · 08 Šablona ·
09 Odznak – čtverec · 10 Odznak – kruh · 11 Akcentní diagonály · 12 Akcentní Z · 13 Vrtule (motiv dronu z faviconu) ·
14 Oranžový střed (motiv faviconu) · 15 Linka · 16 Dvojitá linka · 17 Výřez · 18 3D hloubka · 19 Pixelový · 20 S nápisem

## Soubory
- `prehled/prehled_vse_100.png`: všech 100 návrhů na jednom archu
- `prehled/prehled_<A–E>_*.png`: 20 návrhů jedné barevné kombinace s popisky
- `png/<kombinace>_<číslo>_<název>.png`: každý návrh zvlášť, 1600×900
- `svg/…`: totéž ve vektoru (lze otevřít a upravit v Illustratoru, Figmě nebo Inkscapu)

Text u návrhu 20 je ve SVG převedený na křivky (font Big Shoulders Display, licence OFL).

Přegenerování: `python3 generate.py` (potřebuje `skia-python`).

## Série „Spojené SZS“
S plynule navazuje na Z a Z na S: horní i spodní lišta je jedna souvislá linka.
20 variant × stejných 5 barev = dalších 100 návrhů ve složce `spojene/` (png, svg, přehledy).

01 Základ · 02 Tenký · 03 Těžký · 04 Široký · 05 Kompaktní · 06 Zaoblený · 07 Obrys · 08 Dvojitá linka ·
09 Kurzíva · 10 Akcentní Z · 11 Akcentní diagonály · 12 Jemné řezy · 13 Rychlost · 14 Vrtule · 15 Oranžový střed ·
16 Odznak – čtverec · 17 Odznak – kruh · 18 3D hloubka · 19 Pixelový · 20 S nápisem

Přegenerování: `python3 generate_spojene.py`
