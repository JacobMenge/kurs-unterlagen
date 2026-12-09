---
title: "Praxis: Kubernetes in der Cloud"
description: "Einen echten Kubernetes-Cluster bei AWS bauen: mit eksctl in CloudShell einen EKS-Cluster mit drei Knoten anlegen, den Konfigurator von Voltrad hineinbringen, ihn über einen Load Balancer öffentlich erreichbar machen, einen ganzen Knoten ausfallen lassen und alles wieder abbauen."
---

# Praxis: Kubernetes in der Cloud

Bisher lief euer Cluster auf einem einzigen Rechner: eurem Laptop. Für den
Online-Konfigurator von Voltrad reicht das nicht. Im Frühjahr braucht er
mehrere Rechner in verschiedenen Rechenzentren und eine Adresse, unter der ihn
Kundinnen und Kunden aus dem Internet erreichen.

Heute baut ihr genau so einen Cluster bei AWS. Die Steuerungsebene, also den
Teil, der den Cluster steuert, betreibt AWS für euch. Das ist der Dienst
**Amazon EKS** (Elastic Kubernetes Service). Die Rechner, auf denen eure Pods
laufen, sind ganz normale EC2-Instanzen. Und die Dateien aus Teil 1 laufen
dort ohne Änderung.

!!! abstract "Ziel"
    Am Ende könnt ihr:

    - mit `eksctl` einen Kubernetes-Cluster bei AWS anlegen und erklären, was
      dabei entsteht
    - zeigen, auf welchen Knoten und in welchen Rechenzentren eure Pods laufen
    - eine Anwendung über einen Service vom Typ `LoadBalancer` öffentlich
      erreichbar machen
    - zeigen, was passiert, wenn ein ganzer Knoten ausfällt
    - einen Cluster sauber wieder abbauen

!!! tip "Kein Wettbewerb, kein Zeitdruck"
    Heute gibt es keine Rangliste. Jede Person baut ihren eigenen Cluster in
    ihrer eigenen Sandbox. Im Gruppenraum helft ihr euch gegenseitig. Wer
    irgendwo hängt, fragt.

!!! warning "Nur in der Sandbox von Pluralsight"
    In der Sandbox zahlt ihr nichts, Pluralsight trägt die Kosten und löscht
    nach vier Stunden alles. In einem eigenen AWS-Konto würde derselbe Cluster
    Geld kosten, grob 0,30 US-Dollar je Stunde, auch wenn niemand ihn nutzt.
    Baut ihn deshalb nur in der Sandbox.

!!! note "Alles läuft im Browser"
    Heute braucht ihr weder Docker Desktop noch VS Code. Alle Befehle gebt
    ihr in **CloudShell** ein, einem Terminal im Browser, das AWS bereitstellt.
    CloudShell ist ein Linux-Terminal. Die Befehle sind also für alle gleich,
    egal ob ihr mit Windows, macOS oder Linux arbeitet.

## Was ihr heute macht

| Station | Was passiert | Zeit |
|---|---|---|
| 1 | Sandbox starten und CloudShell öffnen | 10 Min. |
| 2 | Den Cluster bauen lassen und dabei zusehen | 15 bis 20 Min. |
| 3 | Die Knoten ansehen | 5 Min. |
| 4 | Den Konfigurator in den Cluster bringen | 10 Min. |
| 5 | Den Konfigurator öffentlich erreichbar machen | 10 Min. |
| 6 | Ein ganzer Knoten fällt aus | 15 Min. |
| 7 | Aufräumen | 2 Min., danach rund 13 Min. warten |
| Bonus | Was würde der Cluster im Monat kosten? | 10 Min. |

Pflicht sind die Stationen 1 bis 7. Station 2 braucht vor allem Geduld: Der
Cluster entsteht in etwa 15 Minuten. Was ihr in dieser Zeit tut, steht in der
Station.

