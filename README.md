# hhyurdagul.com

Personal website built with [Zola](https://www.getzola.org/).

```sh
nix develop
zola serve             # local preview; add --drafts to include drafts
zola build             # outputs to public/
nix run .#og-cards     # regenerate the social preview image
nix run .#mdsai-card   # regenerate the MdsAI project card
```

Content lives in `content/`; CV engagements in `data/consultancies.json`.
Interactive demos are self-contained HTML in `demos/`, inlined into a page with
the `demo` shortcode (`{{ demo(name="mdsai") }}`); they are not published on their own.
System diagrams are HTML, not images: `{{ pipeline(src="pipeline.toml") }}` renders the
steps listed in a TOML file next to the page, so they follow the theme.
Project cards use `extra.card_image` when set, otherwise `extra.screenshot`. Rerun
`nix run .#mdsai-card` when the MdsAI headline number in `scripts/mdsai-card.py` changes,
then delete its old copy in `static/processed_images/`.
Writing posts can carry a soundtrack: `extra.music` (a path under `static/`) and
`extra.music_title` add a small looping play/pause pill under the title.

Pushes to `master` deploy to GitHub Pages.
