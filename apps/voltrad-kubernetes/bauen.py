#!/usr/bin/env python3
"""Baut die beiden Manifeste, in denen ein Programm steckt.

Die Programme liegen lesbar im Ordner programm/. Kubernetes bekommt sie als
ConfigMap, also als Textblock in einer YAML-Datei:

    manifeste/1-programm.yaml   der Konfigurator
    manifeste/4-anzeige.yaml    die Clusteranzeige samt Rechten und Service

Aufruf nach jeder Änderung an programm/: python3 bauen.py
"""
from pathlib import Path

HIER = Path(__file__).parent
PROGRAMM = HIER / "programm"
MANIFESTE = HIER / "manifeste"


def block(datei, einzug=4):
    """Inhalt einer Datei als eingerückter Textblock für YAML."""
    zeilen = (PROGRAMM / datei).read_text(encoding="utf-8").rstrip("\n").split("\n")
    return "\n".join((" " * einzug + z) if z.strip() else "" for z in zeilen)


(MANIFESTE / "1-programm.yaml").write_text(
    """# Das Programm des Konfigurators als ConfigMap.
# Im Betrieb steckte das Programm in einem eigenen Image. Für die Übung liegt
# es hier als Text, damit ihr nichts bauen und nirgends hochladen müsst.
# Diese Datei ändert ihr nicht.

apiVersion: v1
kind: ConfigMap
metadata:
  name: konfigurator-programm
data:
  konfigurator.py: |
"""
    + block("konfigurator.py")
    + "\n",
    encoding="utf-8",
)

(MANIFESTE / "4-anzeige.yaml").write_text(
    """# Die Clusteranzeige: zeigt im Browser, was mit den Pods passiert.
# Sie läuft selbst als Pod im Cluster. Damit sie die Pods lesen darf, bekommt
# sie ein eigenes Dienstkonto mit genau diesen Rechten. Diese Datei ändert
# ihr nicht.

apiVersion: v1
kind: ServiceAccount
metadata:
  name: anzeige
---
apiVersion: rbac.authorization.k8s.io/v1
kind: Role
metadata:
  name: anzeige
rules:
  - apiGroups: [""]
    resources: ["pods"]
    verbs: ["get", "list", "delete"]    # Pods lesen und auf Knopfdruck einen beenden
  - apiGroups: ["apps"]
    resources: ["deployments"]
    verbs: ["get"]                      # das Soll des Deployments lesen
---
apiVersion: rbac.authorization.k8s.io/v1
kind: RoleBinding
metadata:
  name: anzeige
roleRef:
  apiGroup: rbac.authorization.k8s.io
  kind: Role
  name: anzeige
subjects:
  - kind: ServiceAccount
    name: anzeige
    namespace: default
---
apiVersion: apps/v1
kind: Deployment
metadata:
  name: anzeige
spec:
  replicas: 1
  selector:
    matchLabels:
      app: anzeige
  template:
    metadata:
      labels:
        app: anzeige
    spec:
      serviceAccountName: anzeige
      containers:
        - name: anzeige
          image: python:3.12-alpine
          command: ["python", "-u", "/programm/anzeige.py"]
          ports:
            - containerPort: 8080
          volumeMounts:
            - name: programm
              mountPath: /programm
      volumes:
        - name: programm
          configMap:
            name: anzeige-programm
---
apiVersion: v1
kind: Service
metadata:
  name: anzeige
spec:
  selector:
    app: anzeige
  ports:
    - port: 80
      targetPort: 8080
---
apiVersion: v1
kind: ConfigMap
metadata:
  name: anzeige-programm
data:
  anzeige.py: |
"""
    + block("anzeige.py")
    + "\n  anzeige.html: |\n"
    + block("anzeige.html")
    + "\n",
    encoding="utf-8",
)
print("gebaut:", ", ".join(sorted(p.name for p in MANIFESTE.glob("*.yaml"))))
