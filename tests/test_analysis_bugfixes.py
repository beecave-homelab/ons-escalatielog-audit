"""Regression tests for analysis, aggregation and sorting fixes (#133)."""

from collections.abc import Iterator
from pathlib import Path

import pytest
from browser_documents import navigate
from playwright.sync_api import Page, sync_playwright
from test_report_layout import ROOT, launch_browser


def test_excel_dates__round_seconds_across_midnight(page: Page) -> None:
    """Precision below one second must not shift dates and night bins backwards."""
    assert page.evaluate(
        """() => [46124 + 86399.9/86400, 46124 + 86399.4/86400,
                  46124 + 1/86400, 46124 + 1.6/86400].map(v => parseDate(v).display)"""
    ) == [
        "13-04-2026, 00:00:00",
        "12-04-2026, 23:59:59",
        "12-04-2026, 00:00:01",
        "12-04-2026, 00:00:02",
    ]


def test_audit_logic__distinguishes_source_patterns_from_configured_assumption(page: Page) -> None:
    """The active setting supplies the assumed duration, not a new source rule."""
    assert page.evaluate(
        """() => {
          const rows = makeRows([30, 600, 720, 840, 841, ''].map(n => ({'Tijdsduur (min.)': n})));
          return [DEFAULT_SETTINGS, {...DEFAULT_SETTINGS, activeAccessMinutes: 720},
                  {...DEFAULT_SETTINGS, activeAccessMinutes: 600}].map(s => {
            const r = analyze(rows, s);
            const distribution = r.logic.issues.filter(x => x.Controlepunt === 'Duurverdeling');
            return [r.systemRows.length, distribution.map(x => x.Status)];
          });
        }"""
    ) == [
        [
            0,
            [
                "Bekend patroon",
                "Bekend patroon",
                "Controleren",
                "Aangenomen toegang",
                "Controleren",
                "Controleren",
            ],
        ],
        [
            0,
            [
                "Bekend patroon",
                "Bekend patroon",
                "Aangenomen toegang",
                "Controleren",
                "Controleren",
                "Controleren",
            ],
        ],
        [
            0,
            [
                "Bekend patroon",
                "Patroon en aanname",
                "Controleren",
                "Controleren",
                "Controleren",
                "Controleren",
            ],
        ],
    ]


def test_attention_dates__sort_mixed_sources_without_changing_values(page: Page) -> None:
    """Both date columns sort chronologically without changing the CSV row shape."""
    baseline = page.evaluate(
        """() => {
          const rows = makeRows([
            {'Gestart op': '02-01-2026, 12:00:00', 'Geactiveerd op': 46023.5},
            {'Gestart op': 46023.5, 'Geactiveerd op': '02-01-2026, 12:00:00'},
            {'Gestart op': '-', 'Geactiveerd op': 'Niet geactiveerd'},
          ]);
          for (const r of rows) {
            Object.assign(r, {signals: [], reEscalationMinutes: null, activationDelay: null});
          }
          const items = attentionRows(rows);
          document.body.append(document.querySelector('#attentionTable'));
          tableWidget('#attentionTable', items);
          return items.map(x => [Object.keys(x).length, x['Gestart op'], x['Geactiveerd op']]);
        }"""
    )
    assert baseline == [
        [16, "02-01-2026, 12:00:00", "46023.5"],
        [16, "46023.5", "02-01-2026, 12:00:00"],
        [16, "-", "Niet geactiveerd"],
    ]
    # Simulate browsers that predate Object.hasOwn without changing app code.
    page.evaluate("() => { Reflect.deleteProperty(Object, 'hasOwn'); }")
    source_rows = page.locator("#attentionTable tbody tr td:first-child")
    excel_sort = page.get_by_role("button", name="Sorteer op Excel-rij", exact=True)
    excel_sort.click()
    excel_sort.click()
    assert source_rows.all_text_contents() == ["4", "3", "2"]
    for col, expected in [("Gestart op", ["3", "2", "4"]), ("Geactiveerd op", ["2", "3", "4"])]:
        sort = page.get_by_role("button", name=f"Sorteer op {col}", exact=True)
        sort.click()
        assert source_rows.all_text_contents() == expected
        sort.click()
        assert source_rows.all_text_contents() == [expected[1], expected[0], expected[2]]


