# voltrad-verteilung

Übungsstack für die Praxisseite
[Softwareverteilung für Voltrad](../../docs/orchestrierung/praxis-softwareverteilung.md).

```bash
docker compose up -d --build
```

| Dienst | Aufgabe | Im Browser |
|---|---|---|
| `steuerung` | Steuerrechner mit Ansible. Inventar und Playbooks liegen im Ordner `ansible/`. | |
| `wt-01` bis `wt-08` | Acht Werkerterminals der Montagelinie, erreichbar per SSH. Drei davon haben den älteren Scanner SC-200. | |
| `paketquelle` | Liefert die Pakete `werkerterminal-<version>.tar.gz` und zeigt die Änderungshinweise | <http://localhost:8096> |
| `hallenmonitor` | Zeigt den Stand aller Terminals, zählt den Stillstand | <http://localhost:8095> |

Absichtlich so ausgeliefert: Die Version 2.4.0 bringt keinen Treiber für den
Scanner SC-200 mit. Die Pilotgruppe im Inventar enthält nur Terminals mit dem
SC-400, der Fehler zeigt sich deshalb erst im ersten Ring. Die Korrektur
2.4.1 bietet die Paketquelle erst an, nachdem der Hallenmonitor eine stehende
Station gemeldet hat, und dann mit 45 Sekunden Verzögerung.

Alle Dienste entstehen aus einem Abbild (`abbild/Dockerfile`). Zurück auf
Anfang geht es mit `docker compose down` und `docker compose up -d`.

Die Teilnehmenden laden den Stack als ZIP von der Kursseite. Das ZIP entsteht
aus diesem Ordner:

```bash
cd apps/voltrad-verteilung
rm -f ../../docs/assets/dateien/voltrad-verteilung.zip
zip -r ../../docs/assets/dateien/voltrad-verteilung.zip . -x "README.md" -x ".*" -x "*/.*" -x "*__pycache__*"
```
