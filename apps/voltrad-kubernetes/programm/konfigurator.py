"""Der Online-Konfigurator von Voltrad, stark vereinfacht.

    /         die Seite des Konfigurators
    /api      Version und Name des Pods als JSON
    /bereit   Bereitschaftsprüfung für Kubernetes

Die Version kommt aus der Umgebungsvariablen VERSION. Im Betrieb wäre jede
Version ein eigenes Image. Hier steckt das Programm in einer ConfigMap,
damit ihr nichts bauen müsst.

Es braucht nur die Standardbibliothek von Python.
"""

import json
import os
import signal
import socket
import threading
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

VERSION = os.environ.get("VERSION", "3.1")
POD = socket.gethostname()

# Die Version 3.2 liest beim Start die Preisliste für 2027. Die Datei fehlt
# im Paket, deshalb wird diese Version nie bereit. 3.2.1 behebt das.
PREISLISTE_FEHLT = VERSION == "3.2"

# Wird wahr, sobald Kubernetes den Pod beendet.
geht = threading.Event()

SEITE = """<!doctype html>
<html lang="de"><head><meta charset="utf-8"><title>Voltrad Konfigurator</title>
<style>
  body {{ margin: 0; font-family: Arial, Helvetica, sans-serif; color: #272E52; }}
  header {{ background: #272E52; color: #fff; padding: 18px 24px; }}
  header h1 {{ margin: 0; font-size: 22px; }}
  main {{ padding: 24px; }}
  .rad {{ font-size: 18px; margin-bottom: 14px; }}
  code {{ background: #F5F6FC; border: 1px solid #DFE3F0; border-radius: 5px; padding: 2px 7px; }}
</style></head><body>
<header><h1>Voltrad Konfigurator</h1></header>
<main>
  <p class="rad">Stellt euer E-Bike zusammen: Modell, Rahmen, Akku, Farbe.</p>
  <p>Version <code>{version}</code>, beantwortet von Pod <code>{pod}</code></p>
</main></body></html>"""


class Konfigurator(BaseHTTPRequestHandler):
    def log_message(self, *args):
        pass

    def sende(self, code, daten, typ):
        daten = daten.encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", typ)
        self.send_header("Content-Length", str(len(daten)))
        self.send_header("Connection", "close")
        self.end_headers()
        self.wfile.write(daten)

    def do_GET(self):
        pfad = self.path.split("?")[0]
        if pfad == "/bereit":
            if PREISLISTE_FEHLT:
                self.sende(503, "nicht bereit: Preisliste 2027 fehlt\n", "text/plain; charset=utf-8")
            elif geht.is_set():
                self.sende(503, "nicht bereit: der Pod wird beendet\n", "text/plain; charset=utf-8")
            else:
                self.sende(200, "bereit\n", "text/plain; charset=utf-8")
        elif PREISLISTE_FEHLT:
            self.sende(500, "Fehler: Preisliste 2027 fehlt\n", "text/plain; charset=utf-8")
        elif pfad == "/api":
            self.sende(200, json.dumps({"version": VERSION, "pod": POD}), "application/json")
        elif pfad == "/":
            self.sende(200, SEITE.format(version=VERSION, pod=POD), "text/html; charset=utf-8")
        else:
            self.sende(404, "Nicht gefunden.\n", "text/plain; charset=utf-8")


if __name__ == "__main__":
    # Kubernetes beendet einen Pod mit dem Signal SIGTERM. Der Konfigurator
    # meldet sich dann als nicht mehr bereit und beantwortet noch drei
    # Sekunden lang, was schon unterwegs ist. In dieser Zeit erfährt der
    # Service, dass der Pod geht.
    def beenden(*_):
        geht.set()
        threading.Timer(3, os._exit, [0]).start()

    signal.signal(signal.SIGTERM, beenden)
    print("Konfigurator", VERSION, "startet in Pod", POD, flush=True)
    # Der Start dauert drei Sekunden: Modelle und Preise werden geladen.
    time.sleep(3)
    if PREISLISTE_FEHLT:
        print("FEHLER: Preisliste 2027 fehlt, der Konfigurator kann keine Preise anzeigen", flush=True)
    else:
        print("Konfigurator bereit", flush=True)
    ThreadingHTTPServer(("0.0.0.0", 8080), Konfigurator).serve_forever()