??? info "Die neuen Begriffe in Kürze"
    | Begriff | Was er bedeutet |
    |---|---|
    | **EKS** | Elastic Kubernetes Service. AWS betreibt die Steuerungsebene für euch. Ihr kümmert euch nur um Knoten und Anwendungen. |
    | **eksctl** | Ein Kommandozeilenprogramm, das einen EKS-Cluster mit einem einzigen Befehl anlegt und wieder löscht. Gesprochen „EKS control“. |
    | **CloudShell** | Ein Linux-Terminal im Browser, schon angemeldet bei eurem AWS-Konto. `kubectl` ist vorinstalliert. |
    | **CloudFormation** | Der Dienst von AWS, der Infrastruktur aus einer Beschreibung baut, ähnlich wie Terraform. eksctl schreibt diese Beschreibung für euch. |
    | **Knotengruppe** (Node Group) | Die EC2-Instanzen, auf denen eure Pods laufen. Dahinter steckt eine Auto Scaling-Gruppe, die eine fehlende Instanz von selbst ersetzt. |
    | **Verfügbarkeitszone** (Availability Zone) | Ein eigenständiges Rechenzentrum innerhalb einer Region, zum Beispiel `us-east-1b`. |
    | **Service vom Typ LoadBalancer** | Ein Service, für den Kubernetes bei AWS einen Load Balancer mit öffentlicher Adresse bestellt. |

---

## Station 1: Sandbox starten und CloudShell öffnen (10 Minuten)

**Was ihr hier tut:** Ihr startet eure AWS-Sandbox bei Pluralsight, öffnet
die AWS-Konsole und darin CloudShell.

