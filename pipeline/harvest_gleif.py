#!/usr/bin/env python3
"""Resumable GLEIF LEI-record harvest for KR and TW. Appends JSONL; restart-safe."""
import json, os, sys, time, urllib.parse, urllib.request

OUT = os.path.join(os.path.dirname(__file__), "..", "data")
API = "https://api.gleif.org/api/v1/lei-records"

def fetch(url, tries=5):
    for i in range(tries):
        try:
            req = urllib.request.Request(url, headers={"Accept": "application/vnd.api+json"})
            with urllib.request.urlopen(req, timeout=90) as r:
                return json.loads(r.read().decode())
        except Exception as e:
            if i == tries - 1: raise
            time.sleep(2 ** i)

def harvest(country):
    path = os.path.join(OUT, f"gleif_{country}.jsonl")
    seen = set()
    if os.path.exists(path):
        with open(path, encoding="utf-8") as f:
            for line in f:
                line = line.strip()
                if line:
                    try: seen.add(json.loads(line)["lei"])
                    except Exception: pass
    print(f"[{country}] resuming with {len(seen)} already cached", flush=True)
    page, total = 1, None
    with open(path, "a", encoding="utf-8") as out:
        while True:
            q = urllib.parse.urlencode({
                "filter[entity.legalAddress.country]": country,
                "page[size]": 200, "page[number]": page})
            d = fetch(f"{API}?{q}")
            total = d["meta"]["pagination"]["total"]
            rows = d["data"]
            if not rows: break
            new = 0
            for r in rows:
                a = r["attributes"]
                if a["lei"] in seen: continue
                e = a["entity"]; reg = a.get("registration") or {}
                out.write(json.dumps({
                    "lei": a["lei"],
                    "legalName": (e.get("legalName") or {}).get("name"),
                    "otherNames": [o.get("name") for o in (e.get("otherNames") or [])],
                    "registeredAs": e.get("registeredAs"),
                    "registeredAt": (e.get("registeredAt") or {}).get("id"),
                    "jurisdiction": e.get("jurisdiction"),
                    "category": e.get("category"),
                    "legalForm": (e.get("legalForm") or {}).get("id"),
                    "entityStatus": e.get("status"),
                    "creationDate": e.get("creationDate"),
                    "regStatus": reg.get("status"),
                    "lastUpdate": reg.get("lastUpdateDate"),
                    "nextRenewal": reg.get("nextRenewalDate"),
                    "managingLou": reg.get("managingLou"),
                    "validationSources": reg.get("corroborationLevel"),
                    "country": (e.get("legalAddress") or {}).get("country"),
                }, ensure_ascii=False) + "\n")
                seen.add(a["lei"]); new += 1
            out.flush()
            print(f"[{country}] page {page} total={total} cached={len(seen)} new={new}", flush=True)
            if len(seen) >= total or page * 200 >= total: break
            page += 1
    print(f"[{country}] DONE cached={len(seen)} api_total={total}", flush=True)
    return len(seen), total

if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    for c in (sys.argv[1:] or ["KR", "TW"]):
        harvest(c)
