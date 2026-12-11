# Schemas

Only one schema exists so far, and it is about **provenance, not meaning**.

| Schema | Describes | Status |
| --- | --- | --- |
| [`source-manifest.schema.json`](source-manifest.schema.json) | One `corpus/**/manifest.json`: where a source document came from, its identifiers, its hashes, what it references, and known integrity conditions | Draft, used by all seven pilot manifests |

There is **no extraction schema yet**. Applicability graphs, trigger expressions, supersession edges, role attribution and record-entry elements are Phase 2 representation candidates (see [`docs/aviation/pilot-plan.md`](../docs/aviation/pilot-plan.md)). They get a schema only after Phase 1 has measured how these documents actually express them. Inventing that ontology now would be the mistake the methodology exists to prevent.

## Why each manifest field exists

Every field is there because one of the pilot documents needed it.

| Field | Evidence from the pilot documents |
| --- | --- |
| `identifiers.product_identifier.label_in_source` | The FAA printed the same kind of identifier under three labels: *Directorate Identifier* (2011 ADs), *Product Identifier* (AD 2020-26-16) and *Project Identifier* (2025 and 2026 documents). Normalizing the label would erase a real change in the source. |
| `publication.start_page` / `end_page` | AD 2011-10-15 (76 FR 27863-27865) and AD 2011-10-09 (76 FR 27865-27872) share page 27865, and 27872 is shared with a Piaggio AD outside the pilot. Page ranges are needed to segment. |
| `references[].provenance_state: outside_corpus_not_ingestible` | ADs 2011-10-15, 2020-26-16 and 2026-04-11 require work in accordance with manufacturer bulletins that are incorporated by reference and cannot be ingested. |
| `references[].ibr_approved` | Bulletins appear in three roles: required and incorporated by reference (Airbus SB A320-92A1072, Piper SB 1345, Lycoming MSB 630B), guidance only (Piper SB 1379B, Lycoming MSB 480F), and the basis or condition for credit (Lycoming MSB 630A and 632B). |
| `references[].relationship: credit_for`, `credit_condition` | AD 2026-04-11 gives credit for actions done under ADs 2017-16-11 and 2024-21-02 and under specific bulletins, and withholds it unless an MSB 632B check was done. |
| `references[].relationship: proposed_superseded_by` | NPRM FAA-2024-2142 proposes to replace AD 2020-26-16; no final rule was found on the check date. |
| `binding_status: non_binding_proposal` | The NPRM is in the corpus as context and must never yield obligations. |
| `known_issues` | Image-only tables and formulas (AD 2020-26-16), image-only measurement figures (AD 2011-10-09), shared Federal Register pages, and § 43.12 now reading [Reserved]. These seed the Phase 0 integrity defect registry. |
| `snapshot.monitored: false` | ADs are corrected, superseded and AMOC'd after publication; a snapshot is never current by default. |

Fields that are recorded but not yet constrained (`comment_period`, `status_check`) appear in one document each; they will be tightened if more documents need them.

## Validate

```sh
python3 -m pip install jsonschema   # if not installed
python3 -c "import json,glob,jsonschema; s=json.load(open('schemas/source-manifest.schema.json')); v=jsonschema.Draft202012Validator(s, format_checker=jsonschema.FormatChecker()); [print(p, [e.message for e in v.iter_errors(json.load(open(p)))] or 'OK') for p in sorted(glob.glob('corpus/**/manifest.json', recursive=True))]"
```
