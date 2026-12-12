+++
title = "u-blox 7 USB-GPS-Maus im Labor: Versteckte Features, GPS-Week-Rollover-Fix & autonomer Flash-Tracker"
date = "2026-12-12T23:16:33+01:00"
draft = false
author = "Frank Tornack"
tags = [
    "GPS",
    "u-blox",
    "Linux",
    "Hardware",
    "gpsd",
    "chrony",
    "Tracker",
    "GPX"
]
description = "Vom gescheiterten chrony-Validierungsversuch zur Hardware-Forensik an einer älteren u-blox 7 USB-GPS-Maus (1546:01a7): TCXO, 1-PPS mit Pikosekunden-Korrektur, dauerhafter GPS-Week-Rollover-Fix im Flash und Umbau zum autonomen 45.000-Wegpunkte-GPX-Tracker."
summary = "Eigentlich wollte ich nur meine neue chrony-Konfiguration gegen eine alte USB-GPS-Maus validieren. USB war dafür viel zu ungenau – doch beim Nachforschen mit ubxtool entpuppte sich der unscheinbare u-blox-7-Empfänger als wahre Fundgrube: samt echtem TCXO, verstecktem UART, 476-KB-Flash, dauerhaftem GPS-Week-Rollover-Fix und autonomem GPX-Datenlogger."
+++

## Wie alles anfing: Der gescheiterte `chrony`-Test

Eigentlich hatte ich nur eine schlichte Idee: Ich wollte meine neue **`chrony`-Konfiguration** gegen eine lokale GPS-Zeitreferenz validieren. Also habe ich meine ältere **IPX6-USB-GPS-Maus** aus der Schublade geholt, angesteckt, `gpsd` gestartet – und ziemlich schnell gemerkt, dass ein einfacher USB-GPS-Empfänger dafür schlicht zu ungenau ist.

Über das virtuelle USB-Serial-Interface (`CDC ACM`) schlagen rund **65–70 ms Laufzeit** plus **±5–10 ms Jitter** zu. Wenn man NTP-Offsets im Sub-Millisekunden-Bereich bewerten will, misst man damit vor allem das USB-Polling – nicht die Atomuhr am Himmel.

Doch statt die GPS-Maus wieder in die Schublade zu werfen, hat mich die Neugier gepackt: **Was steckt eigentlich in diesem wasserdichten IPX6-Gehäuse (`DIYMall G-MOUSE`)?** Aufschrauben kam wegen der IPX6-Abdichtung nicht infrage – also habe ich die Hardware rein über Software-Forensik mit `ubxtool` auf den Prüfstand gestellt.

{{< imgwebp src="https://do3eet-media.dreamofjapan.de/posts/ublox7-gps-maus/diymall-g-mouse-oberseite.jpg" alt="Oberseite der schwarzen, wasserdicht versiegelten DIYMall G-MOUSE USB-GPS-Maus mit Anschlusskabel" width="1279" height="1280" >}}

{{< imgwebp src="https://do3eet-media.dreamofjapan.de/posts/ublox7-gps-maus/diymall-g-mouse-unterseite.jpg" alt="Unterseite der DIYMall G-MOUSE USB-GPS-Maus mit Typenschild: Voltage DC3.3V-5.0V, RoHS, IPX6" width="1280" height="1279" >}}

Das Ergebnis hat mich ehrlich überrascht. Unter der unscheinbaren Plastikschale arbeitet ein **u-blox 7 (`UBX-G7020`)** mit Mask-ROM aus dem Jahr **2012** – und der kann weit mehr als dumme NMEA-Zeilen auszuspucken:

1. Intern tickt ein echter **TCXO** mit nur ca. **`-1,6 ppm` Drift** und **~16–35 ns** Zeitgenauigkeit – inklusive aktivem **1-PPS-Timepulse** samt **Pikosekunden-Sawtooth-Korrektur** (`qErr`), nur eben im geschlossenen Gehäuse eingesperrt.
2. Auf der Platine sitzt ein **476 KB großer SPI-Flash**, über den sich der drohende **GPS-Week-Rollover im Januar 2032 dauerhaft** um knapp 20 Jahre nach hinten patchen lässt.
3. Derselbe Flash erlaubt es, ungenutzte Hardware-Bausteine wie den **intern ins Leere sendenden `UART1`** und den **1-PPS-Ausgang** dauerhaft abzuschalten – das entlastet den kleinen Basisband-Prozessor im Chip und sorgt für ruhigeres Timing mit weniger Jitter.
4. Außerdem steckt im Flash ein kompletter **autonomer GPS-Datenlogger**, der die alte USB-Maus an einer Powerbank oder im Auto ganz ohne PC in einen **Stand-alone-GPX-Tracker für ~45.000–48.000 Wegpunkte** verwandelt.

Alle folgenden Befehle und Skripte wurden **live auf echter Hardware** getestet. Wenn du selbst noch einen alten u-blox-7-Stick oder eine USB-GPS-Maus (`1546:01a7`) herumliegen hast, kannst du das Ganze direkt per Copy-Paste nachvollziehen – die Kommandos für den Rollover-Fix berechnen dafür sogar automatisch die tagesaktuelle GPS-Woche.

---

## Das Timing-Paradoxon: 16 Nanosekunden treffen auf 65 Millisekunden

Warum taugt die GPS-Maus nicht als präzise `chrony`-Referenz, obwohl die interne Uhr erstaunlich gut ist? Der Signalweg macht den Flaschenhals sofort sichtbar:

```goat
        .------------------.
        |  GPS-Satelliten  |
        '--------+---------'
                 |  L1 C/A, 1575,42 MHz
                 |
.----------------+-------------------------------------------------------.
|                |        IPX6-USB-GPS-MAUS (u-blox 7 / UBX-G7020)       |
|                v                                                       |
|  .-----------------------------.     .------------------------------.  |
|  | HF-Frontend + TCXO -1,6 ppm |---->|  Zeitkern (tAcc ~16-35 ns)   |  |
|  '-----------------------------'     '-----+------------------------'  |
|                                            |                           |
|                +---------------------------+                           |
|                |                           |                           |
|                |                           +---> 1-PPS + qErr (ps)     |
|                |                           |     im IPX6 eingesperrt   |
|                |                           |                           |
|                |                           '---> UART1 (9600 Baud)     |
|                |                                 NMEA ins Leere        |
|                v                                                       |
|  .-----------------------------.                                       |
|  |  USB Full-Speed (CDC ACM)   |                                       |
|  '-------------+---------------'                                       |
'----------------+-------------------------------------------------------'
                 |
                 |  FLASCHENHALS via /dev/ttyACM0
                 |  ~65-70 ms Latenz, ±5-10 ms Jitter
                 v
           .-----------.      .-----------------------------------.
           |   gpsd    |----->|  chrony (für sub-ms zu ungenau)   |
           '-----------'      '-----------------------------------'
```

Der Chip weiß intern auf rund **16–35 Nanosekunden** genau, wie spät es ist, und korrigiert seine eigene Timepulse-Quantisierung sogar bis in den **Pikosekunden-Bereich** (`UBX-TIM-TP`). Für echtes Stratum-1-NTP bräuchte `chrony` aber genau diesen 1-PPS-Pin an einem GPIO- oder seriellen DCD-Eingang. Über reines USB-Serial verpufft die gesamte Quarz- und Satellitenpräzision im USB-Frame-Timing.

---

## Hardware- & Firmware-Steckbrief (ohne das Gehäuse zu öffnen)

Mit ein paar lesenden `ubxtool`-Abfragen lässt sich die komplette Hardware-Architektur der vergossenen Maus erstaunlich präzise kartieren:

