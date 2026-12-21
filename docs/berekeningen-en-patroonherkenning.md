---
title: Berekeningen, tellingen en patroonherkenning
applies_to: escalatielog-audit-webui.html
tags: [escalatielogs, audit, functioneel-beheer]
updated: 2026-12-21
---

## Berekeningen, tellingen en patroonherkenning

Dit document beschrijft de berekeningen in `escalatielog-audit-webui.html`. Je leest welke regels meetellen, hoe de webui gegevens groepeert en welke tellers en noemers bij de uitkomsten horen. Ook de verwerking van grenswaarden, tijdvensters en gelijke standen wordt uitgelegd.

De HTML-code bepaalt het daadwerkelijke gedrag van de webui. Als de documentatie en implementatie van elkaar afwijken, geldt de implementatie. De documentatie moet dan worden bijgewerkt.

Een escalatieregel registreert een poging of gebeurtenis rond uitzonderlijke toegang. Een geregistreerde activatie bewijst niet dat iemand daarna dossiergegevens heeft bekeken. Een auditsignaal wijst op een gebeurtenis die nader onderzoek vraagt, maar bewijst geen onrechtmatige toegang.

## 1. Reikwijdte

De afzonderlijke oefenvariant `escalatielog-audit-rondleiding.html` gebruikt dezelfde XLSX-lezer, normalisatie en analyse als de webui, met de ingebouwde synthetische referentiefixture uit §15. De tourlaag voegt uitsluitend begeleiding toe. Zij legt de begrippen bronregel, auditpopulatie, signaal en activatievertraging uit en verbindt de bediening aan de betekenis en beperkingen van de cijfers. Op Overzicht staan de populatie- en aandachtspuntenkaarten vóór de opvallendheden, in dezelfde volgorde als de uitleg. Tijdens de rondleiding blijft de tabbalk onder de oefenbalk zichtbaar; het actieve tabblad is gemarkeerd en schuift bij een tabwissel horizontaal in beeld. Zij reserveert ruimte voor de oefenbalk, tabbalk, uitleg en vaste tourknoppen; bronregeldialogen gebruiken de resterende ruimte.

Onderstreepte knopnamen in de uitleg wijzen na klikken of toetsenbordbediening de echte knop aan met focus en een markering, zonder de actie uit te voeren. Een aangewezen knop blijft buiten het uitlegvenster zichtbaar, ook na een vensterwijziging; verwijzingen naar tourknoppen wijzen binnen dat venster aan. Ook een uitgeschakelde knop wordt gemarkeerd en als uitgeschakeld benoemd; de focus blijft dan op de verwijzing in de uitleg. De knop wordt niet ingeschakeld. Een gesloten knop levert een beschikbaarheidsmelding op. De generator controleert de vastgelegde knopnamen en doelen. Dit verandert geen berekeningen of bronregels. Eigen bron- en instellingenbestanden importeren is daar uitgeschakeld. Instellingen aanpassen en opnieuw analyseren blijft mogelijk; opnieuw beginnen herstelt de standaardinstellingen uit §14 en Top-X=10.

De webui verwerkt per analyse één Excelbestand. Het zoekt in de eerste tien rijen naar alle vereiste kolomkoppen en kiest het eerste passende werkblad. Meerdere werkbladen worden niet samengevoegd.

Alle berekeningen gebruiken de ingelezen export en de instellingen van de laatst uitgevoerde analyse.

Zoeken, sorteren en filteren verandert alleen de tabelweergave. De auditpopulatie, berekeningen, grafieken en exports blijven gelijk. Tabelkolommen met Nederlandse datumtijden (`dd-mm-yyyy, hh:mm[:ss]`) of ondersteunde ISO-tijdstippen sorteren chronologisch over maand- en jaargrenzen heen.

Dit document beschrijft het gedrag van de huidige implementatie. Het bevestigt geen leveranciersspecificaties, wettelijke verplichtingen of volledige naleving van normen. Controleer daarom de inrichting en beschikbare logging van Nedap Ons voordat je de uitkomsten inhoudelijk beoordeelt.

De ingebouwde XLSX-lezer is bedoeld voor een escalatielog-export uit de Autorisatie-module van Nedap Ons, met één werkblad en tekst- of getalcellen. De lezer ondersteunt geen ZIP64-bestanden. Een onderdeel van het XLSX-bestand dat uitgepakt groter is dan 512 MB, wordt geweigerd met een duidelijke melding. Dat geldt ook voor een onderdeel waarvan de uitgepakte grootte afwijkt van de ZIP-inhoudsopgave.

Foutcellen zoals `#N/A` worden als lege waarde ingelezen. In regels die niet als systeemmelding zijn herkend, meldt **Datakwaliteit** ze als *Foutcel in bron*. Fonetische hulptekst in gedeelde tekenreeksen wordt genegeerd. Elementen met een namespaceprefix en cellen of rijen zonder `r`-attribuut worden wel gelezen.

De browser moet `DecompressionStream` ondersteunen. De minimale browserversies zijn Edge/Chrome 80, Firefox 113 en Safari 16.4.

## 2. Technische uitgangspunten

Bij iedere telling is van belang welke regels meetellen. De webui gebruikt hiervoor verschillende verzamelingen.

- **Inhoudelijke analyses** gebruiken `auditRows`. Dit zijn niet-systeemregels na exacte ontdubbeling.
- **Datakwaliteit** gebruikt `manualRows`. Dit zijn niet-systeemregels vóór ontdubbeling, zodat duplicaten zichtbaar blijven.
- **Auditlogica** gebruikt `allRows`. Dit zijn alle geïmporteerde niet-lege bronregels, inclusief systeemregels en duplicaten die later worden uitgesloten.
- **Ontbrekende sleutels** verwijderen een regel niet automatisch uit `auditRows`. De regel kan wel ontbreken in een telling waarvoor die sleutel nodig is.
- **Signaalfrequenties** tellen het aantal regels per signaal. Eén regel met drie signalen telt bij alle drie de signalen mee.
- **Aandachtspunten** tellen unieke auditregels met minimaal één ingeschakeld signaal. Iedere regel telt hier eenmaal, ongeacht het aantal signalen.

De tabellen voor medewerkers, cliënten, locaties, teams, deskundigheden en redenen tonen gegroepeerde resultaten. De analyse gebruikt uitsluitend de doorgegeven bronregels en instellingen, inclusief het nachtvenster en de auditregels voor peeranalyse. Zij wijzigt de globale applicatietoestand en de ingelezen bronregels niet. De aanroeper past de nieuwe analyse en instellingen toe.

Klik je op een tabelregel, dan opent de webui alle auditregels die aan de betreffende groep bijdragen. De selectie beperkt zich niet tot de waarde in één afzonderlijke kolom.

## 3. Invoervelden en hun gebruik

De webui verwacht 14 kolommen. De kolomkoppen moeten binnen de eerste tien rijen van een werkblad staan. De webui gebruikt het eerste werkblad dat aan alle eisen voldoet en voegt werkbladen niet samen.

| Kolom | Gebruik | Beperking |
| -- | -- | -- |
| `Gebruiker` | Weergavenaam en laatste terugval voor medewerkeridentificatie | Namen kunnen wijzigen of bij meerdere personen voorkomen |
| `Medewerkernummer` | Eerste keuze voor de medewerkersleutel | Niet zelf corrigeren of samenvoegen zonder verificatie |
| `Medewerkersteam` | Teamtelling en context voor peers | Is de geregistreerde teamwaarde; bewijst geen behandelrelatie |
| `Deskundigheid medewerker` | Functiegroepen en peercontext | Geen maat voor inzet, bevoegdheid of caseload |
| `Gebruikersnaam` | Tweede keuze voor medewerkeridentificatie en conflictcontrole | Eén account kan in de export aan meerdere nummers zijn gekoppeld |
| `Escalatie reden` | Systeemfilter, redenverdeling en signalen | Opgegeven tekst verklaart niet zelfstandig de noodzaak |
| `Tijdsduur (min.)` | Duurverdeling, datakwaliteit en optioneel duurfilter | Optioneel als rekenaanname voor de termijn per eerdere activatie |
| `Escalatiedoel type` | Onderscheid tussen cliënt- en locatiedoelen | Onbekende typen vragen controle |
| `Escalatiedoel naam` | Leesbare weergave en volledigheidscontrole | Wordt niet gebruikt als cliënt- of locatiesleutel |
| `Escalatiedoel identificatienummer` | Sleutel voor cliënt- of locatieanalyse | Ontbrekend ID verhindert analyse van dat specifieke doel |
| `Hoofdlocatie cliënt` | Aanvullende context bij cliënten | Geen bewijs van de locatie tijdens de escalatie of van teamtoegang |
| `Gestart op` | Kalenderdag, uur, volgorde, bursts en her-escalaties | Tijdzone en volledigheid van de export zijn niet vastgelegd in deze velden |
| `Geactiveerd op` | Activatievertraging en eerdere activatie als her-escalatiecontext | `Niet geactiveerd`, ontbrekend en ongeldig zijn verschillende toestanden |
| `Bron` | Technische controle en bronregeldetail | In het referentiebestand alleen `Synthetische generator`; maakt daarom geen onderscheid in de analyse |

### Importdiagnostiek

Als geen werkblad alle vereiste kolommen bevat, toont de webui een foutmelding. Deze vermeldt hoeveel kolommen vereist zijn en hoeveel leesbare werkbladen zijn gevonden.

De controle bekijkt uitsluitend de eerste tien Excelrijen van ieder leesbaar werkblad. Een kopregel op rij 11 of later wordt niet geaccepteerd.

Voor de diagnose kiest de webui de rij met de meeste overeenkomende kolomnamen. De melding bevat:

- De naam van het best passende werkblad.
- Het Excel-rijnummer van de mogelijke kopregel, geteld vanaf 1.
- Het aantal herkende vereiste kolommen, bijvoorbeeld 13 van 14.
- De ontbrekende kolommen, in dezelfde volgorde als de vereiste kolommenlijst.

Bij een gelijke stand kiest de webui eerst op werkbladvolgorde en daarna op rijvolgorde.

Kolomkoppen uit verschillende rijen of werkbladen worden niet gecombineerd. De diagnose toont geen overige celinhoud. De werkbladnaam verschijnt als tekst.

Als geen gecontroleerde rij een vereiste kolomnaam bevat, meldt de webui dat expliciet. Alle ontbrekende kolommen worden genoemd, zonder een best passende rij aan te wijzen.

Een bestand zonder leesbare werkbladen geeft de afzonderlijke foutmelding `Geen leesbaar werkblad gevonden.`

De vereiste kolommen en de selectie van het eerste volledig passende werkblad veranderen door deze diagnose niet.

### Foutcellen en duurwaarden

Een Excel-foutcel zoals `#N/A` wordt als lege waarde ingelezen. De webui registreert per rij welke vereiste kolommen een foutcel bevatten en meldt die onder **Datakwaliteit** als *Foutcel in bron*, met de kolomnaam als sleutel. Datakwaliteit onderzoekt `manualRows` (paragraaf 4.3). Een foutcel in een regel die het systeemfilter heeft herkend, verschijnt daarom niet als *Foutcel in bron*. Een rij die alleen uit foutcellen bestaat wordt net als een volledig lege rij overgeslagen.

Een lege of niet-numerieke `Tijdsduur (min.)` vormt in **Auditlogica** onder *Duurverdeling* samen één categorie `(leeg of ongeldig)`, die achteraan de verdeling staat. Dezelfde regels tellen onder **Datakwaliteit** mee als *Ongeldige duur*. Bij een duur van 30 of 600 minuten toont de tabel `Bekend patroon`. De ingestelde toegangstermijn voor her-escalaties (standaard 840 minuten) krijgt het label `Aangenomen toegang`. Valt die termijn samen met een bekend patroon, dan toont de tabel `Patroon en aanname`. Deze labels veranderen niet welke regels als systeemmelding tellen.

### 3.1 Sleutels en normalisatie

Voor de medewerkersleutel gebruikt de webui de eerste beschikbare waarde uit:

1. `Medewerkernummer`
2. `Gebruikersnaam`
3. `Gebruiker`

De aggregaties voor medewerkers, peeranalyse, bursts en concentratie bewaren de gekozen medewerkerssleutel als interne, niet-zichtbare metadata. Peerselecties en bronselecties voor medewerkers gebruiken deze vastgelegde sleutel; zij leiden hem niet opnieuw af uit zichtbare tabelvelden. Deze metadata wordt niet opgenomen als kolom in CSV- of HTML-exports.

Een lege waarde of de losse plaatshouder `-` geldt als ontbrekend. Een koppelteken, punt of cijfer binnen een waarde hoort bij die waarde. Gebruikersnamen als `77600-1` en `t.detester` zijn dus gewone identifiers. De webui vergelijkt sleutels letterlijk: `77600-1`, `77600-2` en medewerkernummer `77600` zijn verschillende sleutels.

Als alle drie ontbreken, blijft de regel in de auditpopulatie staan. De regel verschijnt dan niet in het medewerkersoverzicht.

Identificatie op naam is minder betrouwbaar dan identificatie op nummer. De webui meldt conflicten tussen identifiers, maar corrigeert of combineert deze niet automatisch.

Voor cliënten en locaties gebruikt de webui het doel-ID:

- Cliënten worden gegroepeerd op doel-ID bij doeltype `Cliënt`.
- Locaties worden gegroepeerd op doel-ID bij doeltype `Locatie`.
- Bij gemengde doelen bestaat de sleutel uit doeltype en doel-ID.

Een cliënt en locatie met hetzelfde nummer blijven hierdoor twee verschillende doelen.

De webui verwijdert witruimte aan het begin en einde van tekstwaarden.

