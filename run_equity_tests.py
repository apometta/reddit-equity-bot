"""Run integration tests for the equity request parser.

Test cases are defined in equity_test_cases.py. Valid requests are evaluated
through parser.make_reply(), and the resulting Markdown tables are checked
against expected formatting and optional result constraints.

Run from the repository root:
    python run_equity_tests.py
"""

from bisect import bisect_right
from math import isclose
from time import perf_counter
import re
import traceback

import parser
from equity_test_cases import ERROR_CASES, IGNORED_CASES, VALID_CASES
from errors import RangeInputError, shorten


EQUITY_COLUMN = re.compile(r"\*{0,2}(\d+\.\d{2})%\*{0,2}\Z")
# Tolerances are in percentage points, accounting for displayed rounding.
MAX_TOTAL_DEVIATION = 0.10
MAX_EXACT_DEVIATION = 0.05


def read_reply_table(reply: str, player_count: int) -> tuple[list[str], list[float]]:
    """Parse range labels and equity percentages from the reply table."""
    lines = reply.splitlines()
    if lines[:2] != ["| Range | Equity |", "|:--|--:|"]:
        raise AssertionError("Reply is missing the expected Reddit Markdown header")
    if len(lines) != player_count + 2:
        raise AssertionError(f"Expected {player_count} result rows, got {len(lines) - 2}")

    labels = []
    values = []
    for line in lines[2:]:
        columns = [col.strip() for col in line.strip().strip("|").split("|")]
        if len(columns) != 2:
            raise AssertionError(f"Malformed result row: {line!r}")

        label = columns[0]
        if label.startswith("**") and label.endswith("**"):
            label = label[2:-2]
        labels.append(label)

        match = EQUITY_COLUMN.fullmatch(columns[1])
        if not match:
            raise AssertionError(f"Invalid equity column: {columns[1]!r}")
        values.append(float(match.group(1)))

    return labels, values


def check_label(label: str, original: str) -> None:
    """Check range labels, including percentage expansions and truncation."""
    if parser.PERCENT.fullmatch(original):
        index = bisect_right(parser.CUTOFFS, float(original[:-1]) * 1326 / 100) - 1
        if index < 0:
            raise AssertionError(f"No combination cutoff for {original!r}")
        expanded = parser.range_percentages[index][2]
        expected = f"{original} ({shorten(expanded)})"
    else:
        expected = shorten(original)

    if label != expected:
        raise AssertionError(f"Incorrect label: expected {expected!r}, got {label!r}")


def check_valid(case) -> str:
    """Validate a request's parsed ranges and calculated reply table."""
    request = parser.parse_request(case.text)
    if request is None:
        raise AssertionError("Expected a request, but parse_request returned None")

    if case.normalized_ranges is not None and request.ranges != case.normalized_ranges:
        raise AssertionError(
            f"Parsed ranges changed: expected {case.normalized_ranges}, got {request.ranges}"
        )

    reply = parser.make_reply(case.text)
    if not isinstance(reply, str):
        raise AssertionError("Expected a reply string from real OMPEval analysis")

    labels, equities = read_reply_table(reply, len(request.ranges))

    for label, original in zip(labels, request.ranges):
        check_label(label, original)

    if any(not 0 <= value <= 100 for value in equities):
        raise AssertionError(f"Equity outside 0–100%: {equities}")

    total = sum(equities)
    if not isclose(total, 100, abs_tol=MAX_TOTAL_DEVIATION):
        raise AssertionError(f"Equities should total approximately 100%, got {total:.3f}%")

    if case.exact_equities is not None:
        if len(case.exact_equities) != len(equities):
            raise AssertionError("Incorrect number of expected equity values in test case")
        for actual, expected in zip(equities, case.exact_equities):
            if abs(actual - expected) > MAX_EXACT_DEVIATION:
                raise AssertionError(
                    f"Known showdown differs: expected {case.exact_equities}, got {equities}"
                )

    if case.clear_winner is not None:
        if equities[case.clear_winner] != max(equities):
            raise AssertionError(
                f"Expected player {case.clear_winner + 1} to be strongest, got {equities}"
            )

    pairs = "; ".join(f"{value:.2f}%" for value in equities)
    return pairs


def check_error(case) -> str:
    """Verify that a request raises its expected input error."""
    try:
        parser.make_reply(case.text)
    except RangeInputError as exc:
        if exc.code.name != case.expected_code:
            raise AssertionError(
                f"Expected {case.expected_code}, received {exc.code.name}: {exc}"
            ) from exc
        return exc.code.name
    raise AssertionError(f"Expected {case.expected_code}, but the request was accepted")


def check_ignored(name: str, text: str) -> str:
    """Verify that text without a request produces no reply."""
    result = parser.make_reply(text)
    if result is not None:
        raise AssertionError(f"Expected no reply for {name}, got {result!r}")
    return "no reply"


def main() -> int:
    try:
        import ompeval  # noqa: F401
    except ImportError:
        print("ERROR: ompeval is not installed in this Python environment.")
        print("Run this script with your project's .venv Python interpreter.")
        return 2

    total = len(VALID_CASES) + len(ERROR_CASES) + len(IGNORED_CASES)
    failures = []
    started = perf_counter()
    number = 0
    print(f"Running {total} offline cases ({len(VALID_CASES)} real equity requests).")
    print("Imports parser.py and poker.py only; never starts the Reddit bot.\n")

    for category, cases in (
        ("EQUITY", VALID_CASES),
        ("ERROR", ERROR_CASES),
        ("IGNORE", IGNORED_CASES),
    ):
        for case in cases:
            number += 1
            name = case[0] if category == "IGNORE" else case.name
            print(f"[{number:03d}/{total:03d}] {category}: {name} ... ", end="", flush=True)
            start = perf_counter()
            try:
                if category == "EQUITY":
                    result = check_valid(case)
                elif category == "ERROR":
                    result = check_error(case)
                else:
                    result = check_ignored(*case)
            except Exception:
                failures.append(f"{category}: {name}")
                print(f"FAIL ({perf_counter() - start:.2f}s)")
                print(f"  Input: {case[1] if category == 'IGNORE' else case.text!r}")
                traceback.print_exc()
            else:
                print(f"PASS — {result} ({perf_counter() - start:.2f}s)")

    duration = perf_counter() - started
    print(f"\nRESULT: {total - len(failures)}/{total} passed in {duration:.1f}s")
    if failures:
        print("Failed cases:")
        for name in failures:
            print(f"  - {name}")
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