| Eigenschaft | Wert / Befund |
| :--- | :--- |
| **USB VID:PID** | `1546:01a7` (`u-blox AG - u-blox 7 - GPS/GNSS Receiver`) |
| **USB-Klasse / Strom** | USB Full-Speed, `CDC ACM` (Linux: `/dev/ttyACM0`), max. `100 mA` (real ~30–50 mA), keine USB-Seriennummer |
| **Chip / Hardware-ID** | `hwVersion 00070000` (`UBX-G7020`), **22 Hardware-Tracking-Kanäle** |
| **Firmware** | `swVersion 1.00 (59842)` (**Mask-ROM** *ROM CORE 1.00*, `PROTVER 14.00`) |
| **Unterstützte Systeme** | `GPS`, `SBAS` (z. B. europäisches EGNOS), `GLONASS`, `QZSS` *(nur **entweder** GPS+SBAS **oder** GLONASS, nicht parallel! Kein Galileo, kein BeiDou)* |
| **Interner Oszillator** | Echter **TCXO** mit nur ca. **`-1,6 ppm`** Drift *(~15× präziser als typische Laptop-Mainboard-Quarze)* |
| **Interne Zeitgenauigkeit** | **`tAcc` ~16–35 ns** (GPS) bzw. **~34 ns** (GLONASS) – über USB-Serial real ~65–70 ms Latenz + ±5–10 ms Jitter |
| **Timepulse / 1-PPS** | Intern aktiv (`CFG-TP5`: 1 Hz, 100 ms Puls bei Lock, 50 ns Antennenkabel-Kompensation) inkl. Sawtooth-Korrektur (`UBX-TIM-TP`, `qErr` in ps) |
| **Onboard-Flash** | **~512 KB (4 Mbit) SPI/SQI-Flash** (`UBX-LOG-INFO` → `filestoreCapacity = 487.680 Bytes` ≈ 476 KB) für dauerhafte Config (`CFG-CFG`) und den Datenlogger |
| **Werkseitiges Rollover** | `wknRollover = 1691` (Referenz `2012-06-03`) → springt am **18. Januar 2032** um 1024 Wochen zurück *(im Flash patchbar!)* |
| **Easter Egg (`CFG-RINV`)** | Werkseitiger Inventarstring im ROM: `"Notice: no data saved!"` |
| **Versteckter UART1** | `MON-IO` verrät: `Port 1 (UART1)` sendet permanent Standard-NMEA (9600 Baud) ins Leere (unbestückte Lötpads im Gehäuse) |

### Was auf dem Consumer-ROM (`1.00 (59842)`) freigeschaltet ist – und was nicht

Ein Durchlauf durch die UBX-Kommandos zeigt klar die Grenze zwischen den Consumer-Funktionen (`ACK`) und den teureren Timing-/RTK-Varianten (`NAK`):

* **Freigeschaltet (`ACK`):**
  * Dauerhafte Konfigurationsspeicherung im SPI-Flash (`UBX-CFG-CFG`)
  * Autonomer Flash-Datenlogger (`UBX-LOG-*` & `UBX-CFG-LOGFILTER`) mit Delta-Kompression (~10 Bytes/Wegpunkt → **~45.000–48.000 Wegpunkte**)
  * GPS-Week-Rollover-Anpassung (`UBX-CFG-NAVX5` → `wknRollover`)
  * Pikosekunden-Quantisierungskorrektur (`UBX-TIM-TP` → `qErr`) & Timepulse (`UBX-CFG-TP5`)
  * Bis zu **10 Hz** Messrate (`UBX-CFG-RATE`)
  * Host-basiertes **A-GPS** (`UBX-AID-HUI`, `AID-INI`, `AID-EPH`, `AID-ALM`)
  * Power-Save-Modus (`UBX-CFG-RXM` + `UBX-CFG-PM2`), eigenes Kartendatum (`UBX-CFG-DAT`), HF-/Jamming-Telemetrie (`UBX-MON-HW`, `MON-HW2`, `CFG-ITFM`), Antennen-Schutzschaltung (`CFG-ANT`)
* **Gesperrt oder erst ab neueren Generationen (`NAK`):**
  * RTK-Rohdaten (`UBX-RXM-RAW`, `UBX-RXM-SFRB`, `UBX-TRK-MEAS`)
  * Timing-Survey-In (`UBX-CFG-TMODE2`)
  * `usePPP` (Precise Point Positioning) & *AssistNow Autonomous* (`aopCfg`)
  * Erst ab u-blox 8/M8: Galileo, BeiDou, Odometer (`CFG-ODO`), Geofencing (`CFG-GEOFENCE`), `CFG-DOSC`/`CFG-SMGR`

---

## Voraussetzungen & Diagnose unter Linux

### 1. `gpsd` und `ubxtool` installieren

* **Arch Linux:** `sudo pacman -S gpsd`
* **Debian / Ubuntu:** `sudo apt install gpsd gpsd-clients`

Danach kurz prüfen, ob die Maus erkannt wird und `gpsd` sie übernommen hat:

```bash
lsusb -d 1546:01a7
systemctl status gpsd.socket gpsd.service
```

> **Zwei wichtige `ubxtool`-Eigenheiten bei u-blox 7:**
> 1. Immer **`-P 14.00`** mitgeben, damit `ubxtool` das exakte Protokollformat der Firmware `1.00 (59842)` spricht.
> 2. `ubxtool` führt `-p`-Polls im selben Aufruf oft **vor** `-c`-Kommandos aus. Wer nach einer Änderung das Ergebnis kontrollieren will, sollte den `-p`-Poll daher immer als separaten Befehl danach absetzen.

### 2. Read-Only-Diagnosebefehle

Mit diesem Set kannst du deinen eigenen Empfänger komplett gefahrlos (rein lesend) durchleuchten:

```bash
# USB-Deskriptor & gemeldete Stromaufnahme
lsusb -v -d 1546:01a7

# Firmware-, Hardware- und Protokollversion
ubxtool -P 14.00 -p MON-VER

# HF-Gesundheit, Jamming-Indikator, AGC, I/Q-Mischer, I/O-Ports (inkl. verstecktem UART1)
ubxtool -P 14.00 -p MON-HW -p MON-HW2 -p MON-IO

# TCXO-Drift (clkD in ns/s = ppb), Zeitgenauigkeit (tAcc in ns), Schaltsekunden (leapS), Warmstartzeit (ttff)
ubxtool -P 14.00 -p NAV-CLOCK -p NAV-TIMEGPS -p NAV-TIMEUTC -p NAV-STATUS

# 1-PPS Timepulse & Pikosekunden-Sawtooth-Korrektur (qErr in ps)
ubxtool -P 14.00 -p CFG-TP5 -p TIM-TP

# Aktuelle Konfiguration inkl. Rollover-Woche (wknRollover), Messrate & Flash-Kapazität
ubxtool -P 14.00 -p CFG-NAVX5 -p CFG-NAV5 -p CFG-GNSS -p CFG-RATE -p CFG-LOGFILTER -p LOG-INFO

# A-GPS Health/UTC/Ionosphärenparameter & ROM-Easter-Egg
ubxtool -P 14.00 -p AID-HUI -p CFG-RINV

# Live-Ansicht im Terminal
cgps
gpsmon
```

### Echte Beispiel-Ausgaben aus dem Labor (Standortdaten entfernt)

Besonders spannend waren bei meiner GPS-Maus diese Live-Werte:

