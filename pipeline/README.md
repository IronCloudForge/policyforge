# Pipeline

The pipeline follows the PolicyForge method, with no plain-text intermediate:

```text
fetch (root-evidence PDF, hashed)  →  layout / VLM extraction  →  HTML (structure)  →  JSON (source of truth)  →  verification
```

| Stage | Folder | Status |
| --- | --- | --- |
| Fetch and hash root evidence | [`fetch/`](fetch/) | Working: `fetch_sources.py` for govinfo PDFs, `ecfr_pull.py` for eCFR point-in-time XML (standard library only) |
| Segment shared Federal Register pages into one document per AD | `segment/` | Planned, Phase 0 |
| Spatially-aware extraction to HTML | `extract/` | Planned, Phase 0; must recover image-only tables, formulas and figures |
| HTML to JSON | `structure/` | Planned; JSON shape waits for Phase 2 evidence |
| Verification against source and cross-checks | `verify/` | Planned, Phase 0 and Phase 4 |

Every derived artifact is recorded in its document's `manifest.json` under `derived_artifacts` with its hash, extraction method and version, and transformations, matching the source lineage map in [`docs/methodology/v3-phase-0-corpus-integrity.md`](../docs/methodology/v3-phase-0-corpus-integrity.md).

## fetch_sources.py

```sh
python3 pipeline/fetch/fetch_sources.py --dry-run   # list pending downloads
python3 pipeline/fetch/fetch_sources.py             # download pending PDFs, hash them, update manifests
python3 pipeline/fetch/fetch_sources.py --verify    # re-hash committed PDFs against their manifests
```

`--verify` also re-hashes eCFR pulls. It fetches only `https` URLs on govinfo.gov, rejects any response that is not a PDF, and never overwrites an artifact already marked `fetched`. To refetch on purpose, reset that artifact's `status` to `pending_fetch` and commit the change with a reason.

## ecfr_pull.py

Pulls one CFR part from the [eCFR versioner API](https://www.ecfr.gov/reader-aids/ecfr-developer-resources) as it stood on one date, and records the provenance of every response.

```sh
python3 pipeline/fetch/ecfr_pull.py --title 14 --part 43 --dry-run        # show the date and the requests
python3 pipeline/fetch/ecfr_pull.py --title 14 --part 43                  # pin to eCFR's up_to_date_as_of
python3 pipeline/fetch/ecfr_pull.py --title 14 --part 43 --date 2026-11-23
```

It writes `corpus/far/14-cfr-43/ecfr-<date>/` with the part's full XML (`/full/{date}/title-14.xml?part=43`), its amendment history up to that date (`/versions`), its place in the title (`/ancestry`), eCFR's currency dates at pull time (`/titles.json`) and a `manifest.json` holding each request URL, SHA-256, size and retrieval time.

* **Always pinned.** The date defaults to the title's `up_to_date_as_of`, never "today", and a date after it is refused, because eCFR only claims to be current to that date.
* **Never overwritten.** An existing snapshot folder is left alone unless `--force` is given. A new date is a new folder, so pulls accumulate as a history.
* **Unofficial.** eCFR calls itself authoritative but unofficial. It is the working source for FAR text; the annual CFR edition in `corpus/far/14-cfr-43/cfr-2026/` stays the legal anchor, and Phase 0 logs every difference between them.
* **Compressed transfer.** The `/full` endpoint answers 406 unless the request allows compression, so every request sends `Accept-Encoding: gzip`. The body is decompressed before it is hashed and saved.
* **No partial folders.** All responses are fetched before anything is written, so a failed request leaves nothing behind.
* **Endpoints confirmed live.** `/titles.json`, `/full`, `/versions` and `/ancestry` were all confirmed against the live API on 2026-12-11 (first pull: `corpus/far/14-cfr-43/ecfr-2026-12-09/`).
* **Bytes may not repeat.** Two pulls of the same date are not guaranteed to be byte-identical, so the hash identifies a pull, not the regulation.
