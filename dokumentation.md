---
title: Dokumentation til Kort-værksted
---

# Dokumentation til Kort-værksted

[Åbn Kort-værksted](index.html)

Webapp til kortgrafik for journalister. Hele appen er én fil, `index.html`, som åbnes i en browser og virker offline. Kortet viser de rigtige veje i Slagelse, Sorø, Næstved, Faxe og Vordingborg kommuner.

## Sådan bruges den
1. Søg efter en vej, et vejnummer eller en by, eller zoom og træk i kortet.
2. Vælg "Klik på vej" eller "Tegn strækning" for at fremhæve. Et almindeligt klik på kortet placerer markøren.
3. Skriv overskrift, forklaring og markørtekst. Tekstboks og markør kan trækkes. Vejnavne placeres automatisk.
4. Vælg "Kopiér embed-kode", eller gem som SVG, PNG, PDF eller HTML. "Gem projekt" gemmer en fil, der kan åbnes igen.

Fortryd og Gentag virker også med Ctrl/⌘ + Z og Ctrl/⌘ + Skift + Z. Med kortet i fokus: piletaster, + og −, og Enter for en markør i midten.

## Adresser og koordinater
- **Husnumre:** Skriv fx "Algade 12 Vordingborg". Valget sætter markøren på adressen. Findes nummeret ikke, siger appen det og gætter ikke.
- **Google Maps:** Højreklik på stedet, klik på koordinaterne for at kopiere dem, og indsæt dem i søgefeltet. Et helt Google Maps-link virker også. Korte links (`maps.app.goo.gl`) kan ikke læses uden internet.
- Der er 147.325 adresser fra OpenStreetMap. Helt nye adresser kan mangle, til kortdata opdateres.
- I den redigerbare iframe følger husnumre kun med, når udsnittet har højst 8.000 adresser.

## Vej og flere markører på samme tid
Du kan fremhæve én vej og sætte op til 20 markører. Hver ny adresse og hvert nyt koordinat giver en ny markør, og kortet zoomer, så alt er med. "Ny markør" sætter en markør ved næste klik. Vælg en markør i listen eller på kortet for at ændre dens tekst og symbol. Farven er fælles. Vælger du "Tal eller bogstav" som symbol, nummereres nye markører automatisk, og du kan selv rette tegnet. Klik på "Symbol" for at se alle symboler med billede og beskrivelse. Grupperne står i `GRUPPER` i `index.html`. Symbolerne er tegnet til Kort-værksted. Tekstboksen har markørens farve eller er sort. Skrift og symbol kan hver for sig være sorte eller hvide.

## Skabelon
Vælg grafikkens opsætning under "Skabelon". Tekster, markører og miniaturekort bliver stående, når du skifter.
- **Klassisk:** Overskrift og forklaring over kortet, kilde og kredit i hver sin side. Nye kort og ældre projekter bruger den.
- **Linje:** Overskrift og forklaring på samme linje, når der er plads, og en tynd ramme om kortet.
- **Bjælke:** Mørk bjælke i top og bund. Kortet går helt ud til kanten.
- **Felt:** Overskriften ligger i et hvidt felt på kortet. Navne og miniaturekort viger for feltet. Dækker det en markør, siger appen det.

I Linje, Bjælke og Felt står forbehold, kilde og kredit samlet i bunden på en eller to linjer. Accentstregen har markørens farve. Målene står i `SKAB` og `skabelon()` i `index.html`.

## Kortstil
Nye kort starter med "Enkel". "Standard" er det detaljerede kort. "Enkel" har næsten hvid bund, tynde grå veje og færre navne og viser ikke skov, bebyggelse eller vejnumre, så markeringen træder tydeligst frem. Farverne til den enkle stil står i `REN` i `index.html`.

## Pulserende markør
Sæt flueben ved "Pulserende markør" for at få en ring til at brede sig ud fra den valgte markør. Tempoet kan være roligt (3 sekunder), normalt (2) eller hurtigt (1,2) og gælder alle pulserende markører på kortet. Animationen er ren CSS og virker i SVG, HTML og alle embed-koder. PNG og PDF viser markøren uden ring. Den står stille hos læsere, der har slået animationer fra, og i CMS'er, der fjerner `<style>`.

## Togstrækninger
Klik på "Vælg togstrækning", og vælg fra- og til-station. Er der flere rimelige ruter, foreslår appen op til tre, og du kan vise en eller flere. Med "Via" bestemmer du selv ruten. Du kan vælge op til fire via-stationer, og appen sætter dem selv i den korteste rækkefølge. Der kan være op til seks togstrækninger på kortet. Strækningen følger skinnerne i kortdata og kan vises sammen med en vej og markører. Længden er målt langs sporet. Metro, letbane, S-tog og veteranbaner er ikke med, og strækninger kan kun vises inden for kortets område. Kortet viser skinner, ikke hvilke tog der kører.

