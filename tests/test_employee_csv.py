"""Employee CSV exports follow the complete filtered and sorted table (#139)."""

import csv
import functools
import io
import threading
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer

import pytest
from playwright.sync_api import expect, sync_playwright
from test_report_layout import ROOT, launch_browser


@pytest.fixture
def base_url():
    handler = functools.partial(SimpleHTTPRequestHandler, directory=str(ROOT))
    with ThreadingHTTPServer(("127.0.0.1", 0), handler) as server:
        thread = threading.Thread(target=server.serve_forever, daemon=True)
        thread.start()
        yield f"http://127.0.0.1:{server.server_port}"
        server.shutdown()
        thread.join(timeout=5)


@pytest.fixture
def page(base_url):
    with sync_playwright() as playwright:
        browser = launch_browser(playwright)
        page = browser.new_page(viewport={"width": 1440, "height": 900})
        errors, requests = [], []
        page.on("pageerror", lambda error: errors.append(str(error)))
        page.on("request", lambda request: requests.append(request.url))
        page.goto(base_url + "/escalatielog-audit-webui.html")
        page.evaluate(
            """() => {
              window.loadEmployees = (count=14) => {
                const rows=normalizeRows([REQUIRED_HEADERS,...Array.from({length:count},(_,i)=>{
                  const row={'Gebruiker':`Fictieve medewerker ${i}`,
                    'Medewerkernummer':`E${i}`,'Gebruikersnaam':`account${i}`,
                    'Medewerkersteam':`Team ${i%2}`,
                    'Deskundigheid medewerker':`Zorg ${Math.floor(i/2)%2}`,
                    'Escalatie reden':'Controle','Tijdsduur (min.)':'15',
                    'Escalatiedoel type':'Cliënt','Escalatiedoel naam':'Fictieve cliënt',
                    'Escalatiedoel identificatienummer':'C1','Hoofdlocatie cliënt':'Locatie',
                    'Gestart op':'04-05-2026, 08:00:00',
                    'Geactiveerd op':'Niet geactiveerd','Bron':'Synthetisch'};
                  return REQUIRED_HEADERS.map(k=>row[k]);
                })],0);
                Object.assign(state,{rawRows:rows,result:analyze(rows,DEFAULT_SETTINGS),
                  fileName:'synthetisch.xlsx',analysisRunAt:new Date(2026,4,4)});
                render();
              };
              loadEmployees();
            }"""
        )
        page.locator('.tab[data-view="employees"]').click()
        yield page
        browser.close()
        assert not errors, errors
        assert requests == [base_url + "/escalatielog-audit-webui.html"]


def download_csv(page):
    with page.expect_download() as info:
        page.get_by_role("button", name="Medewerkers CSV", exact=True).click()
    download = info.value
    assert download.suggested_filename.endswith("_medewerkers.csv")
    data = download.path().read_bytes()
    assert data.startswith(b"\xef\xbb\xbf")
    return list(csv.reader(io.StringIO(data.decode("utf-8-sig")), delimiter=";"))


def table_values(page):
    return page.locator("#employeesTable tr").evaluate_all(
        "rows => rows.map(row=>[...row.cells].map(cell=>"
        "cell.querySelector('button')?.childNodes[0].textContent || cell.textContent))"
    )


def test_employee_csv__matches_table_filters_sort_and_pending_search(page):
    original = page.evaluate("JSON.stringify(state.result.employees)")
    assert download_csv(page) == table_values(page)
    page.locator('#employeesTable [data-filter-col="Team"]').select_option("Team 1")
    page.locator('#employeesTable [data-filter-col="Deskundigheid"]').select_option("Zorg 0")
    page.get_by_role("button", name="Sorteer op Medewerker", exact=True).click()
    page.get_by_role("button", name="Sorteer op Medewerker", exact=True).click()
    page.locator("#employeesTable .table-search").fill("medewerker 1")
    # Trigger download in the same task as the input event, before the debounce fires.
    with page.expect_download() as info:
        page.evaluate("""() => {
          document.querySelector('#employeesTable .table-search').dispatchEvent(new Event('input'));
          document.querySelector('#employeesCsvBtn').click();
        }""")
    rows = list(
        csv.reader(io.StringIO(info.value.path().read_text(encoding="utf-8-sig")), delimiter=";")
    )
    assert rows == table_values(page)
    assert [row[0] for row in rows[1:]] == ["Fictieve medewerker 13", "Fictieve medewerker 1"]
    assert "Excel-rij" not in rows[0] and "__key" not in rows[0]
    assert page.evaluate("JSON.stringify(state.result.employees)") == original


def test_employee_csv__empty_filter_preserves_headers(page):
    headers = table_values(page)[0]
    page.locator("#employeesTable .table-search").fill("bestaat niet")
    assert download_csv(page) == [headers]
    expect(page.locator("#employeesTable .count-label")).to_have_text("0 van 14")
    page.evaluate("loadEmployees(0)")
    assert download_csv(page) == [headers]


def test_employee_csv__includes_rows_beyond_render_limit_and_resets_after_analysis(page):
    page.evaluate("loadEmployees(620)")
    rows = download_csv(page)
    assert len(rows) == 621
    assert page.locator("#employeesTable tr[data-row-index]").count() == 500
    page.locator("#employeesTable .table-search").fill("medewerker 619")
    assert len(download_csv(page)) == 2
    page.evaluate("loadEmployees(3)")
    assert len(download_csv(page)) == 4


def test_employee_csv__uses_existing_csv_escaping(page):
    page.evaluate(
        """() => {
          state.result.employees[0].Medewerker='=SOM(1;2)';
          state.result.employees[0].Team='Team "A";\\nTweede regel';
          renderTables(state.result);
        }"""
    )
    rows = download_csv(page)
    assert rows[1][0] == "'=SOM(1;2)"
    assert rows[1][1] == 'Team "A";\nTweede regel'


def test_active_day_rate_uses_decimal_comma_in_tables_only(page):
    page.evaluate(
        """() => {
          const values = [1.18, 1.2, 1.09, '', 0, 10.1];
          ['employees', 'peers'].forEach(key => {
            state.result[key].forEach((row, i) => { row[PEER_DAY_RATE] = values[i] ?? ''; });
          });
          renderTables(state.result);
          renderDeepDive(state.result);
        }"""
    )
    header = "Escalaties per actieve dag"
    expected = ["1,18", "1,2", "1,09", "", "0", "10,1"]
    for table, view in [("#employeesTable", "employees"), ("#peerTable", "deepdive")]:
        page.locator(f'.tab[data-view="{view}"]').click()
        grid = page.locator(table)
        column = grid.locator("thead th").evaluate_all(
            "(headers, col) => headers.findIndex(th => th.dataset.col === col)", header
        )
        cells = grid.locator(f"tbody tr td:nth-child({column + 1})")
        assert cells.all_text_contents()[:6] == expected
        grid.get_by_role("button", name=f"Sorteer op {header}", exact=True).click()
        assert [v for v in cells.all_text_contents() if v] == ["0", "1,09", "1,18", "1,2", "10,1"]

    page.locator('.tab[data-view="employees"]').click()
    headers, *rows = download_csv(page)
    raw = [row[headers.index(header)] for row in rows if row[headers.index(header)]]
    assert raw == ["0", "1.09", "1.18", "1.2", "10.1"]