```text
UBX-MON-VER:
  swVersion 1.00 (59842)
  hwVersion 00070000
  extension PROTVER 14.00
  extension GPS;SBAS;GLO;QZSS

UBX-MON-IO:
  Port: 1 (UART1)
   rxBytes 0 txBytes 978348 parityErrs 0 framingErrs 0
  Port: 3 (USB)
   rxBytes 1130 txBytes 141937 parityErrs 0 framingErrs 0

UBX-NAV-CLOCK:
  iTOW 594784000 clkB -188227 clkD -1651 tAcc 19 fAcc 1377

UBX-TIM-TP:
  towMS 594514000 towSubMS 0 qErr 5079 week 2448
  flags x02 refInfo x00

UBX-MON-HW:
  noisePerMS 98 agcCnt 3723 aStatus 2 aPower 1 jamInd 4

UBX-CFG-RINV:
 flags x0 () data:
     78 111 116 105  99 101  58  32
    110 111  32 100  97 116  97  32
    115  97 118 101 100  33   0
```

Ein paar Highlights daraus:
* **`UART1`** hat allein seit dem Anstecken **978.348 Bytes** (knapp 1 MB) NMEA-Text ins Nichts gesendet – der Chip weiß nicht, dass auf der Platine gar kein serielles Kabel daran hängt.
* **`clkD -1651`** entspricht einer Frequenzabweichung von **`-1,651 ppm`** – ein sauberer TCXO-Wert. Gleichzeitig liegt **`tAcc` bei 19 ns** und **`qErr` bei 5.079 ps** (5,08 ns Quantisierungsfehler des 1-PPS-Pulses).
* **`jamInd 4`** (von 255) bestätigt ein nahezu störungsfreies 1,575-GHz-Band.
* Die Dezimal-Bytes in **`UBX-CFG-RINV`** ergeben als ASCII-Text das kleine u-blox-Easter-Egg: `"Notice: no data saved!"`.

---

## Speicherarchitektur: Warum ROM, Flash und BBR unterschiedliche Rollen spielen

Bevor wir irgendetwas dauerhaft in den Empfänger schreiben, lohnt sich ein Blick auf die vier Speicherebenen des u-blox 7 – sie erklären sowohl den Rollover-Fix als auch die Eigenheit bei den Schaltsekunden:

```goat
.-----------------------------------------------------------------------.
| 1. MASK-ROM (fest eingebrannt, 2012)                                  |
|    Werkseinstellungen: wknRollover = 1691, utcLS = 16, Logger aus     |
'-----------------------------------+-----------------------------------'
                                    | (Boot-Fallback)
                                    v
.-----------------------------------------------------------------------.
| 2. SPI-FLASH (~476 KB, dauerhaft ohne Strom)                          |
|    - Selektive Config-Sektionen via UBX-CFG-CFG (navConf, logConf...) |
|    - Ringpuffer des autonomen GPS-Datenloggers (UBX-LOG-*)            |
'-----------------------------------+-----------------------------------'
                                    | (lädt gespeicherte Sektionen)
                                    v
.-----------------------------------------------------------------------.
| 3. BBR (Battery-Backed RAM, gepuffert per Knopfakku/Supercap)         |
|    - Almanach & Ephemeriden (Warmstart)                               |
|    - Aktuelle Schaltsekunden (utcLS = 18, NICHT im Flash speicherbar!)|
'-----------------------------------+-----------------------------------'
                                    |
                                    v
.-----------------------------------------------------------------------.
| 4. RAM (flüchtige Laufzeitkonfiguration)                              |
|    - Alle temporären UBX-Befehle & gpsd-Port-Einstellungen            |
'-----------------------------------------------------------------------'
```

---

## GPS-Week-Rollover-Fix dauerhaft im Flash

### Warum der Empfänger sonst 2032 in der Vergangenheit aufwacht

Das klassische GPS-L1-C/A-Signal überträgt die Wochennummer seit der GPS-Epoche (**6. Januar 1980**) nur als **10-Bit-Zahl (`0`–`1023`)**. Alle **1024 Wochen (~19,63 Jahre)** springt dieser Zähler wieder auf `0`.

Damit ein Empfänger weiß, in welchem 1024-Wochen-Zyklus er sich befindet, speichert die Firmware eine Referenzwoche (`wknRollover`). Jede empfangene 10-Bit-Woche wird so aufgelöst, dass das Ergebnis im Fenster `[wknRollover, wknRollover + 1023]` liegt. Das 2012er Mask-ROM nutzt ab Werk **`wknRollover = 1691`** (Startdatum `2012-06-03`). Spätestens am **18. Januar 2032** läuft dieses Fenster über – die Maus springt dann plötzlich zurück ins Jahr 2012.

Wenn dein Stick über den SPI-Flash verfügt, lässt sich `wknRollover` in `UBX-CFG-NAVX5` **dauerhaft anheben**. Danach liefert der Empfänger **auch stromlos, nach jahrelanger Lagerung und an jedem System ohne `gpsd`** weitere 19,6 Jahre lang das richtige Datum!

> **Hinweis zur Tagesaktualität:** Alle Befehle und Werte in diesem Kapitel sind bereits für die aktuelle GPS-Woche **<span data-ubx="wkn">2448</span>** (Hex <code><span data-ubx="hex">0x0990</span></code>, Little Endian <code><span data-ubx="le">0x90,0x09</span></code>, gültig bis **<span data-ubx="rollover">22. Juli 2046</span>**) vorbereitet. Falls JavaScript in deinem Browser aktiv ist, wurden die Bytes automatisch auf das heutige Datum (**<span data-ubx="today">12. Dezember 2026</span>**) angepasst – ohne JavaScript (z. B. im RSS-Reader) greift der getestete Fallback auf Woche `2448`.

### Die Anatomie der Rohbytes (`UBX-CFG-NAVX5`)

Ich möchte keine undurchsichtigen Hex-Würmer zum blinden Abtippen in den Raum werfen. So setzt sich das 40-Byte-Payload von `UBX-CFG-NAVX5` (`Class 0x06`, `ID 0x23`) unter `PROTVER 14.00` zusammen:

| Payload-Offset | Typ | Wert | Bedeutung |
| :--- | :--- | :--- | :--- |
| Header (`-c`) | `U1, U1` | `0x06,0x23` | Nachrichtenklasse `CFG` (`0x06`), ID `NAVX5` (`0x23`) |
| Byte `0`–`1` | `U2` | `0x00,0x00` | `version = 0` |
| **Byte `2`–`3`** | **`X2`** | **`0x00,0x02`** | **`mask1 = 0x0200` (Bit 9 `wknRoll`)** – ändert **ausschließlich** `wknRollover` und lässt alle anderen 38 Bytes unberührt! |
| Byte `4`–`17` | `...` | `14 × 0x00` | `mask2`, `reserved`, `minSVs`, `maxSVs`, … (wegen `mask1` ignoriert) |
| **Byte `18`–`19`** | **`U2`** | **<code><span data-ubx="le">0x90,0x09</span></code>** | **<code>wknRollover = <span data-ubx="wkn">2448</span></code>** in **Little Endian** (Low-Byte zuerst, dann High-Byte) |
| Byte `20`–`39` | `...` | `20 × 0x00` | Restliche Felder (`usePPP`, `aopCfg`, `reserved` – wegen `mask1` ignoriert) |

Der Trick liegt also in **`mask1 = 0x0200`** (Little Endian `0x00,0x02`): Weil nur Bit 9 gesetzt ist, ignoriert die u-blox-Firmware alle übrigen Null-Bytes im Paket und überschreibt keine kalibrierten Werkswerte wie `minSVs`, `maxSVs` oder `minCNO`.

Wer die aktuelle GPS-Woche unabhängig vom Browser lokal nachrechnen möchte, kann das in Python prüfen:

