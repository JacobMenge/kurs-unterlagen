# voltrad-kubernetes

Manifeste für die Praxisseite
[Kubernetes für Voltrad](../../docs/orchestrierung/praxis-kubernetes.md).
Voraussetzung ist ein lokaler Cluster, zum Beispiel der von Docker Desktop.

```bash
kubectl apply -f manifeste/
kubectl port-forward service/anzeige 8088:80
```

| Datei | Inhalt |
|---|---|
| `manifeste/1-programm.yaml` | ConfigMap mit dem Programm des Konfigurators (erzeugt) |
| `manifeste/2-deployment.yaml` | Deployment `konfigurator`: ein Pod, Version 3.1, Bereitschaftsprüfung. Diese Datei ändern die Teilnehmenden. |
| `manifeste/3-service.yaml` | Service `konfigurator` |
| `cloud/oeffentlich.yaml` | Nur für den Cluster in der Cloud: zwei Services vom Typ LoadBalancer vor Konfigurator und Clusteranzeige |
| `manifeste/4-anzeige.yaml` | Clusteranzeige mit Dienstkonto, Rechten, Deployment, Service und Programm (erzeugt) |

Die Clusteranzeige (<http://localhost:8088>) zeigt die Pods des
Konfigurators, schickt fünf Anfragen je Sekunde an den Service und zählt
Fehler und Ausfallzeit.

Absichtlich so gebaut: Die Version 3.2 wird nie bereit (`/bereit` antwortet
mit 503, im Protokoll steht „Preisliste 2027 fehlt“). Mit der
Bereitschaftsprüfung bleibt das Update deshalb stehen. Die Version 3.2.1
läuft.

Die Programme liegen lesbar im Ordner `programm/`. Nach einer Änderung dort
entstehen die beiden erzeugten Manifeste neu:

```bash
python3 bauen.py
```

Die Teilnehmenden laden den Ordner `manifeste` und die Datei `LIESMICH.txt`
als ZIP von der Kursseite. Die zweite Datei sorgt dafür, dass auch macOS
beim Entpacken einen Ordner `voltrad-kubernetes` anlegt:

```bash
cd apps/voltrad-kubernetes
rm -f ../../docs/assets/dateien/voltrad-kubernetes.zip
zip -r ../../docs/assets/dateien/voltrad-kubernetes.zip manifeste cloud LIESMICH.txt -x ".*" -x "*/.*"
```
