"""Voltrad Clusteranzeige: was im Cluster gerade passiert.

Die Anzeige läuft selbst als Pod im Cluster. Sie tut zwei Dinge:

1. Sie fragt die Kubernetes-API einmal je Sekunde nach den Pods des
   Konfigurators und nach dem Deployment.
2. Sie schickt fünfmal je Sekunde eine Anfrage an den Service
   "konfigurator" und merkt sich, welcher Pod geantwortet hat.

    /                      die Anzeige im Browser
    /api/stand             derselbe Stand als JSON
    /api/zuruecksetzen     POST: Zähler und Ereignisse leeren
    /api/beenden?pod=NAME  POST: diesen Pod löschen

Es braucht nur die Standardbibliothek von Python.
"""

import json
import os
import ssl
import threading
import time
import urllib.parse
import urllib.request
from datetime import datetime, timezone
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

ORDNER = os.path.dirname(os.path.abspath(__file__))
KONTO = "/var/run/secrets/kubernetes.io/serviceaccount"
API = "https://kubernetes.default.svc"
NAMENSRAUM = open(KONTO + "/namespace", encoding="utf-8").read().strip()
DIENST = os.environ.get("DIENST", "http://konfigurator/api")
TAKT = 0.2          # Abstand zwischen zwei Anfragen an den Service
FENSTER = 30        # Auswertung über so viele Sekunden

tls = ssl.create_default_context(cafile=KONTO + "/ca.crt")
schloss = threading.Lock()
pods = []
deployment = {"soll": None, "bereit": 0, "aktuell": 0}
anfragen = []       # (zeit, ok, pod, version)
ausfall_zeit = 0.0  # so viele Sekunden hat der Service bisher nicht geantwortet
ereignisse = []
bekannt = {}        # Name des Pods -> letzte Lage
nummer = 0
api_fehler = ""


def kubernetes(pfad, methode="GET"):
    token = open(KONTO + "/token", encoding="utf-8").read().strip()
    anfrage = urllib.request.Request(API + pfad, method=methode, headers={"Authorization": "Bearer " + token})
    with urllib.request.urlopen(anfrage, timeout=3, context=tls) as antwort:
        return json.loads(antwort.read())


def ereignis(pod, art, text):
    global nummer
    nummer += 1
    ereignisse.insert(0, {"nr": nummer, "zeit": time.time(), "pod": pod, "art": art, "text": text})
    del ereignisse[40:]