```bash
python3 -c '
import datetime
today = datetime.date.today()
epoch = datetime.date(1980, 1, 6)
wkn = (today - epoch).days // 7
lo, hi = wkn & 0xff, (wkn >> 8) & 0xff
rollover = epoch + datetime.timedelta(weeks=wkn + 1024)
print(f"GPS-Woche: {wkn} (0x{wkn:04x}, Little Endian: 0x{lo:02x},0x{hi:02x}) -> gültig bis {rollover}")
'
```

### Schritt 1: Flash-Existenz und aktuellen Wert prüfen

```bash
ubxtool -P 14.00 -p LOG-INFO -p CFG-NAVX5
```

Prüfe zwei Dinge in der Ausgabe:
* In `UBX-LOG-INFO` muss **`filestoreCapacity > 0`** stehen (bei meinem Modell `487680`). Nur dann ist ein Flash-Chip bestückt, der die Änderung dauerhaft behält.
* In `UBX-CFG-NAVX5` steht im Auslieferungszustand `wknRollover 1691`.

### Schritt 2: `wknRollover` auf Woche <span data-ubx="wkn">2448</span> setzen

<div data-ubx-cmd="navx5">

```bash
ubxtool -P 14.00 -c 0x06,0x23,0x00,0x00,0x00,0x02,0x00,0x00,0x00,0x00,0x00,0x00,0x00,0x00,0x00,0x00,0x00,0x00,0x00,0x00,0x90,0x09,0x00,0x00,0x00,0x00,0x00,0x00,0x00,0x00,0x00,0x00,0x00,0x00,0x00,0x00,0x00,0x00,0x00,0x00,0x00,0x00
```

</div>

Erwartete Antwort: `ACK to CFG-NAVX5 (x06:x23)`.

### Schritt 3: Gezielt **nur** `navConf` im Flash + BBR speichern

> **Wichtige Falle:** Benutze **nicht** blind `ubxtool -p SAVE`, während `gpsd` läuft! `gpsd` schaltet beim Start temporär die **Nachrichtenraten (`msgConf`)** auf UBX-Binärmeldungen um. Ein pauschales `SAVE` würde diese temporären Nachrichtenfilter mit in den Flash brennen, sodass der Stick an anderen Systemen (die Standard-NMEA erwarten) plötzlich keine gewohnten NMEA-Sätze mehr liefert.

Mit **`UBX-CFG-CFG` (`0x06 0x09`)** lässt sich per Bitmaske ganz gezielt **nur** die Sektion **`navConf` (`0x0008`)** speichern. Das Payload besteht aus drei 32-Bit-Masken (`clearMask`, `saveMask`, `loadMask` – je 4 Bytes Little Endian) plus einem `deviceMask`-Byte (`0x01` = BBR, `0x02` = Flash, `0x03` = BBR + Flash):

```bash
# clearMask=0x00000000 | saveMask=0x00000008 (navConf) | loadMask=0x00000000 | deviceMask=0x03 (BBR+Flash)
ubxtool -P 14.00 -c 0x06,0x09,0x00,0x00,0x00,0x00,0x08,0x00,0x00,0x00,0x00,0x00,0x00,0x00,0x03
```

Erwartete Antwort: `ACK to CFG-CFG (x06:x09)`.

### Schritt 4: Flash-Persistenz verifizieren (ohne Abstecken!)

Statt darauf zu hoffen, dass es wirklich im Flash gelandet ist, können wir den Beweis sofort im laufenden Betrieb antreten: Wir setzen `wknRollover` im RAM testweise wieder zurück auf die alte Werkswoche `1691` (`0x9b,0x06`), laden dann `navConf` explizit **nur aus dem Flash** (`deviceMask = 0x02`, nicht BBR!) und lesen `CFG-NAVX5` neu aus:

<div data-ubx-cmd="verify">

```bash
# 1) RAM testweise zurück auf Werkseinstellung 1691 (0x069b -> LE 0x9b,0x06) setzen
ubxtool -P 14.00 -c 0x06,0x23,0x00,0x00,0x00,0x02,0x00,0x00,0x00,0x00,0x00,0x00,0x00,0x00,0x00,0x00,0x00,0x00,0x00,0x00,0x9b,0x06,0x00,0x00,0x00,0x00,0x00,0x00,0x00,0x00,0x00,0x00,0x00,0x00,0x00,0x00,0x00,0x00,0x00,0x00,0x00,0x00

# 2) Nur navConf (0x0008) explizit aus dem Flash (deviceMask=0x02) neu laden
ubxtool -P 14.00 -c 0x06,0x09,0x00,0x00,0x00,0x00,0x00,0x00,0x00,0x00,0x08,0x00,0x00,0x00,0x02

# 3) Prüfen – in UBX-CFG-NAVX5 muss jetzt wieder "wknRollover 2448" stehen!
ubxtool -P 14.00 -p CFG-NAVX5 -p NAV-TIMEUTC
```

</div>

Steht dort wieder **<code>wknRollover <span data-ubx="wkn">2448</span></code>** und das korrekte Datum in `UBX-NAV-TIMEUTC`, ist der Fix bombensicher im SPI-Flash angekommen – gültig bis **<span data-ubx="rollover">22. Juli 2046</span>**.

### Rollback auf Werkseinstellung (`1691`)

Falls du `navConf` irgendwann wieder aus BBR und Flash löschen und auf ROM-Default zurücksetzen möchtest:

```bash
# clearMask=0x0008 | saveMask=0x0000 | loadMask=0x0008 | deviceMask=0x03
ubxtool -P 14.00 -c 0x06,0x09,0x08,0x00,0x00,0x00,0x00,0x00,0x00,0x00,0x08,0x00,0x00,0x00,0x03
```

---

## Schaltsekunden (`16` vs. `18` s) & Gesundheitstest für die BBR-Pufferzelle

Ein kleiner Haken bleibt beim 2012er Mask-ROM auch nach dem Rollover-Fix:

* GPS-Zeit läuft ohne Schaltsekunden; UTC hinkt ihr aktuell um **18 Sekunden** hinterher. Das ROM von 2012 kennt ab Werk aber erst **16 Schaltsekunden** (bis 2012 kamen zwei weitere – 2015 und 2016 – hinzu).
* **`utcLS` lässt sich nicht per `CFG-CFG` im Flash speichern**, sondern liegt ausschließlich im **BBR (Battery-Backed RAM)**.
* Nach einem echten Kaltstart mit entleerter Pufferzelle liegt die NMEA-UTC-Zeit daher zunächst um exakt **2,000 Sekunden** daneben – maximal **12,5 Minuten** lang, bis der Empfänger aus dem GPS-Navigationssignal (Subframe 4, Page 18) den aktuellen Almanach inklusive `utcLS = 18` empfangen hat.
* Am Linux-PC mit `gpsd` merkst du davon im UBX-Modus meist nichts (alternativ kann ein Host per `UBX-AID-HUI` sofort `utcLS = 18` einspeisen).

**Bonus – indirekter Batterietest für das versiegelte Gehäuse:**
Da ich die IPX6-Maus nicht öffnen kann, lässt sich die kleine BBR-Pufferzelle (Supercap oder Knopfakku auf der Platine) clever indirekt testen: Stecke die Maus nach einem Fix über Nacht ab, schließe sie am nächsten Tag wieder an und führe sofort aus:

```bash
ubxtool -P 14.00 -p NAV-TIMEGPS -p NAV-STATUS
```

Ist **`leapS 18`** sofort mit **`valid x7`** da und bleibt **`ttff`** (Time to First Fix) im Bereich weniger Sekunden, hält die interne Pufferzelle noch sauber die Spannung.

---

## Interne CPU-Last & Jitter reduzieren: Ungenutzten `UART1` & 1-PPS dauerhaft abschalten

