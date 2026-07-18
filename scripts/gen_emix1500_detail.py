#!/usr/bin/env python3
"""Generiert dashboards/emix1500-detail.json — Novelis-Pendant zum Everllence
'PEAC2 Zylinderkopf v7', reduziert auf die 2 Tanks Combi-Grinder / WR-Grinder.
Datasource CHNovelis (influxdb, ffpgxcbli0o3ke), systemName='eMix1500'.
"""
import json

DS = {"type": "influxdb", "uid": "ffpgxcbli0o3ke"}
SYS = "eMix1500"
TANKS = ["Combi-Grinder", "WR-Grinder"]

# Status-Farbmappings (aus Everllence-Vorlage übernommen)
STATUS_MAP = [{
    "type": "value",
    "options": {
        "mixing":    {"color": "#299438", "index": 0, "text": "MISCHEN"},
        "mischen":   {"color": "#299438", "index": 1, "text": "MISCHEN"},
        "waiting":   {"color": "#E5AC0E", "index": 2, "text": "WARTEN"},
        "warten":    {"color": "#E5AC0E", "index": 3, "text": "WARTEN"},
        "suspended": {"color": "#E05E2A", "index": 4, "text": "MANUELL"},
        "manuell":   {"color": "#E05E2A", "index": 5, "text": "MANUELL"},
        "measuring": {"color": "#8F6BD4", "index": 6, "text": "MESSEN"},
        "cleaning":  {"color": "#4F7FCC", "index": 7, "text": "REINIGUNG"},
    },
}]
FLAG_MAP = [{
    "type": "value",
    "options": {
        "false": {"color": "green", "index": 0, "text": "ok"},
        "true":  {"color": "red",   "index": 1, "text": "Fehler"},
    },
}]

CONC_STEPS = [
    {"color": "#E02F44", "value": 0},
    {"color": "#FF9830", "value": 3},
    {"color": "#73BF69", "value": 4},
    {"color": "#FF9830", "value": 6},
    {"color": "#E02F44", "value": 8},
]
LVL_STEPS = [
    {"color": "#E02F44", "value": 0},
    {"color": "#FF9830", "value": 15},
    {"color": "#73BF69", "value": 25},
]

panels = []
_id = [100]
def nid():
    _id[0] += 1
    return _id[0]

def target(q, ref="A", alias=None, hide=False):
    t = {"datasource": DS, "query": q, "rawQuery": True, "refId": ref,
         "resultFormat": "time_series"}
    if alias is not None:
        t["alias"] = alias
    if hide:
        t["hide"] = True
    return t

def where_tank(t):
    return f"(\"name\" = '{t}')"

def where_sys():
    return f"(\"systemName\" = '{SYS}')"

def row(title, y):
    panels.append({"collapsed": False, "gridPos": {"h": 1, "w": 24, "x": 0, "y": y},
                   "id": nid(), "panels": [], "title": title, "type": "row"})

def gp(h, w, x, y):
    return {"h": h, "w": w, "x": x, "y": y}

# ---------------------------------------------------------------- Header
panels.append({
    "fieldConfig": {"defaults": {}, "overrides": []},
    "gridPos": gp(3, 24, 0, 0), "id": nid(),
    "options": {"code": {"language": "plaintext", "showLineNumbers": False, "showMiniMap": False},
                "content": "<div style=\"background:linear-gradient(90deg,#1a1a2e,#16213e);border-radius:8px;padding:14px 24px;display:flex;align-items:center;justify-content:space-between;\"><div><span style=\"font-size:22px;font-weight:700;color:#fff;letter-spacing:1px;\">eMix1500 &mdash; Zylinderk&uuml;hlschmierstoff (KSS)</span><span style=\"font-size:13px;color:#aaa;margin-left:18px;\">Novelis &middot; CH-Sierre</span></div><div style=\"color:#aaa;font-size:12px;\">2 Tanks &middot; KSS &Uuml;berwachung</div></div>",
                "mode": "html"},
    "pluginVersion": "12.2.0", "title": "", "type": "text",
})

# ---------------------------------------------------------------- Status row
row("Mischer & Systemstatus", 3)

