# Ons Escalatielog Audit

![Version: 0.28.0](https://img.shields.io/badge/version-0.28.0-00A0C8.svg)
[![License: MIT](https://img.shields.io/badge/license-MIT-yellow.svg)](LICENSE)

Ons Escalatielog Audit is een zelfstandige webpagina voor het controleren van `.xlsx`-exports met escalatielogs uit Nedap Ons. De webui maakt opvallende patronen zichtbaar en laat je doorklikken naar de bijbehorende Excelregels. Grafieken en overzichten ondersteunen de controle van deze patronen en de bijbehorende bronregels.

De analyse draait volledig in de browser. Het Excelbestand wordt niet geüpload en de webui maakt geen verbinding met externe diensten.

[Download de nieuwste versie](https://github.com/beecave-homelab/ons-escalatielog-audit/releases/latest) of ga naar [Gebruik](#gebruik) voor de stappen. Nog geen eigen export bij de hand? [Oefen met de rondleiding](#oefenen-met-de-rondleiding).

## Zo werkt de analyse

![Lokale analyseketen van Excel-export naar overzichten, bronregels en exports](docs/assets/analyseketen.svg)

De browser leest het werkblad en filtert bekende systeemregels en exacte duplicaten uit de inhoudelijke tellingen. De overgebleven regels vormen de auditpopulatie.

Op basis hiervan berekent de webui tellingen, signalen, tijdvensters en vergelijkingen met vergelijkbare medewerkers. Je kunt vanuit iedere uitkomst de bijbehorende bronregels bekijken.

> [!IMPORTANT]
> Een signaal is geen bewijs van onrechtmatige toegang of dossierinzage. Controleer altijd de achterliggende gegevens voordat je conclusies trekt.

## Wat doet de webui?

De webui biedt de volgende mogelijkheden:

- **Tellingen en overzichten.** Bekijk escalaties per medewerker, cliënt, locatie, team, deskundigheid, reden en tijdstip. Bekende systeemmeldingen en exacte duplicaten tellen niet mee in de inhoudelijke resultaten.
- **Patroonherkenning.** Onderzoek her-escalaties, hoge volumes, spreiding over cliënten, nachtgebruik en problemen met de datakwaliteit.
- **Peervergelijkingen.** Vergelijk medewerkers met vergelijkbare collega's. Bekijk de mediaan en de middelste helft van de peerwaarden. Vergelijk ook escalaties per actieve dag, afzonderlijk per team en deskundigheid. Een actieve dag bewijst geen gewerkte dienst. De analyse onderzoekt ook korte pieken, cliëntclusters en concentraties.
- **Uitleg bij signalen.** Lees hoe de webui controleprioriteit, her-escalaties, geselecteerde tijdvensters, peer-ratio's en top-3-concentratie bepaalt. Groepssignalen zoals hoog dagvolume blijven zichtbaar, maar verhogen de controleprioriteit van losse regels niet. Deze uitleg staat zowel in de webui als in het HTML-rapport. Details tonen de gekoppelde tijden. Het rapport bevat bij her-escalatie ook een fictief rekenvoorbeeld.
- **Verdelingen.** Bekijk hoe lang geldige activaties op zich laten wachten en welk deel van de regels per medewerker, cliënt of team een signaal heeft. Bij groepssignalen staan ook unieke medewerkers, cliënten of piekdagen.
- **Tijdlijnen.** Bekijk wanneer een activatie als laat telt en welke starturen binnen het nachtvenster vallen. Late activatie begint strikt ná de ingestelde grens. De tijdlijnen gebruiken de actuele analyse-instellingen en staan ook in het HTML-rapport.
- **Kerncijfers.** Gebruik Tab om langs de vijf kerncijfers te gaan. Een blauwe rand geeft de focus aan. Met Enter open je de bronregels en met Escape keer je terug.
- **Controleprioriteit.** Onder de vijf kerncijfers op Overzicht open je met Hoog, Midden of Basis de bijbehorende Excelregels. Met Escape keer je terug naar dezelfde knop. De prioriteit bepaalt alleen de beoordelingsvolgorde.
- **Opvallendheden om te onderzoeken.** Je ziet eerst drie van de standaard tien bevindingen. De uitklapknop verschijnt alleen bij meer dan drie bevindingen. Kies **Alle 10 bekijken** voor de rest of pas het aantal aan van 1 tot en met 50. Inklappen verandert de selectie voor de samenvatting en de exports niet. De drie controlecategorieën Activatie en herhaling, Volume en spreiding en Datakwaliteit kunnen dezelfde auditregels bevatten; hun aantallen zijn daarom niet optelbaar.
- **Tijdpatroon.** Bekijk ruwe aantallen én weekdaggemiddelden, met het aantal kalenderdagen en een melding als er dagen zonder auditregels zijn. Bij Auditlogica staat zo nodig een waarschuwing over de klokovergang.
- **Controleerbare brongegevens.** Open vanuit cijfers, grafieken en tabellen de Excelregels waarop de uitkomsten zijn gebaseerd.
- **Losse visuals.** Exporteer acht gerichte PNG’s in één ZIP: auditsamenvatting, opvallendheden, signalen per thema, tijdpatroon, cliëntspreiding, medewerkers, teams en opgegeven redenen. Kies onder **Eén afbeelding als PNG** een van deze afbeeldingen of het optionele medewerkerprofiel voor een losse download. Iedere afbeelding bevat herkomst en relevante analysecontext. Je kunt de afbeeldingen bijvoorbeeld toevoegen aan een TOPdesk-melding.
- **Dashboard als PNG.** Exporteer het volledige dashboard als één afbeelding met een vaste indeling. Ook onderdelen buiten het zichtbare scherm worden meegenomen, inclusief volledige labels, periode, analysetijdstip, versie en toegepaste instellingen.
- **Rapportages.** Exporteer aandachtspunten, het gefilterde medewerkersoverzicht, bronregels en een zelfstandig HTML-rapport. Het rapport bevat de auditflow, themabalken, tijdpatronen per weekdag en uur, en topgrafieken naast de bijbehorende tabellen.
- **Interactieve rapporttabellen.** Zoek en filter direct boven de tabellen in het HTML-rapport. Een teller toont hoeveel opgenomen regels zichtbaar zijn. Brede tabellen kun je horizontaal verschuiven. Bij afdrukken worden alle opgenomen regels getoond, ook wanneer filters actief zijn.

Met het toetsenbord wissel je tussen tabbladen met de pijltjestoetsen, Home en End. Sorteer een tabel via de knop in een kolomkop; de pijl toont de richting. In **Aandachtspunten** sorteren start- en activatietijden chronologisch, ook als Excel getallen en datumtekst door elkaar gebruikt. Meldingen staan ook bij de exportknoppen en instellingen. Bij ongeldige instellingen gaat de focus naar het veld en lees je welke waarden zijn toegestaan.

De gebruikte berekeningen, definities en signaleringsregels staan in [Berekeningen, tellingen en patroonherkenning](docs/berekeningen-en-patroonherkenning.md).

## Oefenen met de rondleiding

Download [escalatielog-audit-rondleiding.html](escalatielog-audit-rondleiding.html) en open dit bestand rechtstreeks in je browser. Je hebt geen server, installatie of losse Excel-export nodig. De oefenvariant laadt bij openen en verversen automatisch de vaste synthetische gegevens en start op Overzicht. Aan de vaste balk herken je dat je in de oefenomgeving werkt. De gewone webui blijft beschikbaar voor je eigen exports.

Je oefent met de overzichten, bronregels, filters, datakwaliteit, instellingen en exports. De rondleiding legt ook uit wat de cijfers wel en niet aantonen. Klik op een onderstreepte knopnaam of gebruik Tab en Enter om de bijbehorende knop aan te wijzen zonder die uit te voeren.

Gebruik **Vorige** en **Volgende** om door de uitleg te gaan, of **Stoppen** (Escape) om zelfstandig te oefenen. **Hervatten** gaat verder waar je was; **Opnieuw beginnen** herstelt de oefengegevens en standaardinstellingen. Je kunt in de rondleiding geen eigen bron- of instellingenbestand inladen.

## Gebruik

Je hoeft niets te installeren en hebt geen webserver nodig.

### Twee manieren om de webui te gebruiken

**Online showcase**

[Bekijk de webui](https://beecave-homelab.github.io/ons-escalatielog-audit/escalatielog-audit-webui.html) direct in je browser.

De showcase kan al wijzigingen bevatten die nog niet in de nieuwste download zitten. Gebruik voor analyses de lokale release die voor jouw organisatie is vastgesteld.

Je kunt de showcase uitproberen met het [synthetische voorbeeldbestand](https://github.com/beecave-homelab/ons-escalatielog-audit/raw/refs/heads/main/tests/fixtures/synthetic-escalatielog.xlsx). Dit bestand bevat geen echte persoonsgegevens.

**Lokale kopie voor analyse**

[Download de nieuwste GitHub Release](https://github.com/beecave-homelab/ons-escalatielog-audit/releases/latest).

Je kunt kiezen uit de losse webui-HTML, de losse rondleiding of een ZIP met de webui, uitleg en diagrammen. Pak de ZIP volledig uit en behoud de mapstructuur.

Gebruik voor analyses een lokaal vastgestelde versie. Controleer de download met het meegeleverde `SHA256SUMS.txt`.

Op macOS:

`shasum -a 256 -c SHA256SUMS.txt`

Op Linux:

`sha256sum -c SHA256SUMS.txt`

Download de webui-HTML, de rondleiding en de ZIP in dezelfde map om alle bestanden te kunnen controleren; `SHA256SUMS.txt` verwacht ze alle drie.

Alle varianten verwerken de ingelezen Excelgegevens uitsluitend in het geheugen van je browser.

Bij het openen van de online showcase ontvangt GitHub het paginaverzoek en registreert het bezoekers-IP voor beveiligingsdoeleinden. De inhoud van je Excelbestand wordt niet verzonden.

### Analyse uitvoeren

1. Open `escalatielog-audit-webui.html` in een recente versie van Edge, Chrome, Firefox of Safari. Minimaal vereist zijn Edge/Chrome 80, Firefox 113 of Safari 16.4.
2. Selecteer een `.xlsx`-export of sleep het bestand naar het uploadvak.
3. Open zo nodig **Instellingen** en pas de drempels of signalen aan. Dit kan ook al vóór het kiezen van een bestand. Klik daarna op **Analyse uitvoeren**.
4. Controleer eerst **Auditlogica** en **Datakwaliteit**.
5. Bekijk vervolgens **Overzicht** en **Aandachtspunten**. De gemengde selectie **Opvallendheden om te onderzoeken** toont auditregels, bursts en cliëntclusters met hun selectiereden. Kies hoeveel je wilt zien (1–50) en klik op **Selectie toepassen**. Onder **Samenvatting maken en kopiëren** begint de standaardtekst met lopende zinnen. Je kunt het sjabloon met toegestane placeholders aanpassen, het tekstvoorbeeld controleren en de samenvatting kopiëren. Deze tekst kan persoonsgegevens bevatten.
6. Klik op een cijfer, grafiek of tabelregel om de bijbehorende bronregels te openen. Je kunt deze doorzoeken en filteren op team, deskundigheid, doeltype en auditcontext. **Bronregels CSV** bevat de volledige geopende selectie, ook wanneer filters actief zijn.
7. Pas zo nodig de instellingen aan en klik op **Analyse opnieuw uitvoeren**.
8. Download op **Medewerkers** via **Medewerkers CSV** het overzicht met de huidige zoekterm, team- en deskundigheidsfilters en sorteervolgorde. De export bevat alle passende medewerkers, ook voorbij de eerste 500 getoonde regels. Bij een lege selectie bevat de CSV alleen kolomkoppen. Exporteer verder de gewenste aandachtspunten, bronregels of rapportages. Je kunt ook kiezen voor **Dashboard als PNG** of **Acht PNG’s als ZIP**. Via **Eén afbeelding als PNG** kies je direct een afzonderlijke afbeelding; het medewerkerprofiel is alleen daar beschikbaar.

De PNG-export en het HTML-rapport gebruiken de laatste succesvolle analyse. Heb je instellingen gewijzigd? Klik dan eerst op **Analyse opnieuw uitvoeren** om die wijzigingen toe te passen. Mislukt die heranalyse, dan blijven de vorige analyse en instellingen actief.

### Instellingen bewaren en inladen

Open **Instellingen** in het uploadvak om je auditinstellingen lokaal te bewaren en bij een volgende controle weer in te laden.

- **Instellingen exporteren** downloadt je huidige formulierwaarden als `escalatielog-audit-instellingen.json`. Bij ongeldige waarden geeft de webui een melding en maakt zij geen bestand aan.
- **Instellingen importeren** vult het formulier met de waarden uit een geldig instellingenbestand. Als de webui het bestand afwijst, verandert er niets aan je formulier of analyseresultaten.
- Klik daarna op **Analyse uitvoeren** of **Analyse opnieuw uitvoeren** om de ingelezen instellingen toe te passen. Tot die tijd gebruiken exports de instellingen van de laatste succesvolle analyse.

Het instellingenbestand bevat alleen drempels en keuzes over welke signalen je aan- of uitzet. Het bevat geen Excelgegevens, analyseresultaten, bronregels of persoonsgegevens. In- en uitladen gebeurt zonder browseropslag of netwerkverkeer.

## Vereiste invoer

Gebruik het [Excel-rapport van het escalatielog](https://support.nedap-ons.nl/support/solutions/articles/103000265692-ons-autorisatie-uitgevoerde-escalaties-in-het-escalatielog-bekijken#excel-rapport) uit Nedap Ons.

De webui verwacht de volgende 14 kolommen:

- `Gebruiker`
- `Medewerkernummer`
- `Medewerkersteam`
- `Deskundigheid medewerker`
- `Gebruikersnaam`
- `Escalatie reden`
- `Tijdsduur (min.)`
- `Escalatiedoel type`
- `Escalatiedoel naam`
- `Escalatiedoel identificatienummer`
- `Hoofdlocatie cliënt`
- `Gestart op`
- `Geactiveerd op`
- `Bron`

De webui zoekt naar het eerste werkblad waarin alle vereiste kolommen voorkomen. De kolomkoppen moeten in een van de eerste tien rijen staan. Gegevens uit meerdere werkbladen worden niet samengevoegd.

Voldoet geen enkel werkblad, dan toont de webui een foutmelding met:

- De ontbrekende kolommen.
- Het werkblad dat het beste overeenkomt.
- Het rijnummer van de mogelijke kopregel.
- Het aantal herkende vereiste kolommen.

De melding vermeldt ook dat alleen de eerste tien rijen zijn gecontroleerd.

Foutcellen in de export, zoals `#N/A`, leest de webui in als lege waarden. Staat een foutcel in een regel die geen systeemmelding is, dan verschijnt die onder **Datakwaliteit** als *Foutcel in bron*, zodat je de export kunt controleren. Foutcellen in systeemmeldingen worden daar niet gemeld.

Een afzonderlijk onderdeel van het XLSX-bestand mag uitgepakt maximaal 512 MB groot zijn; grotere onderdelen weigert de webui met een melding.

## Uitkomsten beoordelen

Controleer bij iedere analyse:

1. Of de export de juiste periode bevat.
2. Welke systeemregels en duplicaten buiten de inhoudelijke tellingen zijn gehouden.
3. Of ontbrekende of ongeldige waarden invloed hebben op de resultaten.
4. Of de ingestelde drempels passen bij je eigen organisatie.
5. Welke bronregels bij een signaal horen.
6. Of de planning, het rooster, de autorisatie of de dossierlogging het gevonden patroon verklaart.

De verschillende onderdelen van de webui gebruiken niet altijd dezelfde selecties. **Datakwaliteit** onderzoekt bijvoorbeeld ook duplicaten, terwijl de inhoudelijke tellingen deze regels niet dubbel meetellen.

Eén bronregel kan meerdere signalen opleveren. Bij **Aandachtspunten** telt die regel echter maar één keer mee.

Lees de [technische documentatie](docs/berekeningen-en-patroonherkenning.md) voor de precieze definities en berekeningen.

## Privacy

De webui verwerkt de Excelgegevens uitsluitend in het geheugen van de browser. Wanneer je de pagina sluit of vernieuwt, worden de ingelezen gegevens gewist.

Bestanden die je exporteert, blijven wel op je apparaat staan. ZIP-, PNG-, CSV- en HTML-bestanden en gekopieerde samenvattingen kunnen persoonsgegevens bevatten. Bewaar en deel ze volgens de interne afspraken van je organisatie.

## Licentie

Dit project valt onder de [MIT-licentie](LICENSE).