Nachdem `UBX-MON-IO` und `UBX-CFG-TP5` gezeigt haben, was im versiegelten IPX6-Gehäuse sinnlos nebenherläuft, lag der nächste Schritt auf der Hand: **Alles Unnötige dauerhaft im Flash abschalten**, um den internen Basisband-Prozessor zu entlasten und unnötigen Jitter sowie Schaltflanken zu reduzieren:

* **`UART1` (`PortID 1`):** Formatiert und taktet ab Werk permanent ~400 Bytes/s Standard-NMEA bei 9600 Baud ins Leere – Abschalten spart der internen CPU dauerhaft Arbeit (~1–2 mA weniger Last, weniger interne Interrupts/Buffer-Arbeit).
* **`TIMEPULSE 0` (1-PPS):** Erzeugt ab Werk permanent 1-Hz-Pulse (100 ms bei Fix) auf einer unbeschalteten Leiterbahn ohne LED oder herausgeführten Pin – Abschalten vermeidet unnötige Schaltflanken (Stromersparnis wenige Mikroampere) und ist jederzeit spurlos umkehrbar.

### Referenz: `UBX-CFG-CFG` (`0x06 0x09`) Bitmasken (wichtige Falle bei `CFG-TP5`!)

Für alle dauerhaften Flash-Änderungen lohnt sich ein genauer Blick auf die Bitmasken von `UBX-CFG-CFG`. Zwei klassische Stolperfallen beim u-blox 7: **`UBX-CFG-TP5` gehört nicht zu `navConf`, sondern zu `rxmConf` (Bit 4 = `0x0010`)**, und Bit 10 ist `antConf`, nicht `logConf`!

| Bit | Hex (32-Bit) | Little-Endian-Bytes | Sektion & zugehörige UBX-Nachrichten |
| ---: | :--- | :--- | :--- |
| **0** | **`0x0001`** | **`0x01,0x00,0x00,0x00`** | **`ioPort`** (`UBX-CFG-PRT` – z. B. ungenutzter `UART1`) |
| 1 | `0x0002` | `0x02,0x00,0x00,0x00` | `msgConf` (Nachrichtenraten – *von `gpsd` verändert, nicht blind speichern!*) |
| 2 | `0x0004` | `0x04,0x00,0x00,0x00` | `infMsg` |
| **3** | **`0x0008`** | **`0x08,0x00,0x00,0x00`** | **`navConf`** (`CFG-NAV5`, `CFG-NAVX5` / `wknRollover`) |
| **4** | **`0x0010`** | **`0x10,0x00,0x00,0x00`** | **`rxmConf`** (`UBX-CFG-TP5` / 1-PPS Timepulse, Power-Save) |
| 9 | `0x0200` | `0x00,0x02,0x00,0x00` | `rinvConf` |
| 10 | `0x0400` | `0x00,0x04,0x00,0x00` | `antConf` *(Achtung: nicht `logConf`!)* |
| **11** | **`0x0800`** | **`0x00,0x08,0x00,0x00`** | **`logConf`** (`UBX-CFG-LOGFILTER` – Flash-Datenlogger) |

Weil wir immer nur exakt das jeweilige eine Bit setzen, bleiben alle anderen bereits gespeicherten Flash-Sektionen (z. B. unser `wknRollover`-Fix) komplett unberührt.

### Teil A: `TIMEPULSE 0` (1-PPS) dauerhaft im Flash abschalten

```bash
# 1) Aktuellen Status prüfen (ab Werk: Bit 0 gesetzt -> ungerade Hex-Zahl, z. B. flags xf7)
ubxtool -P 14.00 -p CFG-TP5

# 2) TIMEPULSE 0 im RAM deaktivieren (erwartet: ACK to CFG-TP5)
ubxtool -P 14.00 -d PPS

# 3) Prüfen: Bit 0 muss jetzt 0 sein -> gerade Hex-Zahl (z. B. flags x76)
ubxtool -P 14.00 -p CFG-TP5

# 4) Gezielt nur rxmConf (Bit 4 = 0x0010) in BBR+Flash (0x03) speichern
ubxtool -P 14.00 -c 0x06,0x09,0x00,0x00,0x00,0x00,0x10,0x00,0x00,0x00,0x00,0x00,0x00,0x00,0x03
```

**Flash-Persistenz ohne Abstecken verifizieren:**

```bash
# 1) Timepulse im RAM testweise wieder einschalten (flags wird wieder ungerade, z. B. x77)
ubxtool -P 14.00 -e PPS
ubxtool -P 14.00 -p CFG-TP5

# 2) Nur rxmConf (0x0010) explizit aus dem Flash (deviceMask=0x02) neu laden
ubxtool -P 14.00 -c 0x06,0x09,0x00,0x00,0x00,0x00,0x00,0x00,0x00,0x00,0x10,0x00,0x00,0x00,0x02

# 3) Gegenprüfung: flags ist wieder x76 (PPS aus), wknRollover bleibt unverändert
ubxtool -P 14.00 -p CFG-TP5 -p CFG-NAVX5
```

**Rollback für `TIMEPULSE 0`** (stellt `flags xf7` wieder her, ohne `navConf` anzufassen):

```bash
ubxtool -P 14.00 -c 0x06,0x09,0x10,0x00,0x00,0x00,0x00,0x00,0x00,0x00,0x10,0x00,0x00,0x00,0x03
ubxtool -P 14.00 -p CFG-TP5
```

### Teil B: Ungenutzten `UART1` dauerhaft im Flash abschalten (`UBX-CFG-PRT`)

#### Schritt 1: Sicherheitscheck für `UART1` und `USB`

Bevor wir `ioPort` (`0x0001`) speichern, prüfen wir beide Ports – entscheidend ist, dass **`PortID 3 (USB)`** weiterhin `UBX` **und** `NMEA` aktiv hat (`gpsd` fasst `ioPort` nämlich nicht an):

```bash
ubxtool -P 14.00 -p CFG-PRT,1 -p CFG-PRT,3
```

Erwartet vor der Änderung:
* **`PortID 1 (UART1)`:** `mode 0x8c0`, `baudRate 9600`, `inProtoMask 0x7`, `outProtoMask 0x3`
* **`PortID 3 (USB)`:** `inProtoMask 0x27`, `outProtoMask 0x23` (`UBX NMEA RTCM3` – bleibt unangetastet!)

#### Die Anatomie der Rohbytes (`UBX-CFG-PRT`)

Das 20-Byte-Payload von `UBX-CFG-PRT` (`Class 0x06`, `ID 0x00`) für einen UART-Port:

| Payload-Offset | Typ | Wert | Bedeutung |
| :--- | :--- | :--- | :--- |
| Header (`-c`) | `U1, U1` | `0x06,0x00` | `CFG-PRT` |
| Byte `0` | `U1` | `0x01` | `portID = 1` (`UART1`, **nicht** `3` = USB!) |
| Byte `1`–`3` | `...` | `0x00,0x00,0x00` | `reserved0`, `txReady = 0` |
| Byte `4`–`7` | `X4` (LE) | `0xc0,0x08,0x00,0x00` | `mode = 0x08c0` (Standard 8N1) |
| Byte `8`–`11` | `U4` (LE) | `0x80,0x25,0x00,0x00` | `baudRate = 9600` (`0x00002580`) |
| **Byte `12`–`13`** | **`X2` (LE)** | **`0x00,0x00`** | **`inProtoMask = 0x0000`** (alle Eingangsprotokolle aus) |
| **Byte `14`–`15`** | **`X2` (LE)** | **`0x00,0x00`** | **`outProtoMask = 0x0000`** (alle Ausgangsprotokolle aus!) |
| Byte `16`–`19` | `...` | `0x00,0x00,0x00,0x00` | `flags`, `reserved5` |