# Mischer Status state-timeline (beide Tanks)
panels.append({
    "datasource": DS,
    "fieldConfig": {"defaults": {
        "color": {"mode": "thresholds"},
        "custom": {"fillOpacity": 85, "hideFrom": {"legend": False, "tooltip": False, "viz": False},
                   "insertNulls": False, "lineWidth": 0, "spanNulls": False},
        "mappings": STATUS_MAP,
        "thresholds": {"mode": "absolute", "steps": [{"color": "#73BF69", "value": 0}]},
    }, "overrides": []},
    "gridPos": gp(6, 24, 0, 4), "id": nid(), "maxDataPoints": 500,
    "options": {"alignValue": "left", "legend": {"displayMode": "list", "placement": "bottom", "showLegend": True},
                "mergeValues": True, "rowHeight": 0.75, "showValue": "auto",
                "tooltip": {"mode": "single", "sort": "none"}},
    "pluginVersion": "12.2.0",
    "targets": [target(
        f"SELECT last(\"debugMixerStatus\") FROM \"measurements\" WHERE {where_sys()} AND $timeFilter GROUP BY time($__interval), \"name\" fill(previous)",
        alias="[[tag_name]]")],
    "title": "Mischer Status — beide Tanks", "type": "state-timeline",
})

# Status-Flags state-timeline
flag_targets = [
    target(f"SELECT last(\"debugMixerAquaStopActive\") FROM \"measurements\" WHERE {where_sys()} AND $timeFilter GROUP BY time($__interval), \"name\" fill(previous)", "A", "AquaStop [[tag_name]]"),
    target(f"SELECT last(\"debugMixerHasError\") FROM \"measurements\" WHERE {where_sys()} AND $timeFilter GROUP BY time($__interval), \"name\" fill(previous)", "B", "Fehler [[tag_name]]"),
    target(f"SELECT last(\"debugMixerOverpressure\") FROM \"measurements\" WHERE {where_sys()} AND $timeFilter GROUP BY time($__interval), \"name\" fill(previous)", "C", "Überdruck [[tag_name]]"),
]
panels.append({
    "datasource": DS,
    "fieldConfig": {"defaults": {
        "color": {"mode": "thresholds"},
        "custom": {"fillOpacity": 85, "hideFrom": {"legend": False, "tooltip": False, "viz": False},
                   "insertNulls": False, "lineWidth": 0, "spanNulls": False},
        "mappings": FLAG_MAP,
        "thresholds": {"mode": "absolute", "steps": [{"color": "#73BF69", "value": 0}, {"color": "#E02F44", "value": 1}]},
    }, "overrides": []},
    "gridPos": gp(8, 24, 0, 10), "id": nid(), "maxDataPoints": 500,
    "options": {"alignValue": "left", "legend": {"displayMode": "list", "placement": "bottom", "showLegend": True},
                "mergeValues": True, "rowHeight": 0.75, "showValue": "auto",
                "tooltip": {"mode": "single", "sort": "none"}},
    "pluginVersion": "12.2.0", "targets": flag_targets,
    "title": "Status-Flags (AquaStop / Sammelfehler / Überdruck)", "type": "state-timeline",
})

# ---------------------------------------------------------------- Aktuellwerte je Tank
row("Aktuellwerte je Tank", 18)
COLS = [(0, 12), (12, 12)]  # (x, w) je Tank

# Name-Label
for (x, w), t in zip(COLS, TANKS):
    panels.append({
        "fieldConfig": {"defaults": {}, "overrides": []},
        "gridPos": gp(3, w, x, 19), "id": nid(),
        "options": {"code": {"language": "plaintext", "showLineNumbers": False, "showMiniMap": False},
                    "content": f"<div style=\"background:#ffffff;border-radius:8px;height:100%;display:flex;align-items:center;justify-content:center;\"><b style=\"color:#111111;font-size:26px;font-weight:900;letter-spacing:2px;\">{t}</b></div>",
                    "mode": "html"},
        "pluginVersion": "12.2.0", "title": "", "type": "text"})

