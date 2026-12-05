"""Visual data-interpretation regressions for the WebUI (#130)."""

from __future__ import annotations

import pytest
from browser_documents import navigate
from playwright.sync_api import expect, sync_playwright
from test_report_layout import ROOT, STANDARD_FIXTURE, launch_browser

WEBUI = ROOT / "escalatielog-audit-webui.html"


@pytest.fixture
def analyzed_page():
    """Load the WebUI and run the standard synthetic reference analysis."""
    with sync_playwright() as playwright:
        browser = launch_browser(playwright)
        page = browser.new_page(viewport={"width": 1440, "height": 900})
        errors: list[str] = []
        page.on("pageerror", lambda error: errors.append(str(error)))
        navigate(page, WEBUI)
        page.locator("#fileInput").set_input_files(STANDARD_FIXTURE)
        page.locator("#analyzeBtn").click()
        page.locator("#workspace.show").wait_for(timeout=30_000)
        yield page
        browser.close()
        assert not errors, f"Onverwachte paginafouten: {errors}"


def _rgb_channels(value: str) -> tuple[float, float, float]:
    """Parse a computed rgb() color into channel values."""
    parts = value.removeprefix("rgb(").removesuffix(")").split(",")
    assert len(parts) == 3, f"Onverwachte kleurnotatie: {value}"
    return (
        float(parts[0].strip()) / 255,
        float(parts[1].strip()) / 255,
        float(parts[2].strip()) / 255,
    )


def _relative_luminance(color: str) -> float:
    """Calculate the WCAG relative luminance of an opaque rgb() color."""

    def channel(value: float) -> float:
        return value / 12.92 if value <= 0.04045 else ((value + 0.055) / 1.055) ** 2.4

    red, green, blue = map(channel, _rgb_channels(color))
    return 0.2126 * red + 0.7152 * green + 0.0722 * blue


def _contrast_ratio(foreground: str, background: str) -> float:
    """Calculate the WCAG contrast ratio between two opaque rgb() colors."""
    first, second = sorted(
        (_relative_luminance(foreground), _relative_luminance(background)),
        reverse=True,
    )
    return (first + 0.05) / (second + 0.05)


def test_scatter__groups_overlaps_uses_integer_ticks_diagonal_and_legend(analyzed_page) -> None:
    """Overlapping employees merge into counted bubbles with combined drilldown."""
    page = analyzed_page
    stats = page.evaluate(
        """() => {
          const dots = [...document.querySelectorAll('#employeeScatter .scatter-dot')];
          const clusters = dots.filter(d => d.classList.contains('cluster'));
          const ticks = [...document.querySelectorAll('#employeeScatter .scatter-tick')]
            .map(t => t.textContent.trim());
          const legend = document.querySelector('.scatter-legend')?.textContent || '';
          const diag = document.querySelector('#employeeScatter .scatter-diag line');
          return {
            dotCount: dots.length,
            clusterCount: clusters.length,
            firstClusterText: clusters[0]?.textContent.trim() || '',
            ticks,
            hasDiag: Boolean(diag),
            legend,
          };
        }"""
    )
    assert stats["clusterCount"] > 0, "Overlappende medewerkers zijn niet gegroepeerd."
    assert int(stats["firstClusterText"]) > 1
    assert all("," not in tick and "." not in tick for tick in stats["ticks"]), (
        f"Aslabels moeten gehele getallen zijn: {stats['ticks']}"
    )
    assert stats["hasDiag"], "De referentielijn op y = x ontbreekt."
    assert "Geen aandachtspunt" in stats["legend"]
    assert "meer escalaties dan herkenbare unieke cliënten" in stats["legend"]
    assert "locaties of ontbrekend cliënt-ID" in stats["legend"]

    # Clicking a clustered bubble opens all combined employee source rows.
    cluster = page.locator("#employeeScatter .scatter-dot.cluster").first
    expected_employees = int(cluster.text_content().strip())
    cluster.click()
    page.locator("#drillOverlay.show").wait_for()
    assert page.evaluate("state.drilldown.rows.length") >= expected_employees
    page.locator("#drillCloseBtn").click()


