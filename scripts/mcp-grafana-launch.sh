#!/usr/bin/env bash
#
# Launcher für den Grafana-MCP-Server.
# Liest Zugangsdaten aus ../.env (einzige Quelle der Wahrheit) und startet das
# mcp-grafana-Binary. So liegt der Token NUR in .env (gitignored) und nicht in
# der Claude-MCP-Konfiguration.
#
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
ROOT_DIR="$(dirname "$SCRIPT_DIR")"

if [[ -f "$ROOT_DIR/.env" ]]; then
  set -a; source "$ROOT_DIR/.env"; set +a
else
  echo "FEHLER: $ROOT_DIR/.env nicht gefunden." >&2
  exit 1
fi

: "${GRAFANA_URL:?GRAFANA_URL fehlt in .env}"
: "${GRAFANA_TOKEN:?GRAFANA_TOKEN fehlt in .env}"

# mcp-grafana erwartet GRAFANA_API_KEY; wir mappen es aus GRAFANA_TOKEN.
export GRAFANA_URL
export GRAFANA_API_KEY="$GRAFANA_TOKEN"
[[ -n "${GRAFANA_ORG_ID:-}" ]] && export GRAFANA_ORG_ID

exec "$ROOT_DIR/.tools/mcp-grafana" "$@"
