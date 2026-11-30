---
title: "Praxis: Softwareverteilung für Voltrad"
description: "Eine Sicherheitskorrektur auf acht Werkerterminals verteilen: Bestand mit Ansible erfassen, Trockenlauf, Pilotgruppe, Rollout in Ringen mit Abbruchkriterium, Rückweg auf die alte Version und eine Pilotgruppe, die den Fehler findet."
---

# Praxis: Softwareverteilung für Voltrad

An der Montagelinie von Voltrad steht an jeder der acht Stationen ein
Werkerterminal. Es zeigt den nächsten Arbeitsschritt und liest mit einem
Handscanner die Rahmennummer des Rades. Ohne Terminal steht die Station.

Der Hersteller der Terminal-Software meldet eine Sicherheitslücke: In der
Version 2.3.0 nimmt der Wartungszugang Befehle ohne Anmeldung an. Die Version
2.4.0 schließt die Lücke. Frau Vogt will, dass morgen zum Schichtbeginn um
6 Uhr alle acht Terminals auf einem sicheren Stand laufen. Die Linie darf
dafür nicht stehen.

Herr Kaya hat alles vorbereitet: ein Inventar der Terminals, ein Playbook
für die Verteilung und eine Pilotgruppe aus zwei der neuesten Geräte.
Ihr verteilt die neue Version mit Ansible. Der Hallenmonitor zeigt euch in
jeder Sekunde, welches Terminal mit welcher Version läuft.

!!! abstract "Ziel"
    Am Ende könnt ihr:

    - den Bestand von Rechnern mit einem Werkzeug erfassen statt von Hand
    - eine Verteilung erst als Trockenlauf prüfen und dann ausführen
    - eine neue Version in Ringen ausrollen, mit einem Abbruchkriterium
    - eine fehlerhafte Version gezielt zurücknehmen
    - eine Pilotgruppe so wählen, dass sie Fehler findet

    Für die Schnellen gibt es vier Bonus-Aufgaben und eine Denkaufgabe.

!!! note "Windows-Hinweis"
    Unter Windows nutzt ihr die **PowerShell** im Terminal von VS Code
    (**Terminal → Neues Terminal**, englisch **Terminal → New Terminal**).
    Die `docker`-Befehle sind auf Windows, macOS und Linux gleich.
    **Docker Desktop** muss gestartet sein.

!!! tip "So arbeitet ihr heute"
    Die Stationen 1 bis 5 macht jede Person am eigenen Rechner. Im Raum teilt
    immer eine Person ihren Bildschirm, die anderen bauen mit. Station 6
    macht ihr im Team. Jeder Befehl für Ansible beginnt mit
    `docker compose exec steuerung`. Er läuft damit im Container
    `steuerung`, auf eurem Rechner müsst ihr nichts installieren. Die
    Stationen bauen aufeinander auf, haltet deshalb die Reihenfolge ein.

??? info "Ansible, Paketquelle und Hallenmonitor in Kürze"
    | | Ansible | Paketquelle | Hallenmonitor |
    |---|---|---|---|
    | **Was das ist** | Ein Werkzeug, das Rechner über das Netz einrichtet und Software verteilt. Es meldet sich per SSH an, auf den Zielen läuft kein eigener Dienst. | Ein Webserver, der die Pakete der Terminal-Software bereithält. Zu jedem Paket stehen die Änderungshinweise des Herstellers. | Eine Seite der Übung, die alle acht Terminals mit Version und Zustand zeigt. |
    | **Warum gerade das** | Ansible ist frei verfügbar, weit verbreitet und kommt ohne Agent aus. Was getan werden soll, steht lesbar in einer Textdatei. | Alle Terminals holen ihre Pakete von einem Ort. So bekommt jedes dieselbe Datei. | Im Werk hinge so eine Anzeige beim Fertigungsleiter. Hier seht ihr sofort, was eure Verteilung bewirkt. |
    | **So arbeiten wir heute damit** | Inventar und Playbook ändern, dann das Playbook ausführen. | Nachlesen, was eine Version ändert. | Zusehen und den Stillstand ablesen. |

    Die Terminals der Übung sind Container mit Linux. Für die Arbeitsplätze
    in den Büros nimmt man im Betrieb meist ein Werkzeug für das
    Client-Management, zum Beispiel Microsoft Intune, baramundi oder opsi.
    Die Schritte sind dieselben: Bestand erfassen, Pilotgruppe, Ringe,
    Rückweg.

## Was ihr heute macht

| Station | Was passiert | Form | Zeit |
|---|---|---|---|
| 1 | Starten und die Linie ansehen | jede Person | 8 Min. |
| 2 | Inventur: Welches Terminal hat was? | jede Person | 8 Min. |
| 3 | Trockenlauf und Pilotgruppe | jede Person | 10 Min. |
| 4 | Der erste Ring, mit Abbruchkriterium | jede Person | 12 Min. |
| 5 | Der Rückweg und die Ursache | jede Person | 8 Min. |
| 6 | Neue Pilotgruppe, neue Version, ganze Linie | im Team | 14 Min. |

![Zielbild: Der Steuerrechner mit Ansible verteilt Pakete aus der Paketquelle per SSH an acht Werkerterminals, der Hallenmonitor zeigt ihren Stand](../assets/diagramme/verteil-zielbild.png){ .diagramm }

## Die Dateien und die drei Handgriffe

