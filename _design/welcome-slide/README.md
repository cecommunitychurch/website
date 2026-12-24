# Welcome slide redesign

The projector slide shown as people arrive, during parts of the service and as they leave. This folder holds the brief, the decisions so far and everything needed to rebuild the graphics.

The folder name starts with `_`, so GitHub Pages (Jekyll) leaves it off the public site. If the site ever gets a `.nojekyll` file, move this folder out of the repo or it will be published.

## Status

Last worked on 2026-12-13.

- **Waiting on leadership.** `Welcome-slide-options.pdf` (5 pages, four designs) went to the leadership team. Chris is gathering their views his own way; a decision is expected after Christmas 2026.
- **In use now:** the two Christmas slides, used at the carol service on 2026-12-13. They are still 1470×827, the old slide's size.

## To pick this up

1. Record what leadership decided under [Decisions](#decisions) and add any new questions under [Open questions](#open-questions).
2. Run `./build.sh` to regenerate everything (see [Rebuilding](#rebuilding)).
3. Build out the chosen design: Welcome, Quiet, Goodbye and seasonal versions at 1920×1080, plus anything leadership asked to change.

## Decisions

Settled with Chris:

| Question | Answer |
|---|---|
| Screen | Projector, 1920×1080 |
| Content beyond "Welcome" and the church name | Website address (cecommunitychurch.com) and a QR code to it |
| Versions | Quiet (during prayer and talks), Goodbye, and seasonal ones such as Christmas |
| Accessibility | A priority. The old slide wasn't designed with it in mind |
| The old script "Welcome" | Too fancy and hard to read; wants a plainer font |
| Original photo | Lost. Chris didn't take it. The only copy is the old slide itself |

Waiting on leadership:

- [ ] Which design: A. Hero, B. Street, C. Circle or D. Updated original
- [ ] Which font for "Welcome" (mainly affects Design D)
- [ ] Changes wanted before the final version

## The four designs

All use the website's own type and colours: Cardo for headings, Inter for everything else, paper `#f9f9f7`, ink `#111111`, rust `#d8613c`, tan `#c2a990`, sage `#b1c5a4`, and the emblem's purple `#be8fcd`, blue `#7ca4c4`, green `#b2cb65` and yellow `#e6c34b`.

| Design | Look | Notes |
|---|---|---|
| A. Hero | Dark charcoal with faint rust and sage glows, like the homepage hero | Lowest glare, so it sits quietly during the service |
| B. Street | Paper background, Coopers Edge photo framed beside the text | No text on the photo. The photo shows faint marks from removing the old lettering |
| C. Circle | The emblem's four circling arrows drawn large around the words | Brightest. The Christmas version switches to a dark background |
| D. Updated original | The old layout with fixes: plainer font, words moved into the sky, readable logo | Least change for the congregation |

Font candidates for "Welcome": Cardo bold, Cardo italic, Inter, Atkinson Hyperlegible (designed for low-vision readers), Lexend and Caveat. Claude's suggestion was Cardo, for consistency with the website, or Atkinson Hyperlegible if accessibility should decide it.

## Welcome loop (video)

A moving version of Design A, made 2026-12-24 as an option to put alongside the static slide. It is a 40-second MP4 that loops seamlessly at 1920×1080 and 25 fps.

| Time | Scene | Content |
|---|---|---|
| 16s | Welcome | Same as the static A slide |
| 12s | New here? | What happens today. The wording changes with the Sunday: The Gathering is all-age, EQUIP has Coopers Kids going out, and the 3rd Sunday has communion. Taken from the homepage's "How we gather" |
| 12s | This week | Events from `data/events.json` for the six days after, then next Sunday (at most four rows) |

The website address and QR code stay fixed in place for the whole loop, so people can scan at any point. The rust and sage glows drift slowly on a 40-second cycle. Scenes fade out and in over 0.9 seconds, rising 12px as they appear. There is no flashing or zooming. `A-Hero_Quiet-loop.mp4` is the emblem alone with the same drifting glow, for use during prayer and talks.

Not decided yet:

- [ ] Whether leadership wants a loop at all, or a static slide only
- [ ] Which software plays it on the projector PC, and whether that software loops an MP4 (PowerPoint, ProPresenter and OpenLP all can)
- [ ] Who rebuilds it each week. "This week" goes out of date, so it needs `build-loop.sh` run after the ChurchSuite sync each week, or the scene dropping

## Accessibility standards used

- **Contrast target 7:1** for the main words and the logo, and at least 4.5:1 for everything else. WCAG's minimum for large text is 3:1, but projectors lose contrast, especially with room lights on.
- **Contrast is measured against the real background**, using the brightest 5% of pixels behind light text or the darkest 5% behind dark text. `scripts/contrast_report.py` does this and the build saves the result to `build/out/contrast.txt`.
- **The old slide's grey logo measured 2.1:1**, which fails even the 3:1 minimum. Its black script passed on contrast but is hard to read in other ways.
- **No text over busy parts of a photo**, and no snowflakes or stars over words.
- **Thin strokes fade on a projector.** Prefer bold weights, or add a text stroke.
- **Brand yellow on a light background is about 1.7:1.** Keep it for the emblem, never for text.
- **The QR code scans from about ten times its projected width**, roughly the front half of the hall. The website address is always shown beside it.

## Open questions

Add questions for the next round here.

- Is the Goodbye wording right? Currently "Thank you for joining us / We hope to see you again soon" (Design D: "Thank you for coming").
- Should the Christmas slides be rebuilt at 1920×1080 in the chosen design for next year?
- Is there a newer photo of Coopers Edge to use instead of the reworked one? Ideally a landscape photo with clear sky above the houses, taken by someone who is happy for the church to use it.

## Rebuilding

```sh
_design/welcome-slide/build.sh
```

It needs macOS Google Chrome (set `CHROME=` to point at another one), `python3` and an internet connection for Google Fonts. On first run it creates `.venv/` here. Everything goes into `build/out/` (ignored by git):

| Output | What it is |
|---|---|
| `Welcome-Christmas.png`, `Welcome-Christmas-Light.png` | The carol service slides, dark and light |
| `Welcome-Accessible-Draft.png` | First draft of the updated original (replaced by Design D) |
| `1-font-options.png` | Font comparison sheet |
| `mockups-1920x1080/` | All 16 mock-ups: four designs, four versions each |
| `sheet-*.png` | One sheet per design |
| `Welcome-slide-options.pdf` | The PDF sent to leadership |
| `contrast.txt` | Contrast measurements |

How it works:

1. `scripts/clean_photo.py` removes the old "Welcome" lettering and logo from `source/Welcome.png`. It fills the text strokes in from the surrounding pixels and copies real grass over the logo.
2. `scripts/grade_photo.py` turns the photo into night or dusk, with snow on the roofs, frost on the grass, lit windows and streetlamps. The window positions are hand-mapped coordinates in the script.
3. `scripts/make_assets.py` makes the daytime photo, the crops, the cream and ink versions of the logo, and the QR code.
4. Each HTML file in `templates/` is one slide layout, screenshotted by headless Chrome. `mockups.html` draws any design and version from `?d=a|b|c|o&m=welcome|quiet|goodbye|xmas`. It is laid out at 1470×827 and rendered at 1.306× scale to give 1920×1080.

The loop is built separately, for one Sunday, after `build.sh` has run once:

```sh
_design/welcome-slide/build-loop.sh 2027-01-03   # date optional, defaults to next Sunday
```

It writes `build/loop-data.js` with `scripts/loop_data.py`, screenshots each scene of `templates/loop.html` as a transparent layer, then `scripts/make_loop.py` redraws the background each frame and encodes with ffmpeg (about two minutes). Outputs: `A-Hero_Welcome-loop.mp4`, `A-Hero_Quiet-loop.mp4` and a poster PNG of the first frame. Preview any scene in a browser with `build/loop.html?scene=week&bg`.

To change a design, edit `templates/mockups.html` and rebuild. To check a change, open the built HTML in `build/` in a browser at 1470×827, or look at the PNGs.
