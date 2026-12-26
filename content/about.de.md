+++
title = 'About'
draft = false
aliases = ["about-me", "contact", "impressum"]
author = "Frank Tornack"
menu = 'main'
+++

Verantwortlich für den Inhalt dieser privaten Website mit Ausnahme der Kommentare:

    Frank Tornack
    Badstraße 7
    04668 Grimma

Dies gilt ebenfalls für die ergänzende Domain `do3eet-media.dreamofjapan.de`, welche zur Bereitstellung von Medieninhalten (Bilder) dieser Webseite verwendet wird.

Sie erreichen mich am besten über meine E-Mail am rechten Seitenrand.

## Framework
Hugo ist ein statisches Webseiten-Framework, das auf Golang basiert. Eine statische Webseite ist eine Website, deren Seiten aus einer festen Anzahl vorgefertigter Dateien bestehen, die aus HTML, CSS und JavaScript bestehen. Eine statische Website hat keine serverseitige Verarbeitung im Backend und keine Datenbank.

## Quellcode
Der Quellcode dieser privaten Website liegt auf Github und kann dort eingesehen werden. Die Umsetzung der Website erfolgt mithilfe von Hugo, einem Open-Source-Statiksite-Generator. Hugo wandelt den auf Github hinterlegten Quellcode in statische HTML-, CSS- und JavaScript-Dateien um, die für die Anzeige im Webbrowser optimiert sind. Dieser Prozess ermöglicht eine effiziente und schnelle Bereitstellung der Inhalte, während gleichzeitig eine klare Trennung von Inhalt und Darstellung gewährleistet wird. In Hinblick auf den HTML-Quellcode möchten wir darauf hinweisen, dass der Inhaltsverantwortliche keinen direkten Einfluss auf den generierten HTML-Quellcode hat, da dieser durch den Hugo-Generator automatisch erstellt wird. Der Fokus des Inhaltsverantwortlichen liegt vorrangig auf der Erstellung und Pflege der inhaltlichen Komponenten der Website. Bei Fragen oder Anmerkungen bezüglich des HTML-Quellcodes empfehlen wir, sich direkt an den Entwickler oder Maintainer des Hugo-Themas zu wenden.

Zusätzlich verwende ich ein kleines clientseitiges JavaScript, um das Design dieser Website (Terminal-Optik) zu personalisieren. Dieses Skript erkennt den von Ihnen verwendeten Browser und den Hostnamen, um den Header im Terminal-Stil anzuzeigen (z.B. `[Firefox@do3eet.pages.dev /var/www]#`). Ein weiteres kleines Easter-Egg aktiviert sich, wenn die Seite längere Zeit (5 Minuten) ohne Interaktion geöffnet bleibt – als kleine Hommage an alte Monitore erscheint dann ein "Achievement" für einen (natürlich simulierten) Screen Burn-In. Wer ganz nach unten scrollt, findet zudem die "Quelle der Wahrheit". Dabei werden **keine** Daten gespeichert, protokolliert oder an mich oder Dritte übertragen; der Vorgang findet ausschließlich lokal in Ihrem Browser statt – maximal ein "Antiker" schaut Ihnen dabei vielleicht über die Schulter.

## FITS-Viewer (Astronomische Bilddaten)
Auf manchen Seiten (z. B. Beiträgen über mein ZWO Seestar Smart-Teleskop) kommt ein interaktiver FITS-Viewer zum Einsatz. Dieser Viewer wurde speziell für diese Website entwickelt und läuft **vollständig clientseitig** in Ihrem Webbrowser:
- Die astronomischen Bilddateien (`.fit`/`.fits`) werden vom Webserver geladen und direkt in Ihrem Browser per JavaScript entpackt, gestreckt (MTF) und auf einem Canvas-Element gerendert.
- Es findet **keinerlei Datenübertragung** von Bildinhalten, Metadaten oder persönlichen Einstellungen an mich oder Dritte statt. Sämtliche Anpassungen (Helligkeit, Kontrast, Farbkanäle) geschehen lokal.
- Der Button zur Weiterleitung an **Stellarium Web** ist ein normaler ausgehender Link. Dem Link werden lediglich die im FITS-Header enthaltenen Metadaten (Objektname, Aufnahmezeitpunkt sowie die GPS-Koordinaten des Aufnahmeorts) als URL-Parameter übergeben, damit Stellarium die korrekte Sternenkonstellation für diesen Moment und Ort simulieren kann.

