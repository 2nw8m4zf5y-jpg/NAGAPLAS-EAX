"""Verify the NCVES regression adapter captures real SUT calls without changing them."""
from __future__ import annotations

import importlib.util
import json
import sys
import unittest
from pathlib import Path

REPOSITORY_ROOT = Path(__file__).resolve().parents[2]
ADAPTER_PATH = REPOSITORY_ROOT / "ncves" / "roadmap-rev03" / "adapters" / "remaining.py"
CROSSWALK_PATH = REPOSITORY_ROOT / "ncves" / "roadmap-rev03" / "NCVES_REV03_AC_ENGINE_TEST_CROSSWALK_v0.7.json"

_spec = importlib.util.spec_from_file_location("ncves_remaining_capture_test_adapter", ADAPTER_PATH)
if _spec is None or _spec.loader is None:
    raise ImportError("cannot load NCVES remaining adapter for capture regression")
_adapter = importlib.util.module_from_spec(_spec)
sys.modules[_spec.name] = _adapter
_spec.loader.exec_module(_adapter)


class RemainingSutCallCaptureTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.crosswalk = json.loads(CROSSWALK_PATH.read_text(encoding="utf-8"))

    def test_ac001_replay_captures_actual_engine_function_arguments_and_results(self):
        mapping = next(item for item in self.crosswalk["mappings"] if item["test_id"] == "NCVES-RM-AC-001")
        selector = mapping["method_selectors"][0]
        result = _adapter.run_method(selector)
        self.assertTrue(result["assertions_passed"], result["output"])
        self.assertEqual(result["sut_call_capture_schema_version"], 1)
        self.assertEqual(result["sut_call_capture_status"], "CAPTURED")
        self.assertGreater(result["sut_call_count"], 0)
        self.assertTrue(
            any("validate_contract_index" in call["function"] for call in result["sut_call_observations"]),
            result["sut_call_observations"],
        )
        self.assertTrue(any(call["status"] == "RETURNED" for call in result["sut_call_observations"]))
        json.dumps(result["sut_call_observations"], ensure_ascii=False, sort_keys=True)

    def test_capture_restores_engine_functions_after_test_method_returns(self):
        import ncves.engine.ncgs_conformance as engine
        mapping = next(item for item in self.crosswalk["mappings"] if item["test_id"] == "NCVES-RM-AC-001")
        _adapter.run_method(mapping["method_selectors"][0])
        self.assertFalse(getattr(engine.validate_contract_index, "__ncves_capture_wrapper__", False))
        self.assertEqual(engine.validate_contract_index.__module__, "ncves.engine.ncgs_conformance")

    def test_capture_redacts_named_secret_arguments_but_preserves_digest(self):
        value = _adapter._capture_value(
            {"private_key": "test-private-material", "ordinary_value": "visible"},
        )
        self.assertTrue(value["private_key"]["$redacted"])
        self.assertEqual(len(value["private_key"]["sha256"]), 64)
        self.assertEqual(value["ordinary_value"], "visible")

    def test_capture_preserves_nonsecret_implementation_authorization_state(self):
        value = _adapter._capture_value(
            {"implementation_authorization_state": "NOT_AUTHORIZED"},
        )
        self.assertEqual(value["implementation_authorization_state"], "NOT_AUTHORIZED")
        self.assertNotIsInstance(value["implementation_authorization_state"], dict)

    def test_zero_argument_engine_calls_capture_referenced_global_inputs(self):
        from types import ModuleType
        dummy = ModuleType("ncves.engine.capture_dummy")
        dummy.GLOBAL_VALUE = "reference-input"
        exec("def read_global():\n    return GLOBAL_VALUE\n", dummy.__dict__)
        sys.modules[dummy.__name__] = dummy
        test_module = ModuleType("ncves.tests.capture_dummy")
        test_module.read_global = dummy.read_global
        captured, restorers = _adapter._install_sut_call_capture(test_module)
        try:
            self.assertEqual(test_module.read_global(), "reference-input")
        finally:
            for owner, attribute, original in reversed(restorers):
                setattr(owner, attribute, original)
            sys.modules.pop(dummy.__name__, None)
        self.assertEqual(len(captured), 1)
        self.assertEqual(captured[0]["function_global_inputs"]["GLOBAL_VALUE"], "reference-input")


if __name__ == "__main__":
    unittest.main()