def test_heatmap_and_time_bars__show_values_legend_and_night_window(analyzed_page) -> None:
    """Heatmap cells stay readable, display a legend and highlight night hours."""
    page = analyzed_page
    heat = page.evaluate(
        """() => {
          const cells = [...document.querySelectorAll('#timeHeatmap .heat-cell:not(.zero)')];
          const transparent = cells.filter(c => getComputedStyle(c).color === 'rgba(0, 0, 0, 0)');
          const nightHours = [...document.querySelectorAll('#timeHeatmap .heat-hour.night')]
            .map(el => el.textContent.trim());
          const legend = document.querySelector('.heat-legend')?.textContent || '';
          const swatches = Object.fromEntries([...document.querySelectorAll(
            '.heat-legend .legend-swatch[class*=" l"]'
          )].map(el => [
            [...el.classList].find(cls => /^l\\d$/.test(cls)),
            {
              foreground: getComputedStyle(el).color,
              background: getComputedStyle(el).backgroundColor,
            },
          ]));
          return {
            nonZero: cells.length,
            transparentCount: transparent.length,
            nightHours,
            legend,
            swatches,
          };
        }"""
    )
    assert heat["nonZero"] == 168
    assert heat["transparentCount"] == 0, "Niet-nulcellen in de heatmap mogen niet verborgen zijn."
    assert heat["nightHours"] == ["00", "01", "02", "03", "04", "05", "23"]
    assert "Volume:" in heat["legend"]
    assert "Nachtvenster 23:00\u201306:00" in heat["legend"]
    assert set(heat["swatches"]) == {"l1", "l2", "l3", "l4", "l5"}
    for level, colors in heat["swatches"].items():
        ratio = _contrast_ratio(colors["foreground"], colors["background"])
        assert ratio >= 4.5, (
            f"Heatmapniveau {level} heeft onvoldoende WCAG AA-contrast: {ratio:.2f}:1."
        )

    page.locator('.tab[data-view="time"]').click()
    night_bars = page.evaluate(
        """() => [...document.querySelectorAll('#timeChart1 .bar-row.is-night .bar-label')]
          .map(el => el.textContent.trim())"""
    )
    assert night_bars == ["00:00", "01:00", "02:00", "03:00", "04:00", "05:00", "23:00"]


def test_overview__compact_upload_bar_priority_labels_and_untruncated_bars(analyzed_page) -> None:
    """Post-analysis header shrinks, priority names are explicit and reason bars do not clip."""
    page = analyzed_page
    metrics = page.evaluate(
        """() => ({
          hasClass: document.querySelector('.app')?.classList.contains('has-analysis'),
          uploadHeight: Math.round(
            document.querySelector('.upload-card').getBoundingClientRect().height
          ),
          priorityText: document.querySelector('#priorityStrip').textContent,
          themeText: document.querySelector('#signalCategories').textContent,
          clippedReasons: [...document.querySelectorAll('#chartReasons .bar-label')]
            .filter(el => el.scrollWidth > el.clientWidth + 1).length,
          findingPriorityPills: document.querySelectorAll('#findingList .pill.high').length,
        })"""
    )
    assert metrics["hasClass"] is True
    assert metrics["uploadHeight"] < 140, (
        f"De uploadbalk na analyse is te hoog: {metrics['uploadHeight']} px."
    )
    for label in ("Hoog", "Midden", "Basis"):
        assert label in metrics["priorityText"], f"Prioriteitslabel {label} ontbreekt."
    assert "%" in metrics["themeText"]
    assert metrics["clippedReasons"] == 0, "Redenlabels in de balkgrafiek worden nog afgekapt."
    assert metrics["findingPriorityPills"] > 0