#### Schritt 2 & 3: `UART1` deaktivieren und nur `ioPort` (`0x0001`) im Flash speichern

```bash
# 1) UART1 im RAM abschalten (inProtoMask=0, outProtoMask=0)
ubxtool -P 14.00 -c 0x06,0x00,0x01,0x00,0x00,0x00,0xc0,0x08,0x00,0x00,0x80,0x25,0x00,0x00,0x00,0x00,0x00,0x00,0x00,0x00,0x00,0x00

# 2) Prüfen: UART1 zeigt inProtoMask 0x0 / outProtoMask 0x0, USB bleibt 0x27 / 0x23
ubxtool -P 14.00 -p CFG-PRT,1 -p CFG-PRT,3

# 3) Gezielt nur ioPort (Bit 0 = 0x0001) in BBR+Flash (0x03) speichern
ubxtool -P 14.00 -c 0x06,0x09,0x00,0x00,0x00,0x00,0x01,0x00,0x00,0x00,0x00,0x00,0x00,0x00,0x03
```

#### Schritt 4: Doppelte Verifikation (Flash-Reload + `MON-IO`-Freeze-Nachweis)

<div data-ubx-cmd="verify">

```bash
# A) Flash-Persistenz prüfen (ohne Abstecken):
# 1) UART1 im RAM testweise wieder einschalten (inProtoMask=0x07, outProtoMask=0x03)
ubxtool -P 14.00 -c 0x06,0x00,0x01,0x00,0x00,0x00,0xc0,0x08,0x00,0x00,0x80,0x25,0x00,0x00,0x07,0x00,0x03,0x00,0x00,0x00,0x00,0x00

# 2) Nur ioPort (0x0001) explizit aus dem Flash (deviceMask=0x02) neu laden
ubxtool -P 14.00 -c 0x06,0x09,0x00,0x00,0x00,0x00,0x00,0x00,0x00,0x00,0x01,0x00,0x00,0x00,0x02

# 3) Alle drei Flash-Anpassungen zusammen gegenprüfen:
#    - CFG-PRT,1: inProtoMask 0x0, outProtoMask 0x0 (UART1 aus)
#    - CFG-TP5:   flags x76 (TIMEPULSE 0 aus)
#    - CFG-NAVX5: wknRollover 2448
ubxtool -P 14.00 -p CFG-PRT,1 -p CFG-TP5 -p CFG-NAVX5
```

</div>

Und der Live-Beweis über **`UBX-MON-IO`** – zweimal im Abstand von ein paar Sekunden aufgerufen:

```bash
ubxtool -P 14.00 -p MON-IO -w 3 | grep -A 2 -E "Port: 1 \(UART1\)|Port: 3 \(USB\)"
ubxtool -P 14.00 -p MON-IO -w 2 | grep -A 2 -E "Port: 1 \(UART1\)|Port: 3 \(USB\)"
```

Der Zähler `txBytes` auf **`Port: 1 (UART1)` steht ab sofort wie festgenagelt (+0 Bytes)**, während `Port: 3 (USB)` ganz normal weiterarbeitet.

**Rollback für `UART1`** (setzt nur `ioPort` zurück; `navConf` und `rxmConf` bleiben erhalten):

```bash
ubxtool -P 14.00 -c 0x06,0x09,0x01,0x00,0x00,0x00,0x00,0x00,0x00,0x00,0x01,0x00,0x00,0x00,0x03
ubxtool -P 14.00 -p CFG-PRT,1
```

---

## Autonomer Flash-Datenlogger: Die USB-Maus als Stand-alone-Tracker

Die eigentliche Überraschung für die Praxis war `UBX-LOG-INFO`: Der Empfänger hat **487.680 Bytes (~476 KB)** nutzbaren SPI-Flash an Bord und unterstützt das komplette u-blox-Logging-Subsystem (`UBX-LOG-*` + `UBX-CFG-LOGFILTER`).

Das Beste daran: Die Firmware nutzt eine **Delta-Kompression** im Ringpuffer. In meinem Live-Test belegten **667 3D-Fixes gerade einmal 6.743 Bytes** – also **~10,1 Bytes pro Wegpunkt**! Damit passen grob **45.000 bis 48.000 Wegpunkte** in den kleinen Chip:

| Aufzeichnungs-Strategie | Typ. Takt | Geschätzte Laufzeit im 476-KB-Flash |
| :--- | :--- | :--- |
| **Hohe Detailtiefe** (z. B. Radtour / Stadt) | alle **5 Sekunden** | ca. **2,7 Tage** (~65 Stunden) |
| **Mehrtages-Tour / Wandern** | alle **15 Sekunden** | ca. **8 Tage** |
| **Langzeit-Log** | alle **30 Sekunden** | ca. **16 Tage** |
| **Bewegungsbasiert** (z. B. alle 25 m, max. 60 s Pause) | dynamisch | **mehrere Wochen** bei Standzeiten |

> **Praxis-Hinweis zu Powerbanks:** Die GPS-Maus zieht im Betrieb nur etwa **30–50 mA**. Viele moderne Powerbanks schalten sich bei so geringer Last nach 30–60 Sekunden automatisch ab. Nutze für den mobilen Betrieb entweder eine Powerbank mit aktivierbarem **Low-Current-/Schwachlast-Modus**, einen Auto-USB-Port oder ein schlichtes USB-Steckernetzteil.

### Byte-Anatomie von `UBX-CFG-LOGFILTER` (`0x06 0x47`)

Um das Aufzeichnungsintervall oder eine Distanzschwelle selbst anzupassen, musst du nur die **12 Payload-Bytes** von `CFG-LOGFILTER` kennen:

| Payload-Offset | Typ | Feld | Bedeutung |
| :--- | :--- | :--- | :--- |
| Byte `0` | `U1` | `version` | Immer `0x01` |
| Byte `1` | `X1` | `flags` | Bit 0 (`0x01`) = `recordEnabled`, Bit 2 (`0x04`) = `applyAllFilterSettings` → **`0x05`** aktiviert Aufnahme + neue Filter; **`0x00`** pausiert nur im RAM ohne Filter zu ändern |
| Byte `2`–`3` | `U2` (LE) | `minInterval` | Mindestabstand zwischen zwei Punkten in Sekunden (`0` = aus) |
| Byte `4`–`5` | `U2` (LE) | `timeThreshold` | Spätestens nach *N* Sekunden wieder loggen (`0` = aus) |
| Byte `6`–`7` | `U2` (LE) | `speedThreshold` | Mindestgeschwindigkeit in m/s (`0` = aus) |
| Byte `8`–`11` | `U4` (LE) | `positionThreshold` | Mindestdistanz in Metern seit dem letzten Punkt (`0` = aus) |

Drei fertige, live getestete Presets für Schritt 2 unten:

* **Alle 5 Sekunden** (`min=5s`, `time=5s`):
  `0x06,0x47,0x01,0x05,0x05,0x00,0x05,0x00,0x00,0x00,0x00,0x00,0x00,0x00`
* **Alle 15 Sekunden** (`min=15s`, `time=15s`):
  `0x06,0x47,0x01,0x05,0x0f,0x00,0x0f,0x00,0x00,0x00,0x00,0x00,0x00,0x00`
* **Bewegungsbasiert: alle 25 m** (`min=5s`, `time=60s`, `pos=25m = 0x19`):
  `0x06,0x47,0x01,0x05,0x05,0x00,0x3c,0x00,0x00,0x00,0x19,0x00,0x00,0x00`

### Schritt 1: Logger scharfstellen (dauerhaft im Flash)

