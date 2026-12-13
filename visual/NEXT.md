# Visual edition: where it stands (2026-12-13)

Branch `visual-edition` in both repos, local only, not pushed. The Chinese repo stays private.

## Done
- Chapter 1 sample, EN `docs/visual/ch01/index.html` and ZH (sibling repo, same path), each one self-contained file with the in-page lab.
- Round 2 after the author's first read (she said the comic form reads far better than the text chapter):
  - bubbles: body and tail drawn as one outline (kit `bubble`), no white patch at the join
  - step bar: five columns under the bar with lead lines, read left to right
  - headings: room above and below the hand (kit `heading` in ch01-art.mjs), svg overflow visible
  - identity scene redrawn: the missing piece is a signed-in session and a tool scoped to that customer, not the model asking for a name; text and lab item t-9018 follow
- `review/zh-fonts.html`: seven OFL Chinese hands beside the English hand (`node visual/fontcompare.mjs`). Current font is Xiaolai. Not blocking.

- Round 3 (2026-12-13): every drawing is now a set of tiles 390 units wide (two across on a desktop page, one per row on a phone), so writing inside a drawing is the same size on both. `K.tile` stops the build when any writing or bubble runs past a tile's edge. Bubbles and chips take their size from their words. The UNSAFE stamp sits on the reply it judges; the tick beside that reply is gone.

## Type and layout rules (agreed 2026-12-13)
- Hand (marker) only inside a drawing: speech, labels, in-picture titles. Stamps are heavy sans capitals.
- Everything outside a drawing is ordinary type: chapter title, section and step headings, body, pull quotes, notes, lab, navigation. No heading is an image.
- Inside a drawing: speech 24 units, labels 22, small print 19 at the least; speech is never bold; bold only for a title written inside the drawing. One wide drawing (the field map) uses 30 and up.
- A layout problem is fixed by moving or re-cutting content into tiles, never by shrinking writing or adding marks.
- Chinese hand: Xiaolai, decided, no more comparison.

## Waiting on the author
1. Go-ahead on the sample direction, then the other 15 chapters.
3. "Mini's five worst failures": items 2, 4, 5 were written for the sample; the text edition only gives 1 and 3.
4. The repo's lab world says the chat has no login and accepts "ask who they are" as a pass (`repo/labs/ch01/annotation-sheet.md`, `reference.md`). The visual chapter now says the check belongs in the tool. Decide whether the text edition and the reference labels should say the same.

## Known gaps
- Phones: checked at 390 px (no sideways scroll, tile writing about 20 px). The wide field map is the one drawing that scales down (its writing lands near 14 px).
- ZH page is 1.7 MB (every glyph is a path). Reuse glyphs with `<symbol>`/`<use>`.
- The builder imports the channel kit by absolute path (`AIAE_KIT`, default in `src/kit.mjs`). Vendor the needed parts before anyone else builds.
- Capitals in the English hand read badly (R, U): avoid all-caps words in drawings.
- Nothing is wired into mkdocs nav or the README.

## Plan for the other chapters
- One chapter = `src/chNN-art.mjs` + `src/chNN-text.mjs` + a lab data block; lift the shared page shell out of `ch01.mjs` first.
- Per chapter: one idea in one picture, a real-run story strip, a 10-minute in-page lab built from shipped traces, limits stated in one note.
- Sub-agents draft a chapter each from this chapter's files as the model; the lead checks every drawing with `sheet.mjs` and every lab with `labtest.mjs`, and keeps terms and cast roles the same (Jason builds, Helen evaluates, Monica asks, Mini is drawn as Pip).

## Checks
`node visual/build.mjs`, then `node visual/labtest.mjs <page.html> <out-prefix> [width]` (900 and 390), `node visual/sheet.mjs <outdir> [names]` for EN and ZH side by side.
