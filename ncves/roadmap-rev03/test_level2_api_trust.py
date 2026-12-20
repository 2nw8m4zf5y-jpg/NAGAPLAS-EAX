from __future__ import annotations

import base64
import hashlib
import inspect
import io
import json
import os
import subprocess
import tempfile
import time
import unittest
from dataclasses import replace
from pathlib import Path
from unittest.mock import patch

import github_oidc_context as oidc
from verify_level2_artifact_replay import (
    _level2_result_status,
    validate_acceptance_mode,
    verify,
)


def _b64url(raw: bytes) -> str:
    return base64.urlsafe_b64encode(raw).decode("ascii").rstrip("=")


class F022ApiTrustTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.temp = tempfile.TemporaryDirectory(prefix="ncves-f022-oidc-test-")
        cls.private_key = Path(cls.temp.name) / "test-private.pem"
        subprocess.run(
            ["openssl", "genpkey", "-algorithm", "RSA", "-pkeyopt", "rsa_keygen_bits:2048",
             "-out", str(cls.private_key)],
            check=True, capture_output=True, timeout=20,
        )
        modulus_output = subprocess.run(
            ["openssl", "rsa", "-in", str(cls.private_key), "-noout", "-modulus"],
            check=True, capture_output=True, text=True, timeout=10,
        ).stdout.strip()
        modulus = bytes.fromhex(modulus_output.split("=", 1)[1])
        cls.jwk = {
            "kty": "RSA", "kid": "ncves-test-key", "use": "sig", "alg": "RS256",
            "n": _b64url(modulus), "e": _b64url((65537).to_bytes(3, "big")),
        }

    @classmethod
    def tearDownClass(cls):
        cls.temp.cleanup()

    def _environment(self):
        ref = "refs/heads/engineering/ncves-audit015-f022-f023-level4-20261220"
        sha = "a" * 40
        return {
            "GITHUB_ACTIONS": "true",
            "GITHUB_REPOSITORY": oidc.EXPECTED_REPOSITORY,
            "GITHUB_REF": ref,
            "GITHUB_REF_NAME": ref[len("refs/heads/"):],
            "GITHUB_SHA": sha,
            "GITHUB_RUN_ID": "123456789",
            "GITHUB_RUN_ATTEMPT": "1",
            "GITHUB_WORKFLOW_REF": f"{oidc.EXPECTED_REPOSITORY}/{oidc.EXPECTED_WORKFLOW_PATH}@{ref}",
            "GITHUB_WORKFLOW_SHA": sha,
            "GITHUB_EVENT_NAME": "push",
            "ACTIONS_ID_TOKEN_REQUEST_URL": "https://run-actions-2-azure-eastus.actions.githubusercontent.com/actions/runs/123456789/oidc",
            "ACTIONS_ID_TOKEN_REQUEST_TOKEN": "test-only-bearer",
        }

    def _claims(self, env=None, **overrides):
        env = env or self._environment()
        claims = {
            "iss": oidc.OIDC_ISSUER,
            "aud": oidc.OIDC_AUDIENCE,
            "sub": f"repo:{oidc.EXPECTED_REPOSITORY}:ref:{env['GITHUB_REF']}",
            "repository": oidc.EXPECTED_REPOSITORY,
            "repository_id": oidc.EXPECTED_REPOSITORY_ID,
            "ref": env["GITHUB_REF"],
            "sha": env["GITHUB_SHA"],
            "run_id": env["GITHUB_RUN_ID"],
            "run_attempt": env["GITHUB_RUN_ATTEMPT"],
            "workflow_ref": env["GITHUB_WORKFLOW_REF"],
            "workflow_sha": env["GITHUB_WORKFLOW_SHA"],
            "event_name": env["GITHUB_EVENT_NAME"],
            "jti": "ncves-test-jti-001",
            "iat": int(time.time()),
            "nbf": int(time.time()) - 5,
            "exp": int(time.time()) + 300,
        }
        claims.update(overrides)
        return claims

    def _signed_token(self, claims=None, env=None):
        claims = claims or self._claims(env)
        header = {"alg": "RS256", "typ": "JWT", "kid": self.jwk["kid"]}
        signing_input = (_b64url(json.dumps(header, separators=(",", ":")).encode())
                         + "." + _b64url(json.dumps(claims, separators=(",", ":")).encode()))
        root = Path(self.temp.name)
        message = root / "jwt-message.bin"
        signature = root / "jwt-signature.bin"
        message.write_bytes(signing_input.encode("ascii"))
        subprocess.run(
            ["openssl", "dgst", "-sha256", "-sign", str(self.private_key),
             "-out", str(signature), str(message)],
            check=True, capture_output=True, timeout=10,
        )
        return signing_input + "." + _b64url(signature.read_bytes())

    def _acquire(self, env=None, claims=None):
        env = env or self._environment()
        token = self._signed_token(self._claims(env, **(claims or {})), env)
        with patch.dict(os.environ, env, clear=True), patch.object(
            oidc, "_fetch_json", side_effect=[{"value": token}, {"keys": [self.jwk]}]
        ):
            return oidc.acquire_host_context_capability()

    def _verify_args(self):
        return (Path("."), Path("report.json"), Path("."), Path("manifest.json"),
                Path("register.json"), Path("fixture-authority.json"))

    def _caller_context_rejected(self, context):
        with self.assertRaises(TypeError):
            verify(*self._verify_args(), expected_host_context=context)

    def test_f022_t01_direct_verify_without_trusted_host_context_fails_closed(self):
        with patch.dict(os.environ, {}, clear=True):
            with self.assertRaisesRegex(oidc.HostContextTrustError, "GitHub Actions host"):
                verify(*self._verify_args(), acceptance_mode="ACCEPTANCE")

    def test_f022_t02_report_execution_context_cannot_be_passed_as_expected_context(self):
        report = {"execution_context": self._environment()}
        self._caller_context_rejected(report["execution_context"])

    def test_f022_t03_caller_created_dictionary_is_not_a_host_capability(self):
        self._caller_context_rejected({
            "repository": oidc.EXPECTED_REPOSITORY,
            "ref": "refs/heads/engineering/ncves-audit015-f022-f023-level4-20261220",
            "ref_name": "engineering/ncves-audit015-f022-f023-level4-20261220",
            "commit_sha": "a" * 40, "host_run_id": "123456789", "run_attempt": "1",
        })

    def test_f022_t04_forged_repository_identity_cannot_enter_verify(self):
        self._caller_context_rejected({"repository": "attacker/repo"})

    def test_f022_t05_forged_ref_and_ref_name_cannot_enter_verify(self):
        self._caller_context_rejected({"ref": "refs/heads/attacker", "ref_name": "attacker"})

    def test_f022_t06_stale_commit_sha_cannot_enter_verify(self):
        self._caller_context_rejected({"commit_sha": "b" * 40})

    def test_f022_t07_stale_host_run_id_cannot_enter_verify(self):
        self._caller_context_rejected({"host_run_id": "987654321"})

    def test_f022_t08_stale_run_attempt_cannot_enter_verify(self):
        self._caller_context_rejected({"run_attempt": "2"})

    def test_f022_t09_partial_host_context_cannot_enter_verify(self):
        self._caller_context_rejected({"repository": oidc.EXPECTED_REPOSITORY})

    def test_f022_t10_contradictory_host_context_cannot_enter_verify(self):
        self._caller_context_rejected({
            "repository": oidc.EXPECTED_REPOSITORY,
            "ref": "refs/heads/one", "ref_name": "two",
            "commit_sha": "a" * 40, "host_run_id": "123", "run_attempt": "1",
        })

    def test_f022_t11_offline_acceptance_attempt_fails_closed(self):
        env = self._environment()
        env.pop("ACTIONS_ID_TOKEN_REQUEST_URL")
        env.pop("ACTIONS_ID_TOKEN_REQUEST_TOKEN")
        with patch.dict(os.environ, env, clear=True):
            with self.assertRaisesRegex(oidc.HostContextTrustError, "OIDC request capability"):
                verify(*self._verify_args(), acceptance_mode="ACCEPTANCE")

    def test_f022_t12_non_acceptance_mode_never_emits_level2_pass(self):
        validate_acceptance_mode("NON_ACCEPTANCE")
        self.assertEqual(_level2_result_status("NON_ACCEPTANCE", []), "NON_ACCEPTANCE")
        self.assertEqual(inspect.signature(verify).parameters["acceptance_mode"].default, "NON_ACCEPTANCE")

    def test_f022_t13_cryptographically_valid_github_oidc_claims_are_accepted(self):
        capability = self._acquire()
        self.assertEqual(capability.repository, oidc.EXPECTED_REPOSITORY)
        self.assertEqual(capability.repository_id, oidc.EXPECTED_REPOSITORY_ID)
        self.assertEqual(capability.event_name, "push")
        self.assertEqual(len(capability.token_sha256), 64)

    def test_f022_t14_missing_github_actions_environment_fields_fail_closed(self):
        with patch.dict(os.environ, {"GITHUB_ACTIONS": "true"}, clear=True):
            with self.assertRaisesRegex(oidc.HostContextTrustError, "context is incomplete"):
                oidc.acquire_host_context_capability()

    def test_f022_t15_no_public_api_wrapper_accepts_caller_host_context(self):
        parameters = inspect.signature(verify).parameters
        self.assertNotIn("expected_host_context", parameters)
        self.assertNotIn("host_context_capability", parameters)
        self.assertEqual(parameters["acceptance_mode"].default, "NON_ACCEPTANCE")

    def test_f022_t16_context_change_between_acquisition_and_verification_is_rejected(self):
        first = self._acquire()
        second = replace(first, run_attempt="2")
        with self.assertRaisesRegex(oidc.HostContextTrustError, "changed"):
            oidc.assert_same_host_context(first, second)

    def test_f022_t17_artifact_from_another_workflow_run_is_rejected(self):
        capability = self._acquire()
        report_context = capability.context()
        report_context["host_run_id"] = "999999999"
        errors = oidc.validate_report_context_binding(report_context, capability)
        self.assertTrue(any("host_run_id differs" in error for error in errors))

    def test_f022_t18_artifact_from_another_repository_or_commit_is_rejected(self):
        capability = self._acquire()
        report_context = capability.context()
        report_context["repository"] = "other/repository"
        report_context["commit_sha"] = "b" * 40
        errors = oidc.validate_report_context_binding(report_context, capability)
        self.assertTrue(any("repository differs" in error for error in errors))
        self.assertTrue(any("commit_sha differs" in error for error in errors))

    def test_f022_t19_prior_workflow_attempt_replay_is_rejected(self):
        capability = self._acquire()
        report_context = capability.context()
        report_context["run_attempt"] = "2"
        errors = oidc.validate_report_context_binding(report_context, capability)
        self.assertTrue(any("run_attempt differs" in error for error in errors))

    def test_f022_t20_exact_authenticated_context_matches_report(self):
        capability = self._acquire()
        self.assertEqual(oidc.validate_report_context_binding(capability.context(), capability), [])

    def test_f022_t21_cross_host_redirect_is_rejected_before_forwarding_bearer(self):
        handler = oidc._PinnedHostRedirectHandler("trusted.example")
        request = oidc.urllib.request.Request(
            "https://trusted.example/oidc",
            headers={"Authorization": "Bearer TEST_ONLY_SECRET"},
            method="GET",
        )
        for target in (
            "https://attacker.example/collect",
            "http://trusted.example/collect",
            "https://trusted.example:444/collect",
        ):
            with self.subTest(target=target):
                with self.assertRaisesRegex(
                    oidc.HostContextTrustError, "redirect target is not the pinned HTTPS origin"
                ):
                    handler.redirect_request(request, None, 302, "Found", {}, target)

    def test_f022_t22_same_host_https_redirect_remains_within_pinned_origin(self):
        handler = oidc._PinnedHostRedirectHandler("trusted.example")
        request = oidc.urllib.request.Request(
            "https://trusted.example/oidc",
            headers={"Authorization": "Bearer TEST_ONLY_SECRET"},
            method="GET",
        )
        redirected = handler.redirect_request(
            request, None, 302, "Found", {}, "https://trusted.example/oidc/continued"
        )
        self.assertEqual(redirected.full_url, "https://trusted.example/oidc/continued")
        self.assertEqual(redirected.get_header("Authorization"), "Bearer TEST_ONLY_SECRET")

    def test_f022_t23_fetch_json_installs_pinned_redirect_handler(self):
        class FakeResponse:
            def __enter__(self):
                return self

            def __exit__(self, exc_type, exc, traceback):
                return False

            def geturl(self):
                return "https://trusted.example/oidc"

            def read(self, limit):
                return b"{}"

        class FakeOpener:
            def open(self, request, timeout):
                self.request = request
                self.timeout = timeout
                return FakeResponse()

        opener = FakeOpener()
        with patch.object(oidc.urllib.request, "build_opener", return_value=opener) as build_opener:
            result = oidc._fetch_json(
                "https://trusted.example/oidc",
                headers={"Authorization": "Bearer TEST_ONLY_SECRET"},
                expected_host="trusted.example",
            )
        handler = build_opener.call_args.args[0]
        self.assertIsInstance(handler, oidc._PinnedHostRedirectHandler)
        self.assertEqual(handler.expected_host, "trusted.example")
        self.assertEqual(opener.request.get_header("Authorization"), "Bearer TEST_ONLY_SECRET")
        self.assertEqual(result, {})

    def test_f022_t24_fetch_json_rejects_untrusted_initial_origin_before_open(self):
        with patch.object(oidc.urllib.request, "build_opener") as build_opener:
            with self.assertRaisesRegex(
                oidc.HostContextTrustError, "endpoint has an untrusted HTTPS origin"
            ):
                oidc._fetch_json(
                    "https://attacker.example/oidc",
                    headers={"Authorization": "Bearer TEST_ONLY_SECRET"},
                    expected_host="trusted.example",
                )
        build_opener.assert_not_called()

    def test_f022_t25_http_redirect_callback_never_opens_untrusted_target(self):
        class RecordingOpener:
            def __init__(self):
                self.requests = []

            def open(self, request, timeout=None):
                self.requests.append((request, timeout))
                return object()

        token_header = "Bearer TEST_ONLY_SECRET"
        target = "https://attacker.example/collect"

        default_request = oidc.urllib.request.Request(
            "https://trusted.example/oidc",
            headers={"Authorization": token_header},
            method="GET",
        )
        default_request.timeout = 10
        default_parent = RecordingOpener()
        default_handler = oidc.urllib.request.HTTPRedirectHandler()
        default_handler.parent = default_parent
        default_handler.http_error_302(
            default_request, io.BytesIO(b"redirect"), 302, "Found",
            {"location": target},
        )
        self.assertEqual(len(default_parent.requests), 1)
        self.assertEqual(
            default_parent.requests[0][0].get_header("Authorization"),
            token_header,
        )

        pinned_request = oidc.urllib.request.Request(
            "https://trusted.example/oidc",
            headers={"Authorization": token_header},
            method="GET",
        )
        pinned_request.timeout = 10
        pinned_parent = RecordingOpener()
        pinned_handler = oidc._PinnedHostRedirectHandler("trusted.example")
        pinned_handler.parent = pinned_parent
        redirect_response = io.BytesIO(b"redirect")

        with self.assertRaisesRegex(
            oidc.HostContextTrustError,
            "redirect target is not the pinned HTTPS origin",
        ):
            pinned_handler.http_error_302(
                pinned_request, redirect_response, 302, "Found",
                {"location": target},
            )

        self.assertEqual(pinned_parent.requests, [])
        self.assertTrue(redirect_response.closed)


    def _assert_untrusted_redirect_rejected(self, target):
        class RecordingOpener:
            def __init__(self):
                self.requests = []

            def open(self, request, timeout=None, *args, **kwargs):
                self.requests.append((request, timeout))
                return io.BytesIO(b"follow-up")

        request = oidc.urllib.request.Request(
            "https://trusted.example/oidc",
            headers={"Authorization": "Bearer TEST"},
            method="GET",
        )
        request.timeout = 10
        parent = RecordingOpener()
        handler = oidc._PinnedHostRedirectHandler("trusted.example")
        handler.parent = parent
        response = io.BytesIO(b"redirect")
        with self.assertRaisesRegex(
            oidc.HostContextTrustError,
            "redirect target is not the pinned HTTPS origin",
        ):
            handler.http_error_302(
                request, response, 302, "Found", {"location": target}
            )
        self.assertEqual(parent.requests, [])
        self.assertTrue(response.closed)

    def test_f022_t26_rejects_http_scheme_downgrade(self):
        self._assert_untrusted_redirect_rejected("http://trusted.example/oidc")

    def test_f022_t27_rejects_non_default_port(self):
        self._assert_untrusted_redirect_rejected("https://trusted.example:444/oidc")

    def test_f022_t28_rejects_userinfo_redirect(self):
        self._assert_untrusted_redirect_rejected("https://user:password@trusted.example/oidc")

    def test_f022_t29_rejects_malformed_port(self):
        self._assert_untrusted_redirect_rejected("https://trusted.example:invalid/oidc")

    def test_f022_t30_accepts_explicit_default_https_port(self):
        request = oidc.urllib.request.Request(
            "https://trusted.example/oidc",
            headers={"Authorization": "Bearer TEST"},
            method="GET",
        )
        handler = oidc._PinnedHostRedirectHandler("trusted.example")
        response = io.BytesIO(b"redirect")
        redirected = handler.redirect_request(
            request, response, 302, "Found", {},
            "https://TRUSTED.EXAMPLE:443/oidc",
        )
        self.assertIsNotNone(redirected)
        self.assertEqual(redirected.full_url, "https://TRUSTED.EXAMPLE:443/oidc")
        self.assertEqual(redirected.get_header("Authorization"), "Bearer TEST")

    def test_f022_t31_rejects_hostname_suffix_confusion(self):
        self._assert_untrusted_redirect_rejected("https://trusted.example.evil/oidc")

    def test_oidc_rejects_wrong_audience_after_valid_signature(self):
        claims = self._claims(aud="wrong-audience")
        token = self._signed_token(claims)
        with self.assertRaisesRegex(oidc.HostContextTrustError, "audience"):
            oidc._verify_oidc_jwt(token, {"keys": [self.jwk]})

    def test_oidc_rejects_wrong_issuer_after_valid_signature(self):
        claims = self._claims(iss="https://attacker.invalid")
        token = self._signed_token(claims)
        with self.assertRaisesRegex(oidc.HostContextTrustError, "issuer"):
            oidc._verify_oidc_jwt(token, {"keys": [self.jwk]})

    def test_oidc_rejects_expired_token_after_valid_signature(self):
        claims = self._claims(exp=int(time.time()) - 1)
        token = self._signed_token(claims)
        with self.assertRaisesRegex(oidc.HostContextTrustError, "expired"):
            oidc._verify_oidc_jwt(token, {"keys": [self.jwk]})

    def test_oidc_rejects_signature_tampering(self):
        token = self._signed_token()
        parts = token.split(".")
        parts[1] = _b64url(json.dumps(self._claims(repository="attacker/repo")).encode())
        tampered = ".".join(parts)
        with self.assertRaisesRegex(oidc.HostContextTrustError, "signature"):
            oidc._verify_oidc_jwt(tampered, {"keys": [self.jwk]})

    def test_oidc_rejects_untrusted_token_endpoint_origin(self):
        env = self._environment()
        env["ACTIONS_ID_TOKEN_REQUEST_URL"] = "https://attacker.invalid/oidc"
        with patch.dict(os.environ, env, clear=True):
            with self.assertRaisesRegex(oidc.HostContextTrustError, "untrusted origin"):
                oidc.acquire_host_context_capability()

    def test_oidc_custom_subject_template_does_not_override_signed_context_claims(self):
        env = self._environment()
        token = self._signed_token(self._claims(env, sub="owner-defined-subject-template"), env)
        with patch.dict(os.environ, env, clear=True), patch.object(
            oidc, "_fetch_json", side_effect=[{"value": token}, {"keys": [self.jwk]}]
        ):
            capability = oidc.acquire_host_context_capability()
        self.assertEqual(capability.repository, oidc.EXPECTED_REPOSITORY)
        self.assertEqual(capability.ref, env["GITHUB_REF"])

    def test_oidc_rejects_wrong_repository_and_workflow_even_with_valid_signature(self):
        env = self._environment()
        claims = self._claims(env, repository="attacker/repo")
        token = self._signed_token(claims, env)
        with patch.dict(os.environ, env, clear=True), patch.object(
            oidc, "_fetch_json", side_effect=[{"value": token}, {"keys": [self.jwk]}]
        ):
            with self.assertRaisesRegex(oidc.HostContextTrustError, "repository"):
                oidc.acquire_host_context_capability()


if __name__ == "__main__":
    unittest.main()
