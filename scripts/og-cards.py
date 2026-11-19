"""Render the site's social-preview card (1200x630 JPEG).

Writes static/assets/og.jpg in the site's own type and colours. JPEG keeps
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
WALLPAPER = ROOT / "static" / "images" / "wallpaper" / "light.webp"
config = tomllib.loads((ROOT / "zola.toml").read_text())
AUTHOR = config["extra"]["author"]
ROLE = config["translations"]["role"]
HANDLE = config["extra"]["logo_text"]


def face(family, stem, weight):
    return "".join(
        f'@font-face{{font-family:"{family}";font-weight:{weight};'
        f'src:url("{(FONTS / stem.format(subset)).as_uri()}") format("woff2");{rng}}}'
        for subset, rng in (("latin", ""), ("latin-ext", "unicode-range:U+0100-024F,U+1E00-1EFF;"))
    )


STYLE = (
    face("Source Serif 4", "source-serif-4-{}-opsz-normal.woff2", "200 900")
    + face("Inter", "inter-{}-opsz-normal.woff2", "100 900")
    + face("JetBrains Mono", "jetbrains-mono-{}-wght-normal.woff2", "100 800")
    + f"""
:root{{--bg:#F5EDE3;--text:#3A302A;--accent:#94461C;
      --muted:color-mix(in srgb,var(--text) 85%,var(--bg));
      --border:color-mix(in srgb,var(--bg),var(--text) 22%);
      --border-strong:color-mix(in srgb,var(--bg),var(--text) 30%)}}
html,body{{margin:0;width:1200px;height:630px;color:var(--text);
  background:linear-gradient(color-mix(in srgb,var(--bg) 80%,transparent)),
    url("{WALLPAPER.as_uri()}") center/cover no-repeat,var(--bg)}}
"""
    + """
.card{box-sizing:border-box;width:1200px;height:630px;padding:84px 96px;display:flex;flex-direction:column}
.path{font:400 24px/1 "JetBrains Mono",monospace;color:var(--muted)}
.path b{font-weight:400;color:var(--text)}.path i{font-style:normal;color:var(--border-strong)}
h1{margin:60px 0 0;font:500 var(--size)/1.06 "Source Serif 4",serif;letter-spacing:-0.012em;text-wrap:balance}
.sub{margin-top:26px;font:400 32px/1.35 "Inter",sans-serif;color:var(--muted)}
.foot{margin-top:auto;display:flex;align-items:center;justify-content:space-between;
      border-top:2px solid var(--border);padding-top:28px;font:400 26px/1 "Inter",sans-serif;color:var(--muted)}
.foot span:first-child{color:var(--accent)}
"""
)


def card(path, title, sub, foot_right, size):
    path_html = f' <i>/</i> '.join(html.escape(p) for p in path[:-1])
    path_html += f' <i>/</i> <b>{html.escape(path[-1])}</b>'
    return (
        f'<!doctype html><meta charset="utf-8"><style>{STYLE}</style>'
        f'<div class="card" style="--size:{size}px"><div class="path">{path_html}</div>'
        f'<h1>{html.escape(title)}</h1>'
        + (f'<div class="sub">{html.escape(sub)}</div>' if sub else "")
        + f'<div class="foot"><span>{HANDLE}.com</span><span>{html.escape(foot_right)}</span></div></div>'
    )


def main():
    target = ROOT / "static" / "assets" / "og.jpg"
    document = card([HANDLE, "home"], AUTHOR, ROLE, "CV · Contact", 92)
    with sync_playwright() as p:
        browser = p.chromium.launch()
        page = browser.new_page(viewport={"width": 1200, "height": 630})
        with tempfile.TemporaryDirectory() as tmp:
            # A file:// page may load the local font files; set_content may not.
            source = pathlib.Path(tmp) / "card.html"
            source.write_text(document)
            page.goto(source.as_uri())
            page.evaluate("document.fonts.ready")
            missing = page.evaluate(
                "['Source Serif 4', 'Inter', 'JetBrains Mono']"
                ".filter(f => !document.fonts.check(`16px '${f}'`))")
            if missing:
                raise SystemExit(f"fonts did not load for {target.name}: {missing}")
            page.screenshot(path=str(target), type="jpeg", quality=85)
            print(f"rendered {target.relative_to(ROOT)}")
        browser.close()


if __name__ == "__main__":
    main()
