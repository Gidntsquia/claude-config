#!/usr/bin/env python3
"""Embed (or replace) the pooled week data in a roundup page.

  embed_pool.py --pool <pool.json> --html <page.html> [--hostname <this machine>]
                [--wrote-projects <names>] [--wrote-fixed <ids>]

Writes it as <script type="application/json" id="roundup-data"> just before </body>, so the
next device's gather_data.py --pool-in <page.html> can merge into it.
"""

import argparse
import json
from pathlib import Path

from pool import BLOCK_RE, authored_by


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


def with_block(html, block):
    if BLOCK_RE.search(html):
        return BLOCK_RE.sub(lambda _: block, html)
    if "</body>" in html:
        return html.replace("</body>", block + "\n</body>", 1)
    return html + "\n" + block + "\n"


def main():
    args = parse_args()
    pool = json.loads(Path(args.pool).read_text(encoding="utf8"))
    pool["authored"] = authored_by(pool)
    if args.hostname:
        for kind, names in (("projects", args.wrote_projects), ("fixed", args.wrote_fixed)):
            for name in filter(None, names.split(",")):
                pool["authored"][kind][name.strip()] = args.hostname
    # "</" would end the script element it stands in
    data = json.dumps(pool, separators=(",", ":"), ensure_ascii=False).replace("</", "<\\/")
    block = f'<script type="application/json" id="roundup-data">{data}</script>'
    page = Path(args.html)
    page.write_text(with_block(page.read_text(encoding="utf8"), block), encoding="utf8")
    print(f"embedded {len(data) // 1024} KB of pool data -> {args.html}")


if __name__ == "__main__":
    main()