Bij escalatieredenen past de webui aanvullende normalisatie toe. De tekst wordt omgezet naar kleine letters en opeenvolgende spaties worden vervangen door één spatie. Een lege waarde of de losse plaatshouder `-` krijgt een lege genormaliseerde reden en telt niet als eigen reden of redenvariant. Dit geldt voor groepering en herkenning van systeemredenen.

Synoniemen en inhoudelijk vergelijkbare redenen blijven afzonderlijke groepen. Teams en deskundigheden krijgen deze aanvullende normalisatie niet. Schrijfvarianten kunnen daardoor als aparte groepen verschijnen.

In samenvattingen toont de webui vaak de meest voorkomende naam, teamwaarde of deskundigheid. Dit is uitsluitend een keuze voor de weergave en zegt niets over de actuele organisatorische indeling.

Bij bursts en cliëntclusters leidt de webui de getoonde naam, teamwaarde en deskundigheid af via de meest voorkomende niet-lege waarde binnen de regels van het geselecteerde venster. Bij concentratie gebruikt de webui de meest voorkomende niet-lege waarden over alle auditregels van die medewerker. Controleer de bronregels wanneer de context binnen een groep wisselt.

### 3.2 Ontbrekende cliëntgegevens

Een cliëntgerichte regel zonder doel-ID blijft meetellen in de auditpopulatie.

Waar mogelijk telt deze regel ook mee in analyses per medewerker, team, reden en tijdstip.

Zonder herkenbaar cliënt-ID telt de regel niet mee bij:

- Unieke cliënten.
- Cliëntspecifieke signalen.
- Cliëntclusters.
- Her-escalaties voor dezelfde cliënt.

Ontbreekt alleen de cliëntnaam en is het ID wel aanwezig, dan kan de webui de regel groeperen. Er ontstaat wel een volledigheidssignaal.

Het referentiebestand bevat 1.611 cliëntgerichte auditregels. Daarvan hebben 1.554 een herkenbaar cliënt-ID en 57 geen herkenbaar cliënt-ID.

Van de 310 niet-geactiveerde regels zijn er 7 cliëntgericht zonder herkenbaar doel-ID.

Deze aantallen beschrijven uitsluitend het referentiebestand. Ze vormen geen algemene regel voor andere exports.

## 4. Van bronbestand naar auditpopulatie

| Verzameling | Definitie |
| -- | -- |
| `allRows` | Niet-lege gegevensrijen onder de gevonden kopregel |
| `systemRows` | Regels die voldoen aan het toegepaste systeemfilter |
| `manualRows` | Alle overige regels, nog vóór ontdubbeling |
| `duplicateRows` | Extra exemplaren van gelijke regels binnen `manualRows` |
| `auditRows` | `manualRows` na ontdubbeling; basis voor inhoudelijke analyses |
| `attention` | Auditregels met minimaal één ingeschakeld signaal |

De naam `manualRows` betekent dat het systeemfilter de betreffende regel niet heeft herkend. Een nieuwe of onbekende systeemreden kan daardoor in deze verzameling terechtkomen.

![Verdeling van bronregels over systeemregels, auditregels en aandachtspunten](assets/auditpopulatie.svg)

Het diagram gebruikt het synthetische referentiebestand. De getoonde aantallen en verhoudingen gelden alleen voor dat bestand. De verzamelingen en rekenregels gelden voor iedere analyse.

De aantallen moeten voldoen aan:

```text
bronregels = systeemregels + duplicaatkopieën + auditregels
auditregels = regels met minimaal één signaal + regels zonder ingeschakeld signaal
```

De webui slaat volledig lege rijen over. Andere instructie- of totaalrijen worden niet automatisch verwijderd.

Gebruik daarom een export waarin onder de kolomkoppen uitsluitend werkelijke logregels staan.

### 4.1 Systeemfilter

De webui sluit regels uit waarvan de genormaliseerde escalatiereden precies overeenkomt met een van deze teksten:

```text
Cliënt gekoppeld aan item in Ons Ketenverkeer
Systeemescalatie: sta 30 minuten toegang toe tot cliënt na aanmaken.
Toegang tot cliënt nadat deze is aangemaakt door Ons Ketenverkeer
```

De tijdsduur speelt bij deze herkenning geen rol.

Met `excludeDuration30` kun je daarnaast alle regels uitsluiten waarvan de numerieke duur precies 30 minuten is. Deze instelling staat standaard **uit**. Een onbekende reden met een duur van 30 minuten blijft daardoor normaal meetellen in de auditpopulatie. De webui toont deze regels als controlepunt onder **Auditlogica**.

In het referentiebestand herkent de webui 156 systeemregels:

- 44 regels met de eerste reden.
- 51 regels met de tweede reden.
- 61 regels met de derde reden.

Al deze regels hebben een duur van 30 minuten. Daarnaast bevat de auditpopulatie 337 handmatige regels met een duur van precies 30 minuten. Het aanvullende duurfilter sluit in dit bestand dus extra regels uit. Door de instelling aan en uit te zetten, kun je het verschil controleren.

Een systeemcategorie zonder geldige duur toont in de tabel een lege `Tijdsduur (min.)`. De drilldown van iedere systeemcategorie opent precies de meegetelde bronregels; de analyse legt die regels vast als `__rows` op de categorie.

Controleer de verdeling van redenen en tijdsduren opnieuw wanneer de export of de applicatie verandert.

### 4.2 Duplicaten

De webui vergelijkt de 14 ingelezen bronvelden van alle niet-uitgesloten regels. Vooraf wordt witruimte aan het begin en einde van de waarden verwijderd. Zijn alle waarden gelijk, dan behoudt de webui het eerste exemplaar. Latere exemplaren worden uitgesloten van de auditpopulatie en verwijzen naar de oorspronkelijke Excel-rij. De vergelijking gebruikt de ingelezen veldwaarden, niet de oorspronkelijke bestandsbytes.

Omdat de export geen uniek gebeurtenis-ID bevat, kan de webui twee verder identieke gebeurtenissen niet van elkaar onderscheiden. Exacte ontdubbeling is daarom een bewuste analysekeuze. Beoordeel deze opnieuw als de definitie van de export verandert.

Systeemregels worden vóór deze stap apart gezet en niet ontdubbeld. Het aantal systeemregels is daardoor gelijk aan het aantal uitgesloten bronregels. Een duplicaatgroep kan bij **Datakwaliteit** drie exemplaren bevatten, terwijl de auditflow bij **Duplicaten** twee uitgesloten kopieën toont.

### 4.3 Datakwaliteit heeft een andere basis

De onderdelen gebruiken verschillende verzamelingen:

- Inhoudelijke tellingen gebruiken `auditRows`.
- **Datakwaliteit** onderzoekt niet-uitgesloten regels vóór ontdubbeling. Daardoor blijven duplicaten zichtbaar.
- **Auditlogica** onderzoekt alle bronregels op tijdsduur, reden, doeltype en bronwaarde.

De aantallen uit deze onderdelen hebben dus niet altijd dezelfde basis. Je kunt ze niet zonder meer vergelijken of bij elkaar optellen.

### 4.4 Bewijs bij Datakwaliteit

Per Datakwaliteit-bevinding legt de analyse de bijbehorende bronregels vast als niet-enumerable `__rows` op het moment dat de bevinding ontstaat. De weergave leest deze metadata alleen uit en leidt geen bewijs meer af.

- **Exact dubbel**: alle regels met dezelfde `exactRowKey` (alle 14 ingelezen bronvelden), inclusief het eerste exemplaar en alle kopieën. Een regel die afwijkt in één veld, zoals `Tijdsduur (min.)` of `Escalatiedoel identificatienummer`, valt buiten deze groep.
- **Ontbrekend/ongeldig veld**: de regels waarvoor het betreffende veld ontbreekt of ongeldig is.
- **Identifierconflict**: de regels die bij de betreffende sleutel horen. Een conflict op medewerkernummer brengt alleen regels met dat nummer mee; een conflict op gebruikersnaam alleen regels met die naam. De sleutelruimtes blijven gescheiden.
- **Redenvariant**: de regels met dezelfde genormaliseerde reden.
- **Tijd/duur**: de regels die aan het bijbehorende predicaat voldoen.
- **Foutcel in bron**: de regels waarin de betreffende kolom een Excel-foutwaarde bevatte die als lege waarde is ingelezen.

Het aantal bronregels in de drilldown is hierdoor consistent met `Aantal` en de toelichting van de bevinding. Bij *Exact dubbel*, *Ontbrekend/ongeldig veld*, *Tijd/duur* en *Foutcel in bron* telt `Aantal` bronregels. Bij *Identifierconflict* telt het verschillende niet-lege namen, gebruikersnamen of medewerkernummers, afhankelijk van het conflict. Bij *Redenvariant* telt het verschillende niet-lege schrijfwijzen. Voor die laatste twee typen kan de drilldown dus meer bronregels bevatten dan `Aantal`, omdat meerdere regels dezelfde waarde kunnen hebben.

## 5. Kerncijfers, tellers en noemers

| Maat | Berekening | Interpretatie |
| -- | -- | -- |
| Auditpopulatie | Aantal `auditRows` | Resterende unieke logregels, inclusief niet-geactiveerde pogingen |
| Auditpopulatie als percentage | `100 × auditregels / bronregels` | Houdt rekening met systeemregels én duplicaatkopieën |
| Aandachtspunten | Unieke auditregels met minimaal één ingeschakeld signaal | Eén regel telt eenmaal, ook bij meerdere signalen |
| Aandachtspunten als percentage | `100 × aandachtspunten / auditregels` | Omvang van de controleselectie, geen percentage overtredingen |
| Medewerkers | Verschillende beschikbare medewerkersleutels in de auditpopulatie | Geen personeelsbestand en geen volledige teambezetting |
| Cliënten | Verschillende herkenbare doel-ID's bij cliëntgerichte auditregels | Pogingen zonder cliënt-ID tellen niet mee |
| Niet geactiveerd | Regels met de tekst `Niet geactiveerd` in het activatieveld | Ontbrekende of ongeldige activatietekst telt hier niet automatisch mee |
| Niet geactiveerd als percentage | `100 × expliciet niet-geactiveerde auditregels / auditregels` | Het totaal omvat cliënt- en locatieregels |
| Signaalfrequentie | Aantal auditregels waarop één specifiek signaal staat | Frequenties van verschillende signalen kunnen overlappen |
| Regels per controlethema | Unieke auditregels met minimaal één signaal binnen dat thema | Binnen een thema eenmaal tellen; tussen thema's is overlap mogelijk |

De webui berekent her-escalaties en zeer snelle her-escalaties op basis van de gevonden intervallen. De bijbehorende schakelaars bepalen alleen of deze gebeurtenissen ook als aandachtspunt meetellen. Een beschrijvend aantal kan dus zichtbaar blijven wanneer je het betreffende signaal uitschakelt.

De meeste percentages worden met één decimaal weergegeven. Peer-ratio's krijgen twee decimalen. Een peer-ratio blijft leeg wanneer er te weinig vergelijkingsmateriaal is of wanneer de groepsmediaan nul is.

Algemene percentagefuncties tonen bij een lege populatie `0%`. Dit betekent dat de berekeningsbasis leeg is, niet dat het verschijnsel aantoonbaar niet is voorgekomen.

## 6. Basisanalyses en vergelijkbaarheid

### 6.1 Medewerkers

De webui berekent per medewerkersleutel:

- Het aantal auditregels.
- Het aantal unieke herkenbare cliënten en locaties.
- De gebruikte escalatieredenen.
- Het aantal actieve dagen, escalaties per actieve dag en het hoogste dagvolume.
- Niet-geactiveerde pogingen.
- Nacht- en weekendregels.
- Berekende her-escalaties.
- Regels met signalen.
- Het eerste en laatste geldige starttijdstip.

Een actieve dag is een kalenderdag waarop minimaal één auditregel met een geldige startdatum voorkomt. Dit is niet hetzelfde als een gewerkte dag of dienst. Voor `Escalaties per actieve dag` deelt de webui het aantal auditregels met een geldige starttijd door het aantal actieve dagen. Ongedateerde regels tellen wel mee in het totale escalatievolume, maar kunnen niet aan een actieve dag worden toegerekend. Zonder actieve dagen blijft de kolom leeg. De tabellen **Medewerkers** en **Peers** tonen de waarde met een decimale komma. De berekening, numerieke sortering en CSV-notatie blijven gelijk.

Een medewerker kan in het overzicht over meerdere teams of deskundigheden zijn samengevat. Voor peervergelijkingen gelden daarom aanvullende voorwaarden.

### 6.2 Cliënten en locaties

De tabellen groeperen auditregels op doeltype en doel-ID. Per groep toont de webui het volume en de spreiding over medewerkers, teams, deskundigheden en redenen. Niet-geactiveerde pogingen met een herkenbaar doel tellen mee.

Het aantal verschillende medewerkers bij een cliënt is het aantal geregistreerde medewerkers met een escalatiepoging. Het zegt niet hoeveel medewerkers daadwerkelijk het dossier hebben ingezien.

De kolom `Hoofdlocatie` bij een cliënt biedt aanvullende context. Het tabblad **Locaties** gaat uitsluitend over escalaties met doeltype `Locatie`.

### 6.3 Teams en deskundigheden

De webui gebruikt voor iedere regel het geregistreerde team en de deskundigheid. Komt een medewerker bij meerdere teams voor, dan kan die persoon in verschillende teamgroepen meetellen. Tel unieke aantallen uit afzonderlijke groepen daarom niet op tot één organisatietotaal.

```text
escalaties per waargenomen medewerker =
  aantal auditregels van de groep met een herkenbare medewerkersleutel
    / aantal herkenbare medewerkers in die groep
```

De noemer bevat uitsluitend medewerkers die in de auditpopulatie voorkomen. Medewerkers zonder escalaties ontbreken. De export bevat bovendien geen volledige gegevens over FTE, gewerkte uren, diensten of caseload. De maat corrigeert daardoor niet voor teamomvang of werklast.

