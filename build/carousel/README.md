# Product carousels: value first, then one product

Owner, 31 Dec 2026: "we want carousels reintroduced with value and sponsor to our products - the ones we are selling on the
website + lessons". This replaces the "no carousels" rule of 23 Dec 2026. Rhythm: **one carousel on Tuesday, Thursday and Saturday
at 08:10 New York time**. The old renderer (`build/slides.py carousel`) is retired: it reached about 12 people a post.

## What every carousel is
A mini lesson worth saving, even for someone who never buys, then **one** product that continues that exact lesson.
1. **Cover**: a hook of 3 to 8 words, a promise or a test ("The waiter asks. Can you answer?"), one big 3D scene.
2. **4 to 6 teaching slides**, one idea each, readable alone: `pair` (two words that differ), `ask` (what you hear, what you say),
   `line` (one line and when to use it), `rule` (how it works in 3 steps).
3. **`save`**: every line of the lesson on one slide, to screenshot or save.
4. **`product`**, last, the only selling slide: what it is, 3 or 4 facts, "Link in bio". The lesson never stops halfway to force a sale.

Rotate products: never the same one twice in a row, and over two weeks about half books, half lessons. Topic bank: `topics.json`. Products,
facts and pictures: `products.json` (facts only from there; it mirrors the live website). No prices, no "free", no promised
results, no invented reviews. A book is a PDF: say so, and show it on the tablet, never as a paper book.

## Truth rules
Every Italian line must be standard, natural and certain (A1 to A2), prefer lines in Pietro's clip manifest, translations idiomatic, with a simple
hint: stressed syllable in capitals between asterisks (`kah-*PEL*-lo`). No "Italians always/never", no statistics, no scare stories.
**A picture must belong to the word next to it** (a hat on CAPPELLO, never beside CAPELLO).

## Build
```
D=build/carousel/decks/<date>-<slug>-<product key>.json     # copy the closest earlier deck and rewrite it
#   caption: build/captions/<date>-c-<slug>-<product key>.clean.txt
python3 build/carousel/carousel.py draft $D /tmp/deck        # rules, website check, layout check, about 20 s
montage /tmp/deck/*.jpg -tile 4x -geometry 540x+8+8 /tmp/deck.jpg   # look at every slide, then the cover full size
python3 build/carousel/carousel.py queue $D                  # renders into media/ and queues it
```
The layout check sees text only. Look yourself for props that cover text, touch each other, leave the frame or float. Fix and draft again.
Caption: first line under 125 characters with a comment question, the lines with `=` translations, one sentence on the product, "link in
bio", 5 hashtags from the runbook list, no long dashes.

## Deck format
`date`, `product` (key), `lesson` (`IBI-C<mmdd>`), `slides`. Each slide: `kind`, `bg` and `bg2` (a saturated colour and its lighter version, a new
colour on every slide), `floor` (height of the ground line in px from the top), `pitch` (camera, degrees), `props`. `*word*` = accent colour, `<br>` = new line.
- cover `title sub size` · pair `a b {it say en} note` · ask `hear say {it en say} tagA tagB` · line `it say en when whenTag` · rule `title steps`
- save `title items [[bold, small]]` (5 or 6) · product `eyebrow title points where ptsTop`, `pietro: 1` for lessons (the cartoon instead of a tablet)

Props stand on the ground at `x y z` (slide pixels, 0 = centre), with `s` scale and `rx ry rz` radians:
`word {w, hl:[index], size, lift, tilt}` letter blocks, `key {g, c, ink, size, fs}` one block, `bubble {g, wd, h, fs, c}`, `cup`, `cloche`, `bottle {g, c, cap, fizz}`,
`glass`, `straw`, `card`, `coin {size}`, `menu {g, fs, lines, c}`, `sign {g, wd, h, fs, c, pole: 0 = table sign}`, `hat`, `house`, `hair`, `shelf {c}`,
`tablet {img, ht}`. Add at least one new prop to `kit.js` when a topic needs it (a train, a cat, a door), without changing the existing ones.

## Score (minimum 80, like the Reels)
Would a stranger stop at the cover 20, would they save it 25, correct and useful Italian 25, art and colour 15, readable at arm's length 10,
product fits the lesson 5. Worked examples: the three decks of 2, 5 and 7 January 2027.
