"""Core skills are installed into Agora (harness/se) and Codex (.agents/skills), so relative links may not leave their own directory.

Links in extended skills are written for SE's own .claude/skills/<name>/ location (existing design), so they are exempt.
"""
from __future__ import annotations

import re
import unittest
from pathlib import Path

SKILLS = Path(__file__).resolve().parents[1] / "skills"


class CorePortabilityTest(unittest.TestCase):
    def test_core_skill_links_stay_inside_the_skill(self) -> None:
        core = [p for p in SKILLS.iterdir() if p.is_dir() and p.name != "extended"]
        self.assertEqual(9, len(core))
        escaping = []
        for skill in core:
            for md in skill.rglob("*.md"):
                for link in re.findall(r"\]\(([^)#\s]+)", md.read_text(encoding="utf-8")):
                    if "://" in link:
                        continue
                    target = (md.parent / link).resolve()
                    if skill.resolve() not in target.parents:
                        escaping.append(f"{md.relative_to(SKILLS).as_posix()} -> {link}")
                    elif not target.is_file():
                        escaping.append(f"{md.relative_to(SKILLS).as_posix()} -> {link} (file does not exist)")
        self.assertEqual([], escaping)

    def test_core_skill_body_fits_agora_injection_budget(self) -> None:
        # Agora injects the body of each core SKILL.md into the prompt, at most 4,000 characters each (references are not injected).
        for skill in (p for p in SKILLS.iterdir() if p.is_dir() and p.name != "extended"):
            with self.subTest(skill=skill.name):
                self.assertLessEqual(len((skill / "SKILL.md").read_text(encoding="utf-8")), 4000)


if __name__ == "__main__":
    unittest.main()
