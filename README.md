# Burnt Neon Productions website

A static site: plain HTML, CSS and one small script. No server, database, login or
third-party builder, so there is very little to attack and nothing to pay for.

## See it on your computer

    python3 build.py
    open _site/index.html

Opened this way (straight from the file), the podcast before/after players cannot load and the
Music page's volume meters stay dark, because browsers restrict audio in files opened directly.
To hear and see everything as visitors will, serve the folder instead and open
<http://localhost:8000>:

    python3 -m http.server 8000 --directory _site

`build.py` uses only what ships with Python. It prints a list of everything still
to fill in.

## Update the site

Every word on the site is in `content/`. Never edit `_site/`: it is rebuilt from
scratch each time and your changes there are lost.

| To change                                   | Edit                    |
|---------------------------------------------|-------------------------|
| Headlines, paragraphs, button and menu text | `content/pages.json`    |
| Film credits, posters, clip links           | `content/credits.json`  |
| Client quotes                               | `content/quotes.json`   |
| Music samples, reels, prices, review count  | `content/music.json`    |
| Podcast samples, packages, prices, questions| `content/podcasts.json` |
| Email, links, reels, reply time             | `content/site.json`     |

Then run `python3 build.py`, look at the result, commit and push. The push
publishes it (see "Publishing").

In `pages.json`:

- `*asterisks*` around words colour them orange (headlines).
- `_underscores_` around words set them in italics (for example the title of a show or film).
- A banner's buttons are optional: a page's `"banner"` shows `"button"` and `"second_button"` only if they are there. The same goes for `"button"` in Home's `"about"`.
- A podcast before/after sample in `podcasts.json` can say where the clip is from: `"show"` and `"episode"`, either or both, shown as a line under the controls. Add `"episode_link"` (an address) and the line ends with a link to the episode. Leave them all out and no line shows.
- The privacy note (`privacy.html`, linked from the footer) is the `"privacy"` block in `pages.json`. Change its date in `"updated"` whenever you change what it says. Take the whole block out and the page and its footer link both go.
- The Music banner's line that jumps down to the reviews is `"reviews_link"` in its `"banner"` (the five stars and the arrow are added for you). Take the line out and the link goes; it is separate from `"reviews_line"`, the line under the reviews themselves, so a changed number is changed in both.
- The footer shows the main address from `site.json` (`"email"`) as plain text, labelled by `"footer_email"` in `pages.json`.
- `{reply_days}`, `{turnaround_days}`, `{revision_rounds}` and `{review_count}` are
  filled in from `site.json`, `music.json` and `podcasts.json`.
- A part in `[square brackets]` is left out of the page while the number it needs
  is still empty (once placeholders are switched off).
- If an edit breaks the file, the build stops and names the line.

Examples:

- **Add a film credit:** copy one `{ ... }` block in `credits.json`, change the
  text, and put the poster in `static/img/posters/` (vertical, 2:3, about 800 px
  wide). `"on_home": true` also shows it on the Home page.
  A credit with no `"poster"` shows a title card in the poster's place: the film's title in
  type, with the optional `"status"` line under it (for example `"In post-production"`). Add
  the poster's file name later and the card is replaced by the poster.
- **Hide a credit for now:** add `"hidden": true` to its block in `credits.json` (for work
  or permission still pending). It stays off the site until you remove that line or set it
  to `false`; the build lists hidden credits as a reminder.
- **Hide a music sample for now:** add `"hidden": true` to its line in `music.json`, and keep
  its audio file out of `static/audio/` until it can go up: everything in that folder is
  published even if no page uses it. The build warns if a hidden sample's file is still there.
- **Add a callout to a music sample** (a stream count, press, a TV credit): add a `"callout"`
  to its line in `music.json`, for example
  `"callout": { "type": "streams", "showcase": "200,000+", "description": "streams on Spotify", "link": "" }`.
  It appears as a line under that sample's progress bar. `"type"` picks the icon: `streams`
  (rising chart), `press` (newspaper), `tv` (screen), `award` (star) or `news` (general).
  `"showcase"` is the part shown in white, `"description"` the rest, and `"link"` is optional.
  The link's words come from `pages.json` (`music` > `listen` > `callout_links`), or add
  `"link_text"` to the callout to set them for that one.
  With nothing to announce, a callout holding only a link, `"callout": { "link": "https://..." }`,
  shows a plain "Hear the full track" line with a link out.
- **Add a client review:** copy one `{ ... }` block in `quotes.json`. Put your strongest three
  first: three show at a time, and the arrows reach the rest. Once a page has more than two
  screens' worth (seven or more on a wide screen), the row loops back to the start. A page with
  exactly one quote shows it as a single featured quote, and switches to the row by itself when
  a second is added. Optional fields: `"stars"` (1 to 5, exactly as given on the platform),
  `"source"` (`"Fiverr"`, `"SoundBetter"`) and `"project"` (the film, show or record the work
  was for; it appears in italics after the role). Reviews of about 320 characters or fewer show in
  full; longer ones are cut to eight lines with a "Read full review" link.
