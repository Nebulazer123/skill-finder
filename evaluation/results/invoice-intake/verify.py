"""Check an invoice intake run against the hand-written expected manifest."""
import argparse
import json
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parent
MODES = ("routed", "native-only", "ocr-all")


def read_run(implementation, fixtures, mode):
    completed = subprocess.run(
        [sys.executable, str(implementation), str(fixtures), "--mode", mode],
        check=True, capture_output=True, text=True,
    )
    return json.loads(completed.stdout)


def by_file(rows):
    lookup = {row["file"]: row for row in rows}
    if len(lookup) != len(rows):
        raise AssertionError(f"Repeated output rows: {rows}")
    return lookup


def held_reasons(rows):
    return {file: row["reason"] for file, row in by_file(rows).items()}


def matching_fields(row, expectation, *, check_route):
    return all(
        type(row.get(field)) is type(value) and row[field] == value
        for field, value in expectation.items()
        if check_route or field != "route"
    )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--implementation", type=Path, default=ROOT / "intake.py")
    parser.add_argument("--fixtures", type=Path, default=ROOT / "fixtures")
    parser.add_argument("--save", type=Path)
    args = parser.parse_args()
    expected = json.loads((ROOT / "expected.json").read_text())
    ready_expected = by_file(expected["ready"])
    held_expected = held_reasons(expected["held"])
    input_files = {path.name for path in args.fixtures.glob("*.pdf")}
    assert input_files == set(ready_expected) | set(held_expected), input_files

    summary = {}
    for mode in MODES:
        result = read_run(args.implementation.resolve(), args.fixtures.resolve(), mode)
        ready = by_file(result["ready"])
        held = held_reasons(result["held"])
        assert not ready.keys() & held.keys(), (mode, ready.keys() & held.keys())
        assert ready.keys() | held.keys() == input_files, (mode, ready.keys(), held.keys())
        correct = [
            file for file, row in ready.items()
            if file in ready_expected and matching_fields(
                row, ready_expected[file], check_route=mode == "routed"
            )
        ]
        total = sum(row["total_cents"] for row in ready.values())
        summary[mode] = {
            "correct_ready": len(correct),
            "erroneous_ready": sorted(ready.keys() - set(correct)),
            "expected_holds_with_correct_reason": sum(
                held.get(file) == reason for file, reason in held_expected.items()
            ),
            "held": len(held),
            "ready_total_cents": total,
            "ocr_pages": result["ocr_pages"],
        }
        if mode == "routed":
            assert set(correct) == ready.keys() == ready_expected.keys(), result
            assert held == held_expected, held
            assert total == expected["ready_total_cents"], total
        if args.save:
            args.save.mkdir(parents=True, exist_ok=True)
            (args.save / f"{mode}.json").write_text(json.dumps(result, indent=2) + "\n")
    assert summary["native-only"]["ocr_pages"] == 0, summary
    assert 0 < summary["routed"]["ocr_pages"] < summary["ocr-all"]["ocr_pages"], summary
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