def test_reason_use__distinguishes_same_name_by_employee_key(page: Page, tmp_path: Path) -> None:
    """The shared Redengebruik row identifies the assigned winner in web and report."""
    result = page.evaluate(
        """() => {
          const rows = makeRows([
            {'Gebruiker': 'Kim Test', 'Medewerkernummer': 'M101'},
            {'Gebruiker': 'Kim Test', 'Medewerkernummer': 'M204'},
            {'Gebruiker': 'Kim Test', 'Medewerkernummer': 'M204'},
          ]);
          state.result = analyze(rows, DEFAULT_SETTINGS);
          const [winner] = state.result.reasonUse;
          tableWidget('#reasonUseTable', [winner]);
          return [winner['Top medewerker'], winner['Top medewerker aantal'],
                  winner['Unieke medewerkers']];
        }"""
    )
    assert result == ["Kim Test (M204)", 2, 2]
    web_rows = page.locator("#reasonUseTable tbody")
    assert web_rows.get_by_text("Kim Test (M204)", exact=True).count() == 1
    with page.expect_download() as downloaded:
        page.evaluate("() => exportReport()")
    report = tmp_path / "synthetisch-rapport.html"
    downloaded.value.save_as(report)
    navigate(page, report)
    report_rows = page.locator("#s-redengebruik tbody")
    assert report_rows.get_by_text("Kim Test (M204)", exact=True).count() == 1


@pytest.fixture(scope="module")
def browser():
    """Reuse one browser across all tests in this module."""
    with sync_playwright() as playwright:
        browser = launch_browser(playwright)
        yield browser
        browser.close()


@pytest.fixture
def page(browser) -> Iterator[Page]:
    """Open the app with a helper to construct normalized synthetic rows."""
    page = browser.new_page()
    errors: list[str] = []
    page.on("pageerror", lambda error: errors.append(str(error)))
    navigate(page, ROOT / "escalatielog-audit-webui.html")
    page.evaluate(
        """() => {
          window.makeRows = patches => normalizeRows([REQUIRED_HEADERS,
            ...patches.map((patch, i) => {
              const hh = String(8 + Math.floor(i / 60)).padStart(2, '0');
              const mm = String(i % 60).padStart(2, '0');
              const row = {
                'Gebruiker': 'Jan Jansen',
                'Medewerkernummer': 'M001',
                'Medewerkersteam': 'Team A',
                'Deskundigheid medewerker': 'Verpleegkundige',
                'Gebruikersnaam': 'jjansen',
                'Escalatie reden': 'Spoed',
                'Tijdsduur (min.)': '15',
                'Escalatiedoel type': 'Cliënt',
                'Escalatiedoel naam': 'Cliënt Een',
                'Escalatiedoel identificatienummer': 'C001',
                'Hoofdlocatie cliënt': 'Locatie 1',
                'Gestart op': `01-05-2026, ${hh}:${mm}:00`,
                'Geactiveerd op': `01-05-2026, ${hh}:${mm}:05`,
                'Bron': 'Synthetisch',
                ...patch,
              };
              return REQUIRED_HEADERS.map(k => row[k]);
            })], 0);
        }"""
    )
    yield page
    page.close()
    assert not errors


