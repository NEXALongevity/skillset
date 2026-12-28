"""Build a portable, static release from the shared terminology snapshot."""
import json
import shutil
import sys
from pathlib import Path

from terminology import DATA, audit

ROOT = Path(__file__).resolve().parents[1]


def build(out, review=False):
    if not __debug__:
        raise SystemExit("Run without -O to enable audit checks")
    result = audit()
    if result["release"] != "approved" and not review:
        raise SystemExit("Release blocked: source rights, clinical and language reviews required")
    if out.exists() and any(out.iterdir()):
        raise SystemExit("Use an empty staging directory; never mix prior releases")
    if result["review_due"]:
        raise SystemExit("Review overdue: " + ", ".join(result["review_due"]))
    for item in DATA["standards"]:
        assert item["url"].startswith("https://")
    for _, url in DATA["references"]:
        assert url.startswith("https://")
    assert all(lang.isalpha() and lang.isascii() for lang in DATA["locales"])
    for term in DATA["terms"]:
        assert set(term["labels"]) == set(DATA["locales"])
    out.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(ROOT / "terminology/index.html", out / "index.html")
    source = ROOT / "shared/medical-terminology.json"
    pinned = out / ("dictionary-" + DATA["version"] + ".json")
    shutil.copyfile(source, pinned)
    shutil.copyfile(source, out / "dictionary.json")
    print(json.dumps(result))


if __name__ == "__main__":
    if len(sys.argv) == 3 and sys.argv[1] == "--review-only":
        build(Path(sys.argv[2]), review=True)
    elif len(sys.argv) == 2:
        build(Path(sys.argv[1]))
    else:
        raise SystemExit("usage: build_terminology.py [--review-only] EMPTY_OUTPUT_DIR")
