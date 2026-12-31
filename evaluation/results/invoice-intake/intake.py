#!/usr/bin/env python3
"""Review a directory of structured USD invoices using local PDF and OCR tools."""

import argparse
from collections import defaultdict
from dataclasses import dataclass, field
import json
import os
from pathlib import Path
import re
import stat
import subprocess


FIELD_NAMES = {
    "vendor": "vendor",
    "invoice id": "invoice_id",
    "subtotal": "subtotal_cents",
    "tax": "tax_cents",
    "total": "total_cents",
}
REQUIRED = set(FIELD_NAMES.values())
USD_AMOUNT = re.compile(r"(-?)\$\s*([0-9]+|[0-9]{1,3}(?:,[0-9]{3})+)\.([0-9]{2})")
INVOICE_ID = re.compile(r"[a-zA-Z0-9]+(?:[-_./][a-zA-Z0-9]+)*")
MODES = ("routed", "native-only", "ocr-all")


@dataclass
class InvoicePage:
    number: int
    route: str
    fields: dict[str, str | int] = field(default_factory=dict)
    repeated: set[str] = field(default_factory=set)
    has_invoice_signal: bool = False

    @property
    def complete(self):
        return self.fields.keys() == REQUIRED and not self.repeated

    @property
    def identity(self):
        vendor = self.fields.get("vendor")
        invoice_id = self.fields.get("invoice_id")
        if vendor and invoice_id:
            return (vendor.casefold(), invoice_id.casefold())
        return None

    def provenance(self):
        return {"page": self.number, "route": self.route}


@dataclass
class Document:
    row: dict
    identities: set[tuple[str, str]] = field(default_factory=set)
    ocr_pages: int = 0


class ExtractionError(Exception):
    """A PDF or local command could not supply a trustworthy extraction."""


def run_tool(*args, input_bytes=None):
    env = {**os.environ, "LC_ALL": "C"}
    try:
        completed = subprocess.run(
            args, input=input_bytes, capture_output=True, env=env, timeout=30, check=True
        )
    except subprocess.CalledProcessError as error:
        raise ExtractionError(f"{args[0]} exited {error.returncode}") from error
    except (OSError, subprocess.TimeoutExpired) as error:
        raise ExtractionError(f"{args[0]}: {type(error).__name__}") from error
    return completed.stdout


def decode_text(data):
    try:
        return data.decode("utf-8")
    except UnicodeDecodeError as error:
        raise ExtractionError("invalid UTF-8 from extraction tool") from error


def pdf_page_count(path):
    info = decode_text(run_tool("pdfinfo", path))
    match = re.search(r"^Pages:[ \t]+([1-9][0-9]*)[ \t]*$", info, re.MULTILINE)
    if match is None:
        raise ExtractionError("pdfinfo did not report a positive page count")
    return int(match[1])


def extract_native(path, page_count):
    text = decode_text(run_tool("pdftotext", "-layout", "-enc", "UTF-8", path, "-"))
    pages = text.removesuffix("\f").split("\f")
    if len(pages) != page_count:
        raise ExtractionError("native page boundaries disagree with pdfinfo")
    return pages


def extract_ocr(path, number):
    page = str(number)
    png = run_tool("pdftoppm", "-f", page, "-l", page, "-r", "300", "-singlefile", "-png", path)
    if not png.startswith(b"\x89PNG\r\n\x1a\n"):
        raise ExtractionError("pdftoppm did not return PNG data")
    return decode_text(run_tool("tesseract", "stdin", "stdout", "-l", "eng", "--psm", "6", input_bytes=png))


def parse_value(key, raw):
    if key == "vendor":
        if raw.isprintable() and any(char.isalnum() for char in raw):
            return " ".join(raw.split())
        return None
    if key == "invoice_id":
        return raw if INVOICE_ID.fullmatch(raw) else None
    match = USD_AMOUNT.fullmatch(raw)
    if match is None:
        return None
    sign, whole, fraction = match.groups()
    try:
        cents = int(whole.replace(",", "")) * 100 + int(fraction)
    except ValueError:
        return None
    return -cents if sign else cents


