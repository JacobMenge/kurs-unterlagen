#!/usr/bin/env python3
"""Voltrad Paketquelle: der eine Ort, von dem alle Terminals ihre Pakete holen.

Beim Start wird aus jedem Ordner unter pakete/ ein Paket gebaut
(werkerterminal-2.4.0.tar.gz). Die Seite zeigt die Pakete mit den
Änderungshinweisen des Herstellers.

    /                                  Übersicht im Browser
    /werkerterminal-<version>.tar.gz   das Paket zum Herunterladen
    /api/fehlermeldung                 POST: Voltrad meldet dem Hersteller einen Fehler

Die Version 2.4.1 ist die Korrektur des Herstellers. Sie erscheint erst,
nachdem der Hallenmonitor eine stehende Station gemeldet hat, und dann mit
einer kurzen Verzögerung. Bis dahin kennt die Paketquelle nur 2.3.0 und 2.4.0.

Es braucht nur die Standardbibliothek von Python.
"""

import html
import io
import os
import tarfile
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

ORDNER = os.path.join(os.path.dirname(os.path.abspath(__file__)), "pakete")
PAKETE = {}

# Die Korrektur des Herstellers: erscheint so viele Sekunden nach der Fehlermeldung.
KORREKTUR = "2.4.1"
WARTEZEIT = 45
# Der Zeitpunkt der Fehlermeldung steht in einer Datei im Container. So bleibt
# er erhalten, wenn der Stack nur angehalten und wieder gestartet wird.
MERKER = "/tmp/fehlermeldung"


def gemeldet_um():
    try:
        return float(open(MERKER, encoding="utf-8").read().strip())
    except (OSError, ValueError):
        return None


def sichtbar(version):
    if version != KORREKTUR:
        return True
    zeit = gemeldet_um()
    return zeit is not None and time.time() - zeit >= WARTEZEIT


def bauen():
    for name in sorted(os.listdir(ORDNER)):
        pfad = os.path.join(ORDNER, name)
        if not os.path.isdir(pfad):
            continue
        version = name.rsplit("-", 1)[-1]
        puffer = io.BytesIO()
        with tarfile.open(fileobj=puffer, mode="w:gz") as archiv:
            for datei in sorted(os.listdir(pfad)):
                if datei.startswith("."):
                    continue
                # Im Paket liegt alles in einem Ordner, der wie die Version heißt.
                info = archiv.gettarinfo(os.path.join(pfad, datei), arcname=version + "/" + datei)
                info.uid = info.gid = 0
                info.uname = info.gname = "root"
                info.mode = 0o644
                with open(os.path.join(pfad, datei), "rb") as f:
                    archiv.addfile(info, f)
        hinweise = ""
        try:
            hinweise = open(os.path.join(pfad, "AENDERUNGEN.txt"), encoding="utf-8").read()
        except OSError:
            pass
        PAKETE[name + ".tar.gz"] = {"daten": puffer.getvalue(), "hinweise": hinweise, "version": version}


def seite():
    teile = []
    zeit = gemeldet_um()
    if zeit is not None and not sichtbar(KORREKTUR):
        teile.append(
            '<section class="meldung"><h2>Fehlermeldung von Voltrad eingegangen</h2>'
            '<pre>Nach dem Update auf 2.4.0 steht eine Station: Der Handscanner SC-200 wird nicht erkannt.\n'
            'Der Hersteller arbeitet an einer Korrektur. Diese Seite lädt sich von selbst neu.</pre></section>'
        )
    for datei in sorted(PAKETE, reverse=True):
        p = PAKETE[datei]
        if not sichtbar(p["version"]):
            continue
        teile.append(
            '<section><h2>Werkerterminal ' + html.escape(p["version"]) + '</h2>'
            '<p class="datei"><a href="/' + datei + '">' + datei + '</a> · ' + str(len(p["daten"])) + ' Byte</p>'
            '<pre>' + html.escape(p["hinweise"]) + '</pre></section>'
        )
    return """<!doctype html>
<html lang="de"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Voltrad Paketquelle</title>
<meta http-equiv="refresh" content="10">
<style>
  body { margin: 0; font-family: Arial, Helvetica, sans-serif; color: #272E52; background: #fff; line-height: 1.45; }
  header { background: #272E52; color: #fff; padding: 18px 24px; }
  header h1 { margin: 0; font-size: 22px; }
  header p { margin: 4px 0 0; color: #C9CEE6; font-size: 14px; }
  main { max-width: 900px; margin: 0 auto; padding: 16px 24px 50px; }
  section { border: 2px solid #DFE3F0; border-radius: 10px; background: #F5F6FC; padding: 12px 16px; margin-top: 16px; }
  section.meldung { border-color: #9A6310; background: #FBF1E0; }
  h2 { margin: 0; font-size: 18px; }
  .datei { margin: 2px 0 8px; font-size: 13px; color: #5C6377; }
  a { color: #3843AF; }
  pre { margin: 0; background: #fff; border: 1px solid #DFE3F0; border-radius: 6px; padding: 10px 12px; font-size: 13.5px; white-space: pre-wrap; }
</style></head><body>
<header><h1>Voltrad Paketquelle</h1>
<p>Von hier holen die Werkerterminals ihre Pakete. Zu jedem Paket stehen die Änderungshinweise des Herstellers.</p></header>
<main>""" + "".join(teile) + "</main></body></html>"


class Quelle(BaseHTTPRequestHandler):
    def log_message(self, *args):
        pass

    def sende(self, code, daten, typ):
        self.send_response(code)
        self.send_header("Content-Type", typ)
        self.send_header("Content-Length", str(len(daten)))
        self.end_headers()
        if self.command != "HEAD":
            self.wfile.write(daten)

    def do_GET(self):
        pfad = self.path.split("?")[0].lstrip("/")
        if pfad == "":
            self.sende(200, seite().encode("utf-8"), "text/html; charset=utf-8")
        elif pfad in PAKETE and sichtbar(PAKETE[pfad]["version"]):
            self.sende(200, PAKETE[pfad]["daten"], "application/gzip")
        else:
            self.sende(404, "Dieses Paket gibt es nicht.\n".encode("utf-8"), "text/plain; charset=utf-8")

    do_HEAD = do_GET

    def do_POST(self):
        if self.path.split("?")[0] != "/api/fehlermeldung":
            self.sende(404, "Nicht gefunden.\n".encode("utf-8"), "text/plain; charset=utf-8")
            return
        if gemeldet_um() is None:
            with open(MERKER, "w", encoding="utf-8") as f:
                f.write(str(time.time()))
            print("Fehlermeldung eingegangen, Korrektur", KORREKTUR, "erscheint in", WARTEZEIT, "Sekunden", flush=True)
        self.sende(200, b"{}", "application/json")


if __name__ == "__main__":
    bauen()
    print("Paketquelle bereit:", ", ".join(sorted(PAKETE)), flush=True)
    ThreadingHTTPServer(("0.0.0.0", 8000), Quelle).serve_forever()
