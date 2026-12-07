---
title: "Praxis: Kubernetes für Voltrad"
description: "Der Einstieg in Kubernetes: den Cluster in Docker Desktop einschalten, den Online-Konfigurator mit Deployment und Service hineinbringen, einen Pod löschen und der Selbstheilung zusehen, auf vier Pods skalieren, Adressen und Ereignisse ansehen, Befehl und Datei vergleichen."
---

# Praxis: Kubernetes für Voltrad

Der Online-Konfigurator von Voltrad läuft bisher auf einem einzigen Server.
Im Frühjahr kommen viermal so viele Besucher wie im Rest des Jahres. Fällt
der Server dann aus, kostet jede Stunde 900 Euro.

Heute betreibt ihr den Konfigurator in einem **Cluster**. Ihr schaltet
Kubernetes in Docker Desktop ein, bringt den Konfigurator hinein und seht
zu, was der Cluster allein tut: einen ausgefallenen Pod ersetzen und auf
vier Pods wachsen. Danach seht ihr in den Cluster hinein: Welche Adresse hat
ein Pod, was ist mit ihm geschehen, wie erreicht man den Konfigurator?

!!! abstract "Ziel"
    Am Ende könnt ihr:

    - einen lokalen Kubernetes-Cluster einschalten und mit `kubectl` prüfen
    - eine Anwendung mit Deployment und Service in den Cluster bringen
    - zeigen, wie der Cluster einen ausgefallenen Pod ersetzt
    - eine Anwendung über eine Zahl in einer Datei skalieren
    - nachsehen, welche Adresse ein Pod hat und was mit ihm geschehen ist
    - erklären, warum die Datei gilt und nicht der Befehl von Hand

    Für die Schnellen gibt es eine Denkaufgabe. Weiter geht es in
    [Teil 2](praxis-kubernetes-2.md) mit einer neuen Version.

!!! warning "Ihr macht hier weiter, wo ihr am Mittwoch aufgehört habt?"
    Dann bringt ihr zuerst alles wieder in Gang:

    1. **Docker Desktop** starten und warten, bis Kubernetes läuft. Habt ihr
       den Cluster ausgeschaltet, schaltet ihn wieder ein wie in Station 1.
    2. Den Ordner `voltrad-kubernetes` in VS Code öffnen. Habt ihr ihn nicht
       mehr, ladet die ZIP-Datei neu, wie in Station 1, Schritt 6. Sie ist
       seit Mittwoch unverändert.
    3. `kubectl get pods` eingeben. Steht dort `No resources found` und ihr
       wart schon bei Station 2 oder weiter, wendet ihr die Dateien neu an:
       `kubectl apply -f manifeste/`
    4. Im **zweiten Terminal** den Tunnel neu starten:
       `kubectl port-forward service/anzeige 8088:80`
    5. Die Clusteranzeige öffnen: <http://localhost:8088>

    Danach macht ihr bei der Station weiter, bei der ihr aufgehört habt. Wer
    Station 1 noch nicht geschafft hat, beginnt dort und überspringt diese
    Schritte. Nach Station 6 geht es in Teil 2 direkt mit Station 7 weiter.

!!! note "Windows-Hinweis"
    Unter Windows nutzt ihr die **PowerShell** im Terminal von VS Code
    (**Terminal → Neues Terminal**, englisch **Terminal → New Terminal**).
    Die Befehle mit `kubectl` sind auf Windows, macOS und Linux gleich.
    **Docker Desktop** muss gestartet sein, `kubectl` bringt es mit.

!!! tip "So arbeitet ihr heute"
    Die Stationen 1 bis 5 macht jede Person am eigenen Rechner. Im Raum teilt
    immer eine Person ihren Bildschirm, die anderen bauen mit. Station 6
    macht ihr im Team. Ihr braucht zwei Terminals: In einem läuft ab
    Station 2 ein Befehl dauerhaft weiter, im anderen arbeitet ihr. In
    Station 5 kommt ein drittes dazu. Die
    Stationen bauen aufeinander auf, haltet deshalb die Reihenfolge ein.

