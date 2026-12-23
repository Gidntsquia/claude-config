#!/usr/bin/env python3
"""Embed (or replace) the pooled week data in a roundup page.

  embed_pool.py --pool <pool.json> --html <page.html> [--hostname <this machine>]
                [--wrote-projects <names>] [--wrote-fixed <ids>]

Writes it as <script type="application/json" id="roundup-data"> just before </body>, so the
next device's gather_data.py --pool-in <page.html> can merge into it. The pictures that snapshots.py put into the pool go
into the page's <figure data-snapshot="<project>">, each with its caption; the block keeps only what is known about them.
"""

import argparse
import html
import json
import sys
from pathlib import Path

from pool import BLOCK_RE, FIGURE_RE, authored_by, picture_caption


def parse_args():
    ap = argparse.ArgumentParser()
    ap.add_argument("--pool", required=True)
    ap.add_argument("--html", required=True)
    ap.add_argument("--hostname", help="this machine's hostname; records it as author of what follows")
    ap.add_argument(
        "--wrote-projects",
        default="",
        help="comma-separated project names whose card (paragraph, picture, card-meta) this run wrote",
    )
    ap.add_argument("--wrote-fixed", default="", help="comma-separated ids of the Things-fixed entries this run wrote")
    return ap.parse_args()


def with_block(page, block):
    if BLOCK_RE.search(page):
        return BLOCK_RE.sub(lambda _: block, page)
    if "</body>" in page:
        return page.replace("</body>", block + "\n</body>", 1)
    return page + "\n" + block + "\n"


def with_pictures(page, pictures):
    """Fills the page's figures from the pool and takes the picture data out of `pictures`. A figure whose picture is
    already in the page keeps it."""
    shown = set()

    def filled(figure):
        name = html.unescape(figure["name"])
        entry = pictures.get(name)
        if entry is None:
            return figure[0]
        shown.add(name)
        if "missing" in entry:
            return f"{figure['open']}<figcaption>{html.escape(entry['missing'])}</figcaption></figure>"
        if "data" not in entry:
            return figure[0]
        caption = html.escape(picture_caption(entry))
        picture = f'<img src="{entry["data"]}" alt="{html.escape(name)} {caption}">'
        return f"{figure['open']}{picture}<figcaption>{caption}</figcaption></figure>"

    page = FIGURE_RE.sub(filled, page)
    for name in pictures.keys() - shown:
        print(f'warning: the page has no <figure data-snapshot="{name}">', file=sys.stderr)
    return page, {name: {k: v for k, v in entry.items() if k != "data"} for name, entry in pictures.items()}


def main():
    args = parse_args()
    pool = json.loads(Path(args.pool).read_text(encoding="utf8"))
    pool["authored"] = authored_by(pool)
    if args.hostname:
        for kind, names in (("projects", args.wrote_projects), ("fixed", args.wrote_fixed)):
            for name in filter(None, names.split(",")):
                pool["authored"][kind][name.strip()] = args.hostname
    page = Path(args.html)
    text, pool["pictures"] = with_pictures(page.read_text(encoding="utf8"), pool.get("pictures", {}))
    # "</" would end the script element it stands in
    data = json.dumps(pool, separators=(",", ":"), ensure_ascii=False).replace("</", "<\\/")
    block = f'<script type="application/json" id="roundup-data">{data}</script>'
    page.write_text(with_block(text, block), encoding="utf8")
    print(f"embedded {len(data) // 1024} KB of pool data -> {args.html}")


if __name__ == "__main__":
    main()
