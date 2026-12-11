# Pipeline

The pipeline follows the PolicyForge method, with no plain-text intermediate:

```text
fetch (root-evidence PDF, hashed)  →  layout / VLM extraction  →  HTML (structure)  →  JSON (source of truth)  →  verification
```

| Stage | Folder | Status |
| --- | --- | --- |
| Fetch and hash root evidence | [`fetch/`](fetch/) | Working: `fetch_sources.py` (standard library only) |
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

It fetches only `https` URLs on govinfo.gov, rejects any response that is not a PDF, and never overwrites an artifact already marked `fetched`. To refetch on purpose, reset that artifact's `status` to `pending_fetch` and commit the change with a reason.
