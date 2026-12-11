# Structural Stand-off Token Index (SSTI)

**Status:** Draft specification, v2.0-draft  
**Scope:** v3, Phase 0 and Phase 2 support (Layer A source evidence and Layer B structural context)  
**Derived from:** SSTI schema v1.1 (2026-08-26), recorded in issue [#3](https://github.com/IronCloudForge/policyforge/issues/3) and preserved in the USDA archive. This version removes everything tied to that corpus and generalizes the fields that assumed plain-text input. Changes are listed in §10.

> **The SSTI answers one question: where is this token, structurally and linearly? Everything else is an annotation layer.**

---

## 1. Purpose

The SSTI is a lossless positional token index. It gives every token in a document an exact, stable address before any linguistic annotation is applied. Modal classification, hedge detection, deontic strength, actor resolution and every other interpretation attach to SSTI coordinates as independent **stand-off annotation layers**. They never modify the base index.

In the epistemic model used throughout this methodology, the SSTI is the physical and structural representation layer:

```
SOURCE EVIDENCE
  → SSTI base index (physical / structural representation)
    → stand-off annotation layers (linguistic characterization)
      → policy interpretation
        → derived policy inference
```

It must be built and validated before any annotation layer is trusted.

## 2. Standards alignment

| Standard | Use in the SSTI |
|---|---|
| Stand-off annotation (ISO 24612, STAM) | Core architecture. The canonical source text is immutable primary data; all metadata lives in external layers that point to character-span anchors through `token_id`. |
| Positional inverted index (Lucene, Elasticsearch) | Retrieval. `token_index` supports proximity queries, phrase reconstruction and corpus-scale distribution analysis without rescanning sources. |
| CoNLL-U (Universal Dependencies) | Row format. One row per token, with `token_form` (FORM), `form_normalized` (LEMMA, case-normalized only), `token_index` (ID) and `structural_head` (HEAD), extended for document hierarchy. |
| Property graph | Relationship model. Tokens are property nodes; structural edges are derivable from base fields, and semantic edges are future annotation layers, never stored in the base index. |

**Primary extension.** CoNLL-U HEAD points to the governing *word* in a sentence parse. `structural_head` points to the governing *section* in the document hierarchy. Regulatory text propagates obligation scope through hierarchy (a parent clause whose actor and modal govern enumerated children), not only through sentence syntax, so the index has to carry that address.

## 3. Design principles

1. **The canonical source text is immutable.** Source artifacts are never modified. Each document has one canonical text, defined in §5.1, against which every character span is measured.
2. **Position is graph-shaped, not only linear.** A token's location is both its linear position (`token_index`) and its structural path (`section_path`, `structural_head`).
3. **Annotation layers never mutate the base index.** Every tag is a separate record keyed to `token_id`, independently falsifiable and re-derivable without re-indexing.
4. **One-to-many structural heads must be representable.** A modal at one depth may govern several enumerated children (nested pattern) or content at the same depth (inline pattern). See the acceptance test in §7.
5. **No semantic disambiguation at build time.** Whether *may* is a month or a permission is an annotation-layer question. The index records literal tokens.
6. **`structural_depth` is a cached traversal result.** Depth from the root is derivable in a graph but expensive in a columnar store, so it is stored as a deliberate denormalization.
7. **Two independent depth signals, compared, never merged.** `structural_depth` comes from the document's own numbering. `typographic_depth` comes from an independent signal: indentation in a text artifact, or element nesting in a markup artifact. Where they disagree, the disagreement is a **structural parse conflict flag**, surfaced as a data-quality signal and never silently resolved in favor of either.

## 4. Base token record

One record per token. Immutable once built.

```json
{
  "doc_id":             "<stable document id>",
  "token_id":           "<doc_id>_T000509",
  "schema_version":     "ssti_v2.0-draft",
  "token_form":         "shall",
  "form_normalized":    "shall",
  "token_index":        509,
  "structural_depth":   2,
  "section_path":       "<native path, e.g. 43.9(a)>",
  "structural_head":    "<parent path, e.g. 43.9>",
  "typographic_raw":    5,
  "typographic_depth":  2,
  "source_locator":     "<line number or markup pointer>",
  "char_span_start":    8123,
  "char_span_end":      8128
}
```

The values are illustrative and are not drawn from a verified build.

| Field | Type | Description |
|---|---|---|
| `doc_id` | string | Stable document identifier, from the corpus source manifest. |
| `token_id` | string | `{doc_id}_T{token_index, zero-padded to 6 digits}`. Globally unique; the stand-off pointer for every annotation record. |
| `schema_version` | string | Schema version at build time. Required for reproducibility. |
| `token_form` | string | Literal token as it appears in the canonical text. |
| `form_normalized` | string | Lowercased form for matching and frequency analysis. Not morphologically lemmatized. |
| `token_index` | integer | Zero-based linear sequence number within the document. |
| `structural_depth` | integer | Depth from the document's own numbering convention. 0 = preamble or front matter, 1 = top-level unit, 2 = first sub-level, and so on. |
| `section_path` | string | Full structural address of the containing unit, written in the document's own native numbering. No imposed coordinate system. |
| `structural_head` | string | `section_path` of the governing unit one level up. String-valued because it addresses a section, not a token. |
| `typographic_raw` | integer or null | Raw value of the independent depth signal: leading whitespace columns (tabs expanded to a corpus-wide constant) for text artifacts, or element nesting level for markup artifacts. Null only where the artifact carries no such signal, recorded with a reason in the document record. |
| `typographic_depth` | integer or null | `typographic_raw` quantized into depth stops. Compared with `structural_depth`; see principle 7. |
| `source_locator` | string | Provenance trail back into the source artifact: a line number for text, an XPath or element ID for XML or HTML. |
| `char_span_start` | integer | Start offset into the canonical text. Non-nullable. |
| `char_span_end` | integer | End offset. Must satisfy the provenance invariant `canonical_text[char_span_start:char_span_end] == token_form`. |

`token_index` and the character spans are not redundant. One is the token-space posting key for retrieval; the other is the character-space provenance guarantee. Both are required.

## 5. Document index record

One record per document, stored as a separate dataset.

```json
{
  "doc_id":                            "<stable document id>",
  "schema_version":                    "ssti_v2.0-draft",
  "source_artifact_sha256":            "<hash of the artifact tokenized>",
  "canonical_text_method":             "<named, versioned serialization>",
  "canonical_text_sha256":             "<hash of the canonical text>",
  "total_tokens":                      1847,
  "structural_convention":             "<detected numbering family>",
  "structural_convention_confidence":  "high",
  "typographic_signal":                "markup_nesting",
  "corpus_snapshot_date":              "<date the corpus was frozen>",
  "corpus_disclaimer":                 "Research snapshot, not an authoritative or official copy of the source documents."
}
```

| Field | Type | Description |
|---|---|---|
| `source_artifact_sha256` | string | Hash of the exact artifact that was tokenized, matching the corpus source manifest. |
| `canonical_text_method` | string | The named, versioned procedure that produced the canonical text (§5.1). |
| `canonical_text_sha256` | string | Hash of the canonical text. Two builds with the same value must produce byte-identical token records. |
| `total_tokens` | integer | Defines the valid `token_index` range. |
| `structural_convention` | string | Numbering family detected at build time. Parameterizes `section_path` parsing. |
| `structural_convention_confidence` | enum `high` / `low` / `failed` | `failed` means no known convention parsed the document. Its tokens exist but `section_path` and `structural_head` are unreliable, and no annotation layer may run on it until structure is corrected or re-parameterized. |
| `typographic_signal` | enum `whitespace` / `markup_nesting` / `none` | Which independent depth signal fills `typographic_raw`. `none` requires a stated reason. |
| `corpus_snapshot_date` | date | Date the corpus snapshot was frozen. |
| `corpus_disclaimer` | string | Required on every public-facing output. |

### 5.1 Canonical text

Character spans are only meaningful against a fixed text. Each source type therefore needs one named, versioned serialization, recorded in `canonical_text_method`:

* **Plain text:** the file bytes decoded with a declared encoding and newline normalization.
* **Markup (XML, HTML):** the concatenated text content in document order, with a declared rule for whitespace between elements. The rule must be fixed before the first build, because changing it moves every offset.
* **PDF:** never tokenized directly. A PDF enters through an extraction artifact (text or HTML) that has its own lineage entry under Phase 0, and that artifact's canonical text is what the spans address.

Two artifacts of the same document, for example an XML pull and a PDF extraction, are two separate SSTI builds. Comparing them is a Phase 0 integrity check, not a merge.

## 6. Stand-off annotation layers

All linguistic and semantic metadata lives in annotation layers keyed to `token_id`.

```json
{
  "annotation_layer":         "modal_classification",
  "annotation_layer_version": "v1",
  "token_id":                 "<doc_id>_T000509",
  "annotation_value":         "<value>",
  "annotation_confidence":    null,
  "annotation_method":        "<method and version>",
  "annotation_date":          "<date>"
}
```

A false-positive tag, such as a date mis-tagged as the deontic *may*, is corrected by re-running only the affected layer. `annotation_layer` plus `annotation_layer_version` identify a pass; a layer can be re-run under a revised method without overwriting the earlier version, and every query names the version it reads.

**Join model.** The base index is the shared reference frame and each layer is an independent overlay, like thematic layers over a base map. Every cross-layer query joins through `token_id` back to the base index. No layer references another layer directly, so any layer can be dropped and rebuilt alone.

**Structural edges**, derivable from base fields at query time:

| Edge | Derivation |
|---|---|
| `NEXT_TOKEN` | Consecutive `token_index` within one `doc_id` |
| `IN_SECTION` | `token_id → section_path` |
| `CHILD_OF` | `section_path → structural_head` |
| `HAS_SPAN` | `token_id → (char_span_start, char_span_end)` |

**Semantic edges**, future layers that each need settled methodology first:

| Edge | Meaning | Dependency |
|---|---|---|
| `GOVERNS` | Modal or obligation opener → governed child units | Phase 1 grammar design |
| `ASSIGNS_TO` | Obligation → responsible actor | Phase 3 relation extraction |
| `CROSS_REFERENCES` | Unit → cited regulation, directive, bulletin or standard | Deterministic citation extraction; near-term candidate |

**Candidate layers** (`modal_classification`, `hedge_signal`, `actor_resolution`, `normative_stance`, `cross_reference`, `physical_page_coordinate`) are forward planning, not a build queue. Naming a candidate must not become a way to start annotating before its methodology is validated.

## 7. Acceptance test: dual-encoding obligation structure

Any SSTI build must pass this test.

**Nested pattern.** A parent unit holds an actor and modal followed by enumerated children (*"X shall: (1) …; (2) …; and (3) …"*). The modal sits at the parent's `section_path`; each child has `structural_head` equal to that path. A query on `structural_head = <parent>` must return every child, not just the linearly adjacent token. The index exposes enough structure for a later `GOVERNS` layer to decide scope; it does not assert that the modal governs the children.

**Inline pattern.** A modal and its whole governed clause sit in one unit, at one depth, with no children.

**Criterion.** Both patterns, taken from the same document, must be represented by the base token record with no special-casing in the schema. The parser may detect them differently internally; the records may not differ in shape, and downstream layers must not need two data models. If a build cannot do this, the schema is wrong and goes back for redesign.

**Fixtures.** The test needs one document from the active corpus that contains both patterns, with the units identified. No fixture has been chosen for the aviation corpus yet; record it here, with its source hash, once one is found.

## 8. Known limitations: flag, do not silently resolve

* **No modal disambiguation at build time.** Ambiguous forms are indexed literally.
* **Numbering conventions are family-specific.** Regulations, rules, notices and their tables or appendices may each number differently. A document that cannot be parsed confidently gets `failed`, not a forced fit.
* **Depth disagreement is a signal, not an error.** A wrapped continuation line or a markup wrapper element can disagree with numbering depth; keep both values and surface the conflict.
* **The SSTI does not resolve inheritance.** It gives both encoding patterns a stable address. Deciding what a parent governs is Phase 1 and Phase 3 work.
* **Content that is not text is not indexed.** Tables, formulas or figures published only as images produce no tokens until an extraction pass recovers them. Their absence must be recorded under Phase 0, or the index will look complete when it is not.

## 9. Scope of a first build

**In scope:** build the base token index (§4) and document index (§5) for the pilot set; run the §7 acceptance test; report token counts, the `structural_depth` distribution, documents marked `failed`, and structural parse conflicts.

**Out of scope:** any annotation layer from §6, and any modal classification, hedge detection, obligation extraction, actor resolution or normative-stance work. This is base-layer work only, in keeping with the governing sequence: corpus integrity and structural indexing before linguistic annotation before obligation extraction.

## 10. Changes from v1.1

| v1.1 | This draft | Why |
|---|---|---|
| Plain-text source files only | Any source type, through a named canonical text (§5.1) | The active corpus enters as point-in-time XML and PDF extraction, not plain text |
| `whitespace_columns`, `whitespace_depth` | `typographic_raw`, `typographic_depth`, with `typographic_signal` on the document | Markup carries nesting, not indentation; the cross-check principle is unchanged |
| `source_line` | `source_locator` | Markup sources need an element pointer, not a line number |
| No source or text hash on the document | `source_artifact_sha256`, `canonical_text_method`, `canonical_text_sha256` | Ties every build to Phase 0 lineage and makes byte-identical rebuilds checkable |
| Acceptance fixture fixed to one archived document | Fixture to be chosen from the active corpus | The archived corpus is out of scope for new work |
| Platform-specific build target | None | The specification is platform-neutral |
| Non-image content not addressed | Image-only content listed as a limitation | Several pilot ADs publish tables and formulas as images |

Field names, types and the acceptance test otherwise follow v1.1.

---

*Pre-decisional research methodology. It does not interpret or restate any regulation.*
