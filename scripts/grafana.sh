#!/usr/bin/env bash
#
# Kleiner Helper für die Grafana-HTTP-API.
# Lädt Zugangsdaten aus ../.env und kapselt die häufigsten Aufrufe.
#
# Verwendung:
#   ./scripts/grafana.sh health                 # Verbindung/Token prüfen
#   ./scripts/grafana.sh datasources            # alle Datasources auflisten
#   ./scripts/grafana.sh folders                # alle Folder auflisten
#   ./scripts/grafana.sh dashboards             # alle Dashboards suchen
#   ./scripts/grafana.sh get <uid>              # Dashboard-JSON nach Backup laden
#   ./scripts/grafana.sh push <datei.json>      # Dashboard-JSON hochladen/aktualisieren
#
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
ROOT_DIR="$(dirname "$SCRIPT_DIR")"

# .env laden
if [[ -f "$ROOT_DIR/.env" ]]; then
  set -a; source "$ROOT_DIR/.env"; set +a
else
  echo "FEHLER: $ROOT_DIR/.env nicht gefunden. Lege sie an: cp .env.example .env" >&2
  exit 1
fi

: "${GRAFANA_URL:?GRAFANA_URL fehlt in .env}"
: "${GRAFANA_TOKEN:?GRAFANA_TOKEN fehlt in .env}"

api() {
  local method="$1" path="$2"; shift 2
  local org_header=()
  [[ -n "${GRAFANA_ORG_ID:-}" ]] && org_header=(-H "X-Grafana-Org-Id: ${GRAFANA_ORG_ID}")
  curl -fsS -X "$method" \
    -H "Authorization: Bearer ${GRAFANA_TOKEN}" \
    -H "Content-Type: application/json" \
    "${org_header[@]}" \
    "${GRAFANA_URL%/}${path}" "$@"
}

cmd="${1:-help}"; shift || true
case "$cmd" in
  health)      api GET /api/health ;;
  datasources) api GET /api/datasources ;;
  folders)     api GET /api/folders ;;
  dashboards)  api GET "/api/search?type=dash-db" ;;
  get)
    uid="${1:?uid angeben}"
    mkdir -p "$ROOT_DIR/backups"
    api GET "/api/dashboards/uid/${uid}" > "$ROOT_DIR/backups/${uid}.json"
    echo "Gespeichert: backups/${uid}.json"
    ;;
  push)
    file="${1:?JSON-Datei angeben}"
    api POST /api/dashboards/db --data-binary "@${file}"
    ;;
  *)
    grep '^#' "$0" | sed 's/^# \{0,1\}//'
    ;;
esac
