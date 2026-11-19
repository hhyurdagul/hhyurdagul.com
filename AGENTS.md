# Notes for coding agents

## Analytics

- Cookieless [GoatCounter](https://www.goatcounter.com/). The site code is `extra.goatcounter` in `zola.toml`; removing it drops the script from every page.
- `templates/base.html` loads the pinned `https://gc.zgo.at/count.v5.js` with an SRI `integrity` hash. A new script version needs a new hash, computed from the file's bytes (`sha384-` + base64 digest); a wrong hash stops the script from running.
- count.js skips localhost, so local previews record nothing.
- Speculation rules only prefetch. Do not switch to prerender: count.js does not detect modern prerendering and would record views nobody made.

## Local preview

- `get_url` emits absolute URLs from `base_url`, so a plain `zola build` served locally pulls CSS and links from the live site. Use `zola serve`, or `zola build --base-url http://127.0.0.1:<port>`.
- Build into a temporary directory (`-o /tmp/...`), not `public/`.

## Browser support

- Baseline Widely available features need no fallback. Newer features must degrade on their own or carry a fallback, e.g. `content: "+"; content: "+" / "";`.
