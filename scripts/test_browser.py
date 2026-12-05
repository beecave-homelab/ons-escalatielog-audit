"""Select and launch the shared, isolated Playwright test browser."""

import os
import platform
import sys
from pathlib import Path

from playwright.sync_api import Browser, Error, Playwright, sync_playwright

OVERRIDE = "PLAYWRIGHT_CHROMIUM_EXECUTABLE"
BROWSER_CACHE = "PLAYWRIGHT_BROWSERS_PATH"
LOCAL_CACHE = Path(__file__).resolve().parents[1] / ".cache-tooling" / "playwright"


def configure_browser_cache(cache: Path) -> None:
    """Let direct callers find the browser installed by repository setup."""
    if any(candidate.is_dir() for candidate in cache.glob("chromium_headless_shell-*")):
        os.environ.setdefault(BROWSER_CACHE, str(cache))


# Playwright reads the environment when its driver is started, before launch_browser.
configure_browser_cache(LOCAL_CACHE)


class BrowserSetupError(RuntimeError):
    """Report a developer environment error without falling back to another browser."""


def select_executable() -> Path | None:
    """Return a validated explicit override, or let Playwright use its pinned shell."""
    executable = os.environ.get(OVERRIDE)
    if executable is None:
        return None

    path = Path(executable).expanduser().resolve()
    if not executable.strip() or not path.is_file() or not os.access(path, os.X_OK):
        raise BrowserSetupError(
            f"{OVERRIDE} wijst niet naar een uitvoerbaar browserbestand: {executable!r}. "
            "Verwijder de override of geef het volledige pad naar de testbrowser op."
        )
    if platform.system() == "Darwin" and path.name not in {
        "chrome-headless-shell",
        "headless_shell",
    }:
        raise BrowserSetupError(
            f"{OVERRIDE} moet op macOS naar een aparte Chromium Headless Shell wijzen; "
            "persoonlijke Chrome- en Edge-installaties worden niet gebruikt."
        )
    return path


def launch_browser(playwright: Playwright) -> Browser:
    """Launch exactly the configured test browser in headless mode."""
    executable = select_executable()
    try:
        if executable is not None:
            return playwright.chromium.launch(executable_path=executable, headless=True)
        return playwright.chromium.launch(headless=True)
    except Error as error:
        browser = (
            str(executable) if executable is not None else "Playwright Chromium Headless Shell"
        )
        raise BrowserSetupError(
            f"Testbrowser kan niet headless starten: {browser}. "
            "Voer scripts/install-dependencies.sh opnieuw uit en controleer bibliotheken, "
            f"rechten en sandboxbeleid. Playwright: {error.message}"
        ) from error


def main() -> int:
    """Probe a real start and print the selection for the shared checklist."""
    try:
        with sync_playwright() as playwright:
            browser = launch_browser(playwright)
            try:
                page = browser.new_page()
                page.goto("about:blank")
            finally:
                browser.close()
        executable = select_executable()
    except (BrowserSetupError, Error) as error:
        print(f"[testbrowser] Fout: {error}", file=sys.stderr)
        return 2
    print(executable if executable is not None else "")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
