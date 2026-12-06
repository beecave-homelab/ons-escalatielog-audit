# Shared cache locations used by setup and by the test checklist.
# Source after REPO_ROOT is set; never overwrite explicit caller overrides.
export PATH="${REPO_ROOT}/.uv-bootstrap:${PATH}"
export UV_CACHE_DIR="${UV_CACHE_DIR:-${REPO_ROOT}/.cache-tooling/uv}"
export PLAYWRIGHT_BROWSERS_PATH="${PLAYWRIGHT_BROWSERS_PATH:-${REPO_ROOT}/.cache-tooling/playwright}"