```bash
# 1) Eventuell altes Log löschen & neue Ringpuffer-Logdatei (~300 KB) anlegen
ubxtool -P 14.00 -p LOG-ERASE
ubxtool -P 14.00 -p LOG-CREATE

# 2) CFG-LOGFILTER setzen (hier: alle 5 Sekunden; alternativ eines der obigen Presets nutzen)
ubxtool -P 14.00 -c 0x06,0x47,0x01,0x05,0x05,0x00,0x05,0x00,0x00,0x00,0x00,0x00,0x00,0x00

# 3) Nur logConf (Bit 11 = 0x0800) in BBR+Flash (0x03) speichern – überlebt Stromverlust!
ubxtool -P 14.00 -c 0x06,0x09,0x00,0x00,0x00,0x00,0x00,0x08,0x00,0x00,0x00,0x00,0x00,0x00,0x03

# 4) Optional: Text-Marker direkt in den Flash schreiben (klappt nur bei aktivem Recording!)
ubxtool -P 14.00 -p "LOG-STRING,Start-Tour"

# 5) Status prüfen (status x28 = Ringpuffer + Recording aktiv)
ubxtool -P 14.00 -p CFG-LOGFILTER -p LOG-INFO
```

Sobald `status x28` erscheint, kannst du die Maus abziehen und an eine Powerbank hängen – sie zeichnet ab dem ersten Fix völlig selbstständig auf.

### Schritt 2: Log auslesen und als GPX 1.1 exportieren

> **Wichtig:** Vor jedem `LOG-RETRIEVE` **muss** die Aufzeichnung zumindest im RAM pausiert werden (`flags = 0x00`), sonst ignoriert der Chip alle Leseanfragen!

Für einen schnellen manuellen Blick in den Flash:

```bash
# 1) Recording im RAM pausieren (Flash-Konfiguration und Filter bleiben unberührt)
ubxtool -P 14.00 -c 0x06,0x47,0x01,0x00,0x00,0x00,0x00,0x00,0x00,0x00,0x00,0x00,0x00,0x00

# 2) Füllstand und Anzahl der Einträge (entryCount) prüfen
ubxtool -P 14.00 -p LOG-INFO

# 3) Erste 10 Einträge anzeigen (Startindex 0, Anzahl 10)
ubxtool -P 14.00 -p LOG-RETRIEVE,0,10
```

Für den kompletten Export inklusive sauberer Übernahme von **`LOG-STRING`-Textmarkern als GPX-Wegpunkte (`<wpt>`)** habe ich dieses Python-Skript gegen die Hardware getestet. Einfach als `ubx_to_gpx.py` speichern und mit `python3 ubx_to_gpx.py meine_tour.gpx` ausführen:

```python
#!/usr/bin/env python3
"""Exportiert alle Flash-Log-Eintraege (Positionen + LOG-STRING-Marker) eines u-blox 7 als GPX 1.1."""
import re
import subprocess
import sys
from xml.sax.saxutils import escape

out_file = sys.argv[1] if len(sys.argv) > 1 else "track.gpx"

# 1) Aufzeichnung im RAM pausieren (flags=0x00 laesst Filterwerte unberuehrt)
subprocess.run(
    ["ubxtool", "-P", "14.00", "-c",
     "0x06,0x47,0x01,0x00,0x00,0x00,0x00,0x00,0x00,0x00,0x00,0x00,0x00,0x00", "-w", "1"],
    stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL
)

# 2) Anzahl der Eintraege (entryCount) aus LOG-INFO lesen
info = subprocess.run(
    ["ubxtool", "-P", "14.00", "-p", "LOG-INFO", "-w", "2"],
    capture_output=True, text=True
).stdout
m_cnt = re.search(r"entryCount\s+(\d+)", info)
if not m_cnt or int(m_cnt.group(1)) == 0:
    print("Keine Log-Eintraege im Flash gefunden.")
    sys.exit(0)

total = int(m_cnt.group(1))
print(f"Lese {total} Eintraege aus dem Flash...")

pos_re = re.compile(
    r"UBX-LOG-RETRIEVEPOS:\s+"
    r"entryIndex\s+(\d+)\s+lon\s+(-?\d+)\s+lat\s+(-?\d+)\s+hMSL\s+(-?\d+)\s+hAcc\s+(\d+)\s+"
    r"gSpeed\s+(\d+)\s+heading\s+(-?\d+)\s+version\s+\d+\s+fixType\s+(\d+)\s+"
    r"year\s+(\d+)\s+month\s+(\d+)\s+day\s+(\d+)\s+hour\s+(\d+)\s+min\s+(\d+)\s+sec\s+(\d+)\s+"
    r"reserved1\s+\S+\s+numSV\s+(\d+)",
    re.MULTILINE
)
str_re = re.compile(
    r"UBX-LOG-RETRIEVESTRING:\s+"
    r"entryIndex\s+(\d+)\s+version\s+\d+\s+reserved2\s+\S+\s+"
    r"year\s+(\d+)\s+month\s+(\d+)\s+day\s+(\d+)\s+hour\s+(\d+)\s+min\s+(\d+)\s+sec\s+(\d+)\s+"
    r"reserved2\s+\S+\s+byteCount\s+\d+\s+"
    r'bytes\s+"(.*)"',
    re.MULTILINE
)

positions = {}
markers = {}
batch = 60

for start in range(0, total, batch):
    count = min(batch, total - start)
    for _ in range(2):
        res = subprocess.run(
            ["ubxtool", "-P", "14.00", "-p", f"LOG-RETRIEVE,{start},{count}", "-w", "4"],
            capture_output=True, text=True
        )
        batch_seen = set()
        for m in pos_re.finditer(res.stdout):
            idx = int(m.group(1))
            positions[idx] = {
                "lon": int(m.group(2)) / 1e7,
                "lat": int(m.group(3)) / 1e7,
                "ele": int(m.group(4)) / 1000.0,
                "fixType": int(m.group(8)),
                "time": f"{int(m.group(9)):04d}-{int(m.group(10)):02d}-{int(m.group(11)):02d}T"
                        f"{int(m.group(12)):02d}:{int(m.group(13)):02d}:{int(m.group(14)):02d}Z",
                "numSV": int(m.group(15)),
            }
            batch_seen.add(idx)
        for m in str_re.finditer(res.stdout):
            idx = int(m.group(1))
            markers[idx] = {
                "time": f"{int(m.group(2)):04d}-{int(m.group(3)):02d}-{int(m.group(4)):02d}T"
                        f"{int(m.group(5)):02d}:{int(m.group(6)):02d}:{int(m.group(7)):02d}Z",
                "text": m.group(8),
            }
            batch_seen.add(idx)
        if len(batch_seen) >= count:
            break

pos_idxs = sorted(positions.keys())

with open(out_file, "w", encoding="utf-8") as f:
    f.write('<?xml version="1.0" encoding="UTF-8"?>\n')
    f.write('<gpx version="1.1" creator="u-blox 7 Flash Logger" xmlns="http://www.topografix.com/GPX/1/1">\n')
    if pos_idxs:
        for midx in sorted(markers.keys()):
            mk = markers[midx]
            nearest = min(pos_idxs, key=lambda p: abs(p - midx))
            p = positions[nearest]
            f.write(
                f'  <wpt lat="{p["lat"]:.7f}" lon="{p["lon"]:.7f}">'
                f'<ele>{p["ele"]:.2f}</ele><time>{mk["time"]}</time>'
                f'<name>{escape(mk["text"])}</name></wpt>\n'
            )
    f.write("  <trk><name>u-blox 7 Flash Track</name><trkseg>\n")
    for idx in pos_idxs:
        e = positions[idx]
        fix = {2: "2d", 3: "3d"}.get(e["fixType"], "none")
        f.write(
            f'    <trkpt lat="{e["lat"]:.7f}" lon="{e["lon"]:.7f}">'
            f'<ele>{e["ele"]:.2f}</ele><time>{e["time"]}</time>'
            f'<fix>{fix}</fix><sat>{e["numSV"]}</sat></trkpt>\n'
        )
    f.write("  </trkseg></trk>\n</gpx>\n")

print(f"Fertig: {len(pos_idxs)} Wegpunkte + {len(markers)} Marker nach {out_file} exportiert.")
```

