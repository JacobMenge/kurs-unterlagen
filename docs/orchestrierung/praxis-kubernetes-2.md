---
title: "Praxis: Kubernetes für Voltrad, Teil 2"
description: "Eine neue Version des Online-Konfigurators ohne Ausfall ausrollen: eine fehlerhafte Version an der Bereitschaftsprüfung scheitern lassen und zurücknehmen, die korrigierte Version im Rolling Update ausrollen, ein Update anhalten und fortsetzen, ohne Bereitschaftsprüfung vergleichen. Dazu ein Canary mit einem zweiten Deployment."
---

# Praxis: Kubernetes für Voltrad, Teil 2

Im [ersten Teil](praxis-kubernetes.md) habt ihr den Konfigurator in den
Cluster gebracht, einen Pod gelöscht und auf vier Pods skaliert. Heute kommt
eine neue Version dazu: In einer Bibliothek, die der Konfigurator nutzt, ist
eine kritische Sicherheitslücke bekannt geworden. Die Korrektur muss sofort
raus, mitten im Frühjahr, wenn jede Minute Ausfall Geld kostet. Ihr rollt die
Version aus und seht zu, was der Cluster daraus macht. Danach nehmt ihr ein
Update zurück, haltet eines an und vergleicht, was ohne
Bereitschaftsprüfung passiert.

!!! abstract "Ziel"
    Am Ende könnt ihr:

    - eine neue Version mit einem Rolling Update ausrollen und verfolgen
    - erklären, warum eine fehlerhafte Version keine Anfrage bekommt
    - ein Update mit einem Befehl zurücknehmen
    - ein Update anhalten, prüfen und fortsetzen
    - zeigen, was ohne Bereitschaftsprüfung passiert

    Für die Schnellen gibt es einen Bonus (ein Canary mit einem zweiten
    Deployment) und eine Denkaufgabe.

!!! warning "Teil 1 noch nicht fertig?"
    Dann geht ihr zuerst in den [ersten Teil](praxis-kubernetes.md). Oben auf
    der Seite steht, wie ihr wieder einsteigt. Danach macht ihr dort weiter,
    wo ihr aufgehört habt, bis einschließlich Station 6. Anschließend kommt
    ihr hierher und beginnt direkt mit Station 7. Station 0 braucht ihr dann
    nicht mehr, euer Cluster läuft schon.

    Die Stationen bauen aufeinander auf: Für Station 7 braucht ihr vier Pods
    mit der Version 3.1.

!!! note "Windows-Hinweis"
    Unter Windows nutzt ihr die **PowerShell** im Terminal von VS Code
    (**Terminal → Neues Terminal**, englisch **Terminal → New Terminal**).
    Die Befehle mit `kubectl` sind auf Windows, macOS und Linux gleich.

## Was ihr heute macht

| Station | Was passiert | Form | Zeit |
|---|---|---|---|
| 0 | Wieder einsteigen | wer Teil 1 fertig hat | 5 Min. |
| 7 | Eine neue Version, die nicht bereit wird | jede Person | 12 Min. |
| 8 | Die korrigierte Version, ohne Ausfall | jede Person | 8 Min. |
| 9 | Ein Update anhalten und fortsetzen | für die Schnellen | 10 Min. |
| 10 | Ohne Bereitschaftsprüfung | für die Schnellen | 10 Min. |
| Bonus | Ein Canary mit einem zweiten Deployment | für die Schnellen | 10 Min. |
| Denkaufgabe | Welche Strategie für welches System? | im Team | 10 Min. |

Pflicht sind die Stationen 7 und 8. Wer Teil 1 erst heute fertig macht, kommt
damit gut hin.

??? info "Rolling Update und Bereitschaftsprüfung in Kürze"
    | Begriff | Was er bedeutet |
    |---|---|
    | **Rolling Update** | Kubernetes tauscht die Pods nacheinander gegen die neue Version. Das passiert bei jeder Änderung an der Vorlage (`template`) im Deployment. |
    | **`maxSurge: 1`** | Während des Updates darf höchstens ein Pod mehr laufen als gewünscht, bei uns also fünf. |
    | **`maxUnavailable: 0`** | Es darf kein Pod weniger bereit sein als gewünscht. Ein alter Pod geht erst, wenn ein neuer bereit ist. |
    | **Bereitschaftsprüfung** (Readiness Probe) | Kubernetes fragt jeden Pod jede Sekunde unter `/bereit`, ob er arbeiten kann. Erst wenn er mit Erfolg antwortet, schickt ihm der Service Anfragen. |
    | **`progressDeadlineSeconds: 60`** | Kommt ein Update eine Minute lang nicht voran, gilt es als gescheitert. |

