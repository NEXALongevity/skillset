"""Confirm that runtime data and template material stay out of the plugin."""
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
from zipfile import ZipFile

from scripts import build_openai_plugin as plugin


class PluginTests(unittest.TestCase):
    def test_distribution(self):
        with tempfile.TemporaryDirectory(dir=plugin.ROOT) as tmp:
            out = Path(tmp) / "package.zip"
            with patch.object(plugin, "OUT", out):
                plugin.main()
            with ZipFile(out) as archive:
                names = set(archive.namelist())
                self.assertEqual(len(names), len(archive.namelist()))
        descriptions = {p.relative_to(plugin.ROOT).as_posix()
                        for p in (plugin.ROOT / "skills").glob("*/SKILL.md")
                        if not p.parent.name.startswith(("_", "."))}
        self.assertSetEqual({n for n in names if n.endswith("/SKILL.md")}, descriptions)
        script = "skills/medical-terminology/scripts/lookup.py"
        self.assertIn(script, names)
        for name in names - set(plugin.REQUIRED_FILES) - descriptions - {script}:
            self.assertRegex(name, r"^skills/[a-z0-9-]+/examples/[^/.][^/]*\.md$")

    def test_injected_data_and_symlinks_are_excluded(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            skill = root / "hospital-search"
            examples = skill / "examples"
            examples.mkdir(parents=True)
            desc = skill / "SKILL.md"
            desc.touch()
            (skill / "local.md").touch()
            (skill / "records.csv").touch()
            (examples / "dictionary.json").touch()
            (examples / ".hidden.md").touch()
            (examples / "link.md").symlink_to(skill / "records.csv")
            (root / "other").symlink_to(skill, target_is_directory=True)
            self.assertEqual(list(plugin.published_skills(root)), [desc])
