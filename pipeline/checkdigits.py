#!/usr/bin/env python3
"""Check-digit algorithms for TW UBN and KR BRN/CRN, with the TW 2023 rule change.

TW UBN source: 財政部財政資訊中心 announcement 110-12-22 -- check logic changed from
"divisible by 10" to "divisible by 5"; all validators required updated by 112-03-31
(2023-03-31); new numbers issued from 112-04 (April 2023).
"""
TW_W = (1, 2, 1, 2, 1, 2, 4, 1)

def tw_ubn(v, modulus=5):
    """modulus=5 -> post-2023 rule; modulus=10 -> legacy rule."""
    s = str(v).strip()
    if len(s) != 8 or not s.isdigit():
        return False
    total = 0
    for d, w in zip((int(c) for c in s), TW_W):
        p = d * w
        total += p // 10 + p % 10
    if total % modulus == 0:
        return True
    # historical special case: 7th digit 7 permits +1
    return s[6] == '7' and (total + 1) % modulus == 0

def kr_brn(v):
    """사업자등록번호, 10 digits, National Tax Service (RA000657)."""
    s = ''.join(c for c in str(v) if c.isdigit())
    if len(s) != 10:
        return False
    w = (1, 3, 7, 1, 3, 7, 1, 3, 5)
    d = [int(c) for c in s]
    total = sum(x * y for x, y in zip(d[:9], w)) + (d[8] * 5) // 10
    return (10 - total % 10) % 10 == d[9]

def kr_crn(v):
    """법인등록번호, 13 digits, Supreme Court Registry (RA000419)."""
    s = ''.join(c for c in str(v) if c.isdigit())
    if len(s) != 13:
        return False
    d = [int(c) for c in s]
    total = sum(x * (1 if i % 2 == 0 else 2) for i, x in enumerate(d[:12]))
    return (10 - total % 10) % 10 == d[12]

if __name__ == "__main__":
    # KNOWN-ANSWER regression cases (real, independently confirmed registrations)
    cases = [
        ("TSMC UBN",        tw_ubn("22099131"),  True),
        ("Hon Hai UBN",     tw_ubn("04541302"),  True),
        ("TSMC legacy rule", tw_ubn("22099131", 10), True),
        ("junk UBN 12345678", tw_ubn("12345678"), False),
        # 00000000 IS arithmetically scheme-conformant but does NOT exist in MOEA's
        # register. Scheme conformance is necessary and never sufficient; existence is
        # a separate dated ResolutionObservation. This case pins that distinction.
        ("00000000 conformant", tw_ubn("00000000"), True),
        ("7-digit rejected", tw_ubn("1234567"),   False),
        ("KR CRN Woori Fin", kr_crn("110111-6981206"), True),
        ("KR BRN sample",    kr_brn("859-86-03311"),   True),
        ("KR BRN corrupted", kr_brn("859-86-03312"),   False),
    ]
    bad = 0
    for name, got, want in cases:
        ok = got == want
        bad += not ok
        print(f"{'PASS' if ok else 'FAIL'}  {name}: got={got} want={want}")
    raise SystemExit(1 if bad else 0)
