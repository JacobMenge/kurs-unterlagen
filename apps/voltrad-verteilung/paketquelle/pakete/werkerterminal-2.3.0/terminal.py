#!/usr/bin/env python3
"""Werkerterminal der Voltrad-Montage.

Das Terminal zeigt an einer Station den nächsten Arbeitsschritt und liest
über einen Handscanner die Rahmennummer des Rades. Unter /zustand meldet es,
wie es ihm geht.

Es braucht nur die Standardbibliothek von Python.
"""

import json
import os
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

ORDNER = os.path.dirname(os.path.abspath(__file__))
VERSION = open(os.path.join(ORDNER, "VERSION"), encoding="utf-8").read().strip()

# Für diese Scanner bringt die Version einen Treiber mit.
TREIBER = {"SC-200": "scan200.drv", "SC-400": "scan400.drv"}

# Der Wartungszugang nimmt in dieser Version Befehle ohne Anmeldung an.
# Herstellermeldung VT-2027-014, behoben ab 2.4.0.
WARTUNG_OHNE_ANMELDUNG = True


def geraet():
    """Station und Scanner stehen in einer Datei, die zum Gerät gehört."""
    with open("/etc/voltrad/geraet.json", encoding="utf-8") as f:
        return json.load(f)


def zustand():
    g = geraet()
    scanner_ok = g["scanner"] in TREIBER
    return {
        "terminal": g["name"],
        "station": g["station"],
        "version": VERSION,
        "scanner": g["scanner"],
        "scanner_ok": scanner_ok,
        "luecke": WARTUNG_OHNE_ANMELDUNG,
        "meldung": "bereit" if scanner_ok else "Scanner " + g["scanner"] + ": kein Treiber gefunden",
    }


class Terminal(BaseHTTPRequestHandler):
    def log_message(self, *args):
        pass

    def do_GET(self):
        if self.path.split("?")[0] != "/zustand":
            self.send_error(404)
            return
        daten = json.dumps(zustand(), ensure_ascii=False).encode("utf-8")
        self.send_response(200)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(daten)))
        self.end_headers()
        self.wfile.write(daten)


if __name__ == "__main__":
    # Beim Start lädt das Terminal seine Treiber. Das dauert drei Sekunden,
    # so lange antwortet es nicht.
    time.sleep(3)
    ThreadingHTTPServer(("0.0.0.0", 8080), Terminal).serve_forever()
