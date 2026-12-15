from __future__ import annotations

import hashlib
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
SKILL = ROOT / "skill" / "markdown-publisher"
SCRIPT = SKILL / "scripts" / "verify_semantic_fidelity.py"
DRAFT_SCRIPT = SKILL / "scripts" / "prepare_publish_draft.py"


def configured_pandoc() -> str | None:
    return os.environ.get("MD2PDF_PANDOC") or shutil.which("pandoc")


SOURCE = '''---
title: “A Preserved Study”
author: Example Author
---

# Background

The original **argument** keeps its exact wording and citation [@smith2020]. “Preserved wording” remains unchanged.

| Quantity | Value |
|:--|--:|
| Energy | 42 J |

```python
energy = 42
```

$$
E = mc^2
$$

![Measured diagram](assets/diagram.svg)
'''


class SemanticFidelityTests(unittest.TestCase):
    def setUp(self) -> None:
        if not configured_pandoc():
            self.skipTest("Pandoc is required for AST fidelity tests")
        self.temp = tempfile.TemporaryDirectory(prefix="mdpub-fidelity-")
        self.directory = Path(self.temp.name)
        self.source = self.directory / "source.md"
        self.draft = self.directory / "source.publish-draft.md"
        self.allowlist = self.directory / "allowlist.json"
        self.source.write_text(SOURCE, encoding="utf-8")
        self.draft.write_text(self._valid_draft(), encoding="utf-8")
        self._write_allowlist()

    def tearDown(self) -> None:
        self.temp.cleanup()

    @staticmethod
    def _valid_draft() -> str:
        return '''---
title: “A Preserved Study”
author: Example Author
profile: research-paper
layout: journal
---

# Background

The original **argument** keeps its exact wording and citation [@smith2020]. “Preserved wording” remains unchanged.

| Quantity | Value |
|:--|--:|
| Energy | 42 J |

```python
energy = 42
```

::: {.equation #eq-energy}
$$
E = mc^2
$$
:::

![Measured diagram](assets/diagram.svg)
'''

    def _write_allowlist(self) -> None:
        self.allowlist.write_text(json.dumps({
            "schema_version": "1",
            "source_sha256": hashlib.sha256(self.source.read_bytes()).hexdigest(),
            "profile": "research-paper",
            "metadata_additions": {"profile": "research-paper", "layout": "journal"},
            "wrappers": [{"id": "eq-energy", "classes": ["equation"], "attributes": {}}],
            "node_updates": [],
        }), encoding="utf-8")

    def _run(self, *, expected_code: str | None = None) -> dict:
        environment = dict(__import__("os").environ)
        pandoc = configured_pandoc()
        if not pandoc:
            lookup = subprocess.run(["powershell", "-NoProfile", "-Command", "(Get-Command pandoc).Source"],
                                    capture_output=True, text=True, check=False)
            pandoc = lookup.stdout.strip()
        if pandoc:
            environment["MD2PDF_PANDOC"] = pandoc
        result = subprocess.run(
            [sys.executable, str(SCRIPT), "verify", str(self.source), str(self.draft),
             "--allowlist", str(self.allowlist), "--profile", "research-paper", "--format", "json"],
            capture_output=True, text=True, encoding="utf-8", errors="replace", check=False, env=environment,
        )
        self.assertTrue(result.stdout, result.stderr)
        payload = json.loads(result.stdout)
        if expected_code:
            self.assertEqual(result.returncode, 3, result.stdout + result.stderr)
            self.assertEqual(payload.get("code"), expected_code)
        else:
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
            self.assertEqual(payload.get("status"), "passed")
        return payload

    def test_authorized_equation_wrapper_and_style_metadata_pass(self) -> None:
        payload = self._run()
        self.assertEqual(payload["authorized_wrappers"], ["eq-energy"])
        self.assertEqual(payload["component_checks"][0]["component"], "equation")

    def test_source_hash_change_is_rejected(self) -> None:
        self.source.write_text(SOURCE + "\nNew source line.\n", encoding="utf-8")
        self._run(expected_code="SOURCE_CHANGED")

    def test_sidecar_helper_preserves_source_and_never_overwrites(self) -> None:
        sidecar_source = self.directory / "sidecar-source.md"
        sidecar_source.write_text(SOURCE, encoding="utf-8")
        original_hash = hashlib.sha256(sidecar_source.read_bytes()).hexdigest()
        first = subprocess.run([sys.executable, str(DRAFT_SCRIPT), str(sidecar_source)],
                               capture_output=True, text=True, encoding="utf-8", check=False)
        self.assertEqual(first.returncode, 0, first.stdout + first.stderr)
        first_payload = json.loads(first.stdout)
        first_draft = Path(first_payload["draft"])
        self.assertEqual(first_draft.name, "sidecar-source.publish-draft.md")
        self.assertEqual(first_payload["source_sha256"], original_hash)
        self.assertEqual(first_payload["draft_sha256"], original_hash)
        first_draft.write_text("keep this existing draft", encoding="utf-8")
        second = subprocess.run([sys.executable, str(DRAFT_SCRIPT), str(sidecar_source)],
                                capture_output=True, text=True, encoding="utf-8", check=False)
        self.assertEqual(second.returncode, 0, second.stdout + second.stderr)
        second_path = Path(json.loads(second.stdout)["draft"])
        self.assertEqual(second_path.name, "sidecar-source.publish-draft-2.md")
        self.assertNotEqual(second_path, first_draft)
        self.assertEqual(first_draft.read_text(encoding="utf-8"), "keep this existing draft")
        self.assertTrue(os.path.samefile(second_path.parent, self.source.parent))

    def test_unapproved_content_and_relationship_changes_are_rejected(self) -> None:
        changes = {
            "wording": ("exact wording", "edited wording"),
            "heading level": ("# Background", "## Background"),
            "heading text": ("# Background", "# New Background"),
            "table relationship": ("| Energy | 42 J |", "| 42 J | Energy |"),
            "code": ("energy = 42", "energy = 43"),
            "formula": ("E = mc^2", "E = mc^3"),
            "citation key": ("@smith2020", "@other2020"),
            "resource target": ("assets/diagram.svg", "assets/changed.svg"),
            "Chinese quote/text": ("“Preserved wording”", '"Preserved wording"'),
        }
        for name, (before, after) in changes.items():
            with self.subTest(name=name):
                draft = self._valid_draft()
                self.assertIn(before, draft)
                self.draft.write_text(draft.replace(before, after, 1), encoding="utf-8")
                self._run(expected_code="CONTENT_CHANGED")

    def test_reader_preserves_straight_and_curly_quote_distinctions(self) -> None:
        draft = self._valid_draft().replace("“Preserved wording”", '"Preserved wording"', 1)
        self.draft.write_text(draft, encoding="utf-8")
        self._run(expected_code="CONTENT_CHANGED")

    def test_unapproved_wrapper_is_rejected(self) -> None:
        self.draft.write_text(self._valid_draft().replace(".equation #eq-energy", ".note #eq-energy"), encoding="utf-8")
        self._run(expected_code="WRAPPER_MISMATCH")

    def test_existing_metadata_change_is_rejected(self) -> None:
        self.draft.write_text(self._valid_draft().replace("Example Author", "Invented Author"), encoding="utf-8")
        self._run(expected_code="METADATA_CHANGED")

    def test_source_node_style_addition_uses_exact_allowlist(self) -> None:
        environment = dict(__import__("os").environ)
        pandoc = configured_pandoc()
        if not pandoc:
            lookup = subprocess.run(["powershell", "-NoProfile", "-Command", "(Get-Command pandoc).Source"],
                                    capture_output=True, text=True, check=False)
            pandoc = lookup.stdout.strip()
        if pandoc:
            environment["MD2PDF_PANDOC"] = pandoc
        inventory = subprocess.run([sys.executable, str(SCRIPT), "inventory", str(self.source), "--format", "json"],
                                   capture_output=True, text=True, encoding="utf-8", check=False, env=environment)
        self.assertEqual(inventory.returncode, 0, inventory.stdout + inventory.stderr)
        code = next(node for node in json.loads(inventory.stdout)["nodes"] if node["type"] == "CodeBlock")
        self.draft.write_text(SOURCE.replace("```python", "```{.python .wide}", 1), encoding="utf-8")
        self.allowlist.write_text(json.dumps({
            "schema_version": "1", "source_sha256": hashlib.sha256(self.source.read_bytes()).hexdigest(),
            "profile": "research-paper", "metadata_additions": {}, "wrappers": [],
            "node_updates": [{"selector": {"type": code["type"], "fingerprint": code["fingerprint"],
                                             "occurrence": code["occurrence"]},
                              "add_classes": ["wide"], "set_attributes": {}}],
        }), encoding="utf-8")
        payload = self._run()
        self.assertEqual(payload["authorized_node_updates"], 1)

        self.draft.write_text(SOURCE.replace("```python", "```{.python .red}", 1), encoding="utf-8")
        self.allowlist.write_text(json.dumps({
            "schema_version": "1", "source_sha256": hashlib.sha256(self.source.read_bytes()).hexdigest(),
            "profile": "research-paper", "metadata_additions": {}, "wrappers": [],
            "node_updates": [{"selector": {"type": code["type"], "fingerprint": code["fingerprint"],
                                             "occurrence": code["occurrence"]},
                              "add_classes": ["red"], "set_attributes": {}}],
        }), encoding="utf-8")
        self._run(expected_code="COMPONENT_UNSUPPORTED")

    def test_invalid_component_that_discards_body_is_rejected(self) -> None:
        source = '''# Executive summary

:::: {.kpis}
::: {.card value="12" label="Orders"}
Explanation that must not be dropped.
:::
::: {.card value="8" label="Returns"}
Second note.
:::
::: {.card value="4" label="Open"}
Third note.
:::
::::
'''
        self.source.write_text(source, encoding="utf-8")
        draft = source.replace(":::: {.kpis}", ":::: {.kpis #kpis-authorized}", 1)
        self.draft.write_text(draft, encoding="utf-8")
        self.allowlist.write_text(json.dumps({
            "schema_version": "1",
            "source_sha256": hashlib.sha256(self.source.read_bytes()).hexdigest(),
            "profile": "consulting-report",
            "metadata_additions": {},
            "wrappers": [{"id": "kpis-authorized", "classes": ["kpis"], "attributes": {}}],
            "node_updates": [],
        }), encoding="utf-8")
        command = [sys.executable, str(SCRIPT), "verify", str(self.source), str(self.draft),
                   "--allowlist", str(self.allowlist), "--profile", "consulting-report", "--format", "json"]
        environment = dict(__import__("os").environ)
        pandoc = configured_pandoc()
        if not pandoc:
            lookup = subprocess.run(["powershell", "-NoProfile", "-Command", "(Get-Command pandoc).Source"],
                                    capture_output=True, text=True, check=False)
            pandoc = lookup.stdout.strip()
        if pandoc:
            environment["MD2PDF_PANDOC"] = pandoc
        result = subprocess.run(command, capture_output=True, text=True, encoding="utf-8", check=False, env=environment)
        self.assertEqual(result.returncode, 3, result.stdout + result.stderr)
        self.assertEqual(json.loads(result.stdout)["code"], "COMPONENT_DROPS_BODY", result.stdout + result.stderr)


if __name__ == "__main__":
    unittest.main()
