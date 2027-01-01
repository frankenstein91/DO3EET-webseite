+++
title = "AstroImg „Sirius Warrior“ Quest: Wenn die eigene Plattform Sirius erkennt – und ihn trotzdem ablehnt"
date = "2026-12-24T10:53:44+01:00"
draft = false
toc = false
author = "Frank Tornack"
tags = [
    "Astronomie",
    "Smart-Teleskop",
    "Seestar S30 Pro",
    "ZWO",
    "AstroImg",
    "Sirius",
    "Astrometry.net",
    "Meinung"
]
description = "Erfahrungsbericht zur AstroImg-Quest „Sirius Warrior“ (task/30): Meine 10-Minuten-Aufnahme von Sirius mit dem ZWO Seestar S30 Pro wurde als „unclear or mismatched celestial object“ abgelehnt – obwohl AstroImg beim Mouseover selbst Sirius anzeigt und Astrometry.net das Feld eindeutig bestätigt. Und leider ist es nicht die erste Badge-Fehlklassifizierung ohne Reaktion."
summary = "Für die AstroImg-Quest „Sirius Warrior“ habe ich mit meinem ZWO Seestar S30 Pro rund 10 Minuten lang Sirius aus dem Dachfenster belichtet. Das Ergebnis wurde im Quest-Review wegen eines angeblich unklaren oder falschen Himmelsobjekts abgelehnt – eine ziemliche Realsatire, weil AstroImg beim Mouseover selbst Sirius anzeigt und auch Astrometry.net die Aufnahme eindeutig verifiziert. Ärgerlich wird es vor allem, weil ich schon beim Moon-Phase-Tracker-Badge auf eine ähnliche Fehlklassifizierung gestoßen bin – und keinerlei Reaktion kam."
+++

## Ausgangslage: 10 Minuten Sirius aus dem Dachfenster

