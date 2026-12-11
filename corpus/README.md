# Corpus: 14 CFR Part 43 and five FAA Airworthiness Directives (pilot)

Every document here is a U.S. Government work and a **point-in-time research snapshot**. Nothing in this folder is monitored for amendment, correction, supersession or rescission, and none of it is an official copy. For compliance, use the Federal Register and the annual CFR on govinfo.gov.

## Layout

```text
corpus/
  far/14-cfr-43/cfr-2026/          14 CFR Part 43, annual edition revised as of January 1, 2026 (legal anchor)
  far/14-cfr-43/ecfr-<date>/       eCFR point-in-time pulls of Part 43 (working source), one folder per date
  ad/<AD number>/                  one folder per AD (final rule as published in the Federal Register)
  context/nprm/<docket>/           proposed rules: context only, never a source of obligations
```

Each folder holds a `manifest.json` (validated by [`schemas/source-manifest.schema.json`](../schemas/source-manifest.schema.json)) and, once fetched, `source.pdf`, the root evidence. Derived HTML and JSON will sit beside it and be listed in the manifest's `derived_artifacts`.

The unit is the **published document**, not the AD. An AD and its Federal Register document are one-to-one in this pilot, but Federal Register pages are shared between documents, so a per-document PDF can carry the tail of the previous rule and the head of the next. Segmenting is a recorded provenance step (see each manifest's `known_issues`).

## Pilot documents

| Folder | Document | Citation | Effective | Case |
| --- | --- | --- | --- | --- |
| `far/14-cfr-43/cfr-2026` | 14 CFR Part 43 (1-1-26 edition) | 14 CFR part 43 | as of 2026-01-01 | Record-entry and return-to-service rules |
| `ad/2011-10-15` | AD 2011-10-15, Airbus A318/A319/A320/A321 | 76 FR 27863 | 2011-05-31 | One-time, MSN list with gaps, installation prohibition |
| `ad/2025-02-11` | AD 2025-02-11, FS 2001/2002/2003 and Piper tube-and-fabric | 90 FR 9507 | 2025-03-20 | One-time, compliance time chosen by category table |
| `ad/2011-10-09` | AD 2011-10-09, Cessna 150 through 337 | 76 FR 27865 | 2011-06-17 | Recurring, supersedes AD 87-20-03 R2, AMOC carry-over |
| `ad/2020-26-16` | AD 2020-26-16, Piper PA-28/PA-32 | 86 FR 3769 | 2021-02-16 | Formula-driven interim AD, image-only table and formula |
| `ad/2026-04-11` | AD 2026-04-11, Lycoming engines | 91 FR 10506 | 2026-04-08 | Supersedes AD 2024-21-02, repetitive check, terminating action |
| `context/nprm/FAA-2024-2142` | NPRM to supersede AD 2020-26-16 | 89 FR 77457 | not a rule | Live supersession test |

## Root evidence and its status

For ADs, root evidence is the Federal Register final-rule PDF on govinfo; HTML and XML renditions are cross-checks. For Part 43, the working source is the eCFR, pulled as point-in-time XML with `pipeline/fetch/ecfr_pull.py`, and the annual CFR PDF on govinfo is the legal anchor it is checked against. The two already differ: Appendix A to Part 43 was amended on 2026-11-23 by Amdt. No. 43-65 (FR Doc 2026-23786, a technical amendment), after the annual edition's January 1 revision date.

**First live fetch: 2026-12-11.** All seven PDFs were downloaded from govinfo with `pipeline/fetch/fetch_sources.py`, and the first eCFR pull of Part 43 is in `far/14-cfr-43/ecfr-2026-12-09/`. Each manifest records the SHA-256, size, final URL and retrieval time, and its `known_issues` now record what was seen in the files themselves: which pages are shared with neighbouring documents, which pages hold images, and text-extraction warnings. To check the committed bytes against their manifests:

```sh
python3 pipeline/fetch/fetch_sources.py --verify  # re-hashes every fetched artifact
```

The PDFs are committed to the repository. They are public domain, small (a few hundred KB each), and the method treats the exact PDF bytes as evidence, so a URL alone is not enough.

## What the corpus deliberately does not contain

Each manifest's `references` lists every document the source points to and whether its content is here. Two states matter most:

* `outside_corpus_not_ingestible`: manufacturer service bulletins. ADs 2011-10-15, 2020-26-16 and 2026-04-11 require work "in accordance with" a bulletin that the Federal Register incorporated by reference. The corpus can say that the obligation exists and which bulletin revision governs it, but not what the procedure is. Any record built on these ADs is incomplete by construction and must say so.
* `referenced_not_in_corpus`: public documents not yet added, such as 14 CFR part 39 (every AD's AMOC paragraph invokes § 39.19), § 91.417, the superseded ADs, and 14 CFR part 3 subpart D (where falsification moved when § 43.12 was reserved in November 2025).
