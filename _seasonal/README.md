# Seasonal pages

Pages for Christmas and Easter, kept here between seasons so they can be
adapted rather than rebuilt. GitHub Pages does not publish folders whose names
start with an underscore, so nothing in `_seasonal/` is live.

Each page is stored exactly as it was when it came down. Its links still point
at the live locations (`css/style.css`, `images/...`, `calendar/...`), so put
the files back where listed below before previewing.

## Christmas (last used December 2026)

| Archived file | Put it back at |
| --- | --- |
| `christmas/christmas.html` | `christmas.html` (replaces the redirect that sits there out of season) |
| `christmas/christmas.css` | paste into `css/style.css` (the file header says where) |
| `christmas/christmas-share.jpg` | `images/christmas-share.jpg` |
| `christmas/calendar/*.ics` | `calendar/` |

Then update the dates, times and descriptions in the page, the Event schema
in its `<head>`, and each `.ics` file. Add `/christmas` back to `sitemap.xml`.

The 2026 page was also linked from every page. Add these back:

- Desktop nav, after the What's On link:
  `<a href="christmas.html" class="nav-link nav-link-xmas">Christmas</a>`
  (on `404.html` the href is `/christmas`)
- Mobile menu: `<a href="christmas.html">Christmas</a>`
- Footer list: `<li><a href="christmas.html">Christmas</a></li>`
- What's On hero, under the intro paragraph:
  `<p><a href="christmas.html" class="xmas-hero-link">Christmas events: ...</a></p>`
- Homepage, after the service times section:

```html
<section class="xmas-strip" aria-labelledby="xmas-strip-heading">
  <div class="container xmas-strip-inner">
    <div>
      <h2 id="xmas-strip-heading">Christmas at Coopers Edge</h2>
      <ul class="xmas-strip-dates">
        <li><span class="xmas-strip-num">6</span> Donkey rides, 11am&ndash;2pm</li>
        <li><span class="xmas-strip-num">13</span> Carols, 4&ndash;5pm</li>
        <li><span class="xmas-strip-num">24</span> Pyjama service, 5:30pm</li>
      </ul>
    </div>
    <a href="christmas.html" class="btn btn-primary">See Christmas events</a>
  </div>
</section>
```

When the season ends, reverse the steps and put the redirect back in
`christmas.html`, so shared links land on What's On.

## Easter (last used April 2026)

`easter/easter.html` was recovered from git history (it was deleted in commit
`86e9a07`). `easter/easter.css` holds the styles that were left in
`css/style.css` after that. The page's images are still live in `images/`
(`easter-*.png`).

The 2026 version also had a banner on the homepage and an Easter events
section on What's On. Both are in commit `86e9a07`: run
`git show 86e9a07 -- index.html whats-on.html` to see them.
