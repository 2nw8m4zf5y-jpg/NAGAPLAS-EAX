"""Fail-closed test runner that validates the complete unittest result."""
from __future__ import annotations
import io
import sys
import unittest
from pathlib import Path

TEST_DIR=Path(__file__).resolve().parents[1]/"tests"


def has_nonempty_suite(test_count: int) -> bool:
    return isinstance(test_count,int) and not isinstance(test_count,bool) and test_count>0


def main(argv=None, *, loader_factory=None, runner_factory=None) -> int:
    loader_factory=loader_factory or unittest.TestLoader
    runner_factory=runner_factory or unittest.TextTestRunner
    output=io.StringIO()
    try:
        loader=loader_factory()
        suite=loader.discover(str(TEST_DIR),pattern="test*.py")
        expected=suite.countTestCases()
        if not has_nonempty_suite(expected):
            print("NCVES_TEST_GATE_FAIL: empty or malformed test suite",file=sys.stderr)
            return 2
        runner=runner_factory(stream=output,verbosity=2)
        result=runner.run(suite)
    except KeyboardInterrupt:
        print("NCVES_TEST_GATE_FAIL: test execution interrupted",file=sys.stderr)
        return 130
    except SystemExit as exc:
        print(f"NCVES_TEST_GATE_FAIL: runner attempted SystemExit({exc.code})",file=sys.stderr)
        return 2
    except BaseException as exc:
        print(f"NCVES_TEST_GATE_FAIL: test execution error: {type(exc).__name__}: {exc}",file=sys.stderr)
        return 2
    rendered=output.getvalue()
    if rendered: print(rendered,end="" if rendered.endswith("\n") else "\n")
    required=("testsRun","skipped","expectedFailures","unexpectedSuccesses","wasSuccessful","failures","errors")
    if not rendered.strip() or any(not hasattr(result,name) for name in required) or not callable(result.wasSuccessful):
        print("NCVES_TEST_GATE_FAIL: missing test output or malformed result data",file=sys.stderr)
        return 2
    executed,skipped=result.testsRun,len(result.skipped)
    expected_failures,unexpected_successes=len(result.expectedFailures),len(result.unexpectedSuccesses)
    failures,errors=len(result.failures),len(result.errors)
    if (not isinstance(executed,int) or not result.wasSuccessful() or executed!=expected or skipped
        or expected_failures or unexpected_successes or failures or errors):
        print(f"NCVES_TEST_GATE_FAIL discovered={expected} executed={executed} skipped={skipped} "
              f"expected_failures={expected_failures} unexpected_successes={unexpected_successes} "
              f"failures={failures} errors={errors}",file=sys.stderr)
        return 1
    print(f"NCVES_TEST_GATE_PASS discovered={expected} executed={executed} skipped=0")
    return 0


if __name__=="__main__":
    raise SystemExit(main())
