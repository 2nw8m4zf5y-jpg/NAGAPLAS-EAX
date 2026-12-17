"""Fail-closed test runner: rejects empty or skipped suites."""
from __future__ import annotations
import sys
import unittest
from pathlib import Path

TEST_DIR = Path(__file__).resolve().parents[1] / "tests"


def has_nonempty_suite(test_count: int) -> bool:
    return test_count > 0


def main() -> int:
    loader = unittest.TestLoader()
    suite = loader.discover(str(TEST_DIR), pattern="test*.py")
    expected = suite.countTestCases()
    if not has_nonempty_suite(expected):
        print("NCVES_TEST_GATE_FAIL: empty test suite", file=sys.stderr)
        return 2
    result = unittest.TextTestRunner(verbosity=2).run(suite)
    skipped = len(getattr(result, "skipped", []))
    expected_failures = len(getattr(result, "expectedFailures", []))
    unexpected_successes = len(getattr(result, "unexpectedSuccesses", []))
    if (not result.wasSuccessful() or result.testsRun != expected or skipped or
            expected_failures or unexpected_successes):
        print(
            "NCVES_TEST_GATE_FAIL "
            f"discovered={expected} executed={result.testsRun} skipped={skipped} "
            f"expected_failures={expected_failures} unexpected_successes={unexpected_successes}",
            file=sys.stderr,
        )
        return 1
    print(f"NCVES_TEST_GATE_PASS discovered={expected} executed={result.testsRun} skipped=0")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
