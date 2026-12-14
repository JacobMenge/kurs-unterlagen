---
title: "Praxis: Eine Pipeline für die Aktionsseite"
description: "CI/CD ganz im Browser: ein eigenes Repository aus einer Vorlage anlegen, GitHub Pages einschalten und eine Pipeline mit GitHub Actions jede Änderung an der Aktionsseite von Voltrad prüfen und veröffentlichen lassen, auch mit Absicht rot. Zum Schluss kommt eine Freigabe dazu."
---

# Praxis: Eine Pipeline für die Aktionsseite

Voltrad startet im März eine Frühjahrsaktion. Die Preise auf der Aktionsseite
pflegt Frau Sommer aus dem Vertrieb. Bisher lädt sie die Seite von Hand auf
den Webserver hoch. Niemand prüft, was darauf steht. So stand im letzten
Jahr ein Lastenrad für 0,00 € im Netz.

Heute baut ihr den Weg, den jede Änderung ab jetzt nimmt: Die Änderung landet
im Repository, eine **Pipeline** prüft sie automatisch und veröffentlicht sie
nur, wenn alles in Ordnung ist. Die Pipeline ist schon fertig. Ihr setzt sie
ein, seht ihr zu und baut mit Absicht Fehler ein, um zu sehen, was sie
abfängt.

!!! abstract "Ziel"
    Am Ende könnt ihr:

    - ein Repository aus einer Vorlage anlegen und GitHub Pages einschalten
    - eine Pipeline starten und ihr Protokoll lesen
    - zeigen, dass eine rote Prüfung die Veröffentlichung verhindert
    - bei vielen Fehlermeldungen den echten Fehler finden
    - eine Freigabe einbauen und erklären, was sich dadurch ändert