Regels zonder herkenbare medewerkersleutel tellen niet mee in de teller of noemer van dit gemiddelde. Als een groep geen herkenbare medewerkers bevat, blijft de cel leeg.

Het nachtpercentage per deskundigheid wordt berekend als:

```text
nachtpercentage =
  aantal nachtregels
    / aantal auditregels van de deskundigheid met een geldige startdatum
```

Regels met een ongeldige startdatum tellen niet mee in de noemer, omdat de webui ze niet als nacht- of dagregel kan indelen. Als geen enkele regel in de groep een geldige startdatum heeft, blijft de cel leeg. Controleer daarom eerst de datakwaliteit voordat je percentages tussen groepen vergelijkt.

### 6.4 Redenen

De webui groepeert escalatieredenen na normalisatie.

De tabel toont:

- Aantallen en schrijfvarianten.
- Betrokken medewerkers, cliënten en teams.
- Niet-geactiveerde pogingen.
- Regels met signalen.

De meest voorkomende tijdsduur is een beschrijvende waarde. De webui gebruikt deze niet om de geldigheidsduur van toegang vast te stellen.

Ontbrekende redenen, waaronder de losse plaatshouder `-`, verschijnen in **Redenen** en **Redengebruik** als `(leeg)`. Alle samenvattende tabellen sluiten lege redenen en `-` uit bij `Unieke redenen`. Bij `Meest voorkomende reden` groepeert de webui op de genormaliseerde reden en toont zij de meest voorkomende schrijfwijze binnen die groep.

### 6.5 Tijdpatronen

Datum-, uur- en weekdagtotalen en de weekdag/uur-heatmap tellen uitsluitend auditregels met een geldig starttijdstip. Auditregels zonder geldig starttijdstip blijven in de auditpopulatie en worden apart vermeld. De som van alle matrixcellen plus het aantal zulke regels is gelijk aan de auditpopulatie. De heatmap in webui, HTML-rapport en PNG toont ruwe aantallen.

**Per weekdag** toont naast het totaal hoeveel kalenderdagen van dat type voorkomen vanaf de eerste tot en met de laatste geldige startdatum in de bronpopulatie. Het daggemiddelde deelt het weekdagtotaal door dat aantal kalenderdagen; de webui en het HTML-rapport tonen het afgerond op maximaal twee decimalen. Voor een weekdag die niet voorkomt in het waargenomen bereik is het gemiddelde niet beschikbaar. Een kalenderdag zonder auditregels telt als nul mee voor het gemiddelde, maar is geen bewijs van nul activiteit. Het gemiddelde corrigeert niet voor bezetting, duur van diensten of ontbrekende brondata.

De datumgrafiek toont alleen datums met minimaal één geldige auditregel. **Tijdpatroon**, **Auditlogica** en de tijdsectie van het HTML-rapport vermelden hoeveel kalenderdagen in het bereik wel en geen auditregels hebben. Een ontbrekende dag kan bijvoorbeeld alleen systeemmeldingen bevatten, buiten de auditselectie vallen of ontbreken in de bron.

Het waargenomen datumbereik komt in webui, HTML-rapport, PNG en exportbestandsnamen uit dezelfde bronpopulatie, ook als op een grensdag alleen systeemregels staan. Het is geen bewijs van een volledige bedoelde exportperiode. Zonder geldige bronstartdatum is de kalenderdekking onbekend.

## 7. Tijdstippen en toegangstermijn

De datumparser ondersteunt numerieke Excel-datums in het 1900-datumsysteem, datumtijdtekst zoals `01-05-2026, 09:30:00` en de ondersteunde ISO-vorm zonder tijdzone. Numerieke Excel-datums worden voor de analyse afgerond op de dichtstbijzijnde hele seconde. Rond middernacht kan de afgeronde tijd daardoor op de volgende dag vallen. Onmogelijke kalenderdatums en kloktijden worden afgewezen. Een datum zonder tijd, zoals `01-05-2026`, wordt niet herkend en telt daarom als ongeldige startdatum. Bij een bestand met het 1904-datumsysteem toont de webui een foutmelding.

De webui gebruikt de kloktijden uit de export, onafhankelijk van de tijdzone van de browser. De tijdzone van de bron wordt niet vastgesteld en tijdstippen worden niet omgerekend. Tijdsverschillen rond de overgang tussen zomer- en wintertijd zijn daardoor onzeker. **Auditlogica** en het HTML-rapport melden wanneer het waargenomen bronbereik de laatste zondag van maart (zomertijd) of oktober (wintertijd) omvat, inclusief grensdatums. Controleer rond 02:00–03:00 signalen over ongeldige activatie of activatievertraging aan de hand van de bron; de signalen en tijdrekenregels worden door de waarschuwing niet aangepast. Ook gebeurtenissen die plaatsvonden vóór het begin van de export zijn niet bekend.

In het referentiebestand komen de volgende tijdsduren voor:

| Duur (minuten) | Auditregels |
| -- | -: |
| 15 | 388 |
| 30 | 337 |
| 60 | 345 |
| 120 | 349 |
| 840 | 383 |

Standaard rekent de webui voor her-escalaties met de vaste termijn van 840 minuten. Met **Gebruik de bronduur per activatie** rekent de webui vanaf de eerdere activatie met de positieve, geldige waarde uit `Tijdsduur (min.)`. Bij een ontbrekende, ongeldige of niet-positieve duur geldt alsnog de vaste termijn. Beide termijnen zijn aannames voor triage. De export bewijst niet hoelang de toegang werkelijk geldig bleef of wanneer die is ingetrokken.

Gebruik de bronduur alleen als voor de betreffende exportroute is vastgesteld dat de kolom de bedoelde toegangstermijn aangeeft. Controleer ook de ingestelde vaste termijn aan de hand van de inrichting van Nedap Ons. Een onjuiste termijn verandert welke her-escalaties worden geselecteerd. Bewaar daarom bij iedere beoordeling de toegepaste instellingen.

## 8. Her-escalaties en activatievertraging

### 8.1 Her-escalatie tijdens aangenomen actieve toegang

Voor een nieuwe regel B zoekt de webui een eerdere regel A in dezelfde auditpopulatie. Beide regels moeten dezelfde medewerkersleutel en hetzelfde herkenbare cliënt-ID hebben. Ook moeten beide starttijdstippen geldig zijn. Regel A moet een leesbare activatie bevatten die niet vóór de eigen start ligt.

![Sequentie waarin regel B aan een eerdere activatie van regel A wordt gekoppeld](assets/her-escalatie.svg)

De webui gebruikt deze tijdsvoorwaarden:

```text
start A <= start B
start A <= activatie A <= start B
0 <= start B - activatie A <= toegepaste termijn voor A
```

Alle grenswaarden tellen mee. Als twee regels dezelfde starttijd hebben, beschouwt de webui de regel met het laagste Excel-rijnummer als de eerdere regel. Hierdoor is de uitkomst bij dezelfde invoer reproduceerbaar. Het bewijst niet welke gebeurtenis binnen die seconde werkelijk als eerste plaatsvond.

Regel B hoeft zelf niet geactiveerd te zijn. Van alle passende eerdere regels gebruikt de webui de meest recente activatie die op het startmoment van B al beschikbaar was. Een eerdere poging die pas ná de start van B activeert, verdringt een al beschikbare activatie niet.

Bij het aandachtspunt zie je de geselecteerde eerdere bronregel en de toegepaste termijn: bronduur, terugvalwaarde of vaste instelling. Zonder cliënt-ID, medewerkersleutel of startdatum kan de webui geen koppeling maken. Een activatie vóór de eigen start is voor deze controle geen geldige eerdere activatie.

### 8.2 Zeer snelle her-escalatie

Voor een zeer snelle her-escalatie zoekt de webui in alle eerdere geactiveerde regels die op het startmoment van B nog binnen hun toegangstermijn vallen. Het kan dus om een andere bronregel gaan dan bij de gewone her-escalatie.

```text
her-escalatie volgens paragraaf 8.1
en 0 <= start B - start A <= veryFastRepeatMinutes
```

De standaardgrens is 5 minuten, inclusief. Binnen de geldige kandidaten toont de webui de regel met de recentste starttijd; bij gelijke starttijden kiest ze de laagste Excel-rij. Zonder geldige eerdere activatie levert een reeks niet-geactiveerde pogingen geen her-escalatiesignaal op.

### 8.3 Activatievertraging

De verdeling gebruikt alle unieke handmatige auditregels met een geldige start en activatie op of na de start. Niet-geactiveerde, ontbrekende en negatieve tijden zijn niet opgenomen. De emmers tellen respectievelijk 0 t/m 2, >2 t/m 5, >5 t/m 15 en meer dan 15 minuten. Grenzen worden op onafgeronde bronverschillen bepaald, niet op afgeronde weergavewaarden. Mediaan, P90 en P95 gebruiken lineaire interpolatie tussen de gesorteerde waarden; afgerond op twee decimalen, net als het maximum. Zonder geldige waarden toont de verdeling streepjes voor de maten en nul per emmer. De instelling voor late activatie verandert deze verdeling niet.

De webui berekent activatievertraging als:

```text
activatievertraging in minuten = (activatie - start) / 60 seconden
late activatie als activatievertraging > activationDelayThresholdMinutes
```

De standaardgrens is strikt meer dan 2 minuten. De berekening gebruikt het ongeronde tijdsverschil. De tabel toont een afgeronde waarde. Een activatie na precies 2 minuten krijgt dus geen signaal voor late activatie. Een activatie na 2 minuten en 1 seconde wel.

Een negatieve vertraging krijgt een datakwaliteitssignaal. Dat geldt ook wanneer de activatie ontbreekt of niet leesbaar is, behalve als het veld letterlijk `Niet geactiveerd` bevat. `Niet geactiveerd` is een afzonderlijke geregistreerde toestand. De tekst vertelt niet waarom de activatie uitbleef.

## 9. Auditsignalen

De webui kent signalen toe aan auditregels op basis van de toegepaste instellingen.

Drempelwaarden helpen bij het selecteren van patronen. Het zijn geen normen voor toegestaan of ongeoorloofd gedrag.

| Signaal | Standaardcriterium | Welke regels krijgen het signaal? |
| -- | -- | -- |
| `NIET_GEACTIVEERD` | Aan | Regels met expliciet `Niet geactiveerd` |
| `NACHT` | Aan; 23:00 tot 06:00 | Startuur ≥ 23 of < 6; begin inclusief, einde exclusief |
| `WEEKEND` | Uit | Bij inschakelen: zaterdag of zondag |
| `HOOG_DAGVOLUME` | ≥ 15 | Alle regels van de medewerker op die kalenderdag |
| `VEEL_UNIEKE_CLIENTEN_MEDEWERKER` | ≥ 50 herkenbare cliënten | Alle auditregels van de medewerker in de export, ook diens locatieregels |
| `VEEL_MEDEWERKERS_CLIENT` | ≥ 4 herkenbare medewerkers | Alle auditregels voor die herkenbare cliënt |
| `VEEL_TEAMS_CLIENT` | ≥ 3 niet-lege teams | Alle auditregels voor die herkenbare cliënt |
| `HERESCALATIE_TIJDENS_ACTIEVE_TOEGANG` | Aan; ≤ 840 minuten | De nieuwe regel die aan paragraaf 8.1 voldoet |
| `ZEER_SNELLE_HERESCALATIE` | Aan; ≤ 5 minuten | De nieuwe regel die aan paragraaf 8.2 voldoet |
| `LATE_ACTIVATIE` | Aan; > 2 minuten | De vertraagd geactiveerde regel |
| `ZELDZAME_REDEN` | Uit; ≤ 2 keer | Bij inschakelen: regels met een reden die maximaal zo vaak in de auditpopulatie voorkomt |
| `ONGELDIGE_STARTDATUM` | Datakwaliteit aan | Start ontbreekt of de webui kan deze niet lezen |
| `ONTBREKENDE_KERNVELDEN` | Datakwaliteit aan | Gebruiker, medewerkernummer, team of reden ontbreekt |
| `ONVOLLEDIG_CLIENTDOEL` | Datakwaliteit aan | Cliëntdoel mist cliënt-ID of cliëntnaam |
| `ONGELDIGE_ACTIVATIE` | Datakwaliteit aan | Activatie ontbreekt, is onleesbaar of ligt vóór de start; expliciet niet-geactiveerde regels uitgezonderd |
| `ONGELDIGE_DUUR` | Datakwaliteit aan | Duur ontbreekt, is niet numeriek of is negatief |

Eén groepssignaal kan aan veel regels worden toegekend: honderd regels met `HOOG_DAGVOLUME` betekenen bijvoorbeeld niet dat er honderd afzonderlijke piekdagen waren.

De drempels voor medewerkers en cliënten worden toegepast op het volledige bestand. De lengte van de exportperiode beïnvloedt daardoor welke signalen ontstaan.

Als het begin- en einduur van het nachtvenster gelijk zijn, is het venster leeg. De webui blijft nacht- en weekendtellingen berekenen wanneer je de bijbehorende signalen uitschakelt.

## 10. Controleprioriteit en overlap

De webui deelt signalen in vier controlethema's in.

| Thema | Signalen |
| -- | -- |
| Toegang en activatie | Her-escalatie, zeer snelle her-escalatie, niet geactiveerd, late activatie |
| Volume en spreiding | Hoog dagvolume, veel cliënten per medewerker, veel medewerkers of teams per cliënt, zeldzame reden |
| Tijdpatronen | Nacht en weekend |
| Datakwaliteit | Ontbrekende kernvelden of cliëntgegevens, ongeldige start, activatie of duur |

