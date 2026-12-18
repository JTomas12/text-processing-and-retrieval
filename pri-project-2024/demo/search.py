"""Small local BM25 example and optional Solr loader for the React interface."""
import argparse
import json
from pathlib import Path
import re
import sqlite3
import time
from urllib.request import Request, urlopen
from urllib.error import URLError

ROWS = json.loads(Path(__file__).with_name("species.json").read_text(encoding="utf-8"))

def search(query):
    tokens = re.findall(r"\w+", query)
    if not tokens:
        return []
    db = sqlite3.connect(":memory:")
    try:
        db.execute("CREATE VIRTUAL TABLE species USING fts5(name, intro, sections)")
        db.executemany("INSERT INTO species VALUES (?, ?, ?)", ROWS)
        expr = " AND ".join(f'"{term}"' for term in tokens)
        return db.execute("SELECT name, intro FROM species WHERE species MATCH ? "
                          "ORDER BY bm25(species, 3, 2, 1), rowid", (expr,)).fetchall()
    finally:
        db.close()

def seed():
    docs = [dict(id=f"demo-{i}", name_txt=[name], introduction_txt=[intro],
                 sections_txt=[sections]) for i, (name, intro, sections) in enumerate(ROWS)]
    request = Request("http://127.0.0.1:8983/solr/pri-project-2024/update?commit=true",
                      data=json.dumps(docs).encode(), headers={"Content-Type": "application/json"})
    for attempt in range(30):
        try:
            with urlopen(request, timeout=5) as response:
                if json.load(response)["responseHeader"]["status"] != 0:
                    raise RuntimeError("Index update failed")
            print(f"Indexed {len(docs)} fictional records.")
            return
        except URLError as error:
            if attempt == 29 or getattr(error, "code", None) == 400:
                raise
            time.sleep(2)

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("query", nargs="?", default="nocturnal")
    parser.add_argument("--seed", action="store_true", help="Load the local demo Solr core")
    args = parser.parse_args()
    if args.seed:
        seed()
    else:
        results = search(args.query)
        print(f"{len(results)} matches for {args.query!r}")
        for name, intro in results:
            print(f"{name} — {intro}")