def test_tables__sticky_first_column_reordered_views_pills_and_quality_filter(
    analyzed_page,
) -> None:
    """Key interpretation columns lead wide tables while CSV columns remain unchanged."""
    page = analyzed_page

    # Aandachtspunten: guidance side-by-side and Signals visible early.
    page.locator('.tab[data-view="attention"]').click()
    att = page.evaluate(
        """() => {
          const headers = [...document.querySelectorAll('#attentionTable th')]
            .map(th => th.dataset.col);
          const sticky = getComputedStyle(
            document.querySelector('#attentionTable th:first-child')
          ).position;
          const numAlign = getComputedStyle(
            document.querySelector('#attentionTable td.num')
          ).textAlign;
          const filters = [...document.querySelectorAll(
            '#attentionTable .column-filter option:first-child'
          )].map(o => o.textContent.trim());
          const csvCols = Object.keys(attentionRows(state.result.attention)[0]).length;
          const pBox = document.querySelector('#priorityGuidance').getBoundingClientRect();
          const aBox = document.querySelector('#activationGuidance').getBoundingClientRect();
          return {
            headers,
            sticky,
            numAlign,
            filters,
            csvCols,
            sideBySide: Math.abs(pBox.top - aBox.top) <= 2 && pBox.left < aBox.left,
          };
        }"""
    )
    assert att["headers"][:5] == [
        "Excel-rij",
        "Controleprioriteit",
        "Signalen",
        "Medewerker",
        "Cliënt/doel",
    ]
    assert att["sticky"] == "sticky"
    assert att["numAlign"] == "right"
    assert att["filters"] == [
        "Alle prioriteiten",
        "Alle teams",
        "Alle deskundigheden",
        "Alle doeltypen",
    ]
    assert att["csvCols"] == 16
    assert att["sideBySide"], "Uitlegblokken op Aandachtspunten staan niet naast elkaar."

    # Peeranalyse: ratio columns visible near the front.
    page.locator('.tab[data-view="deepdive"]').click()
    peer_headers = page.evaluate(
        "() => [...document.querySelectorAll('#peerTable th')].map(th => th.dataset.col)"
    )
    assert peer_headers[:7] == [
        "Medewerker",
        "Team",
        "Deskundigheid",
        "Escalaties",
        "Unieke cliënten",
        "Ratio volume / team+deskundigheid",
        "Ratio volume / team",
    ]

    # Auditlogica: status rendered as pill.
    page.locator('.tab[data-view="logic"]').click()
    assert page.locator("#logicTable tbody .pill").count() > 0

    # Datakwaliteit: Type issue filter works and preserves drilldown.
    page.locator('.tab[data-view="quality"]').click()
    type_filter = page.locator('#qualityTable select[data-filter-col="Type issue"]')
    expect(type_filter).to_be_visible()
    assert type_filter.locator("option").first.text_content() == "Alle issuetypen"
    type_filter.select_option("Tijd/duur")
    expect(page.locator("#qualityTable tbody tr")).to_have_count(1)
    page.locator("#qualityTable tbody tr").first.click()
    page.locator("#drillOverlay.show").wait_for()
    page.locator("#drillCloseBtn").click()


def test_drilldown__single_row_shows_card_and_hides_empty_filters(analyzed_page) -> None:
    """Single-row drilldowns render a readable detail card without empty dropdowns."""
    page = analyzed_page
    page.locator('.tab[data-view="attention"]').click()
    page.locator("#attentionTable tbody tr").first.click()
    page.locator("#drillOverlay.show").wait_for()
    expect(page.locator("#drillBody .drill-card")).to_have_count(1)
    expect(page.locator("#drillBody .drill-filters")).to_be_hidden()
    page.locator("#drillCloseBtn").click()

    # Multi-row drilldown shows filters and omits summary cards.
    page.locator('.tab[data-view="teams"]').click()
    page.locator("#teamsTable tbody tr").first.click()
    page.locator("#drillOverlay.show").wait_for()
    expect(page.locator("#drillBody .drill-card")).to_have_count(0)
    expect(page.locator("#drillBody .drill-filters")).to_be_visible()
    page.locator("#drillCloseBtn").click()


