"""Build a portable, static release from the shared terminology snapshot."""
import json
import shutil
import sys
from pathlib import Path

from terminology import DATA, audit

ROOT = Path(__file__).resolve().parents[1]


def build(out):
    if not __debug__:
        raise SystemExit("Run without -O to enable audit checks")
    result = audit()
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
    if pinned.exists() and pinned.read_bytes() != source.read_bytes():
        raise SystemExit("Cannot replace a released version")
    shutil.copyfile(source, pinned)
    shutil.copyfile(source, out / "dictionary.json")
    print(json.dumps(result))


if __name__ == "__main__":
    if len(sys.argv) != 2:
        raise SystemExit("usage: python3 scripts/build_terminology.py OUTPUT_DIR")
    build(Path(sys.argv[1]))
