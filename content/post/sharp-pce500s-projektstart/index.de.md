+++
title = "Neues Retro-Projekt gestartet: SHARP PC-E500S unter Linux – PLINK-Server, Amateurfunk-Logbuch & erste Schritte Richtung Rust/WASM-Emulator"
date = "2026-12-14T18:30:00+01:00"
draft = false
toc = false
author = "Frank Tornack"
tags = [
    "SHARP",
    "PC-E500S",
    "Retro",
    "Japan",
    "Saitama",
    "Linux",
    "Python",
    "BASIC",
    "Amateurfunk",
    "ADIF",
    "Rust",
    "WebAssembly"
]
description = "Projektstart rund um den SHARP PC-E500S unter Linux – begonnen am 21.11.2026 am Amazon Locker in Saitama: USB-Seriell-Anbindung mit Takamatsu-Kabel (FTDI FT232R), eigener Python-PLINK/PLINKC-Dateiserver (L:), portables Amateurfunk-Logbuch (HAMLOG.BAS) mit ADIF-3.1.4-Export, animierter DO3EET-Funkturm und erste Schritte beim Rust/WASM-Emulator."
summary = "Begonnen hat alles am 21. November 2026 an einem Amazon Locker in Saitama mitten auf meiner Japan-Reise – und jetzt, zurück in Deutschland, läuft mein SHARP Pocket Computer PC-E500S (32 KB RAM, 40×4-LCD) unter Linux als ultraportables Amateurfunk-Logbuch: mit eigenem nativen PLINK-Dateiserver in Python, HAMLOG.BAS, ADIF-3.1.4-Export und den ersten frühen Schritten für einen Rust/WebAssembly-Emulator."
+++

## Vom Amazon Locker in Saitama direkt auf den Schreibtisch

Eigentlich begann dieses Projekt gar nicht erst an diesem Dezember-Wochenende in Deutschland, sondern schon am **21. November 2026** am **Amazon Locker „ちり“** (*Chiri*) beim **FamilyMart Ōmiya-Sengenchō** (*ファミリーマート大宮浅間町店*, Saitama) – mitten zwischen dem Eisenbahnmuseum und meinem Abendabstecher in [Ōmiya / Saitama](/post/japannovember2026-naganoomiya/). Genau dort habe ich auf meiner Japan-Reise das entscheidende Puzzleteil aus dem Fach gezogen: das **PC Connection Cable (USB) for PC-E500 / PC-E650 Series** von **Takamatsu Seisakusho** (aus Sapporo, mit klassischem **FTDI-FT232R-Chip `0403:6001`**, für **7.245 ¥**). Ein großes Dankeschön an dieser Stelle noch einmal an **Martin**, der das Kabel für mich über Amazon.co.jp bestellt hat!

Während der restlichen Reise durch Tōhoku und Hokkaidō schlummerte das Kabel noch brav im Gepäck. Doch kaum war ich wieder zu Hause und hatte am Samstag meine alte [u-blox-7-USB-GPS-Maus](/post/ublox7-gps-maus/) wieder zusammengebaut, kam mein **SHARP Pocket Computer PC-E500S** endlich samt neuem USB-Kabel auf den Schreibtisch: 32 KB RAM, ein gestochen scharfes 240×32-Pixel- bzw. 40×4-Zeichen-LCD, keine interne Echtzeituhr (RTC), aber eine überraschend potente BASIC-Umgebung und ein 15-poliger serieller Anschluss.

Die Ausgangsidee war eigentlich ganz bodenständig: Ich wollte den PC-E500S sauber an **Linux** anbinden und daraus ein **ultraportables Amateurfunk-Logbuch** bauen, das tagelang mit ein paar Batterien durchhält – perfekt für Portabelbetrieb oder den kommenden 40C3. Unter Linux ist `ftdi_sio` direkt im Kernel dabei; man muss lediglich den 15-Pol-Stecker am PC-E500S mit der **Schraubenseite nach unten** einstecken (am besten ausgeschaltet), und schon meldet sich das Gerät unter `/dev/ttyUSB0`.

Aus „mal eben ein paar BASIC-Zeilen rüberschieben“ ist an diesem Wochenende allerdings sofort ein richtiges Projekt geworden – inklusive eigenem Dateiserver, Amateurfunk-Logbuch mit ADIF-Export, Pixel-Funkturm-Demo und den ersten Prototyp-Schritten für einen eigenen Emulator. Zeit für einen ersten Projektstart-Bericht!