Im Ordner `ansible` liegen drei Dateien. Zwei davon ändert ihr heute.

| Datei | Was darin steht |
|---|---|
| `ansible/inventar.ini` | das **Inventar**: welche Terminals es gibt und in welchen Gruppen sie stehen |
| `ansible/verteilen.yml` | das **Playbook**: welche Version auf die Terminals soll und in welchen Schritten |
| `ansible/inventur.yml` | ein zweites Playbook, das nur den Bestand abfragt |

Bei jeder neuen Version kommen dieselben drei Handgriffe:

1. **Trockenlauf.** Ansible zeigt, was es ändern würde. Es ändert dabei nichts:

    ```bash
    docker compose exec steuerung ansible-playbook verteilen.yml --limit pilot --check --diff
    ```

2. **Verteilen.** Derselbe Befehl ohne die beiden letzten Schalter:

    ```bash
    docker compose exec steuerung ansible-playbook verteilen.yml --limit pilot
    ```

3. **Nachsehen.** Der Hallenmonitor unter <http://localhost:8095> zeigt, ob
   die Terminals laufen.

??? info "Die Befehle im Einzelnen"
    - `docker compose exec steuerung` führt den folgenden Befehl im
      laufenden Container `steuerung` aus. Dort ist Ansible installiert.
    - `ansible-playbook verteilen.yml` arbeitet das Playbook ab. Euer
      Ordner `ansible` ist im Container eingebunden, die Datei wird von dort
      gelesen.
    - `--limit pilot` beschränkt den Lauf auf die Gruppe `pilot` aus dem
      Inventar. Ohne diesen Schalter trifft der Lauf alle acht Terminals.
    - `--check` ist der Trockenlauf: Ansible meldet, welche Schritte etwas
      ändern würden, führt sie aber nicht aus.
    - `--diff` zeigt bei geänderten Dateien den Unterschied, alte Zeile mit
      Minus, neue Zeile mit Plus.

Habt ihr eine der beiden Dateien geändert, prüft ihr sie vor dem Lauf:

```bash
docker compose exec steuerung ansible-playbook verteilen.yml --syntax-check
```

Stimmt alles, antwortet Ansible mit `playbook: verteilen.yml`. Sonst nennt
es die Zeile mit dem Fehler.

---

## Station 1: Starten und die Linie ansehen (8 Minuten, jede Person)

**Was ihr hier tut:** Ihr holt den Stack auf euren Rechner, startet ihn und
seht euch an, womit die Terminals heute laufen.

1. Startet **Docker Desktop** und wartet, bis unten links **Engine running**
   steht.

2. Ladet die Datei
   [voltrad-verteilung.zip](../assets/dateien/voltrad-verteilung.zip){ download="voltrad-verteilung.zip" }
   herunter und entpackt sie.

    === "Windows"

        Rechtsklick auf die Datei, dann **Alle extrahieren**. Es entsteht ein
        Ordner `voltrad-verteilung`.

    === "macOS"

        Doppelklick auf die Datei. Es entsteht ein Ordner
        `voltrad-verteilung`.

3. Öffnet den Ordner in VS Code über **Datei → Ordner öffnen** (englisch
   **File → Open Folder**). Links im
   Explorer von VS Code muss `compose.yaml` direkt zu sehen sein, daneben die
   Ordner `abbild`, `ansible`, `hallenmonitor` und `paketquelle`. Seht ihr
   stattdessen nur einen zweiten Ordner `voltrad-verteilung`, habt ihr eine
   Ebene zu hoch geöffnet. Öffnet dann den inneren Ordner.

4. Öffnet das Terminal (**Terminal → Neues Terminal**) und startet den Stack:

    ```bash
    docker compose up -d --build
    ```

    Beim ersten Mal baut Docker ein Abbild. Dafür lädt es rund 40 MB, das
    dauert etwa eine Minute.

    ??? info "Der Befehl im Einzelnen"
        - `up` legt alle Container aus `compose.yaml` an und startet sie.
          `-d` lässt sie im Hintergrund laufen.
        - `--build` baut vorher das Abbild aus dem Ordner `abbild`. Darin
          stecken Ansible, ein SSH-Dienst und die Terminal-Software in der
          Version 2.3.0.
        - Alle elf Container entstehen aus diesem einen Abbild: der
          Steuerrechner, die acht Terminals, die Paketquelle und der
          Hallenmonitor.

5. Prüft, ob alle elf Container laufen:

    ```bash
    docker compose ps
    ```

    In der Spalte `STATUS` steht bei jedem **Up**.

6. Öffnet zwei Seiten im Browser, jede in einem eigenen Tab:

    | Adresse | Was ihr dort findet |
    |---|---|
    | <http://localhost:8095> | den **Hallenmonitor** mit den acht Terminals |
    | <http://localhost:8096> | die **Paketquelle** mit den Paketen und den Änderungshinweisen |

    ![Der Hallenmonitor: Zähler für sichere, offene und stehende Stationen, darunter die acht Terminals als Kacheln](../assets/diagramme/verteil-foto-monitor.png){ .diagramm }

    Das Foto zeigt den Stand nach Station 3. Markierung 1 sind die Zähler,
    Markierung 2 ist die Kachel eines Terminals, Markierung 3 das Modell
    seines Handscanners, Markierung 4 sein Zustand. Unter Markierung 5
    stehen die Ereignisse, Markierung 6 setzt Zähler und Ereignisse zurück.

    - Mit welcher Version laufen die Terminals? Was sagt der Hallenmonitor
      zu ihrer Sicherheit?
    - Welche Versionen bietet die Paketquelle an? Was ändert die Version
      2.4.0?

