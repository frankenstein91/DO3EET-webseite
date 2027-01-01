+++
title = "Mein gehärteter 40C3-Laptop mit Arch Linux: Die komplette Nachbauanleitung (LUKS2, Secure Boot, Stealth-Firewall, Offline-KI & Amateurfunk)"
date = "2026-12-21T12:56:42+01:00"
draft = false
toc = false
author = "Frank Tornack"
tags = [
    "40C3",
    "Arch Linux",
    "Linux",
    "Sicherheit",
    "LUKS2",
    "BTRFS",
    "Secure Boot",
    "nftables",
    "Offline-KI",
    "YaCy",
    "MCP",
    "Amateurfunk"
]
description = "Schritt-für-Schritt-Nachbauanleitung für einen durchgehärteten, 100 % offline-fähigen Arch-Linux-Congress-Laptop: dreistufige LUKS2+BTRFS-Verschlüsselung inkl. Hibernate & systemd-homed, Secure Boot mit eigenen UKIs, Stealth-nftables, erzwungenes DoT, Chrony+NTS, USBGuard, Offline-KI mit Ollama/YaCy/Glances/MCP und Amateurfunk (IC-705, TH-D75E, SHARP PC-E500S)."
summary = "Für den 40C3 in Hamburg wollte ich keinen Alltagsrechner mit privaten Cloud-Logins mitnehmen – sondern ein geliehenes 14-Zoll-Schul-Notebook von Grund auf zu einem durchgehärteten, 100 % offline-fähigen Arch-Linux-System ausbauen. Hier ist die vollständige Nachbauanleitung: von dreistufigem LUKS2, BTRFS-Hibernate und eigenem Secure Boot über Stealth-Firewall, erzwungenes DoT, NTS-Zeit und USBGuard bis hin zu lokaler Offline-KI mit YaCy, Glances & MCP sowie Amateurfunk für IC-705 und TH-D75E."
+++

## Warum ich keinen Alltags-Laptop mit auf den 40C3 nehme

Wenn es Ende Dezember zum **40. Chaos Communication Congress (40C3)** nach Hamburg geht, habe ich ein klares Prinzip: Mein Alltags- oder Arbeitsrechner mit privaten Browser-Sessions, E-Mail-Konten, Cloud-Tokens und über Jahre gewachsenen Altlasten bleibt zu Hause. Stattdessen wollte ich einen komplett frischen, sauber durchgehärteten Congress-Laptop – ohne fremde Cloud-Konten, ohne unnötige Angriffsfläche im Congress-WLAN und ohne Bauchschmerzen, wenn das Gerät im Hackcenter oder im Vortragssaal steht.

Die Hardware dafür musste nicht einmal neu gekauft werden. Ein Kumpel, der sich um IT-Hardware für Schulen kümmert, hat mir ein kompaktes 14-Zoll-Gerät geliehen: ein **bluechip TRAVELline U14W10** auf Basis eines **Clevo `N141CU`-Chassis** mit Intel Core i5-10210U, 16 GiB RAM und gleich zwei internen SSDs (256 GB NVMe + 240 GB SATA). Windows flog komplett herunter – kein Dual-Boot, keine Altlasten – und stattdessen zog ein kompromisslos gehärtetes **Arch Linux** mit **Cinnamon** ein.

Diesen Beitrag habe ich bewusst als **komplette Nachbauanleitung** geschrieben. Wenn du dir selbst einen sicheren Reise-, Pentest- oder Congress-Laptop bauen willst, kannst du die Schritte direkt nachvollziehen. Alle Kern-Konfigurationen findest du einsatzbereit im Artikel; sensible bzw. gerätespezifische Werte wie Partitions-UUIDs, Seriennummern oder mein lokales Heimnetz habe ich dabei durch klare Platzhalter (`<LUKS-ROOT-UUID>`, `<FTDI-SERIAL>`, `<HEIM-LAN>`) ersetzt, damit du deine eigenen Werte sauber einsetzen kannst.

---

## System-Steckbrief & Gesamtarchitektur

Bevor wir ins Terminal abtauchen, erst einmal der fertige Zielzustand meines `do3eet-40c3` (Stand: Dezember 2026):

