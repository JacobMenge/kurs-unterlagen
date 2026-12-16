---
title: "Praxis: Der Konfigurator als Container"
description: "CI/CD Teil 2 ganz im Browser: ein eigenes Repository aus einer Vorlage anlegen, ein Passwort als Secret ablegen, das Image des Konfigurators von Voltrad in der GitHub Container Registry finden, Version 3.2 ausliefern und den Fehler im Dockerfile selbst finden, zum Schluss main schützen und über einen Pull Request ändern."
---

# Praxis: Der Konfigurator als Container

Auf der Webseite von Voltrad stellt sich die Kundschaft ihr E-Bike im
**Konfigurator** zusammen und sieht sofort den Preis. Der Konfigurator ist ein
kleines Python-Programm. Er hat außerdem einen Bereich **Verwaltung**, in dem
sich das Team aus dem Vertrieb mit einem Passwort anmeldet.

Bisher hat ein Admin das Programm von Hand auf den Server kopiert. Ab heute
übernimmt das eine **Pipeline**: Sie prüft den Code, baut daraus ein
**Image**, startet es zur Probe als Container und legt es in eine
**Registry**. Von dort holt sich jeder Server genau dieses Image. Die
Pipeline ist schon fertig. Ihr setzt sie ein, gebt ihr das Passwort auf
sicherem Weg, liefert eine neue Version aus und sorgt dafür, dass niemand
mehr ungeprüft etwas ändert.

!!! abstract "Ziel"
    Am Ende könnt ihr:

    - ein Passwort als Secret ablegen, sodass es nirgends im Klartext steht
    - ein Image in der Registry finden und seine Tags lesen
    - aus dem Protokoll einer Pipeline den Fehler ableiten und selbst beheben
    - einen Branch schützen und eine Änderung über einen Pull Request einbringen
    - erklären, was im Pull Request geprüft und was erst nach dem Merge
      ausgeliefert wird

!!! note "Alles läuft im Browser"
    Ihr braucht nur euren Browser und euer GitHub-Konto. Kein Terminal, keine
    Installation. Die Schritte sind für Windows, macOS und Linux gleich. Nur
    Bonus 2 nutzt Docker Desktop, wenn ihr es installiert habt.

!!! warning "Euer Repository ist öffentlich"
    Der Branch-Schutz aus Station 5 wirkt im kostenlosen Konto nur bei
    öffentlichen Repositories. Alles, was ihr eintragt, kann also jede Person
    im Internet lesen. Das Passwort aus Station 2 ist davon ausgenommen: Es
    liegt verschlüsselt bei GitHub. Nehmt trotzdem kein echtes Passwort,
    sondern denkt euch eines aus.

## Womit ihr startet

Ihr legt heute ein **neues** Repository an. Das Repository `voltrad-aktion`
vom Montag braucht ihr nicht, lasst es einfach liegen.

Die Stationen bauen aufeinander auf. Was ihr in einer Station einrichtet,
bleibt für alle folgenden bestehen. Zu Beginn jeder Station steht unter
**Ausgangslage**, was bis dahin erledigt sein muss.

| Station | Was passiert | Zeit |
|---|---|---|
| 1 | Ein eigenes Repository aus der Vorlage anlegen, der erste Lauf wird rot | 8 Min. |
| 2 | Das Passwort als Secret ablegen und die Pipeline neu starten | 10 Min. |
| 3 | Das Image in der Registry finden | 10 Min. |
| 4 | Version 3.2 ausliefern und den Fehler selbst beheben | 20 Min. |
| 5 | main schützen und über einen Pull Request ändern | 17 Min. |
| Bonus | Ein kaputter Vorschlag, das Image lokal starten, das Passwort im Protokoll | je 5 bis 10 Min. |

Pflicht sind die Stationen 1 bis 5. Zu jeder Station gibt es Fragen. Notiert
eure Antworten, wir besprechen sie in der Auswertung.

!!! info "Hinweise und Lösungen"
    Unter jeder Station stehen Hinweise zum Aufklappen. Kommt ihr nicht
    weiter, öffnet sie der Reihe nach. Jeder Hinweis verrät etwas mehr. Reicht
    das nicht, steht ganz unten die **Lösung Schritt für Schritt** mit den
    Antworten auf die Fragen. Versucht es zuerst selbst, so bleibt am meisten
    hängen.

!!! tip "Zu zweit arbeiten"
    Jede Person hat ihr eigenes Repository. Im Gruppenraum hilft es, zu zweit
    zu arbeiten: Eine Person teilt den Bildschirm und klickt, die andere liest
    die Station vor und achtet auf die Fragen. Bei der nächsten Station
    wechselt ihr.