![Overlap tussen controlethema's en unieke aandachtspunten](assets/signaaloverlap.svg)

Het diagram toont drie van de vier thema's om de overlap leesbaar te houden. Ook datakwaliteit kan op dezelfde auditregel voorkomen als een of meer andere thema's. Een regel mag meetellen bij meerdere signalen en thema's, maar in **Aandachtspunten** telt iedere auditregel maar één keer.

Op Overzicht staan de auditpopulatie, aandachtspunten, medewerkers, cliënten en her-escalaties bovenaan. Daaronder opent elke prioriteit de bijbehorende bronregels. Elk aandachtspunt hoort bij precies één prioriteit. Met Enter of de spatiebalk open je de selectie en met Escape keer je terug naar de gekozen prioriteit. Het aantal niet-geactiveerde regels staat verderop bij **Activatie en vervolgcontrole**.

De webui kent alleen aan aandachtspunten een controleprioriteit toe. Hoog dagvolume, veel cliënten per medewerker en veel medewerkers of teams per cliënt blijven zichtbaar als groepscontext. Ze tellen mee in de signaaltellingen en de themakaart **Volume en spreiding**, maar niet voor de prioriteit van een losse regel. Een zeldzame reden kan wel meetellen voor dit thema.

| Prioriteit | Regel |
| -- | -- |
| Hoog | Een ingeschakeld her-escalatiesignaal (gewoon of zeer snel) is aanwezig, of er zijn signalen uit minimaal drie thema's |
| Midden | Twee thema's, zonder de bovenstaande hoge prioriteit |
| Basis | Overige aandachtspunten |

Bij een niet-geactiveerde poging telt `ONVOLLEDIG_CLIENTDOEL` niet opnieuw mee bij het bepalen van het aantal prioriteitsthema's. Het signaal blijft wel zichtbaar en telt mee in de datakwaliteitsthemakaart. Hierdoor kun je de aantallen van themakaarten en prioriteitsgroepen niet rechtstreeks bij elkaar optellen.

De prioriteit bepaalt uitsluitend de volgorde van controle. `analyze()` legt het prioriteitsbesluit en de uitleg eenmaal per aandachtspunt vast, vóór de sortering. Overzichten, bronselecties en exports hergebruiken dat besluit. Een nieuwe analyse bouwt de besluiten opnieuw op met de dan toegepaste instellingen.

De webui toont hiermee niet aan dat de thema's onafhankelijk van elkaar zijn. De prioriteitslabels geven ook geen oordeel over de ernst of waarschijnlijkheid van een overtreding.

De aandachtspuntentabel sorteert op:

1. Controleprioriteit.
2. Aantal signalen.
3. Starttijd.

In het referentiebestand overlappen verschillende signalen. `ONVOLLEDIG_CLIENTDOEL` komt voor op 57 regels zonder herkenbaar doel-ID. Daarvan hebben 7 ook `NIET_GEACTIVEERD`. Samen blijven dit 57 unieke regels, geen 114 afzonderlijke bevindingen. Ook een zeer snelle her-escalatie en een her-escalatie kunnen hetzelfde patroon beschrijven.

## 11. Verdiepende analyses

### 11.1 Peervergelijking

Een peer is een andere medewerker uit de auditpopulatie. De webui maakt maximaal drie groepen en toetst de context voor iedere groep apart:

1. Team: alle auditregels van een medewerker bevatten hetzelfde ingevulde team. Ontbrekende of wisselende deskundigheid verandert deze vergelijking niet.
2. Deskundigheid: alle auditregels bevatten dezelfde ingevulde deskundigheid. Ontbrekend of wisselend team verandert deze vergelijking niet.
3. Team én deskundigheid: beide voorwaarden gelden tegelijk.

De voorwaarden gelden zowel voor de gekozen medewerker als voor de collega's in de vergelijkingsgroep. Een ontbrekende waarde, ook de plaatsaanduiding `-`, maakt de context voor die dimensie niet stabiel. Standaard moeten per vergelijking minimaal drie **andere** medewerkers een bruikbare waarde hebben. Voor de dagvergelijkingen tellen peers zonder actieve dagen niet mee.

De webui sorteert per groep de waarden één keer. Voor de gekozen medewerker laat zij precies diens eigen waarde weg, ook bij gelijke waarden. Naast de mediaan toont de tabel het bereik Q1 tot Q3, de middelste helft van de peerwaarden. Voor elk kwartiel ligt de positie op `(n − 1) × q` in de oplopende reeks van `n` peerwaarden, met `q = 0,25` voor Q1 en `q = 0,75` voor Q3. Ligt die positie tussen twee waarden, dan wordt lineair geïnterpoleerd. Voor de mediaan geldt hetzelfde met `q = 0,50`. De webui rekent de dagratio's met ongeronde waarden en rondt de uitkomst af voor weergave.

![Beslisroute van medewerkerscontext naar een beschikbare peer-ratio](assets/peervergelijking.svg)

| Getoonde ratio | Teller | Noemer |
| -- | -- | -- |
| Volume / team | Auditregels medewerker | Mediaan auditregels van andere vergelijkbare teamleden |
| Cliënten / team | Unieke herkenbare cliënten medewerker | Mediaan unieke cliënten van andere vergelijkbare teamleden |
| Volume / deskundigheid | Auditregels medewerker | Mediaan auditregels van andere vergelijkbare medewerkers met die deskundigheid |
| Volume / team+deskundigheid | Auditregels medewerker | Mediaan auditregels van andere vergelijkbare medewerkers met die combinatie |
| Per actieve dag / team | Escalaties per actieve dag van de medewerker | Mediaan van de waarden per actieve dag bij team-peers |
| Per actieve dag / deskundigheid | Escalaties per actieve dag van de medewerker | Mediaan van de waarden per actieve dag bij deskundigheids-peers |

De ratio blijft leeg bij te weinig geldige peers, een mediaan van nul of een ontbrekende eigen waarde. Een nulmediaan kan wel samen met Q1 en Q3 worden getoond. Een ratio van 2 betekent dat de gemeten waarde binnen deze export tweemaal zo hoog is als de groepsmediaan, maar niet dat de werklast of het risico tweemaal zo hoog is. De tabel sorteert standaard aflopend op `Ratio volume / team+deskundigheid`, met terugval op `Ratio volume / team`, daarna `Ratio volume / deskundigheid`, en bij gelijke stand aflopend op `Escalaties`.

**Rekenvoorbeeld**

Medewerker A heeft 20 auditregels. Drie passende medewerkers hebben respectievelijk 4, 10 en 16 regels. De mediaan is 10. De ratio van medewerker A is dan `20 / 10 = 2,00`. Zijn er slechts twee passende medewerkers, dan blijft de ratio met de standaardinstellingen leeg.

De vergelijking bevat uitsluitend medewerkers die in de auditpopulatie voorkomen. Medewerkers zonder auditregels ontbreken.

De webui corrigeert niet voor:

- Diensten.
- FTE.
- Inzetduur.
- Caseload.
- Verschillen in autorisatie.

Voor het nachtpercentage en het aantal cliënten per deskundigheid berekent de webui geen peer-ratio.

Bij doorklikken toont de webui de bronregels van de medewerker en de mogelijke peers uit de toepasselijke team- en deskundigheidsgroepen. De combinatiegroep bestaat uit medewerkers die in beide groepen voorkomen. Daardoor bevat het bronregelvenster meer regels dan alleen de teller van één ratio.

De webui en het HTML-rapport tonen bij de peeranalysetabel:

- De gebruikte formule en zes teller-noemercombinaties.
- Een rekenvoorbeeld.
- De betekenis van de referentiewaarden `0,50`, `1,00` en `2,00`.
- De beperkingen van de vergelijking.

In het HTML-rapport staat deze uitleg binnen dezelfde inklapbare sectie als de tabel. Het doorklikvenster **Bronregels achter peeranalyse** is bedoeld om de onderliggende regels te controleren. De uitleg van de ratio's staat bij de tabel.

### 11.2 Bursts per medewerker

Bij de vensteranalyses worden aantallen per unieke sleutel bijgehouden terwijl het venster opschuift. Alleen het uiteindelijk geselecteerde venster krijgt een kopie van zijn bronregels. De venstergrens is inclusief.

Een burst is een groot aantal escalatiepogingen van één medewerker binnen een voortschrijdend tijdvenster. De analyse gebruikt alleen auditregels met een medewerkersleutel en een geldige starttijd. Alle doeltypen kunnen meetellen. Een ontbrekend doel-ID telt wel als poging, maar niet als herkenbaar uniek doel.

Het standaardvenster is 60 minuten. De standaarddrempel is 5 regels. Gebeurtenissen precies op de tijdsgrens tellen mee.

De webui selecteert per medewerker maximaal één venster volgens deze volgorde:

1. Het venster met de meeste regels.
2. Bij een gelijke stand het venster met de meeste verschillende herkenbare doelen.
3. Bij een verdere gelijke stand het kortste verstreken tijdsverschil.
4. Als ook dat gelijk is, het eerst gevonden venster.

De begin- en eindtijd zijn de tijdstippen van de eerste en laatste gebeurtenis in het geselecteerde venster. Het verschil tussen deze tijdstippen kan korter zijn dan 60 minuten. De tabel telt medewerkers met een geselecteerd burstvenster. Dit is niet hetzelfde als het aantal afzonderlijke incidenten of alle mogelijke bursts.

### 11.3 Cliëntclusters

Deze analyse gebruikt uitsluitend cliëntgerichte auditregels met een herkenbaar cliënt-ID en een geldige starttijd. De webui onderzoekt per cliënt voortschrijdende tijdvensters van standaard 120 minuten. Een venster voldoet aan de standaarddrempel wanneer het minimaal 3 herkenbare medewerkers **of** minimaal 2 ingevulde teams bevat.

De webui kiest per cliënt één venster. Bij meerdere passende vensters geldt deze rangschikking:

1. Het hoogste aantal verschillende medewerkers.
2. Het hoogste aantal verschillende teams.
3. Het hoogste aantal regels.
4. Bij een verdere gelijke stand het eerst gevonden venster.

Een venster dat alleen de teamdrempel haalt, blijft dus een geldig resultaat.

**Rekenvoorbeeld**

Bij een medewerkersdrempel van 4 voldoet een ochtendvenster met 3 medewerkers uit 1 team niet. Een middagvenster met 2 medewerkers uit 2 teams voldoet wel aan de teamdrempel van 2 en verschijnt daarom in de tabel.

Een cliëntcluster bewijst niet dat medewerkers buiten hun werkgebied hebben gehandeld. Het patroon kan bijvoorbeeld samenhangen met acute zorg, een opname, een overdracht of tijdelijke inzet. De webui toont per cliënt alleen het geselecteerde venster, niet alle mogelijke clusters in het bestand.

![Schuivend tijdvenster en de selectie van de sterkste burst of het sterkste cliëntcluster](assets/tijdvensters.svg)

Bursts en cliëntclusters gebruiken hetzelfde principe van voortschrijdende tijdvensters. De rangschikking verschilt wel. Bij bursts bepaalt na het aantal regels het aantal verschillende doelen de volgorde. Bij cliëntclusters kijkt de webui eerst naar medewerkers, daarna naar teams en vervolgens naar regels.

### 11.4 Concentratie per medewerker

De webui berekent welk deel van de herkenbare doelen of cliënten van een medewerker binnen de drie meest voorkomende registraties valt.

```text
top-3 doelaandeel =
  100 × regels naar de drie meest voorkomende herkenbare doelen
      / alle regels van de medewerker met een herkenbaar doel

top-3 cliëntaandeel =
  100 × regels naar de drie meest voorkomende herkenbare cliënten
      / alle cliëntgerichte regels van de medewerker met herkenbaar cliënt-ID
```

Bij gemengde doelen gebruikt de webui doeltype en doel-ID als sleutel. Het cliëntaandeel gebruikt alleen cliënt-ID's. Pogingen zonder herkenbaar doel blijven meetellen in het totale escalatievolume, maar niet in de teller of noemer van deze percentages. Een lege noemer levert een lege cel op.

Het `Top-1 cliëntaandeel %` deelt het hoogste aantal escalaties op één herkenbare cliënt door alle herkenbare cliëntescalaties voor die medewerker. `Max escalaties op 1 cliënt` geeft de teller en `Escalaties per unieke cliënt` deelt alle herkenbare cliëntescalaties door het aantal unieke herkenbare cliënten. Deze drie waarden blijven leeg zonder herkenbaar cliëntdoel.

Bij drie of minder herkenbare doelen is het top-3 aandeel automatisch 100%. Beoordeel het percentage daarom samen met het totale aantal regels, het aantal unieke doelen en de ontbrekende doelen. Een hoge concentratie kan passen bij een vaste cliëntgroep, terwijl een brede spreiding juist kan passen bij de functie van een medewerker. De tabel sorteert standaard oplopend op `Top-3 cliëntaandeel %` (inclusief `0%`), met lege waarden onderaan, en bij gelijke stand aflopend op `Unieke cliënten`.

### 11.5 Redengebruik

Het aandeel van een reden binnen het eigen volume is het aantal regels met die reden voor de topmedewerker gedeeld door alle auditregels voor die medewerker. De lift deelt dat aandeel door het aandeel van die reden in alle auditregels. Lift 1 betekent een gelijk aandeel; boven 1 komt de reden relatief vaker voor. De bestaande minimale redenfrequentie blijft gelden en kleine tellers kunnen nog steeds uitschieters geven. Zonder herkenbare topmedewerker blijven beide waarden leeg.

Per genormaliseerde reden toont de webui welke medewerker en welk team de meeste auditregels met die reden hebben. Standaard verschijnt een reden pas vanaf drie auditregels.

```text
topmedewerkeraandeel = 100 × regels van de topmedewerker met reden R / alle regels met reden R
topteamaandeel       = 100 × regels van het topteam met reden R / alle regels met reden R
```

Deze percentages tonen welk deel van alle registraties met een bepaalde reden afkomstig is van de betreffende medewerker of het betreffende team. Ze tonen niet welk deel van het totale werk of alle escalaties van die medewerker uit deze reden bestaat. Een hoog aandeel kan bijvoorbeeld ontstaan doordat een medewerker in het algemeen veel escalaties registreert.

Wanneer meerdere medewerkers of teams de eerste plaats delen, toont de webui degene die het eerst wordt aangetroffen. Ontbrekende medewerkersleutels en ontbrekende teams tellen niet mee in `Unieke medewerkers`, `Unieke teams` of de topselecties, maar blijven wel in het regeltotaal van de reden staan. Bij `Top medewerker` toont de webui de meest voorkomende medewerkersnaam, met de medewerkersleutel als terugval. Bij gelijke weergavenamen voor verschillende medewerkers voegt de webui de sleutel aan de naam toe. Het HTML-rapport toont dezelfde uitkomst.

## 12. Doorklikken en exports

De webui koppelt berekende uitkomsten aan de bronregels waarop ze zijn gebaseerd. De bronregels achter klikbare onderdelen van het dashboard legt `analyze()` één keer vast. De weergave zoekt ze alleen op en berekent ze niet opnieuw, zodat kaart, telling en drilldown altijd dezelfde regels tonen.

| Weergave | Welke details opent de webui? |
| -- | -- |
| Kerncijfer of auditflowstap | Bronregels die bijdragen aan de getoonde populatie; een uniek-personencijfer opent dus meerdere regels per persoon |
| Signaal of thema | Regels met dat signaal of minimaal één signaal binnen het thema |
| Balk, heatmapcel of medewerkerpunt | De bijbehorende regels voor die categorie, tijdcombinatie of alle medewerkers op dat punt |
| Medewerker-, cliënt-, team- of andere aggregatieregel | Alle bijdragende auditregels voor die tabelregel, niet automatisch alleen de aangeklikte celmaat |
| Her-escalatie-aandachtspunt | De nieuwe regel, de geselecteerde eerdere activatie en indien afwijkend de bronregel van het zeer-snel-signaal |
| Burst of cliëntcluster | Alleen de regels binnen het geselecteerde venster |
| Peerregel | Medewerker plus de gebruikte team- en deskundigheidspeers |
| Datakwaliteit of auditlogica | De bijbehorende regels volgens de populatie van die controle |

### Bronregels controleren

De detailweergave bevat Excel-rijnummers, bronvelden en auditcontext. Waar nodig toont de webui ook verwijzingen naar eerdere regels of duplicaten.

De getoonde bronwaarden zijn de waarden zoals de webui ze heeft ingelezen. Witruimte aan het begin en einde kan al zijn verwijderd. Numerieke Excel-datums blijven in de bronvelden als getal staan. In de webtabel **Aandachtspunten** sorteren `Gestart op` en `Geactiveerd op` op het geparseerde tijdstip, ook als getallen en datumtekst door elkaar staan. Ontbrekende en ongeldige tijdstippen blijven in beide sorteerrichtingen onderaan. Bewaar daarom de oorspronkelijke Excel-export wanneer je de originele celweergave wilt controleren.

### Zoeken en filteren in bronregeldetails

Ieder bronregeldetail heeft filters voor:

- Medewerkersteam.
- Deskundigheid medewerker.
- Escalatiedoel type.
- Auditcontext.

De keuzelijsten gebruiken alleen niet-lege waarden uit de volledige geopende selectie. Een filter vergelijkt de exacte kolomwaarde. Bij Auditcontext geldt dit ook voor eventuele combinaties van signalen. Meerdere filters en het vrije zoekveld werken samen. De teller toont hoeveel regels zichtbaar zijn ten opzichte van de volledige geopende selectie.

Van een grote selectie toont de webui standaard maximaal 500 regels. De knop **Meer tonen** laadt de volgende 500. De teller, het zoeken, het filteren, het sorteren en de CSV-export blijven de volledige selectie gebruiken; alleen de weergave is begrensd. Een nieuw detailvenster opent zonder actieve zoekterm of filters. Zoeken en filteren verandert alleen de weergave, niet de analyse of export.

Zoeken is gedebounceerd: de tabel wordt pas herbouwd nadat het typen circa 150 ms heeft stilgestaan. De zoektekst per regel is vooraf genormaliseerd en berekend, zodat een toetsaanslag niet elke cel opnieuw normaliseert. Interne velden die met `__` beginnen, zoals koppelingen naar bronregels, maken geen deel uit van de doorzoekbare tekst.

### Grafieken en topselecties

De scatterplot toont het totale escalatievolume tegenover het aantal herkenbare unieke cliënten, met een referentielijn op `y = x`. Een punt boven die lijn wijst op meer escalaties dan herkenbare unieke cliënten, bijvoorbeeld door herhaling, locatie-escalaties of ontbrekende cliëntnummers. Medewerkers met exact dezelfde waarden worden gegroepeerd tot één punt met teller; klikken op dat punt opent alle bijbehorende bronregels. In het medewerkersoverzicht kun je alle medewerkers afzonderlijk bekijken.

De balkgrafieken op Overzicht tonen alleen een topselectie. Ze hoeven daarom niet alle categorieën uit de analyse te bevatten.

### CSV-exports

**Medewerkers CSV** bevat één rij per medewerker uit het gefilterde medewerkersoverzicht. Zoekterm, teamfilter en deskundigheidsfilter gelden samen. De CSV volgt de huidige sorteervolgorde en kolomvolgorde van de tabel en bevat alle passende medewerkers, ook wanneer de tabel slechts de eerste 500 toont. Bij een lege selectie worden alleen de kolomkoppen geëxporteerd. De onderliggende bronregels en interne medewerkerssleutels worden niet opgenomen. De export wordt lokaal in de browser gemaakt en verandert de analyse niet.

**Aandachtspunten CSV** bevat alle aandachtspunten uit de analyse. De export wordt niet beperkt tot de regels die na filteren zichtbaar zijn. **Bronregels CSV** bevat de volledige geopende detailselectie. Zoektermen en kolomfilters in het dialoogvenster beperken deze export niet.

De webui beperkt bij CSV-export de interpretatie van tekst als formule. Wanneer een waarde begint met `=`, `+`, `@` of `-`, wordt een apostrof toegevoegd. De afzonderlijke plaatshouder `-` en gewone getallen, inclusief negatieve getallen, blijven ongewijzigd.

### HTML-rapport

Het HTML-rapport bevat de gebruikte instellingen, definities en analysetabellen. Het rapport haalt de instellingen uit het analyseresultaat. Instellingen die je na de laatste analyse wijzigt maar nog niet toepast met **Analyse opnieuw uitvoeren**, staan niet in het rapport.

Onder de samenvatting staat een inhoudsopgave met regeltellingen en verwijzingen naar de afzonderlijke secties. De tabellen zijn ondergebracht in inklapbare secties. Tabellen met weinig regels staan standaard open. Grotere tabellen zijn ingeklapt. Aandachtspunten zijn verdeeld over de verschillende controleprioriteiten. Bij afdrukken opent het rapport alle secties.

Voor sommige tabellen geldt een limiet op het aantal opgenomen regels. Wanneer een tabel is afgekort, vermeldt het rapport hoeveel regels zijn opgenomen. Het rapport bevat daardoor niet altijd alle onderliggende bronregels.

### Zoeken en filteren in het HTML-rapport

Direct boven iedere opgenomen analysetabel staan:

- Een vrij zoekveld.
- Keuzefilters voor de aanwezige kolommen Team, Deskundigheid, Doeltype, Signalen/Auditcontext en Thema.
- Een teller.
- De optie **Filters wissen**.

Zoeken is niet hoofdlettergevoelig en doorzoekt de weergegeven kolommen en eventuele prioriteitsuitleg. Keuzefilters vergelijken de volledige kolomwaarde exact. Meerdere filters en de zoekterm werken samen. De teller toont het aantal zichtbare gegevensregels. Afzonderlijke regels met prioriteitsuitleg tellen niet als extra gegevensregel mee. Iedere tabel heeft een eigen zoek- en filterselectie.

Voor schermlezers vermeldt de teller ook de tabelnaam. De melding bij een leeg zoekresultaat is gekoppeld aan het zoekveld. Zoeken en filteren verandert uitsluitend de weergave. De analyse, samenvattingen, grafieken, brongegevens en CSV-exports blijven gelijk. De zoekfunctie doorzoekt alleen regels die binnen de rapportlimiet zijn opgenomen. Als een tabel is afgekort, vermeldt het rapport dat expliciet.

### Zelfstandig gebruik en afdrukken

Het HTML-rapport werkt lokaal zonder netwerkverkeer, externe code of browseropslag. Zonder JavaScript verschijnen geen filterbedieningen, maar alle opgenomen regels blijven leesbaar.

De beveiligingsrichtlijn (CSP) van het rapport staat alleen het meegeleverde filterscript toe, herkend aan een SHA-256-hash van de scriptinhoud. Andere inline scripts en gebeurtenishandlers in het rapport worden geblokkeerd. Voor het exporteren heeft de browser Web Crypto nodig; dat is beschikbaar bij `file://`, `https` en `localhost`.

Bij afdrukken:

- Opent het rapport alle secties.
- Worden alle opgenomen gegevensregels getoond, inclusief hun prioriteitsuitleg.
- Worden de filterbedieningen verborgen.

Na het afdrukken herstelt het rapport de eerdere zoek- en filterinstellingen en de open of gesloten toestand van de secties.

### Visuele onderdelen van het HTML-rapport

Het HTML-rapport gebruikt dezelfde analyseresultaten als de webui. De visuals staan bij de tabellen waarop ze betrekking hebben.

Het rapport bevat:

- De auditflow als verdelingstabel. Hierin geldt: bronbestand = systeemmeldingen + duplicaatkopieën + auditpopulatie. Aandachtspunten vormen een selectie binnen de auditpopulatie.
- Balken met het aantal unieke regels per controlethema.
- Tijdpatronen als weekdag/uur-matrix, verdeeld over twee blokken van twaalf uur.
- Topgrafieken voor medewerkers en cliënten, direct boven de bijbehorende tabellen.
- Leeswijzers voor de topselecties en gelijke standen.

De medewerkerspreiding en verhoudingsdonuts zijn bewust niet overgenomen in het HTML-rapport.

### Lokale verwerking en privacy

De webui voert de analyse lokaal uit. Er worden geen analysegegevens via het netwerk verzonden en de ingelezen gegevens worden niet opgeslagen in de browseropslag. Wanneer je de pagina sluit of vernieuwt, verdwijnen de sessiegegevens.

Gedownloade rapporten en CSV-bestanden blijven op het apparaat staan en kunnen persoonsgegevens bevatten. Bewaar en deel de bestanden volgens de interne afspraken van je organisatie.

### 12.1. Visuele uitleg bij de uitkomst (0.10.0)

De webui en het HTML-rapport gebruiken dezelfde presentatiehelpers, toegepaste instellingen en aanvullende waarden uit `analyze()`. De renderfuncties maken geen nieuwe signalen of bevindingen.

**Controleprioriteit**

De prioriteitsberekening telt thema's, niet afzonderlijke signalen. Een gewoon of zeer snel her-escalatiesignaal geeft prioriteit Hoog. Zonder deze signalen geldt:

- Minimaal drie thema's: Hoog.
- Twee thema's: Midden.
- Overige aandachtspunten: Basis.

Ook in het rapport tellen de vier groepssignalen uit §10 niet mee voor de prioriteit. Bij een niet-geactiveerde poging telt ook `ONVOLLEDIG_CLIENTDOEL` niet mee. Andere datakwaliteitssignalen kunnen wel meetellen. Een aandachtspunt zonder meetellend thema krijgt prioriteit Basis.

De kolom *Waarom deze prioriteit* en het bronregeldetail tonen hoe de prioriteit is bepaald. In het HTML-rapport staat deze uitleg op een volledige regel direct onder de bijbehorende Excel-rij. Zo is geen extra smalle tekstkolom nodig. Boven de drie afzonderlijk inklapbare, geneste prioriteitsgroepen staat één uitlegroute.

**Her-escalatie**

Het detail toont de geselecteerde eerdere activatie, de gebruikte toegangstermijn en de herkomst van die termijn. De schematische tijdlijn is niet op schaal. Bij een zeer snelle her-escalatie staat ook de bijbehorende Excel-rij en het exacte verschil tussen de starttijden. Als beide signalen op verschillende eerdere activaties steunen, zie je beide regels bij het aandachtspunt.

Het HTML-rapport bevat een fictief voorbeeld met datum 01-01-2000, precies op de toegepaste eindgrens. Als het her-escalatiesignaal uitgeschakeld is, vermeldt het voorbeeld dat. De tijdlijnen bewijzen geen daadwerkelijke toegang of dossierinzage.

**Bursts en cliëntclusters**

Boven de tabel staat een algemeen schema van de gebruikte tijdvensters. Dit is geen willekeurig gekozen individueel venster. Het detail toont de werkelijke begin- en eindtijd van de geselecteerde bronregels.

De resultaten bevatten:

- De exacte verstreken tijd in `Verstreken (sec.)`.
- De maximale vensterduur in `Venster (min.)`.
- De toegepaste minimumdrempels.

Bij cliëntclusters toont de webui ook of de medewerkerdrempel, teamdrempel of beide zijn gehaald. Eén van deze drempels is voldoende. De webui blijft per medewerker of cliënt één sterkste venster selecteren.

**Peers**

De schaal loopt van 0 tot 2 en bevat de neutrale referentiepunten 0,50, 1,00 en 2,00. Het voorbeeld 13 / 6 = 2,17 is uitsluitend een rekenvoorbeeld, geen gemeten waarde of risicoscore.

Als een ratio ontbreekt, vermeldt de webui de reden. Dat kan zijn:

- Ontbrekende of wisselende team- of deskundigheidscontext.
- Te weinig peers, met vermelding van het gevonden aantal en het vereiste minimum.
- Een groepsmediaan van nul.

De numerieke ratio's blijven de basis voor de sortering.

**Concentratie**

`Top-3 doelregistraties` en `Top-3 cliëntregistraties` bevatten de intern berekende gehele tellers.

De balken gebruiken deze tellers met de bijbehorende noemers:

- `Escalaties met herkenbaar doel`
- `Cliëntescalaties herkenbaar`

De teller wordt niet terugberekend uit een afgerond percentage. Het overige deel van de balk is de noemer minus de teller. Bij maximaal drie herkenbare doelen bedraagt het top-3 aandeel automatisch 100%. Een lege noemer levert geen berekenbaar percentage op. Een locatiedoel telt mee bij doelen, maar niet bij cliënten.

**Gedeeld gedrag van webui en rapport**

Deze uitleg geldt voor de webui-tabellen en het HTML-rapport. De aandachtspunten-CSV en bronregels-CSV behouden hun bestaande kolommen en formulebeveiliging. Uitleg, visual en tabel staan binnen dezelfde rapportsectie.

Het `beforeprint`-event opent ook de geneste prioriteitsgroepen en peerdefinities. De thematabel telt iedere auditregel maximaal eenmaal per thema. De tijdmatrix toont ook nulwaarden als tekst. De cliëntgrafiek en de bijbehorende rapporttabel gebruiken dezelfde sortering: eerst op het aantal unieke medewerkers en daarna op escalatievolume. Bestaande rapportlimieten blijven van toepassing en worden expliciet vermeld.

### Toetsenbordbediening en terugkoppeling

Hoofdtabbladen en de subtabs van Verdieping gebruiken gekoppelde `tablist`-, `tab`- en `tabpanel`-rollen. Per tabbalk heeft alleen de geselecteerde tab een gewone tabstop. Links/rechts wisselt de tab met terugloop aan de uiteinden; Home en End kiezen de eerste en laatste tab. De focus volgt de keuze. Bestaande doorklikacties gebruiken dezelfde selectie. **Instellingen** is geen tab: de knop in het uploadvak opent het instellingenpaneel en verbergt de analysepanelen zonder een tab te selecteren. Iedere tabkeuze keert terug naar de analyse.

De kolomkoppen van `tableWidget` bevatten native sorteerknoppen. Enter of spatie sorteert de volledige gefilterde set; de huidige richting staat in `aria-sort` en een zichtbare pijl. Sorteren, zoeken en filteren blijven uitsluitend weergavefuncties en veranderen geen analyse-uitkomsten. Het zoekveld noemt de betreffende tabel.

Gedeelde actiemeldingen worden eenmaal aangekondigd via de statusregel in het uploadvak (`role="status"`, `aria-live="polite"`). Zichtbare kopieën bij de exportacties en instellingen hebben geen eigen live region en zijn voor schermlezers verborgen. Succesmeldingen blijven ook in tekst herkenbaar en gebruiken de bestaande succesopmaak. Na een geslaagde analyse blijft de bestandsbalk compact, maar foutmeldingen in de statusregel verschijnen leesbaar in plaats van verborgen.

Bij ongeldige numerieke instellingen noemt de melding het zichtbare label en het toegestane bereik. Het instellingenpaneel opent, het eerste ongeldige veld krijgt focus en `aria-invalid="true"`. Het veld verwijst naar de bereiktoelichting. Zodra die invoer geldig is, verdwijnt de markering; er wordt nog geen analyse of instelling toegepast. Een geldige instellingenimport verwijdert eveneens eerdere foutmarkeringen. Deze bediening verandert geen drempels of analysecriteria.

## 13. Datakwaliteit en interpretatie

De webui controleert op:

- Ontbrekende kernvelden.
- Onvolledige cliëntdoelen.
- Ongeldige start- en activatietijden.
- Ongeldige tijdsduur.
- Conflicten tussen identifiers.
- Verschillende schrijfwijzen van redenen.
- Duplicaten.

Een conflict tussen gegevens is niet automatisch een fout. Onderzoek eerst de oorzaak voordat je er conclusies over een medewerker aan verbindt.

Niet iedere kwaliteitsbevinding leidt tot een auditsignaal. Conflicten tussen identifiers en redenvarianten verschijnen bijvoorbeeld in afzonderlijke controletabellen. Het aantal kwaliteitsbevindingen is bovendien niet gelijk aan het aantal unieke probleemregels, omdat één regel meerdere kwaliteitsbevindingen kan hebben.

Per bevinding legt de analyse de bijbehorende bronregels vast vanuit dezelfde groep die de telling bepaalt (zie §4.4). De drilldown toont uitsluitend deze regels. Voor *Exact dubbel* zijn dat alle regels met identieke `exactRowKey`; een bijna-duplicaat dat afwijkt in een veld valt erbuiten. Voor *Identifierconflict* blijven de sleutelruimtes gescheiden: een conflict op medewerkernummer brengt alleen regels met dat nummer mee.

**Voorbeeld uit het referentiebestand**

In het referentiebestand liggen 66 activaties vóór de starttijd. De webui markeert deze regels met `ONGELDIGE_ACTIVATIE`. Bij 44 van deze regels was al een ander signaal aanwezig. De controle voegt daardoor 22 nieuwe unieke aandachtspunten toe.

Onderzoek eerst mogelijke oorzaken, zoals de klokregistratie of de volgorde van gebeurtenissen in de export, voordat je inhoudelijke conclusies trekt.

### Wat de export niet kan aantonen

Met alleen deze export kan de webui niet vaststellen:

- Welke dossiergegevens daadwerkelijk zijn geraadpleegd, gewijzigd of gedeeld.
- Of er een behandel- of werkrelatie bestond.
- Of de medewerker stond ingepland of tijdelijk elders werkte.
- Of de opgegeven escalatiereden voldoende was voor de situatie.
- Of de toegang daadwerkelijk nog actief was of tussentijds werd ingetrokken.
- Of een patroon afwijkend blijft na correctie voor inzet, caseload en autorisatie.
- Of de export volledig is en alle eerdere relevante gebeurtenissen bevat.

### Uitkomsten nader onderzoeken

Je kunt een beoordeling beginnen met het controleren van de planning, het rooster en de feitelijke inzetcontext. Bekijk vervolgens de relevante dossierlogging en vraag zo nodig om aanvullende uitleg. Dit is een mogelijke werkwijze, geen verplichte volgorde. Kies de onderzoeksstappen die passen bij de situatie.

Het feit dat een medewerker wel of niet stond ingepland, bewijst op zichzelf geen rechtmatige of onrechtmatige toegang. Controleer ook welke autorisatievormen de eigen Nedap Ons-omgeving daadwerkelijk gebruikt.

## 14. Standaardinstellingen

De onderstaande namen komen overeen met de instellingen in de webui-code.

Het HTML-rapport bevat de waarden die daadwerkelijk bij de analyse zijn toegepast.

| Instelling | Standaard |
| -- | -: |
| `activeAccessMinutes` | 840 |
| `useSourceAccessDuration` | Uit |
| `veryFastRepeatMinutes` | 5 |
| `nightStartHour` | 23 |
| `nightEndHour` | 6 |
| `employeeDailyVolumeThreshold` | 15 |
| `employeeUniqueClientsThreshold` | 50 |
| `clientUniqueEmployeesThreshold` | 4 |
| `clientUniqueTeamsThreshold` | 3 |
| `activationDelayThresholdMinutes` | 2 |
| `rareReasonMaxCount` | 2 |
| `peerGroupMinSize` | 3 |
| `burstWindowMinutes` | 60 |
| `burstThreshold` | 5 |
| `clientClusterWindowMinutes` | 120 |
| `clientClusterEmployeeThreshold` | 3 |
| `clientClusterTeamThreshold` | 2 |
| `reasonConcentrationMinCount` | 3 |

| Schakelaar | Standaard |
| -- | -- |
| `excludeDuration30` | Uit |
| `signalNight` | Aan |
| `signalWeekend` | Uit |
| `signalNotActivated` | Aan |
| `signalRareReason` | Uit |
| `signalActivationDelay` | Aan |
| `signalReEscalationActiveAccess` | Aan |
| `signalVeryFastRepeat` | Aan |
| `signalDataQuality` | Aan |
| `signalEmployeeDailyVolume` | Aan |
| `signalEmployeeUniqueClients` | Aan |
| `signalClientUniqueEmployees` | Aan |
| `signalClientUniqueTeams` | Aan |

De webui accepteert alleen gehele getallen. Uren moeten tussen 0 en 23 liggen. De drempel voor activatievertraging mag 0 zijn. Alle overige numerieke instellingen moeten minimaal 1 zijn. Ongeldige invoer wordt genegeerd.

Via **Instellingen** in het uploadvak zijn alle drempels en signalen al vóór de eerste analyse bereikbaar, ook zonder bestand. Het kiezen van een bestand bewaart de ingevulde waarden. **Analyse uitvoeren** valideert en gebruikt deze waarden voor de eerste analyse; ongeldige invoer start geen analyse. Na de analyse zijn dezelfde instellingen via dezelfde knop bereikbaar.

Na een succesvolle analyse pas je wijzigingen toe met **Analyse opnieuw uitvoeren**. Nieuwe instellingen worden pas vastgelegd wanneer de heranalyse volledig slaagt. Mislukt de analyse of de weergave, dan blijven het getoonde resultaat, de toegepaste instellingen en het analysetijdstip ongewijzigd. De statusregel toont dan een foutmelding.

Bekende systeemredenen blijven altijd uitgesloten, ongeacht de instelling van de 30-minutenschakelaar.

### Instellingen bewaren en inladen

In het instellingenpaneel kun je auditinstellingen exporteren naar en importeren vanuit een lokaal JSON-bestand. Beide acties werken ook vóór de eerste analyse.

**Exporteren** leest de huidige formulierwaarden, valideert ze met dezelfde regels als `readSettings()`, en downloadt een UTF-8 JSON-bestand met de naam `escalatielog-audit-instellingen.json`. Het bestand bevat:

- `format`: de vaste formaatnaam `escalatielog-audit-instellingen`.
- `schemaVersion`: een onafhankelijke versie voor het bestandsformaat (huidig: `1`), los van `APP_VERSION`.
- `settings`: alle drempels en signaalschakelaars uit `SETTINGS_SCHEMA`.

Bij ongeldige formulierwaarden verschijnt een foutmelding en wordt geen bestand aangemaakt.

**Importeren** leest een `.json`-bestand uitsluitend in de browser en controleert achtereenvolgens:

1. Geldige JSON met een object op het hoogste niveau.
2. De verwachte `format`-naam.
3. Een ondersteunde `schemaVersion`.
4. Aanwezigheid van alle verwachte sleutels. Alleen `useSourceAccessDuration` mag ontbreken in oudere bestanden; de optie staat dan uit.
5. Afwezigheid van onbekende sleutels.
6. Juiste typen: booleaanse waarden voor schakelaars, gehele getallen voor drempels.
7. Waarden binnen het toegestane bereik: uren 0 tot 23, activatievertraging vanaf 0, overige drempels vanaf 1.

Een ongeldig, onvolledig of niet-ondersteund bestand wordt volledig afgewezen met een melding. Bestaande formulierwaarden en analyseresultaten blijven ongemoeid. Bij een geldige import vult het formulier zich met de ingelezen waarden. De ingelezen waarden zijn pas toegepast na **Analyse uitvoeren** of **Analyse opnieuw uitvoeren**. Tot die tijd blijven exports de toegepaste instellingen van de laatste analyse tonen.

Het instellingenbestand bevat uitsluitend configuratie uit `SETTINGS_SCHEMA`. Geen Excelgegevens, bestandsnamen, analyse-uitkomsten, bronregels of persoonsgegevens. De functionaliteit gebruikt geen `localStorage`, `sessionStorage`, netwerkverzoeken, externe bibliotheken of servercomponenten.

## 15. Controle-uitkomsten voor het referentiebestand

Voor de controle is het synthetische bestand `tests/fixtures/synthetic-escalatielog.xlsx` gebruikt. Het bevat 2.000 bronregels en is gegenereerd met seed `20260918`. Het generatorscript staat in `tests/generate_synthetic_escalatielog.py`. Het bestand maakt deel uit van de repository en bevat geen persoonsgegevens, zodat de uitkomsten door andere gebruikers te reproduceren zijn. De geregistreerde datums lopen van 1 tot en met 31 mei 2026.

Onderstaande resultaten zijn gecontroleerd met de standaardinstellingen. Ze gelden uitsluitend voor dit referentiebestand en zeggen niets over echte exports.

| Controle | Uitkomst |
| -- | -: |
| Bronregels | 2.000 |
| Uitgesloten systeemregels | 156 |
| Uitgesloten duplicaatkopieën | 42 |
| Auditregels | 1.802 |
| Auditregels / bronregels | 90,1% |
| Herkenbare medewerkers | 250 |
| Herkenbare cliënten | 558 |
| Herkenbare locatiedoelen | 40 |
| Cliëntgerichte auditregels | 1.611 |
| Daarvan met herkenbaar cliënt-ID | 1.554 |
| Daarvan zonder herkenbaar cliënt-ID | 57 |
| Locatiegerichte auditregels | 191 |
| Niet-geactiveerde auditregels | 310 |
| Nachtregels | 544 |
| Late activaties | 1.391 |
| Her-escalaties binnen aangenomen actieve toegang | 0 |
| Daarvan zeer snel | 0 |
| Ongeldige activaties | 66 |
| Unieke aandachtspunten | 1.790 |
| Aandachtspunten / auditregels | 99,3% |
| Medewerkers met een geselecteerd burstvenster | 0 |
| Cliënten met een geselecteerd clustervenster | 5 |

De regressietest in `tests/test_report_layout.py` controleert automatisch vier kerncijfers bij iedere wijziging:

- Auditpopulatie: 1.802.
- Aandachtspunten: 1.790.
- Medewerkers: 250.
- Cliënten: 558.

### Representativiteit

Het synthetische bestand bevat bewust veel signalen. Bijna iedere auditregel heeft minimaal één signaal. Her-escalaties ontbreken volledig. Dit maakt het bestand geschikt voor technische controles, maar de verhoudingen zijn niet representatief voor echte maandexports.

### Tweede referentieprofiel: her-escalaties en vensters

Het profiel `signals` van dezelfde generator bevat negen vaste bronregels. Het vult de standaardfixture aan; de bovenstaande §15-cijfers blijven ongewijzigd. Genereer het lokaal met:

```bash
uv run python tests/generate_synthetic_escalatielog.py --output /tmp/signalen.xlsx --rows 9 --profile signals
```

Op maandag 4 mei 2026 doet medewerker 1 om 09:00, 09:04 en 09:10 een direct geactiveerde poging op cliënt 1, en om 09:20 en 09:30 op respectievelijk cliënt 2 en 3. Medewerkers 2 en 3 doen om 09:35 en 09:40 een poging op cliënt 1. Iedere medewerker heeft een eigen team. Alle handmatige pogingen duren 15 minuten. Daarna volgen één bekende systeemregel en één exacte kopie van de eerste handmatige regel.

De verwachte uitkomsten bij de standaardinstellingen zijn vooraf uit deze tijdstippen en bronregels afgeleid:

| Controle | Uitkomst |
| -- | -: |
| Bronregels / systeemregels / duplicaten / auditregels | 9 / 1 / 1 / 7 |
| Medewerkers / cliënten | 3 / 3 |
| Her-escalaties tijdens actieve toegang | 2 |
| Daarvan zeer snel | 1 |
| Regels met `VEEL_TEAMS_CLIENT` | 5 |
| Overige afzonderlijke signalen | 0 |
| Unieke aandachtspunten | 5 |
| Bursts / cliëntclusters | 1 / 1 |

De her-escalaties op Excel-rijen 3 en 4 steunen op respectievelijk rijen 2 en 3: de tussenpozen zijn vier en zes minuten. Alleen de eerste haalt de grens van vijf minuten voor zeer snelle herhaling. Het burstvenster bevat rijen 2–6; het cliëntcluster bevat rijen 2, 3, 4, 7 en 8 met drie medewerkers en drie teams. Systeemrij 9 en duplicaatkopie 10 vallen buiten deze vensters.

`tests/test_core_logic.py` controleert deze aantallen, alle afzonderlijke signaaltellingen inclusief nullen en de gekoppelde bronrijen. Dezelfde referentie wordt ingelezen in acht combinaties van tekst- en ZIP-opslag. De generatoropties `--shared-strings`, `--numeric-dates` en `--stored` kiezen respectievelijk gedeelde teksten, numerieke Excel-datums plus numerieke duurcellen, en ZIP-opslag zonder compressie. Zonder opties blijven de bestaande generatoruitvoer en standaardfixture byte voor byte gelijk. Het vaste signaalprofiel vereist `--rows 9` en gebruikt geen willekeurige waarden.

### Aanvullende controles

Tijdens de ontwikkeling is ook de gecontroleerde mei-export `Escalatielogs 01-05-2026 tot 31-05-2026.xlsx` gebruikt. Dit bestand staat lokaal in `escalatielogs/` en is uitgesloten van Git-versiebeheer vanwege de persoonsgegevens. Andere gebruikers kunnen deze controle daarom niet reproduceren. De uitkomsten van dit bestand gelden niet meer als documentatiewaarde.

De kerncijfers zijn onafhankelijk herteld. Daarnaast zijn gerichte randgevallen en browsercontroles uitgevoerd.

De onderzochte randgevallen waren:

- Opnieuw analyseren met een kortere toegangstermijn.
- Een toekomstige activatie terwijl eerdere toegang al beschikbaar was.
- Een cliëntcluster dat alleen de teamdrempel haalt.
- Onmogelijke datums.
- Negatieve activatievertraging.
- Duplicaten.

Ook de doorklikdetails, instellingen, rapport- en CSV-exports en de weergave op desktop en mobiel zijn gecontroleerd. Deze controles bewijzen niet dat alle mogelijke exportvarianten of autorisatie-inrichtingen zijn afgedekt.

## 16. Niet-geïmplementeerde analyses

De webui bepaalt geen historische norm en trekt geen juridische conclusies. Voor de volgende analyses zijn aanvullende gegevens en duidelijke definities nodig.

| Vervolganalyse | Benodigde aanvulling |
| -- | -- |
| Nieuwe of ongebruikelijke medewerker-cliëntrelaties | Voldoende historie en een betrouwbare definitie van nieuw of ongebruikelijk |
| Vergelijking met vorige perioden | Vergelijkbare exports en een expliciete vergelijkingsbasis |
| Werkelijk kruisende teamgrenzen | Historische teamtoewijzing, inzet-, rooster- of behandelrelaties |
| Werklastgecorrigeerde vergelijking | Volledige bezetting, FTE, gewerkte uren, diensten en eventueel caseload |
| Bewezen dossierinzage na escalatie | Passende dossierlogging en een betrouwbare koppeling op persoon, cliënt en tijd |

Voor een betrouwbare trendvergelijking moeten exportduur, gegevensdekking, definities, instellingen en groepsindeling vergelijkbaar zijn. Ruwe maandtotalen zijn zonder deze voorwaarden onvoldoende om een gedragsverandering vast te stellen.

## 17. Visuele uitleg van activatievertraging en nachtvenster

Sinds versie 0.12.0 toont de webui bij Aandachtspunten twee fictieve tijdlijnen voor activatievertraging.

De voorbeelden staan onder de uitleg van de controleprioriteit en tonen:

- Een activatie precies op de ingestelde grens.
- Een activatie één seconde na de grens.

De vergelijking gebruikt ongeronde waarden en blijft strikt `>`. De tabel rondt de tijd in minuten af op twee decimalen. Wanneer de ingestelde grens nul is, vallen starttijd en grens samen. De onderbroken tijdas is schematisch en niet op schaal.

Een ontbrekende of onleesbare activatie en een activatie vóór de starttijd vallen onder datakwaliteit. `Niet geactiveerd` is een afzonderlijke toestand. Wanneer het signaal is uitgeschakeld, leveren beide voorbeelden geen signaal op. De kop vermeldt dan dat het signaal uitstaat.

### Nachtvenster

Boven de uurweergave bij Tijdpatroon staat een gearceerde band op de tijdas van 00:00 tot 24:00. De band gebruikt dezelfde `isNight()`-selectie als de analyse:

- Het startuur bepaalt of een regel binnen het nachtvenster valt.
- Het beginuur telt mee.
- Het einduur telt niet mee.
- Gelijke begin- en einduren geven een leeg nachtvenster.

Nachtvolumes blijven zichtbaar wanneer `signalNight` is uitgeschakeld. Auditregels zonder geldige starttijd ontbreken in de uurweergave. Ze worden niet als dagregels behandeld.

### Gedeelde berekening en weergave

`analyze()` bewaart beide uitlegmodellen en de toegepaste instellingen in het analyseresultaat. De webui en het HTML-rapport gebruiken dezelfde modellen en renderers. Het wijzigen van invoervelden zonder opnieuw te analyseren verandert de uitleg niet.

De visuals berekenen geen nieuwe bevindingen. Ze veranderen ook geen signalen, prioriteiten, reconciliatie of CSV-kolommen. De voorbeelden ondersteunen de beoordeling van signalen. Ze bewijzen geen onrechtmatige toegang of dossierinzage.

In het HTML-rapport staan de tijdlijnen bij Signalen en de nachtband bij Tijdpatronen, telkens naast de relevante tabel. De uitleg bestaat uit statische HTML en blijft zonder JavaScript leesbaar. Het `beforeprint`-event opent de berekening en uitzonderingen voor het afdrukken. Exacte waarden, vormen, arcering en tekst maken de uitleg ook zonder kleur controleerbaar.

## 18. Dashboard als PNG

Sinds versie 0.13.0 kan de webui met **Dashboard als PNG** alle visuals van Overzicht als één afbeelding exporteren. De knop wordt beschikbaar na een succesvolle analyse en wordt weer uitgeschakeld wanneer je een nieuw bestand selecteert.

De export gebruikt de laatste uitgevoerde analyse, inclusief de toegepaste instellingen en het analysetijdstip. Wijzigingen in instellingen die nog niet met een nieuwe analyse zijn toegepast, worden niet meegenomen.

### Inhoud van de dashboardexport

De drie controlecategorieën op Overzicht heten **Activatie en herhaling**, **Volume en spreiding** en **Datakwaliteit**. Ze tellen respectievelijk auditregels met minimaal één signaal in `access`, `scope` of `data`. Dezelfde auditregel kan in meerdere categorieën meetellen; de aantallen zijn daarom niet optelbaar. De bronregeldetails en PNG-exports gebruiken dezelfde categoriegegevens.

De PNG bevat:

- De drie controleperspectieven.
- Zes KPI-kaarten.
- De auditflow.
- Controleprioriteit.
- Beide verhoudingsdonuts.
- Controlethema's.
- De volledige weekdag/uur-heatmap.
- Medewerkerspreiding.
- Vier topgrafieken.
- Alle aanwezige signaalkaarten.
- De beoordelingsroute en relevante leeswijzers.

Navigatie, uploadvelden, actieknoppen, hoverinformatie en bronregeldialogen worden niet opgenomen. Punten in de medewerkerspreiding behouden hun oorspronkelijke betekenis en kunnen elkaar overlappen. Voor controle van individuele bronregels blijft de webui nodig. De bestaande topselecties worden behouden. De PNG voegt geen categorieën toe die niet in het dashboard worden getoond.

### Afmetingen en weergave

De afbeelding heeft een vaste indeling van 1.200 logische pixels breed. De webui slaat de PNG op met dubbele resolutie, waardoor het bestand 2.400 pixels breed is. De hoogte wordt bepaald door de inhoud.

De export is onafhankelijk van:

- De schermbreedte.
- De scrollpositie.
- Het actieve tabblad.
- Geopende bronregeldetails.

Lange labels worden over meerdere regels verdeeld in plaats van afgeknipt. De heatmap bevat alle aantallen, inclusief nulwaarden.

### Technische verwerking

De webui tekent de afbeelding met de ingebouwde Canvas-API. Er worden geen externe bibliotheken, netwerkverkeer of browseropslag gebruikt. De CSP blijft ongewijzigd.

Tijdens `analyze()` legt de webui de gedeelde dashboardgegevens vast. Zowel de webui als de PNG-export gebruiken dit analyseresultaat. De export leest geen waarden uit de gerenderde webpagina. Er worden geen nieuwe analysebevindingen berekend en de dashboardweergave verandert niet.

### Bestandsnaam en metadata

De bestandsnaam volgt dit patroon:

`<exportBaseName>_dashboard.png`

De afbeelding vermeldt:

- Het bronbestand.
- Het waargenomen datumbereik.
- Het analysetijdstip.
- De applicatieversie.
- De toegepaste instellingen.
- De waarschuwing dat signalen geen bewijs vormen van dossierinzage of onrechtmatige toegang.

Het datumbereik gebruikt de geldige starttijden van alle bronregels, net als de overige exportbestandsnamen. Dit bereik bewijst niet dat de volledige exportperiode aanwezig is.

De PNG kan persoonsgegevens bevatten. Bewaar en deel de afbeelding volgens de interne afspraken van je organisatie.

### Grenzen en foutafhandeling

De webui weigert een export wanneer de afbeelding groter zou worden dan 48 miljoen pixels of hoger dan 16.384 pixels. Ook een mislukte Canvas- of PNG-encodering levert een foutmelding op. Na de export worden tijdelijke tekenbuffers vrijgegeven.

Als de analyse verandert terwijl de PNG wordt gecodeerd, houdt de webui de verouderde download tegen. De melding vraagt dan om de export opnieuw uit te voeren. Een nieuwe exportpoging blijft mogelijk. De bestaande analysegegevens blijven beschikbaar. Na een geslaagde export vervangt een downloadbevestiging een eventuele eerdere exportfout.

### Acht standaard-PNG’s en afzonderlijke downloads

**Acht PNG’s als ZIP** bevat altijd de volgende acht afbeeldingen, in deze volgorde. Lege resultaten blijven als herkenbare lege weergave of nulwaarden aanwezig; de samenstelling hangt niet af van aanwezige signalen.

| Nummer | Afbeelding | Inhoud |
| -- | -- | -- |
| 01 | Auditsamenvatting | Bronbestand, systeemregels, duplicaten en auditpopulatie; unieke aandachtspunten met aandeel en prioriteitsverdeling; unieke medewerkers en cliënten. |
| 02 | Opvallendheden om te onderzoeken | De actuele gemengde Top-X, met selectiereden, periode en bronrijen; dezelfde selectie als de webui (§19). |
| 03 | Signalen per thema | Unieke auditregels per controlethema met afzonderlijke signaaltellingen, nulwaarden, uitgeschakelde controles, definities, drempels en vervolgaanwijzingen. Thema’s en signalen kunnen overlappen en zijn niet optelbaar. |
| 04 | Tijdpatroon | Alle weekdag-/uurcellen, inclusief nul; ruwe aantallen zonder correctie voor diensten of aantal weekdagen. Regels zonder geldige starttijd ontbreken in de heatmap; hun aantal staat erbij. |
| 05 | Cliënten met veel verschillende medewerkers | Maximaal tien herkenbare cliëntdoelen met de meeste unieke medewerkers, inclusief niet-geactiveerde escalatiepogingen. |
| 06 | Meeste escalaties per medewerker | De bestaande topgrafiek op handmatige auditregels. |
| 07 | Meest voorkomende teams | De bestaande topgrafiek op volume binnen de auditpopulatie. |
| 08 | Opgegeven redenen | De bestaande topgrafiek van genormaliseerde handmatige escalatieredenen. |

De samenvatting toont iedere populatietelling eenmaal. De prioriteitsverdeling is triage, geen ernst- of risicoscore. Ook medewerker- en teamvolumes zijn geen risicoscores: rooster, inzet en caseload blijven relevante context. De aparte KPI-, controleperspectief-, donut-, signaal-, beoordelingsroute- en instellingenafbeeldingen vervallen uit de standaardbundel. De begeleiding en volledige instellingen blijven beschikbaar in de webui en het HTML-rapport.

Onder **Eén afbeelding als PNG** kies je iedere standaardafbeelding voor een directe download. Daarnaast is **Medewerkerprofiel: volume × cliëntspreiding** daar optioneel beschikbaar. Dit profiel zit niet in de ZIP; punten kunnen overlappen en de statische afbeelding biedt geen interactieve bronregeldetails. De interactieve visual op Overzicht en de volledige dashboard-PNG blijven beschikbaar.

**Afmetingen en herkomst**

Iedere losse afbeelding is 1.200 pixels breed op schaal 1. De hoogte volgt de inhoud, met dezelfde leesbare tekstgrootten en groottegrenzen als voorheen. Het volledige dashboard blijft schaal 2 gebruiken en is 2.400 pixels breed.

Elke losse PNG bevat titel, bronbestand, waargenomen datumbereik, analysetijdstip en applicatieversie. De populatiecontext vermeldt de uitsluiting van systeemregels, exacte duplicaten en de stand van het optionele 30-minutenfilter. In de auditsamenvatting staan de populatieaantallen in het inhoudelijke overzicht; de andere PNG’s noemen de auditpopulatie in de kop. Signalen vermelden de toepasselijke drempel bij de definitie. De Top-X vermeldt de grenzen voor toegang, activatie, tijd, volume, bursts en cliëntclusters. Exports volgen uitsluitend toegepaste analyse-instellingen.

Eén beknopte waarschuwing per losse afbeelding vraagt om menselijke controle, vermeldt dat signalen geen bewijs van dossierinzage of onrechtmatige toegang zijn en dat de afbeelding persoonsgegevens kan bevatten. Het waargenomen datumbereik bewijst geen volledige exportperiode. De webui, bronregels en het HTML-rapport blijven nodig voor details en alle instellingen.

**Bestandsnamen**

Binnen de ZIP hebben de PNG’s korte vaste namen:

`01_auditsamenvatting.png`, `02_opvallendheden.png`, `03_signalen-per-thema.png`, `04_tijdpatroon.png`, `05_clientspreiding.png`, `06_medewerkers.png`, `07_teams.png`, `08_redenen.png`.

Een directe PNG-download heet `<exportBaseName>_overzicht_<volgnummer>_<visualnaam>.png`; het optionele profiel gebruikt `09_medewerkerprofiel`. De ZIP blijft `<exportBaseName>_overzicht_visuals.zip` heten. Herkomst staat ook in iedere afbeelding, zodat die na uitpakken of afzonderlijk delen herkenbaar blijft. De uiteindelijke weergavegrootte hangt af van het systeem waarin je de afbeelding gebruikt, bijvoorbeeld TOPdesk.

**Technische verwerking en fouten**

De browser tekent iedere visual rechtstreeks vanuit hetzelfde analysemodel als de volledige dashboard-PNG; er worden geen nieuwe bevindingen berekend en geen delen uit een grote afbeelding gesneden. De ZIP wordt volledig in het geheugen opgebouwd met standaard ZIP-records en CRC-32. De PNG’s krijgen geen extra compressie, omdat PNG zelf al gecomprimeerd is. Er zijn geen externe bibliotheken, netwerkverkeer of browseropslag nodig. De ZIP is niet versleuteld en kan persoonsgegevens bevatten.

Tijdens PNG- en ZIP-generatie zijn de PNG-acties en afbeeldingskeuze uitgeschakeld. Bij gewijzigde analyse of Top-X, een nieuw bestand, een coderingsfout of een te grote afbeelding wordt geen gedeeltelijke of verouderde download aangeboden. Tijdelijke canvassen worden vrijgegeven en opnieuw proberen blijft mogelijk.

## 19. Gemengde Top-X en kopieerbare samenvatting

Bij toetsenbordbediening markeert een blauwe rand het actieve kerncijfer. Na het sluiten van de bronregels met Escape keert de focus terug naar dat kerncijfer.

**Opvallendheden om te onderzoeken** selecteert standaard maximaal tien bevindingen en toont meteen de eerste drie. De uitklapknop verschijnt alleen bij meer dan drie bevindingen. De indeling is getest bij 1366 × 768 pixels. Bij een kleiner venster of een groter lettertype moet je mogelijk scrollen om de derde bevinding te zien. Inklappen verandert niets aan de selectie voor de samenvatting, het HTML-rapport en de PNG’s. Het aantal is op Overzicht instelbaar van 1 tot en met 50, uitsluitend gehele getallen. **Selectie toepassen** verandert alleen deze selectie, niet de analyse, signalen, prioriteiten of CSV-bestanden. De selectie gebruikt de laatste geslaagde analyse en volgt geen nog niet toegepaste drempelwijzigingen.

### Selectie en rangschikking

De lijst neemt beurtelings een auditregel met ingeschakelde signalen, een kwalificerend burstvenster en een kwalificerend cliëntcluster. Een lege of uitgeputte soort wordt overgeslagen. Na het ingestelde aantal stopt de selectie. Dit is een afwisseling van controlevragen, geen onderlinge score voor ernst of risico. Bij een Top-1 wordt dus één auditregel getoond als die beschikbaar is.

Binnen iedere soort geldt:

- Auditregels: controleprioriteit Hoog, Midden, Basis; daarna aantal signalen aflopend, kortste bekende her-escalatie (zeer snel indien beschikbaar, anders sinds activatie), langste geldige activatievertraging, starttijd en Excel-rij. Zonder tijdwaarde gaat een regel in die vergelijking naar achter. Per herkenbaar medewerker-cliëntpaar blijft alleen de hoogst gerangschikte regel in deze stroom; de tabel en CSV met aandachtspunten blijven volledig. De prioriteitsdefinitie uit §10 verandert niet.
- Bursts: aantal escalaties en unieke doelen aflopend, daarna kortste venster eerst.
- Cliëntclusters: unieke medewerkers, unieke teams en aantal escalaties, telkens aflopend.
- Bij verder gelijke patronen: begin van het geselecteerde venster oplopend en laagste Excel-rij oplopend.

Alleen de al berekende, kwalificerende vensters uit §11 worden gebruikt: per medewerker één burst en per cliënt één cluster. Peer-ratio's, concentratie en overige aggregaties worden niet in deze Top-X opgenomen. Een patroon kan ook regels zonder individueel signaal bevatten. Het patroon krijgt geen regelprioriteit of gecombineerde signaallijst.

`analyze()` bouwt maximaal vijftig gemengde kandidaten met hun selectiereden en exacte bronregels. De weergave selecteert hieruit de eerste X. **Bronregels** opent de volledige set die bij het item hoort. Dezelfde bronregel kan voorkomen als afzonderlijke auditregel en in een of meer patronen. De aantallen zijn daarom niet optelbaar en de Top-X is geen aantal unieke incidenten.

### Sjabloon en tekstvoorbeeld

Het standaardsjabloon vormt per item een alinea met lopende zinnen over het onderwerp, de soort bevinding, de selectiereden, het tijdstip of tijdvenster en de bijbehorende Excel-rijen. Ook de selectieredenen zijn volledige zinnen; de aantallen en drempels blijven gelijk. Het sjabloon geldt eenmaal per geselecteerd item, met een lege regel ertussen. Het mag maximaal 4.000 tekens bevatten. Alleen onderstaande placeholders zijn toegestaan; onbekende of onvolledige placeholders blokkeren het voorbeeld en de kopieerknop. Tekst wordt letterlijk verwerkt, zonder HTML-uitvoering, JavaScript of geneste vervanging. Een bronwaarde die zelf op een placeholder lijkt, wordt niet opnieuw ingevuld.

| Placeholder | Inhoud |
| -- | -- |
| `{positie}` | Plaats in de volledige selectie, vanaf 1 |
| `{type}` | Auditregel, Burst of Cliëntcluster |
| `{onderwerp}` | Medewerker en doel bij een auditregel; medewerker bij burst; cliënt bij cluster |
| `{selectiereden}` | Controleprioriteit en signalenaantal met thema-uitleg, of vensteraantallen en gehaalde patroondrempels |
| `{periode}` | Starttijd van de auditregel, of begin en einde van het geselecteerde venster |
| `{prioriteit}` | Alleen de bestaande controleprioriteit van een auditregel |
| `{signalen}` | Alleen de ingeschakelde signalen op de geselecteerde auditregel |
| `{medewerker}` | Medewerker bij auditregel of burst |
| `{client}` | Cliënt bij een cliëntgerichte auditregel of cliëntcluster |
| `{team}` | Waargenomen team van een auditregel of de bestaande teamweergave van de burst |
| `{aantal_bronregels}` | Aantal bijbehorende bronregels; geen aantal unieke incidenten |
| `{bronrijen}` | Maximaal de eerste twintig Excel-rijnummers oplopend; bij meer regels met vermelding van het totaal |

Een ontbrekende waarde wordt **Niet beschikbaar**. Een veld dat niet past bij de soort bevinding wordt **Niet van toepassing**. De teamwaarde van een burst is een waargenomen waarde uit de bestaande aggregatie, geen bevestiging van een stabiele teamindeling.

Na een sjabloonwijziging wist de webui het oude voorbeeld en schakelt kopiëren uit. **Voorbeeld bijwerken** valideert het sjabloon en vult uitsluitend gegevens van de huidige selectie in. De gebruiker kan de tekst controleren voordat die op **Samenvatting kopiëren** klikt. Een vaste afsluitende waarschuwing vermeldt dat de selectie menselijke controle vraagt, geen dossierinzage of onrechtmatige toegang bewijst en persoonsgegevens kan bevatten.

Kopiëren gebeurt uitsluitend na die expliciete actie. De webui leest het klembord niet. Wanneer automatisch kopiëren ontbreekt of wordt geweigerd, selecteert de webui de tekst en vraagt om Ctrl+C of Cmd+C; er verschijnt geen onterechte succesmelding. Bij een analyse- of selectiewijziging tijdens kopiëren vermeldt de terugkoppeling dat de vorige selectie is gekopieerd.

### Privacy en exports

De webui bewaart sjabloon, aantal en tekst alleen in het geheugen van het huidige tabblad. Na expliciet kopiëren staat de tekst ook op het systeemklembord. De functie voegt geen netwerkverkeer, serververwerking of browseropslag toe. Een nieuw bestand levert pas na analyse een nieuw voorbeeld; de vorige verborgen tekst wordt niet gekopieerd. Verversen wist het sjabloon en herstelt het standaardaantal.

HTML-rapport, dashboard-PNG en de losse PNG **Opvallendheden om te onderzoeken** gebruiken dezelfde selectie, volgorde en selectieredenen als de webui. Het HTML-rapport vermeldt maximaal twintig Excel-rijnummers per item; de volledige bronregels blijven beschikbaar via de webui. Vrije sjabloontekst en het kopieervoorbeeld worden niet automatisch aan deze exports toegevoegd. Wijzigt de Top-X tijdens het genereren van PNG of ZIP, dan houdt de webui de verouderde download tegen en vraagt om opnieuw exporteren. De bestaande groottegrenzen voor PNG blijven gelden, ook bij een grote Top-X of lange labels. De kolommen van de aandachtspunten-CSV en bestaande populaties blijven gelijk.

## 20. Groepscontext, relatieve tellingen en extra broncontroles

Bij ieder groepssignaal staat naast het regelaantal het aantal unieke betrokken medewerkers, cliënten of kalenderdagen met hoog dagvolume. Meerdere medewerkers met hoog volume op dezelfde datum tellen daar als één dag. In **Aandachtspunten** kun je filteren op minstens één groeps- of gebeurtenissignaal; een regel met beide kan onder beide filters voorkomen. Bij een waargenomen bronperiode van minder dan 21 of meer dan 40 kalenderdagen waarschuwt de webui dat de vaste groepsdrempels niet zijn geschaald. Het groepssignaal voor veel teams per cliënt telt schrijfwijzen die alleen verschillen in hoofdletters of witruimte als één team. De bronnamen en de andere groeperingen veranderen niet.

In **Medewerkers**, **Cliënten** en **Teams** delen de percentages voor niet-geactiveerd, nacht en regels met signalen het bestaande aantal door alle auditregels op dezelfde tabelrij. De percentages tellen niet op tot 100%; een regel kan meer dan één categorie raken. De medewerkers-CSV en het HTML-rapport nemen de nieuwe kolommen mee.

**Dagen met patroon** telt per medewerker of cliënt unieke kalenderdagen waarop minstens één kwalificerend schuifvenster eindigt. Overlappende vensters op dezelfde dag tellen dus één keer; een venster over middernacht telt op de einddatum. De bronregels in de detailweergave zijn nog steeds die van het sterkste venster. Een burst met evenveel regels en unieke doelen wint als er minder tijd tussen de eerste en laatste regel zit. Bij ook daarin gelijke stand blijft het eerste venster staan.

**Datakwaliteit** meldt ontbrekende deskundigheid, ontbrekende ID’s bij locatiedoelen en schrijfvarianten in team- en deskundigheidsnamen. Mogelijke bijna-duplicaten hebben dezelfde herkenbare medewerker, cliënt en starttijd en zijn op alle overige velden gelijk na normalisatie van hoofdletters, witruimte, geldige tijd- en duurwaarden, afgezien van **Bron**. Medewerkernummers en doel-ID’s worden niet genormaliseerd behalve trimmen. Exacte kopieën worden afzonderlijk gemeld. Bijna-duplicaten zijn controlekandidaten en worden niet verwijderd.
