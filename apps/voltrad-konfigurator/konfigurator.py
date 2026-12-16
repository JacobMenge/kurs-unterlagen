"""Der Online-Konfigurator von Voltrad, stark vereinfacht.

    /            die Seite mit Modellen und Preisen
    /api         Version und Preisjahr als JSON
    /bereit      antwortet mit 200, sobald der Konfigurator bereit ist
    /verwaltung  nur mit Benutzer admin und Passwort

Die Version steht in der Datei VERSION. Ab Version 3.2 gelten die Preise
für 2027. Das Passwort für die Verwaltung kommt aus der Umgebungsvariablen
ADMIN_PASSWORT und steht nirgends im Code.

Es braucht nur die Standardbibliothek von Python.
"""

import base64
import json
import os
import sys
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

ORDNER = os.path.dirname(os.path.abspath(__file__))


def stopp(meldung):
    print("FEHLER:", meldung, flush=True)
    sys.exit(1)


with open(os.path.join(ORDNER, "VERSION"), encoding="utf-8") as datei:
    VERSION = datei.read().strip()

# Bis Version 3.1 gelten die Preise für 2026, ab 3.2 die für 2027.
haupt, neben = (int(teil) for teil in VERSION.split(".")[:2])
JAHR = 2027 if (haupt, neben) >= (3, 2) else 2026

PFAD = os.path.join(ORDNER, f"preisliste-{JAHR}.json")
if not os.path.exists(PFAD):
    stopp(f"Preisliste {JAHR} fehlt: {PFAD} ist nicht im Image.")
with open(PFAD, encoding="utf-8") as datei:
    MODELLE = json.load(datei)["modelle"]

PASSWORT = os.environ.get("ADMIN_PASSWORT", "")
if not PASSWORT:
    stopp("Die Umgebungsvariable ADMIN_PASSWORT ist leer. Ohne Passwort startet die Verwaltung nicht.")


def euro(betrag):
    return f"{betrag:,} €".replace(",", ".")


ZEILEN = "".join(f"<tr><td>{m['name']}</td><td>{euro(m['preis'])}</td></tr>" for m in MODELLE)

SEITE = f"""<!doctype html>
<html lang="de"><head><meta charset="utf-8"><title>Voltrad Konfigurator</title>
<style>
  body {{ margin: 0; font-family: Arial, Helvetica, sans-serif; color: #272E52; }}
  header {{ background: #272E52; color: #fff; padding: 18px 24px; }}
  header h1 {{ margin: 0; font-size: 22px; }}
  main {{ padding: 24px; }}
  table {{ border-collapse: collapse; margin: 12px 0 18px; }}
  td {{ border-bottom: 1px solid #DFE3F0; padding: 8px 28px 8px 0; font-size: 17px; }}
  code {{ background: #F5F6FC; border: 1px solid #DFE3F0; border-radius: 5px; padding: 2px 7px; }}
</style></head><body>
<header><h1>Voltrad Konfigurator</h1></header>
<main>
  <p>Stellt euer E-Bike zusammen. Preise {JAHR}:</p>
  <table>{ZEILEN}</table>
  <p>Version <code>{VERSION}</code></p>
</main></body></html>"""


class Konfigurator(BaseHTTPRequestHandler):
    def log_message(self, *args):
        pass

    def sende(self, code, text, typ="text/plain; charset=utf-8", extra=None):
        daten = text.encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", typ)
        self.send_header("Content-Length", str(len(daten)))
        for name, wert in (extra or {}).items():
            self.send_header(name, wert)
        self.end_headers()
        self.wfile.write(daten)

    def angemeldet(self):
        kopf = self.headers.get("Authorization", "")
        erwartet = "Basic " + base64.b64encode(f"admin:{PASSWORT}".encode()).decode()
        return kopf == erwartet

    def do_GET(self):
        pfad = self.path.split("?")[0]
        if pfad == "/":
            self.sende(200, SEITE, "text/html; charset=utf-8")
        elif pfad == "/api":
            self.sende(200, json.dumps({"version": VERSION, "preise": JAHR}), "application/json")
        elif pfad == "/bereit":
            self.sende(200, "bereit\n")
        elif pfad == "/verwaltung":
            if self.angemeldet():
                self.sende(200, "Verwaltung: angemeldet als admin\n")
            else:
                self.sende(401, "Anmeldung erforderlich\n", extra={"WWW-Authenticate": 'Basic realm="Voltrad"'})
        else:
            self.sende(404, "Nicht gefunden.\n")


if __name__ == "__main__":
    print(f"Konfigurator {VERSION} bereit, Preise {JAHR}, Port 8080", flush=True)
    ThreadingHTTPServer(("0.0.0.0", 8080), Konfigurator).serve_forever()