---

## Überblick: So greifen Hardware, Linux-Tools und Logbuch ineinander

```goat
.-------------------------.         .---------------------------------.
|   SHARP PC-E500S        |         |  Linux Host (Python & pyserial) |
|   32 KB RAM, 40x4 LCD   |         |                                 |
|                         |  FTDI   |  .---------------------------.  |
|  .-------------------.  |  FT232R |  |  pce500_transfer.py       |  |
|  | E: (10 KB RAMDisk)|  |  9600   |  |  Bootstrap COM: LOAD/SAVE |  |
|  |   HAMLOG.BAS      |  |<------->|  |  8N1 & RTS/CTS            |  |
|  |   HAMCFG.DAT      |  |         |  '---------------------------'  |
|  |   QSO.CSV         |  |         |                                 |
|  '---------+---------'  |         |                                 |
|            |            |         |  .---------------------------.  |
|            v            |  PLINK  |  |  plink_server.py          |  |
|  .-------------------.  |  FAT12  |  |  Virtuelles L: (FAT12)    |  |
|  | S1: PLINK.SYS     |  |<------->|  |  128 KB / 512 KB          |  |
|  |     (2,2 KB)      |  |         |  '-------------+-------------'  |
|  '-------------------'  |         |                |                |
'-------------------------'         |                | QSO.CSV        |
                                    |                v                |
                                    |  .---------------------------.  |
                                    |  |  csv_to_adif.py           |  |
                                    |  |  ADIF 3.1.4 Export        |  |
                                    |  '---------------------------'  |
                                    '---------------------------------'
```

---

## 1. Serieller Einstieg & eigener nativer PLINK-Server (`L:`-Laufwerk)

In der Original-Anleitung des Kabels (die ich mir direkt mit ins Projekt digitalisiert habe) wird noch Windows + Tera Term beschrieben. Unter Linux wollte ich das Ganze sauber automatisiert im Terminal haben.

### Klassischer Bootstrap über `COM:` (`pce500_transfer.py`)
Die serielle Grundeinstellung am PC-E500S im `RUN`-Modus lautet:

```basic
OPEN "9600,N,8,1,A,L,&H1A,N,S": CLOSE
```

Für die allererste Übertragung (noch ohne Treiber auf dem Taschencomputer) habe ich `pce500_transfer.py` geschrieben. Das Skript spricht `9600 8N1` mit Hardware-Flow-Control (`RTS/CTS`), normalisiert Zeilenenden automatisch auf `CR` (`\r`), unterstützt konfigurierbares `--line-delay` und hängt sauber ein einziges `0x1A` (`Ctrl+Z` / EOF) an. Damit klappt klassisches `LOAD` und `SAVE` über `COM:` auf Anhieb.

### Richtig komfortabel: `PLINKC 1.62` + mein Python-Server (`plink_server.py`)
Noch viel spannender wird der PC-E500S mit dem historischen Gerätetreiber **PLINKC 1.62** (`PLINK.SYS`, belegt gerade einmal **~2,2 KB** in `S1:`): Damit bekommt der Taschencomputer ein echtes virtuelles Laufwerk **`L:`**, über das `FILES "L:"`, `LOAD "L:..."`, `SAVE "L:..."` und normale Datei-I/O funktionieren!

Ein extrem wichtiger Stolperstein bei der Einrichtung nach einem All-Reset oder Batteriewechsel: **Die interne RAM-Disk `E:` muss zwingend *vor* `PLINK.SYS` angelegt werden!** Sobald ein Treiber in `S1:` installiert ist, verweigert `INIT "E:10K"` den Dienst. Die exakte Reihenfolge in ~3 Minuten:

```basic
' 1. Schnittstelle setzen & 10-KB-RAM-Disk E: anlegen
OPEN "9600,N,8,1,A,L,&H1A,N,S": CLOSE
INIT "E:10K"

' 2. Temporär 3 KB Maschinensprache-Bereich (&BF000-&BFBFF) für den Installer reservieren
POKE &BFE03,&1A,&FD,&B,0,&C,0: CALL &FFFD8

' 3. PLINKC-Installer per COM: laden (auf Linux: ./pce500_transfer.py send downloads/plinkc/PLINKC.BAS --line-delay 0.08)
LOAD
RUN

' 4. Im PRO-Modus: NEW  |  Zurück im RUN-Modus die 3 KB wieder freigeben:
POKE &BFE03,&1A,&FD,&B,0,0,0: CALL &FFFD8
```