---

## Station 0: Wieder einsteigen (5 Minuten, wer Teil 1 fertig hat)

**Was ihr hier tut:** Ihr habt Teil 1 am Mittwoch geschafft und bringt
Cluster, Tunnel und Clusteranzeige wieder in Gang.

1. Startet **Docker Desktop** und wartet, bis unten in der Fußzeile
   Kubernetes als gestartet gemeldet wird. Habt ihr den Cluster am Mittwoch
   ausgeschaltet, schaltet ihn wieder ein wie in Station 1 von Teil 1.

2. Öffnet den Ordner `voltrad-kubernetes` in VS Code (**Datei → Ordner
   öffnen**). Links muss der Ordner `manifeste` direkt zu sehen sein. Habt
   ihr den Ordner nicht mehr, ladet die Datei
   [voltrad-kubernetes.zip](../assets/dateien/voltrad-kubernetes.zip){ download="voltrad-kubernetes.zip" }
   neu herunter und entpackt sie. Sie ist seit Mittwoch unverändert und
   enthält schon alle Versionen für heute.

3. Seht nach, was im Cluster läuft:

    ```bash
    kubectl get pods
    ```

    Steht dort `No resources found`, habt ihr am Mittwoch aufgeräumt. Dann
    wendet ihr die Dateien einfach neu an:

    ```bash
    kubectl apply -f manifeste/
    ```

4. Prüft in `manifeste/2-deployment.yaml` zwei Zeilen. Für Station 7 muss dort
   stehen:

    ```yaml
      replicas: 4                     # so viele Pods sollen laufen
    ```

    ```yaml
                  value: "3.1"        # diese Version des Konfigurators soll laufen
    ```

    Steht dort etwas anderes, ändert ihr es, speichert und wendet an.

5. Startet im **zweiten Terminal** den Tunnel zur Clusteranzeige neu:

    ```bash
    kubectl port-forward service/anzeige 8088:80
    ```

6. Öffnet die Clusteranzeige: <http://localhost:8088>. Dort laufen vier
   Pods mit der Version 3.1.