## Interaktive Blog-Widgets, WiFi-Datenbank & Umgebungslichtsensor
In einzelnen Beiträgen (z. B. zur Japanreise) sowie auf der `/wifi/`-Seite kommen kleine interaktive HTML-/JavaScript-Widgets wie eine animierte Aufzugsanzeige, eine digitale Steinlaterne oder der QR-Code- und Konfigurations-Generator für WLAN-Profile zum Einsatz. Auch diese laufen **ausschließlich lokal** in Ihrem Webbrowser:
- Das Steinlaternen-Widget versucht – sofern Ihr Browser die `AmbientLightSensor`-API unterstützt und Sie dies freigegeben haben – die Umgebungshelligkeit auszulesen, um bei Dunkelheit (unter 50 Lux) die Flamme automatisch einzuschalten.
- Ist kein Lichtsensor verfügbar oder blockiert, greift das Widget stattdessen lokal auf die Systemuhrzeit Ihres Browsers zurück (Flamme zwischen 20:00 und 07:00 Uhr aktiv).
- Auf der `/wifi/`-Seite werden WLAN-QR-Codes (über eine lokal gehostete `qrcode.min.js`-Bibliothek ohne externes CDN) sowie Linux- (`.nmconnection`) und Apple-Profile (`.mobileconfig`) vollständig lokal im Browser erzeugt.
- Es werden **keinerlei** Sensorwerte, Helligkeitsdaten, Uhrzeiten oder generierte Profile gespeichert, protokolliert oder an mich bzw. Dritte übertragen.

## HTTP Header
Zusammenfassend lässt sich sagen, dass diese Header zusammenarbeiten, um ein sichereres Browsing-Erlebnis zu schaffen, indem sie verschlüsselte Verbindungen erzwingen, Clickjacking-Angriffe verhindern, die Zugriffsrechte für Geräte kontrollieren, vor XSS-Angriffen schützen und genau einschränken, von wo die Website Ressourcen laden darf.

### Strict-Transport-Security: max-age=31536000; includeSubDomains
Dieser Header (HSTS – HTTP Strict Transport Security) weist den Browser an, diese Website und ihre Subdomains für ein Jahr (31.536.000 Sekunden) ausschließlich über eine verschlüsselte HTTPS-Verbindung aufzurufen. Selbst wenn ein Link per `http://` angeklickt wird, wechselt der Browser automatisch auf `https://`, bevor überhaupt eine unverschlüsselte Anfrage gesendet wird.

