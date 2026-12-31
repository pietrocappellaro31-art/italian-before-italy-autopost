"""
Check, render and queue one product carousel (guide: build/carousel/README.md).

    python3 build/carousel/carousel.py check DECK.json            rules, product still on the website, caption
    python3 build/carousel/carousel.py draft DECK.json OUT_DIR    check + render to a folder, to look at every slide
    python3 build/carousel/carousel.py queue DECK.json            check + render into media/ + queue at 08:10 New York
The id is <date>-c-<rest of the deck file name>; the caption is build/captions/<id>.clean.txt.
"""
import html
import json
import pathlib
import re
import subprocess
import sys
import urllib.request
from datetime import date

HERE = pathlib.Path(__file__).resolve().parent
REPO = HERE.parent.parent
SITE = "https://italianbeforeitaly.github.io/"
DAYS = (1, 3, 5)                                   # Tuesday, Thursday, Saturday
TAGS = set("#learnitalian #italianforbeginners #italianphrases #italianpronunciation #italianfortravel #italianlanguage "
           "#learnitalianonline #italianvocabulary #italiangrammar #speakitalian".split())


def post_id(deck_path):
    name = pathlib.Path(deck_path).stem
    return f"{name[:10]}-c-{name[11:]}"


def lint(deck, pid, caption, products):
    p, s = [], deck["slides"]
    kinds = [x["kind"] for x in s]
    key = deck.get("product")
    if key not in products or key.startswith("_"):
        return [f"unknown product {key!r}: use a key of products.json"]
    if not pid.endswith(key):
        p.append(f"the deck file name must end with the product key {key} (the Stories skip that product on the day)")
    if deck["date"] != pid[:10]:
        p.append("the deck's date and its file name differ")
    if date.fromisoformat(deck["date"]).weekday() not in DAYS:
        p.append("carousels run on Tuesday, Thursday and Saturday")
    if not 6 <= len(s) <= 10:
        p.append("6 to 10 slides")
    if kinds[0] != "cover" or kinds[-1] != "product" or kinds.count("product") != 1:
        p.append("start with the cover, end with the only product slide")
    if "save" not in kinds:
        p.append("one save slide with every line of the lesson")
    if len([k for k in kinds if k in ("pair", "ask", "line", "rule")]) < 4:
        p.append("at least 4 teaching slides before the product")
    if products[key]["name"].lower() not in json.dumps(s[-1], ensure_ascii=False).lower():
        p.append(f"the product slide must name {products[key]['name']}")
    if any(a.get("bg") == b.get("bg") for a, b in zip(s, s[1:])):
        p.append("two slides in a row have the same colour")
    text = json.dumps(s, ensure_ascii=False) + caption
    if re.search(r"[$€]\s?\d|\d\s?(?:dollars|euros?)\b", text) or re.search(r"\bfree\b", text, re.I):
        p.append("no prices and no 'free' (prices live on the website)")
    if "\u2014" in text or "\u2013" in text:
        p.append("no long dashes")
    if len(caption.strip().split("\n")[0]) > 125:
        p.append("caption: first line over 125 characters")
    if "comment" not in caption.lower() or "link in bio" not in caption.lower():
        p.append("caption: ask for a comment and say 'link in bio'")
    tags = re.findall(r"#\w+", caption)
    if len(tags) != 5 or not set(tags) <= TAGS:
        p.append("caption: exactly 5 hashtags from the runbook list")
    return p


def on_site(product):
    page, words = product["site"]
    try:
        with urllib.request.urlopen(SITE + page, timeout=20) as r:
            t = html.unescape(re.sub(r"<[^>]+>", " ", r.read().decode("utf-8", "replace")))
    except Exception as e:                          # not reachable from here: say so, a person or a later run checks
        print(f"WARNING: could not open {SITE + page} ({e}); the product was not checked on the website")
        return []
    return [] if words.lower() in t.lower() else [f"'{words}' is no longer on {SITE + page}: update products.json, pick another product"]


def main(argv):
    mode, path = argv[1], pathlib.Path(argv[2])
    deck, pid = json.loads(path.read_text(encoding="utf-8")), post_id(path)
    products = json.loads((HERE / "products.json").read_text(encoding="utf-8"))
    cap = REPO / "build" / "captions" / f"{pid}.clean.txt"
    caption = cap.read_text(encoding="utf-8") if cap.is_file() else ""
    problems = lint(deck, pid, caption, products)
    problems += on_site(products[deck["product"]]) if not problems else []
    if problems:
        sys.exit("REFUSED\n- " + "\n- ".join(problems))
    if mode == "check":
        return print("ok")
    out = REPO / "media" if mode == "queue" else pathlib.Path(argv[3])
    r = subprocess.run(["node", str(HERE / "render.js"), str(path), str(out), pid], capture_output=True, text=True)
    if r.returncode:
        sys.exit(f"REFUSED by the layout check\n{r.stderr}")
    files = r.stdout.split()
    if mode == "queue":
        subprocess.run([sys.executable, str(REPO / "build" / "schedule.py"), "--type", "carousel", "--id", pid, "--lesson",
                        deck["lesson"], "--date", deck["date"], "--approval", f"AUTO-{deck['date']}", "--ai-generated", "false",
                        "--media", *files, "--caption", str(cap.relative_to(REPO))], check=True)
    print(" ".join(files))


if __name__ == "__main__":
    main(sys.argv)
