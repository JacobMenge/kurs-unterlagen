---
title: "Praxis: Kubernetes für Voltrad"
description: "Den Online-Konfigurator in einem lokalen Kubernetes-Cluster betreiben: Cluster in Docker Desktop einschalten, Deployment und Service anwenden, einen Pod löschen und der Selbstheilung zusehen, auf vier Pods skalieren, eine fehlerhafte Version an der Bereitschaftsprüfung scheitern lassen und eine korrigierte Version ohne Ausfall ausrollen."
---

# Praxis: Kubernetes für Voltrad

Der Online-Konfigurator von Voltrad läuft bisher auf einem einzigen Server.
Im Frühjahr kommen viermal so viele Besucher wie im Rest des Jahres. Fällt
der Server dann aus, kostet jede Stunde 900 Euro.

In der [Praxis zur Softwareverteilung](praxis-softwareverteilung.md) habt
ihr jeden Schritt selbst ausgelöst: verteilen, prüfen, abbrechen,
zurücknehmen. Heute übernimmt ein Cluster diese Schritte. Ihr schaltet
Kubernetes in Docker Desktop ein, bringt den Konfigurator hinein und seht
zu, was der Cluster allein tut: einen ausgefallenen Pod ersetzen, auf vier
Pods wachsen und eine fehlerhafte Version aufhalten.

!!! abstract "Ziel"
    Am Ende könnt ihr:

    - einen lokalen Kubernetes-Cluster einschalten und mit `kubectl` prüfen
    - eine Anwendung mit Deployment und Service in den Cluster bringen
    - zeigen, wie der Cluster einen ausgefallenen Pod ersetzt
    - eine Anwendung über eine Zahl in einer Datei skalieren
    - eine neue Version ausrollen, einen Fehler erkennen und zurücknehmen

    Für die Schnellen gibt es vier Bonus-Aufgaben und eine Denkaufgabe.

!!! note "Windows-Hinweis"
    Unter Windows nutzt ihr die **PowerShell** im Terminal von VS Code
    (**Terminal → Neues Terminal**, englisch **Terminal → New Terminal**).
    Die Befehle mit `kubectl` sind auf Windows, macOS und Linux gleich.
    **Docker Desktop** muss gestartet sein, `kubectl` bringt es mit.

!!! tip "So arbeitet ihr heute"
    Die Stationen 1 bis 5 macht jede Person am eigenen Rechner. Im Raum teilt
    immer eine Person ihren Bildschirm, die anderen bauen mit. Station 6
    macht ihr im Team. Ihr braucht zwei Terminals: In einem läuft ab
    Station 2 ein Befehl dauerhaft weiter, im anderen arbeitet ihr. Die
    Stationen bauen aufeinander auf, haltet deshalb die Reihenfolge ein.

??? info "Kubernetes, kubectl und die Clusteranzeige in Kürze"
    | | Kubernetes | kubectl | Clusteranzeige |
    |---|---|---|---|
    | **Was das ist** | Eine Plattform, die Container auf mehreren Rechnern betreibt. Man beschreibt den gewünschten Zustand, sie stellt ihn her und hält ihn. | Das Kommandozeilenprogramm für Kubernetes. Es spricht über HTTPS mit dem Cluster. | Eine Seite der Übung, die alle Pods des Konfigurators zeigt und laufend Anfragen an ihn schickt. |
    | **Warum gerade das** | Kubernetes ist der verbreitete Standard für den Betrieb von Containern. Docker Desktop bringt einen kleinen Cluster mit. | Jeder Cluster wird so bedient, ob auf dem eigenen Rechner oder in der Cloud. | Ihr seht sofort, was ein Befehl im Cluster bewirkt und ob dabei Anfragen verloren gehen. |
    | **So arbeiten wir heute damit** | Eine Datei ändern und anwenden. | `apply`, `get`, `delete`, `rollout`. | Zusehen, Pods beenden, Fehler zählen. |

    Der Cluster in Docker Desktop hat einen einzigen Knoten: euren Rechner.
    Im Betrieb sind es mehrere Rechner. Was ihr heute tut, funktioniert dort
    genauso.

## Was ihr heute macht

