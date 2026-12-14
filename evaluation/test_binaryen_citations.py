"""Check the published citations against call sites audited at the pinned revision."""

import json
import re
import unittest
from pathlib import Path

BUNDLE = Path(__file__).parent / "results" / "connected-binaryen"
REVISION = "55dff6b2430aee4fee7e5cf748af07222b079742"


class BinaryenCitations(unittest.TestCase):
    def test_evidence_includes_the_calls_it_describes(self):
        # Line numbers identify calls in this immutable revision, not our chosen
        # citation bounds. Wider or narrower excerpts must still show the calls.
        sites = {
            "binaryen-source-1": ("tools/wasm-opt.cpp", (293, 328, 425)),  # parse, read, run
            "binaryen-source-2": ("tools/optimization-options.h", (400, 431, 439, 447)),
            "binaryen-source-3": ("passes/pass.cpp", (807, 917, 968, 986)),  # include non-debug execution
            "binaryen-source-4": ("tools/wasm-opt.cpp", (497, 504)),  # construct and write
        }
        records = map(json.loads, (BUNDLE / "evidence.jsonl").read_text().splitlines())
        links = {r["record_id"]: r["source_uri"] for r in records if r["material"]}
        for name, (file, lines) in sites.items():
            with self.subTest(record=name):
                url, fragment = links[name].split("#L")
                self.assertEqual(url, f"https://github.com/WebAssembly/binaryen/blob/{REVISION}/src/{file}")
                first, last = map(int, fragment.split("-L"))
                for line in lines:
                    self.assertIn(line, range(first, last + 1))

    def test_readable_report_links_to_the_pinned_calls(self):
        report = (BUNDLE / "report.md").read_text()
        targets = dict(re.findall(r"^\[([a-z]+)\]: (\S+)", report, re.M))
        for label, path, line in (
            ("parse", "tools/wasm-opt.cpp", 293),
            ("read", "tools/wasm-opt.cpp", 328),
            ("start", "tools/wasm-opt.cpp", 425),
            ("normal", "passes/pass.cpp", 968),
            ("write", "tools/wasm-opt.cpp", 504),
            ("binary", "wasm/wasm-io.cpp", 140),
            ("sections", "wasm/wasm-binary.cpp", 53),
        ):
            with self.subTest(label=label):
                self.assertIn(f"][{label}]", report)
                url, fragment = targets[label].split("#L")
                self.assertEqual(url, f"https://github.com/WebAssembly/binaryen/blob/{REVISION}/src/{path}")
                lines = [int(x) for x in fragment.split("-L")]
                self.assertIn(line, range(lines[0], lines[-1]+1))
