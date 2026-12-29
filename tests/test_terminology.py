"""Offline contract tests using fabricated labels and a mock HTTPS response."""

import hashlib
import importlib.util
import json
import unittest
from datetime import date, datetime
from pathlib import Path
from unittest.mock import patch

SCRIPT = Path(__file__).resolve().parents[1] / "skills/medical-terminology/scripts/lookup.py"
spec = importlib.util.spec_from_file_location("terminology", SCRIPT)
lookup = importlib.util.module_from_spec(spec)
spec.loader.exec_module(lookup)


def fixture():
    return {
        "publisher": "Med123", "version": "1.3.0", "jurisdiction": "CN",
        "locales": ["zh", "en"], "releaseStatus": "approved", "preview": [],
        "standards": [{"id": "Med123", "version": "1.3.0", "status": "local",
                       "url": lookup.BASE, "checked": "2026-12-28", "reviewBy": "2027-03-28"}],
        "provenance": {"base": lookup.BASE, "attribution": lookup.ATTRIBUTION,
                       "license": lookup.LICENSE, "notice": lookup.BASE + "NOTICE",
                       "change": "Synthetic fixture only"},
        "terms": [{"code": f"TEST-{i}", "basis": "Med123", "enBasis": "Med123",
                   "scope": "虚构示例", "labels": {"zh": f"示例{i}", "en": f"Sample {i}"},
                   "aliases": [f"A{i}"], "contextAliases": [f"B{i}"], "searchOnly": [f"C{i}"]}
                  for i in range(28)]
    }


class TerminologyTests(unittest.TestCase):
    def setUp(self):
        opener = patch.object(lookup, "build_opener")
        self.opener = opener.start()
        self.addCleanup(opener.stop)
        self.request = self.opener.return_value.open
        self.response = self.request.return_value.__enter__.return_value
        self.response.status = 200
        self.response.geturl.return_value = lookup.URL
        self.response.headers.get_content_type.return_value = "application/json"
        clock = patch.object(lookup, "datetime")
        self.now = clock.start().now
        self.addCleanup(clock.stop)
        self.now.return_value = datetime(2027, 1, 1)

    def run_lookup(self, term="示例1", source="zh", target="en", data=None):
        raw = json.dumps(data if data is not None else fixture()).encode()
        self.response.read.return_value = raw
        with patch.object(lookup, "SHA256", hashlib.sha256(raw).hexdigest()):
            return lookup.lookup(term, source, target)

    def assert_review(self, result, original, reason):
        self.assertEqual((result["status"], result["original"], result["reason"]),
                         ("review", original, reason))
        self.assertIsNone(result["translation"])
        self.assertNotIn("project_code", result)

    def test_both_directions_preserve_original_scope_and_attribution(self):
        for term, source, target, expected in [("示例1", "zh", "en", "Sample 1"),
                                               ("Sample 1", "en", "zh", "示例1")]:
            result = self.run_lookup(term, source, target)
            self.assertEqual((result["status"], result["original"], result["translation"]),
                             ("matched", term, expected))
            self.assertEqual(result["project_code"], "TEST-1")
            self.assertEqual(result["scope_zh"], "虚构示例")
            self.assertEqual(result["reference"]["attribution"], lookup.ATTRIBUTION)
            self.assertEqual(result["reference"]["change"], "Synthetic fixture only")
            self.assertNotIn("Sample 2", json.dumps(result))

    def test_only_fixed_url_requested_and_size_bounded(self):
        self.run_lookup("unrelated", "en", "zh")
        request = self.request.call_args.args[0]
        self.assertEqual(request.full_url, "https://www.nxlongevity.com/terminology/dictionary-1.3.0.json")
        self.assertIsNone(request.data)
        self.assertNotIn("unrelated", str(request.headers))
        self.response.read.assert_called_once_with(lookup.MAX_BYTES + 1)
        handler = self.opener.call_args.args[0]
        self.assertIsNone(handler.redirect_request(request, None, 302, "", {}, "https://example.org/"))

    def test_no_automatic_alias_fuzzy_code_or_reverse_lookup(self):
        for term in ["A1", "B1", "C1"]:
            self.assert_review(self.run_lookup(term), term, "alias_requires_review")
        for term in ["sample 1", "Sample 1 ", "TEST-1", "示例1", "Sample"]:
            self.assert_review(self.run_lookup(term, "en", "zh"), term, "not_found")
        data = fixture()
        data["terms"][2]["labels"]["zh"] = "示例1"
        self.assert_review(self.run_lookup(data=data), "示例1", "ambiguous")

    def test_unsupported_and_invalid_never_fetch(self):
        for src, dst in [("en", "en"), ("zh", "fr"), ("ar", "en"), ("auto", "zh")]:
            self.assert_review(self.run_lookup("x", src, dst), "x", "unsupported_language")
        for term in ["", " ", "x\ny", "x" * 201]:
            self.assert_review(self.run_lookup(term), term, "invalid_term")
        self.opener.assert_not_called()

    def test_review_boundary_and_future_check(self):
        for day, reason in [(date(2026, 12, 27), "unverified"), (date(2027, 3, 28), "stale"),
                            (date(2027, 3, 29), "stale")]:
            self.now.return_value = datetime.combine(day, datetime.min.time())
            self.assert_review(self.run_lookup(), "示例1", reason)
        self.now.return_value = datetime(2027, 3, 27, 23, 59)
        self.assertEqual(self.run_lookup()["status"], "matched")

    def test_reject_invalid_release_even_if_digest_is_pinned(self):
        for mutation in [
            lambda d: d.update(version="1.2.0"),
            lambda d: d.update(releaseStatus="draft"),
            lambda d: d["locales"].append("fr"),
            lambda d: d["terms"].pop(),
            lambda d: d["terms"][0]["labels"].update(fr="example"),
            lambda d: d["terms"][0].update(basis="Other"),
            lambda d: d["terms"][0].update(code="TEST-1"),
            lambda d: d["standards"][0].update(reviewBy="invalid"),
            lambda d: d["provenance"].pop("attribution"),
            lambda d: d["provenance"].update(base="https://example.org/"),
            lambda d: d["provenance"].update(license="unknown"),
        ]:
            data = fixture()
            mutation(data)
            self.assert_review(self.run_lookup(data=data), "示例1", "unverified")

    def test_fetch_failures_disallow_fallback(self):
        self.response.read.return_value = b"tampered"
        self.assert_review(lookup.lookup("示例1", "zh", "en"), "示例1", "unverified")
        data = fixture()
        data["padding"] = "x" * lookup.MAX_BYTES
        self.assert_review(self.run_lookup(data=data), "示例1", "unverified")
        self.response.geturl.return_value = "https://example.org/"
        self.assert_review(self.run_lookup(), "示例1", "unavailable")
        self.request.side_effect = TimeoutError
        self.assert_review(self.run_lookup(), "示例1", "unavailable")


if __name__ == "__main__":
    unittest.main()