- **Add a clip to a credit:** paste the YouTube or Vimeo link into `"clip"`.
- **Add a music sample:** put the MP3 in `static/audio/` and write its file name
  in `"src"`, or paste a full `https://` link to a file hosted elsewhere.
  Each sample has a `"genre"` (its bold title on the page), a `"title"` and `"artist"` (shown
  together on the next line) and `"roles"`, a list such as `["Mixing", "Mastering"]`, shown
  as one tag each.
- **Add a podcast before/after:** fill in `title`, `note`, `before` and `after`.
  The two files must be the same length and start at the same moment.
  Only the first sample shows while `"show_more_samples": false` in
  `podcasts.json`; set it to `true` to bring back the "More examples" section
  for samples 2 and up.

### Placeholders

While `"show_placeholders": true` in `site.json`, anything not filled in shows as
an orange `[placeholder]` or a dashed box. Set it to `false` before going live:
unfilled items are then left out of the pages instead.

### Photos and video

Drop files into `static/img/` with these exact names and they appear on the next
build. Sizes are a guide; JPG at about 80% quality.

| File                 | Where it shows                 | Shape                  |
|----------------------|--------------------------------|------------------------|
| `hero-home.jpg`      | Home banner (and phone fallback) | landscape, 2400 px wide |
| `hero-film.jpg`      | Film & Games banner            | landscape, 2400 px wide |
| `hero-music.jpg`     | Music banner                   | landscape, 2400 px wide |
| `hero-podcasts.jpg`  | Podcasts banner                | landscape, 2400 px wide |
| `tile-film.jpg`, `tile-music.jpg`, `tile-podcasts.jpg` | Home tiles | portrait, 800 px wide |
| `portrait.jpg`       | About                          | portrait 4:5, 900 px wide |
| `theater.jpg`        | Music, theater writers section | landscape 4:3          |
| `reel-film.jpg`      | Thumbnail shown on the sound reel before play | 16:9 or wider |
| `share-home.jpg`, `share-film.jpg`, `share-music.jpg`, `share-podcasts.jpg` | Picture shown when a page's link is shared (messages, LinkedIn, Slack) | 1200 x 630 |
| `posters/<name>.jpg` | Film credits                   | portrait 2:3, 800 px wide |

The Home banner video loop goes in `static/video/hero-home.mp4` (muted, 8 to 10
seconds, under 4 MB).

## Where things are

    build.py            builds the site (layout only; no wording)
    content/            every word, credit, sample, price and link
    static/css/site.css colours, type and layout (colours are set once at the top)
    static/js/site.js   scroll waveform, audio players, video cards
    static/img/         photos and posters
    _site/              the built site (not committed)

## The picture shown when a link is shared