def test_drilldown__cards_follow_active_filters_and_hide_when_empty(analyzed_page) -> None:
    """Two-row drilldown cards update with search and column filters and hide at zero matches."""
    page = analyzed_page
    page.evaluate(
        """() => {
          openDrilldown('Twee regels', [
            {sourceRow: 10, userName: 'Medewerker Een', employeeTeam: 'Team Noord',
             expertise: 'Begeleiding', targetType: 'Cliënt', targetName: 'Cliënt A',
             targetId: 'C1', reason: 'Reden een', durationRaw: '60',
             startedRaw: '01-05-2026, 08:00:00', activatedRaw: '01-05-2026, 08:01:00',
             signals: ['NACHT']},
            {sourceRow: 11, userName: 'Medewerker Twee', employeeTeam: 'Team Zuid',
             expertise: 'Verpleging', targetType: 'Locatie', targetName: 'Locatie B',
             targetId: 'L1', reason: 'Reden twee', durationRaw: '120',
             startedRaw: '01-05-2026, 09:00:00', activatedRaw: '01-05-2026, 09:01:00',
             signals: []},
          ]);
        }"""
    )
    page.locator("#drillOverlay.show").wait_for()
    expect(page.locator("#drillBody .drill-filters")).to_be_visible()
    expect(page.locator("#drillBody .drill-cards")).to_be_visible()
    expect(page.locator("#drillBody .drill-card")).to_have_count(2)

    team = page.get_by_role("combobox", name="Filter op Medewerkersteam")
    team.select_option("Team Noord")
    expect(page.locator("#drillBody .drill-card")).to_have_count(1)
    expect(page.locator("#drillBody .drill-card").first).to_contain_text("Excel-rij 10")
    expect(page.locator("#drillBody .drill-count")).to_have_text("1 van 2")

    page.get_by_role("textbox", name="Zoek bronregels").fill("bestaat-niet")
    expect(page.locator("#drillBody .drill-card")).to_have_count(0)
    expect(page.locator("#drillBody .drill-cards")).to_be_hidden()
    expect(page.locator("#drillBody .drill-count")).to_have_text("0 van 2")

    page.get_by_role("textbox", name="Zoek bronregels").fill("")
    team.select_option("")
    expect(page.locator("#drillBody .drill-cards")).to_be_visible()
    expect(page.locator("#drillBody .drill-card")).to_have_count(2)
    page.locator("#drillCloseBtn").click()


def test_status__errors_stay_visible_in_compact_bar_and_recover(analyzed_page) -> None:
    """Post-analysis errors remain readable in #status and collapse again after recovery (#132)."""
    page = analyzed_page
    initial = page.evaluate(
        """() => {
          const r = document.querySelector('#status').getBoundingClientRect();
          const card = document.querySelector('.upload-card').getBoundingClientRect();
          return {w: r.width, h: r.height, cardH: card.height};
        }"""
    )
    assert initial["w"] <= 1 and initial["h"] <= 1
    assert initial["cardH"] < 140

    # Simulate a failed dashboard PNG export after a successful analysis.
    page.evaluate(
        """() => {
          window.__origToBlob = HTMLCanvasElement.prototype.toBlob;
          HTMLCanvasElement.prototype.toBlob = cb => cb(null);
        }"""
    )
    try:
        page.locator("#pngBtn").click()
        expect(page.locator("#status")).to_have_class("status error")
        expect(page.locator("#status")).to_contain_text("Dashboard als PNG is mislukt")
        for width in (1440, 390):
            page.set_viewport_size({"width": width, "height": 900})
            box = page.locator("#status").bounding_box()
            assert box is not None and box["width"] > 100 and box["height"] >= 14, (
                f"Foutmelding in #status is niet leesbaar op {width}px: {box}"
            )
            assert page.evaluate("document.documentElement.scrollWidth <= innerWidth"), (
                f"Horizontale overflow door foutmelding in bestandsbalk op {width}px."
            )
    finally:
        page.evaluate("() => { HTMLCanvasElement.prototype.toBlob = window.__origToBlob; }")

    # Recovery restores the compact status clipping while keeping screen-reader announcements.
    page.set_viewport_size({"width": 1440, "height": 900})
    page.evaluate("setStatus('Hersteld.', 'ok')")
    recovered = page.evaluate(
        """() => {
          const el = document.querySelector('#status'), r = el.getBoundingClientRect();
          const card = document.querySelector('.upload-card').getBoundingClientRect();
          return {
            w: r.width,
            h: r.height,
            cardH: card.height,
            role: el.getAttribute('role'),
            live: el.getAttribute('aria-live'),
          };
        }"""
    )
    assert recovered["w"] <= 1 and recovered["h"] <= 1
    assert recovered["cardH"] < 140
    assert recovered["role"] == "status" and recovered["live"] == "polite"


def test_responsive__no_horizontal_overflow_at_390(analyzed_page) -> None:
    """Updated overview, attention, time and quality views stay inside 390px."""
    page = analyzed_page
    page.set_viewport_size({"width": 390, "height": 844})
    for view in ("overview", "attention", "time", "deepdive", "quality"):
        page.locator(f'.tab[data-view="{view}"]').click()
        assert page.evaluate("document.documentElement.scrollWidth <= innerWidth"), (
            f"Horizontale overflow op 390px in tabblad {view}."
        )