??? info "Die Begriffe des Abends in Kürze"
    | Begriff | Was er bedeutet |
    |---|---|
    | **Cluster** | Mehrere Rechner, die zusammenarbeiten und sich nach außen wie ein einziges System verhalten. |
    | **Knoten** (Node) | Ein einzelner Rechner im Cluster. |
    | **Orchestrierung** | Ein System verteilt, überwacht und steuert viele Container auf vielen Knoten. |
    | **Steuerungsebene** (Control Plane) | Der Teil des Clusters, der plant und überwacht. Sie läuft auf einem oder mehreren Control-Plane-Knoten, früher Master genannt. |
    | **Arbeitsknoten** (Worker Node) | Ein Knoten, auf dem eure Container laufen. |
    | **Pod** | Die kleinste Einheit in Kubernetes: eine Hülle um einen Container (selten um mehrere), mit eigenem Namen und eigener IP-Adresse. |
    | **Deployment** | Der Soll-Zustand für eine Gruppe gleicher Pods: wie viele, nach welcher Vorlage. |
    | **Service** | Eine feste Adresse vor wechselnden Pods. Er verteilt die Anfragen auf sie. |
    | **Manifest** | Eine Datei, die beschreibt, was im Cluster vorhanden sein soll. |
    | **Label** | Ein Etikett an einem Pod, zum Beispiel `app: konfigurator`. Deployment und Service finden ihre Pods darüber. |

??? info "Kubernetes, kubectl und die Clusteranzeige in Kürze"
    | | Kubernetes | kubectl | Clusteranzeige |
    |---|---|---|---|
    | **Was das ist** | Eine Plattform, die Container auf mehreren Rechnern betreibt. Man beschreibt den gewünschten Zustand, sie stellt ihn her und hält ihn. | Das Kommandozeilenprogramm für Kubernetes. Es spricht über HTTPS mit dem Cluster. | Eine Seite der Übung, die alle Pods des Konfigurators zeigt und laufend Anfragen an ihn schickt. |
    | **Warum gerade das** | Kubernetes ist der verbreitete Standard für den Betrieb von Containern. Docker Desktop bringt einen kleinen Cluster mit. | Jeder Cluster wird so bedient, ob auf dem eigenen Rechner oder in der Cloud. | Ihr seht sofort, was ein Befehl im Cluster bewirkt und ob dabei Anfragen verloren gehen. |
    | **So arbeiten wir heute damit** | Eine Datei ändern und anwenden. | `apply`, `get`, `describe`, `delete`. | Zusehen, Pods beenden, Fehler zählen. |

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
| 5 | Hineinsehen: Adressen, Ereignisse, der Konfigurator im Browser | jede Person | 10 Min. |
| 6 | Befehl oder Datei? | im Team | 8 Min. |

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
      Pod läuft und ist bereit, er antwortet also auf eine Testanfrage des
      Clusters.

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

1. Öffnet **Docker Desktop**. Je nach Version gibt es zwei Wege, Kubernetes
   einzuschalten. Seht zuerst nach, ob es in der Seitenleiste eine Ansicht
   **Kubernetes** gibt.

    === "Weg A: die Ansicht Kubernetes"

        So geht es in neueren Versionen von Docker Desktop.

        1. Wählt in der Seitenleiste **Kubernetes**.
        2. Klickt auf **Create cluster**.
        3. Wählt als Typ **Kubeadm**. Das ist ein Cluster mit einem Knoten.
        4. Bestätigt mit **Create**.

        Bietet euer Docker Desktop nur den Typ **kind** an, nehmt ihr
        diesen mit einem Knoten. Die Übung läuft damit genauso.

    === "Weg B: die Einstellungen"

        So geht es, wenn es die Ansicht **Kubernetes** bei euch nicht gibt.

        1. Klickt oben rechts auf das Zahnrad (**Settings**).
        2. Wählt links **Kubernetes**.
        3. Schaltet **Enable Kubernetes** ein.
        4. Bestätigt unten rechts. Je nach Version heißt die Schaltfläche
           **Apply** oder **Apply & restart**. Fragt Docker Desktop nach,
           ob es den Cluster installieren soll, bestätigt ihr mit
           **Install**.

