#!/usr/bin/env python3
"""Voltrad Hallenmonitor: der Stand aller Werkerterminals auf einen Blick.

Der Monitor fragt jedes Terminal einmal je Sekunde nach seinem Zustand
(http://<terminal>:8080/zustand) und zeigt das Ergebnis als Kacheln.
Dazu zählt er, wie lange Terminals gestört waren, und führt eine Liste der
Ereignisse.

    /                      die Anzeige im Browser
    /api/flotte            derselbe Stand als JSON
    /api/zuruecksetzen     POST: Zähler und Ereignisse leeren

Es braucht nur die Standardbibliothek von Python.
"""

import json
import os
import threading
import time
import urllib.request
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

ORDNER = os.path.dirname(os.path.abspath(__file__))
TERMINALS = [t.strip() for t in os.environ.get("TERMINALS", "").split(",") if t.strip()]
# So lange darf ein Terminal beim Neustart schweigen, ohne als gestört zu zählen.
SCHONFRIST = 5.0
# Steht eine Station, meldet der Monitor das dem Hersteller. Die Paketquelle
# bietet danach die Korrektur an.
HERSTELLER = os.environ.get("HERSTELLER", "http://paketquelle:8000/api/fehlermeldung")
gemeldet = False

schloss = threading.Lock()
stand = {
    name: {"terminal": name, "station": "", "version": None, "scanner": "", "scanner_ok": None, "luecke": None,
           "meldung": "", "erreichbar": False, "stumm_seit": None, "stillstand": 0.0, "gesehen": False, "stand_still": False}
    for name in TERMINALS
}
ereignisse = []
nummer = 0


def ereignis(terminal, art, text):
    global nummer
    nummer += 1
    ereignisse.insert(0, {"nr": nummer, "zeit": time.time(), "terminal": terminal, "art": art, "text": text})
    del ereignisse[60:]


def lage(t):
    """Der Zustand eines Terminals in einem Wort."""
    if not t["gesehen"]:
        return "unbekannt"
    if not t["erreichbar"]:
        return "stumm"
    if not t["scanner_ok"]:
        return "gestoert"
    return "offen" if t["luecke"] else "sicher"


def frage(name):
    try:
        with urllib.request.urlopen("http://" + name + ":8080/zustand", timeout=0.8) as antwort:
            return json.loads(antwort.read())
    except Exception:
        return None


def runde(dt):
    antworten = {}
    faeden = []
    for name in TERMINALS:
        faden = threading.Thread(target=lambda n=name: antworten.__setitem__(n, frage(n)), daemon=True)
        faden.start()
        faeden.append(faden)
    for faden in faeden:
        faden.join(1.2)
    jetzt = time.time()
    with schloss:
        for name in TERMINALS:
            t = stand[name]
            vorher = lage(t)
            alte_version = t["version"]
            z = antworten.get(name)
            if z is None:
                if t["erreichbar"] or t["stumm_seit"] is None:
                    t["stumm_seit"] = jetzt
                t["erreichbar"] = False
            else:
                t.update({k: z.get(k) for k in ("station", "version", "scanner", "scanner_ok", "luecke", "meldung")})
                t["erreichbar"] = True
                t["stumm_seit"] = None
                t["gesehen"] = True
            jetzt_lage = lage(t)
            # Stillstand: Der Scanner arbeitet nicht, oder das Terminal schweigt länger als die Schonfrist.
            if jetzt_lage == "gestoert" or (jetzt_lage == "stumm" and jetzt - t["stumm_seit"] > SCHONFRIST):
                t["stillstand"] += dt
            if not t["gesehen"]:
                continue
            if t["erreichbar"] and alte_version and t["version"] != alte_version:
                ereignis(name, "version", "Version " + alte_version + " → " + t["version"])
            if jetzt_lage == "gestoert" and not t["stand_still"]:
                t["stand_still"] = True
                ereignis(name, "stoerung", "Station steht. " + (t["meldung"] or ""))
            elif jetzt_lage in ("sicher", "offen") and t["stand_still"]:
                t["stand_still"] = False
                ereignis(name, "ok", "Station läuft wieder.")


def melden():
    """Meldet dem Hersteller einmal, dass eine Station steht."""
    global gemeldet
    with schloss:
        steht = any(t["stand_still"] for t in stand.values())
    if gemeldet or not steht:
        return
    try:
        anfrage = urllib.request.Request(HERSTELLER, data=b"{}", method="POST")
        with urllib.request.urlopen(anfrage, timeout=0.8):
            gemeldet = True
    except Exception:
        pass


def schleife():
    letzte = time.time()
    while True:
        jetzt = time.time()
        runde(jetzt - letzte)
        melden()
        letzte = jetzt
        time.sleep(max(0.0, 1.0 - (time.time() - jetzt)))


def flotte():
    with schloss:
        liste = []
        for name in TERMINALS:
            t = dict(stand[name])
            t["lage"] = lage(stand[name])
            t["stillstand"] = round(t["stillstand"])
            del t["stumm_seit"], t["gesehen"], t["stand_still"]
            liste.append(t)
        zaehler = {
            "gesamt": len(liste),
            "sicher": sum(1 for t in liste if t["lage"] == "sicher"),
            "offen": sum(1 for t in liste if t["lage"] == "offen"),
            "gestoert": sum(1 for t in liste if t["lage"] == "gestoert"),
            "stillstand": sum(t["stillstand"] for t in liste),
        }
        return {"terminals": liste, "zaehler": zaehler, "ereignisse": ereignisse[:30]}


class Anzeige(BaseHTTPRequestHandler):
    def log_message(self, *args):
        pass

    def sende(self, code, daten, typ):
        if isinstance(daten, str):
            daten = daten.encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", typ)
        self.send_header("Content-Length", str(len(daten)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(daten)

    def do_GET(self):
        pfad = self.path.split("?")[0]
        if pfad == "/":
            with open(os.path.join(ORDNER, "monitor.html"), "rb") as f:
                self.sende(200, f.read(), "text/html; charset=utf-8")
        elif pfad == "/api/flotte":
            self.sende(200, json.dumps(flotte(), ensure_ascii=False), "application/json; charset=utf-8")
        else:
            self.sende(404, "Nicht gefunden.\n", "text/plain; charset=utf-8")

    def do_POST(self):
        if self.path.split("?")[0] == "/api/zuruecksetzen":
            with schloss:
                for t in stand.values():
                    t["stillstand"] = 0.0
                ereignisse.clear()
            self.sende(200, "{}", "application/json")
        else:
            self.sende(404, "Nicht gefunden.\n", "text/plain; charset=utf-8")


if __name__ == "__main__":
    threading.Thread(target=schleife, daemon=True).start()
    print("Hallenmonitor bereit, Terminals:", ", ".join(TERMINALS), flush=True)
    ThreadingHTTPServer(("0.0.0.0", 8095), Anzeige).serve_forever()
