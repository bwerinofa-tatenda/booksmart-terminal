#!/usr/bin/env bash
set -Eeuo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
REPO_ROOT="$(cd "${SCRIPT_DIR}/../../.." && pwd)"
ENV_FILE="${STAGING_ENV_FILE:-${REPO_ROOT}/.env}"
MODE="${1:-quick}"

log() {
  printf '[deploy-checks] %s\n' "$*"
}

warn() {
  printf '[deploy-checks] WARNING: %s\n' "$*" >&2
}

fail() {
  printf '[deploy-checks] ERROR: %s\n' "$*" >&2
  exit 1
}

require_cmd() {
  command -v "$1" >/dev/null 2>&1 || fail "Missing required command: $1"
}

env_value() {
  local key="$1"
  local line
  line="$(grep -E "^[[:space:]]*${key}=" "$ENV_FILE" | tail -n 1 || true)"
  printf '%s' "${line#*=}"
}

require_var() {
  local key="$1"
  local value
  value="$(env_value "$key")"
  [[ -n "$value" ]] || fail "Required env var missing in ${ENV_FILE}: ${key}"
}

require_any_var() {
  local found=""
  local key
  for key in "$@"; do
    if [[ -n "$(env_value "$key")" ]]; then
      found="yes"
      break
    fi
  done
  [[ -n "$found" ]] || fail "At least one of these env vars must be set in ${ENV_FILE}: $*"
}

warn_if_any_var_missing() {
  local key
  for key in "$@"; do
    if [[ -z "$(env_value "$key")" ]]; then
      warn "Optional env var missing in ${ENV_FILE}: ${key}"
    fi
  done
}

warn_if_all_missing() {
  local key
  for key in "$@"; do
    if [[ -n "$(env_value "$key")" ]]; then
      return
    fi
  done
  warn "None of these optional env vars are set in ${ENV_FILE}: $*"
}

warn_on_inline_env_comments() {
  if grep -Eq '^[[:space:]]*[A-Za-z_][A-Za-z0-9_]*=.*[[:space:]]+#' "$ENV_FILE"; then
    warn "Inline comments detected in ${ENV_FILE}; docker compose can parse the comment text as part of the value"
  fi
}

check_python_version() {
  python - <<'PY'
import sys
if sys.version_info < (3, 11):
    raise SystemExit('Python 3.11+ is required')
PY
}

run_backend_checks() {
  log "Running backend lint"
  python -m ruff check src tests

  log "Running backend compile check"
  python -m compileall src/booksmart >/dev/null

  if [[ "$MODE" == "full" || "$MODE" == "--full" ]]; then
    log "Running full backend test suite"
    python -m pytest tests -q
  else
    log "Running fast backend confidence suite"
    python -m pytest tests/test_config_env_aliases.py tests/e2e/test_websocket_contracts.py -q
  fi
}

run_client_checks() {
  if [[ ! -f "${REPO_ROOT}/client/package.json" ]]; then
    warn "client/package.json not found; skipping frontend checks"
    return
  fi

  log "Running client lint, test, and build"
  (
    cd "${REPO_ROOT}/client"
    npm run lint
    npm run test
    npm run build
  )
}

validate_env_file() {
  [[ -f "$ENV_FILE" ]] || fail "Env file not found: ${ENV_FILE}"

  warn_on_inline_env_comments

  require_var DATA_ROOT
  require_var DATABASE_URL
  require_var SQLITE_PATH
  require_var FEED_MODE
  require_var OPTIONS_PROVIDER
  warn_if_any_var_missing WS_PORT LOG_LEVEL LOG_FORMAT

  local feed_mode
  feed_mode="$(env_value FEED_MODE)"
  if [[ "$feed_mode" == "nats" ]]; then
    require_var NATS_URL
    require_var NATS_INSTRUMENTS
    require_var RITHMIC_USER
    require_var RITHMIC_PASSWORD
    require_var RITHMIC_SYSTEM
    require_var RITHMIC_GATEWAY
    require_var RITHMIC_INSTRUMENTS
  fi

  local options_provider
  options_provider="$(env_value OPTIONS_PROVIDER)"
  if [[ "$options_provider" == "rithmic" ]]; then
    require_any_var OPTIONS_RITHMIC_UNDERLYING RITHMIC_UNDERLYING
    require_var RITHMIC_OPTIONS_UNDERLYING_CONTRACT
  fi
  if [[ "$options_provider" == "oic" ]]; then
    if [[ -z "$(env_value OIC_BEARER_TOKEN)" && -z "$(env_value OPTIONS_BEARER_TOKEN)" && -z "$(env_value IVOL_BEARER_TOKEN)" ]]; then
      require_any_var OIC_EMAIL OPTIONS_OIC_EMAIL
      require_any_var OIC_PASSWORD OPTIONS_OIC_PASSWORD
    fi
  fi

  if [[ -n "$(env_value TELEGRAM_BOT_TOKEN)" ]]; then
    warn_if_any_var_missing TELEGRAM_GROUP_ID
  else
    warn "TELEGRAM_BOT_TOKEN is not set; Telegram delivery will be disabled"
  fi

  warn_if_all_missing ANTHROPIC_API_KEY AI_ANTHROPIC_API_KEY DEEPSEEK_API_KEY AI_DEEPSEEK_API_KEY GROK_API_KEY AI_GROK_API_KEY GEMINI_API_KEY AI_GEMINI_API_KEY OPENROUTER_API_KEY AI_OPENROUTER_API_KEY
}

main() {
  [[ "$MODE" == "quick" || "$MODE" == "full" || "$MODE" == "--full" ]] || fail "Usage: pre-deploy-checks.sh [quick|full|--full]"

  require_cmd git
  require_cmd python
  require_cmd docker
  require_cmd npm

  check_python_version
  validate_env_file

  log "Validating Docker Compose configuration"
  (
    cd "$REPO_ROOT"
    docker compose config -q
  )

  if [[ -n "$(git -C "$REPO_ROOT" status --porcelain)" ]]; then
    warn "Working tree is not clean"
  fi

  (
    cd "$REPO_ROOT"
    run_backend_checks
    run_client_checks
  )

  log "Pre-deploy checks passed"
}

main "$@"