2. Beim ersten Mal lädt Docker Desktop die Bestandteile des Clusters. Das
   dauert je nach Leitung einige Minuten.

3. Wartet, bis Docker Desktop unten in der Fußzeile meldet, dass Kubernetes
   läuft. In vielen Versionen steht dort neben **Engine running** auch
   **Kubernetes running**.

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
    - Wie viele Knoten hat euer Cluster?

    ??? info "Der Befehl im Einzelnen"
        - `get nodes` listet die Knoten auf, also die Rechner des Clusters.
        - Euer Cluster hat einen einzigen Knoten. Er ist Steuerungsebene und
          Arbeitsknoten zugleich. Die Rolle `control-plane` ist das
          englische Wort für Steuerungsebene.

6. Ladet die Datei
   [voltrad-kubernetes.zip](../assets/dateien/voltrad-kubernetes.zip){ download="voltrad-kubernetes.zip" }
   herunter und entpackt sie.

    === "Windows"

        Rechtsklick auf die Datei, dann **Alle extrahieren**. Es entsteht ein
        Ordner `voltrad-kubernetes`.

    === "macOS"

        Doppelklick auf die Datei. Es entsteht ein Ordner
        `voltrad-kubernetes`. Manche Browser entpacken die Datei schon beim
        Laden, dann liegt der Ordner bereits unter **Downloads**.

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
    Startet Kubernetes länger als fünf Minuten, hilft meist ein Neustart
    von Docker Desktop über das Symbol in der Taskleiste.

