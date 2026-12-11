# Pilot plan: 14 CFR Part 43 + five FAA Airworthiness Directives

**Status:** Scaffolded, 2026-12-11. The corpus layout, per-document manifests, a provenance schema and a fetch script are in place ([`corpus/`](../../corpus/README.md), [`schemas/`](../../schemas/README.md), [`pipeline/`](../../pipeline/README.md)). All seven source PDFs and the first eCFR pull of Part 43 (as of 2026-12-09) were fetched and hashed on 2026-12-11. Nothing has been extracted yet.

The pilot exists to measure how these documents fail under the PolicyForge method, not to produce usable compliance data.


### Root evidence (adopted for the pilot)

eCFR states it is "authoritative but unofficial" and "not an official legal edition of the CFR" (Part 43 page, up to date as of 10/22/2026). The official edition is the annual CFR on govinfo, which can lag recent amendments. Recommendation: govinfo annual CFR PDF as root evidence (fits PDF-native), with an eCFR point-in-time XML snapshot as a structural cross-check and currency signal, and every difference between them logged. For ADs, the Federal Register final-rule PDF on govinfo is root evidence; FR XML is a cross-check.

Decision (2026-12-11): the eCFR is the working source for FAR text, pulled through the versioner API and pinned to an explicit point-in-time date with a hash per pull (`pipeline/fetch/ecfr_pull.py`). The 1-1-26 annual edition on govinfo stays the legal anchor. The gap between them is real and immediate: Appendix A to Part 43, one of the pilot's focus areas, was amended on 2026-11-23 by Amdt. No. 43-65 (FR Doc 2026-23786, Miscellaneous Technical Amendments, 91 FR 75441), so the working source and the legal anchor already differ there.

This changes the pipeline for Part 43 only. eCFR XML is born-digital structure, so Part 43 enters as XML rather than through VLM extraction from PDF, and the annual PDF becomes the Phase 0 test of whether the PDF path recovers the same structure. ADs stay PDF-native.

### Part 43 focus

§§ 43.1–43.17 with emphasis on 43.3 and 43.7 (who may perform and approve return to service), 43.9 (four record-entry elements: description or reference to acceptable data, completion date, performer's name if different, approver's signature, certificate number and kind), 43.11 (inspection records), 43.13, 43.16, and Appendices A, B and D. § 43.12 (falsification) is **[Reserved]** in the 1-1-26 edition: final rule FAA-2024-0021 (90 FR 42517, Sept. 3, 2025, effective Nov. 3, 2025) moved falsification to 14 CFR part 3, subpart D (§§ 3.401–3.405). That is itself a useful test, because older copies of Part 43 still carry the text. Part 43 cross-references Part 39 and § 91.417; those become explicit "referenced, not in corpus" provenance states. Part 39 is short (a couple of dozen sections at most) and every AD's AMOC paragraph invokes § 39.19, so adding it is cheap and recommended.

### The five ADs (all final rules checked on govinfo or federalregister.gov)

| # | AD | Case | What it stresses |
| --- | --- | --- | --- |
| 1 | **AD 2011-10-15**, Airbus A318/A319/A320/A321, eff. 2011-05-31, Docket FAA-2011-0390 | Simple one-time | Within 600 flight hours, check Deutsch module date codes and replace before further flight; part-installation prohibition; MSN ranges with gaps; work in accordance with Airbus SB A320-92A1072 (incorporated by reference, Appendix 01 excluded) |
| 2 | **AD 2025-02-11**, Piper and FS 2001/2002/2003 tube-and-fabric airplanes, eff. 2025-03-20, Docket FAA-2023-1893 | One-time, table-driven | Rudder replacement with compliance time of 2, 3, 5 or 10 years chosen by a category table (beacon light on rudder post, engine horsepower); installation prohibition; ~31,000 U.S. airplanes |
| 3 | **AD 2011-10-09**, Cessna single and light-twin models (150 through 337), eff. 2011-06-17, Docket FAA-2010-1101 | Recurring, superseding | Seat rail inspection every 100 hours TIS or 12 months, whichever occurs first; initial time keyed to the last inspection under superseded AD 87-20-03 R2; prior AMOCs carry over; measurement thresholds partly in image-only figures; no service bulletin required |
| 4 | **AD 2020-26-16**, Piper PA-28/PA-32 series, eff. 2021-02-16, Docket FAA-2018-1046 | Formula-driven, interim | Factored-service-hours formula published as an image; applicability table as an image; owner/pilot (private certificate or higher) may do the records review under 43.9/91.417; reporting within 30 days; explicitly "no repetitive or terminating actions" |
| 5 | **AD 2026-04-11**, Lycoming reciprocating engines, eff. 2026-04-08, Docket FAA-2025-1365 | Superseding, with tables and terminating action | Supersedes AD 2024-21-02; applicability by part number and ship-date range (01/30/2009–09/09/2021) rather than airframe; repetitive check at every oil change; bushing replacement "terminates the repetitive inspection"; credit for actions under ADs 2017-16-11 and 2024-21-02 and specific Lycoming MSBs; owner/pilot may do the oil-screen inspection |