In der Nacht zum **23. Dezember 2026** habe ich noch einmal mein **ZWO Seestar S30 Pro** an meine [Eigenbau-Dachfensterhalterung]({{< ref "post/M31Andromeda20260726" >}}) geklemmt und etwa **10 Minuten** lang auf **Sirius** (α Canis Majoris), den hellsten Stern am Nachthimmel, gehalten. Das Ergebnis habe ich kurz darauf über die offizielle AstroNet-/Seestar-App für die ZWO-Community-Quest **[Sirius Warrior (`astroimg.com/task/30`)](https://www.astroimg.com/task/30)** eingereicht ([mein Thread `#581767` auf AstroImg](https://www.astroimg.com/thread/581767)). *(Auf ein direktes Einbinden des Fotos verzichte ich hier im Blog bewusst – wer es sich ansehen möchte, findet es direkt im verlinkten AstroImg-Thread.)*

Am nächsten Tag trudelte dann allerdings diese Nachricht im Postfach ein:

> **Image Failed Quest Review**
>
> Your image "the Star Sirius" did not pass the Sirius Warrior quest review due to an unclear or mismatched celestial object. Please improve the image and resubmit.

Ein „unklares oder nicht passendes Himmelsobjekt“? Bei **Sirius** – mitten im Bild, aufgenommen mit ZWOs eigenem Smart-Teleskop? Das musste ich mir genauer anschauen.

---

## Die Ironie im Detail: Vier unabhängige Belege – inklusive AstroImg selbst

Je genauer man auf die Fakten schaut, desto kurioser wird diese Ablehnung:

| Quelle / Prüfung | Ergebnis |
| :--- | :--- |
| **ZWO Seestar S30 Pro (EXIF)** | `23.12.2026 00:17 Uhr`, `160 mm`, `f/5.0`, `ISO 200`, `10 s` Einzelbelichtungen (~10 Min. gesamt), `2160 × 3840` px, `Image Description: Sirius` |
| **AstroImg Mouseover-Overlay** | Fährt man auf AstroImg mit der Maus über das Foto, zeigt **AstroImg selbst „Sirius“** im Bild an |
| **AstroImg Objekt-Tagging** | Im selben Thread hängt AstroImg automatisch den Tag **`NGC 2283`** an – die kleine Spiralgalaxie in *Canis Major*, die im weiten S30-Pro-Sichtfeld direkt neben Sirius liegt |
| **Astrometry.net (Blind-Plate-Solving)** | Unabhängige Gegenprüfung unter [nova.astrometry.net/user_images/16953390#annotated](https://nova.astrometry.net/user_images/16953390#annotated) bestätigt das Sternfeld und Sirius eindeutig |

Besonders amüsant finde ich die Diskrepanz innerhalb von **ein und derselben Plattform**:

```goat
               .---------------------------------------.
               |          ZWO Seestar S30 Pro          |
               |      10 Min. aus dem Dachfenster      |
               |     EXIF: "Sirius" (2160 x 3840)      |
               '-------------------+-------------------'
                                   |
                .------------------+------------------.
                |                                     |
                v                                     v
.-------------------------------.     .-------------------------------.
|        Astrometry.net         |     |      AstroImg (#581767)       |
|       Blind-Plate-Solve       |     |      Mouseover: "Sirius"      |
|       5.075 Stern-Peaks       |     |      Auto-Tag: NGC 2283       |
'---------------+---------------'     '---------------+---------------'
                |                                     |
                v                                     v
.-------------------------------.     .-------------------------------.
|          VERIFIZIERT          |     |      QUEST-REVIEW (#30)       |
|    Sirius eindeutig in der    |     |          ABGELEHNT:           |
|     Bildmitte lokalisiert     |     |  "unclear or mismatched..."   |
'-------------------------------'     '-------------------------------'
```

### Kurzer Blick in die Astrometry.net-Daten (`axy.fits`)

Um ganz sicherzugehen, dass mir das Seestar keinen Streich gespielt hat, habe ich die Aufnahme zusätzlich durch **Astrometry.net** (u. a. unterstützt von NSF und NASA) geschickt ([Ergebnis `#16953390`](https://nova.astrometry.net/user_images/16953390#annotated)). Der Blick in die von Astrometry.net erzeugte Quellenliste (`axy.fits`) zeigt, wie sauber das Sternfeld tatsächlich ist:

* **Bildauflösung:** `2160 × 3840` Pixel (8,3 MP)
* **Erkannte Stern-Peaks (`NPEAKS`):** **5.075** (davon die 1.000 hellsten Quellen in der FITS-Binärtabelle für den Solver)
* **Hintergrund-Varianz (`ESTSIGMA`):** `1,54` – für eine schnelle 10-Minuten-Session aus dem Dachfenster ein absolut sauberes Signal
* **Position von Sirius:** direkt nahe der Bildmitte (`X ≈ 953`, `Y ≈ 1854` in FITS-Koordinaten)

An einem „unklaren oder falschen Objekt“ liegt es also nachweislich nicht. Aus der Community gab es auf AstroImg übrigens ebenfalls direkt positives Feedback (11 Sterne/Likes).

---

## Was könnte hinter der Ablehnung stecken?

Schaut man sich die Quest-Seite [Sirius Warrior (`task/30`)](https://www.astroimg.com/task/30) im Detail an, fallen zwei mögliche Erklärungen ins Auge – und beide werfen kein gutes Licht auf die Umsetzung der Review-Pipeline:

1. **Automatisches Objekt-Tagging vs. Review-Check:** Obwohl das Bild von mir bewusst in der passenden Kategorie `Deep Sky` eingestellt wurde, hat AstroImg im Hintergrund als einziges Katalog-Objekt **`NGC 2283`** getaggt. Einzelsterne wie Sirius tauchen in diesen automatischen Katalog-Tags offenbar gar nicht als Haupt-Tag auf – obwohl das interaktive Mouseover-Overlay Sirius sehr wohl kennt. Wenn das Quest-Review automatisiert oder halbautomatisch gegen genau diese Objekt-Tags prüft, stolpert das System buchstäblich über seine eigene Datenstruktur.
2. **Die unausgesprochene „Sirius A + B“-Hürde:** Im Kurztext der Quest heißt es: *„Sirius, the brightest star in the night sky, is located in Canis Major. It consists of a stellar component (Sirius A) and a white dwarf (Sirius B), forming a binary system.“* Und als Aufnahmetipp steht dort: *„To capture the double star Sirius, choose a high-sensitivity, low-noise lens with a long focal length and wide aperture. If possible, use a full-frame camera for optimal results.“*
   * **Physikalische Realität:** Sirius A (`-1,46 mag`) und der Weiße Zwerg Sirius B (`+8,44 mag`) trennen rund 11 Bogensekunden bei einem Helligkeitsunterschied von fast **10 Magnituden** (Faktor ~10.000). Mit 30 mm Öffnung, 160 mm Brennweite und 10-Sekunden-Deep-Sky-Belichtungen im Seestar S30 Pro verschluckt das Halo von Sirius A seinen schwachen Begleiter zwangsläufig komplett.
   * **Kommunikationsproblem:** Wenn für das Badge tatsächlich die getrennte Abbildung von **Sirius A und Sirius B** gefordert ist, sollte ZWO das erstens glasklar als Kriterium dazuschreiben (gerade wenn die Quest prominent in der Seestar-App beworben wird) – und zweitens im Review konkret begründen (*„Sirius B not resolved“*), statt per Textbaustein zu behaupten, man hätte das falsche Objekt fotografiert.

---

## Warum mich das ärgert: Dezember-Wetter, kein Einzelfall – und keine Reaktion

Hand aufs Herz: Wegen einer einzelnen virtuellen Medaille geht die Welt nicht unter. Dass AstroImg beim Mouseover selbst „Sirius“ anzeigt und die Quest gleichzeitig wegen eines angeblich falschen Himmelsobjekts ablehnt, könnte man eigentlich mit einem Schmunzeln abhaken.

Ein saloppes *„Please improve the image and resubmit“* trifft in der Praxis aber gleich doppelt ins Leere:

### 1. Mitteleuropäisches Dezember-Wetter kennt kein „einfach morgen nochmal“
Die klare Lücke in der Nacht zum 23. Dezember war hier in Sachsen ein echter Glückstreffer. Ein Blick auf den Wetterbericht für die kompletten Weihnachtsfeiertage zeigt, warum man nicht mal eben eine zweite Session hinterherschieben kann:
* **24. Dezember:** durchgängig Regen bis in die Nacht hinein (dazu Windböen bis ~50 km/h)
* **25. Dezember:** dichter Nebel am Tag (teils `0 km` Sicht), abends und nachts leichter Nieselregen
* **26. Dezember:** morgens wieder Nebel, später und in der Nacht erneut wolkig

Wer im Dezember bei uns überhaupt einmal zehn Minuten freien Blick auf Sirius erwischt, ist froh über jede klare Minute – ein fälschlich abgelehntes Bild lässt sich nicht einfach per Knopfdruck am nächsten Abend wiederholen.

### 2. Kein Einzelfall – und keine Reaktion bei Fehlklassifizierungen
Noch ärgerlicher ist, dass es **nicht das erste Mal** passiert – und dass es bei Fehlklassifizierungen offenbar schlicht **keine Reaktion** gibt.

Bereits im September hatte ich eine ganz ähnliche Situation beim **Moon Phase Tracker Badge**:
* Am **17. September 2026** habe ich meine Mondaufnahme *„Moon 🌙 with daylight“* eingereicht.
* Astronomisch war die Lage eindeutig: Am 17. September lag die Beleuchtung des Mondes bei rund **36–40 %** – also ganz klar in der Phase **Waxing Crescent** (zunehmende Sichel), denn das Erste Viertel (*First Quarter*, 50 % Beleuchtung) fiel erst auf den darauffolgenden Tag, den 18. September.
* Trotzdem wurde das Bild von AstroImg **nicht** als *Waxing Crescent* eingeordnet.
* Am **18. September 2026** habe ich daraufhin freundlich und sachlich in der offiziellen **`Seestar Official Group`** um Überprüfung und Neueinstufung gebeten: **[Reclassification request: Waxing Crescent Moon phase (`astroimg.com/idea/477808`)](https://www.astroimg.com/idea/477808)**.

Der Stand heute – **über drei Monate später (97 Tage)**: **73 Aufrufe, 3 Likes, 0 Kommentare – keinerlei Antwort oder Korrektur durch das Support-Team.**

---

## Fazit

Mein **ZWO Seestar S30 Pro** selbst nutze ich nach wie vor sehr gern – mal eben in 10 Minuten aus dem Dachfenster eine saubere Aufnahme zu ziehen, macht einfach Spaß. Umso ernüchternder ist der Kontrast zur dazugehörigen Plattform **AstroImg**:

* Bei **Sirius Warrior** gibt es eine pauschale Ablehnung wegen eines angeblich unklaren oder falschen Objekts – obwohl das eigene Mouseover-Overlay, die Seestar-EXIF-Daten und Astrometry.net eindeutig Sirius bestätigen.
* Beim **Moon Phase Tracker** wird eine astronomisch eindeutige Mondphase nicht korrekt klassifiziert – und eine höfliche Bitte um Überprüfung bleibt über Monate komplett unbeantwortet.

Gamification mit Medaillen und Quests ist eigentlich eine schöne Idee – aber ohne verlässliche Klassifizierung, nachvollziehbare Review-Begründungen und einen Support, der auf Rückmeldungen reagiert, sorgt das System am Ende eher für Frust als für Motivation.

Habt ihr ähnliche Erfahrungen mit den AstroImg-Quests oder den Badge-Reviews gemacht – oder habt ihr das *Sirius Warrior*-Badge mit einem Seestar bereits geknackt? Schreibt es mir gerne in die Kommentare!
