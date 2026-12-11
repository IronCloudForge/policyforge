# PolicyForge

**PolicyForge is an independent, uncompensated, open-source research project on corpus-grounded, provenance-preserving extraction of regulatory documents into structured, machine-readable data.**

The active research corpus is **public-domain U.S. civil aviation maintenance regulation**: Title 14 of the Code of Federal Regulations (starting with Part 43) and FAA Airworthiness Directives (ADs). The long-term research question is whether a regulatory data layer can be built that pairs the exact, current text of an obligation with the record that shows it was met, and that flags when a new AD or rule revision changes that obligation, without the extraction step ever inventing text the source does not contain.

> [!IMPORTANT]
>
> ## Research artifact — not an airworthiness or legal authority
>
> Nothing in this repository is an official FAA publication, an approved maintenance program, an airworthiness determination, legal advice, or a substitute for the current regulation or AD. Source documents here are **point-in-time snapshots** and are not monitored for amendment, correction, supersession or rescission.
>
> For compliance, use the official sources: the Federal Register and the annual Code of Federal Regulations on [govinfo.gov](https://www.govinfo.gov/), the FAA Dynamic Regulatory System, and a properly certificated mechanic, inspector or repair station. Where this repository and an official source differ, the official source controls.
>
> PolicyForge is not affiliated with, endorsed by, or representative of the FAA or any other Federal agency.

---

## Why aviation maintenance regulation

The project's first corpus taught that recovering words is not the same as recovering obligations (see [prior research](#prior-research-usda-directives-2026)). Aviation maintenance regulation is a harder and more consequential test of the same methodology, because its obligations depend on:

* **Applicability graphs:** make, model, serial-number ranges, installed part numbers, ship-date ranges, and installed modifications (STCs).
* **Usage and calendar triggers:** time in service, flight hours, cycles, calendar months and years, oil changes, overhauls, and "whichever occurs first / later" combinations.
* **Revision and supersession chains:** effective dates, superseded ADs, credit for previous actions, Alternative Methods of Compliance (AMOCs) that do or do not carry over, and terminating actions.
* **Record and authority obligations:** the record-entry elements of 14 CFR §§ 43.9 and 43.11, and who may perform, inspect, approve or record (owner/pilot, A&P, IA, repair station, FAA office).
* **Incorporation by reference:** ADs that require work "in accordance with" a manufacturer's service bulletin the corpus may not lawfully contain.

All corpus documents are U.S. Government works. OEM service bulletins are referenced by identifier and metadata only; their content is not ingested.

---

## Methodology

PolicyForge keeps two problems separate.

**Physical extraction** — can the system recover exactly what the source says: text, headings, enumerators, nested paragraphs, tables, figures, page boundaries and provenance?

**Normative extraction** — can it determine what that text requires: obligations, prohibitions, permissions, conditions, exceptions, hedges, temporal triggers, inherited context and responsible roles?

A document can pass the first and fail the second. That distinction drives the architecture:

```text
PDF media set (root source evidence)
    ↓
Spatially-aware, full-page-context VLM / layout extraction
    ↓
HTML (structural representation)
    ↓
JSON (source of truth for downstream analysis)
```

There is no plain-text intermediate. The prior corpus showed that flattening to text silently merges statements at page boundaries and destroys table semantics, and FAA ADs routinely put their applicability tables, compliance-time tables and formulas in images that no text extractor sees.

Two governing principles carry over unchanged:

> **Let the corpus teach us the data model.**
>
> **Quality thresholds are evidence-derived, not invented.**

Hedges such as *unless already done*, *where applicable*, *whichever occurs later* and *or other approved data* are treated as policy meaning, not noise. Parent-clause actors and modals that govern child items are modeled explicitly, and responsible-party identification is treated as semantic role attribution, not entity recognition.

The phase-gated method (Phase 0 corpus integrity → Phase 1 linguistic and deontic analysis → Phase 2 representation discovery → Phase 3 extraction → Phase 4 validation → v4 cross-document reasoning) is documented in [`docs/methodology/`](docs/methodology/README.md).

---

## Current status: pilot

The pilot corpus is **14 CFR Part 43** plus **five FAA Airworthiness Directives** chosen to span one-time, recurring, table-driven, formula-driven and superseding cases. The pilot exists to measure how these documents fail, not to produce usable compliance data. See [`docs/aviation/pilot-plan.md`](docs/aviation/pilot-plan.md).

## Repository structure

| Path | Status | Purpose |
| --- | --- | --- |
| `docs/methodology/` | Current | Domain-agnostic PolicyForge methodology |
| `docs/aviation/` | Current | Aviation domain notes and the [pilot plan](docs/aviation/pilot-plan.md) |
| `archive/usda-policy-2026/` | Frozen | Prior research (see below) |
| [`corpus/`](corpus/README.md) | Scaffolded | Source snapshots (PDF media sets) with a manifest per document: source URL, retrieval time, SHA-256, citation, effective date, and what each document references that the corpus does not hold. PDFs pending fetch. |
| [`schemas/`](schemas/README.md) | Draft | Provenance and manifest schemas only, until Phase 2 derives an extraction schema from evidence |
| [`pipeline/`](pipeline/README.md) | Fetch only | Fetch, extraction and verification code; only the fetch-and-hash step exists |
| `evaluation/` | Planned | Gold annotations and metrics for Phase 4 |

## Prior research: USDA directives (2026)

From August to October 2026 PolicyForge used a frozen snapshot of U.S. Department of Agriculture Departmental Directives as its research corpus. That work, including its source snapshot, pilots, failure analyses and adversarial review, is preserved unchanged in [`archive/usda-policy-2026/`](archive/usda-policy-2026/README.md). It is not maintained, and the active aviation work shares no data with it.

## Use and citation

Treat everything here as a research snapshot. Keep source documents distinct from machine-derived artifacts, preserve snapshot dates when reusing derived data, and never present a PolicyForge interpretation as an FAA determination.

> **Recover the source faithfully. Understand the language empirically. Extract obligations with provenance. Validate the result. Only then reason across documents.**

## License

PolicyForge is free to use, and reuse must credit its author.

* **Code** is licensed under the [Apache License, Version 2.0](LICENSE). Redistributions must keep the copyright notice and the [`NOTICE`](NOTICE) file.
* **Documentation, schemas, annotations and other non-code content** are licensed under [CC BY 4.0](docs/LICENSE-docs.md).
* **U.S. Government source documents** (CFR, Federal Register, FAA ADs, and the archived USDA directives) are public domain in the United States and are not covered by either license.

Please credit reuse as: *PolicyForge by Paul Zedeck, https://github.com/IronCloudForge/policyforge*.
