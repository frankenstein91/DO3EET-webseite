+++
title = 'AstroImg "Sirius Warrior" Quest: When the Platform Identifies Sirius Itself – and Rejects It Anyway'
date = "2026-12-24T10:53:44+01:00"
draft = false
toc = false
author = "Frank Tornack"
tags = [
    "Astronomy",
    "Smart Telescope",
    "Seestar S30 Pro",
    "ZWO",
    "AstroImg",
    "Sirius",
    "Astrometry.net",
    "Opinion"
]
description = 'Experience report on the AstroImg "Sirius Warrior" quest (task/30): My 10-minute exposure of Sirius with the ZWO Seestar S30 Pro was rejected as an "unclear or mismatched celestial object" – even though AstroImg displays Sirius on mouseover itself and Astrometry.net clearly verifies the field. And unfortunately, it is not the first unanswered badge misclassification.'
summary = 'For the AstroImg "Sirius Warrior" quest, I captured Sirius for about 10 minutes from my roof window using my ZWO Seestar S30 Pro. The submission failed quest review due to an allegedly unclear or mismatched celestial object – quite ironic, since AstroImg itself labels Sirius on mouseover and Astrometry.net unambiguously verifies the image. What makes it truly frustrating is the winter weather and a previous unanswered badge misclassification.'
+++

## Starting Point: 10 Minutes on Sirius from the Roof Window

On the night of **December 23, 2026**, I once again mounted my **ZWO Seestar S30 Pro** on my [DIY roof-window stand]({{< ref "post/M31Andromeda20260726" >}}) and aimed it at **Sirius** (α Canis Majoris), the brightest star in the night sky, for about **10 minutes**. Shortly afterwards, I uploaded the result through the official AstroNet/Seestar app for ZWO's community quest **[Sirius Warrior (`astroimg.com/task/30`)](https://www.astroimg.com/task/30)** ([my thread `#581767` on AstroImg](https://www.astroimg.com/thread/581767)). *(I am intentionally not embedding the photo directly here on the blog – if you want to take a look, you can view it directly in the linked AstroImg thread.)*

The next day, however, this notification landed in my inbox:

> **Image Failed Quest Review**
>
> Your image "the Star Sirius" did not pass the Sirius Warrior quest review due to an unclear or mismatched celestial object. Please improve the image and resubmit.

An "unclear or mismatched celestial object"? On **Sirius** – right near the center of the frame, captured with ZWO's own smart telescope? I had to take a closer look at that.

---

## The Irony in Detail: Four Independent Proofs – Including AstroImg Itself

The closer you look at the facts, the more absurd this rejection becomes:

| Source / Check | Result |
| :--- | :--- |
| **ZWO Seestar S30 Pro (EXIF)** | `2026-12-23 00:17 CET`, `160 mm`, `f/5.0`, `ISO 200`, `10 s` sub-exposures (~10 min total), `2160 × 3840` px, `Image Description: Sirius` |
| **AstroImg Mouseover Overlay** | When hovering over the photo on AstroImg, **AstroImg itself displays "Sirius"** right on the image |
| **AstroImg Object Tagging** | In the very same thread, AstroImg automatically attaches the tag **`NGC 2283`** – the small spiral galaxy in *Canis Major* right next to Sirius in the S30 Pro's wide field of view |
| **Astrometry.net (Blind Plate-Solve)** | Independent verification at [nova.astrometry.net/user_images/16953390#annotated](https://nova.astrometry.net/user_images/16953390#annotated) clearly confirms the star field and Sirius |

What I find especially funny is the contradiction inside **one and the same platform**:

```goat
               .---------------------------------------.
               |          ZWO Seestar S30 Pro          |
               |      10 min from the roof window      |
               |     EXIF: "Sirius" (2160 x 3840)      |
               '-------------------+-------------------'
                                   |
                .------------------+------------------.
                |                                     |
                v                                     v
.-------------------------------.     .-------------------------------.
|        Astrometry.net         |     |      AstroImg (#581767)       |
|       Blind Plate-Solve       |     |      Mouseover: "Sirius"      |
|       5,075 Star Peaks        |     |      Auto-Tag: NGC 2283       |
'---------------+---------------'     '---------------+---------------'
                |                                     |
                v                                     v
.-------------------------------.     .-------------------------------.
|           VERIFIED            |     |      QUEST REVIEW (#30)       |
|    Sirius clearly located     |     |           REJECTED:           |
|       near image center       |     |  "unclear or mismatched..."   |
'-------------------------------'     '-------------------------------'
```

### A Quick Look at the Astrometry.net Data (`axy.fits`)

Just to be completely sure my Seestar hadn't played a trick on me, I also ran the photo through **Astrometry.net** (supported in part by the NSF and NASA) ([result `#16953390`](https://nova.astrometry.net/user_images/16953390#annotated)). Looking into the extracted source list (`axy.fits`) generated by Astrometry.net shows how clean the star field actually is:

* **Image dimensions:** `2160 × 3840` pixels (8.3 MP)
* **Detected star peaks (`NPEAKS`):** **5,075** (with the 1,000 brightest sources stored in the FITS binary table for the solver)
* **Background variance (`ESTSIGMA`):** `1.54` – a very clean signal for a quick 10-minute session from a roof window
* **Position of Sirius:** right near the center of the frame (`X ≈ 953`, `Y ≈ 1854` in FITS coordinates)

So it is demonstrably not an "unclear or mismatched object". The community on AstroImg also responded positively right away (11 stars/likes).

---

## What Might Be Behind the Rejection?

Taking a closer look at the [Sirius Warrior (`task/30`)](https://www.astroimg.com/task/30) quest page reveals two plausible explanations – and neither reflects well on how the review pipeline is designed:

1. **Automated Object Tagging vs. Review Check:** Even though I intentionally placed the photo in the appropriate `Deep Sky` category, AstroImg automatically tagged only **`NGC 2283`** as a catalog object in the background. Individual bright stars like Sirius apparently do not show up as primary object tags in that catalog pipeline – even though the interactive mouseover overlay clearly knows Sirius is right there. If the quest review checks submissions automatically or semi-automatically against those object tags, the system is literally tripping over its own metadata.
2. **The Unspoken "Sirius A + B" Hurdle:** The quest summary states: *"Sirius, the brightest star in the night sky, is located in Canis Major. It consists of a stellar component (Sirius A) and a white dwarf (Sirius B), forming a binary system."* And the imaging tip adds: *"To capture the double star Sirius, choose a high-sensitivity, low-noise lens with a long focal length and wide aperture. If possible, use a full-frame camera for optimal results."*
   * **Physical reality:** Sirius A (`-1.46 mag`) and the white dwarf Sirius B (`+8.44 mag`) are separated by roughly 11 arcseconds with a brightness difference of nearly **10 magnitudes** (a factor of ~10,000). With the Seestar S30 Pro's 30 mm aperture, 160 mm focal length, and 10-second deep-sky sub-exposures, the glare of Sirius A inevitably swallows its faint companion completely.
   * **Communication problem:** If the badge actually requires resolving **both Sirius A and Sirius B**, ZWO should first state that explicitly in the quest requirements (especially when promoting the quest inside the Seestar app) – and second, state it clearly in the review feedback (*"Sirius B not resolved"*) instead of sending a canned message claiming you imaged the wrong celestial object.

---

## Why This Really Annoys Me: December Weather, Not a One-Off – and Zero Response

Honestly, the world doesn't end over a virtual badge. The fact that AstroImg labels "Sirius" on mouseover while rejecting the exact same photo as a mismatched object could almost be laughed off.

In practice, though, a casual *"Please improve the image and resubmit"* misses the mark twice over:

### 1. Central European December Weather Doesn't Do "Just Try Again Tomorrow"
That clear gap on the night of December 23 was a rare stroke of luck here in Saxony. One glance at the forecast for the entire Christmas holiday explains why you can't just shoot a quick follow-up session:
* **December 24:** continuous rain all day and into the night (plus wind gusts up to ~50 km/h)
* **December 25:** dense fog during the day (down to `0 km` visibility), light drizzle in the evening and overnight
* **December 26:** fog again in the morning, followed by overcast skies later in the day and at night

When you manage to catch ten clear minutes of Sirius in December around here, you're grateful for every single frame – a wrongly rejected image isn't something you can simply re-shoot the next evening at the push of a button.

### 2. Not the First Time – and No Response on Misclassifications
What really frustrates me is that this is **not an isolated incident** – and when misclassifications happen, there is apparently **no response** at all.

Back in September, I ran into a very similar issue with the **Moon Phase Tracker Badge**:
* On **September 17, 2026**, I submitted my lunar image *"Moon 🌙 with daylight"*.
* Astronomically, there was zero ambiguity: on September 17, the Moon's illumination was around **36–40%**, placing it squarely in the **Waxing Crescent** phase (First Quarter at 50% illumination didn't occur until the following day, September 18).
* Even so, AstroImg failed to categorize the image as *Waxing Crescent*.
* On **September 18, 2026**, I posted a polite, factual review and reclassification request in the official **`Seestar Official Group`**: **[Reclassification request: Waxing Crescent Moon phase (`astroimg.com/idea/477808`)](https://www.astroimg.com/idea/477808)**.

The status today – **more than three months later (97 days)**: **73 views, 3 likes, 0 comments – not a single reply or correction from the support team.**

---

## Conclusion

I still really enjoy using my **ZWO Seestar S30 Pro** itself – grabbing a clean capture in 10 minutes straight from a roof window is genuinely fun. That makes the contrast with its companion platform **AstroImg** all the more disappointing:

* For **Sirius Warrior**, you get a generic rejection claiming an unclear or mismatched object – even though the platform's own mouseover overlay, the Seestar EXIF metadata, and Astrometry.net all unambiguously confirm Sirius.
* For the **Moon Phase Tracker**, an astronomically clear lunar phase is misclassified – and a polite reclassification request sits completely unanswered for months.

Gamification with quests and badges is a nice idea in theory – but without reliable classification, transparent review reasons, and support that actually responds to user feedback, it ends up creating more frustration than motivation.

Have you had similar experiences with AstroImg quests or badge reviews – or have you managed to unlock the *Sirius Warrior* badge with a Seestar? Let me know in the comments!