| Station | Was passiert | Form | Zeit |
|---|---|---|---|
| 1 | Den Cluster einschalten und prüfen | jede Person | 12 Min. |
| 2 | Den Konfigurator in den Cluster bringen | jede Person | 10 Min. |
| 3 | Selbstheilung: einen Pod löschen | jede Person | 8 Min. |
| 4 | Skalieren: vier Pods für das Frühjahr | jede Person | 8 Min. |
| 5 | Eine neue Version, die nicht bereit wird | jede Person | 12 Min. |
| 6 | Die korrigierte Version, ohne Ausfall | im Team | 8 Min. |

![Zielbild: kubectl spricht mit dem Cluster, das Deployment hält vier Pods des Konfigurators, der Service verteilt die Anfragen, die Clusteranzeige zeigt alles im Browser](../assets/diagramme/k8s-zielbild.png){ .diagramm }

## Die Dateien und die drei Handgriffe

Im Ordner `manifeste` liegen vier Dateien. Jede beschreibt, was im Cluster
vorhanden sein soll. Ihr ändert heute nur eine davon.

| Datei | Was sie beschreibt |
|---|---|
| `manifeste/1-programm.yaml` | das Programm des Konfigurators |
| `manifeste/2-deployment.yaml` | das **Deployment**: wie viele Pods, welche Version. **Diese Datei ändert ihr.** |
| `manifeste/3-service.yaml` | den **Service**: die feste Adresse vor den Pods |
| `manifeste/4-anzeige.yaml` | die Clusteranzeige |

Bei jeder Änderung kommen dieselben drei Handgriffe:

1. **Ändern und speichern** in VS Code.
2. **Anwenden.** Kubernetes vergleicht die Dateien mit dem Cluster und
   ändert nur, was abweicht:

    ```bash
    kubectl apply -f manifeste/
    ```

3. **Nachsehen** in der Clusteranzeige unter <http://localhost:8088> oder im
   Terminal:

    ```bash
    kubectl get pods
    ```

??? info "Die Befehle im Einzelnen"
    - `kubectl` schickt jeden Befehl über HTTPS an den Cluster.
    - `apply -f manifeste/` liest alle Dateien im Ordner `manifeste` und
      bringt den Cluster auf diesen Stand. `-f` steht für „file“.
    - Hinter jeder Zeile der Antwort steht, was geschehen ist: `created`
      für neu angelegt, `configured` für geändert, `unchanged` für nichts
      zu tun.
    - `get pods` listet die Pods auf. `READY 1/1` heißt: Der Container im
      Pod läuft und ist bereit.

??? info "Warum das Programm in einer Datei steckt"
    Im Betrieb wäre jede Version des Konfigurators ein eigenes Image, zum
    Beispiel `konfigurator:3.2`. Dafür müsstet ihr Images bauen und in eine
    Registry laden. Damit das entfällt, liegt das Programm hier als Text in
    `1-programm.yaml` und die Version ist eine Einstellung im Deployment.
    Für Kubernetes ist das dasselbe: Jede Änderung an der Vorlage der Pods
    löst ein Rolling Update aus.

---

## Station 1: Den Cluster einschalten und prüfen (12 Minuten, jede Person)

**Was ihr hier tut:** Ihr schaltet den Cluster ein, den Docker Desktop
mitbringt. Mit `kubectl` prüft ihr, ob er antwortet.

1. Öffnet **Docker Desktop**. Klickt oben rechts auf das Zahnrad
   (**Settings**), dann links auf **Kubernetes**.

2. Schaltet **Enable Kubernetes** ein und bestätigt unten rechts mit
   **Apply & restart**. In manchen Versionen heißt die Schaltfläche nur
   **Apply**. Fragt Docker Desktop nach, ob es den Cluster installieren
   soll, bestätigt ihr mit **Install**.

    Beim ersten Mal lädt Docker Desktop die Bestandteile des Clusters. Das
    dauert je nach Leitung einige Minuten.

3. Wartet, bis unten links in Docker Desktop neben **Engine running** auch
   **Kubernetes running** steht.

4. Öffnet in VS Code ein Terminal und wählt den Cluster von Docker Desktop:

    ```bash
    kubectl config use-context docker-desktop
    ```

    ??? info "Der Befehl im Einzelnen"
        - `kubectl` kann mehrere Cluster kennen. Der Cluster, mit dem es
          gerade spricht, heißt **Kontext**.
        - `config use-context docker-desktop` wählt den Cluster von Docker
          Desktop. Die Antwort lautet `Switched to context "docker-desktop".`