def test_reason_use__excludes_empty_keys_and_shows_employee_name(page: Page) -> None:
    """Missing employees/teams stay out of unique counts and top selections."""
    result = page.evaluate(
        """() => {
          const rows = makeRows([
            {'Gebruiker': '', 'Medewerkernummer': '', 'Gebruikersnaam': '',
             'Medewerkersteam': '', 'Escalatie reden': 'Overdracht'},
            {'Gebruiker': '-', 'Medewerkernummer': '-', 'Gebruikersnaam': '-',
             'Medewerkersteam': '-', 'Escalatie reden': 'Overdracht'},
            {'Gebruiker': 'Anna Visser', 'Medewerkernummer': 'M100', 'Gebruikersnaam': 'avisser',
             'Medewerkersteam': 'Team Noord', 'Escalatie reden': 'Overdracht'},
            {'Gebruiker': '', 'Medewerkernummer': '', 'Gebruikersnaam': '',
             'Medewerkersteam': '', 'Escalatie reden': 'Alleen onbekend'},
            {'Gebruiker': '', 'Medewerkernummer': '', 'Gebruikersnaam': '',
             'Medewerkersteam': '', 'Escalatie reden': 'Alleen onbekend'},
            {'Gebruiker': '', 'Medewerkernummer': '', 'Gebruikersnaam': '',
             'Medewerkersteam': '', 'Escalatie reden': 'Alleen onbekend'},
            {'Gebruiker': '', 'Medewerkernummer': 'M200', 'Gebruikersnaam': '',
             'Medewerkersteam': 'Team Zuid', 'Escalatie reden': 'Zonder naam'},
            {'Gebruiker': '', 'Medewerkernummer': 'M200', 'Gebruikersnaam': '',
             'Medewerkersteam': 'Team Zuid', 'Escalatie reden': 'Zonder naam'},
            {'Gebruiker': '', 'Medewerkernummer': 'M200', 'Gebruikersnaam': '',
             'Medewerkersteam': 'Team Zuid', 'Escalatie reden': 'Zonder naam'},
          ]);
          const res = analyze(rows, DEFAULT_SETTINGS);
          const byReason = name => ({
            reason: res.reasons.find(r => r['Genormaliseerde reden'] === name),
            use: res.reasonUse.find(r => r['Genormaliseerde reden'] === name),
          });
          return {
            overdracht: byReason('overdracht'),
            onbekend: byReason('alleen onbekend'),
            zonderNaam: byReason('zonder naam'),
          };
        }"""
    )

    ov_r, ov_u = result["overdracht"]["reason"], result["overdracht"]["use"]
    assert ov_u["Unieke medewerkers"] == ov_r["Unieke medewerkers"] == 1
    assert ov_u["Unieke teams"] == ov_r["Unieke teams"] == 1
    assert ov_u["Top medewerker"] == "Anna Visser"
    assert ov_u["Top medewerker aantal"] == 1
    assert ov_u["Top medewerker aandeel %"] == 33.3
    assert ov_u["Top team"] == "Team Noord"
    assert ov_u["Top team aantal"] == 1
    assert ov_u["Top team aandeel %"] == 33.3

    onb_u = result["onbekend"]["use"]
    assert onb_u["Unieke medewerkers"] == 0
    assert onb_u["Top medewerker"] == ""
    assert onb_u["Top medewerker aantal"] == 0
    assert onb_u["Unieke teams"] == 0
    assert onb_u["Top team"] == ""
    assert onb_u["Top team aantal"] == 0

    zn_u = result["zonderNaam"]["use"]
    assert zn_u["Top medewerker"] == "M200"


def test_dash_placeholder__ignored_in_quality_keys_and_reason_norm(page: Page) -> None:
    """A standalone '-' does not trigger false identifier conflicts or reason groups."""
    result = page.evaluate(
        """() => {
          const rows = makeRows([
            {'Gebruiker': 'Alice', 'Medewerkernummer': '-', 'Gebruikersnaam': '-',
             'Escalatie reden': '-'},
            {'Gebruiker': 'Bob', 'Medewerkernummer': '-', 'Gebruikersnaam': '-',
             'Escalatie reden': ''},
            {'Gebruiker': 'Cara', 'Medewerkernummer': 'M003', 'Gebruikersnaam': 'cara',
             'Escalatie reden': '-'},
          ]);
          const res = analyze(rows, DEFAULT_SETTINGS);
          return {
            reasonNorms: rows.map(r => r.reasonNorm),
            conflicts: res.quality.filter(q => q['Type issue'] === 'Identifierconflict'),
            variants: res.quality.filter(q => q['Type issue'] === 'Redenvariant'),
            reasonKeys: res.reasons.map(r => r['Genormaliseerde reden']),
            reasonCount: res.reasons[0]?.Escalaties,
            reasonVariants: res.reasons[0]?.Schrijfvarianten,
            reasonUseKeys: res.reasonUse.map(r => r['Genormaliseerde reden']),
            empUniqueReasons: res.employees.map(e => e['Unieke redenen']),
            missingSignals: res.auditRows.map(r => r.signals.includes('ONTBREKENDE_KERNVELDEN')),
          };
        }"""
    )

    assert result["reasonNorms"] == ["", "", ""]
    assert result["conflicts"] == []
    assert result["variants"] == []
    assert result["reasonKeys"] == ["(leeg)"]
    assert result["reasonCount"] == 3
    assert result["reasonVariants"] == ""
    assert result["reasonUseKeys"] == ["(leeg)"]
    assert result["empUniqueReasons"] == [0, 0, 0]
    assert result["missingSignals"] == [True, True, True]


