# Changelog

Alle noemenswaardige wijzigingen aan dit project worden in dit bestand vastgelegd. Versies volgen [Semantic Versioning](https://semver.org/lang/nl/).

## [Nog niet uitgebracht]

## [0.28.0] - 2026-12-14

### Wat is er veranderd?

- Op Overzicht staan vijf kerncijfers en de prioriteiten Hoog, Midden en Basis bovenaan. Open een prioriteit om de bijbehorende Excelregels te controleren. Van de geselecteerde opvallendheden zie je meteen de eerste drie. De vijf kerncijfers staan in één balk. Bij toetsenbordbediening geeft een blauwe rand aan welk kerncijfer de focus heeft. De uitklapknop verschijnt alleen als er meer dan drie bevindingen zijn (#155).

### Onderhoud

- Laat browser- en SVG-tests bij geblokkeerde lokale bestandsnavigatie via een tijdelijke lokale server draaien. De netwerkcontroles en applicatiedekking blijven intact (#140).
- Gebruik één setup voor ontwikkeling op macOS en Linux en één aparte Chromium-testbrowser voor pytest en de SVG-controle (#91).

## [0.27.1] - 2026-12-05

### Wat is er veranderd?

- Groepssignalen hebben een eigen filter en verhogen de controleprioriteit van losse regels niet meer. In Top-X zie je maximaal één auditregel per herkenbaar medewerker-cliëntpaar. In de volledige tabel blijven alle regels staan (#137).
- Bij Aandachtspunten zie je de verdeling van activatievertragingen, met de mediaan en de uitschieters. De tabellen tonen ook signaalpercentages per medewerker, cliënt en team. Bij terugkerende patronen zie je op hoeveel dagen ze voorkomen (#137).
- Datakwaliteit meldt ontbrekende deskundigheid of locatie-ID's, schrijfvarianten en mogelijke bijna-duplicaten. De tool verwijdert die mogelijke dubbelen niet (#137).
- De README in de ZIP wijst direct naar de download, de gebruiksstappen en de rondleiding. Interne beheerdetails zijn eruit gehaald (#146).

## [0.26.0] - 2026-12-04

### Toegevoegd

- Kies of de her-escalatiecontrole de duur uit het log gebruikt. De vaste termijn blijft standaard en dient als terugval als de bronduur niet bruikbaar is. In het detail staat welke termijn is toegepast (#134).

### Opgelost

- Een latere activatie kan een eerdere snelle her-escalatie niet meer maskeren. Een zeer snelle her-escalatie krijgt ook prioriteit Hoog als het gewone her-escalatiesignaal uitstaat (#134).

## [0.25.1] - 2026-12-04

### Opgelost

- Toon een decimale komma bij **Escalaties per actieve dag** in **Medewerkers** en **Peers**. De berekening, sortering en CSV-export veranderen niet (#144).

## [0.25.0] - 2026-12-03

### Toegevoegd

- Toon bij tijdpatronen ook weekdaggemiddelden en kalenderdekking, signaleer Nederlandse klokovergangen en gebruik hetzelfde waargenomen bronbereik in de webui en exports (#136).

## [0.24.0] - 2026-12-03

### Toegevoegd

- Toon de middelste helft van de peerwaarden en escalaties per actieve dag. Toets team- en deskundigheidscontext afzonderlijk, zodat een ontbrekende of wisselende waarde de andere vergelijking niet uitsluit (#135).

## [0.23.0] - 2026-12-02

### Toegevoegd

- Voeg **Medewerkers CSV** toe aan het medewerkersoverzicht. De lokale export volgt de gecombineerde zoekterm, team- en deskundigheidsfilters, sorteervolgorde en kolomvolgorde van de tabel. Alle passende medewerkers worden opgenomen, ook voorbij de weergavelimiet; bij een lege selectie bevat het bestand alleen kolomkoppen (#139).

## [0.22.1] - 2026-11-30

### Opgelost

- Sluit ontbrekende medewerkersleutels en ontbrekende teams uit van `Unieke medewerkers`, `Unieke teams` en topselecties in **Redengebruik**, zodat de aantallen aansluiten op **Redenen**, en toon bij `Top medewerker` de meest voorkomende naam. Gebruik de sleutel als terugval en voeg die toe bij naamgenoten (#133).
- Behandel de losse plaatshouder `-` ook bij sleutels in **Datakwaliteit** (`addSet`) en bij `reasonNorm` als ontbrekend, zodat `-` geen vals `Identifierconflict` of aparte redengroep veroorzaakt (#133).
- Sluit lege en ontbrekende redenen in alle aggregatietabellen uit bij `Unieke redenen` en bepaal `Meest voorkomende reden` op genormaliseerde redenen met weergave van de meest voorkomende schrijfwijze (#133).
- Bereken `Escalaties per waargenomen medewerker` in **Teams** en **Deskundigheden** alleen over regels met een herkenbare medewerkersleutel (lege cel bij 0 medewerkers) en gebruik bij `Nacht %` in **Deskundigheden** het aantal regels met een geldige starttijd als noemer (lege cel bij 0 geldige starttijden) (#133).
- Leid weergavemetadata bij bursts en cliëntclusters af via `mostCommon()` over de regels van het geselecteerde venster en gebruik `mostCommon()` in **Concentratie** in plaats van de eerst aangetroffen regel (#133).
- Sorteer Nederlandse datumtijdstrings (`dd-mm-yyyy, hh:mm[:ss]`) en ondersteunde ISO-tijdstippen chronologisch in tabellen, zodat datums over maand- en jaargrenzen in de juiste volgorde staan. In **Aandachtspunten** geldt dat ook als Excel-serienummers en datumtekst door elkaar staan (#133).
- Rond numerieke Excel-datums af op hele seconden, ook als het afgeronde tijdstip op de volgende dag valt (#133).
- Onderscheid in **Auditlogica** de bekende bronduren van 30 en 600 minuten van de ingestelde toegangstermijn voor her-escalatie (standaard 840 minuten) (#133).
- Voeg terugvalsortering toe in **Peeranalyse** (`Ratio volume / team+deskundigheid`, daarna `Ratio volume / team`, daarna `Ratio volume / deskundigheid` en `Escalaties`) en voorkom dat `Top-3 cliëntaandeel % = 0` in **Concentratie** als lege cel achteraan sorteert (#133).

## [0.22.0] - 2026-11-28

### Gewijzigd

- Groepeer medewerkers met gelijke waarden in het medewerkerprofiel (scatterplot) tot één geschaalde stip met teller, zodat overlappende medewerkers zichtbaar blijven en één klik alle bijbehorende bronregels opent. Voeg gehele aswaarden, een `y = x`-referentielijn en een kleurlegenda (gelijk aan de PNG-export) toe (#130).
- Toon alle niet-nulwaarden direct in de tijdheatmap, voeg een kleurlegenda met aantallen en eventuele ontbrekende starttijden toe, verbeter het contrast van de uurkoppen en heatmapniveaus en markeer het ingestelde nachtvenster in zowel de heatmap als de uurgrafiek onder **Tijdpatroon** (#130).
- Zet de eerste identificerende kolom vast in hoofdtabellen, plaats interpretatiekolommen direct in zicht bij **Aandachtspunten**, **Medewerkers**, **Cliënten**, **Locaties**, **Peeranalyse** en **Concentratie**, lijn getallen rechts uit met `tabular-nums` en voeg status- en categoriepills toe bij **Auditlogica**, **Datakwaliteit** en **Opvallendheden**. **Datakwaliteit** krijgt daarbij een filter op `Type issue` (#130).
- Maak de uploadkaart na een geslaagde analyse compacter (met behoud van zichtbare foutmeldingen bij mislukte exports, instellingenimport of heranalyse, #132), zet de twee uitlegkaarten bij **Aandachtspunten** op brede schermen naast elkaar, voorkom afgekapt labelverlies in balkgrafieken, toon aandelen in procenten en toon de prioriteitslabels `Hoog`, `Midden` en `Basis` op de kaarten onder **Controlefocus** (#130).
- Toon bij een bronregel-drilldown van één of twee regels een compacte samenvattingskaart boven de tabel en verberg de overbodige filterbalk wanneer er maar één regel is (#130).

### Onderhoud

- Werk `playwright` bij van `1.52.0` naar `1.65.2` en ondersteun het nieuwe headless-shell-pad in `ci.yml`, zodat `Volledige CI` en `SVG-tekstcontrole` weer slagen op `ubuntu-latest` (Ubuntu 26.04) (#128).
- Werk `actions/setup-python` bij van `7.0.0` naar `7.1.0` in de GitHub Actions-workflows (#124).
- Werk `astral-sh/setup-uv` bij van `10.3.0` naar `10.4.0` in de CI- en SVG-tekstcontroleworkflows (#127).

## [0.21.0] - 2026-10-24

### Opgelost

- Markeer ook de uitgeschakelde knop **Bestand kiezen** wanneer je die vanuit de rondleiding aanwijst. Benoem dat de knop uitgeschakeld blijft en behoud de focus op de verwijzing in de uitleg (#122).

- Plaats op Overzicht de populatie- en aandachtspuntenkaarten vóór **Opvallendheden om te onderzoeken**, ook in de gegenereerde rondleiding. Houd tijdens de rondleiding de tabbalk zichtbaar, markeer het actieve tabblad en schuif dat bij een tabwissel in beeld (#122).

- Houd de tourknoppen bereikbaar wanneer de uitleg scrolt en plaats bronregeldialogen binnen de werkelijk beschikbare ruimte onder de oefenbalk, naast of boven de uitleg. Dit geldt ook bij handmatig geopende bronregels, lagere vensters, mobiele schermen en na stoppen. Markeer geen achterliggend onderdeel zolang een bronregeldialoog ervoor staat. Behoud de doorklik naar bronregels bij Datakwaliteit na het herstellen van de tabelfilters (#122).

### Gewijzigd

- Leg in de rondleiding de begrippen bronregel, auditpopulatie, signaal en activatievertraging uit voor nieuwe gebruikers. Verbind elke stap aan de bediening en benoem wat de cijfers wel en niet aantonen, inclusief ontbrekende cliëntnummers, overlappende tellingen en de context die voor beoordeling nodig is (#122).

### Toegevoegd

- Maak knopnamen in de rondleiding aanwijsbaar zonder de bijbehorende actie uit te voeren. Houd de volledige aangewezen knop op mobiele schermen en na vensterwijzigingen vrij van de uitleg. Controleer de koppelingen bij generatie en test de nieuwe toetsenbordstops (#122).
- Voeg een zelfstandige HTML-rondleiding toe met vooraf geladen synthetische gegevens, veertien begeleide stappen en vrij oefenen. Bestandsimport is in deze oefenvariant uitgeschakeld. Stoppen, hervatten en opnieuw beginnen werken zonder browseropslag; opnieuw beginnen herstelt de standaardinstellingen en Top-X=10 (#122).
- Genereer de rondleiding reproduceerbaar uit de actuele webui en de vaste synthetische fixture. Neem het kant-en-klare bestand als losse download en in het bestaande releasepakket op. Noem in de downloadinstructie alle drie de releasebestanden, zodat de controlesomcontrole met precies de gedocumenteerde bestanden slaagt (#122).

## [0.20.3] - 2026-10-24

### Gewijzigd

- Vervang de initialen EA in de applicatiekop door het gekozen R6-tijdheatmapicoon met twaalf paarse vakken. Het browsertabblad krijgt de bijbehorende vereenvoudigde variant met vier vakken; beide iconen blijven ingebouwd in de zelfstandige HTML. Het favicon bevat ook een PNG-fallback van 32×32 pixels voor browsers zonder SVG-faviconondersteuning.

### Onderhoud

- Werk de ontwikkelafhankelijkheid pytest bij van 9.0.2 naar 9.0.3 (#120).

## [0.20.2] - 2026-10-23

### Gewijzigd

- Rangschik de vijf grafieken op **Overzicht** op brede schermen in drie ruimere rijen: het medewerkerprofiel over de volle breedte, daarna medewerkers naast teams en cliëntspreiding naast redenen. Op smalle schermen blijven de grafieken in dezelfde volgorde onder elkaar staan; titels, toelichtingen, tellingen en doorklikdetails blijven ongewijzigd (#116).
- Verplaats **Eén afbeelding als PNG** naar de exportknoppen in de werkbalk. De knop klapt het keuzepaneel daaronder open en weer dicht, ook met het toetsenbord; de aparte balk onder de werkbalk verdwijnt (#114).

## [0.20.1] - 2026-10-22

### Gewijzigd

- Verwijder het dubbele tabblad **Instellingen** uit de hoofdtabbalk. De knop **Instellingen** in het uploadvak opent het instellingenpaneel en verbergt de analysepanelen zonder een tab te selecteren; iedere tabkeuze keert terug naar de analyse (#113).
- Groepeer **Analyse (opnieuw) uitvoeren**, **Instellingen exporteren** en **Instellingen importeren** in het instellingenpaneel tot één uitgelijnde actiegroep, zodat de knoppen niet meer verspringen of over meerdere regels breken, ook op smalle schermen (#115).

## [0.20.0] - 2026-10-22

### Gewijzigd

- Vervang de uitputtende losse PNG-bundel door acht gerichte afbeeldingen, ook bij lege resultaten. De nieuwe auditsamenvatting verenigt populaties en prioriteiten; Signalen per thema combineert unieke thematellingen met afzonderlijke signalen, nulwaarden, toegepaste drempels en vervolgaanwijzingen. Medewerker- en teamgrafieken blijven standaard aanwezig (#106).
- Download iedere standaardafbeelding of het optionele medewerkerprofiel rechtstreeks via **Eén afbeelding als PNG**. PNG’s bevatten compacte herkomst, relevante instellingen en één waarschuwing; de ZIP gebruikt korte bestandsnamen zoals `01_auditsamenvatting.png`. De volledige dashboard-PNG en het HTML-rapport blijven beschikbaar. Analyse, signalen en CSV-kolommen blijven gelijk (#106).

## [0.19.6] - 2026-10-22

### Gewijzigd

- Gebruik consequent de naam Ons Escalatielog Audit en beschrijf de werking met grafieken, overzichten en bronregels in de ondertitel. Maak actuele teksten en de drie controlecategorieën rolneutraal; vermeld dat hun aantallen kunnen overlappen en niet optelbaar zijn (#104).
- Toon standaard tien opvallendheden. Het instelbare bereik van 1–50, de selectievolgorde en de gedeelde selectie in HTML-rapport en PNG-exports blijven gelijk (#104).

## [0.19.5] - 2026-10-22

### Gewijzigd

- Sta in het HTML-rapport alleen het eigen filterscript toe via een SHA-256-hash in de beveiligingsrichtlijn (CSP), in plaats van `'unsafe-inline'`. Andere inline scripts en gebeurtenishandlers in het rapport blokkeert de browser. De export berekent de hash lokaal met Web Crypto (#65).
- Weiger XLSX-onderdelen die uitgepakt groter zijn dan 512 MB of waarvan de uitgepakte grootte afwijkt van de ZIP-inhoudsopgave, met een duidelijke melding in plaats van een vastlopend tabblad (#65).

## [0.19.4] - 2026-10-22

### Onderhoud

- Werk `astral-sh/setup-uv` bij van 10.2.0 naar 10.3.0 in de CI- en SVG-tekstcontroleworkflows. De vastgezette uv-versie blijft 0.12.23 (#108).
- Verduidelijk de instructies voor screenshots bij issues uit browserfeedback.
- Herschrijf de rekenreferentie vanaf §4.1 tot samenhangende alinea's met een vaste volgorde van regel, voorwaarde, uitzondering en gevolg. Bij het zoeken en filteren in bronregeldetails staat de technische werking nu apart van de gebruiksuitleg. Definities, getallen, koppen en ankers blijven gelijk. AGENTS.md bevat daarvoor nu schrijfregels (#97).
- AGENTS.md is volledig naar het Nederlands vertaald. Een nieuwe taalsectie schrijft Nederlands voor in gebruikers- en projectteksten, en Engels in code, identifiers en codecommentaar. Ook moeten agents voortaan hun tijdelijke bestanden, zoals bestanden in `/tmp`, en zelf gestarte processen opruimen voordat ze een taak afronden.
- Vertaal commentaar en docstrings in tests, scripts, Bash-scripts en configuratiebestanden naar het Engels. Hulpteksten, meldingen en uitvoer blijven Nederlands; `check-svg-text-bounds.sh` heeft nu de vaste scriptheader (#101, #102, #103).
- Vertaal het CSS- en JavaScript-commentaar in de webui naar het Engels. Gedrag, teksten in de webui en exports blijven gelijk. Daarmee is al het codecommentaar Engels en vervalt de overgangsregel in AGENTS.md (#99, #100).

## [0.19.3] - 2026-10-19

### Opgelost

- Maak hoofdtabbladen en subtabs van Verdieping bedienbaar met pijltjestoetsen, Home en End. Rollen, geselecteerde toestand en koppelingen met de panelen volgen de actieve tab. Tabelkoppen bevatten sorteerknoppen met zichtbare richting en `aria-sort`; zoekvelden noemen de tabel (#56).
- Toon export- en instellingsmeldingen ook bij de actie, met één gedeelde schermlezeraankondiging. PNG- en ZIP-successen gebruiken de bestaande succesopmaak. Ongeldige instellingen noemen het veldlabel en toegestane bereik, krijgen focus en een foutmarkering; de markering verdwijnt zodra de invoer geldig is (#61).

### Onderhoud

- Rapporteer met Chromium CDP welke benoemde functies van het inline applicatiescript worden aangeroepen in een vast synthetisch referentiescenario. De pytest-samenvatting toont de meting en niet-aangeroepen functies ook in CI, zonder nieuwe drempel. Verduidelijk dat de bestaande 85%-poort Python-testcode meet en geen dekking van de JavaScript-app of ontwikkelscripts (#58).

## [0.19.2] - 2026-10-19

### Onderhoud

- Verminder herhaald rekenwerk bij grote exports: hergebruik controleprioriteiten, houd unieke waarden in burst- en cliëntvensters bij en groepeer vergelijkbare medewerkers vooraf. Analyse-uitkomsten, bronselecties en exports blijven gelijk. De regressietest wacht op de zichtbare werkruimte zonder dynamische tekstevaluatie, zodat de CSP ook in Linux-CI intact blijft (#64).

## [0.19.1] - 2026-10-18

### Onderhoud

- Leg de medewerkerssleutel eenmalig vast bij aggregatie en gebruik die in peeranalyse en bronselecties van tabellen, grafieken en medewerkerspreiding. De koppeling blijft daardoor onafhankelijk van zichtbare identificatievelden. Regressietests bewaken ook dat de analyse geen globale toestand of bronregels verandert en alle nachtberekeningen de doorgegeven instellingen gebruiken (#63).
- Voeg gerichte regressietests toe voor datumparsing, CSV-opmaak en formulebeveiliging, instellingsvalidatie en reconciliatie bij uitsluiting van 30-minutenregels. Een tweede deterministisch synthetisch profiel controleert her-escalaties, zeer snelle herhaling, bursts en cliëntclusters in acht XLSX-varianten; de bestaande standaardfixture blijft ongewijzigd (#59).

## [0.19.0] - 2026-10-17

### Toegevoegd

- In het tabblad **Instellingen** kun je auditinstellingen exporteren naar en importeren vanuit een lokaal JSON-bestand. Exporteren leest de huidige formulierwaarden, valideert ze en downloadt een UTF-8 JSON-bestand met een formaatnaam, een onafhankelijke `schemaVersion: 1` en een `settings`-object. Importeren controleert de JSON-structuur, de formaatnaam, de ondersteunde versie, verwachte en onbekende sleutels, typen en bereiken, en vult bij een geldig bestand het formulier in. Een ongeldig bestand wordt volledig afgewezen met een melding; bestaande formulierwaarden, analyseresultaten en exports blijven ongemoeid. De functionaliteit werkt zonder geselecteerd Excelbestand, na bestandsselectie en na een analyse. Het bestand bevat uitsluitend configuratie uit `SETTINGS_SCHEMA` en gebruikt geen browseropslag of netwerkverkeer (#87).

## [0.18.0] - 2026-10-16

### Toegevoegd

- Tabellen en drilldowns tonen standaard maximaal 500 rijen met een knop *Meer tonen* per volgende portie. De teller `x van y` blijft het volledige gefilterde aantal tonen; zoeken, filteren, sorteren en CSV-export werken op de volledige set (#55).

### Opgelost

- Zoeken in tabellen en drilldowns is gedebounceerd (150 ms) en gebruikt voorberekende, genormaliseerde zoektekst per regel, zodat een toetsaanslag niet langer de hele tabel herbouwt. Bij 50.000 bronregels daalt de tijd per toetsaanslag van honderden milliseconden naar enkele milliseconden (#55).

## [0.17.0] - 2026-10-16

### Toegevoegd

- Overzicht toont een instelbare gemengde Top-X van auditregels, bursts en cliëntclusters, met selectiereden en bronregels. Een bewerkbaar sjabloon met toegestane placeholders maakt lokaal een controleerbare, kopieerbare samenvatting, standaard in lopende zinnen. Het HTML-rapport, de dashboard-PNG en een losse PNG bevatten dezelfde selectie; vrije sjabloontekst wordt niet meegeëxporteerd (#85).

## [0.16.0] - 2026-10-16

### Toegevoegd

- Analyse-instellingen zijn vóór de eerste analyse bereikbaar via Instellingen in het uploadvak, ook zonder bestand. De eerste analyse gebruikt de ingevulde waarden. Bestandsselectie bewaart de invoer en na de analyse blijven dezelfde instellingen bereikbaar (#84).

### Onderhoud

- Werk de GitHub Actions bij naar actions/checkout 7.0.1, actions/setup-python 7.0.0, astral-sh/setup-uv 10.2.0, actions/configure-pages 6.0.0, actions/upload-pages-artifact 5.0.0 en actions/deploy-pages 5.0.1. Deze versies draaien op Node.js 24. De test van de Pages-workflow controleert alleen nog de naam van elke actie en niet de exacte commit. De verplichte pinning op een volledige commit blijft gecontroleerd in `test_workflow_hardening.py`.

## [0.15.4] - 2026-10-15

### Opgelost

- Het HTML-rapport en het overzicht schrijven niet langer wijzigingen uit oudere versies toe aan de huidige versie. De versiegeschiedenis staat alleen nog in de changelog van de release (#52).
- De XLSX-lezer leest werkbladen met een namespaceprefix, cellen en rijen zonder r-attribuut en gedeelde tekst met fonetische hulptekst correct in. Foutcellen zoals #N/A worden als lege waarde ingelezen in plaats van als de tekst NaN. In regels die geen systeemmelding zijn, verschijnen ze onder Datakwaliteit als Foutcel in bron (#53).
- Een lege of niet-numerieke tijdsduur verschijnt in Auditlogica als (leeg of ongeldig) in plaats van null minuten, achteraan de duurverdeling. De drilldowns van Duurverdeling en Systeemmeldingen openen precies de meegetelde bronregels (#54).
- Het signaalfilter bij Aandachtspunten vergelijkt hele signaalnamen, de uitleg bij ZEER_SNELLE_HERESCALATIE volgt de definitie uit de documentatie, hetzelfde bestand kan opnieuw worden gekozen, de leeswijzer in het rapport gebruikt geen Engels leenwoord meer en de drilldown ruimt zijn ResizeObserver op (#62).

### Onderhoud

- Blokkeer privacygevoelige bestanden in de hele Git-boom en niet alleen in `escalatielogs/` en `exports/`: ook `*.xlsx` buiten `tests/fixtures/` en exports die beginnen met `escalatie_log_controle_`. Paden worden hoofdletterongevoelig vergeleken. Het setupscript zet de Git-hooks in `.githooks/` aan.
- Pin alle GitHub Actions op een vaste commit, beperk de rechten van iedere workflow en bewaar geen inloggegevens na de checkout. Dependabot stelt updates van acties voor, met een wachttijd van zeven dagen.
- Gebruik één gedeelde lijst met controles (`scripts/run-checks.sh`) in CI en in `scripts/install-dependencies.sh --check`, en zet de uv-versie vast.
- Laat de SVG-tekstcontrole transforms en een viewBox met verschoven oorsprong meenemen.
- Lees en schrijf bestanden in de release- en versiescripts als UTF-8, weiger `--revision` bij `release_tools.py prepare` en controleer ook links met een titel en referentielinks.
- Leg uit waarom de versiecontrole faalt bij een push zonder vorige commit, en verwijder de versie uit de subkoppen van deze changelog.

## [0.15.3] - 2026-10-14

### Opgelost

- Het dashboard bouwt het bronregelbewijs voor klikbare onderdelen niet meer bij iedere weergave opnieuw op. `analyze()` legt de bronregels per medewerker, team, reden, cliënt, tijdvak, signaal, thema en prioriteit één keer vast; de weergave zoekt ze alleen op. Drilldowns tonen dezelfde bronregels als voorheen, maar grote exports worden merkbaar sneller weergegeven.

## [0.15.2] - 2026-10-14

### Opgelost

- **Analyse opnieuw uitvoeren** werkt de analyse nu in één keer bij. Nieuwe instellingen, het analysetijdstip en het resultaat worden pas vastgelegd als analyse en weergave slagen. Mislukt de heranalyse, dan blijven de vorige cijfers, instellingen en het analysetijdstip actief en toont de statusregel een foutmelding.

- `analyze()` wijzigt de applicatiestatus en de ingelezen bronregels niet meer. Een mislukte heranalyse kan daardoor de signalen van het getoonde resultaat niet aantasten.

- Het HTML-rapport neemt de toegepaste instellingen over uit het analyseresultaat, net als de PNG-export. Instellingen die nog niet met een heranalyse zijn toegepast, komen niet meer in het rapport terecht.

## [0.15.1] - 2026-10-14

### Opgelost

- Koppel het bronregelsbewijs bij Datakwaliteit vast in de analyse in plaats van in de weergave. `analyzeQuality` legt per bevinding de exacte bronregels vast als niet-enumerable `__rows` vanuit dezelfde groep die de telling en toelichting bepaalt. `renderEvidenceLinks` leest deze metadata alleen uit en leidt geen bewijs meer af.

- Een Exact-dubbel-drilldown toont nu uitsluitend de regels met identieke `exactRowKey` (alle 14 bronvelden), niet meer regels die toevallig overeenkomen op medewerkernummer, starttijd, reden en doelnaam. Een bijna-duplicaat dat afwijkt in bijvoorbeeld duur of doel-ID verschijnt niet langer in de drilldown.

- Identifierconflicten houden de sleutelruimte gescheiden: een conflict op medewerkernummer brengt alleen regels met dat nummer mee, een conflict op gebruikersnaam alleen regels met die naam. De eerdere OR-voorwaarde (`employeeNumber===key||loginName===key`) is verwijderd.

- Ontbrekend/ongeldig veld, Redenvariant en Identifierconflict dragen nu ook `__rows` bewijs vanaf de analyse, op dezelfde manier als Tijd/duur al deed.

## [0.15.0] - 2026-10-12

### Toegevoegd

- Zoek en filter per tabel in het zelfstandige HTML-rapport, met compacte kolomkoppen, een regelteller en een wisknop. Schermlezers krijgen tabelcontext bij de teller en een gekoppelde lege-resultaatmelding. Afdrukken toont alle opgenomen regels en herstelt daarna de schermselectie. Zonder JavaScript blijven de tabellen leesbaar.

- Download alle visuals van Overzicht als losse PNG-bestanden in één lokaal gemaakte ZIP, met herkenbare namen, brongegevens en context per afbeelding.

## [0.14.0] - 2026-10-10

### Toegevoegd

- Publiceer de Pages-showcase vanaf main na de volledige CI op dezelfde commit, met uitsluitend de ongewijzigde webui in het publicatieartefact.
- Onderscheid in de README de online showcase met synthetisch voorbeeldbestand en een lokale, hash-gecontroleerde releasekopie voor analyses.

### Onderhoud

- Weiger verouderde Pages-commits bij de start en vlak vóór publicatie; laat deployments op elkaar wachten zonder lopende of wachtende runs te annuleren.
- Leg PyYAML expliciet vast als ontwikkelafhankelijkheid voor de workflowtests.

## [0.13.1] - 2026-10-09

### Onderhoud

- Behoud in de README uitsluitend gebruikersinformatie; releasebeheer hoort bij het beheerproces.

- Herstel het hervatten van conceptreleases: vind bestaande concepten via de releaselijst en ruim lege restanten van mislukte uploads pas na alle conflictcontroles op.

- Controleer alle opmaak-, lint-, versie- en synthetische regressietests in CI; de versiecontrole heeft een expliciete release-modus die ongepubliceerde wijzigingen blokkeert.

- Bereid handmatig een conceptrelease voor met een vaste main-commit, gecontroleerde hervatting en uitsluitend de toegestane downloadbestanden. Publicatie blijft handmatig.

- Voeg een release-downloadlink en uitleg over downloaden en uitpakken toe aan de README.

- Beperk `docs/` op `main` tot de berekeningsdocumentatie en zes gebruikte SVG-diagrammen. Ontwikkelhandleidingen, mock-ups, ontwerpbesluiten en controlebewijs horen op `dev` of lokaal.

- Controleer de volledige productiedocumentatie met een vaste toelatingslijst in pull requests naar `main`, de merge queue en pushes op `main`.

## [0.13.0] - 2026-10-09

### Toegevoegd

- Exporteer alle dashboardvisuals na analyse als één lokale PNG met vaste indeling en dubbele resolutie, inclusief volledige labels, heatmapwaarden, leeswijzers en toegepaste instellingen.
- Vermeld bronbestand, waargenomen datumbereik, analysetijdstip, applicatieversie en de triagewaarschuwing in de afbeelding. De PNG kan persoonsgegevens bevatten; bewaar en deel volgens interne afspraken.
- Meld mislukte of te grote PNG-exports zonder analyse of dashboard te veranderen en bevestig een geslaagde herkansing.
- Gebruik gedeelde analysegegevens voor webui en PNG; wijzigingen in de gerenderde pagina beïnvloeden de exportwaarden niet.

## [0.12.0] - 2026-10-08

### Toegevoegd

- Toon bij Aandachtspunten twee fictieve activatietijdlijnen: exact op de ingestelde grens en één seconde later, met de toestand van het signaal en een aangepaste kop wanneer het signaal uitstaat.
- Toon boven het uurpatroon een gearceerde 24-uursband voor het toegepaste nachtvenster, inclusief lege vensters en uitgeschakelde signalen.
- Neem dezelfde uitleg op binnen Signalen en Tijdpatronen in het HTML-rapport; berekening en uitzonderingen klappen open bij afdrukken.

## [0.11.2] - 2026-10-06

### Opgelost

- Benoem bij een afgekeurde XLSX-export de ontbrekende kolommen, het best passende werkblad en het Excel-rijnummer van de mogelijke kopregel.
- Vermeld het aantal herkende vereiste kolommen in de best passende rij.
- Koppel de release-uitleg in het HTML-rapport aan de juiste versie: uitlijning bij 0.11.1 en importdiagnostiek bij 0.11.2.
- Vermeld het aantal leesbare werkbladen en de controlegrens van tien rijen; leid het aantal vereiste kolommen af van de kolommenlijst.
- Toon de importdiagnose op afzonderlijke regels en laat lange werkbladnamen binnen het invoervak afbreken.

## [0.11.1] - 2026-09-22

### Opgelost

- Lijn toelichtingen, grafieken en tabellen binnen het HTML-rapport gelijk uit en voorkom een dubbele inspringing van de tijdmatrix.
- Geef bij brede rapporttabellen aan dat de overige kolommen horizontaal bereikbaar zijn.

## [0.11.0] - 2026-09-21

### Toegevoegd

- Filter bronregels in het detailvenster op team, deskundigheid, doeltype en auditcontext, samen met het zoekveld en een zichtbare regelteller.

### Gewijzigd

- Verduidelijk dat Bronregels CSV ook bij actieve detailfilters de volledige geopende selectie exporteert.

## [0.10.0] - 2026-09-21

### Toegevoegd

- Toon de prioriteitsroute en de meetellende thema’s bij aandachtspunten; groepeer de drie prioriteitstabellen onder één uitlegblok in het rapport.
- Toon de gekoppelde eerdere activatie en her-escalatie als tijdlijn in het bronregeldetail; geef in het rapport een expliciet fictief voorbeeld met de toegepaste toegangstermijn.
- Leg burst- en cliëntclustervensters uit, met exacte verstreken seconden, drempels en selectiereden; toon het werkelijke venster bij de bronregels.
- Voeg een neutrale ratioschaal en de concrete oorzaak van ontbrekende peer-ratio’s toe.
- Toon top-3-concentratie als balk met exacte teller/noemer, resterende registraties en uitleg bij 100% of een lege noemer.

### Gewijzigd

- Maak nulwaarden in de rapporttijdmatrix expliciet, voeg de thematabel toe en deel de cliëntselectie tussen overzicht en rapport. De cliënttabel volgt dezelfde sortering als de grafiek.
- Behoud de bestaande signalen, reconciliatie en beide CSV-schema’s; de analyseresultaten krijgen aanvullende uitlegvelden en exacte tellers.

## [0.9.0] - 2026-09-20

### Toegevoegd

- Voeg de auditflow als verdelingstabel toe aan het HTML-rapport: bronbestand = systeemmeldingen + duplicaatkopieën + auditpopulatie, met aandachtspunten als selectie binnen de auditpopulatie.
- Toon unieke regels per controlethema als balken in het rapport, met de uitleg dat één regel met meerdere thema's in elk thema meetelt.
- Voeg een tijdpatronen-sectie toe met een weekdag/uur-matrix in twee blokken van twaalf uur, inclusief het aantal auditregels zonder geldige starttijd en de somcontrole tegen de auditpopulatie.
- Plaats de topgrafieken voor medewerkers en cliënten in het rapport bij hun tabellen, met een leeswijzer over de topselectie en de sortering bij gelijke standen.

### Gewijzigd

- Bereken de weekdag/uur-telling en de thematellingen in het analyseresultaat, zodat webui en rapport dezelfde waarden gebruiken in plaats van ze afzonderlijk in de renderlaag te bepalen.
- Verwijder de losse topgrafieken uit de rapportsamenvatting; de grafieken staan voortaan binnen de bijbehorende inklapbare secties.
- Werk de gebruikersuitleg in de README en de functionele documentatie bij.

## [0.8.0] - 2026-09-19

### Toegevoegd

- Leg in de webui en binnen de inklapbare peeranalyse van het HTML-rapport uit hoe de vier ratio's worden berekend en geïnterpreteerd.
- Toon een rekenvoorbeeld en maak zichtbaar wat ratio's van 0,50, 1,00 en 2,00 betekenen.
- Voeg een installatiescript toe voor reproduceerbare Codex Cloud-omgevingen met uv, de vastgezette ontwikkelafhankelijkheden en Chromium.

### Gewijzigd

- Benoem het doorklikvenster van de peeranalyse als bronregels achter de vergelijking, zodat duidelijk is dat het geen nadere ratio-uitleg bevat.
- Presenteer de beperkingen van de peervergelijking nadrukkelijk als context en niet als risico- of werklastcorrectie.
- Laat de Playwright-regressietest naast Chrome en Edge ook een systeembrede of reeds door Playwright geïnstalleerde Chromium gebruiken.

### Opgelost

- Accepteer een gevonden browser pas nadat de executable met `--version` succesvol is uitgevoerd, zodat een Ubuntu snap-placeholder de installatie niet voortijdig stopt.

## [0.7.0] - 2026-09-19

### Toegevoegd

- Voeg aan het HTML-rapport een inhoudsopgave met regeltellingen en directe links naar elke sectie toe.
- Voeg een vaste teruglink naar de inhoudsopgave toe.

### Gewijzigd

- Groepeer de rapporttabellen in inklapbare secties; tabellen met weinig regels staan open en uitgebreide tabellen zijn dichtgeklapt.
- Splits de aandachtspunten in het rapport per controleprioriteit en orden de secties van bevindingen naar referentiemateriaal.
- Open alle rapportsecties automatisch bij afdrukken.

## [0.6.1] - 2026-09-18

### Toegevoegd

- Voeg reproduceerbare ontwikkeltooling toe met uv, mdformat, djLint, Ruff, pytest en pytest-cov.
- Voeg pyproject-regels toe voor consistente HTML-opmaak zonder de ingebedde CSS en JavaScript te herschrijven.
- Voeg een gegevensvrije Playwright-regressietest toe voor de scherm- en printopmaak van rapporttabellen.
- Voeg een reproduceerbare generator en een standaard synthetische testexport met 2.000 regels toe.
- Stel minimaal 85% branch-aware dekking verplicht voor de Python-testcode en meet Playwright-greenlets mee.
- Leg de ontwikkelafhankelijkheden vast in `uv.lock` zonder runtime-afhankelijkheden aan de webui toe te voegen.

### Opgelost

- Voorkom dat brede tabellen het geëxporteerde HTML-rapport buiten de paginabreedte trekken.
- Houd brede tabellen op het scherm binnen een eigen horizontaal schuifgebied.
- Laat rapporttabellen bij afdrukken binnen de beschikbare breedte vallen en lange inhoud veilig afbreken.

## [0.6.0] - 2026-09-18

### Toegevoegd

- Maak KPI's, grafieken, signalen en kwaliteitscontroles aanklikbaar, zodat gebruikers de onderliggende bronregels kunnen bekijken.
- Toon bij her-escalaties ook de eerdere activatie waarop het signaal is gebaseerd.
- Voeg een kwaliteitscontrole toe voor activaties die vóór de geregistreerde starttijd liggen.
- Beschrijf in de webui de gebruikte definities, aannames en beperkingen van de analyses.
- Maak zichtbaar dat peervergelijkingen niet corrigeren voor FTE, diensten, caseload of andere verschillen in werklast.

### Gewijzigd

- Vergelijk medewerkers alleen met andere medewerkers binnen een stabiele team- en functiecontext.
- Sluit de onderzochte medewerker uit van de mediaan waarmee de eigen waarde wordt vergeleken.
- Laat de peer-ratio leeg wanneer geen betrouwbare vergelijkingsgroep kan worden gevormd.
- Selecteer cliëntclusters wanneer de drempel voor medewerkers of teams wordt overschreden en toon vervolgens het sterkste gevonden tijdvenster.
- Baseer de controleprioriteit op afzonderlijke thema's en her-escalaties, met correctie voor signalen die inhoudelijk overlappen.
- Presenteer de controleprioriteit nadrukkelijk als hulpmiddel voor triage en niet als gevalideerde risicoscore.
- Maak duidelijk onderscheid tussen een escalatiepoging, een geactiveerde escalatie en daadwerkelijke dossierinzage.
- Verduidelijk dat dossierinzage alleen kan worden vastgesteld met aanvullende logging.
- Stem de teksten en toelichtingen af op gebruik door FAB, CISO en Privacy Officer.

### Opgelost

- Voorkom dat resultaten van eerdere analyses blijven meetellen wanneer hetzelfde bestand opnieuw wordt geanalyseerd.
- Bereken her-escalaties opnieuw op basis van een eerdere geldige activatie die op het nieuwe startmoment al heeft plaatsgevonden.
- Corrigeer de berekening en presentatie van exacte duplicaten in de donutgrafiek.
- Corrigeer de selectie van cliëntclusters die eerder konden worden gemist wanneer slechts één van de ingestelde drempels werd overschreden.
- Voorkom dat overlappende signalen de controleprioriteit onterecht meerdere keren verhogen.
- Herken tijdsinconsistenties waarbij een activatie vóór de start van de escalatie is geregistreerd.

## [0.5.0] - 2026-09-17

### Toegevoegd

- Voeg peervergelijkingen toe waarmee medewerkers kunnen worden vergeleken met collega's binnen hetzelfde team, dezelfde deskundigheid en dezelfde team-deskundigheidscombinatie.
- Voeg burst-detectie toe om veel handmatige escalaties van één medewerker binnen een kort tijdvenster zichtbaar te maken.
- Voeg cliëntclusters toe om cliënten te herkennen die binnen een kort tijdvenster door meerdere medewerkers of teams worden benaderd.
- Voeg een concentratieanalyse toe om onderscheid te maken tussen escalaties naar een kleine vaste groep doelen en een brede spreiding over veel doelen.
- Voeg analyses toe voor afwijkend gebruik van escalatieredenen per medewerker en team.
- Voeg aparte analyses toe voor deskundigheden en locaties.
- Voeg een overzicht `Auditlogica` toe voor controle van duurverdelingen, systeemfilters, doeltypen en bronwaarden.
- Toon expliciet de aanbevolen vervolgroute voor audits: eerst planning en rooster, daarna dossierlogging en vervolgens teamcontext of toelichting.

### Gewijzigd

- Gebruik de escalatielog nadrukkelijk als selectielaag voor nader onderzoek en niet als zelfstandig bewijs van onrechtmatige dossierinzage.
- Breid de analyse uit van losse tellingen naar verbanden tussen medewerker, cliënt, team, deskundigheid, reden en tijd.
- Houd analyses die meerdere maanden historie of aanvullende organisatiedata vereisen buiten de automatische signalering.
- Laat exacte dubbele logregels wel terugkomen als datakwaliteitsbevinding, maar tel alleen de eerste registratie mee in de inhoudelijke analyses.

## [0.4.0] - 2026-09-17

### Toegevoegd

- Maak analyse-uitkomsten doorklikbaar naar de onderliggende regels uit het oorspronkelijke Excel-bestand.
- Toon in de detailweergave het oorspronkelijke Excel-rijnummer en alle 14 bronvelden.
- Toon per bronregel de bijbehorende auditcontext en auditsignalen.
- Voeg de mogelijkheid toe om de bronregels van een geselecteerde analyse afzonderlijk als CSV te downloaden.
- Voeg bronregel-drilldown toe voor medewerkers, cliënten, teams, escalatieredenen, aandachtspunten en systeemmeldingen.

### Gewijzigd

- Maak duidelijk zichtbaar welke bronregels bijdragen aan een geaggregeerde analyse-uitkomst.
- Behoud systeemmeldingen in een aparte drilldown zonder ze mee te nemen in de inhoudelijke auditpopulatie.

## [0.3.0] - 2026-09-17

### Toegevoegd

- Voeg een visuele auditcockpit toe met kern-KPI's, auditflow en controlefocus.
- Visualiseer de verhouding tussen bronbestand, systeemmeldingen, auditpopulatie en aandachtspunten.
- Groepeer auditsignalen visueel naar toegang en activatie, volume en spreiding, tijdpatronen en datakwaliteit.
- Voeg een heatmap toe voor escalaties per weekdag en uur.
- Voeg een medewerkerdiagram toe waarin escalatievolume wordt afgezet tegen het aantal unieke cliënten.
- Voeg een overzicht toe van cliënten die via relatief veel verschillende medewerkers worden benaderd.
- Voeg visuele topoverzichten toe voor medewerkers, teams en escalatieredenen.
- Voeg controleprioriteiten `Hoog`, `Midden` en `Basis` toe voor het ordenen van aandachtspunten.
- Breid het geëxporteerde HTML-rapport uit met KPI's, controleprioriteiten en visuele overzichten.

### Gewijzigd

- Presenteer auditsignalen als hulpmiddel voor snelle triage zonder detailgegevens uit de controletabellen te verwijderen.
- Maak expliciet dat controleprioriteit alleen de werkvolgorde ondersteunt en geen oordeel over rechtmatigheid vormt.

## [0.2.0] - 2026-09-16

### Toegevoegd

- Neem de uitvoerdatum en het uitvoertijdstip automatisch op in de namen van geëxporteerde bestanden.
- Leid de analyseperiode automatisch af uit de ingelezen escalatielog.
- Neem de analyseperiode ook op in de naam van CSV- en HTML-exports.
- Toon de gebruikte analyseperiode in het geëxporteerde HTML-rapport.

### Gewijzigd

- Gebruik herleidbare bestandsnamen voor interne verspreiding van auditresultaten.
- Geef CSV- en HTML-exports een herkenbaar onderscheid in de bestandsnaam.

## [0.1.0] - 2026-09-16

### Toegevoegd

- Introduceer een zelfstandige webui voor het lokaal analyseren van escalatielogs uit `.xlsx`-bestanden.
- Verwerk het Excel-bestand volledig lokaal in de browser zonder backend, externe API of opslag in browseropslag.
- Valideer bij het inlezen of alle 14 verwachte kolommen aanwezig zijn.
- Scheid systeemmeldingen vooraf van de handmatige auditpopulatie.
- Herken systeemmeldingen aan bekende systeemredenen en de 30-minutenregistraties uit de onderzochte export.
- Voeg analyses toe per medewerker, cliënt, team, escalatiereden en tijdstip.
- Voeg datakwaliteitscontroles toe voor ontbrekende velden, identifierconflicten, schrijfvarianten en exacte dubbele regels.
- Voeg instelbare auditsignalen toe voor nachtelijke escalaties, niet-geactiveerde escalaties, hoog dagvolume, cliëntspreiding, activatievertraging en zeldzame redenen.
- Voeg `HERESCALATIE_TIJDENS_ACTIEVE_TOEGANG` toe voor een nieuwe handmatige escalatie naar dezelfde cliënt terwijl eerdere succesvolle toegang nog geldig is.
- Voeg `ZEER_SNELLE_HERESCALATIE` toe als aanvullend signaal voor her-escalaties binnen een kort tijdvenster.
- Maak de geldigheidsduur van een succesvolle escalatie instelbaar, standaard op 840 minuten of 14 uur.
- Voeg een apart overzicht toe voor uitgesloten systeemmeldingen.
- Voeg zoeken, filteren en sorteren toe aan de analyseresultaten.
- Voeg export van aandachtspunten naar CSV toe.
- Voeg export van een zelfstandig HTML-auditrapport toe.

### Gewijzigd

- Gebruik alleen handmatige escalaties voor inhoudelijke auditcontroles en aggregaties.
- Presenteer auditsignalen als selectiecriteria voor menselijke beoordeling en niet als vaststelling van onrechtmatige inzage.
