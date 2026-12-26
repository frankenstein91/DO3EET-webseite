+++
title = 'About'
draft = false
aliases = ["about-me", "contact", "impressum"]
author = "Frank Tornack"
menu = 'main'
+++

Responsible for the content of this private website, with the exception of comments:

    Frank Tornack
    Badstraße 7
    04668 Grimma

This also applies to the complementary domain `do3eet-media.dreamofjapan.de`, which is used to provide media content (images) for this website.

You can best reach me via my email address on the right sidebar.

## Framework
Hugo is a static website framework based on Golang. A static website is a website whose pages consist of a fixed number of pre-made files, consisting of HTML, CSS, and JavaScript. A static website has no server-side processing in the backend and no database.

## Source Code
The source code of this private website is available on Github and can be viewed there. The website is implemented using Hugo, an open-source static site generator. Hugo converts the source code stored on Github into static HTML, CSS, and JavaScript files that are optimized for display in a web browser. This process enables efficient and fast delivery of content while ensuring a clear separation of content and presentation. With regard to the HTML source code, we would like to point out that the person responsible for the content has no direct influence on the generated HTML source code, as it is automatically created by the Hugo generator. The focus of the content manager is primarily on the creation and maintenance of the website's content components. If you have any questions or comments regarding the HTML source code, we recommend contacting the developer or maintainer of the Hugo theme directly.

Additionally, I use a small client-side JavaScript to personalize the design of this website (terminal look). This script detects the browser you are using and the hostname to display the header in terminal style (e.g., `[Firefox@do3eet.pages.dev /var/www]#`). Another small Easter egg activates if the page remains open without interaction for a longer period (5 minutes) – as a small homage to old monitors, an "achievement" for a (simulated, of course) screen burn-in will then appear. Those who scroll all the way to the bottom will also find the "Ark of Truth". **No** data is stored, logged, or transmitted to me or third parties; the process takes place exclusively locally in your browser – at most, an "Ancient" might be looking over your shoulder.

## FITS Viewer (Astronomical Image Data)
On some pages (e.g., posts about my ZWO Seestar smart telescope), an interactive FITS viewer is used. This viewer was specially developed for this website and runs **entirely client-side** in your web browser:
- The astronomical image files (`.fit`/`.fits`) are loaded from the webserver and unpacked, stretched (MTF), and rendered on a canvas element directly in your browser using JavaScript.
- There is **no data transmission** of image contents, metadata, or personal settings to me or third parties. All adjustments (brightness, contrast, color channels) take place locally.
- The button to redirect to **Stellarium Web** is a standard outgoing link. The metadata contained in the FITS header (object name, time of observation, and the GPS coordinates of the observing site) are simply passed as URL parameters to the link, so that Stellarium can simulate the correct star constellation for that moment and location.

## Interactive Blog Widgets, WiFi Database & Ambient Light Sensor
Individual posts (e.g., travel reports from Japan) as well as the `/wifi/` page include small interactive HTML/JavaScript widgets such as an animated elevator display, a digital stone lantern, and a WiFi QR-code and configuration profile generator. These also run **exclusively locally** in your web browser:
- If supported by your browser and permitted by you, the stone lantern widget queries the `AmbientLightSensor` API solely to detect darkness (below 50 lux) and switch on its flame automatically.
- If no ambient light sensor is available or access is blocked, the widget falls back locally to your browser's system clock (flame active between 20:00 and 07:00).
- On the `/wifi/` page, WiFi QR codes (using a locally hosted `qrcode.min.js` library with no external CDN request) as well as Linux (`.nmconnection`) and Apple (`.mobileconfig`) profiles are generated entirely locally in your browser.
- **No** sensor readings, brightness values, timestamps, or generated profiles are stored, logged, or transmitted to me or any third party.

## HTTP headers
In summary, these headers work together to create a more secure browsing experience by enforcing encrypted connections, preventing clickjacking attacks, controlling device access rights, protecting against XSS attacks, and strictly limiting where the website is allowed to load resources from.

### Strict-Transport-Security: max-age=31536000; includeSubDomains
This header (HSTS – HTTP Strict Transport Security) instructs the browser to access this website and its subdomains exclusively over an encrypted HTTPS connection for one year (31,536,000 seconds). Even if an `http://` link is clicked, the browser automatically upgrades to `https://` before sending any unencrypted request.