| Eigenschaft | Wert |
| :--- | :--- |
| **Hostname** | `do3eet-40c3` |
| **Hardware** | bluechip TRAVELline U14W10 (Clevo `N141CU`, 14") |
| **BIOS / Firmware** | `1.07.15TBCA` (16.06.2025), CPU-Microcode `0x100`, UEFI `dbx 20260707` |
| **CPU** | Intel Core i5-10210U (4 Kerne / 8 Threads, 0,4–4,2 GHz, `AES-NI`, `AVX2`, kein `AVX-512`) |
| **RAM** | 16 GiB DDR4 (`15,3 GiB` nutzbar) |
| **Grafik** | Intel UHD Graphics (Comet Lake iGPU) |
| **WLAN / LAN** | Intel Wireless-AC 9462 (Wi-Fi 5, 1×1, Regdom `DE`) + Realtek `r8169` GbE |
| **SSD 1 (System)** | 256 GB Samsung PM981a NVMe (`/dev/nvme0n1`) – EFI + LUKS2 `cryptroot` (BTRFS + 20 GiB Hibernate-Swapfile) |
| **SSD 2 (Daten)** | 240 GB SanDisk SSD PLUS SATA (`/dev/sda`) – LUKS2 `cryptdata` (BTRFS `/data`, Auto-Unlock-Keyfile + `nofail`) |
| **Benutzer-Home** | `do3eet` via `systemd-homed` – 120 GiB Sparse LUKS2+BTRFS (`/home/do3eet.home`) |
| **Betriebssystem** | Arch Linux, Kernel `7.3.9-arch1-1`, `systemd 262.2` |
| **Desktop** | Cinnamon `6.8.5` + LightDM (`slick-greeter`), durchgängiger Dark Mode |
| **Secure Boot** | Aktiv (`sbctl 0.18-2`, eigene Keys + Microsoft Vendor Keys, 6/6 Dateien signiert) |
| **Speicherverbrauch** | `/` 43 GiB / 238 GiB (19 %), `/boot` 311 MiB / 1 GiB (31 %), `/home/do3eet` 6,6 GiB / 120 GiB (6 %), `/data` 196 MiB / 224 GiB (1 %) |

Im Zusammenspiel greifen Boot-Kette, dreistufige Verschlüsselung, Netzwerk-Härtung, Hardware-Lockdown, lokaler Offline-KI-Stack und Amateurfunk wie folgt ineinander:

```goat
              .---------------------------------------------.
              |     UEFI Firmware & Secure Boot (sbctl)     |
              '----------------------+----------------------'
                                     |
                                     v
              .---------------------------------------------.
              |  Signiertes UKI (Kernel, ucode, initramfs)  |
              |   Feste Cmdline: iommu.strict=1 & resume    |
              '----------------------+----------------------'
                                     |
                                     v
.---------------------.   .---------------------.   .---------------------.
|  LUKS2: cryptdata   |   |  LUKS2: cryptroot   |   |    systemd-homed    |
|  SATA SSD (240 GB)  |<--|  NVMe SSD (256 GB)  |-->|  LUKS2+BTRFS Image  |
|  Keyfile & nofail   |   |  BTRFS & 20G Swap   |   |   Mount ab Login    |
'---------------------'   '----------+----------'   '---------------------'
                                     |
          .--------------------------+--------------------------.
          |                          |                          |
          v                          v                          v
.---------------------.   .---------------------.   .---------------------.
| NETZWERK & STEALTH  |   |  HARDWARE-LOCKDOWN  |   |  OFFLINE-KI & FUNK  |
| NM + iwd (MAC-Rand) |   |   USBGuard: BLOCK   |   | YaCy & Glances MCP  |
|   nftables: DROP    |   |   Webcam & SD aus   |   |  Ollama & OpenCode  |
|  DoT & Chrony NTS   |   |    IOMMU & bolt     |   |  IC-705 & TH-D75E   |
'---------------------'   '---------------------'   '---------------------'
```

Der Charme an diesem Setup: Man braucht kein 2.500-€-Gerät, um auf dem Congress sicher, flott und produktiv unterwegs zu sein. Ein solider 14-Zöller aus der 10.-Gen-Intel-Ära mit zwei SSDs und 16 GiB RAM stemmt selbst dreifache Verschlüsselung, Docker, VirtualBox, Amateurfunk und lokale 1.7B–4B-Sprachmodelle erstaunlich entspannt.

---

## 1. Hardware-Check, Firmware, Microcode & Arch-Basis

Bevor ich auf einem geliehenen Gerät überhaupt anfange, schaue ich mir die Hardware-Fakten im Live-System genau an – denn CPU-Features, WLAN-Chipsatz und PCIe-Peripherie bestimmen später sowohl die Krypto-Performance als auch die Härtungsregeln.

### Hardware-Realitätscheck & Thermik
* **CPU (`i5-10210U`):** Mit `AES-NI` laufen alle drei LUKS2-Schichten (`cryptroot`, `cryptdata`, `systemd-homed`) praktisch ohne spürbare CPU-Last. Für lokale KI-Modelle heißt 4 Kerne / 8 Threads mit `AVX2` (ohne `AVX-512` und ohne dedizierte GPU) aber: Modellgröße und Prompt-Länge müssen konsequent zur Hardware passen.
* **Speicher:** 16 GiB DDR4 reichen entspannt für Cinnamon, Firefox, VS Code, YaCy (hart auf 3 GiB RAM limitiert) und ein geladenes Ollama-Modell gleichzeitig – und mit einem 20-GiB-Swapfile funktioniert sogar **Hibernate** bei vollem RAM.
* **Firmware & Microcode:** Noch vor dem Feintuning habe ich `intel-ucode` und `fwupd` installiert:
  * Über die späteren Unified Kernel Images wird der Intel-Microcode beim Boot direkt von Revision `0xc6` auf **`0x100`** gehoben.
  * `fwupdmgr refresh && fwupdmgr get-updates && fwupdmgr update` aktualisierte die **UEFI `dbx`** (Secure-Boot-Sperrliste für kompromittierte Bootloader) auf **`20260707`**. Das Clevo/bluechip-BIOS `1.07.15TBCA` war bereits auf aktuellem Stand.
* **Thermik & Power-Profile:** Mit `thermald` und `power-profiles-daemon` (Standardprofil `balanced`) bleibt der Laptop im Alltag angenehm kühl bei **37–46 °C** und hält auch 14-minütige AUR-Builds oder 100-%-LLM-Volllast ohne Drossel-Abstürze stabil durch.

### WLAN-Regulatory-Domain (`DE`) sauber setzen
Beim Blick in `dmesg` fiel mir früh auf, dass `cfg80211` mangels `regulatory.db` nur in der weltweiten Fallback-Regdom lief. Im extrem dichten 5-GHz-Congress-WLAN verschenkt man damit wertvolle Kanäle (`DFS-ETSI`). Die Lösung dauert eine Minute:

```bash
sudo pacman -S wireless-regdb iw
```

Dazu die Modul-Option in `/etc/modprobe.d/cfg80211.conf`:

```ini
options cfg80211 ieee80211_regdom=DE
```

Nach dem nächsten Neubau des UKI und Neustart nutzt die Intel AC-9462 (Wi-Fi 5, 1×1, rocksolide Open-Source-Treiber mit `iwlwifi` + `iwd`) alle in Deutschland freigegebenen 5-GHz-Kanäle.

### Schnelle Mirrors & AUR-Helper
Statt träger Geo-Mirrors habe ich in `/etc/pacman.d/mirrorlist` gezielt schnelle deutsche Mirrors (`ftp.halifax.rwth-aachen.de`, `ftp.fau.de`, `mirror.netcologne.de`) eingetragen und in `/etc/pacman.conf` `ParallelDownloads = 3` aktiviert. Als AUR-Helper nutze ich bewusst **`pikaur`** (sauber selbst gebaut), weil ich mir vor jedem AUR-Build kurz die `PKGBUILD`-Dateien ansehen möchte.

---

## 2. Dreistufige Vollverschlüsselung (LUKS2), BTRFS, Hibernate, `systemd-homed` & Secure Boot

Statt einfach nur „eine Partition mit Passwort“ anzulegen, trennt mein Setup sauber zwischen **System**, **Massendaten** und **Benutzer-Home** – gekoppelt an ein manipulationssicheres Secure-Boot-UKI:

```goat
.-------------------------------------------------------------------------.
|  SSD 1: NVMe 256 GB (nvme0n1)                                           |
|                                                                         |
|  .-----------------------.    .--------------------------------------.  |
|  | Part 1: EFI (1 GiB)   |    | Part 2: LUKS2 "cryptroot" (237,5 G)  |  |
|  | FAT32, Mount: /boot   |    | BTRFS "archroot" (zstd:3, discard)   |  |
|  | systemd-boot & UKIs   |    |                                      |  |
|  | signiert mit sbctl    |    |   @          : Root-System           |  |
|  '-----------------------'    |   @var_log   : System-Logs           |  |
|                               |   @pkg       : Pacman-Cache          |  |
|                               |   @snapshots : Snapshots             |  |
|                               |   @swap      : 20G Swapfile (NOCOW)  |  |
|                               |   @home      : Home-Container        |  |
|                               '------------------+-------------------'  |
|                                                  |                      |
|                                                  v                      |
|                               .--------------------------------------.  |
|                               | systemd-homed: do3eet.home (120 GiB) |  |
|                               | Eigener LUKS2+BTRFS-Container        |  |
|                               | Entschluesselung erst beim Login!    |  |
|                               '--------------------------------------'  |
'-------------------------------------------------------------------------'
                     |
                     |  Auto-Unlock Keyfile (Keyslot 1 aus cryptroot)
                     v
.-------------------------------------------------------------------------.
|  SSD 2: SATA 240 GB (sda)                                               |
|                                                                         |
|  .-------------------------------------------------------------------.  |
|  | Part 1: LUKS2 "cryptdata" (223,6 GiB)                             |  |
|  |   Keyslot 0: Manuelle Backup-Passphrase                           |  |
|  |   Keyslot 1: Auto-Unlock Keyfile (cryptdata.key)                  |  |
|  |   BTRFS "archdata": Subvolume @data (Mount: /data, nofail)        |  |
|  '-------------------------------------------------------------------'  |
'-------------------------------------------------------------------------'
```

> **Hinweis, falls dein Laptop nur eine SSD hat:** Du kannst diesen gesamten Aufbau 1:1 nachbauen – lass einfach den `/dev/sda`/`cryptdata`-Teil weg und lege `@data` stattdessen als zusätzliches BTRFS-Subvolume innerhalb von `cryptroot` an.

### Warum genau drei getrennte Verschlüsselungsschichten?
1. **`cryptroot` (NVMe):** Schützt OS, `/etc`, Logs, Docker, VPN-Konfigurationen und das Auto-Unlock-Keyfile für die zweite SSD. Ohne Boot-Passphrase ist nichts auf dem Gerät lesbar.
2. **`cryptdata` (SATA):** Beherbergt große Offline-Daten wie den wachsenden YaCy-Suchindex (`/data/yacy`), Kiwix-ZIM-Dateien (`/data/kiwix`) oder VMs. Über ein zufälliges Keyfile in `/etc/cryptsetup-keys.d/cryptdata.key` (Keyslot 1, liegt selbst verschlüsselt in `cryptroot`) entsperrt sich `/data` automatisch beim Boot – ohne zweite Passwortabfrage. Keyslot 0 hält eine unabhängige Notfall-Passphrase bereit. Dank `nofail,x-systemd.device-timeout=15s` in `/etc/fstab` bootet der Laptop sogar dann noch sauber durch, falls die SATA-SSD je ausfällt.
3. **`systemd-homed` (`/home/do3eet.home`):** Mein eigentliches Home-Verzeichnis ist ein **eigenständiges 120-GiB-Sparse-LUKS2-Image** mit BTRFS (physisch aktuell nur ~6,6 GiB belegt). Es wird erst beim Benutzer-Login entschlüsselt und gemountet – und beim Abmelden fliegt der Schlüssel sofort wieder aus dem RAM.

### Partitionierung, Dual-LUKS2, BTRFS-Subvolumes & Auto-Unlock-Keyfile
Warum ich BTRFS seit Jahren in Subvolumes aufteile, habe ich schon früher in meinem Artikel [BTRFS best practice](/post/btrfsbestpractice/) beschrieben. Alle regulären Subvolumes (`@`, `@home`, `@var_log`, `@pkg`, `@snapshots`, `@data`) mounte ich mit `compress=zstd:3,noatime,discard=async`, während `@swap` ohne Kompression gemountet wird.

Aus dem Arch-Live-ISO heraus sieht das vollständige Fundament (Dual-SSD) so aus:

```bash
# 1. Partitionen anlegen: 1 GiB EFI + LUKS2 auf NVMe, volle LUKS2-Partition auf SATA
sgdisk --zap-all /dev/nvme0n1
sgdisk -n 1:0:+1G -t 1:ef00 -c 1:EFI /dev/nvme0n1
sgdisk -n 2:0:0   -t 2:8309 -c 2:cryptroot /dev/nvme0n1

sgdisk --zap-all /dev/sda
sgdisk -n 1:0:0   -t 1:8309 -c 1:cryptdata /dev/sda

# 2. EFI & beide LUKS2-Container formatieren und öffnen
mkfs.fat -F32 -n EFI /dev/nvme0n1p1
cryptsetup luksFormat --type luks2 /dev/nvme0n1p2
cryptsetup open --allow-discards /dev/nvme0n1p2 cryptroot

cryptsetup luksFormat --type luks2 /dev/sda1
cryptsetup open --allow-discards /dev/sda1 cryptdata

# 3. BTRFS & Subvolumes erstellen
mkfs.btrfs -L archroot /dev/mapper/cryptroot
mkfs.btrfs -L archdata /dev/mapper/cryptdata

mount /dev/mapper/cryptroot /mnt
for sv in @ @home @var_log @pkg @snapshots @swap; do
  btrfs subvolume create /mnt/$sv
done
umount /mnt

mount /dev/mapper/cryptdata /mnt
btrfs subvolume create /mnt/@data
umount /mnt

# 4. Mounten mit Ziel-Optionen
OPTS="compress=zstd:3,noatime,discard=async"
mount -o subvol=@,$OPTS /dev/mapper/cryptroot /mnt
mkdir -p /mnt/{boot,home,var/log,var/cache/pacman/pkg,.snapshots,swap,data}
mount -o subvol=@home,$OPTS /dev/mapper/cryptroot /mnt/home
mount -o subvol=@var_log,$OPTS /dev/mapper/cryptroot /mnt/var/log
mount -o subvol=@pkg,$OPTS /dev/mapper/cryptroot /mnt/var/cache/pacman/pkg
mount -o subvol=@snapshots,$OPTS /dev/mapper/cryptroot /mnt/.snapshots
mount -o subvol=@swap,noatime,discard=async /dev/mapper/cryptroot /mnt/swap
mount -o subvol=@data,$OPTS /dev/mapper/cryptdata /mnt/data
mount -o umask=0077 /dev/nvme0n1p1 /mnt/boot

# 5. Zufälliges Keyfile (Keyslot 1) für automatisches Entsperren von /data beim Boot
mkdir -p /mnt/etc/cryptsetup-keys.d
chmod 700 /mnt/etc/cryptsetup-keys.d
dd if=/dev/urandom of=/mnt/etc/cryptsetup-keys.d/cryptdata.key bs=4096 count=1
chmod 400 /mnt/etc/cryptsetup-keys.d/cryptdata.key
cryptsetup luksAddKey /dev/sda1 /mnt/etc/cryptsetup-keys.d/cryptdata.key
```

Nach `pacstrap` und `genfstab -U /mnt > /mnt/etc/fstab` kommen noch zwei entscheidende Einträge hinzu:
* In `/mnt/etc/crypttab` (UUID per `blkid -s UUID -o value /dev/sda1` ermitteln):
  ```text
  cryptdata UUID=<LUKS-DATA-UUID> /etc/cryptsetup-keys.d/cryptdata.key luks,discard,nofail
  ```
* In `/mnt/etc/fstab` ergänze ich beim `/data`-Eintrag `nofail,x-systemd.device-timeout=15s` und füge unten die Swapdatei hinzu:
  ```text
  /swap/swapfile none swap defaults 0 0
  ```

In den LUKS2-Optionen reiche ich `discard` durch (`rd.luks.options=<LUKS-ROOT-UUID>=discard`) – ein bewusster Performance- und SSD-Lebensdauer-Trade-off für ein Alltagsgerät. Durch die getrennten Subvolumes müllen weder Pacman-Caches (`@pkg`) noch Logfiles (`@var_log`) oder die Swapdatei (`@swap`) spätere System-Snapshots von `@` zu.

### Verschlüsseltes Hibernate auf einem 20-GiB-BTRFS-Swapfile
Im Hotel oder im Rucksack will ich keinen laufenden `s2idle`-Standby mit warmem Akku und Schlüsseln im RAM, sondern echten **Ruhezustand (Hibernate)** in die verschlüsselte Partition. Auf BTRFS braucht es dafür genau diese Reihenfolge:

```bash
# 1. Separates Subvolume @swap unter /swap mounten (ohne compress!)
# 2. Zusammenhängendes NOCOW-Swapfile anlegen (20 GiB Reserve für 16 GiB RAM)
sudo btrfs filesystem mkswapfile --size 20g /swap/swapfile
sudo swapon /swap/swapfile

# 3. Physischen Resume-Offset für die Kernel-Cmdline auslesen
sudo btrfs inspect-internal map-swapfile -r /swap/swapfile
# Beispiel-Ausgabe auf meinem System: 533760
```

Diesen Wert (`<SWAP-OFFSET>`) trägst du in `/etc/kernel/cmdline` ein – weil `/swap/swapfile` innerhalb von `cryptroot` liegt, landet das gesamte RAM-Abbild vollverschlüsselt auf der NVMe.

### `systemd-homed` + Cinnamon + LightDM sauber verheiraten
Wichtig zur Reihenfolge: `homectl create` benötigt einen laufenden `systemd-homed`-Daemon und wird daher **erst nach dem ersten Reboot** im gebooteten System (nicht im `arch-chroot`) ausgeführt:

```bash
sudo systemctl enable --now systemd-homed
sudo homectl create do3eet \
  --storage=luks --fs-type=btrfs --disk-size=120G \
  --shell=/usr/bin/zsh \
  --member-of=wheel,vboxusers,wireshark,docker,uucp
```

> **Zwei wichtige Eigenheiten von `systemd-homed`:**
> 1. Gruppen änderst du später **nicht** mit `usermod`, sondern mit `sudo homectl update do3eet --member-of=...` – und gib dabei immer die **komplette** Gruppenliste an, da `--member-of` die bestehende Liste ersetzt!
> 2. Auf BTRFS reserviert `homectl create --disk-size=...` den angegebenen Speicherplatz vorab (bei kleineren SSDs also `--disk-size` passend zur verfügbaren Root-Kapazität wählen, statt blind `120G` zu kopieren).

Für den grafischen Login mit **LightDM** und Cinnamon ist eine einzige Zeile in `/etc/lightdm/lightdm.conf.d/50-cinnamon-homed.conf` absolut entscheidend:

```ini
[LightDM]
user-authority-in-system-dir=true

[Seat:*]
greeter-session=lightdm-slick-greeter
user-session=cinnamon
```

Ohne `user-authority-in-system-dir=true` will LightDM die `.Xauthority`-Datei im Home-Verzeichnis ablegen, *bevor* `systemd-homed` das LUKS2-Image überhaupt entschlüsselt hat – klassische Login-Schleife. Mit dieser Option liegt die Authority im Systemverzeichnis und der Login klappt sofort.

### Unified Kernel Images (UKIs) & Secure Boot mit `sbctl`
Statt GRUB mit ungeschützten Boot-Konfigurationsdateien nutze ich **`systemd-boot`** mit signierten **Unified Kernel Images** (`/boot/EFI/Linux/arch-linux.efi` und `arch-linux-fallback.efi`). Kernel, `intel-ucode`, `initramfs` (`sd-encrypt` + `resume`) und die komplette Kernel-Kommandozeile stecken zusammen in einer einzigen signierten PE/EFI-Datei.

Vor `mkinitcpio -P` müssen vier Dateien im Chroot sitzen:

1. `/etc/vconsole.conf` anlegen (z. B. `KEYMAP=de-latin1`), damit der `sd-vconsole`-Hook sauber ohne Warnung baut.
2. In `/etc/mkinitcpio.conf` `sd-encrypt` und `resume` in die `HOOKS`-Zeile aufnehmen:
   ```text
   HOOKS=(base systemd autodetect microcode modconf kms keyboard sd-vconsole block sd-encrypt filesystems resume fsck)
   ```
3. In `/etc/mkinitcpio.d/linux.preset` die UKI-Ausgabe auf `/boot/EFI/Linux/` umstellen – **wichtiger Hinweis für Arch Linux Ende 2026:** Das Standard-Preset zeigt sonst auf `/efi/EFI/Linux/` und lässt `fallback` auskommentiert! Vorher `mkdir -p /boot/EFI/Linux` anlegen:
   ```bash
   ALL_kver="/boot/vmlinuz-linux"
   PRESETS=('default' 'fallback')
   default_uki="/boot/EFI/Linux/arch-linux.efi"
   fallback_uki="/boot/EFI/Linux/arch-linux-fallback.efi"
   fallback_options="-S autodetect"
   ```
4. Meine `/etc/kernel/cmdline` (mit Platzhaltern zum Nachbauen):

```text
rd.luks.name=<LUKS-ROOT-UUID>=cryptroot rd.luks.options=<LUKS-ROOT-UUID>=discard root=/dev/mapper/cryptroot rootflags=subvol=@,compress=zstd:3,noatime,discard=async rw resume=/dev/mapper/cryptroot resume_offset=<SWAP-OFFSET> loglevel=3 iommu.strict=1
```

Anschließend generierst du die UKIs mit `mkinitcpio -P`, entfernst die alten losen `initramfs-linux*.img`-Dateien aus `/boot`, installierst den Bootloader per `bootctl install` (inkl. `editor no` in `/boot/loader/loader.conf`) und legst – falls `bootctl` im Chroot keinen NVRAM-Eintrag schreiben konnte – außerhalb des Chroots per `efibootmgr` den Eintrag an:

```bash
efibootmgr --create --disk /dev/nvme0n1 --part 1 \
  --label "Linux Boot Manager" --loader '\EFI\systemd\systemd-bootx64.efi'
```

Weil diese Cmdline direkt ins UKI gebacken und signiert wird, kann niemand mit physischem Zugriff auf `/boot` heimlich `init=/bin/sh` anhängen – das UEFI würde die manipulierte Signatur sofort abweisen.

Nach dem ersten Boot ins installierte System lief die Einrichtung von Secure Boot mit `sbctl` in vier klaren Schritten (später kommt nach einem `fwupd`-Lauf ggf. noch `fwupdx64.efi` als 6. signierte Datei hinzu):

```bash
# 1. Im UEFI Secure Boot in den "Setup Mode" setzen:
systemctl reboot --firmware-setup

# 2. Eigene PK/KEK/db-Keys erzeugen & zusammen mit Microsoft Option-ROM-Keys einschreiben
sudo sbctl create-keys
sudo sbctl enroll-keys --microsoft

# 3. Alle Bootloader- und UKI-Dateien signieren (Flag -s registriert sie für den Pacman-Hook!)
sudo sbctl sign -s /boot/EFI/systemd/systemd-bootx64.efi
sudo sbctl sign -s /boot/EFI/BOOT/BOOTX64.EFI
sudo sbctl sign -s /boot/EFI/Linux/arch-linux.efi
sudo sbctl sign -s /boot/EFI/Linux/arch-linux-fallback.efi
sudo sbctl sign -s /boot/vmlinuz-linux

# 4. Verifizieren & neu starten
sudo sbctl verify
sudo sbctl status
```

Dank des mitgelieferten Pacman- und `mkinitcpio`-Hooks werden ab sofort alle künftigen Kernel- und Initramfs-Updates vollautomatisch neu signiert. Nach dem nächsten Neustart meldet `sbctl status` sauber `Secure Boot: ✓ Enabled`.

---

## 3. Netzwerk, Stealth-Firewall, erzwungenes DoT, NTS-Zeit & VPNs

Das 40C3-Netz im CCH Hamburg ist ein technisches Meisterwerk – und gleichzeitig ein offenes, feindliches Netz mit tausenden neugierigen Geräten. Jede einzelne Netzwerkschicht auf dem Laptop ist daher auf **Zero-Trust und Minimierung der Metadaten** ausgelegt.

### NetworkManager + `iwd`, MAC-Randomisierung & IPv6-Privacy
Statt `wpa_supplicant` übernimmt **`iwd`** das WLAN-Backend für den NetworkManager: schnelleres Roaming zwischen Access Points, schlanker Code, weniger Angriffsfläche.

`/etc/NetworkManager/conf.d/10-wifi-backend.conf`:

```ini
[device]
wifi.backend=iwd
wifi.scan-rand-mac-address=yes

[connection]
wifi.cloned-mac-address=stable
ethernet.cloned-mac-address=preserve
```

* Beim Scannen rotiert die MAC ständig (`scan-rand-mac-address=yes`).
* Pro SSID erzeugt NetworkManager eine stabile Pseudonym-MAC (`stable`) – meine echte Hardware-MAC taucht im Congress-WLAN nie auf, trotzdem bleiben DHCP-Leases stabil.

`/etc/NetworkManager/conf.d/20-ipv6-privacy.conf`:

```ini
[connection]
ipv6.ip6-privacy=2
```

Damit nutzt der Laptop ausgehend stets temporäre RFC-4941-IPv6-Adressen statt einer nachverfolgbaren Interface-ID. `avahi-daemon` bleibt aus, und `LLMNR` sowie `MulticastDNS` sind komplett abgeschaltet – kein Zeroconf-Geplapper, kein Responder-Angriffsvektor.

### Aggressive Stealth-Firewall (`nftables`) – ohne Docker kaputtzumachen
Meine Firewall verwirft eingehend alles lautlos (`policy drop` – kein `REJECT`, kein Beantworten von ICMP-Pings). Wichtig ist dabei der Kopf der Datei: Statt `flush ruleset` (was gnadenlos alle Docker-NAT- und Bridge-Chains abräumen würde!) ersetze ich gezielt nur meine eigene Tabelle `inet filter`.

Hier meine finale 40C3-Regeldatei (`/etc/nftables.conf`):

```nft
#!/usr/bin/nft -f
table inet filter
delete table inet filter

table inet filter {
    chain input {
        type filter hook input priority filter; policy drop;

        iif "lo" accept
        ct state invalid drop
        ct state { established, related } accept

        # Nur der lokale YaCy-Docker-Container darf Host-Ollama erreichen
        ip saddr 172.28.0.0/24 tcp dport 11434 accept

        # Notwendiges IPv6 NDP/SLAAC/PMTUD fuer CCC-IPv6 (KEIN Echo-Request/Ping!)
        ip6 nexthdr icmpv6 icmpv6 type {
            destination-unreachable,
            packet-too-big,
            time-exceeded,
            parameter-problem,
            nd-router-advert,
            nd-neighbor-solicit,
            nd-neighbor-advert
        } accept

        # Notwendige IPv4 ICMP-Fehlermeldungen (KEIN Ping!)
        ip protocol icmp icmp type {
            destination-unreachable,
            time-exceeded,
            parameter-problem
        } accept

        drop
    }

    chain forward {
        type filter hook forward priority filter; policy drop;

        # Docker-Bridge ausgehend + Rueckpakete
        iifname { "docker0", "br-*" } accept
        oifname { "docker0", "br-*" } ct state { established, related } accept
        ip saddr 172.28.0.0/24 tcp dport 11434 accept
    }

    chain output {
        type filter hook output priority filter; policy accept;
    }
}
```

Während der Einrichtung zu Hause hatte ich vorübergehend eine einzige zusätzliche Regel für SSH aus meinem lokalen Heimnetz (`ip saddr <HEIM-LAN> tcp dport 22 accept`). Beim finalen Lockdown vor Abfahrt fliegt diese Zeile heraus und `sshd` wird komplett deaktiviert – ab diesem Moment hat der Laptop **keinen einzigen von außen erreichbaren TCP- oder UDP-Port**.

### Systemweites, erzwungenes DNS-over-TLS (DoT) & `dns-ctl`
Unverschlüsseltes DNS über Port 53 verrät im offenen WLAN jede Domain. Deshalb erzwingt `systemd-resolved` systemweit **DNS-over-TLS (Port 853)** mit strikter Hostname-Prüfung – primär über **Quad9** (Schweizer Non-Profit, kein Logging, Anycast Hamburg), mit **Digitalcourage e.V.** und **Cloudflare** als Fallback.

`/etc/systemd/resolved.conf.d/10-dot.conf`:

```ini
[Resolve]
DNS=9.9.9.9#dns.quad9.net 149.112.112.112#dns.quad9.net 2620:fe::fe#dns.quad9.net 2620:fe::9#dns.quad9.net
FallbackDNS=5.9.164.112#dns3.digitalcourage.de 2a01:4f8:251:554::2#dns3.digitalcourage.de 1.1.1.1#cloudflare-dns.com 2606:4700:4700::1111#cloudflare-dns.com
Domains=~.
DNSOverTLS=yes
DNSSEC=allow-downgrade
LLMNR=no
MulticastDNS=no
```

Allein reicht diese Datei aber nicht – und hier steckt eine fiese Falle im NetworkManager: Er drückt standardmäßig den lokalen DHCP-DNS mit Vorrang als Per-Link-DNS an `systemd-resolved` durch, und der intuitiv klingende Versuch, `ipv4.ignore-auto-dns=yes` pauschal in `[connection]` einer `NetworkManager.conf`-Drop-in-Datei zu setzen, wird vom NetworkManager ignoriert (`NetworkManager --print-config` warnt dort ausdrücklich mit `unknown key`)!

Die wirklich saubere Lösung in `/etc/NetworkManager/conf.d/30-dns-dot.conf` entkoppelt NetworkManager im Strict-Modus komplett von der DNS-Steuerung, sodass `systemd-resolved` ausschließlich die globalen DoT-Server nutzt:

```ini
[main]
dns=none
systemd-resolved=false
```

Nach dem Anlegen einmal den Stub-Resolver verlinken (außerhalb des `arch-chroot` auf `/mnt/etc/resolv.conf` oder nach dem ersten Reboot), beide Dienste neu starten und eventuelle bereits zwischengespeicherte Per-Link-DNS-Einträge zurücksetzen:

```bash
sudo ln -sf /run/systemd/resolve/stub-resolv.conf /etc/resolv.conf
sudo systemctl restart NetworkManager systemd-resolved
sudo resolvectl revert <DEIN-INTERFACE>
```

*(Falls du ein Firmen-VPN mit eigenem internen DNS über NetworkManager nutzen willst, kannst du statt `dns=none` auch bei `dns=systemd-resolved` bleiben und `ipv4.ignore-auto-dns yes` / `ipv6.ignore-auto-dns yes` gezielt pro WLAN-Profil per `nmcli con mod` setzen.)*

Bonus: Weil Docker DNS aus Containern über `127.0.0.53` auflöst, laufen sogar die Crawl-Anfragen meiner lokalen YaCy-Instanz automatisch verschlüsselt über DoT. Den Erfolg prüfst du mit `resolvectl status` (am Interface steht `Current Scopes: none`) und `resolvectl query events.ccc.de` (`Data was acquired via local or encrypted transport: yes`).

**Praxis-Helfer `dns-ctl` (`/usr/local/sbin/dns-ctl`):** Im ICE (`WIFIonICE`) oder im Hotel blockieren Captive Portals manchmal Port 853. Dafür habe ich mir ein kleines Toggle-Skript gebaut, das per Umschalten der Drop-in-Dateien + `resolvectl revert` bzw. `nmcli device reapply` ohne Verbindungsabbruch zwischen strengem DoT und temporärem Portal-Modus wechselt:

```bash
sudo dns-ctl status    # Modus, resolvectl-Status & Live-DoT-Test anzeigen
sudo dns-ctl captive   # temporaer DHCP-DNS + opportunistisches DoT fuer ICE/Hotel-Login
sudo dns-ctl strict    # sofort zurueck auf 100 % erzwungenes DoT
```

### Authentifizierte Zeitsynchronisation mit Chrony + NTS
Exakte Systemzeit ist gleich doppelt kritisch: für TLS-Zertifikate und Logs – **und** für Amateurfunk-FT8, wo schon > 1 Sekunde Abweichung das Dekodieren verhindert. Über meine Experimente mit `chrony` habe ich ja erst kürzlich im [u-blox-7-GPS-Beitrag](/post/ublox7-gps-maus/) geschrieben. Unterwegs im fremden WLAN will ich aber kein unverschlüsseltes, manipulierbares NTP, sondern **NTS (Network Time Security)** in `/etc/chrony.conf`:

```text
server ptbtime1.ptb.de iburst nts
server ptbtime2.ptb.de iburst nts
server ptbtime4.ptb.de iburst nts
server time.cloudflare.com iburst nts
server ntppool1.time.nl iburst nts

driftfile /var/lib/chrony/drift
ntsdumpdir /var/lib/chrony
makestep 1.0 3
rtcsync
```

Ein NetworkManager-Dispatcher-Skript (`/etc/NetworkManager/dispatcher.d/20-chrony`) setzt Chrony bei Netzwerkwechseln sauber `online`/`offline`. Die gemessene Präzision liegt bei rund **0,6 Millisekunden** Abweichung – perfekt für FT8 und Krypto.

### Komplette VPN-Suite & Wireshark
Für jede Situation unterwegs sind alle gängigen Tunnel-Protokolle plus NetworkManager-Plugins installiert:
* **WireGuard** (`wireguard-tools`, `systemd-resolvconf`)
* **OpenVPN**, **OpenConnect/AnyConnect**, **StrongSwan/IPsec**, **Cisco VPNC**, **L2TP (`xl2tpd`)** jeweils inkl. `networkmanager-*`-Plugin
* **Tailscale** (installiert, aber Daemon standardmäßig **deaktiviert**, bis ich ihn bewusst brauche)
* **`sshuttle`** als schneller transparenter VPN-Tunnel über beliebige SSH-Zugänge
* **`wireshark-qt`** (mit `do3eet` in der Gruppe `wireshark` für Mitschnitte ohne Root-GUI)

---

## 4. Physischer Hardware-Lockdown, Malware-Hygiene & Passwort-Wechsel

Software-Sicherheit nützt wenig, wenn jemand am Tisch unbemerkt einen BadUSB-Stick oder eine präparierte SD-Karte einsteckt. Deshalb habe ich alle physischen Schnittstellen dichtgemacht – und gleichzeitig dafür gesorgt, dass meine eigene Hardware mit einem Befehl sauber benutzbar bleibt.

### USBGuard im Default-Block-Modus
**Wichtig vor dem Aktivieren:** Erzeuge zuerst die Basis-Policy für deine aktuell verbauten internen USB-Root-Hubs (sonst sperrst du dir beim Start sofort interne Hubs oder Tastatur aus!), und ergänze danach deine Block-/Allow-Regeln:

```bash
sudo usbguard generate-policy > /etc/usbguard/rules.conf
```

In `/etc/usbguard/usbguard-daemon.conf` gilt striktes Whitelisting:

```ini
ImplicitPolicyTarget=block
AuthorizedDefault=none
IPCAllowedGroups=wheel
```

Erst danach aktivierst du den Dienst mit `sudo systemctl enable --now usbguard`. Meine `/etc/usbguard/rules.conf` erlaubt nur das Nötigste:
1. Die vier internen **xHCI-Root-Hubs** (`1d6b:0002` / `1d6b:0003`), ohne die kein USB-Stack funktioniert.
2. Das fest verlötete interne **Intel-Bluetooth** (`8087:0aaa` am internen Port).
3. Meine konkreten **Amateurfunk-Geräte** (Details in Kapitel 7) – **ausnahmslos** mit der Sicherheitsklausel `with-interface none-of { 03:01:* 08:*:* }`. Selbst wenn ein Angreifer eine erlaubte Vendor-/Product-ID auf einem BadUSB-Stick fälscht, bleiben Boot-Tastaturen/Mäuse (`03:01:*`) und Massenspeicher (`08:*:*`) rigoros geblockt!
4. Die interne **Chicony-Webcam (`04f2:b65c`)** wird explizit auf `block` gesetzt.

Jedes unbekannte USB-Gerät wird beim Anstecken sofort geblockt und erst nach bewusster Prüfung per `sudo usbguard allow-device <ID>` freigegeben.

### Interne Webcam doppelt ausgesperrt (`webcam-ctl`)
Auf einem geliehenen Laptop möchte ich weder eine aktive Kamera noch Klebeband-Rückstände auf dem Displayrahmen. Deshalb sperre ich die Webcam auf **zwei unabhängigen Ebenen**:
1. Explizite `block`-Regel in USBGuard (`04f2:b65c`).
2. Kernel-Blacklist in `/etc/modprobe.d/blacklist-webcam.conf`:

```ini
blacklist uvcvideo
install uvcvideo /bin/false
```

Mein Helfer-Skript **`webcam-ctl`** (`/usr/local/sbin/webcam-ctl`) kapselt beide Ebenen sauber, falls die Kamera nach dem Congress wieder benötigt wird:

```bash
sudo webcam-ctl status    # zeigt USBGuard- & uvcvideo-Modulstatus
sudo webcam-ctl disable   # doppelt sperren (Standard)
sudo webcam-ctl enable    # wieder freischalten
```

### Interner PCIe-SD-Kartenleser gesperrt (`cardreader-ctl`)
Interne Kartenleser hängen oft direkt am PCIe-Bus – an USBGuard vorbei! Um Kernel-Dateisystem-Parser und präparierte SD-Karten aus dem Spiel zu nehmen, sperrt `/etc/modprobe.d/blacklist-cardreader.conf` die Realtek-Kartenleser-Module:

```ini
blacklist rtsx_pci
blacklist rtsx_pci_sdmmc
blacklist rtsx_pci_ms
blacklist mmc_block
install rtsx_pci /bin/false
```

Wichtiges Detail: Der Realtek-Gigabit-LAN-Chip (`r8169`) ist davon völlig unabhängig und läuft unverändert weiter. Über **`cardreader-ctl`** (`/usr/local/sbin/cardreader-ctl`) lässt sich der Leser bei Bedarf per `status` / `disable` / `enable` umschalten.

### Thunderbolt-DMA-Schutz & kein Desktop-Automount
* **Thunderbolt / DMA:** In der signierten `/etc/kernel/cmdline` erzwingt `iommu.strict=1` strikte IOMMU-Speicherisolierung. Zusätzlich kümmert sich `bolt` (wird in systemd automatisch statisch über D-Bus/udev gestartet – ein `systemctl enable bolt` ist nicht nötig), während `/etc/udev/rules.d/99-thunderbolt-no-autoauth.rules` jede automatische Autorisierung neuer Thunderbolt-Geräte unterbindet:

```udev
ACTION=="add", SUBSYSTEM=="thunderbolt", ATTR{authorized}=="0", ENV{BOLT_AUTO_AUTHORIZE}="0"
```

* **Kein Automount / Autorun:** Selbst wenn ich einen USB-Stick manuell erlaube, soll Cinnamon niemals ungefragt Dateisysteme einhängen oder Anwendungen starten:

```bash
gsettings set org.cinnamon.desktop.media-handling automount false
gsettings set org.cinnamon.desktop.media-handling automount-open false
gsettings set org.cinnamon.desktop.media-handling autorun-never true
```

### Leichtgewichtiger Malware-Schutz, Lynis-Audit (71 → 76/100) & Firejail
Einen dauerhaft laufenden Antiviren-Daemon mit 1,4 GiB RAM-Verbrauch braucht auf diesem Linux-System niemand. Stattdessen kombiniere ich Prävention, On-Demand-Scans, Audits und Sandboxing – mit **0 MiB RAM-Bedarf im Leerlauf**:

* **ClamAV On-Demand:** `clamav-daemon` bleibt aus; nur `sudo systemctl enable --now clamav-freshclam-once.timer` hält die ~3,64 Millionen Signaturen frisch. Mein Wrapper **`scan-malware`** (`/usr/local/bin/scan-malware <pfad>`) scannt gezielt Dateien oder USB-Sticks und ist zusätzlich als systemweite Rechtsklick-Aktion in Nemo (`/usr/share/nemo/actions/clamav-scan.nemo_action`) integriert.
* **Audits & Rootkit-Checks:** `arch-audit -u` (Arch Security Tracker → 0 offene CVEs), `rkhunter` (Baseline via `--propupd`), `chkrootkit` (AUR) und `yara`.
* **Lynis-Feintuning:** Ein voller `lynis audit system` (248 Tests) startete bei **71 / 100**. Mit wenigen risikofreien Härtungen stieg der Score direkt auf **76 / 100** (die verbleibenden Hinweise sind reine Server-Themen wie `auditd` oder Compiler-Sperre):

`/etc/sysctl.d/99-40c3-hardening.conf`:

```ini
fs.suid_dumpable = 0
fs.protected_regular = 2
fs.protected_fifos = 2
net.core.bpf_jit_harden = 2
net.ipv4.conf.all.log_martians = 1
net.ipv4.conf.default.log_martians = 1
kernel.kexec_load_disabled = 1
```

Dazu: Core-Dumps deaktiviert (`/etc/security/limits.d/99-disable-coredumps.conf` mit `* hard core 0` und `/etc/systemd/coredump.conf.d/99-disable.conf` mit `Storage=none` / `ProcessSizeMax=0`), unbenutzte Netzwerk-/DMA-Protokolle geblacklistet (`/etc/modprobe.d/blacklist-unneeded.conf`: `dccp`, `sctp`, `rds`, `tipc`, `firewire-core`, `firewire-ohci`, `firewire-sbp2`) sowie in `/etc/login.defs` `UMASK 027` und `SHA_CRYPT_MIN_ROUNDS 5000`.

* **Firejail On-Demand:** Bewusst **ohne** globale `firecfg`-Symlinks (damit Browser, VS Code und Funksoftware nicht gestört werden), aber jederzeit griffbereit für fremde PDFs oder Binaries:

```bash
firejail --net=none --private <programm_oder_datei>
```

### Passwort-Hygiene (`~/passwoerter-aendern`) & finaler 40C3-Lockdown
Während der Fern-Vorbereitung über das Heimnetz habe ich ausschließlich temporäre Platzhalter-Passwörter verwendet – kein echtes Geheimnis ging jemals übers Netz. Damit vor der Abfahrt nach Hamburg kein einziger Slot vergessen wird, habe ich mir ein interaktives Python-Tool **`~/passwoerter-aendern`** (`chmod 700`) gebaut, das alle sechs Geheimnisse lokal am TTY Schritt für Schritt abarbeitet (ohne Passwörter in Prozess-Argumenten oder Logs):

1. **System-SSD LUKS2** (`/dev/nvme0n1p2` via `cryptsetup luksChangeKey`).
2. **Daten-SSD LUKS2** (`/dev/sda1`, Backup-Passphrase ändern + sofortiger Test, ob das Auto-Unlock-Keyfile in Keyslot 1 intakt geblieben ist).
3. **`root`-Konto** (neu setzen oder empfohlen per `passwd -l root` sperren; `sudo` über `%wheel` bleibt aktiv).
4. **Benutzer `do3eet` (`systemd-homed`)** via `homectl passwd do3eet` (ändert Login + Home-LUKS2-Schlüssel).
5. **GNOME-Schlüsselbund (`login.keyring`)** sicher per `shred -u` zurücksetzen, damit LightDM beim nächsten Login automatisch einen synchronen Keyring anlegt.
6. **YaCy Admin-Passwort** live über die lokale Web-API (`http://127.0.0.1:8090`) per HTTP Digest Auth + Session-Token ändern und verifizieren.

Direkt im Anschluss erfolgt der finale **Lockdown**: strikte `/etc/nftables.conf` ohne SSH-Ausnahme laden, temporäre `sshd`-Config löschen, `sshd.service` deaktivieren und stoppen – fertig.

---

## 5. Desktop, Shell, Medien, Entwicklung & gehärtetes Docker

Sicherheit hält man im Congress-Alltag nur dann konsequent durch, wenn das Arbeiten am Gerät Spaß macht. Deshalb habe ich Oberfläche, Terminal, Browser und Dev-Umgebung genauso sorgfältig eingerichtet.

### Cinnamon Dark Mode, Tilix & Zsh-Power-Ups
* **Durchgängiger Dark Mode:** Cinnamon `6.8.5` mit `adw-gtk3-dark` (Paket `adw-gtk-theme`), `Papirus-Dark` (Paket `papirus-icon-theme`), `color-scheme = prefer-dark` für GTK3/GTK4/Web, plus `qt6ct` mit Farbschema `darker.conf` (`QT_QPA_PLATFORMTHEME=qt6ct` in `/etc/environment`) und meinem 40C3-Wallpaper für Desktop & LightDM.
* **Tilix + VTE-Fix:** `tilix` aus dem AUR gebaut, auf `Super+T` und `Strg+Alt+T` gelegt. Gegen die klassische VTE-Warnung sourct `~/.zshrc` beim Start unter Tilix `/etc/profile.d/vte.sh`:

```zsh
if [[ -n "$TILIX_ID" || -n "$VTE_VERSION" ]]; then
    source /etc/profile.d/vte.sh
fi
```

* **Zsh & CLI-Werkzeuge:** `zsh-autosuggestions`, eigene Wrapper-Funktionen für `cat` → `bat` und `diff` → `git-delta --side-by-side` (auch als Git-Pager), `fzf` (`Strg+R`/`Strg+T`), `zoxide`, `eza`, `dust`, `duf`, `tealdeer` (mit offline gecachtem DE/EN-Index!), `zellij`, `tmux`, `lazygit`, `lazydocker`, `yazi`, `btop`, `hyperfine`, `asciinema` und `fastfetch`.
* **Netz-, Krypto-, Offline- & Badge-Werkzeuge:** `croc`, `age`, `qrencode` + `zbar`, `nmap`, `trippy`, `iperf3`, `tcpdump`, `bandwhich`, `xh`, `doggo`, `wavemon`, `bluetui`, `mitmproxy`, `socat`, `websocat`, `vlc`, **`kiwix-desktop`** (Offline-ZIM-Bibliothek unter `/data/kiwix/`), sowie für 40C3-Badges und Hardware-Hacking: `esptool`, `binwalk`, `pulseview`, `sigrok-cli`, `kicad` plus `tio`, `picotool` und `imhex` aus dem AUR.
* **Akku-Aliase:** `yacy-start` und `yacy-stop` zum sekundenschnellen Pausieren des YaCy-Containers im Zug.

### Gehärteter Firefox via `policies.json`
Statt mich durch endlose Einstellungsmenüs zu klicken, konfiguriere ich Firefox systemweit und reproduzierbar über `/etc/firefox/policies/policies.json` – Telemetrie/Pocket/Studies aus, **uBlock Origin** und **LocalCDN** (direkt signiert über AMO!) vorinstalliert, plus Lesezeichen für YaCy & Glances und das Suchkürzel **`@yacy`**:

```json
{
  "policies": {
    "DisableTelemetry": true,
    "DisableFirefoxStudies": true,
    "DisablePocket": true,
    "FirefoxHome": {
      "SponsoredTopSites": false,
      "Pocket": false,
      "SponsoredPocket": false
    },
    "ExtensionSettings": {
      "uBlock0@raymondhill.net": {
        "installation_mode": "force_installed",
        "install_url": "https://addons.mozilla.org/firefox/downloads/latest/ublock-origin/latest.xpi"
      },
      "{b86e4813-687a-43e6-ab65-0bde4ab75758}": {
        "installation_mode": "force_installed",
        "install_url": "https://addons.mozilla.org/firefox/downloads/latest/localcdn-fork-of-decentraleyes/latest.xpi"
      }
    },
    "SearchEngines": {
      "Add": [
        {
          "Name": "YaCy Lokal",
          "URLTemplate": "http://127.0.0.1:8090/yacysearch.html?query={searchTerms}&resource=local",
          "Method": "GET",
          "Alias": "@yacy"
        }
      ]
    },
    "Bookmarks": [
      { "Title": "YaCy Lokal", "URL": "http://127.0.0.1:8090", "Placement": "toolbar" },
      { "Title": "Glances", "URL": "http://127.0.0.1:61208", "Placement": "toolbar" }
    ]
  }
}
```

### Kommunikation, Virtualisierung & Medien
* **Matrix:** `element-desktop`.
* **Virtualisierung:** `virtualbox` + `virtualbox-host-dkms` + `linux-headers` + `virtualbox-guest-iso` (Benutzer in Gruppe `vboxusers`).
* **Medien & Vorträge:** `yt-dlp` samt `deno`, `yt-dlp-ejs`, `python-curl_cffi`, `python-mutagen`, `python-pycryptodomex` und `aria2` – plus **`ffmpeg-full`** aus dem AUR (mit allen Codecs/Filtern).

### VS Code (Deutsch, offline, ohne Telemetrie) & Dev-Toolchains
Neben systemweiten Toolchains (`uv`, `ruff`, `shellcheck`, `shfmt`, `clang`, `gdb`, `cmake`, `go`, `rust`, `rust-analyzer`, `nodejs`, `npm`, `typst`, `d2`, `xclip`) läuft `visual-studio-code-bin` komplett ohne Cloud-Sync, mit deaktivierter Telemetrie und aktivem Workspace Trust.

Wichtig für die deutsche Oberfläche: Allein das Sprachpaket `ms-ceintl.vscode-language-pack-de` reicht oft nicht – erst ein Eintrag in `~/.vscode/argv.json` schaltet VS Code zuverlässig auf Deutsch und deaktiviert den Crash-Reporter:

```json
{
  "locale": "de",
  "enable-crash-reporter": false
}
```

Dazu kommen 25 kuratierte Extensions für Python (`python`, `pylance`, `debugpy`, `python-envs`, `ruff`), C/C++ (`clangd`), Go, Rust (`rust-analyzer`), JS/TS (`eslint`, `prettier`), Shell (`shellcheck`), Container/Git (`gitlens`, `vscode-containers`, `remote-containers`, `hexeditor`), Daten & Doku (`yaml`, `even-better-toml`, `rainbow-csv`, `edit-csv`, `markdown-all-in-one`, `tinymist`, `drawio`, `d2`) und **`continue.continue`** angebunden an mein lokales Ollama.

### Gehärtetes Docker (`daemon.json`)
Docker bringt eine berüchtigte Standard-Falle mit: Ein simples `docker run -p 8080:80` bindet auf `0.0.0.0` und hebelt dabei oft die Host-Firewall aus! Im Congress-WLAN wäre ein versehentlich exponierter Container ein Geschenk für jeden Scanner. Zwei Zeilen in `/etc/docker/daemon.json` schließen diese Lücke dauerhaft:

```json
{
  "ip": "127.0.0.1",
  "icc": false
}
```

Damit bindet Docker Ports standardmäßig **nur noch an `127.0.0.1`** und unterbindet unkontrollierten Traffic zwischen Containern auf der Default-Bridge.

---

## 6. 100 % Offline-KI, private YaCy-Suchmaschine, Glances & MCP

Eines meiner spannendsten Experimente an diesem Laptop war die Frage: **Wie viel wirklich nützliche KI, lokale Suche und Agenten-Automatisierung passt 100 % offline auf eine 4-Kern-Laptop-CPU mit 16 GiB RAM – ganz ohne Cloud-APIs?**

Das Ergebnis nach vielen Benchmarks und Tuning-Runden: **Erstaunlich viel**, wenn man die Physik von 4 AVX2-Kernen ernst nimmt. So spielen alle Komponenten zusammen:

```goat
.-------------------------.         .-----------------------------------.
|  Firefox (@yacy Suche)  |-------->|  YaCy Docker (Subnetz 172.28.0)   |
|  Localhost Port 8090    |         |  Daten: /data (9 lokale Crawls)   |
'-------------------------'         '---------+-----------------+-------'
                                              |                 |
                             HTTP :8090       |                 | 172.28.0.1:11434  
                                              v                 | (nftables OK)     
                                    .-------------------.       |
                                    |  yacy-mcp-server  |       |
                                    | (Python stdio MCP)|       |
                                    '---------+---------'       |
                                              |                 |
.---------------------------------.           |                 |
|     Glances v5 (systemd)        |           |                 |
|  Web & HTTP-MCP auf Port 61208  |           |                 |
'----------------+----------------'           |                 |
                 |                            |                 |
                 '-------------+--------------'                 |
                               |                                |
                               v                                v
                  .-------------------------.      .-------------------------.
                  |  OpenCode (Agent 40c3)  |----->|  Ollama (Host :11434)   |
                  |  & VS Code Continue     |      |  qwen3:1.7b & qwen3:4b  |
                  '-------------------------'      |  qwen2.5-coder:3b       |
                                                   '-------------------------'
```

### Realitätscheck & echte Ollama-Benchmarks auf dem i5-10210U
Zuerst habe ich größere Stacks wie *Strata* geprüft und direkt verworfen – auf 4 AVX2-Kernen ohne AVX-512 und ohne dGPU gehören keine 35B–125B-MoE-Modelle. Stattdessen läuft **`ollama`** nativ als `systemd`-Dienst mit gezieltem Drop-in (`/etc/systemd/system/ollama.service.d/override.conf`):

```ini
[Service]
Environment="OLLAMA_HOST=0.0.0.0:11434"
Environment="OLLAMA_KEEP_ALIVE=15m"
Environment="OLLAMA_CONTEXT_LENGTH=16384"
Environment="OLLAMA_FLASH_ATTENTION=1"
```

Das Bind auf `0.0.0.0:11434` erlaubt es dem lokalen YaCy-Docker-Container (`172.28.0.0/24`), über `http://172.28.0.1:11434` auf Ollama zuzugreifen – während meine `nftables`-Firewall Port `11434` für sämtliche externen Netze strikt verwirft.

Meine echten Messwerte auf dem i5-10210U:

| Modell | Größe | Tempo (standalone) | Natives Tool-Calling | Einsatzbereich |
| :--- | ---: | ---: | :--- | :--- |
| **`qwen3:1.7b`** | 1,4 GB | **~17 tok/s** (~40 tok/s Prompt) | **Ja** (mit schlankem Prompt & `reasoningEffort: "none"`) | **Default in OpenCode (`40c3`-Agent)** – schnell genug für echte MCP-Tool-Loops! |
| **`qwen3:4b`** | 2,5 GB | **~7 tok/s** | **Ja** (sehr zuverlässig, aber träge beim Kaltstart) | Tieferes Nachdenken, YaCy AI Lab Chat, Fallback |
| **`qwen2.5-coder:3b`** | 1,9 GB | **~12 tok/s** (~32 tok/s Prompt) | **Nein** (gibt JSON als Text aus) | Flotte Code-Vervollständigung & Chat in **VS Code Continue** |

### Private Offline-Suchmaschine: YaCy im Docker-Container
Wer meinen Blog verfolgt, weiß, dass ich [YaCy schon lange schätze](/post/clt2025yacy/). Auf dem 40C3-Laptop läuft YaCy im **privaten Robinson-/Webportal-Modus** (kein P2P-Netz, kein DHT-Austausch, kein offener Proxy) auf meiner zweiten verschlüsselten SSD unter `/data/yacy/docker-compose.yml`:

```yaml
services:
  yacy:
    image: yacy/yacy_search_server:latest
    container_name: yacy
    restart: unless-stopped
    mem_limit: 3g
    environment:
      - javastart_Xmx=Xmx2048m
    ports:
      - "127.0.0.1:8090:8090"
      - "127.0.0.1:8443:8443"
    volumes:
      - /data/yacy/DATA:/opt/yacy_search_server/DATA
    networks:
      - yacy_net

networks:
  yacy_net:
    driver: bridge
    ipam:
      config:
        - subnet: 172.28.0.0/24
```

Wichtig vor dem ersten Start: `/data/yacy/DATA` muss `chown -R 100:101` gehören (die UID/GID von `yacy` im Container).

Im privaten Index laufen **9 automatisch geplante Crawl-Jobs**:
* **Täglich (Congress & eigene Quellen):** Mein Blog samt [WLAN-Datenbank](/wifi/) (`do3eet.pages.dev`), der 40C3-Hub, 40C3-Infos, 40C3-Fahrplan, `help.ccc.de`, `eventphone.de/blog/` und `chaoswelle.de/Hauptseite`.
* **Wöchentlich (Offline-Coding-Doku statt komplettem PyPI):** `docs.python.org/3/` und `docs.astral.sh/uv/` – genau die Referenzen, die man offline beim Coden wirklich braucht.
* **Respekt vor `robots.txt`:** Seiten mit `Disallow: /` bleiben konsequent draußen.

**Kritischer CPU-Bugfix für YaCy AI Lab:** Ich habe das YaCy AI Lab an mein Host-Ollama (`http://172.28.0.1:11434`, `ai.service_num_ctx=16384`) angebunden, um direkt im Browser per RAG mit dem Index zu chatten. Dabei stieß ich auf einen gigantischen heimlichen Ressourcenfresser: YaCy aktiviert standardmäßig `ai.logreport.enabled=true` und schickt **stündlich über 22.700 Logzeilen (~8.194 Tokens)** an Ollama, was auf 4 CPU-Kernen den gesamten KI-Stack minutenlang blockierte und den KV-Cache leerte! In `/data/yacy/DATA/SETTINGS/yacy.conf` schaltet man das unbedingt ab:

```ini
ai.logreport.enabled=false
ai.logreport.daily_compression.enabled=false
```

(Sowie `"logreport": false` im JSON von `ai.production_models`.)

### System-Telemetrie für Mensch & KI: Glances v5 + nativer MCP-Server
Eine Idee, auf die ich besonders stolz bin: Meine lokale KI soll jederzeit wissen, wie warm die CPU ist, wie viel RAM frei ist und welche Docker-Container laufen. **Glances v5** bringt dafür direkt einen nativen **HTTP-Streamable-MCP-Endpunkt** mit! Nach Installation von `glances`, `uvicorn`, `python-fastapi`, `python-mcp` (`2.4.0`) und `python-dateutil` startet meine `/etc/systemd/system/glances.service` lokal auf `127.0.0.1`:

```ini
[Unit]
Description=Glances Web & MCP Server (localhost only)
After=network.target

[Service]
ExecStart=/usr/bin/glances -w -B 127.0.0.1 -p 61208 --disable-autodiscover --enable-mcp
Restart=on-failure

[Install]
WantedBy=multi-user.target
```

Damit stehen sowohl das Web-Dashboard (`http://127.0.0.1:61208`) als auch der MCP-Endpunkt (`http://127.0.0.1:61208/mcp`) mit `get_plugin_field`, `get_plugin_top`, `get_plugin_history` und `get_plugin_items_by_value` bereit.

### Eigener lokaler `yacy-mcp-server` (`/usr/local/bin/yacy-mcp-server`)
Weil YaCy keinen eigenen MCP-Server hat, habe ich einen schlanken lokalen Python-stdio-MCP-Server geschrieben (bereits auf der neuen `python-mcp 2.4.0`-API mit `from mcp.server.mcpserver import MCPServer`). Er fragt ausschließlich `http://127.0.0.1:8090/yacysearch.json?resource=local` ab und stellt zwei fokussierte Tools bereit:
* `yacy_search(query, max_results=5)` – liefert Titel, URLs und kompakte Snippets aus meinem Offline-Index.
* `yacy_status()` – meldet Erreichbarkeit und Dokumentenzahl.

### OpenCode (`40c3`-Agent) & VS Code Continue für 4 CPU-Kerne tunen
Beide MCP-Server (`glances` und `yacy`) verbanden sich in OpenCode sofort – doch die ersten Praxis-Tests auf der 4-Kern-CPU zeigten zwei brutale Flaschenhälse:
1. OpenCodes Default-Agent `build` schickt ~**5.853 Tokens** Systemprompt plus ~20 Tool-Schemas mit jedem Turn. Ein 1.7B-Modell gerät dabei in *Attention Collapse*, und `qwen3:4b` rechnet allein am Prompt-Kaltstart ~5 Minuten.
2. Qwen3 produziert standardmäßig 300–500 Thinking-Tokens pro Schritt – auf CPU eine komplette Minute Wartezeit pro Tool-Call.

Der Durchbruch kam mit einem eigenen, schlanken Default-Agenten **`40c3`** in `~/.config/opencode/opencode.json` (der volle `build`-Agent bleibt per `Tab` erreichbar):
* Kurzer deutscher Systemprompt (~150 Tokens) + `"*": false` vor der schlanken Tool-Whitelist (`yacy_*`, `glances_*`, `shell`, `read`, `edit`, `write`), damit OpenCode 2.6 nicht stillschweigend alle ~15 übrigen Coding-Tools erlaubt.
* Unter OpenCode 2.6 gehören MCP-Server zwingend unter `"mcp": { "servers": { ... } }` (nach dem Bearbeiten einmal `opencode reload` ausführen und mit `opencode mcp list` prüfen, ob `✓ glances connected` und `✓ yacy connected` erscheinen!).
* `"reasoningEffort": "none"` schaltet Qwen3 in den direkten Non-Thinking-Modus (Tool-Call-Latenz sank im API-Test von **12,7 s auf 2,1 s**!).
* `small_model` ebenfalls auf `ollama/qwen3:1.7b`, damit die Session-Titel-Generierung keinen Modellwechsel im RAM auslöst.

Auszug aus meiner `~/.config/opencode/opencode.json`:

```json
{
  "$schema": "https://opencode.ai/config.json",
  "default_agent": "40c3",
  "model": "ollama/qwen3:1.7b",
  "small_model": "ollama/qwen3:1.7b",
  "provider": {
    "ollama": {
      "npm": "@ai-sdk/openai-compatible",
      "options": { "baseURL": "http://127.0.0.1:11434/v1" },
      "models": {
        "qwen3:1.7b": {
          "name": "Qwen3 1.7B (lokal)",
          "options": { "reasoningEffort": "none" }
        },
        "qwen3:4b": {
          "name": "Qwen3 4B (lokal)",
          "options": { "reasoningEffort": "none" }
        }
      }
    }
  },
  "mcp": {
    "servers": {
      "glances": {
        "type": "remote",
        "url": "http://127.0.0.1:61208/mcp"
      },
      "yacy": {
        "type": "local",
        "command": ["/usr/local/bin/yacy-mcp-server"]
      }
    }
  },
  "agent": {
    "40c3": {
      "mode": "primary",
      "description": "Schlanker Offline-Agent fuer den 40C3 (YaCy + Glances)",
      "prompt": "Du bist ein kompakter Offline-Assistent auf einem Arch-Linux-Laptop. Nutze yacy_search fuer lokale Wissensfragen und glances_* fuer CPU/RAM/Temperatur/Container. Antworte kurz und praezise auf Deutsch.",
      "tools": {
        "*": false,
        "yacy_*": true,
        "glances_*": true,
        "shell": true,
        "read": true,
        "edit": true,
        "write": true
      }
    }
  }
}
```

Der Prompt schrumpfte damit von **5.853 auf ~2.166 Tokens** (~2,7× kleiner) – und plötzlich funktionieren echte, parallele MCP-Tool-Aufrufe komplett offline auf dem i5-10210U in rund **25–30 Sekunden** warm:

```text
> 40c3 · qwen3:1.7b
⚙ yacy_yacy_search {"query":"DO3EET","max_results":2}
> 40c3 · qwen3:1.7b
1. Titel: DO3EET WiFi Datenbank – The Blog of DO3EET
   URL: https://do3eet.pages.dev/wifi/
...

> 40c3 · qwen3:1.7b
⚙ glances_get_plugin_field {"plugin":"cpu","field":"total"}
⚙ glances_get_plugin_field {"plugin":"mem","field":"percent"}
> 40c3 · qwen3:1.7b
Aktuell ist die CPU-Auslastung bei 100 % und die RAM-Belegung bei 74,9 %.
```

Analog dazu ist **VS Code Continue** in `~/.continue/config.yaml` komplett lokal an Ollama (`qwen3:1.7b`, `qwen3:4b`, `qwen2.5-coder:3b`) sowie an beide lokalen MCP-Server (Glances & YaCy) angebunden – null Cloud, null Account.

---

## 7. Amateurfunk auf dem 40C3 (DO3EET): Icom IC-705, Kenwood TH-D75E & SHARP PC-E500S

Als Funkamateur (`DO3EET`) nehme ich natürlich auch Funktechnik mit nach Hamburg – konkret meinen **Icom IC-705** (All-Mode QRP-Transceiver), mein **Kenwood TH-D75E** (2m/70cm/1,25m mit USB-C `COM + AF/IF` & KISS-TNC) sowie mein [SHARP PC-E500S Retro-Portabel-Logbuch](/post/sharp-pce500s-projektstart/). Die Herausforderung: Das alles musste sauber mit **USBGuard**, **`systemd-homed`** und der **`nftables`-Firewall** zusammenspielen.

### Installierte Amateurfunk-Software

| Paket | Quelle | Zweck |
| :--- | :--- | :--- |
| **`hamlib`** | Arch `extra` | CAT-Steuerung (`rigctl`/`rigctld`) für IC-705 (Modell `3085`) & TH-D74/75 (Modell `2042`) |
| **`wsjtx`** | AUR | Weak-Signal-Digimodes: **FT8**, FT4, WSPR, Q65 (profitiert direkt von den 0,6 ms Chrony-NTS!) |
| **`qsstv`** | AUR | **SSTV** inkl. CAT/VOX & DRM – perfekt z. B. für [ISS-SSTV-Überflüge](/post/iss_sstv/) |
| **`wfview`** | AUR | Live-Wasserfall, Remote-Steuerung & Audio für den **IC-705** über USB oder WLAN |
| **`gpredict`** | AUR | Satelliten- & ISS-Tracking inkl. automatischer Doppler-Korrektur über `hamlib` |
| **`gridtracker2`** | AUR | Live-Weltkarte & QSO-Overlay gekoppelt an WSJT-X |
| **`gqrx` / `inspectrum` / `urh`** | Arch `extra` | SDR-Empfang, Spektrogramme & ISM/433/868-MHz-Signalanalyse |
| **`zestbay` / `pavucontrol`** | Arch `extra` | Visuelles PipeWire-Audio-Patchbay mit persistentem Routing & schnelle USB-Pegelkontrolle |
| **`rtl-sdr` / `hamradio-menus`** | `extra` / AUR | RTL-SDR-Basis inkl. DVB-Blacklist & saubere Amateurfunk-Menükategorie in Cinnamon |

### `uucp`-Rechte & stabile `udev`-Symlinks
Unter Arch Linux gehören serielle Ports (`/dev/ttyACM*`, `/dev/ttyUSB*`) der Gruppe **`uucp`** (nicht `dialout`). Bei `systemd-homed` fügst du die Gruppe über `homectl update do3eet --member-of=wheel,vboxusers,wireshark,docker,uucp` hinzu.

Damit WSJT-X, QSSTV, `wfview` und mein PC-E500S-Transfer-Skript nicht jedes Mal rätseln müssen, ob ein Gerät gerade auf `ttyACM0` oder `ttyACM1` gelandet ist, vergibt `/etc/udev/rules.d/99-ham-radios.rules` feste Symlinks:

```udev
# Icom IC-705 (USB CI-V Port A & Data/GPS Port B)
ACTION=="add", SUBSYSTEM=="tty", SUBSYSTEMS=="usb", ATTRS{idVendor}=="0c26", ATTRS{idProduct}=="0036", ENV{ID_USB_INTERFACE_NUM}=="00", GROUP="uucp", MODE="0660", SYMLINK+="ic705-civ"
ACTION=="add", SUBSYSTEM=="tty", SUBSYSTEMS=="usb", ATTRS{idVendor}=="0c26", ATTRS{idProduct}=="0036", ENV{ID_USB_INTERFACE_NUM}=="02", GROUP="uucp", MODE="0660", SYMLINK+="ic705-data"

# Kenwood TH-D75E (USB COM + AF/IF / KISS TNC)
ACTION=="add", SUBSYSTEM=="tty", SUBSYSTEMS=="usb", ATTRS{idVendor}=="2166", ATTRS{idProduct}=="600b", GROUP="uucp", MODE="0660", SYMLINK+="thd75"

# SHARP PC-E500S (Takamatsu FTDI FT232R Kabel, nur eigene Seriennummer)
ACTION=="add", SUBSYSTEM=="tty", SUBSYSTEMS=="usb", ATTRS{idVendor}=="0403", ATTRS{idProduct}=="6001", ATTRS{serial}=="<DEINE-FTDI-SERIAL>", GROUP="uucp", MODE="0660", SYMLINK+="pce500s"
```

### USBGuard-Regeln für Funkgeräte & `ham-usb-ctl`
In `/etc/usbguard/rules.conf` sind meine Funkgeräte und das FTDI-Kabel für den SHARP PC-E500S vorab erlaubt – immer strikt ohne Boot-HID und ohne Massenspeicher:

```text
allow id 0c26:0036 with-interface none-of { 03:01:* 08:*:* }
allow id 08bb:2901 with-interface none-of { 03:01:* 08:*:* }
allow id 08bb:2902 with-interface none-of { 03:01:* 08:*:* }
allow id 2166:600b with-interface none-of { 03:01:* 08:*:* }
allow id 0403:6001 serial "<DEINE-FTDI-SERIAL>" with-interface none-of { 03:01:* 08:*:* }
```

* **`0c26:0036`** = Icom IC-705 USB-CDC-ACM (CI-V + Data)
* **`08bb:2901` / `08bb:2902`** = TI PCM2901/2902 USB-Audio-Codec im IC-705
* **`2166:600b`** = Kenwood TH-D75E (im Gerät auf `COM + AF/IF Output` statt Mass Storage stellen!)
* **`0403:6001` + `<DEINE-FTDI-SERIAL>`** = exakt mein eigenes Takamatsu-FTDI-Kabel für den SHARP PC-E500S (`python-pyserial` + `HAMLOG.BAS`/`plink_server.py`/`csv_to_adif.py`).

Weil der IC-705 intern oft zusätzlich einen TI-USB-Hub (`0451:2046`) meldet und auf dem Congress vielleicht noch ein RTL-SDR, HackRF, Logic Analyzer oder ein ESP32-/RP2040-Badge angesteckt wird, habe ich mir den Helfer **`ham-usb-ctl`** (`/usr/local/sbin/ham-usb-ctl`) gebaut. Er prüft angesteckte Funk-/SDR-/Badge-Geräte und schaltet sie bei Bedarf dauerhaft in USBGuard frei – aber immer automatisch unter hartem Ausschluss von `03:01:*` (Tastatur/Maus) und `08:*:*` (Massenspeicher):

```bash
sudo ham-usb-ctl status        # USBGuard-Status + /dev/ic705*, /dev/thd75, /dev/pce500s
sudo ham-usb-ctl allow-radio   # angesteckte Funk-/SDR-/Badge-Geraete sicher freigeben
sudo ham-usb-ctl allow-id <NR> # gezielte permanente Freigabe einer USBGuard-ID
```

Und ein nettes Firewall-Detail am Rande: Wenn ich den IC-705 kabellos über WLAN mit **`wfview`** steuere, baut `wfview` ausgehende UDP-Verbindungen (`50001–50003`) auf – dank `ct state { established, related } accept` funktioniert das nahtlos durch meine strikte `nftables`-Firewall hindurch, ohne auch nur einen eingehenden Port öffnen zu müssen.

---

## 8. Lessons Learned: Alle 12 realen Stolpersteine, Helfer-Übersicht & Checkliste

Auf dem Papier klingt jedes Linux-Setup glatt. In der Realität habe ich bei dieser Einrichtung genau **zwölf echte Hürden** aus dem Weg geräumt – damit du nicht in dieselben Fallen läufst, hier alle zwölf gesammelt mit Ursache und Lösung:

1. **Arch Linux Ende 2026 – langsame Geo-Mirrors & verschwundene Pakete:** `geo.mirror.pkgbuild.com` lief mehrfach in Timeouts; außerdem gibt es `virtualbox-host-modules-arch` und `tilix` nicht mehr in den offiziellen Repos. **Lösung:** Feste deutsche Mirrors + `ParallelDownloads = 3`, `virtualbox-host-dkms` mit `linux-headers`, `tilix` aus dem AUR via `pikaur`.
2. **`bootctl install` im `arch-chroot` schreibt keinen UEFI-NVRAM-Eintrag:** Nach dem ersten Reboot tauchte `systemd-boot` nicht im Bootmenü auf. **Lösung:** Direkt aus dem Live-System heraus per `efibootmgr --create` den Eintrag `Linux Boot Manager` im NVRAM anlegen.
3. **`systemd-homed` + LightDM = Login-Schleife:** LightDM will `.Xauthority` in `/home/<user>` schreiben, bevor das LUKS2-Home überhaupt entschlüsselt ist. **Lösung:** `user-authority-in-system-dir=true` in `/etc/lightdm/lightdm.conf.d/50-cinnamon-homed.conf`.
4. **`systemd-homed` + GNOME Keyring (`login.keyring`):** `homectl passwd` aktualisiert Login- und LUKS2-Passwort, synchronisiert aber nicht `pam_gnome_keyring`. **Lösung:** Nach dem Passwortwechsel `~/.local/share/keyrings/login.keyring` sauber per `shred -u` entfernen (erledigt mein `~/passwoerter-aendern` direkt mit) – LightDM erzeugt beim nächsten Login automatisch einen passenden neuen Schlüsselbund.
5. **`nftables` `flush ruleset` zerschießt Docker-Networking:** Ein klassisches `flush ruleset` löscht beim Firewall-Reload auch alle `iptables-nft`-Chains von Docker (`DOCKER-FORWARD`, NAT). **Lösung:** Statt `flush ruleset` ausschließlich `table inet filter; delete table inet filter` verwenden.
6. **Unsignierte AUR-Firefox-Extensions werden abgelehnt:** Das AUR-Paket `firefox-extension-localcdn` baut eine unsignierte `.xpi`, die Release-Firefox aus Sicherheitsgründen blockiert. **Lösung:** Die Mozilla-signierte AMO-URL direkt über `ExtensionSettings` in `/etc/firefox/policies/policies.json` einbinden.
7. **VS Code ignoriert `locale.json` für die deutsche UI:** Trotz installiertem Sprachpaket blieb VS Code auf Englisch. **Lösung:** `"locale": "de"` gehört in `~/.vscode/argv.json`.
8. **`ffmpeg-full`, 2,6 GiB `cuda` & `sudo secure_path`:** `pikaur --noconfirm` lehnte das Ersetzen von `ffmpeg` ab, der FFmpeg-PGP-Key fehlte, `cuda` lud extrem langsam und `sudo` warf `/opt/cuda/bin` aus `PATH` (`nvcc: command not found`). **Lösung:** `cuda`-Paket über lokales Gigabit-LAN aus dem Pacman-Cache meines Haupt-Laptops herüberkopiert (1 min 45 s), PGP-Key `B4322F04D67658D8` importiert, `LC_ALL=C yes | pikaur -S --noedit --nodiff ffmpeg-full` und temporäres `sudoers`-Drop-in (`!secure_path`) mit Cleanup.
9. **YaCy-Restart-Loop & stündlicher KI-Logreport-CPU-Fresser:** Erst scheiterte der Containerstart an `root`-Rechten auf `/data/yacy/DATA` (`chown -R 100:101` nötig). Danach schickte YaCys Default `ai.logreport.enabled=true` stündlich 22.700 Logzeilen an Ollama und legte alle 4 CPU-Kerne minutenlang lahm. **Lösung:** `ai.logreport.enabled=false`, `ai.logreport.daily_compression.enabled=false` und `"logreport": false` in `yacy.conf`.
10. **`python-mcp` v2.4.0 Breaking Change:** Mein neuer YaCy-MCP-Server warf `ModuleNotFoundError: No module named 'mcp.server.fastmcp'`. **Lösung:** Seit `python-mcp 2.4.0` lautet der Import `from mcp.server.mcpserver import MCPServer`.
11. **Kleine CPU-LLMs (`qwen3:1.7b`) in OpenCode 2.6 – Prompt-Bloat, `mcp.servers`, Thinking-Loops & Stdin-Falle:** Der Standard-Agent `build` (~5.850 Tokens + ~20 Tools) überfordert 1.7B-Modelle und lässt 4B-Modelle 5 Minuten kalt starten; Thinking-Tokens kosten Minuten auf CPU; unter OpenCode 2.6 meldet `opencode mcp list` ohne den Wrapper `"mcp": { "servers": { ... } }` + `opencode reload` schlicht `No MCP servers configured`, und ohne `"*": false` bleiben alle Standard-Tools erlaubt; zudem braucht nicht-interaktives `opencode run` `</dev/null`, um nicht auf Stdin zu hängen. **Lösung:** Schlanker Default-Agent `40c3` mit `"*": false` + Whitelist (~2.166 Tokens), `mcp.servers` + `opencode reload` und `"reasoningEffort": "none"`.
12. **NetworkManager überschreibt globales `systemd-resolved`-DoT mit DHCP-DNS (und ignoriert `ignore-auto-dns` in `NetworkManager.conf`!):** Trotz `DNSOverTLS=yes` drückte NetworkManager den lokalen Router-DNS per Link-Vorrang hinein – und der verbreitete Versuch, `ipv4.ignore-auto-dns=yes` pauschal in `[connection]` von `NetworkManager.conf` zu setzen, wird stillschweigend verworfen (`NetworkManager --print-config` meldet `unknown key`). **Lösung:** `dns=none` und `systemd-resolved=false` in `/etc/NetworkManager/conf.d/30-dns-dot.conf` plus einmalig `sudo resolvectl revert <INTERFACE>` (alternativ `nmcli con mod` pro Profil).

---

### Meine 7 kleinen Helfer-Tools auf einen Blick

Damit die Härtung im Alltag nicht nervt, kapseln sieben kleine Skripte alle wiederkehrenden Handgriffe:

| Tool | Pfad | Aufgabe |
| :--- | :--- | :--- |
| **`passwoerter-aendern`** | `~/passwoerter-aendern` | Interaktiver 6-Schritte-Assistent für beide LUKS2-SSDs, `root`, `systemd-homed`, GNOME-Keyring & YaCy |
| **`dns-ctl`** | `/usr/local/sbin/dns-ctl` | Umschalten zwischen `strict` (100 % DoT) und `captive` (ICE/Hotel-Portal) + `status` |
| **`webcam-ctl`** | `/usr/local/sbin/webcam-ctl` | Status/Sperren/Aktivieren der Chicony-Webcam (USBGuard + `uvcvideo`) |
| **`cardreader-ctl`** | `/usr/local/sbin/cardreader-ctl` | Status/Sperren/Aktivieren des PCIe-SD-Kartenlesers (`rtsx_pci`) |
| **`ham-usb-ctl`** | `/usr/local/sbin/ham-usb-ctl` | USBGuard-Status & sichere Freigabe angesteckter Funk-/SDR-/Badge-Geräte (ohne HID/Storage) |
| **`scan-malware`** | `/usr/local/bin/scan-malware` | On-Demand-ClamAV-Scan (auch per Rechtsklick in Nemo, 0 RAM im Leerlauf) |
| **`yacy-mcp-server`** | `/usr/local/bin/yacy-mcp-server` | Lokaler stdio-MCP-Server (`python-mcp 2.4.0`) für den privaten YaCy-Index |

### Kompakter Befehls-Spickzettel für unterwegs

```bash
# DNS: Standard 100 % DoT; fuer ICE/Hotel kurzzeitig Captive-Modus
sudo dns-ctl status
sudo dns-ctl captive
sudo dns-ctl strict

# Hardware-Toggles & USBGuard
sudo webcam-ctl status
sudo cardreader-ctl status
sudo ham-usb-ctl status
sudo ham-usb-ctl allow-radio
sudo usbguard list-devices
sudo usbguard allow-device <ID>       # temporaer bis Reboot

# Offline-KI & Suche
yacy-stop && yacy-start               # YaCy pausieren / starten (Akku sparen)
opencode                              # lokaler 40c3-Agent mit YaCy + Glances MCP

# Gesundheitscheck vor Ort
chronyc tracking
sbctl status
sudo nft list ruleset
arch-audit -u
```

### Finale Vor-Abfahrt-Checkliste für Hamburg

* **Finalen Lockdown abschließen:** strikte `/etc/nftables.conf` ohne SSH-Ausnahme laden (`nft -c` + `nft -f`), temporäre `sshd`-Config entfernen und `sshd.service` deaktivieren + stoppen.
* **Alle temporären Passwörter lokal wechseln:** `~/passwoerter-aendern` einmal komplett durchlaufen (NVMe-LUKS2, SATA-LUKS2-Backup-Slot, `root` sperren, `do3eet`-`homed`, Keyring zurücksetzen, YaCy-Admin-Passwort).
* **Einmal komplett neu starten**, damit `wireless-regdb=DE`, `qt6ct`, `uucp`-Gruppe und der frische GNOME-Schlüsselbund aktiv sind.
* **Drei kurze Praxistests vor der Abreise:**
  1. `systemctl hibernate` einmal durchtesten und prüfen, ob der Laptop sauber aus dem verschlüsselten 20-GiB-Swapfile aufwacht.
  2. IC-705, TH-D75E und das FTDI-Kabel für den SHARP PC-E500S einmal anstecken und `sudo ham-usb-ctl status` prüfen.
  3. Unter `http://127.0.0.1:8090` kontrollieren, dass 40C3-Hub, Fahrplan, `help.ccc.de`, Eventphone, Chaoswelle, `do3eet.pages.dev` sowie Python-/`uv`-Doku frisch im lokalen YaCy-Index liegen.

---

## 9. Nach dem 40C3: Rückbau, Crypto-Shredding & sauberer Reset

Weil der Laptop nur geliehen ist (und man ein Congress-Gerät nach dem Event ohnehin wieder spurlos zurücksetzen möchte), gehört zu einer guten Nachbauanleitung auch der **saubere Rückbau**. Dank dreifacher Vollverschlüsselung dauert das komplette, kryptografisch sichere Löschen keine zwei Minuten – einen wichtigen Punkt vergessen aber viele bei eigenen Secure-Boot-Schlüsseln:

### 1. Eigene 40C3-Daten sichern (optional)
Vor dem Löschen ziehe ich mir ausschließlich das herunter, was ich behalten möchte – z. B. Amateurfunk-Logs (`WSJT-X`, `QSSTV`, `SHARP PC-E500S` ADIF/CSV), Notizen, heruntergeladene Vorträge (`yt-dlp`) oder eigene Skript-Anpassungen.

### 2. Eigene Secure-Boot-Keys & NVRAM-Eintrag entfernen (extrem wichtig bei Leihgeräten!)
Wenn ich den Laptop einfach lösche und mit meinen eigenen `sbctl`-Schlüsseln im UEFI zurückgebe, verweigert die Firmware beim nächsten Windows- oder Linux-Installer den Boot! Deshalb setze ich Secure Boot **noch vor dem Löschen** wieder sauber zurück:

```bash
# 1. Eigene sbctl-Schlüssel aus dem UEFI entfernen (versetzt UEFI in den Setup Mode)
sudo sbctl reset

# 2. Eigenen "Linux Boot Manager"-NVRAM-Eintrag aufräumen
efibootmgr
sudo efibootmgr -b <BOOTNUM> -B
```

Anschließend gehe ich einmal kurz ins UEFI-Menü (`systemctl reboot --firmware-setup`) und wähle unter *Security → Secure Boot* **`Restore Factory Keys`** (bzw. *Install Default Secure Boot Keys*). Damit ist das UEFI wieder exakt im Werkszustand und bootet jedes Standard-Betriebssystem anstandslos.

### 3. Crypto-Shredding beider SSDs aus einem Live-ISO
Statt stundenlang mit Nullen oder Zufallsdaten auf den SSDs herumzuschreiben, nutze ich den größten Vorteil unserer LUKS2-Vollverschlüsselung: Durch das unwiderrufliche Vernichten der LUKS2-Keyslots (`cryptsetup erase`) werden System, verschlüsseltes Hibernate-Swapfile, `systemd-homed`-Container und `/data` in Sekundenbruchteilen kryptografisch unlesbar. Danach fliegen auch die unverschlüsselte EFI-Partition (`/boot`) sowie die Partitionstabellen weg, und ein abschließendes `blkdiscard` gibt sämtliche Flash-Blöcke frei:

```bash
# Aus einem gebooteten Live-ISO (z. B. Arch Linux):

# 1. Alle LUKS2-Keyslots beider SSDs sofort vernichten (Crypto-Shredding)
cryptsetup erase /dev/nvme0n1p2
cryptsetup erase /dev/sda1

# 2. Dateisystem-Signaturen inkl. EFI (/boot mit UKIs) und GPT komplett entfernen
wipefs -a /dev/nvme0n1p1 /dev/nvme0n1p2 /dev/nvme0n1
wipefs -a /dev/sda1 /dev/sda
sgdisk --zap-all /dev/nvme0n1
sgdisk --zap-all /dev/sda

# 3. Alle SSD-Blöcke per TRIM/Discard sauber freigeben (optional zusätzlich nvme format --ses=1)
blkdiscard /dev/nvme0n1
blkdiscard /dev/sda
```

*(Falls du ein Gerät mit nur einer SSD hast, führst du die Schritte einfach ohne `/dev/sda` aus.)*

### 4. Rückgabe-Check
* Falls vereinbart, ein frisches Standard-OS aufspielen – oder das Gerät komplett blank übergeben.
* Kurz physisch prüfen: Keine vergessenen USB-Dongles oder SD-Karten im Gehäuse, Netzteil eingepackt – und weil die Webcam sauber per Software statt mit Klebeband gesperrt war, gibt es nicht einmal Klebereste am Displayrahmen.

---

Damit steht mein `do3eet-40c3`: ein unscheinbares, geliehenes 14-Zoll-Schul-Notebook, das verschlüsselt, stealth im Netz, physisch dicht, 100 % offline-fähig, funkbereit und nach dem Congress in zwei Minuten wieder spurlos im Werkszustand ist – ganz ohne Cloud-Zwang. Wenn du Teile davon nachbaust oder selbst noch clevere Congress-Härtungstipps hast, schreib sie gern unten in die Kommentare – vielleicht sieht man sich ja auf dem 40C3 in Hamburg! 73 de DO3EET.