5. Prüft, ob der Cluster antwortet:

    ```bash
    kubectl get nodes
    ```

    In der Spalte `STATUS` steht **Ready**.

    - Wie heißt der Knoten eures Clusters?
    - Welche Rolle steht in der Spalte `ROLES`?

    ??? info "Der Befehl im Einzelnen"
        - `get nodes` listet die Knoten auf, also die Rechner des Clusters.
        - Euer Cluster hat einen einzigen Knoten. Er ist Steuerungsebene und
          Arbeitsknoten zugleich.

6. Ladet die Datei
   [voltrad-kubernetes.zip](../assets/dateien/voltrad-kubernetes.zip){ download="voltrad-kubernetes.zip" }
   herunter und entpackt sie.

    === "Windows"

        Rechtsklick auf die Datei, dann **Alle extrahieren**. Es entsteht ein
        Ordner `voltrad-kubernetes`.

    === "macOS"

        Doppelklick auf die Datei. Es entsteht ein Ordner
        `voltrad-kubernetes`.

7. Öffnet den Ordner in VS Code über **Datei → Ordner öffnen**. Links im
   Explorer von VS Code muss der Ordner `manifeste` direkt zu sehen sein.
   Seht ihr stattdessen nur einen zweiten Ordner `voltrad-kubernetes`, habt
   ihr eine Ebene zu hoch geöffnet.

??? warning "Kein Docker Desktop, zum Beispiel unter Linux?"
    Dann nehmt ihr **minikube**. Die Einrichtung steht unter
    [Installation](../kubernetes-praxis/03-installation.md). Nach
    `minikube start` laufen alle Befehle dieser Seite genauso. Schritt 4
    entfällt, minikube wählt seinen Kontext selbst.

??? tip "Hinweis 1 zu Station 1"
    Bleibt Kubernetes länger als fünf Minuten auf **Starting**, hilft meist
    ein Neustart von Docker Desktop über das Symbol in der Taskleiste.

