# korea-register-ontology

A reproducible audit of how Korean legal entities are identified in the global identifier system,
built entirely from open CC0 sources.

## Identifier conformance

Korea publishes **four mutually incompatible national identifier schemes into one GLEIF field**:

| Authority | Register | Format | Records |
|---|---|---|---|
| `RA000657` | 사업자등록, National Tax Service | `999-99-99999` | 1,470 |
| `RA000419` | 등기, Supreme Court Registry | `999999-9999999` | 323 |
| `RA000658` | 펀드코드, Korea Securities Depository | various | 176 |
| `RA999999` | no authority available | none | 363 |

Findings across 2,760 Korean LEI records:

- **19 corporate registration numbers fail their check digit**, including 한국원자력연구원 and
  골드만삭스코리아. The algorithm is hand-verified against Samsung Electronics' number.
- **3 records are filed under the wrong authority**, with 10-digit tax numbers under the Supreme
  Court's corporation-registration code.
- **41.5 per cent of Korean LEIs are LAPSED**, against a 35.0 per cent global rate.

## Ownership structure

Every entity must name a consolidating parent or file an exception with a reason. The reasons are
the ownership signature, and Korea's differs sharply from the world.

| | Korea | Taiwan | Global |
|---|---|---|---|
| Declares a direct parent | 14.2% | 11.0% | |
| Files a reporting exception | 83.8% | 85.6% | |
| `NATURAL_PERSONS` | **45.8%** | 8.0% | 36.9% |
| `NON_CONSOLIDATING` | 20.4% | **63.7%** | 34.7% |
| `NON_PUBLIC` | **10.5%** | 7.9% | 3.4% |
| `NO_LEI` | **8.5%** | 8.6% | 3.8% |

Restricted to `GENERAL` operating companies, the like-for-like comparison, Korea reports
`NATURAL_PERSONS` at **44 per cent** against Taiwan's **17 per cent**.

**What this is not.** GLEIF Level 2 records *accounting consolidation*, not legal control. The
claim is that the model the world uses classifies Korean control as predominantly family-held,
which is consistent with chaebol structure. It is not a direct measurement of chaebol control.

## A possible data-quality issue, raised upstream

Korean entities in the `FUND` category report `NATURAL_PERSONS` at 50 per cent, while Taiwanese
funds report `NON_CONSOLIDATING` at 84 per cent, which is the expected pattern for funds. This
looks like systematic exception-reason mis-selection rather than a real ownership signal.

## What we did not do

The Korea Fair Trade Commission's business group portal publishes designated chaebol affiliate
lists. Its `robots.txt` **disallows** `/egps/wi/stat/kap/searchPsitnCmpnyList.do`, the affiliate
list endpoint. We did not scrape it and attempted no workaround. Everything above comes from
GLEIF golden copy files, which are CC0 and keyless, and which are a better source anyway.

## Sources

GLEIF LEI records, relationship records and reporting exceptions, golden copy of 17 August 2026,
CC0, no registration required.

## Contact

Kampakis and Co Ltd, trading as The Tesseract Academy. fabio@thetesseractacademy.com

Code MIT. Documentation CC BY 4.0.