def test_reason_counts_and_most_common__consistent_across_all_aggregations(page: Page) -> None:
    """All aggregations exclude missing reasons and group variants before picking top reason."""
    result = page.evaluate(
        """() => {
          const variants = [
            {'Escalatie reden': 'Spoed'},
            {'Escalatie reden': 'spoed'},
            {'Escalatie reden': 'Spoed'},
            {'Escalatie reden': 'Werkoverleg'},
            {'Escalatie reden': 'Werkoverleg'},
            {'Escalatie reden': ''},
            {'Escalatie reden': '-'},
          ];
          const clientRows = variants.map(v => ({
            ...v, 'Escalatiedoel type': 'Cliënt', 'Escalatiedoel identificatienummer': 'C1',
            'Escalatiedoel naam': 'Cliënt A', 'Medewerkersteam': 'Team A',
            'Deskundigheid medewerker': 'Arts',
          }));
          const locRows = variants.map(v => ({
            ...v, 'Escalatiedoel type': 'Locatie', 'Escalatiedoel identificatienummer': 'L1',
            'Escalatiedoel naam': 'Locatie A', 'Medewerkersteam': 'Team A',
            'Deskundigheid medewerker': 'Arts',
          }));
          const res = analyze(makeRows([...clientRows, ...locRows]), DEFAULT_SETTINGS);
          return {
            emp: res.employees[0]['Unieke redenen'],
            exp: res.expertise[0]['Unieke redenen'],
            client: [res.clients[0]['Unieke redenen'], res.clients[0]['Meest voorkomende reden']],
            loc: [res.locations[0]['Unieke redenen'], res.locations[0]['Meest voorkomende reden']],
            team: [res.teams[0]['Unieke redenen'], res.teams[0]['Meest voorkomende reden']],
          };
        }"""
    )

    assert result["emp"] == 2
    assert result["exp"] == 2
    assert result["client"] == [2, "Spoed"]
    assert result["loc"] == [2, "Spoed"]
    assert result["team"] == [2, "Spoed"]


def test_team_and_expertise_denominators__exclude_unclassifiable_rows(page: Page) -> None:
    """Per-employee averages use only rows with employee keys; night % uses valid starts."""
    result = page.evaluate(
        """() => {
          const rows = makeRows([
            {'Medewerkersteam': 'Team Mix', 'Deskundigheid medewerker': 'Desk Mix',
             'Medewerkernummer': 'M1', 'Gebruiker': 'Een', 'Gestart op': '01-05-2026, 23:30:00'},
            {'Medewerkersteam': 'Team Mix', 'Deskundigheid medewerker': 'Desk Mix',
             'Medewerkernummer': 'M1', 'Gebruiker': 'Een', 'Gestart op': 'ongeldig'},
            {'Medewerkersteam': 'Team Mix', 'Deskundigheid medewerker': 'Desk Mix',
             'Medewerkernummer': '', 'Gebruikersnaam': '', 'Gebruiker': '',
             'Gestart op': 'ongeldig'},
            {'Medewerkersteam': 'Team Leeg', 'Deskundigheid medewerker': 'Desk Leeg',
             'Medewerkernummer': '', 'Gebruikersnaam': '', 'Gebruiker': '',
             'Gestart op': 'ongeldig'},
            {'Medewerkersteam': 'Team Leeg', 'Deskundigheid medewerker': 'Desk Leeg',
             'Medewerkernummer': '', 'Gebruikersnaam': '', 'Gebruiker': '',
             'Gestart op': 'ongeldig'},
          ]);
          const res = analyze(rows, DEFAULT_SETTINGS);
          return {
            teamMix: res.teams.find(t => t.Team === 'Team Mix'),
            teamLeeg: res.teams.find(t => t.Team === 'Team Leeg'),
            expMix: res.expertise.find(e => e.Deskundigheid === 'Desk Mix'),
            expLeeg: res.expertise.find(e => e.Deskundigheid === 'Desk Leeg'),
          };
        }"""
    )

    assert result["teamMix"]["Escalaties"] == 3
    assert result["teamMix"]["Unieke medewerkers"] == 1
    assert result["teamMix"]["Escalaties per waargenomen medewerker"] == 2
    assert result["teamLeeg"]["Escalaties"] == 2
    assert result["teamLeeg"]["Unieke medewerkers"] == 0
    assert result["teamLeeg"]["Escalaties per waargenomen medewerker"] == ""

    assert result["expMix"]["Escalaties per waargenomen medewerker"] == 2
    assert result["expMix"]["Nacht %"] == 100
    assert result["expLeeg"]["Escalaties per waargenomen medewerker"] == ""
    assert result["expLeeg"]["Nacht %"] == ""


