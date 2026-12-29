#!/usr/bin/env python3
"""Package NEXA Medical Travel Skills + Remote MCP as an OpenAI ChatGPT & Codex Plugin ZIP.

Follows OpenAI's 2026 Plugin packaging layout (developers.openai.com/plugins/build/plugins):
- Root portable manifests: plugin.json + mcp.json
- Codex compatibility manifests: .codex-plugin/plugin.json + .mcp.json
- Published SKILL.md files, Markdown examples and the approved lookup script only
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


def published_skills(root):
    # Allowlist public content. Directory exports, dictionaries, local notes and caches stay out.
    if root.is_symlink():
        raise ValueError("The skills root must not be a symlink")
    for folder in sorted(root.iterdir()):
        if not folder.is_dir() or folder.is_symlink() or folder.name.startswith(("_", ".")):
            continue
        main = folder / "SKILL.md"
        if not main.is_file() or main.is_symlink():
            raise ValueError(f"Invalid Skill description in {folder.name}")
        yield main
        examples = folder / "examples"
        if not examples.is_symlink():
            for example in sorted(examples.glob("*.md")):
                if example.is_file() and not example.is_symlink() and not example.name.startswith("."):
                    yield example
        if folder.name == "medical-terminology":
            script = folder / "scripts" / "lookup.py"
            if script.parent.is_symlink() or script.is_symlink() or not script.is_file():
                raise ValueError("Missing or linked terminology lookup script")
            yield script


def main():
    OUT.parent.mkdir(parents=True, exist_ok=True)
    for rel in REQUIRED_FILES:
        p = ROOT / rel
        if not p.exists():
            raise FileNotFoundError(f"Required plugin file missing: {rel}")
        if rel.endswith(".json"):
            json.loads(p.read_text(encoding="utf-8"))

    skill_files = list(published_skills(ROOT / "skills"))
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