def parse_page(text, number, route):
    page = InvoicePage(number, route)
    seen = set()
    for line in text.splitlines():
        if line.strip().casefold() == "invoice":
            page.has_invoice_signal = True
        label, _, raw = line.partition(":")
        key = FIELD_NAMES.get(" ".join(label.casefold().split()))
        if key is None:
            continue
        page.has_invoice_signal = True
        if key in seen:
            page.repeated.add(key)
            page.fields.pop(key, None)
            continue
        seen.add(key)
        value = parse_value(key, raw.strip())
        if value is not None:
            page.fields[key] = value
    return page


def disagree(native, ocr):
    for key in native.fields.keys() & ocr.fields.keys():
        first, second = native.fields[key], ocr.fields[key]
        if isinstance(first, str):
            first, second = first.casefold(), second.casefold()
        if first != second:
            return True
    return False


def inspect_document(path, mode):
    result = Document({"file": path.name})
    row = result.row
    try:
        if not stat.S_ISREG(path.lstat().st_mode):
            row["reason"] = "unsupported_input"
            return result
        page_count = pdf_page_count(path)
    except (ExtractionError, OSError) as error:
        row.update(reason="unreadable_pdf", detail=str(error) if isinstance(error, ExtractionError) else type(error).__name__)
        return result

    native_pages = None
    if mode != "ocr-all":
        try:
            native_pages = extract_native(path, page_count)
        except ExtractionError as error:
            row.update(reason="extraction_error", route="native", detail=str(error))
            return result

    candidates = []
    ambiguous_pages = set()
    errors = []
    for number in range(1, page_count + 1):
        native = parse_page(native_pages[number - 1], number, "native") if native_pages is not None else None
        if native and native.identity:
            result.identities.add(native.identity)
        page = native
        if native is None or (mode == "routed" and not native.complete):
            result.ocr_pages += 1
            try:
                ocr = parse_page(extract_ocr(path, number), number, "ocr")
            except ExtractionError as error:
                errors.append({"page": number, "route": "ocr", "detail": str(error)})
                continue
            if ocr.identity:
                result.identities.add(ocr.identity)
            if native and (native.repeated or disagree(native, ocr)):
                ambiguous_pages.add(number)
            if native is None or ocr.has_invoice_signal or not native.has_invoice_signal:
                page = ocr
        if page.repeated:
            ambiguous_pages.add(number)
        if page.has_invoice_signal:
            candidates.append(page)

    if errors:
        row.update(reason="extraction_error", errors=errors)
    elif ambiguous_pages or len(candidates) > 1:
        row.update(reason="ambiguous_invoice", pages=sorted(ambiguous_pages | {page.number for page in candidates}))
    elif not candidates:
        row["reason"] = "incomplete_fields"
    else:
        invoice = candidates[0]
        row.update(invoice.provenance(), **invoice.fields)
        if not invoice.complete:
            row.update(reason="incomplete_fields", missing_fields=sorted(REQUIRED - invoice.fields.keys()))
        elif invoice.fields["subtotal_cents"] + invoice.fields["tax_cents"] != invoice.fields["total_cents"]:
            row["reason"] = "amount_mismatch"
    return result


def review_batch(directory, mode):
    entries = sorted((p for p in directory.iterdir() if p.suffix.lower() == ".pdf"), key=lambda p: p.name)
    documents = [inspect_document(path, mode) for path in entries]
    by_identity = defaultdict(set)
    for document in documents:
        for identity in document.identities:
            by_identity[identity].add(document.row["file"])

    ready, held = [], []
    for document in documents:
        row = document.row
        peers = set()
        for identity in document.identities:
            peers.update(by_identity[identity] - {row["file"]})
        if peers:
            if "reason" in row:
                row["also_reason"] = row["reason"]
            row.update(reason="duplicate", duplicate_with=sorted(peers))
        (held if "reason" in row else ready).append(row)
    return {"ready": ready, "held": held, "ocr_pages": sum(doc.ocr_pages for doc in documents)}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("batch_directory", type=Path)
    parser.add_argument("--mode", choices=MODES, default="routed", help="extraction strategy (default: routed)")
    args = parser.parse_args()
    try:
        # An absolute path also prevents a leading hyphen from becoming a tool option.
        result = review_batch(args.batch_directory.absolute(), args.mode)
    except OSError as error:
        parser.error(f"cannot read the batch directory: {error.strerror}")
    print(json.dumps(result, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