??? info "Die neuen Begriffe in Kürze"
    | Begriff | Was er bedeutet |
    |---|---|
    | **Image** | Ein unveränderliches Paket aus Programm, Laufzeit und Bibliotheken. Gebaut nach dem Rezept im `Dockerfile`. |
    | **Container** | Ein laufendes Image. |
    | **Registry** | Ein Server, der Images speichert und ausgibt. Heute die GitHub Container Registry unter `ghcr.io`. |
    | **Tag** | Ein Etikett auf einem Image, zum Beispiel `3.1` oder `latest`. Ein Image kann mehrere Tags tragen. |
    | **Secret** | Ein geheimer Wert wie ein Passwort, den GitHub verschlüsselt speichert und nur während eines Laufs herausgibt. |
    | **Maskierung** | Steht ein Secret im Protokoll, ersetzt GitHub es durch `***`. |
    | **Branch** | Eine Arbeitskopie des Codes. `main` ist der Branch, aus dem ausgeliefert wird. |
    | **Pull Request** | Ein Vorschlag, eine Änderung aus einem Branch in `main` zu übernehmen. |
    | **Status Check** | Das Ergebnis der Pipeline an einem Pull Request. |
    | **Merge** | Das Übernehmen der Änderung in `main`. |

### Was im Repository steckt

| Datei | Inhalt |
|---|---|
| `konfigurator.py` | Das Programm. Es zeigt die Preise und hat einen Bereich Verwaltung mit Passwort. |
| `VERSION` | Die Versionsnummer, am Anfang `3.1`. Ab `3.2` zeigt der Konfigurator die Preise für 2027. |
| `preisliste-2026.json`, `preisliste-2027.json` | Die Preise der vier Modelle für jedes Jahr. |
| `Dockerfile` | Das Rezept für das Image. |
| `.github/workflows/pipeline.yml` | Die Pipeline. |

Die Pipeline hat drei Jobs, die nacheinander laufen:

| Job | Was er tut |
|---|---|
| **Prüfen** | Prüft, ob der Python-Code und die Preislisten in Ordnung sind. |
| **Bauen und testen** | Baut das Image, startet es als Container und fragt drei Adressen ab: `/bereit`, `/api` und `/verwaltung` mit dem Passwort. |
| **Ausliefern** | Baut das Image mit der Nummer aus `VERSION` und legt es in die Registry. |

Bei einem Push auf `main` und bei **Run workflow** laufen alle drei. Bei einem
Pull Request laufen nur die ersten beiden. Wo das steht, findet ihr in
Station 5 heraus.

---

## Station 1: Ein eigenes Repository anlegen (8 Minuten)

**Ausgangslage:** Ihr seid bei GitHub angemeldet. Mehr braucht ihr nicht.