Die fertige `.gpx`-Datei lässt sich anschließend direkt in Tools wie **GPXSee**, **QGIS**, **JOSM** oder **uMap** visualisieren – oder zum Geotaggen von Kamerafotos verwenden.

### Schritt 3: Logger löschen & im Flash wieder deaktivieren

Nach dem Export solltest du den Flash wieder leeren und `logConf` zurücksetzen, damit der Stick nicht bei jedem künftigen Anstecken unbemerkt weiterloggt (der Rollover-Fix in `navConf` bleibt dabei natürlich unangetastet!):

```bash
# 1) Logdatei im Flash löschen
ubxtool -P 14.00 -p LOG-ERASE

# 2) Nur logConf (0x0800) in BBR+Flash zurück auf Werkseinstellung (Recording aus)
ubxtool -P 14.00 -c 0x06,0x09,0x00,0x08,0x00,0x00,0x00,0x00,0x00,0x00,0x00,0x08,0x00,0x00,0x03
```

---

## Bonus-Spielereien im RAM (flüchtig, ohne Flash-Risiko)

Alle folgenden Befehle wirken **nur im RAM** und verschwinden beim Abstecken spurlos – ideal zum Experimentieren:

### Zwischen **GLONASS-only** und **GPS + SBAS** umschalten

Der u-blox 7 kann kein GPS und GLONASS gleichzeitig. Eine nette Stolperfalle: Beim Einschalten von GLONASS muss **SBAS zwingend gleichzeitig deaktiviert** werden, sonst quittiert die Firmware `CFG-GNSS` mit `NAK`.

```bash
# Auf GLONASS-only umschalten (GPS=aus, SBAS=aus, QZSS=aus, GLONASS=an)
ubxtool -P 14.00 -c 0x06,0x3e,0x00,0x16,0x16,0x04,0x00,0x04,0xff,0x00,0x00,0x00,0x00,0x00,0x01,0x01,0x03,0x00,0x00,0x00,0x00,0x00,0x05,0x00,0x03,0x00,0x00,0x00,0x00,0x00,0x06,0x08,0xff,0x00,0x01,0x00,0x00,0x00

# Zurück auf GPS + SBAS + QZSS (Standard)
ubxtool -P 14.00 -c 0x06,0x3e,0x00,0x16,0x16,0x04,0x00,0x04,0xff,0x00,0x01,0x00,0x00,0x00,0x01,0x01,0x03,0x00,0x01,0x00,0x00,0x00,0x05,0x00,0x03,0x00,0x01,0x00,0x00,0x00,0x06,0x08,0xff,0x00,0x00,0x00,0x00,0x00
```

### Messrate auf **10 Hz** hochdrehen (und zurück auf **1 Hz**)

Für schnelle Bewegungen oder Experimente schafft der G7020 bis zu 10 Positionsberechnungen pro Sekunde (`measRate = 100 ms = 0x0064`):

```bash
# 10 Hz (measRate = 100 ms -> Little Endian 0x64,0x00)
ubxtool -P 14.00 -c 0x06,0x08,0x64,0x00,0x01,0x00,0x01,0x00

# Zurück auf 1 Hz (measRate = 1000 ms -> Little Endian 0xe8,0x03)
ubxtool -P 14.00 -c 0x06,0x08,0xe8,0x03,0x01,0x00,0x01,0x00
```

### Dynamikmodell ändern (`CFG-NAV5`)

Liegt die Antenne fest auf dem Fensterbrett, reduziert das Modell **`Stationary`** (`2`) das Positionsrauschen deutlich:

```bash
# 0=Portable, 2=Stationary, 3=Pedestrian, 4=Automotive, 5=Sea, 6=Airborne<1g, 7=Airborne<2g, 8=Airborne<4g
ubxtool -P 14.00 -p MODEL,2
```

### Notbremse: Komplett-Reset auf Werkseinstellungen

Falls man sich komplett verkonfiguriert hat, löscht dieser Befehl alle gespeicherten Flash-Konfigurationen (inkl. Rollover-Fix und Logger-Config!) und lädt das 2012er ROM sauber neu:

```bash
ubxtool -P 14.00 -p RESET
```

---

## Fazit

Für die `chrony`-Validierung war die alte USB-GPS-Maus zwar eine Sackgasse – der Ausflug ins Innere des u-blox 7 hat sich aber trotzdem gelohnt. Ohne das IPX6-Gehäuse jemals aufzubrechen, wissen wir jetzt genau, welches Silizium darin arbeitet, haben den Empfänger sauber über das Rollover-Datum 2032 hinaus bis mindestens **<span data-ubx="rollover">22. Juli 2046</span>** gerettet, den internen Basisband-Prozessor von unnötigem `UART1`- und `1-PPS`-Ballast befreit und nebenbei einen erstaunlich fähigen **autonomen 45.000-Wegpunkte-GPX-Tracker** freigeschaltet, der sonst einfach in einer Schublade verstaubt wäre.

<script>
(function () {
  var epochMs = Date.UTC(1980, 0, 6);
  var now = new Date();
  var todayUtcMs = Date.UTC(now.getUTCFullYear(), now.getUTCMonth(), now.getUTCDate());
  var days = Math.floor((todayUtcMs - epochMs) / 86400000);
  var wkn = Math.floor(days / 7);

  // Sicherheitsgrenze bei verstellter Systemuhr (Fallback bleibt Woche 2448)
  if (!Number.isFinite(wkn) || wkn < 2448 || wkn > 65534) return;

  var lo = (wkn & 0xff).toString(16).padStart(2, "0");
  var hi = ((wkn >> 8) & 0xff).toString(16).padStart(2, "0");
  var hex = "0x" + wkn.toString(16).padStart(4, "0");
  var le = "0x" + lo + ",0x" + hi;

  var fmt = new Intl.DateTimeFormat("de-DE", {
    day: "numeric",
    month: "long",
    year: "numeric",
    timeZone: "UTC"
  });
  var rolloverDate = new Date(epochMs + (wkn + 1024) * 7 * 86400000);
  var values = {
    wkn: String(wkn),
    hex: hex,
    le: le,
    rollover: fmt.format(rolloverDate),
    today: fmt.format(new Date(todayUtcMs))
  };

  document.querySelectorAll("[data-ubx]").forEach(function (el) {
    var key = el.getAttribute("data-ubx");
    if (values[key]) el.textContent = values[key];
  });

  function replaceInTextNodes(root, from, to) {
    var walker = document.createTreeWalker(root, NodeFilter.SHOW_TEXT);
    var node;
    while ((node = walker.nextNode())) {
      if (node.nodeValue.indexOf(from) !== -1) {
        node.nodeValue = node.nodeValue.split(from).join(to);
      }
    }
  }

  document.querySelectorAll('[data-ubx-cmd="navx5"]').forEach(function (box) {
    replaceInTextNodes(box, "0x90,0x09", le);
  });
  document.querySelectorAll('[data-ubx-cmd="verify"]').forEach(function (box) {
    replaceInTextNodes(box, "wknRollover 2448", "wknRollover " + wkn);
  });
})();
</script>
