# Turning invoice PDFs into a review queue

A local prototype correctly routed all eight synthetic accounts-payable documents. It produced four ready-for-review invoice records totaling **$4,546.26**, with exact amounts and source pages. It held two copies of the same invoice, one invoice with a one-cent discrepancy and one incomplete scan. The checks came from a [manifest prepared before the run](expected.json).

## What Skill Finder changed

The batch included a scan with a searchable routing footer. Poppler returned the footer and none of the invoice fields. A workflow that runs OCR only when extraction returns nothing would have missed that invoice.

Skill Finder started with the installed tools and compared native extraction, OCR for every page and OCR when required fields are missing. It verified the tools against upstream manuals and release sources. When a tagged Poppler page was inaccessible, it inspected the matching release archive. Local probes confirmed that Poppler could render the mixed page and that Tesseract could read the invoice on it. Codex used those tools together, retaining the filename, page number and extraction method for each record. One duplicate rule checked vendor and invoice ID across both extraction routes. [Tool decision and evidence ledger](skill-finder-evidence/report.md) · [Probe commands and output](local-probes.txt)

## Same batch, three modes

All three modes used the same field parser, cents arithmetic and duplicate rules. The comparison changed only the extraction route.

| Extraction | Correct ready rows | Incorrect ready rows | Expected holds with correct reason | Pages sent to OCR |
| --- | ---: | ---: | ---: | ---: |
| Native text only | 2 of 4 | 1 | 2 of 4 | 0 of 9 |
| Native text with OCR on incomplete pages | 4 of 4 | 0 | 4 of 4 | 5 of 9 |
| OCR on every page | 4 of 4 | 0 | 4 of 4 | 9 of 9 |

Native text alone missed a scan and the mixed page, and let the digital copy of a duplicated invoice through because it could not read the scanned copy. OCR on every page matched the routed workflow on this batch. It remains the stronger choice when the visible page is authoritative and a complete underlying text layer may be wrong. The measured difference here is four OCR calls. [All three result files](observed/) · [Machine-readable comparison](measured.json)

## Reproduce the run

The [published 1.4.0 skill](https://github.com/Nebulazer123/skill-finder/tree/5be5763c8a5382ed68891f03418ce0165ab5d02c/skills/skill-finder) ran in a fresh Codex CLI session using GPT-6.2 Sol at extra-high reasoning. The [task prompt](task.txt) replaces the machine-specific skill path with a placeholder. The agent saw the input PDFs. The independent expected results stayed outside its working directory. The verifier checked exact integer cents, file and page provenance, extraction route, and each reason for holding a document. [Acceptance criteria](acceptance.md) · [Prototype](intake.py) · [Verifier](verify.py)

Run these from this example directory with Python 3.10+, Poppler (`pdfinfo`, `pdftotext`, `pdftoppm`) and Tesseract with English data on your path. This run used Poppler 26.12.0, Tesseract 5.5.6 and Python 3.15.3 on Apple silicon. The PDFs are included. The [fixture generator](make_fixtures.py) uses Pillow 11.3.0 and ReportLab 4.4.3.

```sh
shasum -a 256 -c frozen-inputs.sha256
python3 verify.py
python3 intake.py fixtures --mode routed
```

This run tested a defined English-language invoice layout, USD amounts and duplicates within one batch. The queue is for human review. Results on these eight fixtures give no production error rate for unfamiliar layouts and scans.
