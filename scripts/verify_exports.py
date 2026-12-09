"""Compare both engines and check every link into the reading copy."""
import csv
from html.parser import HTMLParser
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from riyadul_qiraat.core import require, read


class Links(HTMLParser):
    def __init__(self):
        super().__init__()
        self.keys, self.anchors = set(), set()
        self.entries = 0

    def handle_starttag(self, tag, attrs):
        info = dict(attrs)
        require(tag not in ("script", "iframe", "object", "embed", "img"), "External content")
        if "id" in info:
            require(info["id"] not in self.keys, "Duplicate id")
            self.keys.add(info["id"])
        if tag == "a":
            href = info["href"]
            if href.startswith("#"):
                self.anchors.add(href[1:])
            else:
                require(href.startswith(("https://quranpedia.app/books/b57/","https://shamela.ws/book/57/")), "External URL")
        if tag == "article":
            self.entries += 1


def main():
    public = ROOT/"exports/public-safe"
    js = ROOT/"exports/js"
    passages = read(public/"passages.json")
    require(passages == read(js/"passages.json"), "Passages")
    def triples(directory):
        return sorted((r["variant_id"], r["reader"], r["mention_id"]) for r in read(directory/"attributions.json"))
    for key in ["combinations.json","general_mentions.json"]:
        require(read(public/key)==read(js/key),key)
    for name in ("pilot.sql","riyadul.sql"):
        import sqlite3
        with sqlite3.connect(":memory:") as db:
            db.executescript(((js if name=="pilot.sql" else public)/name).read_text(encoding="utf-8"))
            require(not db.execute("PRAGMA foreign_key_check").fetchall(),"SQL foreign keys")
            require(db.execute("PRAGMA integrity_check").fetchone()==("ok",),"SQL integrity")
            require(db.execute("SELECT count(*) FROM local_combinations").fetchone()[0]==len(read(public/"combinations.json")),"SQL combinations")
            require(db.execute("SELECT count(*) FROM book_passages").fetchone()[0]==len(passages),"SQL passages")
    links = triples(public)
    require(links == triples(js), "Attributions")
    with (public/"review.csv").open("r", encoding="utf-8", newline="") as src:
        rows = list(csv.DictReader(src))
    require(sorted((r["variant_id"],r["reader"]) for r in rows) == [(v,r) for v,r,m in links], "Review")
    page = Links()
    page.feed((public/"Carnet-de-relecture.html").read_text(encoding="utf-8"))
    page.close()
    require(page.anchors <= page.keys and set(passages) <= page.keys, "Missing anchor")
    require({v for v,r,m in links} <= page.keys, "Missing variant")
    require(len(passages) == page.entries, "Missing article")
    print(f"OK · {page.entries} fiches · {len(links)} attributions · {len(page.anchors)} cibles internes")


if __name__ == "__main__":
    main()