AD 2020-26-16 is also a live supersession test: NPRM FAA-2024-2142 (89 FR 77457, Sept. 23, 2024) proposes to replace it with a calculated-service-hours method, move some models out and retain none of its requirements. The comment period was extended to December 9, 2024 (89 FR 88173). No final rule from that NPRM was found as of 2026-12-11; confirm again at fetch time. NPRMs go in the corpus as non-binding context, never as obligations.

### What the pilot measures

* **Phase 0 (integrity):** whether VLM extraction recovers the image-only tables and formula in ADs 2020-26-16 and 2025-02-11; that Federal Register documents share pages, so a per-document PDF carries neighbouring rules: AD 2011-10-15 (FR Doc 2011-11331, 76 FR 27863–27865) and AD 2011-10-09 (FR Doc 2011-10988, 76 FR 27865–27872) share page 27865, and page 27872 also starts a Piaggio AD outside the pilot. Segmentation is itself a provenance step. (An earlier draft of this plan said one FR document held all three ADs; the federalregister.gov records show three separate documents.)
* **Phase 1 (language):** AD boilerplate (*Comply with this AD within the compliance times specified, unless already done*), *before further flight*, *whichever occurs first / later*, *in accordance with*, conditional corrective actions, prohibitions (*no person may install*), and Part 43's *no person may* / *shall* / *may* patterns.
* **Phase 2 (representation candidates):** applicability graph, trigger expressions, supersession and credit edges, AMOC carry-over, role attribution (owner/pilot, A&P, IA, repair station, FAA certification branch), and required record elements.
* **Phase 4 (validation):** a small hand-annotated gold set over all six documents.

## Risks in the pilot itself

* **Incorporated-by-reference gap.** ADs 1, 4 and 5 require work "in accordance with" Airbus, Piper or Lycoming service bulletins that the Federal Register incorporated by reference (SB A320-92A1072, SB 1345, MSB 630B). AD 3 (Cessna) requires no bulletin, and AD 2 cites Piper SB 1379B as guidance only. An earlier draft of this plan named ADs 3, 4 and 5. The corpus can capture that the obligation exists and which SB revision governs it, but not the procedure. That has to be a first-class provenance state ("obligation content outside corpus"), or the data layer will look complete when it is not.
* **Domain reviewer for the gold set.** Interpreting AD applicability and compliance times is an airworthiness judgment. Phase 4 therefore needs a certificated A&P mechanic with Inspection Authorization (IA) to review the gold annotations.
* **Logbook pairing stays synthetic.** Real logbooks carry N-numbers, owner names and certificate numbers. Use synthetic entries for any pairing experiments in this phase.
* **"Current" is a moving target.** ADs are corrected, superseded and AMOC'd after publication. Snapshot dates and the explicit "not monitored" disclaimer carry over from the prior research for that reason.

## Sources checked

* AD 2011-10-09: https://www.govinfo.gov/content/pkg/FR-2011-05-13/pdf/2011-10988.pdf
* AD 2011-10-15: https://www.govinfo.gov/content/pkg/FR-2011-05-13/html/2011-11331.htm
* AD 2026-04-11, 2025-02-11, 2020-26-16, 2011-10-15, 2011-10-09 and the NPRM: federalregister.gov API document records (page ranges, citations, PDF URLs), checked 2026-12-11
* § 43.12 removal: https://www.govinfo.gov/content/pkg/FR-2025-09-03/html/2025-16902.htm
* NPRM comment extension: https://www.govinfo.gov/content/pkg/FR-2024-11-07/html/2024-25883.htm
* 14 CFR part 43, 1-1-26 edition: https://www.govinfo.gov/link/cfr/14/43?link-type=pdf&year=mostrecent
* AD 2020-26-16: https://www.federalregister.gov/documents/2021/01/15/2021-00044/airworthiness-directives-piper-aircraft-inc-airplanes
* NPRM FAA-2024-2142: https://www.govinfo.gov/content/pkg/FR-2024-09-23/html/2024-21652.htm
* AD 2025-02-11: https://www.govinfo.gov/content/pkg/FR-2025-02-13/html/2025-02528.htm
* AD 2026-04-11: https://www.govinfo.gov/content/pkg/FR-2026-03-04/pdf/2026-04281.pdf
* 14 CFR 43.9 (eCFR): https://www.ecfr.gov/current/title-14/chapter-I/subchapter-C/part-43/section-43.9