7. Prüft, ob Ansible alle Terminals erreicht:

    ```bash
    docker compose exec steuerung ansible terminals -m ping
    ```

    Jedes der acht Terminals antwortet mit `pong`.

    ??? info "Der Befehl im Einzelnen"
        - `ansible` führt einen einzelnen Auftrag aus, ohne Playbook.
        - `terminals` ist eine Gruppe aus dem Inventar. Der Auftrag geht an
          jedes Terminal dieser Gruppe.
        - `-m ping` wählt das Modul `ping`. Es meldet sich per SSH am
          Terminal an und prüft, ob Ansible dort arbeiten kann. Mit dem
          Netzwerkbefehl `ping` hat es nur den Namen gemeinsam.

??? tip "Hinweis 1 zu Station 1"
    Auf dem Hallenmonitor steht die Version groß in jeder Kachel. Die Zähler
    oben fassen zusammen, wie viele Terminals sicher sind und wie viele eine
    offene Lücke haben.

??? tip "Hinweis 2 zu Station 1"
    Kommt statt `pong` die Meldung `UNREACHABLE`, läuft das Terminal noch
    nicht. Wartet zehn Sekunden und wiederholt den Befehl. Die Tabelle
    [Wenn es klemmt](#wenn-es-klemmt) hilft weiter.

Die Lösung besprechen wir gemeinsam nach der Praxiszeit.

---

## Station 2: Inventur (8 Minuten, jede Person)

**Was ihr hier tut:** Ihr lasst Ansible den Bestand erfassen. Bevor man
etwas verteilt, muss man wissen, was da ist.

1. Öffnet in VS Code die Datei `ansible/inventar.ini`.

    - Welche Gruppen gibt es?
    - Welche Terminals stehen in der Gruppe `pilot`?

2. Lasst Ansible jedes Terminal nach seinen Daten fragen:

    ```bash
    docker compose exec steuerung ansible-playbook inventur.yml
    ```

    Am Ende der Ausgabe steht über `PLAY RECAP` eine Tabelle mit acht
    Zeilen.

    ??? info "Der Befehl im Einzelnen"
        - Das Playbook `inventur.yml` ändert nichts. Es sammelt von jedem
          Terminal die **Fakten** ein: Betriebssystem, Softwarestand und die
          Angaben zum Gerät.
        - Unter `TASK [Gathering Facts]` seht ihr, wie Ansible alle acht
          Terminals gleichzeitig abfragt.
        - `PLAY RECAP` am Ende fasst je Terminal zusammen: `ok` für
          erledigte Schritte, `changed` für Änderungen, `failed` für Fehler.

3. Lest die Tabelle:

    - Worin unterscheiden sich die Terminals?
    - Wie viele Terminals haben welchen Scanner? Notiert euch die Namen.
    - Was haben die beiden Terminals der Pilotgruppe gemeinsam?

4. Seht euch die Fakten eines einzelnen Terminals an:

    ```bash
    docker compose exec steuerung ansible wt-04 -m setup -a "filter=ansible_local"
    ```

    ??? info "Der Befehl im Einzelnen"
        - `-m setup` wählt das Modul, das die Fakten einsammelt.
        - `-a "filter=ansible_local"` zeigt davon nur die Angaben, die
          Voltrad selbst auf dem Terminal hinterlegt hat: Station, Scanner,
          Baujahr und Softwarestand.
        - Ohne den Filter liefert `setup` mehrere hundert Zeilen: Prozessor,
          Arbeitsspeicher, Netzwerk, Datenträger. Daraus füllt sich im
          Betrieb das Inventar.

??? tip "Hinweis 1 zu Station 2"
    Im Inventar beginnt jede Gruppe mit ihrem Namen in eckigen Klammern.
    Ein Terminal darf in mehreren Gruppen stehen.

??? tip "Hinweis 2 zu Station 2"
    Vergleicht in der Tabelle die Spalten Scanner und Baujahr. Zwei Werte
    kommen dort jeweils vor.

Die Lösung besprechen wir gemeinsam nach der Praxiszeit.

---

## Station 3: Trockenlauf und Pilotgruppe (10 Minuten, jede Person)

**Was ihr hier tut:** Ihr lest das Playbook und prüft es im Trockenlauf.
Dann verteilt ihr die Version 2.4.0 an die Pilotgruppe.

![Das Playbook verteilen.yml im Einzelnen: Ziel, Schrittgröße, Version, vier Schritte und die Funktionsprüfung](../assets/diagramme/verteil-playbook.png){ .diagramm }

1. Öffnet in VS Code die Datei `ansible/verteilen.yml` und lest sie durch.

    - Welche Version verteilt das Playbook?
    - Wie viele Terminals bearbeitet es gleichzeitig?
    - Was prüft der letzte Schritt?

2. **Trockenlauf** für die Pilotgruppe:

    ```bash
    docker compose exec steuerung ansible-playbook verteilen.yml --limit pilot --check --diff
    ```

    - Welche Schritte würden etwas ändern?
    - An welcher Stelle der Ausgabe seht ihr den Wechsel der Version?
    - Was zeigt der Hallenmonitor danach?

3. **Verteilen.** Legt den Hallenmonitor neben das Terminal und führt
   denselben Befehl ohne `--check --diff` aus:

    ```bash
    docker compose exec steuerung ansible-playbook verteilen.yml --limit pilot
    ```

    - Was passiert auf dem Hallenmonitor, während das Playbook läuft?
    - Was meldet der Schritt `Funktionsprüfung`?
    - Was steht unter `PLAY RECAP`?

4. Entscheidet: Hat die Pilotgruppe bestanden? Gebt ihr die Version für die
   Linie frei?

??? info "Die Schritte des Playbooks im Einzelnen"
    - **Paket von der Paketquelle holen:** Das Modul `get_url` lädt die
      Datei auf das Terminal. Liegt sie schon dort, lädt es nichts.
    - **Paket entpacken:** Der Befehl `tar` entpackt das Paket in einen
      Ordner, der wie die Version heißt. Die Zeile `creates` nennt eine
      Datei, an der Ansible erkennt, dass das schon erledigt ist.
    - **Auf die Version umschalten:** In der Datei
      `/opt/werkerterminal/aktiv` steht, welche Version läuft. Ansible
      schreibt die neue Nummer hinein.
    - **Terminal neu starten:** Dieser Schritt steht unter `handlers`. Er
      läuft nur, wenn der Schritt davor etwas geändert hat. Der Schritt
      „Den Neustart jetzt ausführen“ zieht ihn vor die Prüfung.
    - **Zustand abfragen und Funktionsprüfung:** Ansible fragt das Terminal
      nach seinem Zustand. Arbeitet der Scanner nicht, gilt die Verteilung
      auf diesem Terminal als gescheitert.

    Im Trockenlauf meldet die Funktionsprüfung noch die alte Version, denn
    umgeschaltet wurde nichts. Ob die neue Version arbeitet, zeigt erst die
    Verteilung.

    Auf einem Server mit Linux stünde beim Neustart das Modul `systemd`. Im
    Container gibt es kein systemd, deshalb ruft das Playbook den Befehl
    `dienst neu` auf.

??? tip "Hinweis 1 zu Station 3"
    Im Trockenlauf steht hinter jedem Schritt `changed` oder `ok`. `changed`
    heißt hier: Dieser Schritt würde etwas ändern.

??? tip "Hinweis 2 zu Station 3"
    Den Wechsel der Version zeigt `--diff` beim Schritt „Auf die Version
    umschalten“: eine Zeile mit Minus, eine mit Plus.

??? tip "Hinweis 3 zu Station 3"
    Eine Kachel wird beim Neustart für drei bis vier Sekunden grau. So lange
    lädt das Terminal seine Treiber.

Die Lösung besprechen wir gemeinsam nach der Praxiszeit.

---

## Station 4: Der erste Ring, mit Abbruchkriterium (12 Minuten, jede Person)

**Was ihr hier tut:** Bevor die Version an die Linie geht, legt ihr fest,
wann die Verteilung abbricht. Dann verteilt ihr an den ersten Ring.

1. **Das Abbruchkriterium eintragen.** Ergänzt in `ansible/verteilen.yml`
   direkt unter der Zeile mit `serial` eine neue Zeile, genauso tief
   eingerückt:

    ```yaml
      serial: 2                   # immer zwei Terminals gleichzeitig, dann die nächsten zwei
      max_fail_percentage: 0      # Abbruch, sobald ein Terminal scheitert
    ```

    ??? info "Die Zeilen im Einzelnen"
        - `serial: 2` teilt die Terminals in Gruppen zu je zwei. Ansible
          bearbeitet eine Gruppe vollständig, bevor die nächste beginnt.
          Das ist ein Rolling Update.
        - `max_fail_percentage` nennt den Anteil der Terminals einer Gruppe,
          der scheitern darf. Bei 0 genügt ein einziges gescheitertes
          Terminal und Ansible beginnt die nächste Gruppe nicht mehr.

2. Speichern und prüfen:

    ```bash
    docker compose exec steuerung ansible-playbook verteilen.yml --syntax-check
    ```

3. Legt den Hallenmonitor neben das Terminal und verteilt an den ersten
   Ring:

    ```bash
    docker compose exec steuerung ansible-playbook verteilen.yml --limit ring1
    ```

4. Lest die Ausgabe und den Hallenmonitor. In der Ausgabe steht ein Block
   mit `[ERROR]` und `Origin: /ansible/verteilen.yml`. Das ist kein
   Tippfehler in eurer Datei. Der Block nennt den Schritt des Playbooks,
   der einen Fehler gemeldet hat.

    - Was meldet Ansible, bei welchem Terminal?
    - Welche Terminals des Rings hat Ansible geändert? Welches hat es nicht
      mehr angefasst?
    - Was zeigt der Hallenmonitor oben rechts?

5. Eine Station steht, der Zähler läuft. Macht sofort mit Station 5 weiter.

??? tip "Hinweis 1 zu Station 4"
    `max_fail_percentage` steht genau unter `serial`, mit zwei Leerzeichen
    davor. Meldet die Prüfung einen Fehler, zeigt sie die Zeile und die
    Spalte.

??? tip "Hinweis 2 zu Station 4"
    Die Zeile mit `fatal:` nennt das Terminal und den Grund. `PLAY RECAP`
    listet nur die Terminals auf, die Ansible bearbeitet hat.

??? tip "Hinweis 3 zu Station 4"
    `NO MORE HOSTS LEFT` heißt: Ansible hat die Verteilung abgebrochen. Die
    nächste Gruppe des Rings kommt nicht mehr an die Reihe.

Die Lösung besprechen wir gemeinsam nach der Praxiszeit.

---

## Station 5: Der Rückweg und die Ursache (8 Minuten, jede Person)

**Was ihr hier tut:** Ihr bringt die stehende Station zurück auf die alte
Version. Erst danach sucht ihr die Ursache.

1. **Zurück auf 2.3.0**, nur für das gestörte Terminal:

    ```bash
    docker compose exec steuerung ansible-playbook verteilen.yml --limit wt-04 -e version=2.3.0
    ```

    ??? info "Der Befehl im Einzelnen"
        - `--limit wt-04` beschränkt den Lauf auf ein einzelnes Terminal.
        - `-e version=2.3.0` überschreibt für diesen einen Lauf die Version
          aus dem Playbook. Die Datei bleibt unverändert.
        - Die Version 2.3.0 liegt noch entpackt auf dem Terminal. Beim
          Schritt „Paket entpacken“ steht deshalb `ok`: nichts zu tun.
          Ansible holt das Paket, schaltet um und startet neu.

2. Seht auf den Hallenmonitor.

    - Läuft die Station wieder?
    - Wie viel Stillstand steht oben rechts? Notiert den Wert.

3. **Die Ursache suchen.** Ihr habt zwei Quellen: die Änderungshinweise zur
   Version 2.4.0 in der Paketquelle (<http://localhost:8096>) und eure
   Tabelle aus Station 2. Der Hallenmonitor hat den Fehler inzwischen dem
   Hersteller gemeldet. Die Paketquelle zeigt die Meldung oben an, bis die
   Antwort des Herstellers da ist.

    - Warum ist die Verteilung gerade auf diesem Terminal gescheitert?
    - Auf welchen Terminals wäre sie noch gescheitert?
    - Warum hat die Pilotgruppe den Fehler nicht gefunden?

4. Drei Terminals laufen jetzt mit 2.4.0, fünf mit 2.3.0. Holt ihr die drei
   auch zurück oder bleiben sie auf 2.4.0? Begründet in einem Satz.

??? tip "Hinweis 1 zu Station 5"
    In den Änderungshinweisen zu 2.4.0 steht eine Zeile zu den unterstützten
    Handscannern. Vergleicht sie mit der Spalte Scanner eurer Tabelle.

??? tip "Hinweis 2 zu Station 5"
    Seht nach, welchen Scanner die beiden Terminals der Pilotgruppe haben.

??? tip "Hinweis 3 zu Station 5"
    Fragt für jedes der drei Terminals: Läuft die Station? Ist die Lücke
    geschlossen? Was würde ein Rückweg dort verbessern?

Die Lösung besprechen wir gemeinsam nach der Praxiszeit.

---

## Station 6: Neue Pilotgruppe, neue Version, ganze Linie (14 Minuten, im Team)

**Was ihr hier tut:** Der Hersteller hat auf die Fehlermeldung reagiert, in
der Paketquelle liegt jetzt die Version 2.4.1. Ihr stellt die Pilotgruppe neu
zusammen und bringt die Version auf alle acht Terminals. Eine Person teilt
Terminal und Hallenmonitor, die Entscheidungen trefft ihr gemeinsam.

1. Lest in der Paketquelle die Änderungshinweise zu 2.4.1.

2. **Die Pilotgruppe neu zusammenstellen.** Ändert in `ansible/inventar.ini`
   die Gruppe `pilot`. Sie besteht weiter aus zwei Terminals. Wählt sie so,
   dass diese Pilotgruppe den Fehler von eben gefunden hätte.

3. **Die Version ändern.** Setzt in `ansible/verteilen.yml` die Version auf
   2.4.1:

    ```yaml
        version: "2.4.1"          # diese Version soll auf den Terminals laufen
    ```

4. Speichern und prüfen:

    ```bash
    docker compose exec steuerung ansible-playbook verteilen.yml --syntax-check
    ```

5. **Pilotgruppe:** erst der Trockenlauf, dann verteilen.

    ```bash
    docker compose exec steuerung ansible-playbook verteilen.yml --limit pilot --check --diff
    ```

    ```bash
    docker compose exec steuerung ansible-playbook verteilen.yml --limit pilot
    ```

    Hat die Pilotgruppe bestanden? Woran macht ihr das fest?

6. **Die Linie:** erst der erste Ring, dann der zweite. Seht dabei auf den
   Hallenmonitor.

    ```bash
    docker compose exec steuerung ansible-playbook verteilen.yml --limit ring1
    ```

    ```bash
    docker compose exec steuerung ansible-playbook verteilen.yml --limit ring2
    ```

7. **Der Abschluss.** Lasst euch den Bestand noch einmal ausgeben:

    ```bash
    docker compose exec steuerung ansible-playbook inventur.yml
    ```

    Stehen alle acht Terminals auf 2.4.1? Wenn nicht: Welches Terminal steht
    in keiner eurer drei Gruppen? Verteilt die Version auch dorthin, zum
    Beispiel mit `--limit wt-01`.

8. Haltet für die Auswertung fest:

    - Welche zwei Terminals standen in eurer Pilotgruppe und warum?
    - Wie viel Stillstand zeigt der Hallenmonitor am Ende?
    - Bei mindestens einem Terminal stand in einem der Läufe `changed=0`.
      Bei welchem und warum?

??? tip "Hinweis 1 zu Station 6"
    Eine Pilotgruppe soll die Vielfalt der Geräte abbilden. Bei den
    Terminals gibt es zwei Scanner.

??? tip "Hinweis 2 zu Station 6"
    Die Gruppe `pilot` im Inventar sieht danach zum Beispiel so aus: der
    Gruppenname in eckigen Klammern, darunter zwei Zeilen mit je einem
    Terminal. Ein Terminal darf gleichzeitig in `pilot` und in einem Ring
    stehen.

??? tip "Hinweis 3 zu Station 6"
    Steht ein Terminal in der Pilotgruppe und in einem Ring, kommt es
    zweimal an die Reihe. Beim zweiten Mal läuft dort schon die richtige
    Version. Steht ein Terminal in keiner der drei Gruppen, kommt es gar
    nicht an die Reihe.

Die Lösung besprechen wir gemeinsam nach der Praxiszeit.

---

## Bonus für die Schnellen

Die Bonus-Aufgaben haben ihre Musterlösung gleich dabei.

### Bonus 1: Noch einmal dasselbe (5 Minuten)

Alle acht Terminals laufen mit 2.4.1. Was passiert, wenn jemand das Playbook
ein zweites Mal startet, diesmal ohne `--limit`?

1. Sagt vorher: Wie viele Terminals starten neu?
2. Führt es aus und seht dabei auf den Hallenmonitor:

    ```bash
    docker compose exec steuerung ansible-playbook verteilen.yml
    ```

3. Was steht unter `PLAY RECAP` in der Spalte `changed`?

??? success "Musterlösung zu Bonus 1"
    Kein Terminal startet neu, bei allen steht `changed=0`. Ansible prüft
    bei jedem Schritt zuerst, ob das Ziel schon erreicht ist: Das Paket
    liegt da, es ist entpackt, in der Datei `aktiv` steht 2.4.1. Der
    Neustart steht unter `handlers` und läuft nur nach einer Änderung.

    Ein Playbook beschreibt den Zustand, der gelten soll, nicht eine Folge
    von Befehlen. Deshalb darf man es beliebig oft ausführen. Der
    Fachbegriff dafür heißt idempotent. Dasselbe Prinzip kennt ihr von
    Terraform: Ein zweites `apply` findet nichts mehr zu tun.

### Bonus 2: Der eigene Rechner (5 Minuten)

Wie viele Updates fehlen auf dem Rechner, an dem ihr gerade sitzt? Der
Befehl listet nur auf, er installiert nichts.

=== "Windows"

    ```powershell
    winget upgrade
    ```

    Beim ersten Aufruf fragt `winget`, ob ihr den Bedingungen der Quelle
    zustimmt. Ohne Zustimmung gibt es keine Liste.

=== "macOS"

    ```bash
    softwareupdate -l
    ```

    Wer Homebrew nutzt, fragt zusätzlich mit `brew outdated`.

=== "Linux (Ubuntu, Debian)"

    ```bash
    apt list --upgradable
    ```

1. Wie viele Einträge stehen in der Liste?
2. Vergleicht im Raum: Wer hat die meisten?
3. Was bräuchte die IT von Voltrad, um diese Zahl für alle 280 Rechner zu
   kennen?

??? success "Musterlösung zu Bonus 2"
    Die Zahl ist bei den meisten zweistellig. Auf jedem Rechner ist sie
    eine andere. Genau das ist das Problem der Handarbeit: Ohne ein Werkzeug
    kennt niemand den Stand.

    Die IT braucht zwei Dinge: eine Inventarisierung, die diese Liste von
    jedem Rechner einsammelt. Dazu eine Softwareverteilung, die die Updates
    gesteuert einspielt. Beides leisten Werkzeuge für das Client-Management. `winget`
    allein ist eine Paketverwaltung für einen Rechner: Es installiert und
    aktualisiert, kennt aber keine Ringe, keine Pilotgruppe und keinen
    Überblick über alle Geräte.

### Bonus 3: Aufräumen (8 Minuten)

Die Version 2.4.0 hat einen bekannten Fehler. Trotzdem liegt sie noch auf
mehreren Terminals: als Paket und entpackt als Ordner. Schreibt ein Playbook,
das sie überall entfernt.

1. Legt in VS Code die Datei `ansible/aufraeumen.yml` an, mit diesem Anfang:

    ```yaml
    - name: Alte Version entfernen
      hosts: terminals
      gather_facts: false
      vars:
        alt: "2.4.0"
      tasks:
        - name: Ordner der alten Version entfernen
          ansible.builtin.file:
            path: "/opt/werkerterminal/versionen/{{ alt }}"
            state: absent
    ```

2. Ergänzt einen zweiten Schritt, der das Paket
   `/opt/pakete/werkerterminal-2.4.0.tar.gz` entfernt.
3. Prüft die Datei mit `--syntax-check` und führt sie aus:

    ```bash
    docker compose exec steuerung ansible-playbook aufraeumen.yml
    ```

4. Führt sie ein zweites Mal aus. Was ändert sich in der Ausgabe?
5. Sollte auch die Version 2.3.0 von den Terminals verschwinden?

??? success "Musterlösung zu Bonus 3"
    Der zweite Schritt sieht aus wie der erste, mit dem Pfad des Pakets:

    ```yaml
        - name: Paket der alten Version entfernen
          ansible.builtin.file:
            path: "/opt/pakete/werkerterminal-{{ alt }}.tar.gz"
            state: absent
    ```

    Beim ersten Lauf steht bei den Terminals, auf denen 2.4.0 lag,
    `changed`. Beim zweiten Lauf steht überall `ok`, denn `state: absent`
    beschreibt nur das Ziel: Die Datei soll fehlen.

    Die Version 2.3.0 ist im Augenblick der Rückweg. Sie bleibt, bis 2.4.1
    einige Tage ohne Störung gelaufen ist. Danach gehört auch sie entfernt,
    denn sie enthält die Sicherheitslücke. Ein Playbook zum Aufräumen darf
    nie die Version löschen, die gerade läuft.

### Bonus 4: Alle auf einmal (8 Minuten)

Was wäre passiert, wenn Herr Kaya die Version 2.4.0 ohne Pilotgruppe und
ohne Ringe verteilt hätte? Diese Aufgabe setzt alles zurück. Macht sie erst
nach Station 6.

1. Setzt alle Terminals auf den Anfang zurück:

    ```bash
    docker compose down
    ```

    ```bash
    docker compose up -d
    ```

2. Ändert in `ansible/verteilen.yml` drei Dinge: `serial: 8`, die Zeile mit
   `max_fail_percentage` löschen, die Version zurück auf `"2.4.0"`.
3. Sagt vorher: Wie viele Stationen stehen danach?
4. Führt das Playbook ohne `--limit` aus und seht auf den Hallenmonitor:

    ```bash
    docker compose exec steuerung ansible-playbook verteilen.yml
    ```

5. Bringt die Linie wieder in Ordnung: Version `"2.4.1"` eintragen und das
   Playbook noch einmal ausführen. Die Paketquelle bietet 2.4.1 erst an,
   wenn der Fehler beim Hersteller gemeldet ist. Das dauert etwa eine
   Minute.

??? success "Musterlösung zu Bonus 4"
    Drei Stationen stehen gleichzeitig: wt-04, wt-06 und wt-07, alle mit dem
    Scanner SC-200. In Station 4 war es eine einzige, weil die Verteilung
    in Gruppen zu zwei lief und nach dem ersten Fehler abbrach.

    Der Unterschied ist die Reichweite des Fehlers. Die Pilotgruppe und die
    Ringe verhindern den Fehler nicht. Sie sorgen dafür, dass er wenige
    Geräte trifft und früh auffällt.

### Denkaufgabe: Ein Rollout-Plan für 280 Rechner (12 Minuten)

Der Hersteller des ERP-Systems liefert eine neue Version des Programms für
die Arbeitsplätze. Sie muss auf alle Rechner, die mit dem ERP arbeiten.
Voltrad hat 280 Rechner:

| Bereich | Rechner |
|---|---|
| IT | 6 |
| Verwaltung, Einkauf, Finanzen | 144 |
| Konstruktion (CAD-Arbeitsplätze) | 20 |
| Vertrieb (Notebooks, oft unterwegs) | 60 |
| Fertigung und Lager, in zwei Schichten von 6 bis 22 Uhr | 50 |

Schreibt den Plan auf eine Seite:

1. In welchen Ringen verteilt ihr, in welcher Reihenfolge und mit wie vielen
   Rechnern je Ring?
2. Wer gehört in die Pilotgruppe?
3. Wann wird in der Fertigung installiert?
4. Zwei Abbruchkriterien, jedes mit der Folge.
5. Wer entscheidet über den Abbruch?

??? success "Musterlösung zur Denkaufgabe"
    | Ring | Wer | Rechner | Wann |
    |---|---|---|---|
    | 0 | IT | 6 | sofort |
    | 1 | Pilotgruppe: aus jedem Bereich Rechner, auch ein CAD-Arbeitsplatz, ein Notebook im Vertrieb und ein Rechner im Lager | 14 | nach zwei Tagen ohne Störung in Ring 0 |
    | 2 | Verwaltung, Einkauf, Finanzen | 140 | nach einer Woche mit einem Monatsabschluss in der Pilotgruppe |
    | 3 | Konstruktion und Vertrieb | 74 | danach, die Notebooks sobald sie im Firmennetz sind |
    | 4 | Fertigung und Lager | 46 | zuletzt, am Samstag oder nach 22 Uhr |

    Die Pilotgruppe wird nicht nach Freiwilligkeit gewählt. Sie bildet die
    Vielfalt ab: jedes Gerätemodell, jeder Bereich, jeder Sonderfall wie der
    Etikettendrucker im Lager. Sie arbeitet mindestens einen vollständigen
    Ablauf durch, bei einem ERP also auch einen Abschluss.

    Die Fertigung kommt zuletzt und außerhalb der Schichten. Das Fenster
    muss lang genug sein für die Installation, die Prüfung und den Rückweg.

    Abbruchkriterien, vorher festgelegt: Scheitert die Installation auf mehr
    als fünf Prozent der Rechner eines Rings, pausiert die Verteilung und
    die IT sucht die Ursache. Lässt sich nach der Installation kein Auftrag
    mehr anlegen, wird der Ring sofort auf die alte Version zurückgesetzt.

    Über den Abbruch entscheidet eine Person mit Namen, hier Frau Vogt, mit
    Herrn Kaya als Vertretung. Für die Fertigung stimmt sie sich mit Herrn
    Yilmaz ab.

---

## Aufräumen

Nach der Auswertung braucht ihr den Stack nicht mehr. Wer ihn behalten will,
hält ihn nur an:

```bash
docker compose stop
```

Wer ihn ganz entfernen will, löscht Container und Netz:

```bash
docker compose down
```

??? info "Die Befehle im Einzelnen"
    - `stop` hält die Container an und löscht nichts. Die Terminals
      behalten ihre Version.
    - `down` entfernt die Container und das Netz des Stacks. Nach dem
      nächsten `up -d` laufen alle Terminals wieder mit 2.3.0.
    - Eure Änderungen an Inventar und Playbook liegen im Ordner `ansible`
      auf eurem Rechner und bleiben in beiden Fällen erhalten.
    - Das Abbild `voltrad-verteilung` bleibt auf eurem Rechner. Wer den
      Platz braucht, entfernt es in Docker Desktop unter **Images**.

---

## Wenn es klemmt

| Was ihr seht | Woran es liegt | Was hilft |
|---|---|---|
| Beim Bauen bricht `apk add` mit `temporary error` ab | Docker erreicht die Paketserver nicht | Internetverbindung prüfen, dann `docker compose up -d --build` wiederholen. |
| `no configuration file provided: not found` | Das Terminal steht nicht im Ordner mit `compose.yaml` | In VS Code den Ordner öffnen, in dem `compose.yaml` direkt liegt. Danach ein neues Terminal öffnen. |
| `service "steuerung" is not running` | Der Stack läuft nicht | `docker compose up -d`, danach `docker compose ps`. |
| `UNREACHABLE!` und `Could not resolve hostname` | Der Container dieses Terminals läuft nicht | `docker compose up -d` startet ihn wieder. |
| Auf dem Hallenmonitor steht „noch keine Antwort“ | Die Terminals starten gerade | Fünf Sekunden warten. |
| `YAML parsing failed` oder `is not a valid attribute for a Play` | Eine Zeile im Playbook ist falsch eingerückt oder falsch geschrieben | Ansible zeigt die Zeile und die Spalte. `max_fail_percentage` steht genau unter `serial`. |
| `Could not match supplied host pattern` | Die Gruppe hinter `--limit` gibt es im Inventar nicht oder sie ist leer | Schreibweise prüfen. In `inventar.ini` steht unter jedem Gruppennamen mindestens ein Terminal. |
| `HTTP Error 404: Not Found` beim Schritt „Paket von der Paketquelle holen“ | Diese Version gibt es in der Paketquelle nicht oder noch nicht | Versionsnummer im Playbook prüfen. Die Version `2.4.1` erscheint erst rund eine Minute, nachdem eine Station gestanden hat. Die Paketquelle zeigt, was sie gerade anbietet. |
| Die Verteilung trifft alle acht Terminals | `--limit` vergessen | Mit `docker compose down` und `docker compose up -d` stehen alle wieder auf 2.3.0. Dann bei der Station weitermachen, an der ihr wart. |
| Ein Terminal bleibt nach dem Rückweg rot | Der Rückweg lief auf einem anderen Terminal oder mit einer anderen Version | `--limit` und `-e version=2.3.0` im Befehl prüfen. `docker compose exec wt-04 dienst status` zeigt, was dort läuft. |
| Der Browser erreicht `localhost:8095` nicht | Der Port ist auf eurem Rechner belegt oder der Container läuft nicht | `docker compose ps` prüfen. Bei belegtem Port in `compose.yaml` die linke Zahl ändern, zum Beispiel `"8195:8095"`, dann `docker compose up -d`. |

---

## Was ihr zur Auswertung mitbringt

1. Worin unterscheiden sich die acht Terminals?
2. Was hat der Trockenlauf gezeigt? Hättet ihr die erste Pilotgruppe
   freigegeben?
3. Was hat Ansible im ersten Ring gemeldet? Welches Terminal blieb
   verschont?
4. Euer Stillstand in Minuten und Sekunden.
5. Eure neue Pilotgruppe mit Begründung.
6. Denkfrage: Heute habt ihr jeden Schritt selbst ausgelöst: verteilen,
   prüfen, abbrechen, zurücknehmen. Was müsste ein System können, das diese
   Schritte für eine Anwendung allein übernimmt, auch nachts?

---

## Weiterlesen

- [Softwareverteilung & Deployment](softwareverteilung.md): der Prozess,
  Pakete, Werkzeuge und die Strategien ausführlich
- [Übung: Rollout-Plan](uebung-rollout.md): eine größere Planungsaufgabe für
  einen Betrieb mit drei Standorten
- [Container-Orchestrierung (Kubernetes)](kubernetes-grundlagen.md):
  dieselben Bausteine, eingebaut in eine Plattform
- [Praxis: Verfügbarkeit bei Voltrad](../betrieb/praxis-verfuegbarkeit.md):
  dort kam das Rolling Update zum ersten Mal vor
- [Monitoring & Betrieb](../betrieb/monitoring.md): woran man während einer
  Verteilung erkennt, ob sie gut läuft
