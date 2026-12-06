# ToDo

## Videos auf PeerTube migrieren

- [ ] **Risshaku-ji (Yamadera) Zeitraffer-Video auf PeerTube hochladen**
  - **Beitrag:** `content/post/JapanNovember2026-RisshakujiUndSendaiTag1/index.de.md`
  - **Aktuell gehostet auf Cloudflare R2:** `DO3EET-r3:do3eet-assets/posts/JapanNovember2026-RisshakujiUndSendaiTag1/PXL_20261127_025556669.mp4` (1080p AV1, 4,4 MiB, ohne Ton/Metadaten)
  - **Aufgaben:**
    1. Video auf PeerTube (`tube.tchncs.de`) hochladen.
    2. Den `<video>`-Block in `content/post/JapanNovember2026-RisshakujiUndSendaiTag1/index.de.md` durch das PeerTube-`<iframe>` ersetzen (mit `p2p=0`, wie in den anderen Beiträgen).
    3. Danach die Videodatei auf R2 löschen, um Free-Tier-Speicher und Requests zu sparen:
       ```bash
       rclone deletefile DO3EET-r3:do3eet-assets/posts/JapanNovember2026-RisshakujiUndSendaiTag1/PXL_20261127_025556669.mp4 --s3-no-check-bucket
       ```

- [ ] **Kōriyama Abendverkehr-Video auf PeerTube hochladen**
  - **Beitrag:** `content/post/JapanNovember2026-KoriyamaAizu/index.de.md`
  - **Aktuell gehostet auf Cloudflare R2:** `DO3EET-r3:do3eet-assets/posts/JapanNovember2026-KoriyamaAizu/PXL_20261124_084804283.mp4` (1080p AV1, 4,0 MiB, ohne Ton/Metadaten)
  - **Aufgaben:**
    1. Video auf PeerTube (`tube.tchncs.de`) hochladen.
    2. Den `<video>`-Block in `content/post/JapanNovember2026-KoriyamaAizu/index.de.md` durch das PeerTube-`<iframe>` ersetzen (mit `p2p=0`, wie in den anderen Beiträgen).
    3. Danach die Videodatei auf R2 löschen, um Free-Tier-Speicher und Requests zu sparen:
       ```bash
       rclone deletefile DO3EET-r3:do3eet-assets/posts/JapanNovember2026-KoriyamaAizu/PXL_20261124_084804283.mp4 --s3-no-check-bucket
       ```

- [ ] **Utsunomiya Nacht-Zeitraffer auf PeerTube hochladen**
  - **Beitrag:** `content/post/JapanNovember2026-Utsunomiya/index.de.md`
  - **Aktuell gehostet auf Cloudflare R2:** `DO3EET-r3:do3eet-assets/posts/JapanNovember2026-Utsunomiya/PXL_20261123_075050956.mp4` (1080p AV1, 3,58 MiB, ohne Ton/Metadaten)
  - **Aufgaben:**
    1. Video auf PeerTube (`tube.tchncs.de`) hochladen.
    2. Den `<video>`-Block in `content/post/JapanNovember2026-Utsunomiya/index.de.md` durch das PeerTube-`<iframe>` ersetzen (mit `p2p=0`, wie in den anderen Beiträgen).
    3. Danach die Videodatei auf R2 löschen, um Free-Tier-Speicher und Requests zu sparen:
       ```bash
       rclone deletefile DO3EET-r3:do3eet-assets/posts/JapanNovember2026-Utsunomiya/PXL_20261123_075050956.mp4 --s3-no-check-bucket
       ```

## Japan Nov/Dez 2026 Zusammenfassungsbeitrag

- [ ] **Entwurf nach Rückkehr in Deutschland vervollständigen und veröffentlichen**
  - **Beitrag (Entwurfsstatus):** Mehrseitiger Zusammenfassungsbeitrag zur Japanreise Nov/Dez 2026 in `content/post/JapanNovember2026-Zusammenfassung/index.de.md` sowie `content/japan2026-zusammenfassung/*.de.md` (derzeit als Entwurf mit `draft = true` und deutscher Zeitzone `+01:00` für die Veröffentlichung nach der Rückkehr in Deutschland vorbereitet). Der **Sapporo-Tag (05.12.2026)** ist direkt in diese Zusammenfassung integriert (kein eigener Einzelpost).
  - **Lokale Vorschau während der Entwurfsphase:** `hugo server -D`
  - **Aufgaben:**
    1. Den letzten Reisetag / die Rückreise nach Deutschland (**06.12.2026**) im Zusammenfassungsbeitrag ergänzen – samt eventueller weiterer besuchter Aussichten (mit Höhe ü. NN und Bodenlevel/AGL im interaktiven Höhenvergleich) sowie dem abschließenden Reise-Fazit.
    2. Die Bilder vom **Sapporo-Tag (05.12.2026)** sowie etwaige Abschluss-/Rückreisebilder auf Cloudflare R2 hochladen und anschließend die zugehörigen `{{< imgwebp ... >}}`-Shortcodes im Zusammenfassungsbeitrag nachziehen.
    3. Alle offenen Entwurfs-Platzhalter (`[ENTWURF-TODO]`) und Hinweise im Beitrag bzw. den zugehörigen Daten entfernen/aktualisieren.
    4. Vor der Veröffentlichung in allen 5 Kapitel-Dateien (`content/post/JapanNovember2026-Zusammenfassung/index.de.md` und `content/japan2026-zusammenfassung/*.de.md`) `draft = false` setzen und das finale Veröffentlichungsdatum (`date` / `lastmod` mit `+01:00`) abgleichen.
    5. Anschließend bei Bedarf die englische Übersetzung (`index.en.md` bzw. entsprechende `.en.md`-Dateien) ergänzen.
    6. Erst nach vollständiger Ergänzung (und erfolgreicher Prüfung mit `hugo`) den fertigen Beitrag ins Git committen.