def test_window_and_concentration_metadata__use_most_common(page: Page) -> None:
    """Bursts and clusters read metadata from the selected window; concentration uses mostCommon."""
    result = page.evaluate(
        """() => {
          const rows = makeRows([
            // Early row outside the burst and cluster window with old metadata.
            {'Medewerkernummer': 'M1', 'Gebruiker': 'Oude Naam', 'Medewerkersteam': 'Oud Team',
             'Deskundigheid medewerker': 'Oude Rol', 'Escalatiedoel identificatienummer': 'C1',
             'Escalatiedoel naam': 'Oude Cliënt', 'Gestart op': '01-05-2026, 08:00:00'},
            // Burst window for M1 (3 rows within 60 min) with updated metadata.
            {'Medewerkernummer': 'M1', 'Gebruiker': 'Nieuwe Naam', 'Medewerkersteam': 'Nieuw Team',
             'Deskundigheid medewerker': 'Nieuwe Rol', 'Escalatiedoel identificatienummer': 'C1',
             'Escalatiedoel naam': 'Actuele Cliënt', 'Gestart op': '02-05-2026, 10:00:00'},
            {'Medewerkernummer': 'M1', 'Gebruiker': 'Nieuwe Naam', 'Medewerkersteam': 'Nieuw Team',
             'Deskundigheid medewerker': 'Nieuwe Rol', 'Escalatiedoel identificatienummer': 'C1',
             'Escalatiedoel naam': 'Actuele Cliënt', 'Gestart op': '02-05-2026, 10:05:00'},
            {'Medewerkernummer': 'M1', 'Gebruiker': 'Nieuwe Naam', 'Medewerkersteam': 'Nieuw Team',
             'Deskundigheid medewerker': 'Nieuwe Rol', 'Escalatiedoel identificatienummer': 'C2',
             'Escalatiedoel naam': 'Andere Cliënt', 'Gestart op': '02-05-2026, 10:10:00'},
            // Additional employee in cluster window for C1 so team threshold (2) triggers.
            {'Medewerkernummer': 'M2', 'Gebruiker': 'Tweede', 'Medewerkersteam': 'Team B',
             'Deskundigheid medewerker': 'Rol B', 'Escalatiedoel identificatienummer': 'C1',
             'Escalatiedoel naam': 'Actuele Cliënt', 'Gestart op': '02-05-2026, 10:15:00'},
          ]);
          const res = analyze(rows, {...DEFAULT_SETTINGS, burstThreshold: 3});
          return {
            burst: res.bursts[0],
            cluster: res.clientClusters[0],
            concentration: res.concentration.find(c => c.Medewerkernummer === 'M1'),
          };
        }"""
    )

    assert result["burst"]["Medewerker"] == "Nieuwe Naam"
    assert result["burst"]["Team"] == "Nieuw Team"
    assert result["burst"]["Deskundigheid"] == "Nieuwe Rol"

    assert result["cluster"]["Cliënt"] == "Actuele Cliënt"

    assert result["concentration"]["Medewerker"] == "Nieuwe Naam"
    assert result["concentration"]["Team"] == "Nieuw Team"
    assert result["concentration"]["Deskundigheid"] == "Nieuwe Rol"


def test_compare__sorts_dutch_and_iso_dates_chronologically(page: Page) -> None:
    """Date strings sort chronologically across month/year boundaries and in tableWidget."""
    result = page.evaluate(
        """() => {
          const items = [
            '01-05-2026, 09:00:00',
            'Niet geactiveerd',
            '02-04-2026, 09:00:00',
            '31-12-2025, 23:59:59',
            '',
            '01-01-2026, 00:00:00',
            '02-04-2026, 08:30',
          ];
          const sorted = [...items].sort(compare);
          const isoSorted = ['2026-05-01T09:00:00', '2026-04-02T09:00:00'].sort(compare);

          tableWidget('#attentionTable', [
            {Label: 'mei', 'Gestart op': '01-05-2026, 09:00:00'},
            {Label: 'april', 'Gestart op': '02-04-2026, 09:00:00'},
            {Label: 'dec', 'Gestart op': '31-12-2025, 23:59:59'},
          ], {});
          document.querySelector('#attentionTable th[data-col="Gestart op"]').click();
          const asc = [...document.querySelectorAll('#attentionTable tbody tr td:first-child')]
            .map(td => td.textContent);
          document.querySelector('#attentionTable th[data-col="Gestart op"]').click();
          const desc = [...document.querySelectorAll('#attentionTable tbody tr td:first-child')]
            .map(td => td.textContent);
          return {sorted, isoSorted, asc, desc};
        }"""
    )

    assert result["sorted"] == [
        "31-12-2025, 23:59:59",
        "01-01-2026, 00:00:00",
        "02-04-2026, 08:30",
        "02-04-2026, 09:00:00",
        "01-05-2026, 09:00:00",
        "",
        "Niet geactiveerd",
    ]
    assert result["isoSorted"] == ["2026-04-02T09:00:00", "2026-05-01T09:00:00"]
    assert result["asc"] == ["dec", "april", "mei"]
    assert result["desc"] == ["mei", "april", "dec"]