## Miniaturekort
Slå "Vis miniaturekort" til for at vise et lille oversigtskort oven på hovedkortet. Vælg udsnit, placering, størrelse og markør, eller træk det på plads. Markøren følger hændelsesmarkøren, eller midten af hovedkortet, hvis der ingen markør er. "Vis mobiludgave" viser grafikken, som den ser ud på en telefon.

Udsnittene er lister over kommuner ét sted i koden (`SYDVEST`, `SYDSJ`, `REGSJ`, `SJAELOE`):
- **Sydsjælland:** Næstved, Vordingborg, Faxe og Stevns.
- **Syd- og Vestsjælland:** Slagelse, Sorø, Næstved, Faxe og Vordingborg. Kun de fem kommuner tegnes, og den aktuelle er orange. Man kan også selv vælge en eller flere orange kommuner.
- **Region Sjælland:** De 17 kommuner, som regionen bestod af til og med 2026. Listen er uafhængig af den nye Region Østdanmark.
- **Sjælland og øerne:** De 17 kommuner plus hovedstadsområdet uden Bornholm, i alt 45.

"Skjul på små skærme" bruger ren CSS og skjuler miniaturekortet ved 480 pixel og derunder. I en iframe måles iframens bredde, ellers sidens bredde. Fjerner CMS'et `<style>`, bliver miniaturekortet vist på alle skærme.

## Filer
| Fil | Indhold |
|---|---|
| `index.html` | Appen med indbyggede kortdata. Er også forsiden på GitHub Pages |
| `dokumentation.md` | Denne side |
| `Sjaellandske-embed.txt` | Eksempel på statisk embed-kode uden JavaScript |
| `Sjaellandske-embed-redigerbar.txt` | Eksempel på redigerbar iframe |
| `Sjaellandske.svg` | Samme eksempel som SVG |
| `tools/byg_kortdata.py` | Udvælger, forenkler og pakker kortdata |
| `tools/byg_minidata.py` | Bygger konturerne til miniaturekortet |
| `tools/byg_adresser.py` | Pakker husnumre, køres efter `byg_kortdata.py` |
| `tools/kortformat.py` | Beskriver kortformatet og pakker det ud som GeoJSON |
| `tools/tjek_praecision.py`, `tools/daekning.json` | Præcisionstest og dækningsrapport |
| `tests/test.js`, `tests/test-fase2.js`, `tests/test-soegning.js` | Browsertest af hovedkort, miniaturekort og søgning |

## Datakilder og licens
| Data | Kilde | Version | Licens |
|---|---|---|---|
| Veje, navne, numre, jernbaner, skov, søer, bebyggelse, kyst, steder og kommunegrænser | OpenStreetMap via Geofabrik, `denmark-261227.osm.pbf` | Data fra 27.12.2026, hentet 28.12.2026 | [ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/) |
| Adresser | OpenStreetMap, samme fil | 27.12.2026 | ODbL 1.0 |
| Danmark i miniaturekortet (98 kommuner) | OpenStreetMap, samme fil | 27.12.2026 | ODbL 1.0 |
| Nabolande i miniaturekortet | Natural Earth 1:10 mio. 4.1.0, npm-pakken `world-atlas` 2.0.2 | Hentet 28.12.2026 | Public domain, ingen krav om kilde |

**Krævet kildetekst:** "© OpenStreetMap-bidragydere". Den står på kortet og i alle eksporter og må ikke fjernes. Skriften er lille på computer og bliver automatisk større på små skærme, så den kan læses. Teksten til højre er redaktionens egen kredit. Den kan ændres i feltet "Kredit nederst til højre" eller slås fra ved at tømme feltet. Standardteksten og appens versionsnummer står i konstanterne `KREDIT` og `VERSION` i `index.html`. Se også https://www.openstreetmap.org/copyright.

**Den bearbejdede database** er også under ODbL. Den ligger i HTML-filen i feltet `kortdata`, og metoden er `tools/byg_kortdata.py`. `python3 tools/kortformat.py kort.geojson` pakker databasen ud. Når kort offentliggøres, skal databasen kunne fås af andre. Det er opfyldt, så længe dette repo er offentligt. Bliver det privat, skal HTML-filen eller GeoJSON-filen udleveres til den, der beder om den.

