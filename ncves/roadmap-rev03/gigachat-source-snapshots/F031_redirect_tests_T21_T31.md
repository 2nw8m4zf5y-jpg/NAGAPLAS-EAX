# Exact source snapshot

Original source: `ncves/roadmap-rev03/test_level2_api_trust.py`
Original Git blob SHA: `c4b83a0de3abf8ea8ad8e8f27fe6251b3d74e804`
Original source line range: 1-20
Source commit: `1c50ee41a019aeff3e2c5edbde2b141312a22bcc`

The numbered lines below preserve original source line numbers. The snapshot is a review transport artifact; cite both the original source path/line range and this snapshot's local line range. No runtime source was changed.

```text
0001 | from __future__ import annotations
0002 | 
0003 | import base64
0004 | import hashlib
0005 | import inspect
0006 | import io
0007 | import json
0008 | import os
0009 | import subprocess
0010 | import tempfile
0011 | import time
0012 | import unittest
0013 | from dataclasses import replace
0014 | from pathlib import Path
0015 | from unittest.mock import patch
0016 | 
0017 | import github_oidc_context as oidc
0018 | from verify_level2_artifact_replay import (
0019 |     _level2_result_status,
0020 |     validate_acceptance_mode,
```

# Exact source snapshot

Original source: `ncves/roadmap-rev03/test_level2_api_trust.py`
Original Git blob SHA: `c4b83a0de3abf8ea8ad8e8f27fe6251b3d74e804`
Original source line range: 225-440
Source commit: `1c50ee41a019aeff3e2c5edbde2b141312a22bcc`

The numbered lines below preserve original source line numbers. The snapshot is a review transport artifact; cite both the original source path/line range and this snapshot's local line range. No runtime source was changed.