Auf Linux-Seite habe ich mir das PLINK-Sektorprotokoll (anhand der alten C-Referenz `APLINKS 1.03` und `PLINKC 1.62`) komplett nativ in Python nachgebaut (**`plink_server.py`**):
* **In-Memory-FAT12-Laufwerk:** Bildet ein lokales Linux-Verzeichnis (`plink_drive/`) live als **128-KB-** oder **512-KB-FAT12-Disk** mit 128-Byte-Sektoren ab (Umschalten direkt vom Taschencomputer per `INIT "L:5"` / `INIT "L:1"`).
* **Sektor-Protokoll:** Unterstützt `'R'` (129-Byte-Read inkl. 1-Byte-FAT12-Overlap), `'W'` (Write + `0x00` ACK), `'D'` (Disconnect/Sync zurück ins Linux-Verzeichnis) und `'S'` (Geometriewechsel).
* **Optional doppeltes Tempo:** Per `POKE &BFD33,&79` am PC-E500S und `./plink_server.py -b 19200` unter Linux läuft die Übertragung sogar mit **19200 bps** statt 9600 bps.

---

## 2. Portables Amateurfunk-Logbuch (`HAMLOG.BAS`) & ADIF-3.1.4-Export

Herzstück des ersten Meilensteins ist **`HAMLOG.BAS`** – ein komplettes, auf das 40×4-Zeichen-LCD zugeschnittenes QSO-Logbuch in 219 Zeilen SHARP-BASIC:

```text
=== HAMLOG PC-E500S  [QSO: 12 ] ===
20261228 1435Z | 145.500 | FM
[1]Neu [2]Liste [3]Suche [4]Setup
[5]Exp->L: [6]Info [Q]Ende
```

Was `HAMLOG.BAS` bereits kann:
* **Persistente Defaults (`E:HAMCFG.DAT`):** Datum, UTC, Frequenz/Band und Mode bleiben auch nach dem Ausschalten erhalten.
* **Schnelleingabe ohne Hardware-RTC:**
  * Rufzeichen wird automatisch in Großbuchstaben gewandelt und sofort gegen `E:QSO.CSV` auf **Dupes** geprüft (`*DUPE x1*`).
  * **2-Ziffern-Minuten-Shortcut:** Da der PC-E500S keine Uhr hat, reicht bei der UTC-Abfrage entweder `ENTER` (letzte Zeit übernehmen), **2 Ziffern** für neue Minuten (aus `1430` wird bei Eingabe `35` sofort `1435`) oder **4 Ziffern** für die volle Zeit.
  * Bei Mode `CW` springen die RST-Vorgaben automatisch auf `599/599`, sonst `59/59`.
* **Kompakte Speicherung:** Semikolon-separierte Zeilen in `E:QSO.CSV` (~50 Bytes pro QSO → **ca. 180–200 QSOs** passen entspannt in die 10-KB-RAM-Disk `E:`). Kommas, Semikolons und Anführungszeichen in Notizen werden automatisch entschärft.
* **Ein-Tasten-Export ohne manuelles `INIT "L:D"`:** Punkt `[5] Exp->L:` kopiert `E:QSO.CSV` direkt nach `L:QSO.CSV` und legt eine winzige Dummy-Datei `L:_SYNC.TMP` an – genau dieser Trick zwingt den PLINKC-Treiber dazu, seinen Sektor-Cache sauber auf den Linux-Server zu flushen!
* **Standardkonformer ADIF-Export (`csv_to_adif.py`):** Unter Linux wandelt ein Befehl `plink_drive/QSO.CSV` in fertiges **ADIF 3.1.4** (`QSO.adi`) inklusive automatischer Band-Erkennung (2190m bis 3cm), Mode/Submode-Normalisierung (`USB`/`LSB` → `SSB`, `FT4`/`JS8` → `MFSK`) und optionalem Event-Tag um:

```bash
./csv_to_adif.py --my-call DO3EET --my-grid JO53 --event 40C3
```