??? tip "Hinweis 2 zu Station 1"
    Meldet `kubectl`, dass es den Kontext nicht gibt, ist Kubernetes noch
    nicht fertig gestartet. Die Tabelle [Wenn es klemmt](#wenn-es-klemmt)
    hilft weiter.

Die Lösung besprechen wir gemeinsam nach der Praxiszeit.

---

## Station 2: Den Konfigurator in den Cluster bringen (10 Minuten, jede Person)

**Was ihr hier tut:** Ihr lest das Deployment, wendet alle vier Dateien an
und öffnet die Clusteranzeige.

![Das Deployment im Einzelnen: Zahl der Pods, Regeln für das Update, Vorlage mit Image, Version und Bereitschaftsprüfung](../assets/diagramme/k8s-manifest.png){ .diagramm }

1. Öffnet in VS Code die Datei `manifeste/2-deployment.yaml` und lest sie
   durch.

    - Wie viele Pods soll es geben?
    - Welche Version des Konfigurators soll laufen?
    - Welche Adresse fragt die Bereitschaftsprüfung ab?

2. Wendet alle Dateien an:

    ```bash
    kubectl apply -f manifeste/
    ```

    Die Antwort hat neun Zeilen, jede endet auf `created`.

3. Seht den Pods beim Starten zu:

    ```bash
    kubectl get pods
    ```

    Wiederholt den Befehl, bis bei beiden Pods `1/1` und `Running` steht.
    Beim ersten Mal lädt der Cluster das Image `python:3.12-alpine`, das
    dauert einen Augenblick.

4. Öffnet ein **zweites Terminal** (in VS Code das Pluszeichen oben rechts
   im Terminal) und startet dort die Verbindung zur Clusteranzeige:

    ```bash
    kubectl port-forward service/anzeige 8088:80
    ```

    Der Befehl läuft weiter, solange das Terminal offen ist. Lasst es offen
    und arbeitet im ersten Terminal weiter.

    ??? info "Der Befehl im Einzelnen"
        - Ein Service ist zunächst nur innerhalb des Clusters erreichbar.
        - `port-forward service/anzeige 8088:80` baut einen Tunnel: Port
          8088 auf eurem Rechner führt zu Port 80 des Service `anzeige`.
        - Beenden könnt ihr den Tunnel mit ++ctrl+c++.

5. Öffnet die **Clusteranzeige** im Browser: <http://localhost:8088>

    ![Die Clusteranzeige: Zähler für Pods, Antworten und Fehler, darunter die Pods als Kacheln und die Verteilung der Antworten](../assets/diagramme/k8s-foto-anzeige.png){ .diagramm }

    Das Foto zeigt den Stand nach Station 4. Markierung 1 sind die Zähler,
    Markierung 2 ist die Kachel eines Pods, Markierung 3 beendet diesen Pod,
    Markierung 4 zeigt, welcher Pod wie viele Anfragen beantwortet hat.
    Unter Markierung 5 stehen die Ereignisse.

    - Wie viele Pods sind bereit, wie viele sollen es sein?
    - Wie viele Anfragen wurden in den letzten 30 Sekunden beantwortet?
    - Wer hat sie beantwortet?

6. Seht euch an, was im Cluster angelegt wurde:

    ```bash
    kubectl get deployment,service
    ```

    Was steht beim Deployment `konfigurator` in der Spalte `READY`?

??? tip "Hinweis 1 zu Station 2"
    In der Datei stehen die drei Antworten hinter `replicas`, hinter
    `VERSION` und unter `readinessProbe`.

??? tip "Hinweis 2 zu Station 2"
    Steht bei einem Pod `ContainerCreating`, lädt der Cluster noch das
    Image. Steht dort länger als zwei Minuten `ImagePullBackOff`, hilft die
    Tabelle [Wenn es klemmt](#wenn-es-klemmt).

??? tip "Hinweis 3 zu Station 2"
    Bleibt die Seite im Browser leer, läuft der Befehl mit `port-forward`
    nicht mehr. Startet ihn im zweiten Terminal neu.

Die Lösung besprechen wir gemeinsam nach der Praxiszeit.

---

## Station 3: Selbstheilung (8 Minuten, jede Person)

**Was ihr hier tut:** Ihr löscht den einzigen Pod des Konfigurators und
seht zu, was der Cluster daraus macht.

1. Klickt in der Clusteranzeige auf **Zähler zurücksetzen**. Sagt vorher:
   Was passiert, wenn der einzige Pod verschwindet?

2. Löscht den Pod und seht dabei auf die Clusteranzeige:

    ```bash
    kubectl delete pod -l app=konfigurator
    ```

    ??? info "Der Befehl im Einzelnen"
        - `delete pod` löscht Pods.
        - `-l app=konfigurator` wählt alle Pods mit diesem Label. Das Label
          steht im Deployment unter `template`.
        - Der Befehl kehrt zurück, sobald der Pod beendet ist.

3. Lest die Clusteranzeige:

    - Was ist mit dem gelöschten Pod passiert, was ist neu?
    - Wie lange war der Konfigurator nicht erreichbar?
    - Was steht unter **Ereignisse**?

4. Seht im Terminal nach:

    ```bash
    kubectl get pods
    ```

    Vergleicht Name und Alter des Pods mit dem Stand vor dem Löschen.

5. Niemand hat einen neuen Pod gestartet. Wer war es?

??? tip "Hinweis 1 zu Station 3"
    Der Name eines Pods endet auf fünf zufällige Zeichen. Ein neuer Pod hat
    andere.

??? tip "Hinweis 2 zu Station 3"
    Die Ausfallzeit steht in der Clusteranzeige oben rechts.

??? tip "Hinweis 3 zu Station 3"
    Im Deployment steht `replicas: 1`. Vergleicht das mit dem Zähler oben
    links in der Clusteranzeige, während der Pod fehlt.

Die Lösung besprechen wir gemeinsam nach der Praxiszeit.

---

## Station 4: Skalieren (8 Minuten, jede Person)

**Was ihr hier tut:** Im Frühjahr braucht der Konfigurator vier Instanzen
statt einer. Ihr ändert eine Zahl und prüft, was ein Ausfall jetzt noch
bewirkt.

1. Ändert in `manifeste/2-deployment.yaml` die Zahl der Pods:

    ```yaml
      replicas: 4                     # so viele Pods sollen laufen
    ```

2. Speichern und anwenden:

    ```bash
    kubectl apply -f manifeste/
    ```

    Welche Zeile der Antwort endet nicht auf `unchanged`?

3. Seht auf die Clusteranzeige.

    - Wie viele Pods laufen nach zehn Sekunden?
    - Wie verteilen sich die Antworten auf die Pods?

4. Klickt auf **Zähler zurücksetzen**. Klickt dann bei einem der vier Pods
   auf **beenden**.

    - Wie viele Fehler zählt die Anzeige diesmal?
    - Wie lange war der Konfigurator nicht erreichbar?

5. Vergleicht mit Station 3: Warum ist das Ergebnis ein anderes?

??? tip "Hinweis 1 zu Station 4"
    `replicas` steht in der Datei mit zwei Leerzeichen davor. Die Einrückung
    bleibt, ihr ändert nur die Zahl.

??? tip "Hinweis 2 zu Station 4"
    Der Balken unter den Kacheln zeigt je Pod ein Feld. Seine Breite ist der
    Anteil an den Antworten der letzten 30 Sekunden.

??? tip "Hinweis 3 zu Station 4"
    Fragt euch, wer die Anfragen beantwortet, während der vierte Pod neu
    startet.

Die Lösung besprechen wir gemeinsam nach der Praxiszeit.

---

## Station 5: Eine neue Version, die nicht bereit wird (12 Minuten, jede Person)

**Was ihr hier tut:** Die Entwicklung liefert die Version 3.2 mit den
Preisen für 2027. Ihr rollt sie aus und seht zu, wie der Cluster mit einer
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

    Der Befehl wartet bis zu einer Minute. Seht in dieser Zeit auf die
    Clusteranzeige.

    - Wie viele Pods laufen mit 3.2, in welchem Zustand sind sie?
    - Wie viele Pods laufen noch mit 3.1?
    - Wie viele Fehler zählt die Anzeige?
    - Was meldet `rollout status` am Ende?

    ??? info "Der Befehl im Einzelnen"
        - `rollout status` zeigt, wie weit ein Update ist. Der Befehl
          wartet, bis es fertig ist.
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
        - `-l app=konfigurator` wählt wieder alle Pods mit diesem Label.
        - `--prefix` stellt jeder Zeile den Namen des Pods voran.
        - `--tail=1` zeigt je Pod nur die letzte Zeile.

5. **Der Rückweg.** Nehmt das Update zurück:

    ```bash
    kubectl rollout undo deployment/konfigurator
    ```

    Was passiert in der Clusteranzeige mit dem Pod der Version 3.2?

6. In eurer Datei steht weiter `"3.2"`. Was würde beim nächsten
   `kubectl apply` passieren?

??? tip "Hinweis 1 zu Station 5"
    Die Zeile mit `value` ist tief eingerückt. Ändert nur die Zahl zwischen
    den Anführungszeichen.

??? tip "Hinweis 2 zu Station 5"
    Ein Pod bekommt erst Anfragen, wenn seine Bereitschaftsprüfung
    erfolgreich war. Seht in der Kachel nach, was unter der Version steht.

??? tip "Hinweis 3 zu Station 5"
    Im Deployment steht `maxUnavailable: 0`. Der Cluster nimmt deshalb
    keinen alten Pod weg, bevor ein neuer bereit ist.

Die Lösung besprechen wir gemeinsam nach der Praxiszeit.

---

## Station 6: Die korrigierte Version, ohne Ausfall (8 Minuten, im Team)

**Was ihr hier tut:** Die Entwicklung hat die Preisliste nachgeliefert, das
ist die Version 3.2.1. Ihr rollt sie aus und vergleicht mit Montag. Eine
Person teilt Terminal und Clusteranzeige.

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

5. Haltet für die Auswertung fest: Am Montag habt ihr verteilt, geprüft,
   abgebrochen und zurückgenommen. Welche dieser Schritte hat heute der
   Cluster übernommen? Welche waren weiter eure Entscheidung?

??? tip "Hinweis 1 zu Station 6"
    Zählt in der Clusteranzeige die Kacheln, während das Update läuft. Im
    Deployment steht dazu `maxSurge: 1`.

??? tip "Hinweis 2 zu Station 6"
    Geht die Schritte von Montag einzeln durch: Wer hat heute entschieden,
    welche Version kommt? Wer hat geprüft, ob sie läuft? Wer hat
    zurückgenommen?

Die Lösung besprechen wir gemeinsam nach der Praxiszeit.

---

## Bonus für die Schnellen

Die Bonus-Aufgaben haben ihre Musterlösung gleich dabei.

### Bonus 1: Der Befehl und die Datei (5 Minuten)

Im Mai braucht der Konfigurator nur noch zwei Instanzen. Eine Kollegin
stellt das schnell mit einem Befehl ein.

1. Skaliert per Befehl:

    ```bash
    kubectl scale deployment/konfigurator --replicas=2
    ```

2. Seht auf die Clusteranzeige. Wie viele Pods laufen?
3. Wendet danach die Dateien an, ohne sie zu ändern:

    ```bash
    kubectl apply -f manifeste/
    ```

4. Wie viele Pods laufen jetzt? Was folgt daraus für die Arbeit im Team?

??? success "Musterlösung zu Bonus 1"
    Nach `scale` laufen zwei Pods, nach `apply` wieder vier. In der Datei
    steht `replicas: 4`. Die Datei gewinnt.

    Wer von Hand am Cluster ändert, was auch in einer Datei steht, verliert
    seine Änderung beim nächsten `apply`. Im Team ändert man deshalb die
    Datei, legt sie in Git ab und wendet sie an. So steht immer fest, was
    gelten soll. Dasselbe habt ihr bei Terraform gesehen.

### Bonus 2: Ohne Bereitschaftsprüfung (8 Minuten)

Was wäre in Station 5 ohne die Bereitschaftsprüfung passiert?

1. Setzt in `manifeste/2-deployment.yaml` vor die fünf Zeilen von
   `readinessProbe:` bis `periodSeconds: 1` jeweils ein `#`. Die Einrückung
   bleibt, das Zeichen kommt direkt vor das erste Wort der Zeile.
2. Tragt als Version wieder `"3.2"` ein.
3. Sagt vorher: Was meldet `rollout status`? Was zeigt die Clusteranzeige?
4. Zähler zurücksetzen, anwenden, verfolgen:

    ```bash
    kubectl apply -f manifeste/
    ```

    ```bash
    kubectl rollout status deployment/konfigurator
    ```

5. Nehmt das Update zurück und bringt eure Datei in Ordnung: die fünf `#`
   entfernen, Version `"3.2.1"`, anwenden.

    ```bash
    kubectl rollout undo deployment/konfigurator
    ```

??? success "Musterlösung zu Bonus 2"
    `rollout status` meldet nach wenigen Sekunden `successfully rolled
    out`. Alle vier Pods laufen mit 3.2 und gelten als bereit. Die
    Clusteranzeige zählt trotzdem nur noch Fehler: Der Konfigurator ist
    vollständig ausgefallen.

    Ohne Bereitschaftsprüfung hält Kubernetes einen Pod für bereit, sobald
    sein Container gestartet ist. Ob das Programm darin arbeitet, weiß der
    Cluster nicht. Die Bereitschaftsprüfung ist dasselbe wie die
    Funktionsprüfung im Playbook vom Montag: Erst sie macht aus „gestartet“
    ein „funktioniert“.

### Bonus 3: In einen Pod hineinsehen (5 Minuten)

1. Lasst euch zu jedem Pod mehr anzeigen:

    ```bash
    kubectl get pods -o wide
    ```

    Welche zwei Spalten sind neu und sagen etwas über das Netz und den
    Rechner?

2. Lasst euch die Geschichte der Pods erzählen:

    ```bash
    kubectl describe pod -l app=konfigurator
    ```

    Unter `Events` steht am Ende jedes Pods, was mit ihm geschehen ist.
    Welche Schritte findet ihr?

??? success "Musterlösung zu Bonus 3"
    `-o wide` zeigt zusätzlich die IP-Adresse jedes Pods und den Knoten,
    auf dem er läuft. Jeder Pod hat eine eigene Adresse. Sie ändert sich
    mit jedem neuen Pod, deshalb steht davor der Service mit seiner festen
    Adresse.

    Unter `Events` stehen die Schritte eines Starts: `Scheduled` (einem
    Knoten zugewiesen), `Pulled` (Image vorhanden), `Created` und
    `Started`. Danach folgt bei jedem Pod einige Male die Warnung
    `Readiness probe failed` mit `connection refused`: In den ersten drei
    Sekunden lädt der Konfigurator noch und antwortet nicht. Bei einem Pod
    der Version 3.2 stünde dort dauerhaft der Statuscode 503.

### Bonus 4: Der Konfigurator im Browser (5 Minuten)

Bisher habt ihr den Konfigurator nur über die Clusteranzeige gesehen.

1. Öffnet ein drittes Terminal und baut einen Tunnel zum Service des
   Konfigurators:

    ```bash
    kubectl port-forward service/konfigurator 8089:80
    ```

2. Öffnet <http://localhost:8089> und ladet die Seite mehrmals neu.
   Antwortet jedes Mal ein anderer Pod?
3. Die Clusteranzeige zeigt, dass alle vier Pods Anfragen bekommen. Warum
   seht ihr im Browser etwas anderes?

??? success "Musterlösung zu Bonus 4"
    Im Browser antwortet immer derselbe Pod. `port-forward` sucht sich beim
    Start einen Pod des Service aus und bleibt bei ihm. Der Tunnel ist ein
    Werkzeug zum Nachsehen, kein Lastverteiler.

    Die Clusteranzeige läuft selbst im Cluster und spricht den Service über
    seine Adresse im Cluster an. Dort verteilt Kubernetes jede neue
    Verbindung auf einen der bereiten Pods. Für Zugriffe von außen gibt es
    im Betrieb einen Lastverteiler vor dem Cluster oder einen Ingress.

### Denkaufgabe: Braucht Voltrad Kubernetes? (10 Minuten)

Frau Vogt fragt, ob Voltrad seine Systeme künftig in Kubernetes betreiben
soll. Beurteilt jedes der fünf Systeme: ja, nein oder unter welcher
Bedingung? Begründet in einem Satz.

| System | Was es ist |
|---|---|
| Online-Konfigurator | Webanwendung, im Frühjahr vierfache Last, soll in die Cloud |
| Händlerportal | Webanwendung für 600 Händler, gleichmäßige Last |
| ERP-DB | Windows Server mit SQL Server, eine Datenbank |
| MES-01 | Fertigungsleitsystem des Herstellers, Windows Server, steuert die Montage |
| FILE-01 | Dateiserver mit 2 TB |

??? success "Musterlösung zur Denkaufgabe"
    | System | Urteil | Begründung |
    |---|---|---|
    | Online-Konfigurator | ja, als verwalteter Dienst in der Cloud | Die Last schwankt stark, mehrere gleiche Instanzen sind möglich, ein Ausfall im Frühjahr ist teuer. Den Cluster betreibt der Cloud-Anbieter. |
    | Händlerportal | möglich, aber nicht nötig | Gleichmäßige Last, ein oder zwei Instanzen genügen. Es kann mit in den Cluster, wenn er für den Konfigurator ohnehin da ist. |
    | ERP-DB | nein | Eine Datenbank hat einen Zustand und lässt sich nicht einfach vervielfachen. Sie bleibt auf einem Server oder wird ein Datenbankdienst. |
    | MES-01 | nein | Der Hersteller liefert es für Windows Server und gibt nur diesen Betrieb frei. |
    | FILE-01 | nein | Dateien sind Daten, keine Anwendung. Dafür gibt es Speicherdienste. |

    Kubernetes passt zu Anwendungen, die sich in mehreren gleichen Instanzen
    betreiben lassen und ihren Zustand woanders ablegen. Für zwei Personen
    in der IT ist ein eigener Cluster außerdem viel Betriebsaufwand:
    Updates des Clusters, Sicherheit, Überwachung. Ein verwalteter Dienst
    nimmt diesen Teil ab. Für ein einzelnes System ist eine Gruppe von
    Servern mit automatischer Skalierung oft der kürzere Weg.

---

## Aufräumen

Nach der Auswertung braucht ihr den Konfigurator nicht mehr. Beendet zuerst
die Tunnel in den anderen Terminals mit ++ctrl+c++. Dann entfernt ihr alles,
was die vier Dateien angelegt haben:

```bash
kubectl delete -f manifeste/
```

Den Cluster selbst schaltet ihr in Docker Desktop aus: **Settings →
Kubernetes**, **Enable Kubernetes** ausschalten und bestätigen. Das spart
Arbeitsspeicher.

??? info "Der Befehl im Einzelnen"
    - `delete -f manifeste/` löscht alles, was in den Dateien beschrieben
      ist: Deployments, Services, die beiden Programme und die Rechte der
      Clusteranzeige. Die Pods verschwinden mit ihren Deployments.
    - Das Image `python:3.12-alpine` bleibt auf eurem Rechner.

---

## Wenn es klemmt

| Was ihr seht | Woran es liegt | Was hilft |
|---|---|---|
| `The connection to the server localhost:8080 was refused` | `kubectl` kennt keinen Cluster, Kubernetes ist nicht eingeschaltet oder noch nicht gestartet | In Docker Desktop prüfen, ob unten links **Kubernetes running** steht. Dann `kubectl config use-context docker-desktop`. |
| `no context exists with the name: "docker-desktop"` | Kubernetes wurde in Docker Desktop noch nie fertig gestartet | Station 1, Schritt 2 und 3 wiederholen und warten. |
| Kubernetes bleibt in Docker Desktop auf **Starting** | Der erste Start lädt Daten oder ist hängen geblieben | Fünf Minuten warten. Danach Docker Desktop neu starten. Als letztes Mittel **Settings → Kubernetes → Reset Kubernetes Cluster**. |
| `error parsing ... yaml: line 9: did not find expected key` | Eine Zeile der Datei ist falsch eingerückt | Die genannte Zeile mit den Zeilen darüber vergleichen. In der Datei stehen nur Leerzeichen, keine Tabulatoren. |
| Bei einem Pod steht `ImagePullBackOff` | Der Cluster kann das Image nicht laden | Internetverbindung prüfen. `kubectl delete pod -l app=konfigurator` stößt einen neuen Versuch an. |
| Bei einem Pod steht lange `0/1` und `Running` | Die Bereitschaftsprüfung schlägt fehl | In Station 5 ist das gewollt. Sonst zeigt `kubectl logs -l app=konfigurator --prefix --tail=1` den Grund. |
| Der Browser erreicht `localhost:8088` nicht | Der Tunnel läuft nicht mehr, zum Beispiel weil das zweite Terminal geschlossen wurde | Im zweiten Terminal `kubectl port-forward service/anzeige 8088:80` neu starten. |
| `unable to listen on port 8088` | Der Port ist auf eurem Rechner belegt | Eine andere Zahl vor dem Doppelpunkt nehmen, zum Beispiel `8188:80`. Die Seite steht dann unter diesem Port. |
| Die Clusteranzeige meldet, dass sie die Kubernetes-API nicht erreicht | Die Datei `4-anzeige.yaml` wurde nicht oder nur teilweise angewendet | `kubectl apply -f manifeste/` wiederholen. |
| Nach `rollout undo` kommt die Version 3.2 beim nächsten `apply` zurück | In der Datei steht weiter `"3.2"` | Die Datei ändern. `undo` ändert nur den Cluster. |
| Alles ist durcheinander | | `kubectl delete -f manifeste/`, die Datei `2-deployment.yaml` neu aus der ZIP-Datei holen und bei Station 2 neu beginnen. |

---

## Was ihr zur Auswertung mitbringt

1. Wie lange war der Konfigurator in Station 3 nicht erreichbar, wie lange
   in Station 4?
2. Wer hat den neuen Pod gestartet?
3. Was meldete `rollout status` bei der Version 3.2? Wie viele Fehler
   zählte die Anzeige?
4. Was stand im Protokoll des Pods mit der Version 3.2?
5. Wie lange dauerte das Update auf 3.2.1 für vier Pods?
6. Denkfrage: Welche Schritte von Montag hat heute der Cluster übernommen?
   Welche Entscheidung blieb bei euch?

---

## Weiterlesen

- [Container-Orchestrierung (Kubernetes)](kubernetes-grundlagen.md): die
  Begriffe und der Regelkreis aus Soll und Ist ausführlich
- [Kubernetes: Einstieg](../kubernetes-praxis/index.md): der längere Weg
  mit Pod, Deployment und Service Schritt für Schritt
- [Kubernetes: Aufbau](../kubernetes-aufbau/index.md): ConfigMap, Secret,
  Bereitschaftsprüfung und Grenzen für Arbeitsspeicher und Prozessor
- [Praxis: Softwareverteilung für Voltrad](praxis-softwareverteilung.md):
  derselbe Ablauf von Hand, mit Ansible
- [Praxis: Verfügbarkeit bei Voltrad](../betrieb/praxis-verfuegbarkeit.md):
  zwei Konfiguratoren hinter einem Lastverteiler in Docker
