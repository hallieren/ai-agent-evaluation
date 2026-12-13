# Visual edition (sample)

One chapter of the book redrawn as a visual page with an in-page lab. The text edition is untouched.

- `node visual/build.mjs` writes `docs/visual/ch01/index.html` here and the Chinese page into the sibling `ai-agent-evaluation-ch` repo. Each page is one self-contained file.
- `src/kit.mjs` drawing helpers, `src/ch01-art.mjs` the drawings, `src/ch01-text.mjs` the words in both languages, `src/page.css` and `src/lab.js` the page and the lab.
- People and the marker hand come from the video channel's kit (path in `src/kit.mjs`, or `AIAE_KIT`). It is not vendored yet.
- Chinese handwriting is Xiaolai (OFL), converted to paths at build time. Fetch `Xiaolai-Regular.ttf` from github.com/lxgw/kose-font releases into `visual/fonts/`, then `npm install` in `visual/`.
- Review tools: `sheet.mjs` (EN and ZH drawings side by side), `labtest.mjs` (clicks through the lab).