**Kommunegrænser.** Opgaven bad om DAGI, men Dataforsyningen kunne ikke nås, da kortet blev bygget. Derfor bruges grænserne i OpenStreetMap. De er kontrolleret mod en forenklet DAGI-kopi fra R-pakken `dagirlite` (2021): Arealerne afviger højst 0,1 %. Grænserne afviger typisk ca. 2 m (median) og højst 94 m, hvor en del skyldes, at kopien er forenklet. DAGI-kopien er ikke med i appen.

## Projektion
Lokal transversal Mercator (GRS80, midtermeridian 11,75° Ø, 55,2° N, målestok 1). Nord er op midt på kortet, og drejningen er under 0,8 grader i yderkanten. Største målestoksfejl er 0,003 %. Den er defineret ét sted i appen (`PROJ`) og ét sted i scripts (`kortformat.py`).

## Udvalg og forenkling
- I de fem kommuner: alle offentlige veje samt private veje, markveje og stier med navn. 5 km uden for: kyst og større veje. Længere ude: kyst og de største veje. Mod nord går kortet lidt længere, så København H er med.
- Udeladt: indkørsler og parkeringsveje samt private veje, markveje og stier uden navn. En navngiven indkørsel beholdes kun, hvis vejnavnet ellers ville mangle.
- Forenkling: veje 0,8 m, kyst 2,5 m, søer 3 m, kommunegrænser 3 m, skov 4 m og bebyggelse 6 m. Miniaturekort: 130 m, og fælles kommunegrænser forenkles samlet. Øer under 0,25 km² er udeladt i miniaturekortet. Koordinater er afrundet til 0,5 m. Vejkryds bevares, så veje altid mødes.
- Samme vejnavn regnes som to veje, når der er over 150 m imellem.

| Kommune | Vejstykker i kilden | Medtaget | Km i kilden | Km udvalgt | Km i appen |
|---|---|---|---|---|---|
| Slagelse | 20.525 | 5.127 | 3.197 | 1.606 | 1.606 |
| Sorø | 8.863 | 2.112 | 1.469 | 768 | 768 |
| Næstved | 20.331 | 5.247 | 3.365 | 1.730 | 1.730 |
| Faxe | 10.813 | 2.455 | 1.857 | 960 | 960 |
| Vordingborg | 18.454 | 4.293 | 3.093 | 1.461 | 1.461 |

Næsten hele forskellen er stier, mark- og skovveje og adgangsveje uden navn. Fordelingen står i `tools/daekning.json`.

## Præcision
- 14 adresser på fredede bygninger, mindst to i hver kommune, er sammenlignet med koordinater fra Wikipedias lister over fredede bygninger. Største afvigelse er 41 m (Storegade 48, Stege). 12 af 14 ligger inden for 1 m. Kilderne kan begge bygge på det offentlige adresseregister og er derfor måske ikke helt uafhængige.
- Kildens 155.725 vejpunkter i kommunerne ligger i median 0,1 m fra vejene i appen, og 99 % ligger inden for 0,8 m. To punkter på en privat vej uden navn er udeladt.

## Opdatér kortdata
```
pip install osmium shapely pyproj numpy
python3 tools/byg_kortdata.py sti/til/denmark-latest.osm.pbf
python3 tools/byg_adresser.py sti/til/denmark-latest.osm.pbf
npm pack world-atlas && tar xzf world-atlas-*.tgz
python3 tools/byg_minidata.py sti/til/denmark-latest.osm.pbf package/countries-10m.json
node tools/lav_eksempler.js
node tests/test.js && MINI=1 node tests/test.js && node tests/test-fase2.js && node tests/test-soegning.js
```
Hent filen fra https://download.geofabrik.de/europe/denmark.html (ca. 480 MB). Scriptet skriver de nye data direkte ind i HTML-filen. Rådata skal ikke i git. Uden filnavn henter scriptet selv filen.

## Begrænsninger
- Kræver en browser fra 2023 eller nyere (`DecompressionStream`). Statiske embed-koder har ikke det krav.
- Ren SVG kræver et HTML-felt, der tillader SVG. Iframe kræver, at CMS'et tillader `srcdoc`, og den redigerbare også scripts. Det er ikke afprøvet i Sjællandskes CMS.
- Redigerbar kode fylder typisk 60-300 kB og op til ca. 900 kB for store områder. Miniaturekortet lægger ca. 75 kB til. Den kan kun flyttes inden for det medsendte udsnit, og de mindste veje kan være udeladt.
- På en telefon er vejnavnene i et indlejret kort små, fordi hele grafikken skaleres ned.
- PDF bruger standardskriften Helvetica uden at indlejre den og kan ikke vise emoji.
