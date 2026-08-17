#!/usr/bin/env python3
"""Ownership-graph and reporting-exception analysis for KR/TW against a global baseline.
Sources: GLEIF golden copy rr + repex (CC0, keyless). No portal scraping anywhere."""
import csv, glob, json, collections, os, sys
csv.field_size_limit(10_000_000)
BASE = os.path.join(os.path.dirname(__file__), "..")

leis = {}
for c in ("KR", "TW"):
    for line in open(f"{BASE}/data/gleif_{c}.jsonl", encoding="utf-8"):
        leis[json.loads(line)["lei"]] = c
print(f"target LEIs: KR={sum(1 for v in leis.values() if v=='KR')} TW={sum(1 for v in leis.values() if v=='TW')}")

# ---- reporting exceptions ----
repex = glob.glob(f"{BASE}/data/*repex*.csv")[0]
ex = collections.defaultdict(lambda: collections.Counter())
ex_lei = collections.defaultdict(set)
glob_reason = collections.Counter(); glob_lei = set()
with open(repex, encoding="utf-8") as f:
    for row in csv.DictReader(f):
        lei = row["LEI"]; cat = row["Exception.Category"]; rsn = row["Exception.Reason.1"]
        glob_reason[rsn] += 1; glob_lei.add(lei)
        c = leis.get(lei)
        if c:
            ex[(c, cat)][rsn] += 1
            ex_lei[c].add(lei)
print(f"\nglobal LEIs carrying >=1 reporting exception: {len(glob_lei):,}")

# ---- relationships ----
rr = glob.glob(f"{BASE}/data/*rr*.csv")[0]
as_child = collections.defaultdict(set); as_parent = collections.defaultdict(set)
cross = collections.Counter()
with open(rr, encoding="utf-8") as f:
    for row in csv.DictReader(f):
        s = row["Relationship.StartNode.NodeID"]; e = row["Relationship.EndNode.NodeID"]
        t = row["Relationship.RelationshipType"]; st = row["Relationship.RelationshipStatus"]
        if st != "ACTIVE": continue
        cs, ce = leis.get(s), leis.get(e)
        if cs: as_child[(cs, t)].add(s)
        if ce: as_parent[(ce, t)].add(e)
        if cs and not ce: cross[(cs, "parent_outside_jurisdiction", t)] += 1

out = {}
for c in ("KR", "TW"):
    n = sum(1 for v in leis.values() if v == c)
    dp = len(as_child[(c, "IS_DIRECTLY_CONSOLIDATED_BY")])
    up = len(as_child[(c, "IS_ULTIMATELY_CONSOLIDATED_BY")])
    print(f"\n===== {c}: {n} LEIs =====")
    print(f"  declares a DIRECT parent:     {dp:5d} ({dp/n*100:.1f}%)")
    print(f"  declares an ULTIMATE parent:  {up:5d} ({up/n*100:.1f}%)")
    print(f"  acts as a parent to others:   {len(as_parent[(c,'IS_DIRECTLY_CONSOLIDATED_BY')]):5d}")
    print(f"  carries a reporting exception:{len(ex_lei[c]):5d} ({len(ex_lei[c])/n*100:.1f}%)")
    for cat in ("DIRECT_ACCOUNTING_CONSOLIDATION_PARENT", "ULTIMATE_ACCOUNTING_CONSOLIDATION_PARENT"):
        cnt = ex[(c, cat)]
        tot = sum(cnt.values())
        if not tot: continue
        print(f"  -- {cat} (n={tot})")
        for r, v in cnt.most_common(6):
            g = glob_reason[r] / sum(glob_reason.values()) * 100
            print(f"       {r:<26} {v:5d}  {v/tot*100:5.1f}%   (global {g:5.1f}%)")
    out[c] = {"n": n, "direct_parent": dp, "ultimate_parent": up,
              "exception_leis": len(ex_lei[c]),
              "reasons": {f"{k[1]}": dict(v) for k, v in ex.items() if k[0] == c}}
print("\nglobal reason mix:", [(r, f"{v/sum(glob_reason.values())*100:.1f}%") for r, v in glob_reason.most_common(6)])
out["_global_reason_pct"] = {r: v / sum(glob_reason.values()) * 100 for r, v in glob_reason.items()}
json.dump(out, open(f"{BASE}/reports/ownership.json", "w"), indent=1)
