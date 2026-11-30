#!/usr/bin/env python3
"""Dienststeuerung für das Werkerterminal im Container.

    dienst status    zeigt Version und Zustand
    dienst neu       startet die Terminal-Software neu

Auf einem Linux-Server übernimmt das systemd (systemctl restart ...). Im
Container gibt es kein systemd, deshalb dieses kleine Programm.
"""

import json
import os
import signal
import sys
import time
import urllib.request

PID_DATEI = "/run/werkerterminal.pid"


def pid():
    try:
        return int(open(PID_DATEI, encoding="utf-8").read().strip())
    except (OSError, ValueError):
        return None


def zustand():
    try:
        with urllib.request.urlopen("http://127.0.0.1:8080/zustand", timeout=1) as antwort:
            return json.loads(antwort.read())
    except Exception:
        return None


def status():
    z = zustand()
    if z is None:
        print("werkerterminal: antwortet nicht")
        return 3
    print("werkerterminal: läuft, Version " + z["version"] + ", " + z["meldung"])
    return 0


def neu():
    alt = pid()
    if alt:
        try:
            os.kill(alt, signal.SIGTERM)
        except ProcessLookupError:
            pass
    for _ in range(100):
        time.sleep(0.1)
        if pid() != alt and zustand() is not None:
            return status()
    print("werkerterminal: nach dem Neustart keine Antwort")
    return 1


if __name__ == "__main__":
    befehl = sys.argv[1] if len(sys.argv) > 1 else "status"
    if befehl == "status":
        sys.exit(status())
    if befehl == "neu":
        sys.exit(neu())
    print("Aufruf: dienst status | dienst neu")
    sys.exit(2)
