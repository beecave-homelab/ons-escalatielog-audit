#!/bin/bash
set -euo pipefail

# Script Description: Prepare the development environment on macOS and Linux.
# Author: beecave-homelab
# Version: 0.3.0
# License: MIT
# Creation Date: 20/09/2026
# Last Modified: 05/12/2026
# Usage: scripts/install-dependencies.sh [OPTIONS]

readonly SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
readonly REPO_ROOT="$(cd "${SCRIPT_DIR}/.." && pwd)"
readonly UV_VERSION="0.12.23"

skip_browser=false
run_checks=false
install_system_deps=false

show_help() {
  cat <<EOF
Gebruik: ${0} [OPTIES]

Richt de ontwikkelomgeving in op macOS en Linux (ook Codex Cloud). Vereist
Bash, Git, een beschikbare Python-installatie en curl als uv ontbreekt.
Het script gebruikt een aanwezige uv, of installeert uv ${UV_VERSION} in de
checkout. Het gebruikt uv.lock en een aparte Playwright Chromium-testbrowser.

Opties:
  --check              Voer na installatie alle repositorycontroles uit.
  --skip-browser       Installeer geen browser.
  --with-system-deps   Installeer op Linux ook de Chromium-systeembibliotheken
                       via Playwright (kan beheerdersrechten vragen).
  -h, --help           Toon deze hulptekst.

Overrides:
  UV_CACHE_DIR                      uv-cache
  PLAYWRIGHT_BROWSERS_PATH           cache voor Playwright-binaries
  PLAYWRIGHT_CHROMIUM_EXECUTABLE     expliciet pad naar een aparte testbrowser

Gebruik op Linux --with-system-deps als Chromium meldt dat bibliotheken
ontbreken. Gebruik op macOS geen persoonlijke Chrome of Edge als testbrowser.
EOF
}

log() {
  printf '[setup] %s\n' "$*"
}

error_exit() {
  printf '[setup] Fout: %s\n' "$*" >&2
  exit 1
}

install_uv() {
  local local_uv="${REPO_ROOT}/.uv-bootstrap"
  if ! command -v uv >/dev/null 2>&1; then
    command -v curl >/dev/null 2>&1 || error_exit "curl ontbreekt; installeer curl of uv."
    log "Installeer uv ${UV_VERSION} voor deze checkout."
    curl -LsSf "https://astral.sh/uv/${UV_VERSION}/install.sh" |
      env UV_UNMANAGED_INSTALL="${local_uv}" sh
  fi
  local installed actual
  installed="$(uv --version)"
  actual="${installed#uv }"
  actual="${actual%% *}"
  log "Gebruikt ${installed}."
  if [[ "${actual}" != "${UV_VERSION}" ]]; then
    log "CI gebruikt uv ${UV_VERSION}; deze checkout blijft uv.lock met --locked gebruiken."
  fi
}

install_browser() {
  if [[ ${PLAYWRIGHT_CHROMIUM_EXECUTABLE+x} ]]; then
    log "Gebruik de expliciet ingestelde testbrowser; geen browserdownload."
    if [[ "${install_system_deps}" == true ]]; then
      uv run --locked playwright install-deps chromium
    fi
  elif [[ "${install_system_deps}" == true ]]; then
    uv run --locked playwright install chromium --only-shell --with-deps
  else
    uv run --locked playwright install chromium --only-shell
  fi
  uv run --locked python scripts/test_browser.py >/dev/null
}

main() {
  while [[ $# -gt 0 ]]; do
    case "$1" in
      --check) run_checks=true ;;
      --skip-browser) skip_browser=true ;;
      --with-system-deps) install_system_deps=true ;;
      -h|--help) show_help; exit 0 ;;
      *) error_exit "Onbekende optie: $1" ;;
    esac
    shift
  done

  case "$(uname -s)" in
    Darwin)
      [[ "${install_system_deps}" == false ]] ||
        error_exit "--with-system-deps wordt alleen op Linux ondersteund."
      ;;
    Linux) ;;
    *) error_exit "Dit platform wordt niet ondersteund; gebruik macOS of Linux." ;;
  esac
  [[ "${skip_browser}" != true || "${install_system_deps}" != true ]] ||
    error_exit "Combineer --skip-browser niet met --with-system-deps."
  command -v git >/dev/null 2>&1 || error_exit "Git ontbreekt; installeer Git."

  cd "${REPO_ROOT}"
  source "${SCRIPT_DIR}/development-env.sh"
  install_uv
  log "Synchroniseer de vastgezette ontwikkelafhankelijkheden."
  uv sync --locked

  if [[ "$(git config --local --get core.hooksPath || true)" != ".githooks" ]]; then
    git config --local core.hooksPath .githooks
    log "Git-hooks geactiveerd: core.hooksPath=.githooks"
  fi
  if [[ "${skip_browser}" == false ]]; then
    install_browser
  else
    log "Browserinstallatie overgeslagen."
  fi
  if [[ "${run_checks}" == true ]]; then
    scripts/run-checks.sh
  fi
  log "Ontwikkelomgeving is gereed."
}

main "$@"