1. Startet die AWS-Sandbox wie bei den früheren Cloud-Abenden: Pluralsight →
   **Hands-on** → **Cloud Sandboxes** → **AWS Sandbox** → **Start Sandbox**.
   Direkt dorthin führt
   [app.pluralsight.com/hands-on/playground/cloud-sandboxes](https://app.pluralsight.com/hands-on/playground/cloud-sandboxes).
   Die Sandbox läuft vier Stunden.

2. Öffnet die Konsole mit Rechtsklick auf **Open Sandbox** in einem privaten
   Fenster. Meldet euch mit dem Benutzernamen `cloud_user` und dem Passwort
   von der Pluralsight-Seite an.

3. Öffnet CloudShell über das Symbol oben rechts in der Kopfleiste und prüft
   daneben die Region:

    ![Die Kopfleiste der AWS-Konsole mit dem Symbol für CloudShell und der Region](../assets/diagramme/eks-foto-kopfleiste.png){ .diagramm }

    1. Das Symbol für **CloudShell**: ein kleines Fenster mit `>_`.
    2. Die Region: Dort muss **USA (Nord-Virginia)** stehen, das ist
       `us-east-1`. Steht dort etwas anderes, wählt diese Region.

    Beim ersten Start begrüßt euch ein Fenster „Willkommen bei AWS
    CloudShell“. Schließt es. Nach einigen Sekunden erscheint die
    Eingabezeile `~ $`.

4. Prüft, was CloudShell mitbringt:

    ```bash
    kubectl version --client
    ```

    ```bash
    aws sts get-caller-identity
    ```

    - Welche Version hat `kubectl`?
    - Unter welchem Benutzer arbeitet ihr?

    ??? info "Die Befehle im Einzelnen"
        - `kubectl version --client` zeigt die Version von kubectl, ohne einen
          Cluster zu fragen. Einen Cluster gibt es ja noch nicht.
        - `aws` ist die Kommandozeile für alle AWS-Dienste. In CloudShell ist
          sie schon mit eurem Konto angemeldet. `sts get-caller-identity`
          fragt AWS: Wer bin ich?

!!! info "Einfügen in CloudShell"
    Kopiert die Befehle mit dem Symbol rechts oben im Codekasten. In
    CloudShell fügt ihr mit ++ctrl+v++ ein, auf dem Mac mit ++cmd+v++. Fragt
    CloudShell beim Einfügen nach, bestätigt ihr mit **Einfügen** (englisch
    **Paste**).

---

## Station 2: Den Cluster bauen lassen (15 bis 20 Minuten)

**Was ihr hier tut:** Ihr ladet `eksctl` und lasst damit einen Cluster mit
drei Knoten bauen. Während er entsteht, seht ihr in der Konsole zu, was AWS
dafür alles anlegt.

1. Ladet `eksctl` in euren Ordner `bin`:

    ```bash
    mkdir -p ~/bin && curl -sL https://github.com/eksctl-io/eksctl/releases/latest/download/eksctl_Linux_amd64.tar.gz | tar xz -C ~/bin
    ```

    ```bash
    eksctl version
    ```

    Die Antwort ist eine Versionsnummer, zum Beispiel `0.233.0`.

    ??? info "Der Befehl im Einzelnen"
        - `mkdir -p ~/bin` legt in eurem Home-Ordner den Ordner `bin` an.
          CloudShell sucht dort nach Programmen.
        - `curl -sL …` lädt die aktuelle Version von eksctl von GitHub.
        - `| tar xz -C ~/bin` entpackt sie direkt in diesen Ordner.
        - Warum gerade dort? CloudShell behält nur euren Home-Ordner. Startet
          CloudShell neu, ist eksctl trotzdem noch da.

2. Startet den Bau. Der Befehl ist eine einzige Zeile:

    ```bash
    eksctl create cluster --name voltrad --region us-east-1 --node-type t3.medium --nodes 3
    ```

    ??? info "Der Befehl im Einzelnen"
        - `create cluster --name voltrad` legt einen EKS-Cluster mit dem
          Namen `voltrad` an.
        - `--region us-east-1` baut ihn in Nord-Virginia, der Region eurer
          Sandbox.
        - `--node-type t3.medium` wählt die Größe der Knoten: zwei
          Prozessorkerne, 4 GB Arbeitsspeicher.
        - `--nodes 3` legt drei Knoten an.
        - Alles andere wählt eksctl selbst: die Kubernetes-Version, die
          Verfügbarkeitszonen, das Netz.

3. **Nicht abbrechen und den Tab offen lassen.** Der Bau dauert etwa 15
   Minuten. Lest in den ersten Zeilen der Ausgabe nach:

    - In welchen Verfügbarkeitszonen baut eksctl?
    - Welche Kubernetes-Version bekommt der Cluster?
    - Wie viele CloudFormation-Stapel (englisch stacks) legt eksctl an?

    ??? info "So lest ihr die Ausgabe von eksctl"
        Die Ausgabe ist englisch. Jede Zeile beginnt mit Datum und Uhrzeit,
        dann folgt ein Zeichen:

        - `[ℹ]` ist eine Information. Für die drei Fragen sucht ihr diese
          Zeilen: `setting availability zones to …` (die Zonen),
          `using Kubernetes version …` (die Version) und
          `will create 2 separate CloudFormation stacks …` (die Stapel).
        - `[!]` ist ein Hinweis, kein Fehler. Gleich am Anfang kündigt eksctl
          zum Beispiel an, dass es künftig den „Auto Mode“ einschaltet. Das
          betrifft euch heute nicht.
        - `[✔]` meldet, dass ein Schritt fertig ist.

        Rund zehn Minuten lang erscheint immer wieder
        `waiting for CloudFormation stack …`. Das ist normal: eksctl wartet,
        bis AWS mit dem Bauen fertig ist. Nur `[✖]` wäre ein echter Fehler.

4. **Zusehen, während er baut.** Öffnet die Konsole in einem zweiten Tab
   (Rechtsklick auf das AWS-Logo oben links, **Link in neuem Tab öffnen**).
   Sucht dort über das Suchfeld nach:

    - **CloudFormation**: Welche Stapel entstehen? Öffnet den ersten und seht
      euch den Reiter **Ressourcen** an. Was baut AWS da alles?
    - **Elastic Kubernetes Service** → **Cluster**: Welchen Status hat
      `voltrad`?
    - **EC2** → **Instances**: Wann tauchen die Knoten auf und in welchen
      Zonen?

    ![Der Reiter Ressourcen eines Stapels in CloudFormation während des Baus](../assets/diagramme/eks-foto-cfn.png){ .diagramm }

    1. Im Reiter **Ressourcen** seht ihr, was AWS für euren Cluster baut.
    2. So viele Bausteine sind es in diesem Stapel.
    3. Eine Zeile je Baustein. Blau heißt: wird noch gebaut, grün: fertig.

    Wechselt alle paar Minuten zurück in den Tab mit CloudShell. Bleibt
    CloudShell lange unbeachtet, beendet es die Sitzung.

    !!! warning "Den Stapel der Sandbox nicht anfassen"
        In der Liste steht ein weiterer Stapel mit einem langen Namen, der mit
        `cfst-` beginnt. Den hat Pluralsight für die Sandbox angelegt. Ihn
        löscht oder ändert ihr nicht.

5. Fertig ist der Cluster, wenn eksctl meldet:

    ```text
    EKS cluster "voltrad" in "us-east-1" region is ready
    ```

??? tip "Hinweis 1 zu Station 2"
    Im ersten Stapel stehen unter anderem ein VPC, Subnetze in mehreren Zonen,
    ein Internet-Gateway, ein NAT-Gateway, Sicherheitsgruppen und der Cluster
    selbst. Der zweite Stapel legt die Knoten an. Er beginnt erst, wenn der
    erste fertig ist.

??? tip "Hinweis 2 zu Station 2: CloudShell hat sich neu gestartet"
    Dann bricht auch eksctl ab, AWS baut aber weiter. Prüft, wie weit der
    Cluster ist:

    ```bash
    eksctl get cluster --region us-east-1
    ```

    ```bash
    eksctl get nodegroup --cluster voltrad --region us-east-1
    ```

    Steht der Cluster schon auf `ACTIVE`, prüft die Erweiterungen (englisch
    addons). Ohne sie bekommen die Pods kein Netz:

    ```bash
    eksctl get addon --cluster voltrad --region us-east-1
    ```

    Fehlt dort `vpc-cni`, `kube-proxy` oder `coredns`, legt ihr jede fehlende
    so an. Den Namen am Ende tauscht ihr jeweils aus:

    ```bash
    eksctl create addon --cluster voltrad --region us-east-1 --name vpc-cni
    ```

    Fehlt die Knotengruppe, legt ihr sie danach an:

    ```bash
    eksctl create nodegroup --cluster voltrad --region us-east-1 --node-type t3.medium --nodes 3
    ```

    Klappt das nicht, holt ihr Jacob über „Um Hilfe bitten“ dazu.

    Gibt es beides, holt ihr euch nur den Zugang für kubectl:

    ```bash
    aws eks update-kubeconfig --name voltrad --region us-east-1
    ```

Die Lösung besprechen wir gemeinsam nach der Praxiszeit.

---

## Station 3: Die Knoten ansehen (5 Minuten)

**Was ihr hier tut:** Ihr seht nach, welche Rechner zu eurem Cluster gehören
und wo sie stehen.

1. Fragt den Cluster nach seinen Knoten, dieses Mal mit der Zone dazu:

    ```bash
    kubectl get nodes -L topology.kubernetes.io/zone
    ```

    - Wie viele Knoten gibt es und in welchen Zonen? Vergleicht mit den
      anderen in eurem Raum: eksctl sucht die Zonen jedes Mal neu aus.
    - Wo ist die Steuerungsebene? Taucht sie in der Liste auf?

2. Jeder Knoten ist eine EC2-Instanz. Welche, verrät dieser Befehl:

    ```bash
    kubectl get nodes -o custom-columns=KNOTEN:.metadata.name,INSTANZ:.spec.providerID
    ```

    Hinten in jeder Zeile stehen die Zone und die Instanz-ID, zum Beispiel
    `aws:///us-east-1b/i-082bc3c186b1a919f`. Sucht die Instanzen in der Konsole
    unter **EC2** → **Instances**.

    ??? info "Die Befehle im Einzelnen"
        - `-L topology.kubernetes.io/zone` zeigt das Label mit der Zone als
          eigene Spalte.
        - `-o custom-columns=…` baut eine Tabelle mit genau den Spalten, die
          ihr braucht: hier den Namen des Knotens und die Kennung, unter der
          AWS ihn führt.

??? tip "Hinweis zu Station 3"
    Bei Docker Desktop stand in `kubectl get nodes` genau ein Knoten und der
    hatte die Rolle `control-plane`. Hier fehlt diese Rolle.

Die Lösung besprechen wir gemeinsam nach der Praxiszeit.

---

## Station 4: Den Konfigurator in den Cluster bringen (10 Minuten)

**Was ihr hier tut:** Ihr ladet dieselbe ZIP-Datei wie in Teil 1, wendet sie
an und skaliert auf sechs Pods.

1. Ladet die Dateien und entpackt sie in den Ordner `voltrad`:

    ```bash
    curl -sLO https://jacobmenge.github.io/kurs-unterlagen/assets/dateien/voltrad-kubernetes.zip && unzip -o voltrad-kubernetes.zip -d voltrad && cd voltrad
    ```

    ```bash
    ls manifeste cloud
    ```

2. Wendet alle Dateien im Ordner `manifeste` an, genau wie in Teil 1:

    ```bash
    kubectl apply -f manifeste/
    ```

3. Öffnet die Datei des Deployments im Editor `nano`:

    ```bash
    nano manifeste/2-deployment.yaml
    ```

    Setzt `replicas: 1` auf `replicas: 6`. Ihr bewegt euch mit den
    Pfeiltasten. Speichern mit ++ctrl+o++ und ++enter++, schließen mit
    ++ctrl+x++.

    ??? info "nano in Kürze"
        `nano` ist ein einfacher Texteditor im Terminal. Unten steht, welche
        Tasten was tun: `^O` heißt ++ctrl+o++ (speichern), `^X` heißt
        ++ctrl+x++ (schließen). Auch auf dem Mac ist es hier ++ctrl++, nicht
        ++cmd++.

4. Wendet die Änderung an und seht nach, wo die Pods gelandet sind:

    ```bash
    kubectl apply -f manifeste/
    ```

    ```bash
    kubectl get pods -o wide
    ```

    - Auf welchen Knoten laufen die sechs Pods des Konfigurators?
    - Verteilt Kubernetes sie gleichmäßig?

??? tip "Hinweis zu Station 4"
    Die Spalte `NODE` nennt den Knoten. Vergleicht sie mit der Liste aus
    Station 3.

Die Lösung besprechen wir gemeinsam nach der Praxiszeit.

---

## Station 5: Den Konfigurator öffentlich erreichbar machen (10 Minuten)

**Was ihr hier tut:** In Teil 1 habt ihr die Anzeige mit `kubectl
port-forward` auf euren Laptop geholt. Jetzt bekommen Konfigurator und Anzeige
eine echte Adresse im Internet.

1. Seht euch die Datei an, die das erledigt:

    ```bash
    cat cloud/oeffentlich.yaml
    ```

    Sie legt zwei weitere Services an, `konfigurator-oeffentlich` und
    `anzeige-oeffentlich`. Neu ist nur eine Zeile: `type: LoadBalancer`.

2. Wendet sie an und fragt nach den Services:

    ```bash
    kubectl apply -f cloud/
    ```

    ```bash
    kubectl get services
    ```

    In der Spalte `EXTERNAL-IP` steht bei den beiden neuen Services eine lange
    Adresse, die auf `elb.amazonaws.com` endet.

3. Öffnet die Adresse von `anzeige-oeffentlich` in einem neuen Browser-Tab.
   Schreibt `http://` davor. Die Adresse braucht nach dem Anlegen ein bis zwei
   Minuten, bis sie erreichbar ist. Kommt eine Fehlermeldung, wartet kurz und
   ladet neu.

    ![Die Clusteranzeige aus der Cloud mit sechs Pods und dem Knoten jedes Pods](../assets/diagramme/eks-foto-anzeige.png){ .diagramm }

    1. Sechs Pods sind bereit, so wie es im Deployment steht.
    2. Unter jedem Pod steht jetzt, auf welchem Knoten er läuft.
    3. Zwei Pods können sich einen Knoten teilen.
    4. Andere Pods laufen auf anderen Knoten.

4. Öffnet auch die Adresse von `konfigurator-oeffentlich`. Ladet die Seite ein
   paar Mal neu. Was ändert sich?

5. Sucht die Load Balancer in der Konsole: **EC2** → links unter **Load
   Balancing** → **Load Balancers**. Markiert einen davon und lest die
   Details:

    ![Die Details eines Load Balancers in der EC2-Konsole](../assets/diagramme/eks-foto-lb.png){ .diagramm }

    1. Der Typ des Load Balancers.
    2. Wie viele Instanzen er bedient.

    - Wer hat diese Load Balancer angelegt?
    - Einer bedient drei Instanzen. Warum gerade drei, obwohl sechs Pods
      laufen?

??? tip "Hinweis 1 zu Station 5"
    Eine Adresse, die auf `elb.amazonaws.com` endet, gehört zu Elastic Load
    Balancing, dem Load-Balancer-Dienst von AWS.

??? tip "Hinweis 2 zu Station 5"
    Der Load Balancer kennt keine Pods, nur EC2-Instanzen. Wie kommt eine
    Anfrage von einer Instanz zum richtigen Pod? Denkt an den Service aus
    Teil 1.

??? tip "Hinweis 3 zu Station 5: Der Konfigurator zeigt immer denselben Pod"
    Euer Browser hält die Verbindung zum Load Balancer eine Weile offen. Solange
    landen alle Anfragen beim selben Pod. Mit `curl` in CloudShell ist jede
    Anfrage eine neue Verbindung. Merkt euch zuerst die Adresse:

    ```bash
    ADRESSE=$(kubectl get service konfigurator-oeffentlich -o jsonpath='{.status.loadBalancer.ingress[0].hostname}')
    ```

    Dann fragt ihr sechsmal hintereinander:

    ```bash
    for i in 1 2 3 4 5 6; do curl -s http://$ADRESSE/api; echo; done
    ```

    ??? info "Die Befehle im Einzelnen"
        - `kubectl get service … -o jsonpath=…` gibt nur die Adresse des
          Load Balancers aus, ohne Tabelle.
        - `ADRESSE=$( … )` speichert diese Ausgabe in einer Variablen.
          `$ADRESSE` setzt sie danach ein.
        - `for i in 1 2 3 4 5 6; do … done` wiederholt den Befehl sechsmal.
        - `curl -s http://$ADRESSE/api` fragt den Konfigurator. Unter `/api`
          antwortet er mit seiner Version und dem Namen des Pods.

Die Lösung besprechen wir gemeinsam nach der Praxiszeit.

---

## Station 6: Ein ganzer Knoten fällt aus (15 Minuten)

**Was ihr hier tut:** In Teil 1 habt ihr einen Pod gelöscht. Jetzt fällt ein
ganzer Rechner aus, so als hätte im Rechenzentrum jemand den Stecker gezogen.
Ihr beobachtet, was Kubernetes und AWS daraus machen.

1. Lasst die Clusteranzeige in einem Tab offen und klickt dort auf **Zähler
   zurücksetzen**.

2. Sucht euch einen Knoten aus, auf dem Pods des Konfigurators laufen, aber
   **nicht** der Pod `anzeige`. Sonst ist eure Anzeige während des Ausfalls
   selbst weg. Die Liste aus Station 4 hilft:

    ```bash
    kubectl get pods -o wide
    ```

    Die Instanz-ID dieses Knotens zeigt euch wieder:

    ```bash
    kubectl get nodes -o custom-columns=KNOTEN:.metadata.name,INSTANZ:.spec.providerID
    ```

3. Beendet diese Instanz in der Konsole unter **EC2** → **Instances**:

    ![Eine Instanz in der EC2-Konsole beenden](../assets/diagramme/eks-foto-ec2-beenden.png){ .diagramm }

    1. Setzt das Häkchen vor die Instanz mit der richtigen Instanz-ID. Am
       schnellsten findet ihr sie, wenn ihr die ID ins Suchfeld darüber
       eingebt.
    2. Klickt auf **Instance-Status**.
    3. Wählt **Instance beenden (löschen)** und bestätigt im nächsten Fenster
       mit **Beenden (löschen)**.
    4. In dieser Spalte seht ihr die Zone der Instanz.

4. Wechselt sofort zur Clusteranzeige und danach in CloudShell. Wiederholt
   diesen Befehl alle 15 Sekunden, drei bis vier Minuten lang:

    ```bash
    kubectl get nodes; kubectl get pods -o wide
    ```

    Mit der Pfeiltaste ++arrow-up++ holt ihr den letzten Befehl zurück.

    - Wie viele Fehler zählt die Anzeige? Wie lange war der Konfigurator
      nicht erreichbar?
    - Was passiert mit den Pods, die auf dem Knoten liefen?
    - Was zeigt `kubectl get nodes` nach einer Minute, was nach zwei?
    - Laufen auf dem neuen Knoten Pods des Konfigurators?

5. Seht in der Konsole unter **EC2** → **Instances** nach. Wie viele
   Instanzen laufen jetzt und welche ist neu?

??? tip "Hinweis 1 zu Station 6"
    Zwei Stellen arbeiten hier zusammen: Kubernetes ersetzt die Pods,
    AWS ersetzt die Instanz. Wer sorgt wofür?

??? tip "Hinweis 2 zu Station 6"
    Die Knotengruppe hat eine gewünschte Größe von 3. Dahinter steckt eine
    Auto Scaling-Gruppe von EC2. Ihr findet sie in der Konsole unter **EC2**
    → **Auto Scaling-Gruppen**.

Die Lösung besprechen wir gemeinsam nach der Praxiszeit.

---

## Station 7: Aufräumen (2 Minuten, danach 13 Minuten warten)

**Was ihr hier tut:** Ihr baut den ganzen Cluster mit einem Befehl wieder
ab. In der Sandbox wäre das nicht nötig, Pluralsight löscht nach vier Stunden
alles. Im echten Betrieb räumt man aber so hinter sich auf, sonst kostet der
Cluster weiter Geld.

```bash
eksctl delete cluster --name voltrad --region us-east-1 --wait
```

??? info "Der Befehl im Einzelnen"
    - `delete cluster --name voltrad` löscht den Cluster samt Knoten und
      Netz.
    - Vorher entfernt eksctl die Load Balancer, die Kubernetes für eure
      Services bestellt hat. Die hat ja nicht CloudFormation angelegt.
    - `--wait` wartet, bis alles gelöscht ist. Das dauert etwa 13 Minuten.
    - eksctl löscht erst die Knoten und danach den Cluster. Lasst den Tab
      deshalb offen, bis `all cluster resources were deleted` erscheint.
      Schließt ihr ihn vorher, bleibt der Cluster stehen. In der Sandbox ist
      das nicht schlimm, Pluralsight löscht nach vier Stunden ohnehin alles.

Während der Abbau läuft, rechnet ihr den Bonus.

---

## Bonus: Was würde der Cluster im Monat kosten? (10 Minuten)

Voltrad will den Konfigurator im Frühjahr genau so betreiben. Rechnet grob
aus, was das im Monat kostet. Ein Monat hat rund 730 Stunden. Die Preise
gelten für die Region `us-east-1`, ohne Steuern.

| Was | Wie viele | Preis je Stunde |
|---|---|---|
| Steuerungsebene von EKS | 1 | 0,10 US-Dollar |
| Knoten `t3.medium` | 3 | 0,0416 US-Dollar |
| NAT-Gateway | 1 | 0,045 US-Dollar |
| Load Balancer (Classic) | 2 | 0,025 US-Dollar |

- Was kostet der Cluster im Monat?
- Welcher Posten ist der größte?
- Was fehlt in dieser Rechnung noch?
- Was würde es im Jahr kosten, wenn Voltrad den Cluster nur von März bis
  August betreibt und im Winter abbaut?

Die Preise stehen auf den Seiten von AWS:
[EKS](https://aws.amazon.com/eks/pricing/),
[EC2](https://aws.amazon.com/ec2/pricing/on-demand/),
[VPC mit NAT-Gateway](https://aws.amazon.com/vpc/pricing/),
[Elastic Load Balancing](https://aws.amazon.com/elasticloadbalancing/pricing/).

---

## Wenn es klemmt

| Was ihr seht | Woran es liegt | Was hilft |
|---|---|---|
| Zeilen mit `[!]` in der Ausgabe von eksctl | Hinweise von eksctl, zum Beispiel zum „Auto Mode“ | Nichts tun, das sind keine Fehler |
| Der Konfigurator zeigt beim Neuladen immer denselben Pod | Der Browser hält die Verbindung offen | Hinweis 3 zu Station 5 |
| `eksctl: command not found` | eksctl liegt nicht in `~/bin` | Den Befehl aus Station 2, Schritt 1 noch einmal ausführen |
| `AlreadyExistsException` oder „already exists“ | Der Cluster `voltrad` wurde schon einmal angelegt | Mit `eksctl get cluster --region us-east-1` nachsehen und wie im Hinweis 2 zu Station 2 weitermachen |
| `The connection to the server localhost:8080 was refused` | kubectl kennt den Cluster noch nicht | `aws eks update-kubeconfig --name voltrad --region us-east-1` |
| CloudShell zeigt „Warten, bis die Umgebung ausgeführt wird …“ | CloudShell startet neu | Warten. Eure Dateien im Home-Ordner bleiben erhalten. Danach mit `cd voltrad` wieder in den Ordner wechseln. |
| Die Adresse mit `elb.amazonaws.com` lädt nicht | Der Load Balancer ist noch nicht fertig | Ein bis zwei Minuten warten, dann neu laden. `http://` statt `https://` verwenden. |
| `EXTERNAL-IP` zeigt `<pending>` | Kubernetes wartet noch auf AWS | Nach einer Minute `kubectl get services` wiederholen |
| Die Anzeige ist nach Station 6 weg | Ihr habt den Knoten mit dem Pod `anzeige` beendet | Kubernetes startet ihn auf einem anderen Knoten neu. Nach ein bis zwei Minuten neu laden. |
| Die Sandbox ist abgelaufen | Nach vier Stunden löscht Pluralsight alles | Neue Sandbox starten und bei Station 1 beginnen |

---

## Was ihr zur Auswertung mitbringt

1. Wie lange hat der Bau gedauert? Was hat AWS dabei alles angelegt?
2. Wie viele Knoten in welchen Zonen? Wo war die Steuerungsebene?
3. Wie hat Kubernetes die sechs Pods auf die Knoten verteilt?
4. Warum bedient der Load Balancer drei Instanzen?
5. Was ist beim Ausfall des Knotens passiert und wer hat was ersetzt?
6. Denkfrage: Was hat euch EKS heute abgenommen und was nicht?

---

## Weiterlesen

- [Praxis: Kubernetes für Voltrad, Teil 1](praxis-kubernetes.md): Cluster,
  Deployment, Service, Selbstheilung und Skalieren
- [Praxis: Kubernetes für Voltrad, Teil 2](praxis-kubernetes-2.md): Rolling
  Update, Bereitschaftsprüfung und Canary
- [Container-Orchestrierung (Kubernetes)](kubernetes-grundlagen.md): die
  Begriffe und der Regelkreis aus Soll und Ist