??? tip "Hinweis zu Station 0"
    Meldet `kubectl`, dass es keine Verbindung zum Server bekommt, läuft
    Kubernetes noch nicht. Die Tabelle [Wenn es klemmt](#wenn-es-klemmt)
    hilft weiter.

---

## Station 7: Eine neue Version, die nicht bereit wird (12 Minuten, jede Person)

**Was ihr hier tut:** Die Entwicklung liefert die Version 3.2. Sie schließt
die Sicherheitslücke und bringt schon die Preisliste für 2027 mit, die erst
ab Januar gilt. Ihr rollt sie aus und seht zu, wie der Cluster mit einer
Version umgeht, die nicht funktioniert.

1. Ändert in `manifeste/2-deployment.yaml` die Version:

    ```yaml
                  value: "3.2"        # diese Version des Konfigurators soll laufen
    ```

2. Klickt in der Clusteranzeige auf **Zähler zurücksetzen**. Speichern und
   anwenden:

    ```bash
    kubectl apply -f manifeste/
    ```

3. Verfolgt das Update im Terminal und gleichzeitig in der Clusteranzeige:

    ```bash
    kubectl rollout status deployment/konfigurator
    ```

    Der Befehl wartet gut eine Minute. Seht in dieser Zeit auf die
    Clusteranzeige.

    - Wie viele Pods laufen mit 3.2, in welchem Zustand sind sie?
    - Wie viele Pods laufen noch mit 3.1?
    - Wie viele Fehler zählt die Anzeige?
    - Was meldet `rollout status` am Ende?

    ??? info "Der Befehl im Einzelnen"
        - `rollout status` zeigt, wie weit ein Update ist. Der Befehl
          wartet, bis es fertig ist oder als gescheitert gilt.
        - Im Deployment steht `progressDeadlineSeconds: 60`. Kommt das
          Update eine Minute lang nicht voran, gilt es als gescheitert.

4. **Die Ursache suchen.** Lasst euch von jedem Pod die letzte Zeile seines
   Protokolls zeigen:

    ```bash
    kubectl logs -l app=konfigurator --prefix --tail=1
    ```

    Was meldet der Pod mit der Version 3.2?

    ??? info "Der Befehl im Einzelnen"
        - `logs` zeigt, was das Programm im Container ausgegeben hat.
        - `-l app=konfigurator` wählt alle Pods mit diesem Label.
        - `--prefix` stellt jeder Zeile den Namen des Pods voran.
        - `--tail=1` zeigt je Pod nur die letzte Zeile.

5. **Der Rückweg.** Nehmt das Update zurück:

    ```bash
    kubectl rollout undo deployment/konfigurator
    ```

    Was passiert in der Clusteranzeige mit dem Pod der Version 3.2?

6. In eurer Datei steht weiter `"3.2"`. Was würde beim nächsten
   `kubectl apply` passieren?

??? tip "Hinweis 1 zu Station 7"
    Die Zeile mit `value` ist tief eingerückt. Ändert nur die Zahl zwischen
    den Anführungszeichen.

??? tip "Hinweis 2 zu Station 7"
    Ein Pod bekommt erst Anfragen, wenn seine Bereitschaftsprüfung
    erfolgreich war. Seht in der Kachel nach, was unter der Version steht.

??? tip "Hinweis 3 zu Station 7"
    Im Deployment steht `maxUnavailable: 0`. Der Cluster nimmt deshalb
    keinen alten Pod weg, bevor ein neuer bereit ist.

Die Lösung besprechen wir gemeinsam nach der Praxiszeit.

---

## Station 8: Die korrigierte Version, ohne Ausfall (8 Minuten, jede Person)

**Was ihr hier tut:** Die Entwicklung hat die Preisliste nachgeliefert, das
ist die Version 3.2.1. Sie schließt die Sicherheitslücke ebenfalls. Ihr rollt sie aus und vergleicht mit der
[Praxis zur Softwareverteilung](praxis-softwareverteilung.md).

1. Ändert in `manifeste/2-deployment.yaml` die Version auf `"3.2.1"`.

2. Klickt in der Clusteranzeige auf **Zähler zurücksetzen**. Speichern,
   anwenden und verfolgen:

    ```bash
    kubectl apply -f manifeste/
    ```

    ```bash
    kubectl rollout status deployment/konfigurator
    ```

3. Seht dabei auf die Clusteranzeige.

    - Wie viele Pods gibt es während des Updates höchstens gleichzeitig?
    - Wie viele Fehler zählt die Anzeige?
    - Wie lange dauert das Update für vier Pods?

4. Lasst euch die bisherigen Stände des Deployments zeigen:

    ```bash
    kubectl rollout history deployment/konfigurator
    ```

    Jede Zeile ist eine **Revision**, ein Stand der Vorlage. Fehlt eine
    Nummer, zum Beispiel die 1, hat `undo` diesen Stand wieder eingesetzt und
    ihm dabei eine neue Nummer gegeben.

5. Vergleicht mit der Softwareverteilung: Dort habt ihr verteilt, geprüft,
   abgebrochen und zurückgenommen. Welche dieser Schritte hat hier der
   Cluster übernommen? Welche waren weiter eure Entscheidung?

??? tip "Hinweis 1 zu Station 8"
    Zählt in der Clusteranzeige die Kacheln, während das Update läuft. Eine
    Kachel mit „wird beendet“ zählt nicht mehr mit. Im Deployment steht dazu
    `maxSurge: 1`.

??? tip "Hinweis 2 zu Station 8"
    Geht die Schritte der Softwareverteilung einzeln durch: Wer hat hier
    entschieden, welche Version kommt? Wer hat geprüft, ob sie läuft? Wer
    hat zurückgenommen?

Die Lösung besprechen wir gemeinsam nach der Praxiszeit.

---

## Station 9: Ein Update anhalten und fortsetzen (10 Minuten, für die Schnellen)

**Was ihr hier tut:** Die Version 3.3 bringt Rabatte für Händler. Ihr startet
das Update und haltet es sofort wieder an. So läuft die neue Version erst bei
einem Teil der Pods. Ihr könnt sie in Ruhe ansehen.

1. Ändert in `manifeste/2-deployment.yaml` die Version auf `"3.3"` und
   speichert.

2. Klickt in der Clusteranzeige auf **Zähler zurücksetzen**. Gebt dann beide
   Befehle in **einer** Zeile ein, damit das Update sofort angehalten wird:

    ```bash
    kubectl apply -f manifeste/; kubectl rollout pause deployment/konfigurator
    ```

    ??? info "Der Befehl im Einzelnen"
        - Das Semikolon trennt zwei Befehle. Der zweite startet, sobald der
          erste fertig ist. Das gilt in der PowerShell und in bash gleich.
        - `rollout pause` hält das Update an. Pods mit der neuen Version
          bleiben, alle anderen behalten die alte Version.

3. Seht auf die Clusteranzeige und ins Terminal:

    ```bash
    kubectl get deployment konfigurator
    ```

    - Wie viele Pods laufen, mit welchen Versionen?
    - Welchen Anteil der Anfragen bekommt die neue Version?
    - Was bedeutet `UP-TO-DATE` in der Ausgabe?

4. Wartet eine Minute. Ändert sich etwas?

5. Setzt das Update fort und verfolgt es:

    ```bash
    kubectl rollout resume deployment/konfigurator
    ```

    ```bash
    kubectl rollout status deployment/konfigurator
    ```

6. Welche Strategie aus der Softwareverteilung habt ihr gerade von Hand
   nachgebaut?

??? tip "Hinweis 1 zu Station 9"
    `rollout status` wartet während der Pause vergeblich. Mit ++ctrl+c++
    brecht ihr ihn ab, das Update bleibt davon unberührt.

??? tip "Hinweis 2 zu Station 9"
    Der Service verteilt die Anfragen auf alle bereiten Pods, egal mit
    welcher Version. Zählt die Pods und rechnet.

??? tip "Hinweis 3 zu Station 9"
    Denkt an die drei Strategien vom Abend zur Softwareverteilung: Rolling
    Update, Blau-Grün und eine, bei der erst ein kleiner Anteil die neue
    Version sieht.

Die Lösung besprechen wir gemeinsam nach der Praxiszeit.

---

## Station 10: Ohne Bereitschaftsprüfung (10 Minuten, für die Schnellen)

**Was ihr hier tut:** Was wäre in Station 7 ohne die Bereitschaftsprüfung
passiert? Ihr schaltet sie ab und rollt noch einmal die fehlerhafte Version
aus.

1. Setzt in `manifeste/2-deployment.yaml` vor die fünf Zeilen von
   `readinessProbe:` bis `periodSeconds: 1` jeweils ein `#`. Die Einrückung
   bleibt, das Zeichen kommt direkt vor das erste Wort der Zeile.

    ```yaml
              #readinessProbe:         # die Bereitschaftsprüfung
                #httpGet:
                  #path: /bereit
                  #port: 8080
                #periodSeconds: 1
    ```

2. Tragt als Version wieder `"3.2"` ein.

3. Sagt vorher: Was meldet `rollout status`? Was zeigt die Clusteranzeige?

4. Zähler zurücksetzen, anwenden, verfolgen:

    ```bash
    kubectl apply -f manifeste/
    ```

    ```bash
    kubectl rollout status deployment/konfigurator
    ```

5. Nehmt das Update zurück:

    ```bash
    kubectl rollout undo deployment/konfigurator
    ```

6. Bringt eure Datei in Ordnung: die fünf `#` entfernen, als Version wieder
   die von vorher eintragen (nach Station 9 `"3.3"`, sonst `"3.2.1"`),
   speichern und anwenden.

??? tip "Hinweis zu Station 10"
    Ohne Bereitschaftsprüfung hält Kubernetes einen Pod für bereit, sobald
    sein Container gestartet ist. Achtet darauf, was `rollout status`
    meldet und was die Clusteranzeige gleichzeitig zählt.

Die Lösung besprechen wir gemeinsam nach der Praxiszeit.

---

## Bonus für die Schnellen

Die Bonus-Aufgaben haben ihre Musterlösung gleich dabei.

### Bonus: Ein Canary mit einem zweiten Deployment (10 Minuten)

In Station 9 habt ihr ein Update angehalten. Ein Canary geht auch dauerhaft:
Ein zweites, kleines Deployment mit der neuen Version steht neben dem
ersten. Beide tragen das Label `app: konfigurator`, also verteilt der Service
die Anfragen auf beide.

1. Legt in VS Code im Ordner `voltrad-kubernetes` eine neue Datei
   `canary.yaml` an, **nicht** im Ordner `manifeste`. Kopiert diesen Inhalt
   hinein und speichert:

    ```yaml
    # Ein Canary: ein zweites Deployment mit einem einzigen Pod und einer
    # neuen Version. Es trägt dasselbe Label app: konfigurator, deshalb
    # schickt der Service ihm einen Teil der Anfragen.

    apiVersion: apps/v1
    kind: Deployment
    metadata:
      name: konfigurator-canary
    spec:
      replicas: 1                     # ein Pod mit der neuen Version
      selector:
        matchLabels:
          app: konfigurator
          spur: canary
      template:
        metadata:
          labels:
            app: konfigurator         # daran erkennt der Service den Pod
            spur: canary              # daran erkennt dieses Deployment seine Pods
        spec:
          containers:
            - name: konfigurator
              image: python:3.12-alpine
              command: ["python", "-u", "/programm/konfigurator.py"]
              env:
                - name: VERSION
                  value: "3.4"        # die neue Version, die erst wenige sehen
              ports:
                - containerPort: 8080
              readinessProbe:
                httpGet:
                  path: /bereit
                  port: 8080
                periodSeconds: 1
              volumeMounts:
                - name: programm
                  mountPath: /programm
          volumes:
            - name: programm
              configMap:
                name: konfigurator-programm
    ```

2. Wendet nur diese Datei an:

    ```bash
    kubectl apply -f canary.yaml
    ```

3. Seht auf die Clusteranzeige. Wie viele Pods laufen, welchen Anteil der
   Anfragen bekommt die Version 3.4?

4. Wie bekommt die neue Version mehr Anteil? Probiert es aus.

5. Räumt den Canary wieder ab:

    ```bash
    kubectl delete -f canary.yaml
    ```

??? success "Musterlösung zum Bonus"
    Es laufen fünf Pods: vier aus dem Deployment `konfigurator` und einer aus
    `konfigurator-canary` mit der Version 3.4. Der Service verteilt auf alle
    fünf, die neue Version bekommt also rund jede fünfte Anfrage.

    Mehr Anteil bekommt sie über mehr Canary-Pods: `replicas: 2` in
    `canary.yaml` ergibt zwei von sechs, also rund ein Drittel. Läuft die
    neue Version gut, trägt man sie im Haupt-Deployment ein und löscht den
    Canary. Läuft sie schlecht, löscht man nur den Canary.

    Das ist die Strategie Canary aus der Softwareverteilung, gebaut aus
    Bausteinen, die ihr schon kennt: Deployment, Label und Service. Das
    zweite Label `spur: canary` sorgt dafür, dass das Canary-Deployment nur
    seinen eigenen Pod auswählt. Im Betrieb bekommt auch das Haupt-Deployment
    ein eigenes Label, zum Beispiel `spur: stabil`.

### Denkaufgabe: Welche Strategie für welches System? (10 Minuten)

Voltrad hat vier Änderungen geplant. Entscheidet im Team für jede, wie ihr
sie ausrollt: Rolling Update, Canary, Blau-Grün oder Ringe. Begründet in
einem Satz.

| Änderung | Was es ist |
|---|---|
| Konfigurator 3.3 | Händlerrabatte, vier gleiche Pods im Cluster, die Daten ändern sich nicht |
| Neue Händlersuche | eine neue Funktion, unsicher, ob sie den Händlern gefällt |
| Händlerportal, neue Hauptversion | muss im Notfall in Sekunden zurück, die Datenbank bleibt gleich |
| ERP-Programm | Update auf 280 Arbeitsplätzen im Werk und im Büro |

??? success "Musterlösung zur Denkaufgabe"
    | Änderung | Strategie | Warum |
    |---|---|---|
    | Konfigurator 3.3 | Rolling Update | Mehrere gleiche Pods, die Daten ändern sich nicht. Kubernetes tauscht einen nach dem anderen. |
    | Neue Händlersuche | Canary | Erst 30 der 600 Händler sehen sie. Fehler treffen wenige, die Messwerte zeigen, ob es weitergeht. |
    | Händlerportal, neue Hauptversion | Blau-Grün | Die neue Umgebung steht fertig daneben und wird geprüft. Umschalten und zurückschalten in Sekunden. |
    | ERP-Programm | Ringe, ohne Kubernetes | Arbeitsplätze laufen nicht im Cluster. Verteilt wird mit einem Werkzeug, Ring für Ring. |

    Die Strategie folgt aus dem System: wie viele Kopien es gibt, wer
    betroffen ist und wie schnell es zurück muss. Kubernetes bringt das
    Rolling Update mit. Canary und Blau-Grün baut man aus Deployments und
    Services.

---

## Aufräumen

Am Mittwoch arbeiten wir mit einem Cluster in der Cloud. Den Cluster in
Docker Desktop braucht ihr dafür nicht. Wer aufräumen will, beendet zuerst die
Tunnel in den anderen Terminals mit ++ctrl+c++ und entfernt dann alles, was
die Dateien angelegt haben:

```bash
kubectl delete -f manifeste/
```

Habt ihr den Bonus gemacht und den Canary nicht gelöscht:

```bash
kubectl delete -f canary.yaml
```

Den Cluster selbst schaltet ihr in Docker Desktop aus, so wie am Ende von
[Teil 1](praxis-kubernetes.md#aufraumen) beschrieben. Das spart
Arbeitsspeicher.

---

## Wenn es klemmt

| Was ihr seht | Woran es liegt | Was hilft |
|---|---|---|
| `The connection to the server localhost:8080 was refused` oder eine ähnliche Meldung mit Port 6443 | Kubernetes ist nicht eingeschaltet oder noch nicht gestartet | In Docker Desktop prüfen, ob Kubernetes läuft. Dann `kubectl config use-context docker-desktop`. |
| `No resources found in default namespace.` | Am Mittwoch wurde aufgeräumt | `kubectl apply -f manifeste/`, dann replicas und Version prüfen wie in Station 0. |
| Der Browser erreicht `localhost:8088` nicht | Der Tunnel läuft nicht | Im zweiten Terminal `kubectl port-forward service/anzeige 8088:80` neu starten. |
| `error parsing ... yaml: line ...` | Eine Zeile ist falsch eingerückt | Die genannte Zeile mit den Zeilen darüber vergleichen. Nur Leerzeichen, keine Tabulatoren. |
| Nach `rollout undo` kommt die alte Version beim nächsten `apply` zurück | In der Datei steht noch die Version, die ihr zurückgenommen habt | Die Datei ändern. `undo` ändert nur den Cluster. |
| `rollout status` wartet und wartet | Das Update ist angehalten (Station 9) oder kommt nicht voran (Station 7) | In Station 7 ist das gewollt: Nach gut einer Minute meldet der Befehl, dass das Update gescheitert ist. Bei einer Pause mit ++ctrl+c++ abbrechen und `kubectl rollout resume deployment/konfigurator`. |
| Mehr als vier Pods, gemischte Versionen | Ein Update ist angehalten oder der Canary läuft noch | `kubectl get deployment` zeigt, welches Deployment welche Pods hat. Fortsetzen mit `resume`, Canary löschen mit `kubectl delete -f canary.yaml`. |
| Alles ist durcheinander | | `kubectl delete -f manifeste/`, die Datei `2-deployment.yaml` neu aus der ZIP-Datei holen, replicas auf 4 setzen und bei Station 7 neu beginnen. |

---

## Was ihr zur Auswertung mitbringt

1. Wie viele Pods liefen in Station 7 mit 3.2, in welchem Zustand? Was meldete
   `rollout status`?
2. Wie viele Pods gab es in Station 8 höchstens gleichzeitig? Wie viele
   Fehler?
3. Wie viele Pods liefen während der Pause in Station 9, mit welchen
   Versionen?
4. Was meldete `rollout status` in Station 10, was die Clusteranzeige?
5. Denkfrage: Welche Strategien aus der Softwareverteilung habt ihr heute
   wiedergefunden?

---

## Weiterlesen

- [Praxis: Kubernetes für Voltrad, Teil 1](praxis-kubernetes.md): Cluster,
  Deployment, Service, Selbstheilung und Skalieren
- [Softwareverteilung & Deployment](softwareverteilung.md): Ringe, Rolling
  Update, Blau-Grün und Canary
- [Container-Orchestrierung (Kubernetes)](kubernetes-grundlagen.md): die
  Begriffe und der Regelkreis aus Soll und Ist
