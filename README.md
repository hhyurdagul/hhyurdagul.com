# hhyurdagul.com

Personal website built with [Zola](https://www.getzola.org/).

```sh
nix develop
zola serve             # local preview; add --drafts to include drafts
zola build             # outputs to public/
nix run .#og-cards        # regenerate the social preview image
nix run .#project-cards   # regenerate every project card (or: -- floodguard muninn)
```

Content lives in `content/`; CV engagements in `data/consultancies.json`.
Case studies are short on purpose (readers skim, or hand the page to an agent): a one-sentence
`description` as the lede, three `extra.metrics` (`{ value, label }`) as result tiles, an opening
paragraph, `## What I did`, at most two figures, `## Results and limits`, then everything else
inside `<details class="writeup">` (Markdown and shortcodes work inside it). Keep the visible part
under about 300 words. `static/llms.txt` summarises the site for agents; update it when a
headline result changes.
Project pages carry inline figures: small HTML fragments in `figures/`, written with the
site's own figure styles (see "Inline figures" in `static/css/main.css`) and placed in the
text with `{{ fig(name="floodguard-stations", caption="…") }}`. Each answers one question with
real numbers, or replays one case as a loop, right under a page's opening. Loops pass
`replay=true` for the shared player, `figures/replay.js`: it plays only on screen, adds a pause
button, and leaves the finished state on show under reduced motion. Muninn's loop is a video in
`static/video/`, one per terminal width. `zola serve` does not watch `figures/`; restart it after
an edit.
`extra.metrics` (three `{ value, label }`) puts the headline results under the page lede.
System diagrams are HTML, not images: `{{ pipeline(src="pipeline.toml") }}` renders the
steps listed in a TOML file next to the page, so they follow the theme.
Project cards and social previews use `extra.screenshot`, a cover
(`static/images/projects/<slug>-card.png`) from `scripts/project-cards.py`, one function per
project with its headline result; after changing one, rerun
`nix run .#project-cards -- <slug>` and delete the card's old copy in `static/processed_images/`.
The public CV PDF in `static/cv/` is built from the Career repo with `cv/build.sh public`.
Writing posts can carry a soundtrack: `extra.music` (a path under `static/`) and
`extra.music_title` add a small looping play/pause pill under the title.

Pushes to `master` deploy to GitHub Pages.
