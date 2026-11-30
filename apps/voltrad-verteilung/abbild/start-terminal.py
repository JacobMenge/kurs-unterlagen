#!/usr/bin/env python3
"""Startet ein Werkerterminal im Container.

Drei Aufgaben:
1. Die Angaben zum Gerät (Station, Scanner, Baujahr) aus den
   Umgebungsvariablen in Dateien schreiben. Die Terminal-Software liest sie,
   und Ansible findet sie als eigene Fakten für die Inventur.
2. Den SSH-Dienst starten. Über ihn meldet sich der Steuerrechner an.
3. Die Terminal-Software starten und neu starten, wenn sie endet. Der Befehl
   "dienst neu" beendet sie, danach läuft die Version, die in der Datei
   /opt/werkerterminal/aktiv steht.
"""

import json
import os
import signal
import socket
import subprocess
import sys
import time

PID_DATEI = "/run/werkerterminal.pid"
AKTIV = "/opt/werkerterminal/aktiv"


def programm():
    version = open(AKTIV, encoding="utf-8").read().strip()
    return "/opt/werkerterminal/versionen/" + version + "/terminal.py"


geraet = {
    "name": os.environ.get("TERMINAL") or socket.gethostname(),
    "station": os.environ.get("STATION", "unbekannt"),
    "scanner": os.environ.get("SCANNER", "SC-400"),
    "baujahr": int(os.environ.get("BAUJAHR", "2024")),
}

os.makedirs("/etc/voltrad", exist_ok=True)
with open("/etc/voltrad/geraet.json", "w", encoding="utf-8") as f:
    json.dump(geraet, f, ensure_ascii=False)

# Eigene Fakten für Ansible: Ein ausführbares Programm in facts.d wird bei
# jeder Abfrage neu gestartet. So steht immer der aktuelle Softwarestand drin.
os.makedirs("/etc/ansible/facts.d", exist_ok=True)
with open("/etc/ansible/facts.d/voltrad.fact", "w", encoding="utf-8") as f:
    f.write(
        "#!/usr/bin/python3\n"
        "import json\n"
        "g = json.load(open('/etc/voltrad/geraet.json', encoding='utf-8'))\n"
        "g['version'] = open('/opt/werkerterminal/aktiv', encoding='utf-8').read().strip()\n"
        "print(json.dumps(g))\n"
    )
os.chmod("/etc/ansible/facts.d/voltrad.fact", 0o755)

sshd = subprocess.Popen(["/usr/sbin/sshd", "-D", "-e"], stderr=subprocess.DEVNULL)
terminal = None


def ende(*_):
    for prozess in (terminal, sshd):
        if prozess and prozess.poll() is None:
            prozess.terminate()
    sys.exit(0)


signal.signal(signal.SIGTERM, ende)
signal.signal(signal.SIGINT, ende)

while True:
    terminal = subprocess.Popen([sys.executable, "-u", programm()])
    with open(PID_DATEI, "w", encoding="utf-8") as f:
        f.write(str(terminal.pid))
    terminal.wait()
    time.sleep(0.4)