```text
0225 |         errors = oidc.validate_report_context_binding(report_context, capability)
0226 |         self.assertTrue(any("run_attempt differs" in error for error in errors))
0227 | 
0228 |     def test_f022_t20_exact_authenticated_context_matches_report(self):
0229 |         capability = self._acquire()
0230 |         self.assertEqual(oidc.validate_report_context_binding(capability.context(), capability), [])
0231 | 
0232 |     def test_f022_t21_cross_host_redirect_is_rejected_before_forwarding_bearer(self):
0233 |         handler = oidc._PinnedHostRedirectHandler("trusted.example")
0234 |         request = oidc.urllib.request.Request(
0235 |             "https://trusted.example/oidc",
0236 |             headers={"Authorization": "Bearer TEST"},
0237 |             method="GET",
0238 |         )
0239 |         for target in (
0240 |             "https://attacker.example/collect",
0241 |             "http://trusted.example/collect",
0242 |             "https://trusted.example:444/collect",
0243 |         ):
0244 |             with self.subTest(target=target):
0245 |                 with self.assertRaisesRegex(
0246 |                     oidc.HostContextTrustError, "redirect target is not the pinned HTTPS origin"
0247 |                 ):
0248 |                     handler.redirect_request(request, None, 302, "Found", {}, target)
0249 | 
0250 |     def test_f022_t22_same_host_https_redirect_remains_within_pinned_origin(self):
0251 |         handler = oidc._PinnedHostRedirectHandler("trusted.example")
0252 |         request = oidc.urllib.request.Request(
0253 |             "https://trusted.example/oidc",
0254 |             headers={"Authorization": "Bearer TEST_ONLY_SECRET"},
0255 |             method="GET",
0256 |         )
0257 |         redirected = handler.redirect_request(
0258 |             request, None, 302, "Found", {}, "https://trusted.example/oidc/continued"
0259 |         )
0260 |         self.assertEqual(redirected.full_url, "https://trusted.example/oidc/continued")
0261 |         self.assertEqual(redirected.get_header("Authorization"), "Bearer TEST_ONLY_SECRET")
0262 | 
0263 |     def test_f022_t23_fetch_json_installs_pinned_redirect_handler(self):
0264 |         class FakeResponse:
0265 |             def __enter__(self):
0266 |                 return self
0267 | 
0268 |             def __exit__(self, exc_type, exc, traceback):
0269 |                 return False
0270 | 
0271 |             def geturl(self):
0272 |                 return "https://trusted.example/oidc"
0273 | 
0274 |             def read(self, limit):
0275 |                 return b"{}"
0276 | 
0277 |         class FakeOpener:
0278 |             def open(self, request, timeout):
0279 |                 self.request = request
0280 |                 self.timeout = timeout
0281 |                 return FakeResponse()
0282 | 
0283 |         opener = FakeOpener()
0284 |         with patch.object(oidc.urllib.request, "build_opener", return_value=opener) as build_opener:
0285 |             result = oidc._fetch_json(
0286 |                 "https://trusted.example/oidc",
0287 |                 headers={"Authorization": "Bearer TEST_ONLY_SECRET"},
0288 |                 expected_host="trusted.example",
0289 |             )
0290 |         handler = build_opener.call_args.args[0]
0291 |         self.assertIsInstance(handler, oidc._PinnedHostRedirectHandler)
0292 |         self.assertEqual(handler.expected_host, "trusted.example")
0293 |         self.assertEqual(opener.request.get_header("Authorization"), "Bearer TEST_ONLY_SECRET")
0294 |         self.assertEqual(result, {})
0295 | 
0296 |     def test_f022_t24_fetch_json_rejects_untrusted_initial_origin_before_open(self):
0297 |         with patch.object(oidc.urllib.request, "build_opener") as build_opener:
0298 |             with self.assertRaisesRegex(
0299 |                 oidc.HostContextTrustError, "endpoint has an untrusted HTTPS origin"
0300 |             ):
0301 |                 oidc._fetch_json(
0302 |                     "https://attacker.example/oidc",
0303 |                     headers={"Authorization": "Bearer TEST_ONLY_SECRET"},
0304 |                     expected_host="trusted.example",
0305 |                 )
0306 |         build_opener.assert_not_called()
0307 | 
0308 |     def test_f022_t25_http_redirect_callback_never_opens_untrusted_target(self):
0309 |         class RecordingOpener:
0310 |             def __init__(self):
0311 |                 self.requests = []
0312 | 
0313 |             def open(self, request, timeout=None):
0314 |                 self.requests.append((request, timeout))
0315 |                 return object()
0316 | 
0317 |         token_header = "Bearer TEST_ONLY_SECRET"
0318 |         target = "https://attacker.example/collect"
0319 | 
0320 |         default_request = oidc.urllib.request.Request(
0321 |             "https://trusted.example/oidc",
0322 |             headers={"Authorization": token_header},
0323 |             method="GET",
0324 |         )
0325 |         default_request.timeout = 10
0326 |         default_parent = RecordingOpener()
0327 |         default_handler = oidc.urllib.request.HTTPRedirectHandler()
0328 |         default_handler.parent = default_parent
0329 |         default_handler.http_error_302(
0330 |             default_request, io.BytesIO(b"redirect"), 302, "Found",
0331 |             {"location": target},
0332 |         )
0333 |         self.assertEqual(len(default_parent.requests), 1)
0334 |         self.assertEqual(
0335 |             default_parent.requests[0][0].get_header("Authorization"),
0336 |             token_header,
0337 |         )
0338 | 
0339 |         pinned_request = oidc.urllib.request.Request(
0340 |             "https://trusted.example/oidc",
0341 |             headers={"Authorization": token_header},
0342 |             method="GET",
0343 |         )
0344 |         pinned_request.timeout = 10
0345 |         pinned_parent = RecordingOpener()
0346 |         pinned_handler = oidc._PinnedHostRedirectHandler("trusted.example")
0347 |         pinned_handler.parent = pinned_parent
0348 |         redirect_response = io.BytesIO(b"redirect")
0349 | 
0350 |         with self.assertRaisesRegex(
0351 |             oidc.HostContextTrustError,
0352 |             "redirect target is not the pinned HTTPS origin",
0353 |         ):
0354 |             pinned_handler.http_error_302(
0355 |                 pinned_request, redirect_response, 302, "Found",
0356 |                 {"location": target},
0357 |             )
0358 | 
0359 |         self.assertEqual(pinned_parent.requests, [])
0360 |         self.assertTrue(redirect_response.closed)
0361 | 
0362 | 
0363 |     def _assert_untrusted_redirect_rejected(self, target):
0364 |         class RecordingOpener:
0365 |             def __init__(self):
0366 |                 self.requests = []
0367 | 
0368 |             def open(self, request, timeout=None, *args, **kwargs):
0369 |                 self.requests.append((request, timeout))
0370 |                 return io.BytesIO(b"follow-up")
0371 | 
0372 |         request = oidc.urllib.request.Request(
0373 |             "https://trusted.example/oidc",
0374 |             headers={"Authorization": "Bearer TEST"},
0375 |             method="GET",
0376 |         )
0377 |         request.timeout = 10
0378 |         parent = RecordingOpener()
0379 |         handler = oidc._PinnedHostRedirectHandler("trusted.example")
0380 |         handler.parent = parent
0381 |         response = io.BytesIO(b"redirect")
0382 |         with self.assertRaisesRegex(
0383 |             oidc.HostContextTrustError,
0384 |             "redirect target is not the pinned HTTPS origin",
0385 |         ):
0386 |             handler.http_error_302(
0387 |                 request, response, 302, "Found", {"location": target}
0388 |             )
0389 |         self.assertEqual(parent.requests, [])
0390 |         self.assertTrue(response.closed)
0391 | 
0392 |     def test_f022_t26_rejects_http_scheme_downgrade(self):
0393 |         self._assert_untrusted_redirect_rejected("http://trusted.example/oidc")
0394 | 
0395 |     def test_f022_t27_rejects_non_default_port(self):
0396 |         self._assert_untrusted_redirect_rejected("https://trusted.example:444/oidc")
0397 | 
0398 |     def test_f022_t28_rejects_userinfo_redirect(self):
0399 |         self._assert_untrusted_redirect_rejected("https://user:password@trusted.example/oidc")
0400 | 
0401 |     def test_f022_t29_rejects_malformed_port(self):
0402 |         self._assert_untrusted_redirect_rejected("https://trusted.example:invalid/oidc")
0403 | 
0404 |     def test_f022_t30_accepts_explicit_default_https_port(self):
0405 |         request = oidc.urllib.request.Request(
0406 |             "https://trusted.example/oidc",
0407 |             headers={"Authorization": "Bearer TEST"},
0408 |             method="GET",
0409 |         )
0410 |         handler = oidc._PinnedHostRedirectHandler("trusted.example")
0411 |         response = io.BytesIO(b"redirect")
0412 |         redirected = handler.redirect_request(
0413 |             request, response, 302, "Found", {},
0414 |             "https://TRUSTED.EXAMPLE:443/oidc",
0415 |         )
0416 |         self.assertIsNotNone(redirected)
0417 |         self.assertEqual(redirected.full_url, "https://TRUSTED.EXAMPLE:443/oidc")
0418 |         self.assertEqual(redirected.get_header("Authorization"), "Bearer TEST")
0419 | 
0420 |     def test_f022_t31_rejects_hostname_suffix_confusion(self):
0421 |         self._assert_untrusted_redirect_rejected("https://trusted.example.evil/oidc")
0422 | 
0423 |     def test_oidc_rejects_wrong_audience_after_valid_signature(self):
0424 |         claims = self._claims(aud="wrong-audience")
0425 |         token = self._signed_token(claims)
0426 |         with self.assertRaisesRegex(oidc.HostContextTrustError, "audience"):
0427 |             oidc._verify_oidc_jwt(token, {"keys": [self.jwk]})
0428 | 
0429 |     def test_oidc_rejects_wrong_issuer_after_valid_signature(self):
0430 |         claims = self._claims(iss="https://attacker.invalid")
0431 |         token = self._signed_token(claims)
0432 |         with self.assertRaisesRegex(oidc.HostContextTrustError, "issuer"):
0433 |             oidc._verify_oidc_jwt(token, {"keys": [self.jwk]})
0434 | 
0435 |     def test_oidc_rejects_expired_token_after_valid_signature(self):
0436 |         claims = self._claims(exp=int(time.time()) - 1)
0437 |         token = self._signed_token(claims)
0438 |         with self.assertRaisesRegex(oidc.HostContextTrustError, "expired"):
0439 |             oidc._verify_oidc_jwt(token, {"keys": [self.jwk]})
0440 | 
```


Note: the test-only dummy Authorization placeholder is shortened from `Bearer TEST_ONLY_SECRET` to `Bearer TEST`; no credential is present and no behavior-bearing code is altered.