Each page names a picture for apps to show beside its link: `static/img/share-<page>.jpg`
(1200 x 630, a crop of that page's banner). They are separate files from the banners, so
changing a banner does not change them: replace the matching `share-` file too. Apps keep
their own saved copy of a link's picture, sometimes for days; the build adds a fingerprint
to each picture's address so a replaced picture is fetched afresh.

## The sound reel (Film & Games)

The reel plays under the Film & Games banner. It stays hidden until a file is named.

The heading above the player is `"reel"` under `"film"` in `content/pages.json`: `"label"`,
`"heading"`, a `"line"` and `"clip"`. In the line, `{count}` and `{length}` are worked out from
the clip list ("Two", "under two minutes"), so they stay right as clips are added; the line is
left out when the reel has one clip. `"clip"` ("Clip {n} of {total}") is the small label over the
title, which follows playback. Take `"heading"` out and the reel goes back to having no heading.

**Credits for other people.** Your `"role"` shows on the picture under a "My role" label. Everyone
else goes in a card under the timeline, which changes with the clip. Give a clip a `"credits"` list:

    "credits": [
      { "text": "Illustrated by ...", "link": "https://...", "link_text": "Her website" },
      { "text": "Music by ..." }
    ]

`"link"` and `"link_text"` are optional for each credit. The clip's own `"link"` and `"link_text"`
(its trailer, the full film) show at the right of the same card. A clip with no credits and no
link has no card. The two labels are `"role_label"` and `"credits_label"` under `"film"` > `"reel"`
in `content/pages.json`.

A clip can also carry a `"note"`: one line about the clip itself, shown in smaller, quieter type under
its credits. Use it when the footage is not as the film presents it, for example
`"note": "Excerpts from three scenes, re-edited for this reel."`

1. Put the video in `static/video/` (an `.mp4`, H.264 with AAC sound, under 100 MB) and a thumbnail
   for it in `static/img/` (the picture shown until play is pressed).
2. In `content/site.json`, under `"reels"` > `"film"`, fill in `"video"` and `"thumbnail"` with the
   two file names, and one line per clip under `"chapters"`, in the order they play: its
   `"title"`, your `"role"` on it, and its `"duration"` (`"0:22"`, or `"0:22.5"` for half
   seconds). Each clip's marker is worked out by adding up the durations before it, so to add
   or reorder clips, add or move lines and change nothing else. The last clip's duration is
   optional: it runs to the end of the video. (`"start"` still works in place of a duration
   and overrides the running count from that clip on.) To copy durations straight from Final Cut, add `"fps": 24` (the project's frame rate)
   next to `"video"`. Times are then read as timecode, where the last number is frames:
   `"44:19"` is 44 seconds and 19 frames, and `"1:02:00"` is 1 minute 2 seconds. Without
   `"fps"`, `"1:02"` means 1 minute 2 seconds.
   Leave `"chapters"` empty for one plain
   line.
   A chapter can also have a `"link"` (a full address, for example the film's official trailer).
   A "Watch the trailer" link then shows beside the title while that chapter plays, and opens
   in a new tab. `"link_text"` changes the wording for that one chapter.

The whole picture is shown, uncropped, in the video's own shape (16:9 or otherwise), centred,
with its edges fading into the page. The picture dims while paused, and a pause button appears when the pointer moves over it.

## Publishing

The site publishes from GitHub Pages using `.github/workflows/deploy.yml`.

1. Create a repo on GitHub and push this folder to its `main` branch.
2. In the repo: Settings > Pages > Source: **GitHub Actions**.
3. Every push to `main` rebuilds and publishes. Until the domain is switched, the
   preview address is `https://<your-user>.github.io/<repo-name>/`.

Going live on burntneonproductions.com (do this last):

1. Settings > Pages > Custom domain: `www.burntneonproductions.com`.
2. At the domain registrar, point the `www` CNAME record at
   `<your-user>.github.io`. Leave the MX (email) records alone.
3. Back in Settings > Pages, tick **Enforce HTTPS** once it is offered.
4. Unpublish the Google Sites version.

If the site ever has to leave GitHub Pages, the plan is in `MIGRATING-TO-CLOUDFLARE.md`.

## Security notes

- Turn on two-factor sign-in for GitHub and for the domain registrar. Those two
  accounts are the only way anyone could change the site.
- Each page carries a Content-Security-Policy that only allows this site's own
  script and styles, Google Fonts, the audio hosts named in `content/`, and
  YouTube/Vimeo players. If you host media somewhere new, the build adds that host
  for audio automatically.
- No cookies, analytics or forms. Contact is by email link. The one thing the site keeps in a
  visitor's browser is their volume setting, and only until they close the tab.

## Fonts

The two typefaces, Inter and Oswald, are served by the site itself from `static/fonts/` (Latin
subsets, with their license in `OFL.txt`), so pages call no outside server. A build on your own
computer puts the same fonts inside the stylesheet instead, because Safari will not load a font
file for a page opened straight from disk; the published site serves the separate files. If you add text in
another alphabet, the fonts need re-making with those letters included.


## Old addresses

Links shared from the previous site keep working. Each name under `"old_addresses"` in
`content/site.json` becomes a small page at that address which sends the visitor straight on to
the new page: the name is the old address (without the slash), the value is the new page (`""`
for Home, or `"film"`, `"music"`, `"podcasts"`). `/music` and `/podcasts` are the same on both
sites, so they need no entry.

On the published site the pages link to each other without `.html` (`/film`, `/music`). A build
on your own computer keeps `.html` in its links, because pages opened from disk need it.

## How much traffic the site can take

Worked out on 26 November 2026 and updated on 30 November for the longer reel; the sizes below change whenever the reel or the samples do.

**The ceiling.** GitHub Pages allows about 100 GB of data a month. It is a soft limit: nothing
switches off at 100 GB, but GitHub gets in touch if a site stays well over it. The published site
may be at most 1 GB (it is about 115 MB), and no single file may be over 100 MB.

**What a visit costs.**

| What the visitor does | Data |
|---|---|
| Opens a page for the first time (images and fonts included) | 0.5 to 1.5 MB |
| Opens further pages | less: shared files are already saved by the browser |
| Watches the whole sound reel | about 87 MB |
| Plays one music sample to the end | 1 to 8 MB (all of them: about 32 MB) |

The reel and the audio download only when someone presses play, so a visitor who just reads
costs almost nothing.

**What that buys in a month.**

- Reading only: on the order of 80,000 page loads.
- Everyone watching the entire reel: about 1,150 full plays.
- A realistic mix (a couple of pages each, about a third watching half the reel, some playing a
  sample): roughly 5,000 to 6,500 visitors. This rests on guesses about behaviour; treat it as an
  order of magnitude.

**Sudden spikes are fine.** The site is plain files served from GitHub's network, with no server
of its own to overload. The only limit is the monthly total, and the reel is nearly all of it.

**If the reel ever takes off,** or the repository gets large: move the reel out of this
repository. `"video"` in `content/site.json` accepts a full web address, the way the podcast
samples already load from the separate `burntneon-website-assets` repository. Each new cut of the
reel adds 70 to 90 MB to this repository's history for good (the history was about 200 MB on this
date); GitHub recommends staying under 1 GB.