??? tip "Hinweis 2 zu Station 1"
    Meldet `kubectl`, dass es den Kontext nicht gibt, ist Kubernetes noch
    nicht fertig gestartet. Die Tabelle [Wenn es klemmt](#wenn-es-klemmt)
    hilft weiter.

??? success "Musterlösung zu Station 1"
    Der Cluster hat einen Knoten. Er heißt `docker-desktop`, sein Status ist
    `Ready`, seine Rolle `control-plane`. Er ist Steuerungsebene und
    Arbeitsknoten zugleich. Wer in Docker Desktop den Typ kind gewählt hat,
    sieht einen anderen Namen.

---

## Station 2: Den Konfigurator in den Cluster bringen (10 Minuten, jede Person)

**Was ihr hier tut:** Ihr lest das Deployment, wendet alle vier Dateien an
und öffnet die Clusteranzeige.

![Das Deployment als Datei: Art und Name, Zahl der Pods, Label, Vorlage mit Image und Version](../assets/diagramme/k8s-manifest.png){ .diagramm }

1. Öffnet in VS Code die Datei `manifeste/2-deployment.yaml` und lest sie
   durch.

    - Wie viele Pods soll es geben?
    - Welche Version des Konfigurators soll laufen?
    - Welches Label bekommt jeder Pod?

    Die Zeilen unter `strategy` und `readinessProbe` regeln, wie eine neue
    Version ausgerollt wird. Sie sind das Thema von [Teil 2](praxis-kubernetes-2.md).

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
          Vor dem Doppelpunkt steht der Port bei euch, dahinter der Port
          des Service.
        - Beenden könnt ihr den Tunnel mit ++ctrl+c++.

5. Öffnet die **Clusteranzeige** im Browser: <http://localhost:8088>

    ![Die Clusteranzeige: Zähler für Pods, Antworten und Fehler, darunter der Pod als Kachel und die Verteilung der Antworten](../assets/diagramme/k8s-foto-anzeige-start.png){ .diagramm }

    Das Foto zeigt den Stand nach diesem Schritt. Markierung 1 sind die Zähler,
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
    `VERSION` und unter `labels`.

??? tip "Hinweis 2 zu Station 2"
    Steht bei einem Pod `ContainerCreating`, lädt der Cluster noch das
    Image. Steht dort länger als zwei Minuten `ImagePullBackOff`, hilft die
    Tabelle [Wenn es klemmt](#wenn-es-klemmt).

??? tip "Hinweis 3 zu Station 2"
    Bleibt die Seite im Browser leer, läuft der Befehl mit `port-forward`
    nicht mehr. Startet ihn im zweiten Terminal neu.

??? success "Musterlösung zu Station 2"
    Im Deployment steht `replicas: 1` und die Version `"3.1"`. Jeder Pod
    bekommt das Label `app: konfigurator`.

    `kubectl apply -f manifeste/` meldet neunmal `created`: das Programm, das
    Deployment und der Service des Konfigurators, dazu sechs Objekte für die
    Clusteranzeige. Zwei Pods laufen, einer für den Konfigurator und einer für
    die Clusteranzeige.

    Die Clusteranzeige zeigt „1 von 1“ Pods bereit und rund 150 Antworten in
    30 Sekunden, alle von dem einen Pod. Beim Deployment `konfigurator` steht
    unter `READY` der Wert `1/1`.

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

??? success "Musterlösung zu Station 3"
    Der gelöschte Pod wird beendet. Im selben Augenblick startet ein neuer Pod
    mit anderem Namen. Bis er bereit ist, antwortet niemand: rund drei
    Sekunden, acht Anfragen ohne Antwort. Unter den Ereignissen steht die
    Reihenfolge: Pod beendet, neuer Pod gestartet, Konfigurator antwortet
    nicht, Pod bereit, Konfigurator antwortet wieder.

    Den neuen Pod hat das Deployment gestartet. Dort steht `replicas: 1`. Der
    Cluster vergleicht laufend Soll und Ist. Fehlt ein Pod, startet er einen.

    Mit einem einzigen Pod behebt der Cluster den Ausfall von selbst.
    Verhindern kann er ihn nicht.

---

## Station 4: Skalieren (8 Minuten, jede Person)

**Was ihr hier tut:** Im Frühjahr braucht der Konfigurator vier Pods statt
einem. Ihr ändert eine Zahl und prüft, was ein Ausfall jetzt noch bewirkt.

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

??? success "Musterlösung zu Station 4"
    ```yaml
      replicas: 4                     # so viele Pods sollen laufen
    ```

    Nur die Zeile `deployment.apps/konfigurator configured` ändert sich, alle
    anderen enden auf `unchanged`. Nach rund zehn Sekunden laufen vier Pods.
    Jeder beantwortet etwa ein Viertel der Anfragen.

    Beim Beenden eines der vier Pods zählt die Anzeige keinen Fehler und keine
    Sekunde ohne Antwort. Während der vierte Pod neu startet, antworten die
    anderen drei. Mehrere gleiche Instanzen machen aus der Selbstheilung eine
    Redundanz.

---

## Station 5: In den Cluster hineinsehen (10 Minuten, jede Person)

**Was ihr hier tut:** Ihr seht nach, was hinter den Kacheln der
Clusteranzeige steckt: die Adressen der Pods, ihre Geschichte und der
Konfigurator selbst.

1. Lasst euch zu jedem Pod mehr anzeigen:

    ```bash
    kubectl get pods -o wide
    ```

    Welche zwei Spalten sind neu und sagen etwas über das Netz und den
    Rechner? Notiert die IP-Adresse eines Pods des Konfigurators.

    ??? info "Der Befehl im Einzelnen"
        - `-o wide` steht für „output wide“: dieselbe Liste mit mehr
          Spalten.

2. Klickt in der Clusteranzeige bei genau diesem Pod auf **beenden**.
   Wiederholt danach den Befehl:

    ```bash
    kubectl get pods -o wide
    ```

    Welchen Namen und welche IP-Adresse hat der neue Pod?

3. Seht euch den Service an:

    ```bash
    kubectl get service konfigurator
    ```

    Unter `CLUSTER-IP` steht die Adresse des Service. Beendet noch einen
    Pod und wiederholt den Befehl. Hat sich diese Adresse geändert?

4. Lasst euch die Geschichte der Pods zeigen:

    ```bash
    kubectl describe pod -l app=konfigurator
    ```

    Die Ausgabe ist lang. Unter `Events` steht am Ende jedes Pods, was mit
    ihm geschehen ist. Welche Schritte findet ihr?

    ??? info "Der Befehl im Einzelnen"
        - `describe pod` zeigt alles, was der Cluster über einen Pod weiß.
        - `-l app=konfigurator` wählt wieder alle Pods mit diesem Label.

5. Bisher habt ihr den Konfigurator nur über die Clusteranzeige gesehen.
   Öffnet ein **drittes Terminal** und baut einen Tunnel zum Service des
   Konfigurators:

    ```bash
    kubectl port-forward service/konfigurator 8089:80
    ```

6. Öffnet <http://localhost:8089> und ladet die Seite mehrmals neu.
   Antwortet jedes Mal ein anderer Pod? Die Clusteranzeige zeigt, dass alle
   vier Pods Anfragen bekommen. Warum seht ihr im Browser etwas anderes?

??? tip "Hinweis 1 zu Station 5"
    Gemeint sind die Spalten `IP` und `NODE`. Die beiden Spalten dahinter
    braucht ihr heute nicht.

??? tip "Hinweis 2 zu Station 5"
    Vergleicht drei Dinge vor und nach dem Beenden: den Namen des Pods,
    seine IP-Adresse und die `CLUSTER-IP` des Service.

??? tip "Hinweis 3 zu Station 5"
    Der Tunnel sucht sich beim Start einen Pod aus. Die Clusteranzeige
    läuft selbst im Cluster und fragt den Service bei jeder Anfrage neu.

??? tip "Hinweis 4 zu Station 5"
    Unter `Events` steht bei jedem Pod am Ende einige Male die Warnung
    `Readiness probe failed`. Das ist kein Fehler: In den ersten Sekunden
    nach dem Start lädt der Konfigurator noch und antwortet nicht.

??? success "Musterlösung zu Station 5"
    `kubectl get pods -o wide` zeigt zusätzlich unter anderem die Spalten `IP` und `NODE`:
    die IP-Adresse jedes Pods und den Knoten, auf dem er läuft. Jeder Pod hat
    eine eigene Adresse.

    Nach dem Beenden eines Pods hat der Ersatz einen neuen Namen und eine neue
    IP-Adresse. Die `CLUSTER-IP` des Service `konfigurator` bleibt dieselbe,
    egal wie oft die Pods wechseln. Deshalb steht vor den Pods der Service.

    Unter `Events` stehen die Schritte eines Starts: `Scheduled` (einem Knoten
    zugewiesen), `Pulled` (Image vorhanden), `Created` und `Started`. Danach
    folgt bei jedem Pod einige Male die Warnung `Readiness probe failed` mit
    `connection refused`: In den ersten Sekunden lädt der Konfigurator noch
    und antwortet nicht. Das ist kein Fehler.

    Im Browser unter <http://localhost:8089> antwortet immer derselbe Pod.
    `port-forward` sucht sich beim Start einen Pod des Service aus und bleibt
    bei ihm. Der Tunnel ist ein Werkzeug zum Nachsehen, kein Lastverteiler.
    Die Clusteranzeige läuft selbst im Cluster und spricht den Service über
    seine Adresse im Cluster an. Dort verteilt Kubernetes jede neue Verbindung
    auf einen der bereiten Pods. Für Zugriffe von außen gibt es im Betrieb
    einen Lastverteiler vor dem Cluster oder einen Ingress.

---

## Station 6: Befehl oder Datei? (8 Minuten, im Team)

**Was ihr hier tut:** Im Mai braucht der Konfigurator nur noch zwei Pods.
Eine Kollegin stellt das schnell mit einem Befehl ein. Ihr seht nach, was
davon bleibt. Eine Person teilt Terminal und Clusteranzeige.

1. Skaliert per Befehl:

    ```bash
    kubectl scale deployment/konfigurator --replicas=2
    ```

2. Seht auf die Clusteranzeige. Wie viele Pods laufen?

3. Wendet danach die Dateien an, ohne sie zu ändern:

    ```bash
    kubectl apply -f manifeste/
    ```

    Wie viele Pods laufen jetzt? Welche Zeile der Antwort endet nicht auf
    `unchanged`?

4. Was folgt daraus für die Arbeit im Team: Wo ändert man die Zahl der
   Pods, damit sie bleibt?

5. Haltet für die Auswertung fest: Was hat der Cluster heute von selbst
   getan? Was habt ihr entschieden?

??? tip "Hinweis 1 zu Station 6"
    In der Datei steht weiter `replicas: 4`. `apply` vergleicht die Datei
    mit dem Cluster.

??? tip "Hinweis 2 zu Station 6"
    Geht die Stationen 3 und 4 noch einmal durch: Wer hat den Ersatz
    gestartet, wer hat die Anfragen verteilt? Wer hat festgelegt, dass es
    vier Pods sein sollen?

??? success "Musterlösung zu Station 6"
    Nach `kubectl scale deployment/konfigurator --replicas=2` laufen zwei
    Pods. Nach `kubectl apply -f manifeste/` laufen wieder vier, die Zeile
    `deployment.apps/konfigurator configured` endet nicht auf `unchanged`. In
    der Datei steht `replicas: 4`. Es gilt, was in der Datei steht.

    Wer von Hand am Cluster ändert, was auch in einer Datei steht, verliert
    seine Änderung beim nächsten `apply`. Im Team ändert man deshalb die
    Datei, legt sie in Git ab und wendet sie an. So steht immer fest, was
    gelten soll. Dasselbe galt bei Terraform.

    Von selbst getan hat der Cluster: den Ersatz für einen ausgefallenen Pod
    gestartet, die Anfragen auf alle bereiten Pods verteilt, die Zahl der Pods
    auf den Soll-Wert gebracht. Entschieden habt ihr: wie viele Pods laufen
    sollen und welche Version, beides über die Datei.

---

## Weiter mit Teil 2

!!! tip "Fertig mit Station 6?"
    Dann geht es auf der Seite
    [Praxis: Kubernetes für Voltrad, Teil 2](praxis-kubernetes-2.md#station-7-eine-neue-version-die-nicht-bereit-wird-12-minuten-jede-person)
    weiter, mit Station 7: eine neue Version ausrollen. Station 0 dort
    braucht ihr nicht, euer Cluster läuft ja schon. Räumt vorher **nicht**
    auf, Station 7 baut auf euren vier Pods auf.

    Die Denkaufgabe unten ist ein Bonus. Macht sie erst, wenn ihr in Teil 2
    mit Station 8 fertig seid.

---

## Bonus für die Schnellen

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

Geht es nach Station 6 mit Teil 2 weiter, räumt ihr hier **nicht** auf.
Teil 2 braucht eure vier Pods und hat am Ende einen eigenen Abschnitt zum
Aufräumen.

Hört ihr nach Teil 1 auf, könnt ihr aufräumen. Ein
`kubectl apply -f manifeste/` bringt später alles zurück. Beendet zuerst die Tunnel in den anderen Terminals mit ++ctrl+c++. Dann
entfernt ihr alles, was die vier Dateien angelegt haben:

```bash
kubectl delete -f manifeste/
```

Den Cluster selbst schaltet ihr in Docker Desktop aus. Das spart
Arbeitsspeicher. Auf Weg A wählt ihr in der Ansicht **Kubernetes** die
Schaltfläche **Stop**. Auf Weg B schaltet ihr unter **Settings →
Kubernetes** den Schalter **Enable Kubernetes** aus und bestätigt. Je nach
Version kennt das Terminal danach `kubectl` nicht mehr, bis ihr Kubernetes
wieder einschaltet.

??? info "Der Befehl im Einzelnen"
    - `delete -f manifeste/` löscht alles, was in den Dateien beschrieben
      ist: Deployments, Services, die beiden Programme und die Rechte der
      Clusteranzeige. Die Pods verschwinden mit ihren Deployments.
    - Das Image `python:3.12-alpine` bleibt auf eurem Rechner.

---

## Wenn es klemmt

| Was ihr seht | Woran es liegt | Was hilft |
|---|---|---|
| `The connection to the server localhost:8080 was refused` oder eine ähnliche Meldung mit Port 6443 | `kubectl` kennt keinen Cluster, Kubernetes ist nicht eingeschaltet oder noch nicht gestartet | In Docker Desktop prüfen, ob unten links **Kubernetes running** steht. Dann `kubectl config use-context docker-desktop`. |
| `no context exists with the name: "docker-desktop"` | Kubernetes wurde in Docker Desktop noch nie fertig gestartet | Station 1, Schritt 1 bis 3 wiederholen und warten. |
| Kubernetes startet in Docker Desktop und wird nicht fertig | Der erste Start lädt Daten oder ist hängen geblieben | Fünf Minuten warten. Danach Docker Desktop neu starten. Als letztes Mittel in den Einstellungen unter **Kubernetes**: **Reset Kubernetes cluster**, in neueren Versionen **Reset cluster**. |
| `error parsing ... yaml: line 9: did not find expected key` | Eine Zeile der Datei ist falsch eingerückt | Die genannte Zeile mit den Zeilen darüber vergleichen. In der Datei stehen nur Leerzeichen, keine Tabulatoren. |
| Bei einem Pod steht `ImagePullBackOff` | Der Cluster kann das Image nicht laden | Internetverbindung prüfen. `kubectl delete pod -l app=konfigurator` stößt einen neuen Versuch an. |
| Bei einem Pod steht lange `0/1` und `Running` | Der Pod läuft, antwortet aber nicht | In Station 7 von Teil 2 ist das gewollt. Sonst zeigt `kubectl logs -l app=konfigurator --prefix --tail=1` den Grund. |
| Der Browser erreicht `localhost:8088` nicht | Der Tunnel läuft nicht mehr, zum Beispiel weil das zweite Terminal geschlossen wurde | Im zweiten Terminal `kubectl port-forward service/anzeige 8088:80` neu starten. |
| `error: the path "manifeste/" does not exist` | Das Terminal steht im falschen Ordner | In VS Code den Ordner `voltrad-kubernetes` öffnen, sodass links `manifeste` direkt zu sehen ist. Dann ein neues Terminal öffnen. |
| `unable to listen on port 8088` | Der Port ist auf eurem Rechner belegt | Eine andere Zahl vor dem Doppelpunkt nehmen, zum Beispiel `8188:80`. Die Seite steht dann unter diesem Port. |
| Die Clusteranzeige meldet, dass sie die Kubernetes-API nicht erreicht | Die Datei `4-anzeige.yaml` wurde nicht oder nur teilweise angewendet | `kubectl apply -f manifeste/` wiederholen. |
| Nach `rollout undo` kommt die Version 3.2 beim nächsten `apply` zurück | In der Datei steht weiter `"3.2"` | Die Datei ändern. `undo` ändert nur den Cluster. |
| Alles ist durcheinander | | `kubectl delete -f manifeste/`, die Datei `2-deployment.yaml` neu aus der ZIP-Datei holen und bei Station 2 neu beginnen. |

---

## Was ihr zur Auswertung mitbringt

1. Wie lange war der Konfigurator in Station 3 nicht erreichbar, wie lange
   in Station 4?
2. Wer hat den neuen Pod gestartet?
3. Welche Adresse hat sich geändert, als ein Pod ersetzt wurde? Welche ist
   geblieben?
4. Wie viele Pods liefen nach `kubectl scale`, wie viele nach
   `kubectl apply`?
5. Denkfrage: Was hat der Cluster heute von selbst getan? Was habt ihr
   entschieden?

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
