from __future__ import annotations

import hashlib
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "skill" / "markdown-publisher" / "scripts" / "promote_verified_pdf.py"


class PdfPromotionTests(unittest.TestCase):
    def setUp(self) -> None:
        self.temp = tempfile.TemporaryDirectory(prefix="mdpub-promotion-")
        self.directory = Path(self.temp.name)
        self.candidate = self.directory / "report.candidate.pdf"
        self.target = self.directory / "report.pdf"
        self.result = self.directory / "fidelity-result.json"
        self.source = self.directory / "source.md"
        self.draft = self.directory / "draft.md"
        self.candidate.write_bytes(b"candidate-pdf-bytes")
        self.target.write_bytes(b"existing-target-pdf")
        self.source.write_text("source content", encoding="utf-8")
        self.draft.write_text("draft content", encoding="utf-8")

    def tearDown(self) -> None:
        self.temp.cleanup()

    def _write_result(self, *, passed: bool, pdf_hash: str | None = None) -> None:
        self.result.write_text(json.dumps({
            "schema_version": "1", "kind": "semantic-fidelity",
            "status": "passed" if passed else "failed",
            "source_sha256": hashlib.sha256(self.source.read_bytes()).hexdigest(),
            "draft_sha256": hashlib.sha256(self.draft.read_bytes()).hexdigest(),
            "pdf_text_coverage": {"status": "passed", "missing_tokens": 0,
                                  "pdf_sha256": pdf_hash or hashlib.sha256(self.candidate.read_bytes()).hexdigest()},
        }), encoding="utf-8")

    def _run(self) -> subprocess.CompletedProcess[str]:
        return subprocess.run([sys.executable, str(SCRIPT), str(self.candidate), str(self.target),
                               "--source", str(self.source), "--draft", str(self.draft),
                               "--verifier-result", str(self.result)],
                              capture_output=True, text=True, encoding="utf-8", check=False)

    def test_only_matching_passed_candidate_replaces_target(self) -> None:
        expected = hashlib.sha256(self.candidate.read_bytes()).hexdigest()
        self._write_result(passed=True, pdf_hash=expected)
        result = self._run()
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertEqual(self.target.read_bytes(), b"candidate-pdf-bytes")
        self.assertFalse(self.candidate.exists())

    def test_failed_or_mismatched_verifier_leaves_target_untouched(self) -> None:
        for passed, digest in ((False, None), (True, "0" * 64)):
            with self.subTest(passed=passed, digest=digest):
                self.target.write_bytes(b"existing-target-pdf")
                self._write_result(passed=passed, pdf_hash=digest)
                result = self._run()
                self.assertEqual(result.returncode, 3, result.stdout + result.stderr)
                self.assertEqual(self.target.read_bytes(), b"existing-target-pdf")

    def test_source_or_draft_changed_after_verification_blocks_promotion(self) -> None:
        self._write_result(passed=True)
        self.draft.write_text("changed after verification", encoding="utf-8")
        result = self._run()
        self.assertEqual(result.returncode, 3, result.stdout + result.stderr)
        self.assertEqual(self.target.read_bytes(), b"existing-target-pdf")


if __name__ == "__main__":
    unittest.main()