def test_peer_fallback_sort_and_concentration_zero_share_sort(page: Page) -> None:
    """Peers fall back to team/expertise ratios; concentration keeps 0% ahead of empty."""
    result = page.evaluate(
        """() => {
          // Build employees for peer fallback sorting:
          // - Team1 has 2 Arts (combined peer count = 1 < min 2) and 2 Verpl -> 3 team peers.
          //   Arts1 has 10 escalations (team ratio = 10/4 = 2.5, combined = '').
          // - Team2 has 3 Verpl -> combined peer count = 2 >= min 2.
          //   VerplTop has 6 escalations (combined ratio = 6/4 = 1.5).
          // - Team3 has 1 Arts3 (no team peers, 2 Arts peers in Team1 -> expertise ratio = 3.0).
          const peerSpecs = [
            ['E_ARTS_HIGH', 'Team1', 'Arts', 10],
            ['E_ARTS_LOW', 'Team1', 'Arts', 4],
            ['E_V1', 'Team1', 'Verpl', 4],
            ['E_V2', 'Team1', 'Verpl', 4],
            ['E_COMB_TOP', 'Team2', 'Verpl', 6],
            ['E_COMB_2', 'Team2', 'Verpl', 4],
            ['E_COMB_3', 'Team2', 'Verpl', 4],
            ['E_ROLE_ONLY', 'Team3', 'Arts', 21],
            ['E_UNSTABLE', '', 'Arts', 5],
          ];
          const peerPatches = [];
          for (const [id, team, role, count] of peerSpecs) {
            for (let i = 0; i < count; i++) {
              peerPatches.push({
                'Medewerkernummer': id, 'Gebruiker': id, 'Medewerkersteam': team,
                'Deskundigheid medewerker': role,
                'Escalatiedoel identificatienummer': `C_${id}_${i}`,
              });
            }
          }
          const peerRes = analyze(
            makeRows(peerPatches), {...DEFAULT_SETTINGS, peerGroupMinSize: 2},
          );
          const peerOrder = peerRes.peers.map(p => [
            p.Medewerkernummer,
            p['Ratio volume / team+deskundigheid'],
            p['Ratio volume / team'],
            p['Ratio volume / deskundigheid'],
          ]);

          // Concentration 0% vs 100% vs empty: 6001 distinct clients -> round(3/6001*100, 1) === 0.
          const concRows = [];
          for (let i = 0; i < 6001; i++) {
            concRows.push({
              userName: 'Breed', employeeNumber: 'C_ZERO', loginName: 'breed',
              employeeTeam: 'T', expertise: 'E', targetType: 'Cliënt', targetId: `CL${i}`,
            });
          }
          concRows.push({
            userName: 'Smal', employeeNumber: 'C_HUNDRED', loginName: 'smal',
            employeeTeam: 'T', expertise: 'E', targetType: 'Cliënt', targetId: 'CL0',
          });
          concRows.push({
            userName: 'GeenClient', employeeNumber: 'C_EMPTY', loginName: 'geen',
            employeeTeam: 'T', expertise: 'E', targetType: 'Locatie', targetId: 'L1',
          });
          const conc = concentrationAnalysis(concRows).map(c => [
            c.Medewerkernummer,
            c['Top-3 cliëntaandeel %'],
          ]);
          return {peerOrder, conc};
        }"""
    )

    top_ids = [row[0] for row in result["peerOrder"]]
    assert top_ids[0] == "E_ROLE_ONLY"
    assert top_ids[1] == "E_ARTS_HIGH"
    assert top_ids[2] == "E_COMB_TOP"
    assert top_ids[-1] == "E_UNSTABLE"

    assert result["conc"] == [
        ["C_ZERO", 0],
        ["C_HUNDRED", 100],
        ["C_EMPTY", ""],
    ]
