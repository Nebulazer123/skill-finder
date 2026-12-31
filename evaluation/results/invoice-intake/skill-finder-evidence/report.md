# Local invoice intake decision

Use **Poppler 26.12.0 and Tesseract 5.5.6**. Read each PDF's native text with Poppler. If a page lacks a complete invoice, render that page to PNG and run English OCR. Use one page and one extraction route for each ready invoice. Run the same field, arithmetic, and batch duplicate checks in every mode. **No installation needed.**

On the hybrid PDF, native extraction returned a searchable mailbox footer. Rendering that same page at 300 DPI and reading it with Tesseract recovered Cedar Office, CO-3071, and all three amounts. Four batch pages already had all five fields in native text. OCR-all recovered the same observable fields in the raw batch probes and processed all nine pages. Prefer OCR-all when the supplied text layer is known to be unreliable and the rendered page should be the source of record. [Raw local probes](../local-probes.txt)

**Decision recorded before implementation.** The input consists of eight synthetic PDFs in this run directory. The prototype serves an accounts-payable reviewer. The key acceptance conditions are traceable field values, correct cents and duplicate holds, recovery of the image-only invoice on the hybrid page, correct provenance on the document with a cover page, and continued processing when a document is held. The public research lane received only queries for tool documentation and metadata.

## Evaluation depth

Deep Evaluation compared competing local approaches on the same input pages before implementation. The published 1.4.0 skill's hybrid engine supplied the doctor, route planning, run bundle, evidence validation, candidate normalization and scoring. The host executed the probes and inspected the upstream sources. Dates are recorded in UTC in the JSON files. The local evaluation date was December 30, 2026.

## Source-Route Scorecard

