#!/usr/bin/env python3
"""Package NEXA Medical Travel Skills + Remote MCP as an OpenAI ChatGPT & Codex Plugin ZIP.

Follows OpenAI's 2026 Plugin packaging layout (developers.openai.com/plugins/build/plugins):
- Root portable manifests: plugin.json + mcp.json
- Codex compatibility manifests: .codex-plugin/plugin.json + .mcp.json
- All skills under skills/<name>/SKILL.md (+ examples/)
- Brand icon assets under assets/brand/
- License and MCP Terms of Use (zero secrets, zero .env, zero internal notes)

Usage:
    python3 scripts/build_openai_plugin.py
Output:
    dist/nexa-medical-travel-openai-plugin.zip
"""
import json
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "dist" / "nexa-medical-travel-openai-plugin.zip"

REQUIRED_FILES = [
    "shared/medical-terminology.json",
    "shared/glossary.yaml",
    "scripts/terminology.py",
    "plugin.json",
    "mcp.json",
    ".codex-plugin/plugin.json",
    ".mcp.json",
    "LICENSE",
    "LICENSE-CONTENT",
    "mcp/TERMS.md",
    "assets/brand/nexa-skills-mark.svg",
    "assets/brand/png/nexa-skills-mark-512.png",
]


def main():
    OUT.parent.mkdir(parents=True, exist_ok=True)
    for rel in REQUIRED_FILES:
        p = ROOT / rel
        if not p.exists():
            raise FileNotFoundError(f"Required plugin file missing: {rel}")
        if rel.endswith(".json"):
            json.loads(p.read_text(encoding="utf-8"))

    skill_files = sorted(
        p for p in (ROOT / "skills").rglob("*")
        if p.is_file() and not p.name.startswith(".") and "__pycache__" not in p.parts
    )
    if not skill_files:
        raise RuntimeError("No skill files found under skills/")

    count = 0
    with zipfile.ZipFile(OUT, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        for rel in REQUIRED_FILES:
            zf.write(ROOT / rel, rel)
            count += 1
        for sf in skill_files:
            rel = sf.relative_to(ROOT).as_posix()
            zf.write(sf, rel)
            count += 1

    size_kb = OUT.stat().st_size / 1024
    print(f"Built {OUT.relative_to(ROOT)} ({count} files, {size_kb:.1f} KB)")


if __name__ == "__main__":
    main()
