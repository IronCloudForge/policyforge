# Structural Stand-off Token Index (SSTI) schema v1.1 (August 2026)

> [!NOTE]
> **Converted from GitHub issue [#3](https://github.com/IronCloudForge/policyforge/issues/3)**, "# Policy Forge — Structural Stand-off Token Index (SSTI) Schema", opened by pzedeck on 2026-08-26 and closed once this file reached `main`. The issue had no comments. Everything below the line is the issue body exactly as written; nothing was edited, corrected or updated. Checklists were open work items in the issue and are not a live task list. Like the rest of this archive, it describes the frozen USDA research corpus and is not current USDA policy.

**What it covers:** The approved design for a lossless positional token index with stand-off annotation layers (ISO 24612, CoNLL-U, positional inverted index, property graph), including the base token record, document index record, the dual-encoding acceptance test, and known limitations. It was written for a build against the plain-text USDA corpus, which the project later abandoned for PDF-native extraction.

---

**Version:** 1.1  
**Date:** 2026-08-26  
**Status:** Approved design — pre-decisional 
**Supersedes:** Positional/Structural Corpus Index ("Grid") Schema, 2026-08-25  
**Target build environment:** USDA ROOTS Foundry tenant, AIP agent build  
**Repository:** `IronCloudForge/policyforge`, branch `PF_v3`

---

## 1. Formal architecture

The SSTI is a **lossless positional token index** — an exact, stable address for every token in a document, recorded before any linguistic annotation is applied. It answers *where is this token, structurally and linearly* — nothing else. All semantic and linguistic annotation (modal-verb classification, hedge detection, deontic strength, actor resolution) attaches to SSTI coordinates as independent **stand-off annotation layers**, never by modifying the base index.

### Standards alignment

| Standard | Implementation in SSTI |
|---|---|
| Stand-off Annotation (ISO 24612 / STAM) | Core architecture — source text is immutable primary data; all metadata is stored in external annotation layers that pointer-reference character span anchors (`char_span_start`, `char_span_end`) via the stand-off pointer (`token_id`) |
| Positional Inverted Indexing (Lucene / Elasticsearch) | Retrieval layer — `token_index` enables proximity queries, phrase reconstruction, and corpus-scale frequency and distribution analysis without rescanning source files |
| CoNLL-U (Universal Dependencies project) | Schema format — per-token-row tabular structure with `token_form` (FORM), `form_normalized` (LEMMA), `token_index` (ID), and `structural_head` (HEAD); extended for document-structural hierarchy |
| Property Graph (Neo4j / AWS Neptune model) | Relationship model — token records are property nodes; structural and semantic edge types are derivable from base index fields and are instantiated as future annotation layers, not stored in the base index |

### Primary theoretical extension

CoNLL-U HEAD operates at the **syntactic word level**: the governing word in a sentence-level dependency parse. The SSTI extends HEAD to the **document-structural section level**: `structural_head` is the governing document section in a hierarchical policy corpus. This extension is required for regulatory corpus analysis, where obligation scope propagates through document hierarchy, not through sentence-level syntax. The dual-encoding finding (§5) is the evidence that sentence-level syntactic dependency is insufficient for this corpus.

### Epistemic model

```
SOURCE EVIDENCE
  → SSTI base index (physical / structural representation)
    → stand-off annotation layers (linguistic characterization)
      → policy interpretation
        → derived policy inference
```

The SSTI **is** the physical/structural representation layer. It must be built and validated before any annotation layer is trusted.

---

## 2. Design principles

1. **Source text is immutable primary data.** The SSTI is a stand-off annotation base layer per ISO 24612. Source files are never modified. All metadata is stored externally and pointer-referenced via character span anchors. This permits multiple simultaneous annotation passes — modal classification, hedge detection, actor resolution — without any pass corrupting the source text or another pass's output.

2. **Position is graph-shaped, not merely linear.** A token's location must capture both its linear position in the document (`token_index`) and its structural path (`section_path`, `structural_head`). Linear adjacency alone is insufficient — see §5 (dual-encoding acceptance test).

3. **Annotation layers never mutate the base index.** Any linguistic tag is a separate annotation layer record keyed to `token_id`. The base index record is never edited to carry interpretation. Every tag is independently falsifiable and re-derivable without re-indexing.

4. **The index must represent one-to-many structural head relationships.** A single modal verb at one structural depth can govern multiple children (nested/delegated pattern) or govern content inline at the same depth (inline pattern). `structural_head` and `section_path` together enable "what does this section's head govern" queries. See §5.

5. **No semantic disambiguation at index-build time.** Disambiguation (e.g., "May" as calendar month vs. deontic modal) is an annotation-layer concern. The SSTI indexes literal tokens as they appear in source.

6. **`structural_depth` is a precomputed property, not a derivable redundancy.** In a property graph, depth from root is a traversal result. In the tabular Foundry environment, graph traversal across a columnar store is expensive. `structural_depth` is stored as a cached graph-traversal result — a deliberate denormalization for the target platform.

7. **`whitespace_columns` and `whitespace_depth` are independent of `structural_depth` and serve as cross-validation signals.** `structural_depth` is derived from numbering-convention pattern recognition (e.g., "1.", "a.", "(1)"). `whitespace_depth` is derived from physical margin indentation with no knowledge of numbering convention. Where these two signals disagree, the disagreement is a **structural parse conflict flag** — surfaced as a data quality signal, not silently resolved in favor of either signal. Disagreement is information.

---

## 3. Base token record

One record per token. The base index. Immutable once built.

```json
{
  "doc_id":             "DR3105-001",
  "token_id":           "DR3105-001_T000509",
  "schema_version":     "ssti_v1.1",
  "token_form":         "will",
  "form_normalized":    "will",
  "token_index":        509,
  "structural_depth":   2,
  "section_path":       "6.a",
  "structural_head":    "6",
  "whitespace_columns": 5,
  "whitespace_depth":   2,
  "source_line":        105,
  "char_span_start":    8123,
  "char_span_end":      8127
}
```

### Field reference

| Field | Type | Standard mapping | Description |
|---|---|---|---|
| `doc_id` | string | — | Stable document identifier (DR/DM number). |
| `token_id` | string | Positional inverted index: composite posting key; stand-off annotation: stand-off pointer | Unique per-token identifier: `{doc_id}_T{token_index, zero-padded 6 digits}`. Globally unique across the corpus. Serves as the stand-off pointer in all annotation layer records. |
| `schema_version` | string | — | Schema version string at index build time (e.g., `"ssti_v1.1"`). Required for reproducibility and future schema evolution tracking. |
| `token_form` | string | CoNLL-U: FORM | Literal token as it appears in the source text. Read-only after index build. |
| `form_normalized` | string | CoNLL-U: LEMMA (case-normalized only; not morphologically lemmatized — distinguish from full CoNLL-U LEMMA) | Lowercased form for matching and frequency analysis. `token_form` preserves original casing. |
| `token_index` | integer | CoNLL-U: ID; positional inverted index: token position (posting position) | Linear token sequence number, document-scoped, zero-based. Enables proximity queries (`term_A` within N tokens of `term_B`) and corpus-scale distribution analysis. |
| `structural_depth` | integer | Property graph: precomputed hop-count from document root node | Structural hierarchy depth derived from numbering-convention pattern recognition. 0 = preamble / front matter; 1 = top-level section; 2 = first sub-level; 3 = second sub-level, etc. Stored as a cached graph-traversal result for tabular query efficiency. |
| `section_path` | string | SSTI extension — no direct CoNLL-U equivalent; maps to "section node ID" in property graph | Full structural address of the section containing this token, e.g., `"6.a.(1)"`. The token's primary structural coordinate. Derived from the source document's own native numbering — no imposed coordinate system. |
| `structural_head` | string | CoNLL-U: HEAD (extended to document-section level; not syntactic word level) | The `section_path` value of the governing structural section — one level up in the document hierarchy. Enables "what does this section govern" queries without re-walking the document tree. Analogous to CoNLL-U HEAD but operates at document-section level, not syntactic word level. This is the SSTI's primary theoretical extension from CoNLL-U. |
| `whitespace_columns` | integer | — | Raw count of leading whitespace columns on the token's source line, tabs expanded to a fixed width (fix this constant corpus-wide before running). Typographic signal independent of numbering convention. |
| `whitespace_depth` | integer | — | `whitespace_columns` quantized into indentation stops by clustering nearby raw values (e.g., 0–2 cols = stop 0, 3–6 = stop 1). Where `whitespace_depth ≠ structural_depth`, flag as structural parse conflict — see §7. |
| `source_line` | integer | — | Original line number in the source text file. Provenance audit trail back to source. |
| `char_span_start` | integer | Stand-off annotation: character span anchor (start) | Start character offset into the immutable source text file. |
| `char_span_end` | integer | Stand-off annotation: character span anchor (end) | End character offset. Must satisfy the provenance invariant: `source_text[char_span_start:char_span_end] == token_form`. This is the test that makes the SSTI a true lossless positional index. `token_index` alone cannot reconstruct exact source position across whitespace, punctuation, or line-wrap variance. Both span anchors are required and non-nullable. |

### Design note — `structural_head` vs. CoNLL-U HEAD

CoNLL-U HEAD is an integer pointing to another token's `token_index` (the syntactic head word). `structural_head` is a string pointing to a `section_path` (the governing document section). These are different relationships: one is within-sentence syntactic dependency; the other is cross-sentence document-structural scope inheritance. The string form is correct for structural addressing. The divergence from CoNLL-U's integer HEAD is intentional — it is the schema's extension for regulatory corpus analysis. Downstream annotation layers that need to recover syntactic dependency (token-level HEAD) may add that as a separate annotation layer when methodology is settled.

### Design note — `char_span_start` / `char_span_end` vs. `token_index`

These serve different abstraction levels and neither is redundant. `token_index` = token-space position (posting-list key for retrieval, proximity queries, distribution analysis). `char_span_start` / `char_span_end` = character-space span anchors (stand-off provenance guarantee, round-trip verification against source). Both are required.

---

## 4. Document index record

One record per document. Stored as a separate dataset from token records. The document node in property graph terms — defines the valid `token_index` range and structural parsing metadata for each document.

```json
{
  "doc_id":                              "DR3105-001",
  "schema_version":                      "ssti_v1.1",
  "total_tokens":                        1847,
  "structural_convention":               "numbered-lettered-parenthetical",
  "structural_convention_confidence":    "high",
  "corpus_snapshot_date":                "2026-08-16",
  "corpus_disclaimer":                   "Research snapshot — not an authoritative live source of current USDA policy. Official USDA policy may change without notice."
}
```

### Field reference

| Field | Type | Description |
|---|---|---|
| `doc_id` | string | Stable document identifier — primary key; foreign key to all token records for this document. |
| `schema_version` | string | Schema version at index build time. |
| `total_tokens` | integer | Total token count — defines valid `token_index` range (0 to `total_tokens − 1`) for this document. Required for positional inverted index correctness. |
| `structural_convention` | string | Structural pattern family detected during index build (e.g., `"numbered-lettered-parenthetical"` for the 1. / a. / (1) convention common in DR/DM documents). Parameterizes the `section_path` parsing logic applied to this document. |
| `structural_convention_confidence` | enum: `"high"` / `"low"` / `"failed"` | Pattern-matching confidence. `"failed"` = document could not be structurally parsed under any known convention; token records exist but `section_path` and `structural_head` values are unreliable and the document must be flagged for manual structural review. No annotation layer should be run against a `"failed"` document until structural parsing is manually corrected or re-parameterized. |
| `corpus_snapshot_date` | date | Date the corpus was frozen. For the initial USDA policy-text snapshot: 2026-08-16. |
| `corpus_disclaimer` | string | Required disclosure on all public-facing outputs per project policy: "Research snapshot — not an authoritative live source of current USDA policy. Official USDA policy may change without notice." |

---

## 5. Acceptance test — dual-encoding obligation structure

This is a logged Phase 1 corpus finding. It must be a build-time pass/fail test on any SSTI build — not a design note.

**Pattern 1 — Nested/delegated.** Source: DR3105-001 §6.a:

> *"The USDA CIO will: (1) Preside over the CIO Council; (2) Appoint the OCIO Executive Secretariat; and (3) Serve as a voting member."*

Expected SSTI behavior: token `"will"` at `section_path = "6.a"`, `structural_depth = 2`. Three child sections exist at `structural_depth = 3` with `structural_head = "6.a"` and `section_path` values `"6.a.(1)"`, `"6.a.(2)"`, `"6.a.(3)"`. A query on `structural_head = "6.a"` must return all three child sections — not just the linearly adjacent token. The SSTI must expose sufficient structural information for a downstream GOVERNS annotation layer to determine that the modal at `6.a` may govern all three descendant sections without re-parsing source structure. Whether it in fact does govern them is a linguistic inference made at the annotation layer; the SSTI does not assert it.

**Pattern 2 — Inline.** Source: DR3105-001 §3.b:

> *"It will remain in effect until superseded or expiration."*

Expected SSTI behavior: token `"will"` at `section_path = "3.b"`, `structural_depth = 2`, with the entire obligation clause (`"remain"`, `"in"`, `"effect"`, ...) also at `section_path = "3.b"`, same depth — no child sections, no nesting. The modal's governed content is linearly adjacent and structurally coincident.

**Test criterion:** the same schema must correctly represent both patterns from the same document with no special-casing in the schema. The parser may use different recognition logic internally to detect which pattern applies (numbered descendant marker present → nested; absent → inline). What is required: both patterns produce records that conform to the base token record schema without deviation, and downstream annotation layers must not require different data models for the two cases. If the FDE build cannot represent both patterns under one data model, the schema is not yet correct — flag and return for redesign.

---

## 6. Stand-off annotation layer

All linguistic and semantic metadata is stored in annotation layers — never in the base index. This is the stand-off annotation principle per ISO 24612. An annotation layer is a separate dataset of records keyed to `token_id`. Each record annotates one base index token.

### Annotation layer record schema

```json
{
  "annotation_layer":         "modal_classification",
  "annotation_layer_version": "v1",
  "token_id":                 "DR3105-001_T000509",
  "annotation_value":         "deterministic",
  "annotation_confidence":    null,
  "annotation_method":        "TBD — Phase 1 linguistic analysis, methodology not yet settled",
  "annotation_date":          "TBD"
}
```

`token_id` is the stand-off pointer — it references the base index record without modifying it. This is what makes a false-positive tag (e.g., "May 24, 2021" mis-tagged as deontic modal "may") correctable by re-running only the affected annotation layer without touching the base index or any other layer.

`annotation_layer` + `annotation_layer_version` together identify the specific pass. A layer may be re-run under a revised methodology without overwriting the prior version. Queries must specify which version they are reading — directly serving the standing rule against restating agent output from a prior pass rather than recomputing independently.

### Layer join model

**GIS analogy:** the base index is the shared spatial reference frame (the base map). Annotation layers are independent thematic overlays — zoning, elevation, hydrology — that describe different attributes of the same space. Each layer can be queried individually or joined to any other layer through the shared coordinate reference. The SSTI `token_id` is that coordinate reference.

All cross-layer queries join through `token_id` back to the base index. No annotation layer references another annotation layer directly. This keeps every layer independently buildable, re-runnable, and disposable: a layer can be dropped and rebuilt from scratch without touching the base index or any other layer.

### Property graph edge types

Token records are property nodes. The following edge types are derivable from base index fields or require annotation layer inference. Edges are not stored in the base index.

**Structural edges** — derivable from the base index at query time; no separate annotation layer required:

| Edge type | Derivation from base index |
|---|---|
| `NEXT_TOKEN` | Consecutive `token_index` within same `doc_id` |
| `IN_SECTION` | `token_id → section_path` |
| `CHILD_OF` | `section_path → structural_head` |
| `HAS_SPAN` | `token_id → (char_span_start, char_span_end)` |

**Semantic edges** — future annotation layers; each requires settled methodology before build:

| Edge type | Annotation layer | Dependency | Status |
|---|---|---|---|
| `GOVERNS` | Modal verb token → governed obligation child sections | Phase 1 grammar design | Not yet settled |
| `ASSIGNS_TO` | Obligation token → responsible actor | Phase 3 obligation extraction | Deferred |
| `CROSS_REFERENCES` | `section_path` → cited DR/DM, statute, or standard | Deterministic extraction (regex on known citation formats) | Near-term candidate; not in current scope |

### Candidate future annotation layers

Naming something a candidate layer must not become a mechanism for beginning annotation before methodology is settled. A layer is buildable only once its methodology is independently validated. This table is a forward-planning placeholder — not a build queue.

| Annotation layer | Annotates | Status |
|---|---|---|
| `modal_classification` | `deterministic / hedged / conditional / permissive` per modal-verb token | Phase 1 — methodology not yet settled |
| `hedge_signal` | Hedge category, matched phrase, governing verb | Seven-category taxonomy exists from 3000-series discovery work; corpus-wide re-validation pending |
| `actor_resolution` | Responsible-party actor ID, resolution status (`resolved / unresolved / conflicting`) | Semantic relation extraction — methodology not yet settled |
| `normative_stance` | Candidate class from `prohibited → descriptive` continuum | Taxonomy must emerge from observed corpus behavior — not yet an approved ontology |
| `cross_reference` | Outbound citation to DR/DM, statute, or standard | Near-term deterministic candidate |

---

## 7. Known limitations — flag, do not silently resolve

**No modal disambiguation at index-build time.** "May" as calendar month vs. deontic modal verb will be indexed identically as `token_form = "may"`. Disambiguation is an annotation-layer concern. The FDE build must not attempt to resolve this at index-build time.

**Structural convention patterns are family-specific.** The numbered-lettered-parenthetical convention observed in DR3105-001 may not hold for all ~330 documents — tables, definition lists, and the ~22 outlier documents over 20K tokens may break `section_path` parsing assumptions. Any document that cannot be confidently parsed must receive `structural_convention_confidence = "failed"` and be flagged for manual structural review — not silently force-fit.

**`structural_depth ≠ whitespace_depth` is a structural parse conflict flag, not an error.** Where the numbering-derived depth and the whitespace-derived depth disagree (e.g., a wrapped continuation line indented to align with a sub-item but not a new structural unit), both values must be preserved and the disagreement surfaced as a data quality signal. Silently resolving in favor of either signal loses information.

**The dual-encoding finding is not resolved by this schema.** The SSTI gives both encoding patterns a stable structural address. Parsing obligation scope under both patterns is Phase 1 grammar-design work — a future GOVERNS annotation layer, not a base index concern.

**`section_path` reliability depends on structural convention detection.** Documents with `structural_convention_confidence = "failed"` will have unreliable `section_path` and `structural_head` values. No annotation layer should run against a failed document until structural parsing is manually corrected or the convention is re-parameterized.

---

## 8. Future candidate — physical page-coordinate annotation layer

The current SSTI is built from plain-text source files (`/policy-text` on `main`). True physical X/Y page coordinates — character/word-level bounding boxes in points or millimeters from the page edge — exist only in PDF internal layout data. They are discarded by the PDF-to-text extraction step. `whitespace_columns` and `whitespace_depth` are the closest approximation available from `.txt` source; they are not equivalent to page coordinates and inherit any whitespace damage from the original extraction.

Recovering true physical coordinates requires re-extraction from source PDFs using a bounding-box-preserving method (e.g., pdfplumber, Adobe PDF Extract API). This is a candidate Stage 0 enhancement for the ~22 OCR-damaged outlier documents where extraction fidelity is already suspect. Evaluation criterion: measured improvement in structural fidelity on that subset — not adopted corpus-wide by default.

If recovered, physical coordinates would be delivered as a stand-off annotation layer (`physical_page_coordinate`) — not as base index fields — since they require a separate extraction pass from a different source format.

---

## 9. Scope boundary for initial FDE build session

**In scope:**
- Build the SSTI base token index (§3) and document index (§4) per this schema
- Run against the pilot document set
- Validate against §5 dual-encoding acceptance test (pass/fail)
- Report: token counts, `structural_depth` distribution, documents receiving `structural_convention_confidence = "failed"`, structural parse conflicts (`structural_depth ≠ whitespace_depth`)

**Out of scope:**
Building any annotation layer from §6; any modal-verb classification, hedge detection, obligation extraction, actor resolution, normative stance classification, or ontology/object-type decisions. This is base-layer (physical/structural representation) work only — per the standing sequencing gate: corpus integrity and structural indexing before linguistic annotation before obligation extraction.

---

*All corpus findings are pre-decisional and require human policy-owner review. This schema document is a research artifact; it does not constitute or supersede official USDA policy.*
