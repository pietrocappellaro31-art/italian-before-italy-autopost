# Sponsored Stories (owner, 31 Dec 2026)

One Story a day at 18:30 New York time promotes something sold on https://italianbeforeitaly.github.io: the three books, Trip Prep,
weekly lessons, lessons for couples, family Italian and gift cards. The nightly build runs:

    python3 build/promo/promo.py <date>

It picks the card shown longest ago, avoids a product promoted in the last two days or in that day's carousel (a carousel names its
product by having the key, e.g. `sound-book`, in its id), copies it to `media/` and queues it. A second run changes nothing.

- `stories.json`: words, colours and 3D objects of each card. `"active": false` retires one (do this when the site stops selling it).
- `ready/`: the finished 1080x1920 JPEGs. Nothing is rendered at night.
- To add or change a card: edit `stories.json`, then `npm i three@0.170` in a folder outside the repo and
  `node build/promo/render.js <that folder>/node_modules/three build/promo/ready <key>`. It fails if text leaves the safe zone. Look at it.

Rules: every fact must be on the website today. No prices, no "free", no promised results. Italian must be certain, with its English.
Instagram's API cannot add link stickers, so every card says "link in bio".
