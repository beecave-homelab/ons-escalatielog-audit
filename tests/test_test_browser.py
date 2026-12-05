"""Regression cases for reproducible and isolated Chromium selection."""

import os
from unittest.mock import Mock

import pytest
from playwright.sync_api import Error

from scripts import test_browser


@pytest.fixture(autouse=True)
def clear_override(monkeypatch):
    monkeypatch.delenv(test_browser.OVERRIDE, raising=False)


def test_managed_headless_browser_does_not_try_personal_channels(monkeypatch):
    monkeypatch.setattr(test_browser.platform, "system", lambda: "Darwin")
    playwright = Mock()
    browser = test_browser.launch_browser(playwright)
    assert browser is playwright.chromium.launch.return_value
    playwright.chromium.launch.assert_called_once_with(headless=True)


def test_an_invalid_explicit_path_does_not_fall_back(tmp_path, monkeypatch):
    missing = tmp_path / "ontbrekende-browser"
    monkeypatch.setenv(test_browser.OVERRIDE, str(missing))
    playwright = Mock()
    with pytest.raises(test_browser.BrowserSetupError, match="niet naar een uitvoerbaar"):
        test_browser.launch_browser(playwright)
    playwright.chromium.launch.assert_not_called()


def test_override_is_absolute_and_launches_only_that_executable(tmp_path, monkeypatch):
    browser = tmp_path / "chrome-headless-shell"
    browser.touch(mode=0o755)
    monkeypatch.chdir(tmp_path)
    monkeypatch.setenv(test_browser.OVERRIDE, browser.name)
    monkeypatch.setattr(test_browser.platform, "system", lambda: "Darwin")
    playwright = Mock()
    test_browser.launch_browser(playwright)
    playwright.chromium.launch.assert_called_once_with(executable_path=browser, headless=True)


def test_macos_rejects_personal_chrome_and_edge_paths(tmp_path, monkeypatch):
    monkeypatch.setattr(test_browser.platform, "system", lambda: "Darwin")
    for browser_name in ("Google Chrome", "Microsoft Edge"):
        browser = tmp_path / browser_name
        browser.touch(mode=0o755)
        monkeypatch.setenv(test_browser.OVERRIDE, str(browser))
        with pytest.raises(test_browser.BrowserSetupError, match="aparte Chromium Headless Shell"):
            test_browser.select_executable()


@pytest.mark.parametrize("with_override", [False, True])
def test_launch_failure_reports_environment_and_does_not_fall_back(
    tmp_path, monkeypatch, with_override
):
    playwright = Mock()
    playwright.chromium.launch.side_effect = Error("vereiste bibliotheken ontbreken")
    browser = tmp_path / "chrome-headless-shell"
    if with_override:
        browser.touch(mode=0o755)
        monkeypatch.setenv(test_browser.OVERRIDE, str(browser))
    with pytest.raises(test_browser.BrowserSetupError) as error:
        test_browser.launch_browser(playwright)
    message = str(error.value)
    assert ("Playwright Chromium Headless Shell" if not with_override else str(browser)) in message
    assert "rechten en sandboxbeleid" in message
    assert "vereiste bibliotheken ontbreken" in message
    assert playwright.chromium.launch.call_count == 1


def test_direct_browser_callers_find_setup_cache_without_overriding_explicit_path(
    tmp_path, monkeypatch
):
    monkeypatch.setenv(test_browser.BROWSER_CACHE, "prior")
    monkeypatch.delenv(test_browser.BROWSER_CACHE)
    test_browser.configure_browser_cache(tmp_path)
    assert test_browser.BROWSER_CACHE not in os.environ

    (tmp_path / "chromium_headless_shell-1234").mkdir()
    test_browser.configure_browser_cache(tmp_path)
    assert os.environ[test_browser.BROWSER_CACHE] == str(tmp_path)

    override = tmp_path / "custom"
    monkeypatch.setenv(test_browser.BROWSER_CACHE, str(override))
    test_browser.configure_browser_cache(tmp_path)
    assert os.environ[test_browser.BROWSER_CACHE] == str(override)