1. Öffnet die Vorlage:
   [github.com/JacobMenge/voltrad-konfigurator-vorlage](https://github.com/JacobMenge/voltrad-konfigurator-vorlage)

2. Klickt oben rechts auf **Use this template** und dann auf
   **Create a new repository**. So kennt ihr es vom Montag.

3. Füllt das Formular aus:

    - Die Vorlage (1) ist schon eingetragen.
    - Als **Repository name** (2) tragt ihr `voltrad-konfigurator` ein.
    - Die Sichtbarkeit (3) muss **Public** sein.
    - Mit **Create repository** (4) legt ihr es an.

    ![Das Formular Create a new repository mit Vorlage, Name, Sichtbarkeit und Knopf](../assets/diagramme/konfig-foto-anlegen.png){ .diagramm }

4. Öffnet den Reiter **Actions**. Nach ein paar Sekunden erscheint ein Lauf
   mit dem Namen **Initial commit**. Wartet, bis er fertig ist. Er wird
   **rot**. Ihr habt nichts falsch gemacht. Findet heraus, warum.

**Fragen zu Station 1:**

1. Welche Jobs sind grün, welcher ist rot und welcher wurde übersprungen?
2. Welche Meldung steht im Protokoll des roten Jobs?
3. Liegt der Fehler im Code oder in der Umgebung, in der das Programm läuft?

??? tip "Hinweis 1 zu Station 1"
    Klickt den Lauf an und dann links auf den roten Job. Die Schritte lassen
    sich aufklappen. Der rote Schritt ist schon offen.

??? tip "Hinweis 2 zu Station 1"
    Unter **Ausgabe des Containers** steht, was das Programm beim Start
    gemeldet hat. Welcher Wert fehlt ihm?

??? success "Lösung zu Station 1: Schritt für Schritt"
    1. Öffnet den Reiter **Actions** und klickt den Lauf **Initial commit** an.
    2. Klickt links auf den roten Job **Bauen und testen** (1). Der Schritt
       **Container testen** ist schon aufgeklappt.
    3. Unter **Ausgabe des Containers** steht die Meldung des Programms (2).

    ![Der rote Job Bauen und testen mit der Fehlermeldung des Containers](../assets/diagramme/konfig-foto-erstlog.png){ .diagramm }

    **Die Antworten auf die Fragen:**

    1. **Prüfen** ist grün, **Bauen und testen** ist rot. **Ausliefern** wurde
       übersprungen, weil es mit `needs` auf Bauen und testen wartet.
    2. `FEHLER: Die Umgebungsvariable ADMIN_PASSWORT ist leer. Ohne Passwort
       startet die Verwaltung nicht.`
    3. In der Umgebung. Der Code ist in Ordnung, das zeigt der grüne Job
       Prüfen. Dem Programm fehlt nur ein Wert, den ihr in Station 2 als Secret
       ablegt.

---

## Station 2: Das Passwort als Secret ablegen (10 Minuten)

**Ausgangslage:** Euer Repository `voltrad-konfigurator` ist angelegt, der
erste Lauf ist rot.

Der Konfigurator braucht ein Passwort für den Bereich Verwaltung. Es darf
nicht im Code stehen, denn euer Repository ist öffentlich. Deshalb legt ihr
es als **Secret** ab. Die Pipeline holt es sich beim Lauf und gibt es dem
Container beim Start mit.

1. Öffnet den Reiter **Settings** (1). Links klappt ihr
   **Secrets and variables** (2) auf und wählt **Actions** (3). Dann klickt
   ihr auf **New repository secret** (4).

    ![Settings, Secrets and variables, Actions mit dem Knopf New repository secret](../assets/diagramme/konfig-foto-secrets.png){ .diagramm }

2. Füllt das Formular aus:

    - **Name** (1): `ADMIN_PASSWORT`, genau so: alles groß, `SS` statt `ß`.
    - **Secret** (2): ein Passwort, das ihr euch ausdenkt. Merkt es euch für
      Bonus 2.
    - Mit **Add secret** (3) speichert ihr.

    ![Das Formular New secret mit Name, Wert und Add secret](../assets/diagramme/konfig-foto-secretneu.png){ .diagramm }

3. Startet die Pipeline neu: Reiter **Actions** (1), links die Pipeline
   **Konfigurator bauen und ausliefern** (2), rechts **Run workflow**
   aufklappen (3) und mit dem grünen **Run workflow** (4) starten.

    ![Der Reiter Actions mit geöffnetem Menü Run workflow](../assets/diagramme/konfig-foto-starten.png){ .diagramm }

4. Wartet, bis der Lauf fertig ist. Diesmal laufen alle drei Jobs.

**Fragen zu Station 2:**

1. Sucht im Job **Bauen und testen** den Schritt **Container testen** und
   klappt ihn auf. Wo taucht das Passwort auf und wie sieht es dort aus?
2. Öffnet das Secret noch einmal unter **Settings**. Könnt ihr den Wert
   wieder lesen?
3. Wie lange hat der ganze Lauf gedauert?

??? tip "Hinweis 1 zu Station 2"
    Klickt in einem aufgeklappten Schritt auf die erste Zeile, die mit
    **Run** beginnt. Dann seht ihr, mit welchen Befehlen und Werten der
    Schritt gestartet wurde.

??? tip "Hinweis 2 zu Station 2: Der Lauf ist trotz Secret rot"
    Prüft den Namen des Secrets. Schon ein kleiner Unterschied wie
    `ADMIN_PASSWORD` mit D oder ein ß reicht. Dann findet die Pipeline es
    nicht. Ein falsch benanntes Secret löscht ihr und legt es neu an.

??? success "Lösung zu Station 2: Schritt für Schritt"
    1. **Settings** → **Secrets and variables** → **Actions** →
       **New repository secret**.
    2. Name `ADMIN_PASSWORT`, als Wert ein ausgedachtes Passwort, dann
       **Add secret**.
    3. **Actions** → links **Konfigurator bauen und ausliefern** → rechts
       **Run workflow** → grünes **Run workflow**.
    4. Wartet, bis alle drei Jobs grün sind. Öffnet dann den Job
       **Bauen und testen**, klappt den Schritt **Container testen** auf und
       darin die oberste Zeile, die mit **Run** beginnt.

    ![Der Schritt Container testen mit dem maskierten Passwort und der Ausgabe des Containers](../assets/diagramme/konfig-foto-maskiert.png){ .diagramm }

    ![Der grüne Lauf mit Prüfen, Bauen und testen und Ausliefern](../assets/diagramme/konfig-foto-gruen.png){ .diagramm }

    **Die Antworten auf die Fragen:**

    1. Im Kopf des Schritts steht `ADMIN_PASSWORT: ***` (1). GitHub ersetzt
       den Wert durch drei Sterne. Dass er trotzdem wirkt, zeigt die Zeile
       `Verwaltung: angemeldet als admin` (2).
    2. Nein. GitHub zeigt den Wert nach dem Speichern nie wieder an, auch euch
       nicht. Ihr könnt ihn nur überschreiben oder löschen.
    3. In der Probe zwischen 40 Sekunden und anderthalb Minuten. Der erste
       Lauf mit Ausliefern ist der langsamste, weil die Registry das Paket erst
       anlegt.

---

## Station 3: Das Image in der Registry finden (10 Minuten)

**Ausgangslage:** Das Secret ist angelegt und der Lauf aus Station 2 ist grün,
auch der Job **Ausliefern**.

Der Job **Ausliefern** hat euer Image in die GitHub Container Registry
gelegt. Dort holt es sich später jeder Server.

1. Öffnet die Startseite eures Repositorys, den Reiter **Code**. Rechts unter
   **Packages** (1) steht jetzt `voltrad-konfigurator`. Klickt darauf.

    ![Die Startseite des Repositorys mit dem Eintrag unter Packages](../assets/diagramme/konfig-foto-repopaket.png){ .diagramm }

2. Seht euch die Seite des Pakets an und beantwortet die Fragen.

**Fragen zu Station 3:**

1. Unter welchem vollen Namen liegt euer Image? Achtet auf Groß- und
   Kleinschreibung.
2. Welche Tags trägt es und woher kommt die Zahl?
3. Ist das Paket öffentlich oder privat? Wer darf es holen und wer darf ein
   neues Image ablegen?

??? tip "Hinweis 1 zu Station 3: Unter Packages steht nichts"
    Das Paket erscheint erst, wenn der Job **Ausliefern** einmal grün war.
    Ladet die Seite neu. Ist **Ausliefern** rot, schaut unter
    [Wenn es klemmt](#wenn-es-klemmt).

??? tip "Hinweis 2 zu Station 3"
    Unter **Recent tagged image versions** stehen die Tags. Den vollen Namen
    zeigt der Befehl ganz oben, der mit `docker pull` beginnt. Für die Frage,
    wer ablegen darf: In welchem Schritt der Pipeline meldet sie sich bei der
    Registry an und womit?

??? success "Lösung zu Station 3: Schritt für Schritt"
    1. Öffnet den Reiter **Code**. Klickt rechts unter **Packages** auf
       `voltrad-konfigurator`.
    2. Oben steht der Befehl `docker pull` mit dem vollen Namen (1). Unter
       **Recent tagged image versions** stehen die Tags (2).

    ![Die Seite des Pakets mit dem Befehl docker pull und den Tags](../assets/diagramme/konfig-foto-paket.png){ .diagramm }

    **Die Antworten auf die Fragen:**

    1. `ghcr.io/euer-name/voltrad-konfigurator`, euer GitHub-Name in
       Kleinbuchstaben. Die Registry erlaubt keine Großbuchstaben. Deshalb
       wandelt die Pipeline den Namen um.
    2. `3.1` und `latest`. Die 3.1 stammt aus der Datei `VERSION`. `latest`
       setzt die Pipeline bei jedem Ausliefern dazu. Beide Tags hängen am
       selben Image.
    3. Öffentlich, wie euer Repository. Holen darf es jeder mit
       `docker pull`. Ablegen darf nur, wer sich mit Schreibrechten anmeldet.
       Bei euch ist das die Pipeline: Im Schritt **Bei der Registry anmelden**
       meldet sie sich mit dem `GITHUB_TOKEN` an. Das Schreiben erlaubt die
       Zeile `packages: write` unter `permissions`.

---

## Station 4: Version 3.2 ausliefern (20 Minuten)

**Ausgangslage:** In der Registry liegt euer Image mit dem Tag `3.1`.

Im Januar gelten neue Preise. Die Preisliste für 2027 liegt schon im
Repository. Der Konfigurator zeigt sie ab Version 3.2. Ihr liefert jetzt
diese Version aus.

1. Öffnet die Datei `VERSION` (1) und klickt oben rechts auf den Stift.
2. Ändert `3.1` in `3.2` (2) und klickt auf **Commit changes** (3). Im
   Fenster danach bleibt **Commit directly to the main branch** gewählt.

    ![Die Datei VERSION im Editor mit der neuen Nummer 3.2](../assets/diagramme/konfig-foto-version.png){ .diagramm }

3. Öffnet den Reiter **Actions** und seht dem Lauf zu.

Der Lauf wird rot. Ab hier löst ihr die Station selbst: Findet heraus, was
fehlt. Behebt es danach mit einer Änderung im Browser. Die Hinweise helfen
euch Schritt für Schritt. Die Station ist
geschafft, wenn ein Lauf mit Version 3.2 komplett grün ist.

**Fragen zu Station 4:**

1. Welcher Job wird rot und was steht im Protokoll?
2. Was liegt nach dem roten Lauf in der Registry? Hat ein Server das kaputte
   Image bekommen können?
3. Welche Datei habt ihr geändert, welche Zeile und warum war das nötig?
4. Welche Tags tragen die Images in der Registry, nachdem der Lauf grün ist?

??? tip "Hinweis 1 zu Station 4"
    Lest die Ausgabe des Containers im roten Schritt genau. Welche Datei
    vermisst das Programm und wo sucht es sie?

??? tip "Hinweis 2 zu Station 4"
    Die Datei liegt in eurem Repository, das könnt ihr im Reiter **Code**
    sehen. Im Image fehlt sie trotzdem. Welche Datei bestimmt, was ins Image
    kommt?

??? tip "Hinweis 3 zu Station 4"
    Öffnet das `Dockerfile`. Eine Zeile kopiert Dateien aus dem Repository
    ins Image. Vergleicht, welche Dateien dort stehen und welche das Programm
    ab Version 3.2 braucht.

??? tip "Hinweis 4 zu Station 4: Es ist immer noch rot"
    Achtet auf die Schreibweise des Dateinamens und auf die Leerzeichen
    zwischen den Namen. Das Ziel `./` muss am Ende der Zeile stehen bleiben.

??? success "Lösung zu Station 4: Schritt für Schritt"
    1. Öffnet den roten Lauf und links den Job **Bauen und testen** (1).
       Unter **Ausgabe des Containers** steht, was fehlt (2).

        ![Der rote Lauf mit der Meldung, dass die Preisliste 2027 fehlt](../assets/diagramme/konfig-foto-rot32log.png){ .diagramm }

    2. Im Reiter **Code** seht ihr: `preisliste-2027.json` liegt im
       Repository. Im Image fehlt sie, weil das `Dockerfile` nur die Dateien
       kopiert, die in der COPY-Zeile stehen.
    3. Öffnet das `Dockerfile` mit dem Stift. Ändert Zeile 8 von

        ```dockerfile
        COPY konfigurator.py VERSION preisliste-2026.json ./
        ```

        in

        ```dockerfile
        COPY konfigurator.py VERSION preisliste-2026.json preisliste-2027.json ./
        ```

        ![Das Dockerfile mit der ergänzten COPY-Zeile](../assets/diagramme/konfig-foto-dockerfix.png){ .diagramm }

    4. **Commit changes** und im Fenster danach direkt auf `main` speichern.
       Der neue Lauf wird grün.
    5. Öffnet unter **Packages** wieder euer Paket. `latest` ist zu `3.2`
       gewandert (1), `3.1` liegt weiter darunter (2).

        ![Die Seite des Pakets mit den Tags 3.2, latest und 3.1](../assets/diagramme/konfig-foto-paket32.png){ .diagramm }

    **Die Antworten auf die Fragen:**

    1. **Bauen und testen** ist rot. Im Protokoll steht `FEHLER: Preisliste
       2027 fehlt: /app/preisliste-2027.json ist nicht im Image.`
    2. Nichts Neues. **Ausliefern** wurde übersprungen, in der Registry lag
       weiter nur `3.1`. Kein Server konnte das kaputte Image holen. Die
       Kundschaft sah weiter die Preise für 2026.
    3. Das `Dockerfile`, Zeile 8 mit `COPY`. Ins Image kommt nur, was dort
       steht. Die Datei lag im Repository, im Image fehlte sie.
    4. `3.2` und `latest` hängen am neuen Image, `3.1` am alten. `3.1` ist
       euer Rückweg, falls mit 3.2 etwas nicht stimmt.

---

## Station 5: main schützen (17 Minuten)

**Ausgangslage:** Version 3.2 ist ausgeliefert, der letzte Lauf auf `main`
ist grün.

Bisher konnte jede Änderung direkt auf `main` landen und wurde sofort
ausgeliefert. Jetzt stellt ihr eine Regel auf: Änderungen an `main` kommen
nur noch über einen **Pull Request** und nur, wenn die Pipeline sie vorher
geprüft hat.

### Teil A: Die Regel anlegen

1. Öffnet **Settings** (1), links **Branches** (2) und klickt auf
   **Add classic branch protection rule** (3).

    ![Settings, Branches mit dem Knopf Add classic branch protection rule](../assets/diagramme/konfig-foto-branches.png){ .diagramm }

2. Tragt bei **Branch name pattern** (1) `main` ein. Setzt den Haken bei
   **Require a pull request before merging** (2). Darunter nehmt ihr den
   Haken bei **Require approvals** (3) wieder heraus. Ihr arbeitet allein und
   könnt euch nicht selbst genehmigen.

    ![Die Regel mit Branch name pattern main und Require a pull request](../assets/diagramme/konfig-foto-regel1.png){ .diagramm }

3. Setzt den Haken bei **Require status checks to pass before merging** (1).
   Im Suchfeld darunter tippt ihr die Namen eurer Jobs und wählt **Prüfen**
   und **Bauen und testen** aus (2). Die Vorschläge erscheinen nur für Jobs,
   die schon einmal gelaufen sind.

    ![Require status checks mit den beiden Pflicht-Checks Prüfen und Bauen und testen](../assets/diagramme/konfig-foto-regel2.png){ .diagramm }

4. Ganz unten setzt ihr den Haken bei
   **Do not allow bypassing the above settings** (1). Dann gilt die Regel
   auch für euch als Eigentümer. Mit **Create** (2) legt ihr die Regel an.
   Fragt GitHub dabei nach eurer Anmeldung oder einem Code, bestätigt ihr
   das wie beim Login.

    ![Do not allow bypassing und der Knopf Create](../assets/diagramme/konfig-foto-regel3.png){ .diagramm }

### Teil B: Eine Änderung über einen Pull Request

Der Vertrieb hat einen Preis für 2027 angepasst. Ihr tragt ihn ein.

1. Öffnet `preisliste-2027.json` mit dem Stift und ändert einen Preis, zum
   Beispiel den der Voltrad Kompakt. Achtet darauf, dass die Datei gültiges
   JSON bleibt.
2. Klickt auf **Commit changes**. Das Fenster sieht jetzt anders aus als
   vorher (1). Gebt dem neuen Branch einen Namen, der sagt, was ihr ändert
   (2). Dann klickt ihr auf **Propose changes** (3).

    ![Das Fenster Propose changes mit Hinweis auf den geschützten Branch und neuem Branch-Namen](../assets/diagramme/konfig-foto-vorschlag.png){ .diagramm }

3. Auf der nächsten Seite schreibt ihr in die Beschreibung einen Satz, warum
   sich der Preis ändert. Dann klickt ihr auf **Create pull request**.
4. Seht zu, was im Pull Request passiert. Erst wenn es erlaubt ist, klickt
   ihr auf **Merge pull request** und **Confirm merge**.
5. Öffnet danach den Reiter **Actions**. Was startet nach dem Merge?

**Fragen zu Station 5:**

1. Was hat sich im Fenster **Commit changes** geändert, nachdem die Regel
   aktiv war?
2. Welche Jobs liefen im Pull Request und welcher nicht? Sucht in
   `pipeline.yml` die Zeile, die das bewirkt.
3. Wann war der Knopf **Merge pull request** grau, wann grün?
4. Was ist nach dem Merge mit dem Image `3.2` in der Registry passiert?

??? tip "Hinweis 1 zu Station 5: Prüfen und Bauen und testen erscheinen nicht"
    Tippt die ersten Buchstaben wie `Pr` oder `Bau` und wartet kurz. Die
    Vorschläge stammen aus den Läufen der letzten Woche. Hat ein Job noch nie
    gelaufen, fehlt er in der Liste.

??? tip "Hinweis 2 zu Station 5: GitHub bietet keinen neuen Branch an"
    Dann wirkt die Regel nicht. Prüft, ob das Repository **Public** ist und
    ob das Muster genau `main` heißt.

??? tip "Hinweis 3 zu Station 5: Merge pull request bleibt grau"
    Scrollt im Pull Request nach unten zu den Checks. Solange dort ein gelber
    Punkt steht, laufen sie noch. Wartet eine halbe Minute und ladet die
    Seite neu.

??? tip "Hinweis 4 zu Station 5"
    Sucht im Job `ausliefern` die Zeile, die mit `if:` beginnt. Was steht
    dahinter?

??? success "Lösung zu Station 5: Schritt für Schritt"
    **Teil A:** Unter **Settings** → **Branches** →
    **Add classic branch protection rule** stellt ihr ein:

    | Einstellung | Wert |
    |---|---|
    | **Branch name pattern** | `main` |
    | **Require a pull request before merging** | an |
    | **Require approvals** | aus |
    | **Require status checks to pass before merging** | an, mit **Prüfen** und **Bauen und testen** |
    | **Do not allow bypassing the above settings** | an |

    Dann **Create**. Fragt GitHub nach der Anmeldung, bestätigt ihr sie.

    **Teil B:**

    1. Öffnet `preisliste-2027.json` mit dem Stift. Ändert eine Zahl, etwa
       beim Kompakt `2049` in `2099`. Kommas und Klammern bleiben, wie sie
       sind.
    2. **Commit changes**. GitHub meldet, dass `main` geschützt ist. Tragt
       einen Namen für den neuen Branch ein, etwa `preis-kompakt`. Dann klickt
       ihr auf **Propose changes**.
    3. Schreibt einen Satz in die Beschreibung und klickt auf
       **Create pull request**.
    4. Wartet, bis beide Checks grün sind. Dann **Merge pull request** und
       **Confirm merge**.

        ![Der Pull Request mit zwei grünen Pflicht-Checks, übersprungenem Ausliefern und dem Knopf Merge pull request](../assets/diagramme/konfig-foto-prgruen.png){ .diagramm }

    5. Unter **Actions** läuft jetzt ein neuer Lauf auf `main` mit allen drei
       Jobs. Er liefert das Image aus.

    **Die Antworten auf die Fragen:**

    1. **Commit directly to the main branch** gibt es nicht mehr. GitHub
       meldet, dass `main` geschützt ist. Es bietet nur noch einen neuen
       Branch an.
    2. **Prüfen** und **Bauen und testen** liefen, **Ausliefern** wurde
       übersprungen (1). Das bewirkt im Job `ausliefern` die Zeile
       `if: github.event_name != 'pull_request'`. Ein Vorschlag wird nur
       geprüft, nicht ausgeliefert.
    3. Grau, solange die Checks liefen. Grün erst, als beide Pflicht-Checks
       grün waren (2, 3).
    4. Der Lauf nach dem Merge hat wieder ein Image mit dem Tag `3.2` gebaut,
       weil `VERSION` gleich blieb. Das Tag hängt jetzt an einem neuen Image
       mit dem neuen Preis. Wer `3.2` holt, bekommt etwas anderes als vorher.
       Besser wäre gewesen, `VERSION` auf `3.2.1` zu erhöhen.

---

## Bonus 1: Ein kaputter Vorschlag (5 Minuten)

Was passiert, wenn ein Vorschlag einen Fehler enthält?

1. Ändert `preisliste-2027.json` wie in Station 5 über einen neuen Branch.
   Löscht diesmal mit Absicht ein Komma zwischen zwei Modellen.
2. Erstellt den Pull Request und seht zu.
3. Führt ihn **nicht** zusammen. Schließt ihn danach mit **Close pull request**.

**Fragen zu Bonus 1:** Welcher Check wird rot? Was zeigt GitHub am Knopf
**Merge pull request**? Was hat die Registry davon mitbekommen?

??? success "Lösung zu Bonus 1"
    **Prüfen** wird rot, im Schritt **Preislisten prüfen**. Python meldet,
    dass ein Komma fehlt, mit Zeile und Spalte, zum Beispiel
    `Expecting ',' delimiter`. **Bauen und testen** und **Ausliefern** starten
    gar nicht erst. Am Knopf **Merge pull request** meldet GitHub, dass die
    Pflicht-Checks nicht bestanden sind. Zusammenführen ist gesperrt. Die
    Registry hat nichts mitbekommen: Der Fehler ist nie bis zu einem Image
    gekommen.

## Bonus 2: Das Image auf dem eigenen Rechner starten (10 Minuten)

Nur wenn ihr Docker Desktop installiert habt. Euer Image ist öffentlich, ihr
braucht also keine Anmeldung.

1. Startet Docker Desktop. Öffnet ein Terminal, PowerShell oder die
   Eingabeaufforderung.
2. Startet euer Image. Setzt euren GitHub-Namen in Kleinbuchstaben ein und
   ein Passwort eurer Wahl:

    ```bash
    docker run -d --name konfigurator -p 8080:8080 -e ADMIN_PASSWORT=geheim ghcr.io/euer-name/voltrad-konfigurator:3.2
    ```

3. Öffnet [http://localhost:8080](http://localhost:8080) und danach
   [http://localhost:8080/verwaltung](http://localhost:8080/verwaltung). Der
   Benutzer heißt `admin`.
4. Räumt auf:

    ```bash
    docker rm -f konfigurator
    ```

**Fragen zu Bonus 2:** Welche Preise zeigt die Seite? Was passiert, wenn ihr
den Container ohne `-e ADMIN_PASSWORT=…` startet? Schaut mit
`docker logs konfigurator` nach.

??? success "Lösung zu Bonus 2"
    Die Seite zeigt die Preise für 2027, denn `3.2` ist die Version mit der
    neuen Preisliste. Habt ihr in Station 5 einen Preis geändert, seht ihr
    schon den neuen Wert.

    Ohne `-e ADMIN_PASSWORT=…` beendet sich der Container sofort wieder.
    `docker logs konfigurator` zeigt dieselbe Meldung wie in Station 1:
    `FEHLER: Die Umgebungsvariable ADMIN_PASSWORT ist leer.` Räumt danach
    wieder mit `docker rm -f konfigurator` auf.

    Das Image ist überall gleich. Das Passwort bringt erst die Umgebung mit,
    auf eurem Rechner ihr selbst, in der Pipeline das Secret.

## Bonus 3: Das Passwort im Protokoll (10 Minuten)

Was passiert, wenn jemand das Passwort mit Absicht ins Protokoll schreibt?

1. Öffnet `.github/workflows/pipeline.yml` mit dem Stift.
2. Fügt im Job `bauen` ganz am Ende, nach dem Schritt **Container testen**,
   diesen Schritt ein. Die Zeile mit `- name` beginnt genau unter dem `-` der
   anderen Schritte.

    ```yaml
          - name: Passwort ausgeben
            env:
              ADMIN_PASSWORT: ${{ secrets.ADMIN_PASSWORT }}
            run: echo "Das Passwort lautet $ADMIN_PASSWORT"
    ```

3. Speichert über einen neuen Branch und erstellt einen Pull Request.
4. Sucht die Ausgabe im Protokoll. Führt den Pull Request danach **nicht**
   zusammen, sondern schließt ihn.

**Fragen zu Bonus 3:** Was steht im Protokoll? Warum ist es trotzdem gut, dass
der Pull Request vor dem Merge von einer zweiten Person gelesen würde?

??? success "Lösung zu Bonus 3"
    Im Protokoll steht `Das Passwort lautet ***`. GitHub erkennt den Wert und
    maskiert ihn. Die Maskierung ist aber nur ein Sicherheitsnetz. Wer die
    Pipeline ändern darf, kann das Secret auf Umwegen herausholen, etwa
    rückwärts geschrieben oder an einen fremden Server geschickt. Deshalb
    sollte eine zweite Person jede Änderung an `pipeline.yml` lesen, bevor sie
    auf `main` landet. Genau dafür gibt es im Team **Require approvals**.

---

## Wenn es klemmt

| Was ihr seht | Woran es liegt | Was hilft |
|---|---|---|
| Kein Knopf **Use this template** | Ihr seid nicht angemeldet | Oben rechts bei GitHub anmelden, dann die Vorlage neu laden |
| Der erste Lauf **Initial commit** ist rot | Das Secret fehlt noch | So gewollt. Weiter mit Station 2 |
| Nach dem Secret ist **Bauen und testen** immer noch rot | Der Name des Secrets stimmt nicht | Station 2, Hinweis 2 |
| **Ausliefern** ist beim ersten Mal rot mit `denied` | Die Registry legt das Paket beim ersten Mal an und war zu langsam | Im Lauf oben rechts **Re-run jobs** → **Re-run failed jobs** |
| Unter **Packages** steht nichts | **Ausliefern** war noch nie grün | Station 2 abschließen, dann die Seite neu laden |
| Nach dem Speichern startet kein Lauf | Die Änderung liegt auf einem neuen Branch | Vor Station 5 beim Speichern **Commit directly to the main branch** wählen |
| **Invalid workflow file** | Die Einrückung in `pipeline.yml` stimmt nicht | Die gemeldete Zeile suchen und die Leerzeichen an die Zeilen darüber angleichen |
| GitHub fragt beim Anlegen der Regel nach einer Bestätigung | Einstellungen mit großer Wirkung sind extra geschützt | Bestätigen wie beim Login, mit App, Code oder Passwort |
| **Merge pull request** bleibt grau | Ein Pflicht-Check läuft noch oder ist rot | Warten oder den Fehler im Branch beheben |
| **Ausliefern** steht im Pull Request auf **skipped** | So gewollt | Ausgeliefert wird erst nach dem Merge |

---

## Was ihr zur Auswertung mitbringt

1. Warum war der erste Lauf rot? Lag der Fehler im Code oder in der Umgebung?
2. Wo stand das Passwort im Protokoll und wie sah es dort aus?
3. Welche Tags trägt euer Image nach Station 4? Wohin zeigt `latest`?
4. Was fehlte bei Version 3.2 im Image? Was hat die Kundschaft davon
   bemerkt?
5. Welche Jobs liefen im Pull Request, welcher nicht und warum?
6. Denkfrage: Euer Merge in Station 5 hat einen Preis geändert, `VERSION`
   blieb aber `3.2`. Was ist mit dem Image `3.2` in der Registry passiert und
   ist das gut so?

Euer Repository `voltrad-konfigurator` bleibt bestehen. Wer möchte, kann es
nach dem Kurs unter **Settings** ganz unten löschen.

---

## Weiterlesen

- [Begriffe: CI, CD, CD](begriffe.md): Continuous Integration, Delivery und
  Deployment im Vergleich
- [Grundlagen von GitHub Actions](github-actions-grundlagen.md): die
  Workflow-Datei im Einzelnen
- [Stolpersteine](stolpersteine.md): typische Fehler in Pipelines