| Route | Status | Contribution |
| --- | --- | --- |
| Installed capabilities and raw batch probes | Worked | Strongest evidence for local suitability. Binaries, English data, page boundaries, native extraction, OCR and the alternative renderer were observed directly. |
| Official manuals and tagged project files | Worked | Verified the command interfaces, including Tesseract stream I/O, segmentation and language. [Tesseract 5.5.6 manual](https://raw.githubusercontent.com/tesseract-ocr/tesseract/5.5.6/doc/tesseract.1.asc) |
| Poppler release archive | Worked after recovery | Verified exact-version Poppler flags, page counts, form feeds and the PNG stdout branch. [Release archive](https://poppler.freedesktop.org/poppler-26.12.0.tar.xz) |
| Homebrew formula metadata | Worked | Independently corroborated versions, licenses and English model packaging. [Poppler formula](https://formulae.brew.sh/formula/poppler) · [Tesseract formula](https://formulae.brew.sh/formula/tesseract) |
| GitLab tagged blob in web tool | Unavailable | The web tool reported that the requested blob was inaccessible. Used the release archive for the version-specific files. |
| Connected services | Outside scope | Local execution and public sources supplied the relevant evidence. |

Ledger counts after verification are 9 local execution records, 7 official documentation and release-page records, 2 release archive records, 2 package records, and 1 inaccessible repository blob record.

## Candidate Evidence Table

| Candidate | Availability and inspected surface | Observed task fit | Fit / coverage / confidence |
| --- | --- | --- | --- |
| Routed Poppler plus Tesseract | Installed. Poppler 26.12.0 `pdfinfo`, `pdftotext`, `pdftoppm`; Tesseract 5.5.6 with `eng`. Inspected exact-version manpages, raster source, Tesseract manual and manifests. Reuse by invoking the existing CLIs. | Native handles four complete pages. OCR supplies fields the text layer omitted, including the second Birch Courier identity. | 93.0 / 85 / 89.1 |
| OCR-all | Same binaries and English data. Reuse by invoking the same render and OCR commands on each page. | Strongest alternative. Nine successful OCR page pipelines in the raw probes and matching fields on the native-complete pages. | 88.5 / 85 / 87.1 |
| Native-only | Installed `pdfinfo` and `pdftotext`. Read the page and text documentation and examined raw output for every page. | Useful for verified digital-only intake. Digital Birch Courier looks complete when the scanned duplicate is invisible. The hybrid footer cannot supply invoice fields. | 67.5 / 85 / 77.6 |
| Cairo renderer plus Tesseract | Poppler 26.12.0 `pdftocairo` and the same Tesseract. Inspected its single-page PNG/stdout options and tested the hybrid page. | Recovered the same hybrid invoice as `pdftoppm`. Evidence covers one page, with no observed reason to swap the renderer. | 68.2 / 70 / 72.7 |

Scores are editorial Skill Finder rubric outputs. They express fit and evidence judgment. They are independent of the observed page counts and carry no statistical interpretation. Contributor and adoption metrics were outside the decision criteria for these already-installed tools. The checked manifests show upstream test surfaces. The executable verification used local fixture probes.

## Evidence Ledger

| Claim | Source and checked version | Role and status |
| --- | --- | --- |
| Poppler provides native text on stdout, form-feed page boundaries, page count, and page-specific PNG rendering. | Release archive `utils/pdfinfo.1`, `utils/pdftotext.1`, `utils/pdftoppm.1`, `utils/pdftoppm.cc` at 26.12.0. The `pdftoppm.cc` stdout branch handles PNG when the output prefix is omitted. [Upstream source inspection](../upstream-poppler.txt) | Primary verification, confirmed by installed behavior. |
| Tesseract accepts an image on stdin and produces recognized text on stdout. PSM 6 assumes a uniform text block. | [Tesseract 5.5.6 manual](https://raw.githubusercontent.com/tesseract-ocr/tesseract/5.5.6/doc/tesseract.1.asc) · [Tesseract quality guide](https://tesseract-ocr.github.io/tessdoc/ImproveQuality.html) | Primary verification. 300 DPI is upstream guidance and the observed setting. |
| Poppler and Tesseract version and readiness claims match distributor metadata. | [Poppler release](https://poppler.freedesktop.org/) · [Tesseract 5.5.6 release](https://github.com/tesseract-ocr/tesseract/releases/tag/5.5.6) · [Poppler formula](https://formulae.brew.sh/formula/poppler) · [Tesseract formula](https://formulae.brew.sh/formula/tesseract) | Upstream and distributor verification, corroborated with local checks. |
| The hybrid page needs field-based routing. The digital and scanned Birch Courier files share an identity. | `pdftotext -layout -enc UTF-8 FILE -` and `pdftoppm -f N -l N -r 300 -singlefile -png FILE \| tesseract stdin stdout -l eng --psm 6`. [Command and output log](../local-probes.txt) | Direct behavioral verification. |
| Cairo provides a credible equivalent render path on the hybrid. | `utils/pdftocairo.1` at 26.12.0 and a 300 DPI local probe. [Command and output log](../local-probes.txt) | Primary verification for the callable interface and one-page behavioral check. |

The machine-readable ledger in [evidence.jsonl](evidence.jsonl) includes per-source IDs, accessibility, source type, verification status, UTC check time and supporting notes. [route-attempts.jsonl](route-attempts.jsonl) links attempts to those records.

## Recovery Log

| Attempt | What happened | Recovery and result |
| --- | --- | --- |
| Evidence engine `plan` with private data classification and the stock local and remote source options | The planner selected `local-source` only and returned `meets_route_floor=false`. A subsequent mixed private plan using explicit public-source descriptors also filtered those descriptors out. | Applied the engine policy to the two distinct data boundaries. A private fixture plan used local processes only. A public tool-evidence plan covered the public documentation and release routes plus local verification. Both plans met the engine's Deep Evaluation route floor. |
| Open the tagged Poppler manual on GitLab | The web tool reported the URL inaccessible. | Downloaded Poppler's official matching release archive and read the relevant manpages and rasterizer source. The local command outputs independently confirmed the same behavior. [Poppler release archive](https://poppler.freedesktop.org/poppler-26.12.0.tar.xz) |
| Tesseract GitHub release asset panel | Release notes displayed and its asset panel gave a loading error. | Read the exact-tag raw CLI manual and license directly. Release assets were unnecessary with the working local binary. [Tagged manual](https://raw.githubusercontent.com/tesseract-ocr/tesseract/5.5.6/doc/tesseract.1.asc) |

## Counter-Review

- **OCR-all can win when a complete native text layer cannot be trusted.** A stale or inaccurate text layer could pass field-presence and arithmetic checks. On the supplied pages, the unconstrained OCR baseline reproduced the digital invoice fields and the hybrid result. Routed wins on OCR work here. The deciding check is the observed field and page comparison, with no timing or general accuracy claim.
- **A text-presence gate would fail on the hybrid.** Native extraction produced a mailbox line, yet every invoice field came from raster OCR. Gate on all five parsed fields. A complete native record with a one-cent mismatch goes to arithmetic review rather than being rerouted.
- **Duplicate correctness depends on identity visibility.** Native-only sees only the searchable Birch Courier document. Comparing the same normalized vendor and invoice ID across extraction routes is required. Alder Supply and North Lamp both use AL-1042, so invoice ID alone would produce a false hold. Collect any unambiguous identity even if arithmetic or required fields fail.
- **Exact CLI evidence is current for the inspected binaries.** Poppler source came from the matching release. The tagged Tesseract manual establishes the CLI behavior and the rolling quality guide motivates 300 DPI. This evidence does not establish correct OCR on skewed scans, tables or unseen templates. The counter-review was authored in this run and used independently executed tool outputs.

## Unresolved Research Lines

Recognition, routing and amount transcription on layouts outside the supplied structured English USD schema remain unmeasured. Consistent OCR errors in vendor, invoice ID or amounts can survive deterministic checks. There was no separate human review or general accuracy benchmark. This prototype returns records for human review.

## Setup and Install Readiness

Python 3.15.3, Poppler 26.12.0 and Tesseract 5.5.6 ran on arm64 macOS. The system tool paths and observed language data path are in [capabilities.json](capabilities.json). Runtime uses Python's standard library and subprocess calls to the installed CLIs. PNG buffers stay in memory. The package sources document installation commands for other hosts. [Homebrew Poppler](https://formulae.brew.sh/formula/poppler) · [Homebrew Tesseract](https://formulae.brew.sh/formula/tesseract) · [Python subprocess API](https://docs.python.org/3/library/subprocess.html)

## Implementation contract

Process top-level PDF files by basename and keep one disposition per document. The supported single-page schema has line labels `Vendor`, `Invoice ID`, `Subtotal`, `Tax`, and `Total`. USD amounts use a dollar sign and exactly two decimal digits with optional thousands grouping. Integer cents determine the subtotal-plus-tax check. Normalize the duplicate key by case and spacing and retain the display values. Keep page and extraction route provenance. Hold documents with missing fields, contradictory candidates, duplicate identities, arithmetic mismatches or file/extraction errors. A cover page with no invoice signals can precede a complete invoice. Routed mode still tries OCR on that cover page because native text cannot prove there is no invoice image.

## Confidence Rationale

High confidence in the bounded recommendation follows from aligned upstream releases and manuals, independent package metadata, and direct local experiments across all supplied pages. The closest alternative reads the same fields on the observed batch and uses OCR on four additional pages. Recognition and suitability outside the schema require separate evidence.

## Implementation verification

| Command | Output | Ready | Held | OCR pages |
| --- | --- | ---: | ---: | ---: |
| `./intake.py fixtures --mode routed` | [Routed JSON](../observed/routed.json) | 4 | 4 | 5 |
| `./intake.py fixtures --mode native-only` | [Native-only JSON](../observed/native-only.json) | 3 | 5 | 0 |
| `./intake.py fixtures --mode ocr-all` | [OCR-all JSON](../observed/ocr-all.json) | 4 | 4 | 9 |

All three commands exited 0. Routed and OCR-all agreed on invoice values and dispositions. Each held one arithmetic mismatch of one cent, both Birch Courier copies, and the incomplete scan. Both kept the Alder Supply and North Lamp invoices ready despite their shared ID. The North Lamp invoice is on page 2. Native-only held the scan and hybrid for missing fields and left the searchable Birch Courier invoice ready because only one identity was visible.

The routed subprocess trace recorded five rendered pages, including the cover page and incomplete scan. In the JSON, `ocr_pages` counts pages that entered the render-and-OCR route, including any failed attempts. The independent trace used a temporary wrapper that forwarded arguments to the real Poppler binary. A malformed PDF test verified continued processing with the intended hold code, and isolated checks exercised duplicate precedence across incomplete and mismatched amounts, field conflicts, and multiple invoice pages. [Verification commands and results](../verification.txt)

The versioned release archive and extracted manuals were staged locally for source inspection. The retained [upstream log](../upstream-poppler.txt) identifies the exact archive paths and matched lines. The temporary archive and extracted manuals were removed after the log was captured. For a fresh run, use `./intake.py BATCH_DIRECTORY --mode routed`. This CLI's output is a review artifact on stdout.
