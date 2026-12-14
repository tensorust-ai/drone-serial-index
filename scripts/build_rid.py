"""Build the Remote ID serial lookup shards served at /rid-data/.

Input: the daily free FAA Remote ID DOC feed (serials.json.gz). Output:
  rid-data/docs.json         every DOC (make, model, series, status, kind, revision, updated) and its serial ranges
  rid-data/index.json        shard key list (serial prefixes)
  rid-data/s/<prefix>.json.gz  {"serial-suffix": [doc indexes]} for every serial starting with <prefix>
Shards are split by prefix until each holds at most MAX serials.
"""
import gzip
import json
import os
import shutil
import sys
import urllib.request
from collections import defaultdict

SRC = "https://github.com/Mattbusel/faa-remote-id-serials/releases/latest/download/serials.json.gz"
MFR = "https://raw.githubusercontent.com/Mattbusel/faa-remote-id-serials/data/mfr-codes.json"
MAX = 40000
OUT = sys.argv[1] if len(sys.argv) > 1 else "rid-data"


def main():
    raw = urllib.request.urlopen(urllib.request.Request(SRC, headers={"User-Agent": "tensorust-tools"}), timeout=300).read()
    feed = json.loads(gzip.decompress(raw))
    docs, owners = [], defaultdict(list)
    for e in feed["docs"]:
        i = len(docs)
        docs.append({k: e.get(k) for k in ("tracking_number", "make", "model", "series", "status", "kind", "revision", "updated_utc")}
                    | {"ranges": e.get("serial_ranges") or [], "serial_count": len(e.get("serials") or [])})
        for s in set(e.get("serials") or []):
            owners[s.upper()].append(i)
    serials = sorted(owners)
    if len(serials) < 1_000_000:
        raise SystemExit(f"only {len(serials)} serials; refusing to publish a truncated build")
    shutil.rmtree(OUT, ignore_errors=True)
    os.makedirs(f"{OUT}/s")
    keys = []

    def emit(prefix, lo, hi, depth):
        if hi - lo <= MAX or depth >= 12:
            body = {serials[k][len(prefix):]: owners[serials[k]] for k in range(lo, hi)}
            with gzip.open(f"{OUT}/s/{prefix}.json.gz", "wt", encoding="utf-8") as f:
                json.dump(body, f, separators=(",", ":"))
            keys.append(prefix)
            return
        k = lo
        while k < hi:
            s = serials[k]
            if len(s) <= depth:  # the serial equals the prefix: its own one-entry shard
                emit(s, k, k + 1, 99)
                k += 1
                continue
            c = s[depth]
            j = k
            while j < hi and len(serials[j]) > depth and serials[j][depth] == c:
                j += 1
            emit(prefix + c, k, j, depth + 1)
            k = j

    # top level by 4-character manufacturer code
    k = 0
    while k < len(serials):
        p = serials[k][:4]
        j = k
        while j < len(serials) and serials[j][:4] == p:
            j += 1
        emit(p, k, j, 4)
        k = j
    mfr = json.loads(urllib.request.urlopen(MFR, timeout=60).read())
    with open(f"{OUT}/mfr-codes.json", "w", encoding="utf-8") as f:
        json.dump(mfr.get("codes", {}), f, separators=(",", ":"))
    with open(f"{OUT}/docs.json", "w", encoding="utf-8") as f:
        json.dump({"generated_utc": feed.get("generated_utc"), "docs": docs}, f, separators=(",", ":"))
    with open(f"{OUT}/index.json", "w", encoding="utf-8") as f:
        json.dump({"generated_utc": feed.get("generated_utc"), "serials": len(serials), "shards": sorted(keys)}, f, separators=(",", ":"))
    print(len(docs), "docs", len(serials), "serials", len(keys), "shards")


if __name__ == "__main__":
    main()
