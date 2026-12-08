#!/usr/bin/env python3
"""Fragt die Tankerkönig-API ab und speichert jede Preisänderung.

Ein Aufruf von list.php liefert alle Tankstellen im Umkreis aus config.json.
Pro Tankstelle wird nur dann eine Zeile geschrieben, wenn sich ein Preis oder
der Öffnungsstatus seit der letzten Abfrage geändert hat.

Dateien in data/:
  YYYY-MM.csv     Änderungsprotokoll je Monat (UTC): ts,id,e5,e10,diesel,open
  latest.json     letzter Stand aller Tankstellen
  stations.json   Stammdaten (Name, Marke, Adresse, Koordinaten)
  index.json      Liste der vorhandenen Monatsdateien
"""
import csv
import json
import os
import random
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA = Path(os.environ.get("TK_DATA_DIR", ROOT / "data"))
API = os.environ.get("TK_API_URL", "https://creativecommons.tankerkoenig.de/json/list.php")
FUELS = ("e5", "e10", "diesel")
HEADER = ["ts", "id", "e5", "e10", "diesel", "open"]
META = ("name", "brand", "street", "houseNumber", "place", "lat", "lng", "dist")


def log(level, msg):
    print(f"::{level}::{msg}" if os.environ.get("GITHUB_ACTIONS") else f"[{level}] {msg}")


def load_json(path, default):
    try:
        return json.loads(path.read_text("utf-8"))
    except (FileNotFoundError, ValueError):
        return default


def save_json(path, obj):
    tmp = path.with_suffix(".tmp")
    tmp.write_text(json.dumps(obj, ensure_ascii=False, indent=1, sort_keys=True) + "\n", "utf-8")
    tmp.replace(path)


def fmt_price(value):
    """Tankerkönig liefert Zahlen, bei fehlender Sorte null oder false."""
    if value is None or isinstance(value, bool):
        return ""
    try:
        number = float(value)
    except (TypeError, ValueError):
        return ""
    return f"{number:.3f}" if number > 0 else ""


def fetch(cfg, key):
    query = urllib.parse.urlencode({
        "lat": cfg["lat"],
        "lng": cfg["lng"],
        "rad": min(float(cfg.get("radius_km", 10)), 25),
        "type": "all",
        "sort": "dist",
        "apikey": key,
    })
    req = urllib.request.Request(f"{API}?{query}", headers={"User-Agent": "tankpreis-tracker/1.0"})
    last_error = None
    for attempt in range(3):
        try:
            with urllib.request.urlopen(req, timeout=30) as resp:
                return json.load(resp)
        except (urllib.error.URLError, TimeoutError, ValueError) as err:
            last_error = err
            time.sleep(5 * (attempt + 1))
    raise ConnectionError(str(last_error))


def main():
    key = os.environ.get("TK_API_KEY", "").strip()
    if not key:
        log("warning", "Kein API-Key hinterlegt (Secret TK_API_KEY) – Aufzeichnung übersprungen.")
        return 0

    cfg = load_json(ROOT / "config.json", {})
    if "lat" not in cfg or "lng" not in cfg:
        log("error", "config.json braucht lat und lng.")
        return 1

    if os.environ.get("GITHUB_ACTIONS"):
        time.sleep(random.uniform(0, 20))  # Bitte von Tankerkönig: keine exakt runden Abrufzeiten

    try:
        res = fetch(cfg, key)
    except ConnectionError as err:
        log("warning", f"Tankerkönig nicht erreichbar, nächster Versuch beim nächsten Lauf: {err}")
        return 0
    if not res.get("ok"):
        # Kein harter Fehler: die Webseite zeigt einen Hinweis, wenn länger keine Daten kommen.
        log("warning", f"Tankerkönig meldet: {res.get('message', 'unbekannter Fehler')}")
        return 0

    now = datetime.now(timezone.utc).replace(microsecond=0)
    ts = now.strftime("%Y-%m-%dT%H:%M:%SZ")
    DATA.mkdir(parents=True, exist_ok=True)

    latest = load_json(DATA / "latest.json", {})
    prev = latest.get("prices", {})
    stations = load_json(DATA / "stations.json", {})
    current = dict(prev)  # Tankstellen, die kurz fehlen, behalten ihren letzten Stand
    rows = []

    for s in res.get("stations", []):
        sid = s.get("id")
        if not sid:
            continue
        state = [fmt_price(s.get(f)) for f in FUELS] + ["1" if s.get("isOpen") else "0"]
        if prev.get(sid) != state:
            rows.append([ts, sid] + state)
        current[sid] = state

        meta = stations.get(sid, {"first_seen": ts})
        meta.update({k: s.get(k) for k in META})
        postcode = s.get("postCode")
        meta["postCode"] = str(postcode).zfill(5) if postcode not in (None, "") else ""
        meta["last_seen"] = ts
        stations[sid] = meta

    month = now.strftime("%Y-%m")
    month_file = DATA / f"{month}.csv"
    if rows:
        new_file = not month_file.exists()
        with month_file.open("a", newline="", encoding="utf-8") as fh:
            writer = csv.writer(fh, lineterminator="\n")
            if new_file:
                writer.writerow(HEADER)
            writer.writerows(rows)

    index = load_json(DATA / "index.json", {"months": []})
    if month_file.exists() and month not in index["months"]:
        index["months"] = sorted(set(index["months"]) | {month})
    index["region"] = cfg.get("region", "")
    index["radius_km"] = cfg.get("radius_km", 10)

    save_json(DATA / "index.json", index)
    save_json(DATA / "stations.json", stations)
    save_json(DATA / "latest.json", {
        "fetched_at": ts,
        "count": len(res.get("stations", [])),
        "prices": current,
    })
    print(f"{len(res.get('stations', []))} Tankstellen abgefragt, {len(rows)} Änderungen gespeichert ({ts}).")
    return 0


if __name__ == "__main__":
    sys.exit(main())
