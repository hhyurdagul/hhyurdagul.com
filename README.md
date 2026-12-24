# hhyurdagul.com

Personal website built with [Zola](https://www.getzola.org/).

```sh
nix develop
zola serve             # local preview; add --drafts to include drafts
zola build             # outputs to public/
nix run .#og-cards        # regenerate the social preview image
nix run .#project-cards   # regenerate every project's social preview (or: -- floodguard muninn)
```

Content lives in `content/`; CV engagements in `data/consultancies.json`. The homepage headline, intro
and numbers are in `content/_index.md`.
Every page is the menu (`templates/partials/menu.html`) plus one column. A project joins the menu
through `extra.group` (`Products`, `Independent` or `Research`), `extra.short_title` and `extra.hue`, the
OKLCH hue of its colour mark; posts join by themselves.
A project page opens with its loop: `extra.replay` names the fragment in `figures/`, and
`extra.replay_caption` says what is real in it. A post opens with `extra.cover`.
Case studies are short on purpose (readers skim, or hand the page to an agent): a one-sentence
`description` as the lede, three `extra.metrics` (`{ value, label }`) as headline results, an opening
paragraph, `## What I did`, at most two figures, `## Results and limits`, then everything else
inside `<details class="writeup">` (Markdown and shortcodes work inside it). Keep the visible part
under about 300 words. `static/llms.txt` summarises the site for agents; update it when a
headline result changes.
Project pages carry inline figures: small HTML fragments in `figures/`, written with the
site's own figure styles (see "figures" in `static/css/main.css`) and placed in the
text with `{{ fig(name="floodguard-stations", caption="…") }}`. Each answers one question with
real numbers. Loops replay one case through the shared player, `figures/replay.js`: it plays only
on screen, adds a pause button, and leaves the finished state on show under reduced motion.
Muninn's loop is a video in `static/video/`, one per terminal width. `zola serve` does not watch
`figures/`; restart it after an edit.
System diagrams are HTML, not images: `{{ pipeline(src="pipeline.toml") }}` renders the
steps listed in a TOML file next to the page, so they follow the theme.
A project's social preview is `extra.screenshot` (`static/images/projects/<slug>-card.png`), drawn by
`scripts/project-cards.py`, one function per project with its headline result; after changing one,
rerun `nix run .#project-cards -- <slug>`.
The public CV PDF in `static/cv/` is built from the Career repo with `cv/build.sh public`.
Writing posts can carry a soundtrack: `extra.music` (a path under `static/`) and
`extra.music_title` add a small looping play/pause pill under the title.

Pushes to `master` deploy to GitHub Pages.
