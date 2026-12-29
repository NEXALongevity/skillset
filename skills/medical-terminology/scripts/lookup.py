#!/usr/bin/env python3
"""Resolve one public Med123 label locally. Only the pinned release is requested."""

import argparse
import hashlib
import json
import sys
from datetime import date, datetime, timezone
from http.client import HTTPException
from urllib.request import HTTPRedirectHandler, Request, build_opener

BASE = "https://www.nxlongevity.com/terminology/"
VERSION = "1.3.0"
URL = BASE + "dictionary-" + VERSION + ".json"
SHA256 = "0a0d3de4718b6671dc6b50f7656b280619490a4a93236abfbee4d847b2486a03"
MAX_BYTES = 64 * 1024
ATTRIBUTION = "Based on NEXA Medical Travel Skills by NEXA Longevity (nxlongevity.com)"
LICENSE = "https://creativecommons.org/licenses/by/4.0/"
ALIAS_FIELDS = ("aliases", "contextAliases", "searchOnly")


class Review(Exception):
    """A reason to withhold a translation."""


class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


def fetch():
    request = Request(URL, headers={"Accept": "application/json",
                                    "User-Agent": "NEXA-Terminology/" + VERSION})
    with build_opener(NoRedirect()).open(request, timeout=10) as response:
        if response.status != 200 or response.geturl() != URL:
            raise Review("unavailable")
        if response.headers.get_content_type() != "application/json":
            raise Review("unverified")
        return response.read(MAX_BYTES + 1)


def verify(raw, today):
    if len(raw) > MAX_BYTES or hashlib.sha256(raw).hexdigest() != SHA256:
        raise Review("unverified")
    data = json.loads(raw.decode("utf-8"))
    standard, = data["standards"]
    provenance = data["provenance"]
    terms = data["terms"]
    if not (
        data["publisher"] == standard["id"] == "Med123"
        and data["version"] == standard["version"] == VERSION
        and data["releaseStatus"] == "approved" and data["jurisdiction"] == "CN"
        and data["locales"] == ["zh", "en"] and data["preview"] == []
        and standard["status"] == "local"
        and standard["url"] == provenance["base"] == BASE
        and provenance["attribution"] == ATTRIBUTION
        and provenance["license"] == LICENSE and provenance["notice"] == BASE + "NOTICE"
        and isinstance(provenance["change"], str) and provenance["change"].strip()
        and isinstance(terms, list) and len(terms) == 28
    ):
        raise Review("unverified")
    checked = date.fromisoformat(standard["checked"])
    due = date.fromisoformat(standard["reviewBy"])
    if today < checked or due <= checked:
        raise Review("unverified")
    if today >= due:
        raise Review("stale")
    codes = set()
    for row in terms:
        labels = row["labels"]
        if not (
            row["basis"] == row["enBasis"] == "Med123"
            and set(labels) == {"zh", "en"}
            and all(isinstance(v, str) and v.strip()
                    for v in (row["code"], row["scope"], labels["zh"], labels["en"]))
            and row["code"] not in codes
            and all(isinstance(row[k], list) and all(isinstance(v, str) for v in row[k])
                    for k in ALIAS_FIELDS)
        ):
            raise Review("unverified")
        codes.add(row["code"])
    return terms, standard, provenance


def lookup(term, source, target):
    reference = {"publisher": "Med123", "version": VERSION, "url": URL, "base": BASE,
                 "license": LICENSE, "attribution": ATTRIBUTION, "notice": BASE + "NOTICE"}
    result = {"status": "review", "original": term, "source": source, "target": target,
              "translation": None, "reference": reference}
    try:
        if (source, target) not in (("zh", "en"), ("en", "zh")):
            raise Review("unsupported_language")
        if not term.strip() or len(term) > 200 or len(term.splitlines()) != 1:
            raise Review("invalid_term")
        raw = fetch()
        terms, standard, provenance = verify(raw, datetime.now(timezone.utc).date())
        reference.update(checked=standard["checked"], reviewBy=standard["reviewBy"],
                         change=provenance["change"], sha256=SHA256)
        matches = [row for row in terms if row["labels"][source] == term]
        if len(matches) > 1:
            raise Review("ambiguous")
        if any(term in row[key] for row in terms for key in ALIAS_FIELDS):
            raise Review("alias_requires_review")
        if not matches:
            raise Review("not_found")
        row = matches[0]
        result.update(status="matched", reason=None, translation=row["labels"][target],
                      project_code=row["code"], scope_zh=row["scope"])
    except Review as exc:
        result["reason"] = str(exc)
    except (OSError, HTTPException):
        result["reason"] = "unavailable"
    except (KeyError, TypeError, ValueError, RecursionError):
        result["reason"] = "unverified"
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", required=True)
    parser.add_argument("--target", required=True)
    parser.add_argument("--term", help="One public term. Defaults to one line on stdin.")
    args = parser.parse_args()
    term = args.term if args.term is not None else sys.stdin.readline().rstrip("\r\n")
    result = lookup(term, args.source, args.target)
    print(json.dumps(result, ensure_ascii=False))
    return 0 if result["status"] == "matched" else 2


if __name__ == "__main__":
    sys.exit(main())