### X-Frame-Options: DENY
This header tells the browser that this website should not be loaded within a frame on another website. This helps prevent clickjacking attacks, where a malicious website tricks you into clicking on something by embedding the legitimate website in its frame. Should you nevertheless see my website in a frame, I would appreciate a message. Excluded from this request for notification is [Archive.org](https://web.archive.org/).

### Permissions-Policy: camera=(), microphone=(), geolocation=()
This header specifies the browser's permission policy for accessing certain functions on your device. In this case, access to the camera, microphone, and geolocation is denied for this website. This ensures that I have no access to this information.

### Referrer-Policy: strict-origin-when-cross-origin
This header controls how the website you visit can access the referrer information. The referrer information tells the website where you came from (the previously visited website). This setting ensures that the referrer information is only sent back to the server if you visit the website from the same origin. This helps protect users' privacy by limiting the amount of information that websites can track about your browsing history. The origin, i.e., the domain, remains visible.

### Content-Security-Policy
This is the most complex header and defines a Content Security Policy (CSP). A CSP strictly controls from which sources the browser may load resources (such as scripts, stylesheets, fonts, images, media, or frames). The obsolete `X-XSS-Protection` header is intentionally **no longer** sent, as modern browsers have removed the legacy XSS auditor and both OWASP and MDN explicitly recommend relying on a strict CSP instead.

Specifically, the following rules apply:
- **Defaults & Hardening (`default-src 'self'`, `object-src 'none'`, `base-uri 'self'`, `form-action 'self'`, `frame-ancestors 'none'`, `upgrade-insecure-requests`):** By default, only same-origin resources are permitted; plugins/objects and third-party framing are blocked, `<base>` tags and form submissions are restricted to this origin, and insecure HTTP requests are automatically upgraded to HTTPS.
- **Scripts & Workers (`script-src`, `worker-src`):** Locally hosted scripts (including the FITS viewer and the QR-code generator on `/wifi/`), required inline scripts (`'unsafe-inline'`) for the terminal design and local widgets, `cdn.jsdelivr.net` for MathJax (automatically loaded only on pages containing mathematical formulas, version-pinned with a Subresource Integrity / SRI hash), `giscus.app` for comments, and web workers via `'self'`/`blob:`.
- **Styles & Fonts (`style-src`, `font-src`):** Self-hosted styles/fonts, inline styles (e.g., for mathematical formulas), `cdnjs.cloudflare.com` (icons/fonts), `cdn.jsdelivr.net` (MathJax fonts), and `giscus.app`.
- **Images & Media (`img-src`, `media-src`):** Self-hosted assets, `do3eet-media.dreamofjapan.de` (Cloudflare R2 for photos/audio), `https://ipfs.io` (intentionally permitted solely as a decentralized fallback for images and media—explicitly **not** for scripts or stylesheets), profile avatars from embedded Mastodon posts (`files.mastodon.social`, `waldvogel.family`), and `data:`/`blob:` for locally generated QR codes and canvas graphics.
- **Embeds & Connections (`frame-src`, `connect-src`):** Frames are restricted to `giscus.app` (comments), `tube.tchncs.de` (PeerTube), and `www.youtube-nocookie.com` (YouTube enhanced privacy mode). Fetch/XHR connections (`connect-src`) are limited to `'self'`, `do3eet-media.dreamofjapan.de` (loading FITS files in the browser), `giscus.app`, and `cdn.jsdelivr.net`.

#### Note on IP Transmission
When loading resources from external services such as `cdnjs.cloudflare.com` (fonts/icons), `cdn.jsdelivr.net` (MathJax), `giscus.app` (comments), or—where media is served through it—`ipfs.io`, your IP address is transmitted to the respective providers. By contrast, the QR-code library on `/wifi/` is self-hosted directly on this site and makes no third-party CDN requests. For users who wish to minimize external CDN requests further, I recommend browser extensions such as **Decentraleyes** or **LocalCDN**, which serve common web libraries locally in the browser.

### X-Content-Type-Options: nosniff
The HTTP header `X-Content-Type-Options: nosniff` is a security measure that web servers can employ to instruct browsers not to "guess" or change the declared Content-Type of a resource.

### Cross-Origin-Opener-Policy: same-origin
The HTTP header `Cross-Origin-Opener-Policy: same-origin` is a security measure that gives website operators more control over how their website interacts with other websites that it may have opened or that may have opened it. Essentially, this header helps to isolate a website from potentially malicious external websites.

### Cross-Origin-Resource-Policy: same-origin
The HTTP header `Cross-Origin-Resource-Policy: same-origin` is a security policy that web servers can use to control which origins (websites) are allowed to embed or load their resources. When this header is set to `same-origin`, it means that the resource can only be loaded by websites that have the exact same origin (same scheme, same hostname, and same port).

## Comment Function
The comment function on this private website is provided via Github. The operator of the Github platform is responsible for the processing of personal data within the scope of the comment function. Please note Github's privacy policy at:
- [Datenschutzrichtlinien Deutsch](https://docs.github.com/de/site-policy/privacy-policies)
- [Data protection policy English](https://docs.github.com/en/site-policy/privacy-policies)

## Mastodon Embeds
This website occasionally embeds short messages ("Toots") from the decentralized Mastodon network. When viewing these posts, the text content is loaded on the server side, but the profile pictures (avatars) of the authors are loaded directly from the respective Mastodon instance (e.g., `mastodon.social`) into your browser. In this process, your IP address is transmitted to the server of the Mastodon instance.

## YouTube Embedding
The embedded YouTube videos used on this website are subject to the copyright of YouTube and the respective rights holders. The embedding takes place within the permitted framework of the YouTube terms of use.

On our website, I use embedded YouTube videos to provide you with multimedia content. When you visit a page with an embedded YouTube video, a connection to YouTube's servers is established. YouTube is thereby informed which pages you visit.

Please note that YouTube has its own privacy policy over which I have no influence. When you play a YouTube video, YouTube may store cookies on your end device. However, I have no influence on the type and scope of the data collected by YouTube.

To protect your privacy, I have configured the embedding of YouTube videos to use YouTube's enhanced privacy mode. Please note that YouTube's enhanced privacy mode may not be activated until you play the video. However, data transfer to YouTube can also take place without active video playback.

## PeerTube Embedding
Videos from the PeerTube platform are embedded on this website. PeerTube is a decentralized video platform based on the peer-to-peer principle. This means that videos can normally be loaded not only from a server but also from other viewers. The P2P part (sharing the video through your browser) is deactivated for these embeds to the best of my knowledge and belief. However, the PeerTube server operator will still see your IP and browser data.

### Data processing by PeerTube
 - Your IP address
 - Your browser type and browser settings
 - The operating system of your device
 - The referrer URL (the URL of the website from which you accessed the video)
 - Date and time of video retrieval
 - The duration of video playback
 - Whether you watched the video in its entirety

## Private Nature of the Website
This website is a purely private, non-commercial project. It serves exclusively to present my personal hobbies (ham radio, Linux, technology, travel) and for informal exchange. No economic interests are pursued.

## Hosting
Cloudflare serves as a Content Delivery Network (CDN), hosting, and provides security and performance improvements for the delivery of this website. Note that Cloudflare's hosting infrastructure is used to optimize the availability and speed of the website. Cloudflare may collect anonymized statistical data about access to this website. For more information on Cloudflare's privacy practices, please refer to their privacy policy:
- [Cloudflare Privacy Policy](https://www.cloudflare.com/privacypolicy/)

For specific questions regarding data processing by the Cloudflare infrastructure (e.g., global security logs), you can contact Cloudflare's Data Protection Officer directly: `privacy@cloudflare.com`. Cloudflare's EU representative is Cloudflare Germany GmbH, Rosental 7, 80331 Munich, Germany.

## Data Protection Rights (GDPR)
Even though this is a private website, I take the protection of your data seriously. Under the GDPR, you have the following rights regarding the (technically unavoidable) processing of your data (e.g., IP address when accessing the site):
- **Access (Art. 15 GDPR):** You can find out what data is technically processed for a short time.
- **Rectification, Erasure & Objection (Art. 16, 17, 21 GDPR):** You can request the correction or deletion of your data or object to its processing.

Please direct such requests primarily to me (see contact above). Since I do not maintain a user database myself and IP logs are generally deleted or anonymized by the host within 7 days at the latest, the amount of data I possess is minimal.

## Data Protection in Connection with Cloudflare SSL Certificates
The use of Cloudflare SSL certificates serves to protect the data transmitted between the user and this website. SSL (Secure Sockets Layer) ensures encrypted communication, which guarantees the confidentiality and integrity of the transmitted information. Cloudflare generally undertakes to respect the privacy of users and to comply with applicable data protection regulations. However, when using Cloudflare SSL certificates, certain anonymized information about data traffic may be collected in order to improve the performance, security, and analysis of the website. It is advisable to consult Cloudflare's privacy policy to obtain detailed information about what data is collected, how it is processed, and what protective measures are in place.
- [Cloudflare Privacy Policy](https://www.cloudflare.com/privacypolicy/)

## Disclaimer
The contents of this private website were created with the greatest possible care. However, no guarantee can be given for the correctness, completeness, and topicality of the content. As the operator, I am not obliged to monitor transmitted or stored third-party information or to investigate circumstances that indicate illegal activity. Obligations to remove or block the use of information in accordance with general laws remain unaffected by this. However, liability in this regard is only possible from the time of knowledge of a concrete infringement. If I become aware of any such infringements, I will remove the relevant content immediately.
