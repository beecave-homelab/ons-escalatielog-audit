"""Synthetic regressions for signal context, relative measures, and scope reduction."""

import pytest
from browser_documents import navigate
from playwright.sync_api import expect
from test_inline_explanations import page as page
from test_top_findings import load_reference


def test_activation_buckets_and_rates(page):
    result = page.evaluate(
        """() => {
          const values=['08:00:00','08:02:00','08:02:01','08:05:00','08:15:00',
            '08:16:00','07:59:59',null];
          const r=runRows(values.map((v,i)=>({'Gestart op':'01-01-2026, 08:00:00',
            'Geactiveerd op':v?'01-01-2026, '+v:'niet geactiveerd','Bron':String(i)})));
          return {d:r.activationDistribution,empty:activationDistribution([]),
            rates:[r.employees[0],r.clients[0],r.teams[0]].map(x=>x['Niet geactiveerd %']),
            warning:periodSignalNote(r.time.range), normal:periodSignalNote({calendarDays:31})};
        }"""
    )
    assert result["rates"] == [12.5] * 3
    assert result["d"] == {
        "count": 6,
        "median": 3.51,
        "p90": 15.5,
        "p95": 15.75,
        "max": 16,
        "buckets": [2, 2, 1, 1],
    }
    assert result["empty"]["median"] is None
    assert result["empty"]["buckets"] == [0] * 4
    assert "1 kalenderdag." in result["warning"]
    assert result["normal"] == ""


def test_recurring_patterns_and_shortest_burst(page):
    result = page.evaluate(
        """() => {
          const times=['01-01-2026, 08:00:00','01-01-2026, 08:15:00','01-01-2026, 08:40:00',
            '02-01-2026, 08:00:00','02-01-2026, 08:02:00','02-01-2026, 08:04:00'];
          const rows=times.flatMap((time,i)=>['E1','E2'].map(e=>({'Gestart op':time,
            'Medewerkernummer':e,'Gebruikersnaam':e,
            'Escalatiedoel identificatienummer':i%2?'C1':'C2'})));
          const r=runRows(rows,{burstThreshold:3,clientClusterEmployeeThreshold:2});
          return {bursts:r.bursts.map(x=>[x['Dagen met patroon'],x['Verstreken (sec.)']]),
            clusters:r.clientClusters.map(x=>x['Dagen met patroon'])};
        }"""
    )
    assert result == {"bursts": [[2, 240], [2, 240]], "clusters": [2, 2]}


def test_reason_lift_quality_and_findings(page):
    result = page.evaluate(
        """() => {
          const rows=[
            {'Gestart op':'01-01-2026, 08:00:00','Geactiveerd op':'01-01-2026, 08:03:00'},
            {'Gestart op':'01-01-2026, 08:00:00','Geactiveerd op':'01-01-2026, 08:03:00',
              'Bron':'Anders','Medewerkersteam':'team  a','Deskundigheid medewerker':'zorg'},
            {'Gestart op':'01-01-2026, 12:00:00','Geactiveerd op':'01-01-2026, 12:09:00'},
            {'Escalatiedoel identificatienummer':'C2','Escalatie reden':'Anders'},
            {'Escalatiedoel type':'Locatie','Escalatiedoel identificatienummer':'',
              'Medewerkernummer':'E2','Deskundigheid medewerker':'','Gebruikersnaam':'e2',
              'Escalatie reden':'Anders'}
          ];
          const r=runRows(rows,{reasonConcentrationMinCount:1,clientUniqueTeamsThreshold:2});
          const a=r.concentration.find(x=>x.Medewerkernummer==='E1');
          const reason=r.reasonUse.find(x=>x['Genormaliseerde reden']==='controle');
          return {total:r.auditRows.length,
            teamSignal:r.auditRows.some(x=>x.signals.includes('VEEL_TEAMS_CLIENT')),
            concentration:[a['Top-1 cliëntaandeel %'],a['Max escalaties op 1 cliënt'],
              a['Escalaties per unieke cliënt']],own:reason['Reden binnen eigen volume %'],
            lift:reason['Oververtegenwoordiging (lift)'],
            quality:r.quality.map(x=>[x['Type issue'],x.Sleutel]),
            findings:r.findings.filter(x=>x.values.type==='Auditregel').map(x=>x.__rows[0].sourceRow)};
        }"""
    )
    assert result["total"] == 5
    assert result["concentration"] == [75, 3, 2]
    assert result["own"] == 75
    assert result["lift"] == 1.25
    assert not result["teamSignal"]
    assert ["Teamvariant", "team a"] in result["quality"]
    assert ["Deskundigheidsvariant", "zorg"] in result["quality"]
    assert ["Ontbrekend/ongeldig veld", "Locatie-ID bij locatiedoel"] in result["quality"]
    assert ["Ontbrekend/ongeldig veld", "Deskundigheid medewerker"] in result["quality"]
    assert sum(kind == "Mogelijk bijna-dubbel" for kind, _ in result["quality"]) == 1
    assert 4 in result["findings"]
    assert 2 not in result["findings"]
    assert 3 not in result["findings"]


@pytest.mark.parametrize("kind", ["period", "event"])
def test_signal_filters_and_export(page, kind, tmp_path):
    load_reference(page)
    page.locator('[data-view="attention"]').click()
    expect(page.locator(".activation-distribution h3")).to_have_text(
        "Verdeling activatievertraging"
    )
    if kind == "period":
        page.set_viewport_size({"width": 390, "height": 844})
    distribution = page.locator(".activation-distribution").bounding_box()
    selector = page.locator("#attentionTable .signal-filter")
    filters = selector.bounding_box()
    assert distribution["y"] + distribution["height"] <= filters["y"]
    selector.select_option(kind)
    filtered = page.locator("#attentionTable .count-label").inner_text()
    expected = page.evaluate(
        """kind => state.result.attention.filter(row=>row.signals.some(
          s=>GROUP_CONTEXT_SIGNALS.has(s)===(kind==='period'))).length""",
        kind,
    )
    assert page.evaluate("state.result.attention.length") == 1790
    assert filtered == page.evaluate("n => fmt(n)+' van '+fmt(1790)", expected)
    with page.expect_download() as downloaded:
        page.locator("#reportBtn").click()
    report = tmp_path / "rapport.html"
    downloaded.value.save_as(report)
    navigate(page, report)
    expect(page.locator(".activation-distribution h3")).to_have_text(
        "Verdeling activatievertraging"
    )
    expect(page.locator("#s-signalen th", has_text="Unieke groepseenheden")).to_have_count(1)