!!! note "Alles läuft im Browser"
    Ihr braucht nur euren Browser und ein GitHub-Konto. Wer noch keins hat,
    legt es unter [github.com/signup](https://github.com/signup) an. Kein
    Terminal, keine Installation, kein Editor. Die Schritte sind deshalb für
    Windows, macOS und Linux gleich.

!!! warning "Euer Repository ist öffentlich"
    GitHub Pages ist nur für öffentliche Repositories kostenlos. Alles, was
    ihr heute eintragt, kann also jede Person im Internet lesen. Schreibt nur
    Preise und Beispieltexte hinein, nichts Privates.

## Was ihr heute macht

| Station | Was passiert | Zeit |
|---|---|---|
| 1 | Ein eigenes Repository aus der Vorlage anlegen, GitHub Pages einschalten | 12 Min. |
| 2 | Die Pipeline von Hand starten und zusehen | 8 Min. |
| 3 | Einen Preis ändern | 10 Min. |
| 4 | Einen Preis vergessen: 0,00 € | 12 Min. |
| 5 | Ein Tippfehler im HTML | 10 Min. |
| 6 | Eine Freigabe einbauen | 12 Min. |
| Bonus | Die dritte Regel, ein eigener Schritt, eine Pipeline für Terraform | je 5 bis 10 Min. |

Pflicht sind die Stationen 1 bis 6. Zu jeder Station gibt es Fragen. Notiert
eure Antworten, wir besprechen sie in der Auswertung.

??? info "Die neuen Begriffe in Kürze"
    | Begriff | Was er bedeutet |
    |---|---|
    | **CI/CD** | Die Arbeitsweise: Jede Änderung wird automatisch geprüft und auf demselben Weg ausgeliefert. Umgesetzt wird sie mit einer Pipeline. Im Alltag sagen viele auch zur Pipeline selbst „die CI/CD“. |
    | **Pipeline** | Eine feste Folge von Stufen, die bei jeder Änderung von selbst abläuft. Bei GitHub heißt die Datei dazu Workflow. |
    | **Job** | Eine Stufe der Pipeline. Bei euch gibt es zwei: Prüfen und Veröffentlichen. |
    | **Schritt** (Step) | Ein einzelner Befehl oder eine Prüfung innerhalb eines Jobs. |
    | **Runner** | Der Rechner, auf dem ein Job läuft. Bei euch ein frischer Linux-Rechner von GitHub, der nach dem Lauf gelöscht wird. |
    | **Commit** | Eine gespeicherte Änderung im Repository, mit einer kurzen Nachricht, was geändert wurde. |
    | **Push** | Das Ereignis, wenn ein Commit im Repository bei GitHub ankommt. Speichert ihr im Browser, ist das gleichzeitig ein Push. |
    | **GitHub Pages** | Ein Webserver von GitHub, der eure Seite unter `eurem-namen.github.io/voltrad-aktion` zeigt. |
    | **Umgebung** (Environment) | Das Ziel einer Veröffentlichung, hier `github-pages`. Für eine Umgebung lassen sich Regeln festlegen, zum Beispiel eine Freigabe. |

### Der Spickzettel zur Workflow-Datei

Die Pipeline steht in der Datei `.github/workflows/pipeline.yml`. Ihr müsst
sie heute nicht schreiben, nur lesen können. Diese Wörter kommen darin vor:

| Schlüssel | Bedeutung | In eurer Datei |
|---|---|---|
| `name` | Der Name, so erscheint er im Reiter **Actions** | `Aktionsseite prüfen und veröffentlichen` |
| `on` | Wann die Pipeline startet, der Auslöser (englisch Trigger) | `push` auf `main` und `workflow_dispatch`, also von Hand |
| `jobs` | Die Stufen der Pipeline | `pruefen` und `veroeffentlichen` |
| `runs-on` | Auf welchem Runner ein Job läuft | `ubuntu-latest`, ein Linux-Rechner bei GitHub |
| `steps` | Die Schritte eines Jobs, von oben nach unten | zum Beispiel `Code holen`, `HTML-Aufbau prüfen` |
| `uses` | Ein fertiger Baustein, eine sogenannte Action | `actions/checkout` holt den Code auf den Runner |
| `run` | Befehle für die Kommandozeile des Runners. Endet einer mit `exit 1`, wird der Schritt rot | `grep` sucht nach `0,00 €` |
| `needs` | Die Reihenfolge der Jobs | `veroeffentlichen` wartet auf `pruefen` |

Wie bei Docker Compose und Kubernetes gilt: Die **Einrückung** bestimmt, was
wozu gehört.

---

## Station 1: Ein eigenes Repository anlegen (12 Minuten)

**Was ihr hier tut:** Ihr kopiert die Vorlage von Voltrad in ein eigenes
Repository und schaltet GitHub Pages ein.

1. Meldet euch bei GitHub an und öffnet die Vorlage:
   [github.com/JacobMenge/voltrad-aktion-vorlage](https://github.com/JacobMenge/voltrad-aktion-vorlage)

2. Klickt oben rechts auf **Use this template** (1) und dann auf
   **Create a new repository** (2).

    ![Die Vorlage mit dem geöffneten Menü Use this template](../assets/diagramme/cicd-foto-vorlagemenue.png){ .diagramm }

3. Füllt das Formular aus:

    - Bei **Owner** (2) wählt ihr euer eigenes Konto, keine Organisation.
    - Als **Repository name** (3) tragt ihr `voltrad-aktion` ein.
    - Die Sichtbarkeit (4) muss **Public** sein.
    - Mit **Create repository** (5) legt ihr es an.

    ![Das Formular Create a new repository mit Vorlage, Owner, Name und Sichtbarkeit](../assets/diagramme/cicd-foto-anlegen.png){ .diagramm }

4. Euer Repository enthält zwei wichtige Dateien: die Aktionsseite
   `index.html` und die Pipeline `.github/workflows/pipeline.yml`. Öffnet
   `pipeline.yml` und lest sie mit dem Spickzettel oben einmal durch.

5. Öffnet den Reiter **Actions**. Dort ist schon ein Lauf mit dem Namen
   **Initial commit** zu sehen. Er ist **rot**. Das ist so gewollt, ihr habt
   nichts falsch gemacht. Klickt ihn an und seht ihn euch genau an.

6. Jetzt schaltet ihr GitHub Pages ein: Reiter **Settings** (1), links unten
   **Pages** (2), bei **Source** wählt ihr **GitHub Actions** (3).
   Die Kacheln darunter (4) klickt ihr **nicht** an. Sie würden eine zweite
   Pipeline anlegen, eure habt ihr schon.

    ![Settings, Pages, Source GitHub Actions](../assets/diagramme/cicd-foto-pages.png){ .diagramm }

7. Mehr müsst ihr hier nicht tun. Die Pipeline startet ihr in Station 2
   neu.

**Fragen zu Station 1:**

1. Welcher Job war beim ersten Lauf rot, welcher grün?
2. Was steht in der Fehlermeldung?
3. Warum sollte das Einschalten von GitHub Pages das Problem beheben?

??? tip "Hinweis 1 zu Station 1"
    In der Übersicht eines Laufs seht ihr in der Mitte die beiden Jobs als
    Kästen mit einer Linie dazwischen. Ganz unten, unter **Annotations**,
    stehen die Fehlermeldungen.

??? tip "Hinweis 2 zu Station 1"
    Die Zahl in der Fehlermeldung kennt ihr aus dem Browser: Diesen Statuscode
    schickt ein Webserver, wenn es etwas nicht gibt. Was gibt es in eurem
    neuen Repository noch nicht?

---

## Station 2: Die Pipeline von Hand starten (8 Minuten)

**Was ihr hier tut:** Ihr startet die Pipeline neu, ohne etwas zu ändern.
Dabei seht ihr ihr bei der Arbeit zu.

1. Öffnet den Reiter **Actions** (1) und wählt links die Pipeline
   **Aktionsseite prüfen und veröffentlichen** (2).

2. Klappt rechts **Run workflow** auf (3). Der Zweig `main` (4) ist schon
   gewählt. Startet mit dem grünen **Run workflow** (5).

    ![Der Reiter Actions mit dem aufgeklappten Menü Run workflow](../assets/diagramme/cicd-foto-starten.png){ .diagramm }

3. Nach ein paar Sekunden erscheint der Lauf in der Liste. Klickt ihn an.
   Während er läuft, dreht sich bei einem Job ein gelber Kreis.

    ![Ein laufender Lauf: Prüfen läuft, Veröffentlichen wartet](../assets/diagramme/cicd-foto-laeuft.png){ .diagramm }

4. Ist der Lauf fertig, steht unter dem Job **Veröffentlichen** eine Adresse.
   Öffnet sie. Das ist eure Aktionsseite im Internet.

    ![Die Aktionsseite von Voltrad mit vier Modellen und Preisen](../assets/diagramme/cicd-foto-seite.png){ .diagramm }

5. Klickt links auf den Job **Prüfen** und klappt die Schritte auf.

**Fragen zu Station 2:**

1. In welcher Reihenfolge laufen die beiden Jobs und warum?
2. Wie lange dauert der ganze Lauf?
3. Was schreibt der Schritt **Kein Preis mit 0,00 €** ins Protokoll?

??? tip "Hinweis 1 zu Station 2"
    Die Dauer steht in der Übersicht des Laufs oben bei **Total duration**.

??? tip "Hinweis 2 zu Station 2"
    Für die Reihenfolge sucht ihr in `pipeline.yml` beim Job
    `veroeffentlichen` nach einem Schlüssel aus dem Spickzettel.

??? tip "Hinweis 3 zu Station 2: Die Adresse zeigt „404“"
    Beim allerersten Veröffentlichen braucht GitHub Pages manchmal eine
    Minute länger. Wartet kurz und ladet neu. Hilft das nicht, prüft, ob in
    Station 1 bei **Source** wirklich **GitHub Actions** steht.

---

## Station 3: Einen Preis ändern (10 Minuten)

**Was ihr hier tut:** Die Voltrad City kostet in der Aktion **2.299 €** statt
2.499 €. Ihr ändert den Preis direkt bei GitHub und lasst die Pipeline den
Rest machen.

1. Öffnet im Reiter **Code** die Datei `index.html`. Oben rechts über dem
   Inhalt klickt ihr auf den **Stift** (1).

    ![Die Datei index.html mit dem Stift zum Bearbeiten](../assets/diagramme/cicd-foto-datei.png){ .diagramm }

2. In **Zeile 28** steht der Preis der Voltrad City. Ändert nur die Zahl
   zwischen den spitzen Klammern auf `2.299 €` (1). Alles andere bleibt, wie
   es ist.

    ![Zeile 28 im Editor mit dem geänderten Preis](../assets/diagramme/cicd-foto-editorzeile.png){ .diagramm }

3. Klickt oben rechts auf **Commit changes…** (1).

    ![Der Editor mit dem Knopf Commit changes oben rechts](../assets/diagramme/cicd-foto-editor.png){ .diagramm }

4. Im Fenster schreibt ihr eine kurze Nachricht, was ihr geändert habt (1),
   zum Beispiel `Preis City auf 2.299 € gesenkt`. Schlägt GitHub schon einen
   Text vor, dürft ihr ihn überschreiben. **Commit directly to the main
   branch** (2) bleibt gewählt. Mit **Commit changes** (3) speichert ihr. Das ist Commit und Push in einem, die Pipeline startet.

    ![Das Fenster Commit changes mit Nachricht, Zweig main und Speichern](../assets/diagramme/cicd-foto-speichern.png){ .diagramm }

5. Wechselt sofort in den Reiter **Actions** und stoppt die Zeit, bis der
   neue Preis auf eurer Seite steht.

**Fragen zu Station 3:**

1. Wie lange dauert es vom Speichern, bis der neue Preis online ist?
2. Warum zeigt die Seite manchmal trotz grünem Lauf noch den alten Preis?

??? tip "Hinweis 1 zu Station 3: Es startet kein neuer Lauf"
    Prüft, ob ihr im Fenster **Commit directly to the main branch** gewählt
    hattet. Die Pipeline startet nur bei Änderungen auf `main`, so steht es
    in `pipeline.yml` bei `on`.

??? tip "Hinweis 2 zu Station 3: Der alte Preis bleibt"
    Euer Browser hebt Seiten eine Weile auf, damit er sie nicht jedes Mal neu
    laden muss. Ladet die Seite neu, ohne diesen Zwischenspeicher zu nutzen:
    **Strg+F5** unter Windows und Linux, **Cmd+Shift+R** auf dem Mac.

---

## Station 4: Einen Preis vergessen (12 Minuten)

**Was ihr hier tut:** Ihr wiederholt den Fehler von Frau Sommer. Diesmal
läuft eine Pipeline mit.

1. Schreibt **bevor** ihr etwas ändert in den Chat eures Gruppenraums, was
   ihr erwartet: Was wird die Pipeline tun, was sieht die Kundschaft?

2. Öffnet `index.html` wieder mit dem Stift. In **Zeile 40** steht der Preis
   der Voltrad Cargo. Ersetzt `4.190 €` durch `0,00 €`, genau so geschrieben:
   mit Komma und einem Leerzeichen vor dem €.

3. Speichert mit einer Nachricht wie `Cargo eingetragen, Preis folgt`.

4. Seht im Reiter **Actions** zu und öffnet danach eure Aktionsseite.

5. Repariert den Fehler: Tragt in Zeile 40 wieder `4.190 €` ein und speichert.
   Wartet, bis die Pipeline grün ist.

**Fragen zu Station 4:**

1. Welcher Schritt wird rot und was steht in seinem Protokoll?
2. Was passiert mit dem Job **Veröffentlichen**?
3. Welchen Preis für die Cargo sieht die Kundschaft auf der Seite?
4. Hat sich eure Erwartung aus Schritt 1 bestätigt?

??? tip "Hinweis 1 zu Station 4: Die Pipeline bleibt grün"
    Die Prüfung sucht nach genau dieser Schreibweise: `0,00 €` mit Komma, ein
    Leerzeichen, dann das €-Zeichen. Mit Punkt oder ohne Leerzeichen findet
    sie nichts. Seht in `pipeline.yml` nach, wonach `grep` sucht.

??? tip "Hinweis 2 zu Station 4"
    Klickt im Lauf links auf den roten Job und dann auf den roten Schritt.
    Die Zeilen mit den Nummern sind die Ausgabe der Befehle aus
    `pipeline.yml`.

---

## Station 5: Ein Tippfehler im HTML (10 Minuten)

**Was ihr hier tut:** Ein Fehler, den man auf den ersten Blick nicht sieht.
Ihr findet heraus, wie die Pipeline ihn meldet.

1. Öffnet `index.html` mit dem Stift. In **Zeile 38** steht
   `<h2>Voltrad Cargo</h2>`. Löscht nur das schließende `</h2>` am Ende, so
   dass `<h2>Voltrad Cargo` übrig bleibt.

2. Speichert mit einer Nachricht wie `Überschrift Cargo angepasst`.

3. Öffnet den Lauf, den roten Job und darin den roten Schritt.

4. Repariert den Fehler: Setzt `</h2>` wieder ans Ende von Zeile 38 und
   speichert. Wartet, bis die Pipeline grün ist.

**Fragen zu Station 5:**

1. Wie viele Fehler meldet der Schritt **HTML-Aufbau prüfen**?
2. Welcher davon ist der echte Fehler und woran erkennt ihr ihn?
3. Warum meldet die Prüfung so viele Fehler, obwohl ihr nur eine Stelle
   geändert habt?

??? tip "Hinweis 1 zu Station 5"
    Die Zusammenfassung steht in den letzten Zeilen des Schritts. Jede
    Fehlerzeile beginnt mit zwei Zahlen, zum Beispiel `12:3`. Das ist Zeile
    und Spalte in `index.html`.

??? tip "Hinweis 2 zu Station 5"
    Welche Zeile habt ihr geändert? Sucht genau diese Nummer in der Liste.
    Überlegt dann, was ein Browser mit allem macht, was nach einer nicht
    geschlossenen Überschrift kommt.

---

## Station 6: Eine Freigabe einbauen (12 Minuten)

**Was ihr hier tut:** Bisher geht alles, was die Prüfung besteht, sofort
online. Ihr legt fest, dass vorher ein Mensch zustimmen muss.

1. Öffnet **Settings** und links **Environments** (1). Klickt auf die
   Umgebung **github-pages** (2). Sie ist bei eurem ersten erfolgreichen Lauf
   entstanden.

    ![Settings, Environments mit der Umgebung github-pages](../assets/diagramme/cicd-foto-umgebungen.png){ .diagramm }

2. Kreuzt **Required reviewers** an (1) und tragt euch selbst ein (2).
   **Prevent self-review** lasst ihr frei, sonst dürftet ihr eure eigenen
   Änderungen nicht freigeben. Speichert mit **Save protection rules** (3).

    ![Required reviewers mit dem eigenen Namen und Save protection rules](../assets/diagramme/cicd-foto-pruefer.png){ .diagramm }

3. Ändert jetzt wieder einen Preis, zum Beispiel die Voltrad Trail in
   **Zeile 34** von `3.299 €` auf `3.199 €`. Speichert und öffnet den Lauf.

4. Gebt die Veröffentlichung frei. Im Fenster dafür kreuzt ihr die Umgebung
   **github-pages** an (1), schreibt einen kurzen Kommentar (2) und klickt auf
   **Approve and deploy** (3).

    ![Das Fenster Review pending deployments mit Umgebung, Kommentar und Approve and deploy](../assets/diagramme/cicd-foto-freigabe.png){ .diagramm }

**Fragen zu Station 6:**

1. Was zeigt der Lauf, nachdem **Prüfen** fertig ist?
2. Wer darf freigeben und wo steht später, wer freigegeben hat?
3. Ist eure Pipeline jetzt Continuous Delivery oder Continuous Deployment?
   Und vorher?

??? tip "Hinweis 1 zu Station 6: Wo ist der Knopf zum Freigeben?"
    In der Übersicht des Laufs erscheint ein gelber Streifen mit dem Knopf
    **Review deployments**.

    ![Ein Lauf, der auf die Freigabe wartet, mit dem Knopf Review deployments](../assets/diagramme/cicd-foto-warten.png){ .diagramm }

??? tip "Hinweis 2 zu Station 6: Die Umgebung github-pages fehlt"
    Sie entsteht, sobald der Job Veröffentlichen zum ersten Mal gelaufen ist.
    Ladet die Seite neu. Fehlt sie dann noch, holt Station 2 nach.

---

## Bonus 1: Die dritte Regel (5 Minuten)

In `pipeline.yml` steht noch ein Schritt, den ihr bisher nicht ausgelöst habt.

1. Sucht ihn im Job `pruefen`. Was prüft er?
2. Löst ihn aus: Ersetzt in `index.html` in **Zeile 45** den Text zwischen
   `<p>` und `</p>` durch `Lorem ipsum dolor sit amet`.
3. Beobachtet den Lauf und repariert den Fehler danach wieder.

Habt ihr in Station 6 die Freigabe eingebaut, wartet jeder grüne Lauf auf
euch. Gebt ihn frei wie dort.

??? tip "Hinweis zu Bonus 1"
    Lorem ipsum ist ein bekannter Blindtext. Er steht als Platzhalter dort, wo
    der echte Text noch fehlt. Was bedeutet `-i` bei `grep`?

## Bonus 2: Ein eigener Schritt (10 Minuten)

Jetzt ändert ihr die Pipeline selbst.

1. Öffnet `.github/workflows/pipeline.yml` mit dem Stift.
2. Fügt im Job `pruefen` direkt nach dem Schritt `Code holen` diesen Schritt
   ein. Die Zeile mit `- name` beginnt genau unter dem `-` von
   `- name: Code holen`.

    ```yaml
          - name: Begrüßung
            run: echo "Prüfung für Voltrad startet"
    ```

3. Speichert und sucht die Ausgabe im Protokoll des Laufs.
4. Probiert danach aus, was passiert, wenn ihr `run` um zwei Leerzeichen
   nach links rückt. Repariert es anschließend.

**Fragen zu Bonus 2:**

1. Wo im Protokoll erscheint euer Satz?
2. Was meldet GitHub bei falscher Einrückung und startet überhaupt ein Runner?

## Bonus 3: Eine Pipeline für Terraform (Denkaufgabe, 10 Minuten)

Im Terraform-Abend habt ihr den Bucket für Voltrad mit `terraform plan` und
`terraform apply` gebaut. Stellt euch vor, diese Dateien liegen in einem
Repository und sollen über eine Pipeline ausgerollt werden.

1. Welche Befehle gehören in den Job **Prüfen**, welcher in den Job
   **Veröffentlichen**?
2. Würdet ihr hier eine Freigabe einbauen? Begründet.
3. Terraform braucht Zugangsdaten für AWS. Warum gehören sie nicht in die
   Datei `pipeline.yml`?

---

## Wenn es klemmt

| Was ihr seht | Woran es liegt | Was hilft |
|---|---|---|
| GitHub verlangt, die E-Mail-Adresse zu bestätigen | Das Konto ist neu | Die Mail von GitHub öffnen und den Link darin klicken |
| Kein Knopf **Use this template** | Ihr seid nicht angemeldet | Oben rechts bei GitHub anmelden, dann die Vorlage neu laden |
| Der erste Lauf **Initial commit** ist rot | GitHub Pages ist noch aus | So gewollt. Station 1, Schritt 6, dann Station 2 |
| Bei **Pages** gibt es keine Auswahl **GitHub Actions** | Das Repository ist privat | Unter **Settings** → **General** ganz unten die Sichtbarkeit auf **Public** stellen |
| Nach dem Speichern startet kein Lauf | Die Änderung liegt auf einem neuen Zweig | Beim Speichern **Commit directly to the main branch** wählen |
| Die Seite zeigt den alten Preis | Der Browser hat die alte Seite zwischengespeichert | **Strg+F5**, auf dem Mac **Cmd+Shift+R** |
| Die Adresse der Seite zeigt „404“ | Pages ist noch nicht bereit oder noch nie grün veröffentlicht | Eine Minute warten. Sonst Station 1, Schritt 6 und Station 2 prüfen |
| Ein Lauf steht gelb auf **Waiting** | Die Freigabe aus Station 6 ist aktiv | Im Lauf auf **Review deployments** klicken und freigeben |
| **Invalid workflow file** | Die Einrückung in `pipeline.yml` stimmt nicht | Die Datei öffnen, die gemeldete Zeile suchen und die Leerzeichen angleichen |

---

## Was ihr zur Auswertung mitbringt

1. Warum war der erste Lauf rot, obwohl ihr nichts geändert hattet?
2. Wie lange dauert es vom Speichern bis zum neuen Preis auf der Seite?
3. Was hat die Kundschaft gesehen, während die Pipeline rot war?
4. Wie viele Fehler meldete die Prüfung beim Tippfehler und welcher war der
   echte?
5. Was hat sich durch die Freigabe geändert? Delivery oder Deployment?
6. Denkfrage: Heute prüft die Pipeline eine einzelne Datei. Was müsste sie
   tun, um den Konfigurator als Container auszuliefern?

Euer Repository `voltrad-aktion` bleibt bestehen. Ihr braucht es am nächsten
Abend wieder.

---

## Weiterlesen

- [Begriffe: CI, CD, CD](begriffe.md): Continuous Integration, Delivery und
  Deployment im Vergleich
- [Grundlagen von GitHub Actions](github-actions-grundlagen.md): die
  Workflow-Datei im Einzelnen
- [Stolpersteine](stolpersteine.md): typische Fehler in Pipelines
