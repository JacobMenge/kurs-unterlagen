# Voltrad Konfigurator

Der Online-Konfigurator der Voltrad GmbH, stark vereinfacht. Er zeigt die
Modelle mit ihren Preisen und hat einen Verwaltungsbereich mit Passwort.

| Datei | Inhalt |
|---|---|
| `konfigurator.py` | Das Programm |
| `VERSION` | Die Versionsnummer. Ab 3.2 gelten die Preise für 2027 |
| `preisliste-2026.json`, `preisliste-2027.json` | Die Preislisten |
| `Dockerfile` | Das Rezept für das Image |
| `.github/workflows/pipeline.yml` | Die Pipeline: prüfen, Image bauen und testen, in die Registry legen |

Jede Änderung auf `main` startet die Pipeline. Nur ein Image, das den Test
besteht, landet in der GitHub Container Registry.

Selbst starten, wenn Docker läuft:

```bash
docker run -d -p 8080:8080 -e ADMIN_PASSWORT=geheim ghcr.io/EUER-NAME/voltrad-konfigurator:3.1
```

Danach im Browser: <http://localhost:8080>