### X-Frame-Options: DENY
Diese Kopfzeile teilt dem Browser mit, dass diese Website nicht innerhalb eines Frames auf einer anderen Website geladen werden soll. Dies hilft, Clickjacking-Angriffe zu verhindern, bei denen eine böswillige Website Sie dazu verleitet, auf etwas zu klicken, indem sie die legitime Website in ihren Frame einbietet. Sollten Sie meine Website trotzdem in einem Frame sehen, würde ich mich über eine Meldung freuen. Ausgenommen von dieser Meldebitte ist [Archive.org](https://web.archive.org/).

### Permissions-Policy: camera=(), microphone=(), geolocation=()
Dieser Header gibt die Berechtigungsrichtlinie des Browsers für den Zugriff auf bestimmte Funktionen auf Ihrem Gerät an. In diesem Fall wird der Zugriff auf die Kamera, das Mikrofon und die Geolokalisierung für diese Website verweigert. Damit stelle ich sicher keinen Zugriff auf diese Informationen zu haben.

### Referrer-Policy: strict-origin-when-cross-origin
Diese Kopfzeile steuert, wie die von Ihnen besuchte Website auf die Referrer-Informationen zugreifen kann. Die Referrer-Informationen teilen der Website mit, woher Sie kommen (die zuvor besuchte Website). Mit dieser Einstellung wird sichergestellt, dass die Referrer-Informationen nur dann an den Server zurückgesendet werden, wenn Sie die Website vom selben Ursprung aus besuchen. Dies trägt zum Schutz der Privatsphäre der Nutzer bei, indem die Menge der Informationen, die Websites über Ihren Browserverlauf verfolgen können, begrenzt wird. Die Origin, also die Domain bleibt sichtbar.

### Content-Security-Policy
Dies ist der komplexeste Header und definiert eine Content Security Policy (CSP). Eine CSP schränkt genau ein, von welchen Quellen der Browser Ressourcen (wie Skripte, Stylesheets, Schriftarten, Bilder, Medien oder Frames) laden darf. Der veraltete Header `X-XSS-Protection` wird bewusst **nicht** mehr gesendet, da moderne Browser den alten XSS-Auditor entfernt haben und OWASP sowie MDN stattdessen ausdrücklich auf eine restriktive CSP verweisen.

Im Einzelnen gelten folgende Regeln:
- **Standard & Schutz vor Missbrauch (`default-src 'self'`, `object-src 'none'`, `base-uri 'self'`, `form-action 'self'`, `frame-ancestors 'none'`, `upgrade-insecure-requests`):** Standardmäßig sind nur Ressourcen vom eigenen Ursprung erlaubt; Plugins/Objekte sowie das Einbetten der Seite in fremde Frames sind untersagt, `<base>`-Tags und Formulare sind auf die eigene Domain beschränkt, und unsichere HTTP-Anfragen werden automatisch auf HTTPS aufgewertet.
- **Skripte & Worker (`script-src`, `worker-src`):** Eigene lokal gehostete Skripte (u. a. FITS-Viewer und der QR-Code-Generator auf `/wifi/`), notwendige Inline-Skripte (`'unsafe-inline'`) für das Terminal-Design und lokale Widgets, `cdn.jsdelivr.net` für MathJax (wird automatisch nur auf Seiten mit mathematischen Formeln in exakt gepinnter Version mit Subresource Integrity / SRI-Prüfsumme geladen), `giscus.app` für die Kommentarfunktion sowie Web-Worker über `'self'`/`blob:`.
- **Styles & Schriftarten (`style-src`, `font-src`):** Eigene Styles/Fonts, Inline-Styles (u. a. für mathematische Formeln), `cdnjs.cloudflare.com` (Icons/Schriftarten), `cdn.jsdelivr.net` (MathJax-Schriftarten) und `giscus.app`.
- **Bilder & Medien (`img-src`, `media-src`):** Eigene Dateien, `do3eet-media.dreamofjapan.de` (Cloudflare R2 für Fotos/Audio), `https://ipfs.io` (bewusst ausschließlich als Ausweichspeicher für Bilder und Medien freigegeben – ausdrücklich **nicht** für Skripte oder Stylesheets), Profilbilder aus eingebetteten Mastodon-Beiträgen (`files.mastodon.social`, `waldvogel.family`) sowie `data:`/`blob:` für lokal erzeugte QR-Codes und Canvas-Grafiken.
- **Einbettungen & Verbindungen (`frame-src`, `connect-src`):** Frames sind ausschließlich für `giscus.app` (Kommentare), `tube.tchncs.de` (PeerTube) und `www.youtube-nocookie.com` (YouTube im erweiterten Datenschutzmodus) erlaubt. Datenabrufe (`connect-src`) sind auf `'self'`, `do3eet-media.dreamofjapan.de` (Laden von FITS-Dateien im Browser), `giscus.app` und `cdn.jsdelivr.net` beschränkt.

#### Hinweis zur IP-Übertragung
Beim Laden von Ressourcen von externen Diensten wie `cdnjs.cloudflare.com` (Fonts/Icons), `cdn.jsdelivr.net` (MathJax), `giscus.app` (Kommentare) oder – falls Medien darüber bereitgestellt werden – `ipfs.io` wird Ihre IP-Adresse an die jeweiligen Anbieter übertragen. Die QR-Code-Bibliothek auf `/wifi/` wird hingegen lokal von dieser Website ausgeliefert und erzeugt keine Verbindung zu externen CDNs. Für Nutzer, die externe CDN-Aufrufe weiter minimieren möchten, empfehle ich Browser-Erweiterungen wie **Decentraleyes** oder **LocalCDN**, die gängige Web-Bibliotheken lokal im Browser bereitstellen.

### X-Content-Type-Options: nosniff
Der HTTP-Header `X-Content-Type-Options: nosniff` ist eine Sicherheitsmaßnahme, die Webserver einsetzen können, um Browser anzuweisen, den deklarierten Content-Type einer Ressource nicht zu "erraten" oder zu ändern.

### Cross-Origin-Opener-Policy: same-origin
Der HTTP-Header `Cross-Origin-Opener-Policy: same-origin` ist eine Sicherheitsmaßnahme, die Webseitenbetreibern mehr Kontrolle darüber gibt, wie ihre Webseite mit anderen Webseiten interagiert, die sie möglicherweise geöffnet haben oder die sie geöffnet haben. Im Wesentlichen hilft dieser Header, eine Webseite von potenziell bösartigen externen Webseiten zu isolieren.

### Cross-Origin-Resource-Policy: same-origin
Der HTTP-Header `Cross-Origin-Resource-Policy: same-origin` ist eine Sicherheitsrichtlinie, die Webserver verwenden können, um zu kontrollieren, welche Ursprünge (Websites) ihre Ressourcen einbetten oder laden dürfen. Wenn dieser Header auf `same-origin` gesetzt ist, bedeutet das, dass die Ressource nur von Webseiten geladen werden darf, die exakt denselben Ursprung haben (gleiches Schema, gleicher Hostname und gleicher Port).

## Kommentarfunktion
Die Kommentarfunktion auf dieser privaten Website wird über Github bereitgestellt. Für die Verarbeitung von personenbezogenen Daten im Rahmen der Kommentarfunktion ist der Betreiber der Github-Plattform verantwortlich. Bitte beachten Sie die Datenschutzbestimmungen von Github unter:
- [Datenschutzrichtlinien Deutsch](https://docs.github.com/de/site-policy/privacy-policies)
- [Data protection policy English](https://docs.github.com/en/site-policy/privacy-policies)

## Mastodon-Einbettungen
Auf dieser Website werden gelegentlich Kurznachrichten ("Toots") aus dem dezentralen Mastodon-Netzwerk eingebettet. Beim Anzeigen dieser Beiträge werden die Textinhalte serverseitig geladen, die Profilbilder (Avatare) der Autoren jedoch direkt von der jeweiligen Mastodon-Instanz (z. B. `mastodon.social`) in Ihren Browser geladen. Dabei wird Ihre IP-Adresse an den Server der Mastodon-Instanz übertragen.

## Youtube-Einbettung
Die auf dieser Website verwendeten eingebetteten YouTube-Videos unterliegen dem Urheberrecht von YouTube und den jeweiligen Rechteinhabern. Die Einbettung erfolgt im erlaubten Rahmen der YouTube-Nutzungsbedingungen.

Auf unserer Website verwende ich eingebettete YouTube-Videos, um Ihnen multimediale Inhalte bereitzustellen. Wenn Sie eine Seite mit einem eingebetteten YouTube-Video besuchen, wird eine Verbindung zu den Servern von YouTube hergestellt. Dabei wird YouTube darüber informiert, welche Seiten Sie besuchen.

Bitte beachten Sie, dass YouTube eigene Datenschutzrichtlinien hat, auf die ich keinen Einfluss haben. Wenn Sie ein YouTube-Video abspielen, können von YouTube Cookies auf Ihrem Endgerät gespeichert werden. Ich habe jedoch keinen Einfluss auf die Art und den Umfang der durch YouTube erhobenen Daten.

Um Ihre Privatsphäre zu schützen, habe ich die Einbettung von YouTube-Videos so konfiguriert, dass sie den erweiterten Datenschutzmodus von YouTube verwenden. Bitte beachten Sie, dass der erweiterte Datenschutzmodus von YouTube möglicherweise erst dann aktiviert wird, wenn Sie das Video abspielen. Die Datenübertragung an YouTube kann jedoch auch ohne aktive Video-Wiedergabe stattfinden.

## PeerTube-Einbettung
Auf dieser Website werden Videos von der Plattform PeerTube eingebettet. PeerTube ist eine dezentrale Videoplattform, die auf dem Peer-to-Peer-Prinzip basiert. Das bedeutet, dass die Videos normalerweise nicht nur von einem Server, sondern auch von anderen Zuschauern geladen werden können. Der P2P-Teil (das Teilen des Videos durch Ihren Browser) ist für diese Einbettungen nach bestem Wissen und Gewissen abgeschaltet. Der PeerTube-Server-Betreiber sieht aber trotzdem Ihre IP und Browserdaten.
### Datenverarbeitung durch PeerTube
- Ihre IP-Adresse
- Ihr Browsertyp und Ihre Browsereinstellungen
- Das Betriebssystem Ihres Geräts
- Die Referrer-URL (die URL der Website, von der Sie auf das Video gekommen sind)
- Datum und Uhrzeit des Abrufs des Videos
- Die Dauer der Wiedergabe des Videos
- Ob Sie das Video vollständig angesehen haben

## Privater Charakter der Website
Diese Webseite ist ein rein privates, nicht-kommerzielles Projekt. Sie dient ausschließlich der Darstellung meiner persönlichen Hobbys (Amateurfunk, Linux, Technik, Reisen) und dem informellen Austausch. Es werden keinerlei wirtschaftliche Interessen verfolgt.

## Hosting
Cloudflare dient als Content Delivery Network (CDN), Hosting und bietet Sicherheits- und Performance-Verbesserungen für die Bereitstellung dieser Website. Beachten Sie, dass die Hosting-Infrastruktur von Cloudflare genutzt wird, um die Verfügbarkeit und Geschwindigkeit der Website zu optimieren. Cloudflare erhebt dabei möglicherweise anonymisierte statistische Daten über den Zugriff auf diese Website. Für weitere Informationen zu den Datenschutzpraktiken von Cloudflare verweise ich auf deren Datenschutzrichtlinien: 
- [Cloudflare Privacy Policy](https://www.cloudflare.com/privacypolicy/)

Bei spezifischen Fragen zur Datenverarbeitung durch die Cloudflare-Infrastruktur (z.B. globale Sicherheits-Logs) können Sie sich direkt an den Datenschutzbeauftragten von Cloudflare wenden: `privacy@cloudflare.com`. Die EU-Vertretung von Cloudflare ist die Cloudflare Germany GmbH, Rosental 7, 80331 München.

## Datenschutzrechte (DSGVO)
Auch wenn dies eine private Webseite ist, nehme ich den Schutz Ihrer Daten ernst. Nach der DSGVO haben Sie folgende Rechte bezüglich der (technisch unvermeidbaren) Verarbeitung Ihrer Daten (z.B. IP-Adresse beim Seitenaufruf):
- **Auskunft (Art. 15 DSGVO):** Sie können erfahren, welche Daten technisch bedingt kurzzeitig verarbeitet werden.
- **Berichtigung, Löschung & Widerspruch (Art. 16, 17, 21 DSGVO):** Sie können die Korrektur oder Löschung Ihrer Daten verlangen oder der Verarbeitung widersprechen.

Bitte richten Sie entsprechende Anfragen primär an mich (siehe Kontakt oben). Da ich selbst keine Nutzerdatenbank führe und IP-Logs durch den Hoster in der Regel nach spätestens 7 Tagen gelöscht oder anonymisiert werden, ist der Umfang der bei mir vorhandenen Daten minimal.

## Datenschutz im Zusammenhang mit Cloudflare SSL-Zertifikaten
Die Verwendung von Cloudflare SSL-Zertifikaten dient dem Schutz der übermittelten Daten zwischen dem Nutzer und dieser Website. SSL (Secure Sockets Layer) gewährleistet eine verschlüsselte Kommunikation, die die Vertraulichkeit und Integrität der übertragenen Informationen sicherstellt. Cloudflare verpflichtet sich in der Regel dazu, die Privatsphäre der Nutzer zu respektieren und die geltenden Datenschutzbestimmungen einzuhalten. Bei der Nutzung von Cloudflare SSL-Zertifikaten können jedoch bestimmte anonymisierte Informationen über den Datenverkehr erfasst werden, um die Performance, Sicherheit und Analyse der Website zu verbessern. Es ist ratsam, die Datenschutzbestimmungen von Cloudflare zu konsultieren, um detaillierte Informationen darüber zu erhalten, welche Daten erfasst werden, wie sie verarbeitet werden und welche Schutzmaßnahmen getroffen sind.
- [Cloudflare Privacy Policy](https://www.cloudflare.com/privacypolicy/)

## Haftungsausschluss
Die Inhalte dieser privaten Website wurden mit größter Sorgfalt erstellt. Für die Richtigkeit, Vollständigkeit und Aktualität der Inhalte kann jedoch keine Gewähr übernommen werden. Ich als Betreiber bin nicht verpflichtet, übermittelte oder gespeicherte fremde Informationen zu überwachen oder nach Umständen zu forschen, die auf eine rechtswidrige Tätigkeit hinweisen. Verpflichtungen zur Entfernung oder Sperrung der Nutzung von Informationen nach den allgemeinen Gesetzen bleiben hiervon unberührt. Eine diesbezügliche Haftung ist jedoch erst ab dem Zeitpunkt der Kenntnis einer konkreten Rechtsverletzung möglich. Bei Bekanntwerden von entsprechenden Rechtsverletzungen werde ich die betreffenden Inhalte umgehend entfernen.