# Status stat
for (x, w), t in zip(COLS, TANKS):
    panels.append({
        "datasource": DS,
        "fieldConfig": {"defaults": {
            "color": {"fixedColor": "#555", "mode": "fixed"}, "mappings": STATUS_MAP,
            "thresholds": {"mode": "absolute", "steps": [{"color": "#555", "value": 0}]}}, "overrides": []},
        "gridPos": gp(3, w, x, 22), "id": nid(), "maxDataPoints": 1,
        "options": {"colorMode": "background", "graphMode": "none", "justifyMode": "center",
                    "orientation": "auto", "reduceOptions": {"calcs": ["lastNotNull"], "fields": "", "values": False},
                    "textMode": "value", "wideLayout": True},
        "pluginVersion": "12.2.0",
        "targets": [target(f"SELECT last(\"debugMixerStatus\") FROM \"measurements\" WHERE {where_tank(t)} AND $timeFilter")],
        "title": f"Status — {t}", "type": "stat"})

# Konzentration [%] stat (startConcentration*100)
for (x, w), t in zip(COLS, TANKS):
    panels.append({
        "datasource": DS,
        "fieldConfig": {"defaults": {
            "color": {"mode": "thresholds"}, "decimals": 2, "mappings": [],
            "thresholds": {"mode": "absolute", "steps": CONC_STEPS}, "unit": "percent"}, "overrides": []},
        "gridPos": gp(3, w, x, 25), "id": nid(), "maxDataPoints": 1,
        "options": {"colorMode": "background", "graphMode": "none", "justifyMode": "center",
                    "orientation": "auto", "reduceOptions": {"calcs": ["lastNotNull"], "fields": "", "values": False},
                    "textMode": "auto", "wideLayout": True},
        "pluginVersion": "12.2.0",
        "targets": [target(f"SELECT last(\"debugMixerStartConcentration\") * 100 AS \"Konzentration\" FROM \"measurements\" WHERE {where_tank(t)} AND $timeFilter")],
        "title": f"Konzentration [%] — {t}", "type": "stat"})

# Füllstand [cm] stat
for (x, w), t in zip(COLS, TANKS):
    panels.append({
        "datasource": DS,
        "fieldConfig": {"defaults": {
            "color": {"mode": "thresholds"}, "decimals": 1, "mappings": [],
            "thresholds": {"mode": "absolute", "steps": LVL_STEPS}, "unit": "cm"}, "overrides": []},
        "gridPos": gp(3, w, x, 28), "id": nid(), "maxDataPoints": 200,
        "options": {"colorMode": "background", "graphMode": "none", "justifyMode": "center",
                    "orientation": "auto", "reduceOptions": {"calcs": ["lastNotNull"], "fields": "", "values": False},
                    "textMode": "value", "wideLayout": True},
        "pluginVersion": "12.2.0",
        "targets": [target(f"SELECT last(\"debugMixerLevelMeasured\") FROM \"measurements\" WHERE {where_tank(t)} AND $timeFilter")],
        "title": f"Füllstand [cm] — {t}", "type": "stat"})

# Letzte Nachmischkonz. [%] stat (nur Combi hat Daten)
for (x, w), t in zip(COLS, TANKS):
    panels.append({
        "datasource": DS,
        "fieldConfig": {"defaults": {
            "color": {"mode": "thresholds"}, "decimals": 2, "mappings": [],
            "thresholds": {"mode": "absolute", "steps": CONC_STEPS}, "unit": "percent"}, "overrides": []},
        "gridPos": gp(3, w, x, 31), "id": nid(), "maxDataPoints": 1,
        "options": {"colorMode": "background", "graphMode": "none", "justifyMode": "center",
                    "orientation": "auto", "reduceOptions": {"calcs": ["last"], "fields": "", "values": False},
                    "textMode": "auto", "wideLayout": True},
        "pluginVersion": "12.2.0",
        "targets": [target(f"SELECT last(\"debugMixerLastConcentrationAdded\") * 100 AS \"Nachmischkonz.\" FROM \"measurements\" WHERE {where_tank(t)} AND \"debugMixerLastConcentrationAdded\" > 0 AND $timeFilter")],
        "title": f"Letzte Nachmischkonz. [%] — {t}", "type": "stat"})

# ---------------------------------------------------------------- Verläufe
row("Konzentration & Füllstand — Verlauf", 34)