### Erste Lektionen aus dem SHARP-PC-E500S-BASIC
Beim Schreiben von `HAMLOG.BAS` bin ich direkt über ein paar charmante Eigenheiten dieses 90er-Jahre-BASICs gestolpert, die ich mir für künftige Programme fest notiert habe:
* **Reservierte Namen:** Wissenschaftliche Funktionsnamen wie `LN` (natürlicher Logarithmus) sind reserviert und werfen als Variable sofort einen `Syntax error`.
* **`MID$` will immer 3 Parameter:** `MID$(A$, start, laenge)` – das dritte Argument ist Pflicht.
* **Kein `LINE INPUT #`:** Gelesen wird über `INPUT #2, L$`, weshalb wir Semikolons als Trenner nehmen und Kommas/Anführungszeichen in Notizen herausfiltern.
* **`OPEN ... FOR APPEND`** legt eine noch nicht existierende Datei *nicht* automatisch an (`File not found`) – beim allerersten QSO braucht es explizit `FOR OUTPUT`.
* **`COPY` und `INIT`** laufen nur im Direktmodus am Prompt, nicht aus einem laufenden Programm (`Mode error`) – daher die zeilenweise Kopierschleife plus `_SYNC.TMP`-Flush in `HAMLOG.BAS`.

---

## 3. Kleine Spielerei zwischendurch: Der animierte DO3EET-Funkturm (`DO3EET.BAS`)

Wenn man schon ein pixeladressierbares **240×32-LCD** mit `LINE`, `PSET` und `PRESET` hat, darf natürlich eine kleine Funkamateur-Demo nicht fehlen. In `DO3EET.BAS` (45 Zeilen BASIC, komplett ohne `READ`/`DATA`) zeichnet der PC-E500S links einen Gitter-Funkturm mit animierten, nach außen laufenden Funkwellen und daneben mein Rufzeichen **`DO3EET`** in fetten 4×4-Pixel-Blöcken. Auf dem echten LCD sieht das überraschend edel aus – ein perfektes kleines „Messe-Display“ neben dem Funkgerät!

---

## 4. Und dann ist es eskaliert: Erste Schritte beim eigenen Rust/WASM-Emulator

Eigentlich war ich am Sonntagnachmittag schon zufrieden – aber dann kam die klassische Entwicklerfrage: *„Wäre es nicht genial, wenn ich meine PC-E500S-Programme auch direkt im Browser testen könnte, ohne jedes Mal das Kabel anzustecken?“*

Also habe ich mir zuerst ein Backup meines eigenen 256-KB-ROMs gezogen und direkt angefangen, einen **SHARP PC-E500S Emulator in Rust + WebAssembly** (`pc_e500s.wasm`, aktuell ~102 KB kompiliert) aufzusetzen:
* **Rust-Kern (`emulator/src/`):** Erste Implementierung der **SC62015-CPU** (`sc62015.rs`), Speicher- & Bank-Mapping (`memory.rs`), LCD-Controller (`lcd.rs`), Tastaturmatrix (`keyboard.rs`), Peripherie (`peripherals.rs`), virtueller RAM-Disk `E:` (`ramdisk_e.rs`) sowie direkter PLINK-Anbindung (`serial_plink.rs`).
* **Web-Frontend (`emulator/web/`):** Canvas-LCD-Renderer, klickbare PC-E500S-Tastatur, RAM-Viewer, Drive-Panels für `E:`/`L:`, lokaler ROM-Upload (kein ROM im Repo!) und sogar direkter ADIF-Export im Browser (`adif_export.js`).

Das Ganze ist wohlgemerkt **noch ein ganz früher Prototyp** – beim ersten echten Durchklicken von Hand sind mir direkt die ersten beiden Bugs aufgefallen:
1. Die `][`-Zeichen im Hauptmenü werden aktuell noch fälschlicherweise als `ON` gerendert.
2. Mit der `MENU`-Taste komme ich aus dem BASIC-Modus noch nicht sauber zurück ins Hauptmenü.

Genau das macht aber den Reiz solcher Projekte aus: Die Hardware-Anbindung, der native Linux-PLINK-Server und `HAMLOG.BAS` laufen bereits zuverlässig auf dem echten Gerät – und der Rust/WASM-Emulator startet schon bis ins Hauptmenü und BASIC und wartet jetzt auf die nächsten Debugging-Abende.

---

## Wie es weitergeht

Als Nächstes will ich das komplette Paket auf meinen Congress-Laptop mitnehmen, `HAMLOG.BAS` in der Praxis auf Herz und Nieren testen und nach und nach die offenen Emulator-Bugs (Tastaturmatrix/`MENU`-Taste und LCD-Zeichensatz) ausbügeln. Sobald der Emulator sauber rund läuft oder es spannende Erfahrungen aus dem Portabelbetrieb gibt, folgt hier im Blog das nächste Update! 73 de DO3EET.
