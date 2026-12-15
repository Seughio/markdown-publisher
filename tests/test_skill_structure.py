from __future__ import annotations

import unittest
from pathlib import Path


SKILL = Path(__file__).resolve().parents[1] / "skill" / "markdown-publisher" / "SKILL.md"
ROUTING = SKILL.parent / "references" / "profile-routing.md"
PROFILE_DIR = SKILL.parent / "references" / "profiles"


class SkillStructureTests(unittest.TestCase):
    def test_entrypoint_stays_small_and_loads_profile_guides_on_demand(self) -> None:
        lines = SKILL.read_text(encoding="utf-8").splitlines()
        body = "\n".join(lines[4:])
        self.assertLess(len(lines), 100)
        self.assertNotIn(".cards", body)
        self.assertNotIn(".kpis", body)
        self.assertIn("Load only the routing guide", body)
        self.assertIn("one profile guide", body)

    def test_routing_and_six_independent_profile_guides_exist(self) -> None:
        routing = ROUTING.read_text(encoding="utf-8")
        names = {
            "academic-notes", "technical-report", "editorial-essay",
            "consulting-report", "developer-docs", "research-paper",
        }
        self.assertTrue(all(name in routing for name in names))
        guides = list(PROFILE_DIR.glob("*.md"))
        self.assertEqual(len(guides), 6)
        titles = {
            "academic-notes": "Academic Notes",
            "technical-report": "Technical Report",
            "editorial-essay": "Editorial Essay",
            "consulting-report": "Consulting Report",
            "developer-docs": "Developer Docs",
            "research-paper": "Research Paper",
        }
        for name, title in titles.items():
            with self.subTest(profile=name):
                guide = PROFILE_DIR / f"{name}.md"
                self.assertTrue(guide.is_file())
                self.assertIn(f"# {title}", guide.read_text(encoding="utf-8"))

    def test_authorization_and_low_interaction_rules_are_explicit(self) -> None:
        body = SKILL.read_text(encoding="utf-8")
        self.assertIn("Do not ask routine questions", body)
        self.assertIn("Adding semantic markup", body)
        self.assertIn("without explicit user authorization", body)
        self.assertIn("Do not repeat `doctor` or `check`", body)


if __name__ == "__main__":
    unittest.main()