def ts_defaults(unit, steps=None, tmode="off", mn=None):
    d = {
        "color": {"mode": "palette-classic"},
        "custom": {"axisBorderShow": False, "axisCenteredZero": False, "axisColorMode": "text",
                   "axisLabel": "", "axisPlacement": "auto", "barAlignment": 0, "barWidthFactor": 0.6,
                   "drawStyle": "line", "fillOpacity": 8, "gradientMode": "none",
                   "hideFrom": {"legend": False, "tooltip": False, "viz": False}, "insertNulls": False,
                   "lineInterpolation": "linear", "lineWidth": 2, "pointSize": 2,
                   "scaleDistribution": {"type": "linear"}, "showPoints": "never", "showValues": False,
                   "spanNulls": True, "stacking": {"group": "A", "mode": "none"},
                   "thresholdsStyle": {"mode": tmode}},
        "mappings": [], "unit": unit,
    }
    if steps:
        d["thresholds"] = {"mode": "absolute", "steps": steps}
    if mn is not None:
        d["min"] = mn
    return d

def ts_options():
    return {"legend": {"calcs": ["last", "min", "max"], "displayMode": "table",
                       "placement": "bottom", "showLegend": True},
            "tooltip": {"mode": "multi", "sort": "desc"}}

# Konzentration Verlauf je Tank
for (x, w), t in zip(COLS, TANKS):
    panels.append({
        "datasource": DS,
        "fieldConfig": {"defaults": ts_defaults("percent", CONC_STEPS, "off"), "overrides": []},
        "gridPos": gp(8, w, x, 35), "id": nid(), "maxDataPoints": 500,
        "options": ts_options(), "pluginVersion": "12.2.0",
        "targets": [target(f"SELECT mean(\"debugMixerStartConcentration\") * 100 AS \"Konz. [%]\" FROM \"measurements\" WHERE {where_tank(t)} AND $timeFilter GROUP BY time($__interval) fill(previous)")],
        "title": f"Konzentration — {t}", "type": "timeseries"})

# Füllstand Verlauf je Tank (Level + Reisevolumen)
for (x, w), t in zip(COLS, TANKS):
    panels.append({
        "datasource": DS,
        "fieldConfig": {"defaults": ts_defaults("cm", [{"color": "#E02F44", "value": 0}, {"color": "#73BF69", "value": 25}], "off"), "overrides": []},
        "gridPos": gp(8, w, x, 43), "id": nid(), "maxDataPoints": 500,
        "options": ts_options(), "pluginVersion": "12.2.0",
        "targets": [
            target(f"SELECT mean(\"debugMixerLevelMeasured\") AS \"Füllstand [cm]\" FROM \"measurements\" WHERE {where_tank(t)} AND $timeFilter GROUP BY time($__interval) fill(previous)", "A"),
            target(f"SELECT mean(\"debugMixerLevelTravelVolume\") AS \"Reisevolumen\" FROM \"measurements\" WHERE {where_tank(t)} AND $timeFilter GROUP BY time($__interval) fill(previous)", "B"),
        ],
        "title": f"Füllstand — {t}", "type": "timeseries"})

# ---------------------------------------------------------------- Durchflüsse & Pumpe
row("Durchflüsse & Pumpengeschwindigkeit  (nur Combi-Grinder liefert Daten)", 51)

panels.append({
    "datasource": DS,
    "fieldConfig": {"defaults": ts_defaults("Lmin", [{"color": "#73BF69", "value": 0}, {"color": "#FF9830", "value": 70}, {"color": "#E02F44", "value": 90}], "off"), "overrides": []},
    "gridPos": gp(8, 24, 0, 52), "id": nid(), "maxDataPoints": 500,
    "options": ts_options(), "pluginVersion": "12.2.0",
    "targets": [
        target(f"SELECT mean(\"debugMixerConcentrateFlow\") FROM \"measurements\" WHERE {where_sys()} AND $timeFilter GROUP BY time($__interval), \"name\" fill(previous)", "A", "Konzentrat [[tag_name]]"),
        target(f"SELECT mean(\"debugMixerWaterFlow\") FROM \"measurements\" WHERE {where_sys()} AND $timeFilter GROUP BY time($__interval), \"name\" fill(previous)", "B", "Wasser [[tag_name]]"),
    ],
    "title": "Durchflüsse [L/min]", "type": "timeseries"})