def sekunden_seit(zeitstempel):
    if not zeitstempel:
        return 0
    start = datetime.strptime(zeitstempel, "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=timezone.utc)
    return max(0, int((datetime.now(timezone.utc) - start).total_seconds()))


def lage(p):
    """Der Zustand eines Pods in einem Wort."""
    status = p.get("status", {})
    # Fällt ein ganzer Knoten aus, meldet Kubernetes seine Pods als beendet
    # (Completed oder Failed), bis sie aufgeräumt sind.
    if p["metadata"].get("deletionTimestamp") or status.get("phase") in ("Succeeded", "Failed"):
        return "endet"
    bereit = any(c["type"] == "Ready" and c["status"] == "True" for c in status.get("conditions", []))
    if status.get("phase") == "Running" and bereit:
        return "bereit"
    if status.get("phase") == "Running" and sekunden_seit(status.get("startTime")) > 12:
        return "nicht_bereit"
    return "startet"


def pods_lesen():
    global pods, api_fehler
    try:
        liste = kubernetes("/api/v1/namespaces/" + NAMENSRAUM + "/pods?labelSelector=app%3Dkonfigurator")["items"]
        d = kubernetes("/apis/apps/v1/namespaces/" + NAMENSRAUM + "/deployments/konfigurator")
        api_fehler = ""
    except Exception as fehler:
        api_fehler = str(fehler)
        return
    neu = []
    for p in liste:
        container = p["spec"]["containers"][0]
        version = next((e.get("value") for e in container.get("env", []) if e["name"] == "VERSION"), "?")
        zustand = (p.get("status", {}).get("containerStatuses") or [{}])[0]
        grund = (zustand.get("state", {}).get("waiting") or {}).get("reason", "")
        neu.append({
            "name": p["metadata"]["name"],
            "kurz": p["metadata"]["name"].rsplit("-", 1)[-1],
            "version": version,
            "lage": lage(p),
            "grund": grund,
            "alter": sekunden_seit(p["metadata"].get("creationTimestamp")),
            "neustarts": zustand.get("restartCount", 0),
            "knoten": p["spec"].get("nodeName", ""),
        })
    neu.sort(key=lambda x: -x["alter"])
    with schloss:
        namen = {p["name"] for p in neu}
        for p in neu:
            vorher = bekannt.get(p["name"])
            if vorher is None:
                ereignis(p["kurz"], "neu", "Neuer Pod mit Version " + p["version"] + " wird gestartet.")
            if p["lage"] == "bereit" and vorher != "bereit":
                ereignis(p["kurz"], "ok", "Pod ist bereit und bekommt Anfragen.")
            if p["lage"] == "nicht_bereit" and vorher != "nicht_bereit":
                ereignis(p["kurz"], "stoerung", "Pod wird nicht bereit. Er bekommt keine Anfragen.")
            if p["lage"] == "endet" and vorher != "endet":
                ereignis(p["kurz"], "ende", "Pod wird beendet.")
            bekannt[p["name"]] = p["lage"]
        for name in list(bekannt):
            if name not in namen:
                del bekannt[name]
        pods = neu
        deployment["soll"] = d["spec"].get("replicas")
        deployment["bereit"] = d.get("status", {}).get("readyReplicas", 0)
        deployment["aktuell"] = d.get("status", {}).get("updatedReplicas", 0)


def beobachten():
    while True:
        beginn = time.time()
        pods_lesen()
        time.sleep(max(0.0, 1.0 - (time.time() - beginn)))


def anfragen_schicken():
    global ausfall_zeit
    war_ok = True
    erste_antwort = False
    letzte = time.time()
    while True:
        beginn = time.time()
        ok, pod, version = False, "", ""
        try:
            with urllib.request.urlopen(DIENST, timeout=1) as antwort:
                daten = json.loads(antwort.read())
                ok, pod, version = True, daten.get("pod", ""), daten.get("version", "")
        except Exception:
            pass
        # Gezählt wird erst ab der ersten Antwort. Vorher startet der
        # Konfigurator noch, das ist kein Ausfall.
        erste_antwort = erste_antwort or ok
        if not erste_antwort:
            time.sleep(TAKT)
            letzte = time.time()
            continue
        jetzt = time.time()
        with schloss:
            anfragen.append((beginn, ok, pod, version))
            while anfragen and anfragen[0][0] < beginn - FENSTER:
                anfragen.pop(0)
            if not ok:
                # die Zeit seit der letzten Anfrage zählt als Ausfall
                ausfall_zeit += jetzt - letzte
        letzte = jetzt
        with schloss:
            if ok != war_ok:
                ereignis("", "ok" if ok else "stoerung", "Der Konfigurator antwortet wieder." if ok else "Der Konfigurator antwortet nicht.")
            war_ok = ok
        time.sleep(max(0.0, TAKT - (time.time() - beginn)))


def stand():
    with schloss:
        je_pod = {}
        for _, ok, pod, _ in anfragen:
            if ok:
                je_pod[pod] = je_pod.get(pod, 0) + 1
        gut = sum(je_pod.values())
        liste = [dict(p, antworten=je_pod.get(p["name"], 0)) for p in pods]
        return {
            "pods": liste,
            "deployment": dict(deployment),
            "anfragen": {"fenster": FENSTER, "gesamt": len(anfragen), "gut": gut, "fehler": len(anfragen) - gut},
            "ausfall": round(ausfall_zeit),
            "ereignisse": ereignisse[:30],
            "api_fehler": api_fehler,
        }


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
            with open(os.path.join(ORDNER, "anzeige.html"), "rb") as f:
                self.sende(200, f.read(), "text/html; charset=utf-8")
        elif pfad == "/api/stand":
            self.sende(200, json.dumps(stand(), ensure_ascii=False), "application/json; charset=utf-8")
        else:
            self.sende(404, "Nicht gefunden.\n", "text/plain; charset=utf-8")

    def do_POST(self):
        global ausfall_zeit
        teile = urllib.parse.urlsplit(self.path)
        if teile.path == "/api/zuruecksetzen":
            with schloss:
                ausfall_zeit = 0.0
                anfragen.clear()
                ereignisse.clear()
            self.sende(200, "{}", "application/json")
        elif teile.path == "/api/beenden":
            name = urllib.parse.parse_qs(teile.query).get("pod", [""])[0]
            with schloss:
                erlaubt = name in bekannt
            if not erlaubt:
                self.sende(404, "Diesen Pod gibt es nicht.\n", "text/plain; charset=utf-8")
                return
            try:
                kubernetes("/api/v1/namespaces/" + NAMENSRAUM + "/pods/" + name, "DELETE")
                self.sende(200, "{}", "application/json")
            except Exception as fehler:
                self.sende(500, str(fehler) + "\n", "text/plain; charset=utf-8")
        else:
            self.sende(404, "Nicht gefunden.\n", "text/plain; charset=utf-8")


if __name__ == "__main__":
    threading.Thread(target=beobachten, daemon=True).start()
    threading.Thread(target=anfragen_schicken, daemon=True).start()
    print("Clusteranzeige bereit, Namensraum", NAMENSRAUM, flush=True)
    ThreadingHTTPServer(("0.0.0.0", 8080), Anzeige).serve_forever()
