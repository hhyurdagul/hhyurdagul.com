"""Render the site's social-preview card (1200x630 JPEG).

Writes static/assets/og.jpg: the homepage headline in the site's own type, on its
wallpaper. JPEG keeps
the wallpaper texture under WhatsApp's practical ~300 KB preview limit.
Run with `nix run .#og-cards` from the repository root.
"""
import html
import pathlib
import tempfile
import tomllib

from playwright.sync_api import sync_playwright

ROOT = pathlib.Path.cwd()
FONTS = ROOT / "static" / "fonts"
IMAGES = ROOT / "static" / "images"
config = tomllib.loads((ROOT / "zola.toml").read_text())
home = tomllib.loads((ROOT / "content" / "_index.md").read_text().split("+++")[1])
AUTHOR = config["extra"]["author"]
TAGLINE = config["translations"]["tagline"]
DOMAIN = config["base_url"].removeprefix("https://")

FACES = "".join(
    f'@font-face{{font-family:"Instrument Sans";font-weight:400 700;'
    f'src:url("{(FONTS / f"instrument-sans-{subset}.woff2").as_uri()}") format("woff2");{rng}}}'
    for subset, rng in (("latin", ""), ("latin-ext", "unicode-range:U+0100-024F,U+1E00-1EFF;"))
)

DOCUMENT = f"""<!doctype html><meta charset="utf-8"><style>{FACES}
html,body{{margin:0}}
body{{box-sizing:border-box;width:1200px;height:630px;padding:72px 80px;display:flex;flex-direction:column;
  color:#181A19;font:400 30px/1.3 "Instrument Sans",sans-serif;
  background:linear-gradient(rgb(251 251 250 / .8)),url("{(IMAGES / "wallpaper" / "light.webp").as_uri()}") center/cover}}
header{{display:flex;align-items:center;gap:24px}}
img{{width:96px;height:96px;border-radius:50%}}
b{{display:block;font-weight:600}}
span{{color:#4A4C4B}}
h1{{margin:auto 0;font:500 82px/1.04 "Instrument Sans",sans-serif;letter-spacing:-.042em;text-wrap:balance}}
</style>
<header><img src="{(IMAGES / "avatar.webp").as_uri()}" alt=""><div><b>{html.escape(AUTHOR)}</b><span>{html.escape(TAGLINE)}</span></div></header>
<h1>{html.escape(home["extra"]["headline"])}</h1>
<span>{DOMAIN}</span>"""


def main():
    target = ROOT / "static" / "assets" / "og.jpg"
    with sync_playwright() as p:
        browser = p.chromium.launch()
        page = browser.new_page(viewport={"width": 1200, "height": 630})
        with tempfile.TemporaryDirectory() as tmp:
            # A file:// page may load the local font files; set_content may not.
            source = pathlib.Path(tmp) / "card.html"
            source.write_text(DOCUMENT)
            page.goto(source.as_uri())
            page.evaluate("document.fonts.ready")
            if not page.evaluate("document.fonts.check(\"16px 'Instrument Sans'\")"):
                raise SystemExit("Instrument Sans did not load")
            page.screenshot(path=str(target), type="jpeg", quality=85)
            print(f"rendered {target.relative_to(ROOT)}")
        browser.close()


if __name__ == "__main__":
    main()