panels.append({
    "datasource": DS,
    "fieldConfig": {"defaults": ts_defaults("percent", [{"color": "#73BF69", "value": 0}, {"color": "#FF9830", "value": 70}, {"color": "#E02F44", "value": 90}], "off"), "overrides": []},
    "gridPos": gp(7, 24, 0, 60), "id": nid(), "maxDataPoints": 500,
    "options": ts_options(), "pluginVersion": "12.2.0",
    "targets": [target(f"SELECT last(\"debugMixerPumpSpeed\") * 100 AS \"PWM [%]\" FROM \"measurements\" WHERE {where_sys()} AND $timeFilter GROUP BY time($__interval), \"name\" fill(previous)", "A", "Pumpe [[tag_name]]")],
    "title": "Pumpengeschwindigkeit [PWM]", "type": "timeseries"})

# ---------------------------------------------------------------- Gesamtstatistik
row("Gesamtstatistik & Systemdaten", 67)

panels.append({
    "datasource": DS,
    "fieldConfig": {"defaults": ts_defaults("litre", [{"color": "#73BF69", "value": 0}], "off"), "overrides": []},
    "gridPos": gp(7, 24, 0, 68), "id": nid(), "maxDataPoints": 500,
    "options": ts_options(), "pluginVersion": "12.2.0",
    "targets": [
        target(f"SELECT last(\"debugMixerVolumeTotalSinceConcentrate\") FROM \"measurements\" WHERE {where_sys()} AND $timeFilter GROUP BY time($__interval), \"name\" fill(previous)", "A", "Konzentrat [L] [[tag_name]]"),
        target(f"SELECT last(\"debugMixerVolumeTotalSinceResetWater\") FROM \"measurements\" WHERE {where_sys()} AND $timeFilter GROUP BY time($__interval), \"name\" fill(previous)", "B", "Wasser [L] [[tag_name]]"),
    ],
    "title": "Verbrauch seit letztem Reset", "type": "timeseries"})

panels.append({
    "datasource": DS,
    "fieldConfig": {"defaults": ts_defaults("celsius", None, "off"),
                    "overrides": [{"matcher": {"id": "byRegexp", "options": ".*Feucht.*"},
                                   "properties": [{"id": "unit", "value": "humidity"}, {"id": "custom.axisPlacement", "value": "right"}]}]},
    "gridPos": gp(6, 24, 0, 75), "id": nid(), "maxDataPoints": 500,
    "options": ts_options(), "pluginVersion": "12.2.0",
    "targets": [
        target(f"SELECT mean(\"internalTemperature\") FROM \"measurements\" WHERE {where_sys()} AND $timeFilter GROUP BY time($__interval), \"name\" fill(previous)", "A", "Temperatur [°C] [[tag_name]]"),
        target(f"SELECT mean(\"humidity\") FROM \"measurements\" WHERE {where_sys()} AND $timeFilter GROUP BY time($__interval), \"name\" fill(previous)", "B", "Feuchtigkeit [%] [[tag_name]]"),
    ],
    "title": "Temperatur & Feuchtigkeit", "type": "timeseries"})

# ---------------------------------------------------------------- Dashboard
dash = {
    "annotations": {"list": [{"builtIn": 1, "datasource": {"type": "grafana", "uid": "-- Grafana --"},
                              "enable": True, "hide": True, "iconColor": "rgba(0,211,255,1)",
                              "name": "Annotations & Alerts", "type": "dashboard"}]},
    "editable": True, "fiscalYearStartMonth": 0, "graphTooltip": 1, "id": None, "links": [],
    "panels": panels, "preload": False, "refresh": "5m", "schemaVersion": 42,
    "tags": ["novelis", "ch-sierre", "emix1500", "kss"],
    "templating": {"list": []},
    "time": {"from": "now-7d", "to": "now"},
    "timepicker": {"refresh_intervals": ["1m", "5m", "15m", "1h"]},
    "timezone": "browser",
    "title": "eMix1500 — Tank-Detail (Novelis CH-Sierre)",
    "uid": "emix1500-detail", "version": 0,
}

with open("dashboards/emix1500-detail.json", "w", encoding="utf-8") as f:
    json.dump(dash, f, indent=2, ensure_ascii=False)
    f.write("\n")
print(f"OK: {len(panels)} Panels geschrieben -> dashboards/emix1500-detail.json")
