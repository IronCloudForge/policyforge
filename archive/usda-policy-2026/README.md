# Archive: USDA Departmental Directives research (frozen August 2026)

> [!WARNING]
> **Frozen, unmaintained research history.** Nothing in this directory is current USDA policy, an official USDA product, or endorsed by USDA. It is kept so that PolicyForge's methodology and its failures remain inspectable. Do not build new conclusions on these files. The active project is described in the [root README](../../README.md).

## What this is

From August to October 2026, PolicyForge used a static snapshot of USDA Departmental Directives (DR, DM, DN, DG and Secretary's Memoranda), captured **August 16, 2026**, as its research corpus. The snapshot was very likely a subset of USDA's full directive population, and about 69 of its directives stated expiration dates that had already passed when the pilot ran.

This directory preserves that work exactly as it stood when the project pivoted to FAA aviation maintenance regulation in December 2026. Files were moved here with `git mv`, so `git log --follow <path>` shows each file's full history. The pre-pivot tree is also tagged `usda-snapshot-2026-08`.

## Contents

| Path | What it is |
| --- | --- |
| `PROJECT-README-2026-08.md` | The project README as it stood before the pivot. Some of its links and paths were already out of date (see Known inconsistencies) |
| `policy-source/` | 313 source PDFs, the root evidence for the snapshot |
| `policy-text/` | 330 plain-text transcriptions. This is the text intermediate the project later abandoned; the original README mislabeled it as HTML/JSON pipeline output |
| `pf-llama-extract/` | LlamaExtract JSON for 90 of the 313 PDFs (October 2026), a PDF-native extraction pass run through a third-party cloud service |
| `extraction-samples/` | Single-document extraction outputs (DR 3105-001) used to test schema versions |
| `schemas/` | Draft USDA directive extraction schemas (1xxx v1, 3xxx v2.1) and a test schema |
| `ontology/` | Pre-foundation JSON schemas and a Turtle ontology. Untrusted. Their `$id` values use a `usda.gov` namespace that PolicyForge never controlled |
| `policy-manifest/` | Stage 1 linguistic pilot (n=5), versions 1 and 2, including the 2026-08-24 correction on DR/DM companion instruments |
| `policyforge_pilot_v3/` | Pilot `pf-v3-pilot-001` (7 documents) that measured the form-feed defect |
| `policy-as-code/` | Deprecation notice for the removed Rego/OSCAL artifacts |
| `docs/` | Project-state context, the PDF re-ingestion diagnostic, and superseded reference files (`_old/`) |
| `adversarial-review-2026-08-23.md` | The adversarial assessment of the original thesis |
| `knowledge/` | Three design and findings documents converted from GitHub issues #1, #3 and #5: the solution architecture, the SSTI schema v1.1, and the failure mode catalog |

## What this corpus taught the project

These lessons are why the methodology now lives in [`docs/methodology/`](../../docs/methodology/README.md) and is applied unchanged to the aviation corpus.

1. **Plausible output is not evidence.** Every one of the 330 text transcriptions contained page-break form feeds, and 1,395 enumerated statements across 213 documents were silently absorbed into the preceding statement. Structured output looked clean while operating on corrupted evidence.
2. **Plain text is a dead end for structure.** Recovering structure after flattening a PDF to text loses page geometry, tables and reading order. The architecture moved to PDF → spatially-aware VLM extraction → HTML → JSON.
3. **Modal verbs are not enough.** Obligations appeared through *is responsible for*, *will ensure*, passive assignments, and parent clauses whose actor and modal govern child items.
4. **Hedging is meaning.** *As appropriate*, *where practicable* and similar phrases change scope and force and must not be normalized away.
5. **A named entity is not a responsible party.** Who performs, approves, oversees or is merely mentioned is a relation-extraction problem.
6. **Correct the record in place.** The DR/DM "duplicate" finding was wrong; it was corrected inline rather than rewritten, which is the provenance discipline the project keeps.
7. **Rego, OSCAL and NIST mapping were dropped from scope**, not deferred, after the artifacts generated from unvalidated extraction proved unreliable.

## Known inconsistencies, left as found

* `PROJECT-README-2026-08.md` links to `docs/phase-N-*.md`; the files were named `docs/v3-phase-N-*.md`.
* It describes a `policy-text-legacy/` directory that never existed in the repository.
* The pilot scripts contain hard-coded paths (`/tmp/pf/…`, `/tmp/work/…`) and a `clean/` path where the folder is `clean_text/`; they will not run as committed.
* `schema_test_2.json` and `schema_test_2.1.json` are extraction outputs, not schemas.
