"""Calendar normalization leaves source clock times and evidence populations intact."""

from collections.abc import Iterator

import pytest
from browser_documents import navigate
from playwright.sync_api import Page, expect, sync_playwright
from test_report_layout import ROOT, launch_browser


@pytest.fixture
def page() -> Iterator[Page]:
    with sync_playwright() as playwright:
        browser = launch_browser(playwright)
        page = browser.new_page(timezone_id="America/New_York")
        navigate(page, ROOT / "escalatielog-audit-webui.html")
        yield page
        browser.close()


def test_weekday_denominators_match_observed_source_span(page: Page) -> None:
    result = page.evaluate(
        """() => {
          const toRows=(values)=>values.map(value=>({started:parseDate(value)}));
          const audit=toRows(['2026-05-04T10:00', '2026-05-08T10:00','2026-05-08T11:00',
            '2026-05-29T10:00', 'geen datum']);
          const source=[...audit,...toRows(['2026-05-01T04:30','2026-05-31T23:30'])];
          const time=aggregateTime(audit,source);
          return {range:time.range,weekdays:time.weekdays,missing:time.missingStart,
            count:time.matrix.flatMap(x=>x.Uren).reduce((sum,x)=>sum+x.Escalaties,0),
            gap:calendarCoverageText(time), dateCount:time.dates.length};
        }"""
    )
    assert result["range"]["label"] == "01-05-2026 t/m 31-05-2026"
    assert result["range"]["calendarDays"] == 31
    assert [row["Kalenderdagen"] for row in result["weekdays"]] == [4, 4, 4, 4, 5, 5, 5]
    assert result["weekdays"][4] == {
        "Weekdag": "Vrijdag",
        "Escalaties": 3,
        "Kalenderdagen": 5,
        "Gemiddelde": 0.6,
    }
    assert (result["missing"], result["count"], result["dateCount"]) == (1, 4, 3)
    assert result["gap"].startswith("3 van 31 kalenderdagen bevatten auditregels.")


def test_absent_weekdays_and_empty_source_are_not_zero_averages(page: Page) -> None:
    results = page.evaluate(
        """() => [aggregateTime([]),aggregateTime([], [{started:parseDate('2026-05-01T04:30')}])]
          .map(t=>[t.range.calendarDays,t.weekdays.map(d=>d.Gemiddelde),calendarCoverageText(t)])"""
    )
    assert results[0][:2] == [0, [None] * 7]
    assert "Kalenderdekking onbekend" in results[0][2]
    assert results[1][:2] == [1, [None, None, None, None, 0, None, None]]
    assert "1 dag zonder auditregels ontbreekt" in results[1][2]


@pytest.mark.parametrize(
    ("dates", "expected"),
    [
        (["2026-03-29T23:59"], [["Zomertijd", "29-03-2026", 1]]),
        (["2026-10-24T05:30", "2026-10-25T00:01"], [["Wintertijd", "25-10-2026", 1]]),
        (["2026-03-28T23:59"], []),
        (
            ["2025-03-30T12:00", "2026-10-25T12:00"],
            [["Zomertijd", "30-03-2025", 2], ["Wintertijd", "26-10-2025", 2]],
        ),
    ],
)
def test_clock_transition_at_inclusive_bounds(page: Page, dates: list, expected: list) -> None:
    assert (
        page.evaluate(
            """dates => sourceTimeRange(dates.map(x=>({started:parseDate(x)}))).transitions
          .map(t=>[t.kind,t.firstDate,t.count])""",
            dates,
        )
        == expected
    )


def test_calendar_context_visible_in_webui_and_report(page: Page) -> None:
    result = page.evaluate(
        """() => {
          const dates=['2026-03-27T09:00','2026-03-30T10:00','2026-03-31T09:00'];
          const rows=normalizeRows([REQUIRED_HEADERS,...dates.map((date,i)=>{
            const r={'Gebruiker':'Fictief '+i,'Medewerkernummer':String(i),
              'Medewerkersteam':'Test','Escalatie reden':i===0||i===2
                ?[...SYSTEM_REASONS][0]:'Controle',
              'Tijdsduur (min.)':i===0||i===2?'30':'15','Gestart op':date,
              'Geactiveerd op':'Niet geactiveerd'};
            return REQUIRED_HEADERS.map(k=>r[k]??'');
          })],0);
          state.result=analyze(rows,DEFAULT_SETTINGS);
          state.analysisRunAt=new Date();
          render();
          const doc=new DOMParser().parseFromString(reportHeatmapHtml(state.result),'text/html');
          const cells=[...doc.querySelectorAll('.weekday-averages tbody tr:first-child > *')]
            .map(el=>el.textContent);
          return {period:analysisPeriod().label, overview:state.result.overview.period,
            png:dashboardPngModel().period,cells,report:doc.body.textContent};
        }"""
    )
    assert result["period"] == result["overview"] == result["png"] == "27-03-2026 t/m 31-03-2026"
    assert result["cells"] == ["Maandag", "1", "1", "1"]
    assert "Zomertijd op 29-03-2026" in result["report"]
    page.locator('.tab[data-view="time"]').click()
    expect(page.locator("#timeChart2 .bar-note").first).to_have_text("1 dag · gem. 1")
    expect(page.locator("#timeCards")).to_contain_text("1 van 5 kalenderdagen bevatten auditregels")
    page.locator('.tab[data-view="logic"]').click()
    expect(page.locator("#clockTransitionNotice")).to_contain_text("Zomertijd op 29-03-2026")
    expect(page.locator("#logicCalendar")).to_contain_text("4 dagen zonder auditregels")
