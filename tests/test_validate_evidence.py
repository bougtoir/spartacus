"""Unit tests and negative controls for SPARTACUS public evidence validator."""

from __future__ import annotations

import csv
import shutil
import sys
import tempfile
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO_ROOT / "scripts"))

import validate_evidence as ve  # noqa: E402


class TestValidatePublicEvidence(unittest.TestCase):
    def setUp(self) -> None:
        self.data_dir = REPO_ROOT / "data"

    def _copy_data(self, tmpdir: str) -> Path:
        dst = Path(tmpdir) / "data"
        shutil.copytree(self.data_dir, dst)
        return dst

    def test_real_public_data_passes(self) -> None:
        ok, stats, errors = ve.validate_public_evidence(self.data_dir)
        self.assertTrue(ok, f"Unexpected validation errors: {errors}")
        self.assertEqual(stats["sources"], 65)
        self.assertEqual(stats["cases"], 11)
        self.assertEqual(stats["observed_cases"], 10)
        self.assertEqual(stats["proposed_cases"], 1)

    def test_nc1_missing_source_id_fails(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            d = self._copy_data(td)
            ev = d / "comparative_institutional_evidence.csv"
            text = ev.read_text(encoding="utf-8").replace("ISA-2026c", "NONEXISTENT-2099", 1)
            ev.write_text(text, encoding="utf-8")
            ok, _, errors = ve.validate_public_evidence(d)
            self.assertFalse(ok)
            self.assertTrue(any("missing source_id 'NONEXISTENT-2099'" in e for e in errors), errors)

    def test_nc2_duplicate_case_id_fails(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            d = self._copy_data(td)
            ev = d / "comparative_institutional_evidence.csv"
            lines = ev.read_text(encoding="utf-8").splitlines()
            lines.append(lines[1])  # duplicate C01
            ev.write_text("\n".join(lines) + "\n", encoding="utf-8")
            ok, _, errors = ve.validate_public_evidence(d)
            self.assertFalse(ok)
            self.assertTrue(any("duplicate case_id 'C01'" in e for e in errors), errors)

    def test_nc3_duplicate_source_id_fails(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            d = self._copy_data(td)
            sm = d / "source_manifest.csv"
            lines = sm.read_text(encoding="utf-8").splitlines()
            lines.append(lines[1])
            sm.write_text("\n".join(lines) + "\n", encoding="utf-8")
            ok, _, errors = ve.validate_public_evidence(d)
            self.assertFalse(ok)
            self.assertTrue(any("duplicate source_id" in e for e in errors), errors)

    def test_nc4_malformed_csv_row_fails(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            d = self._copy_data(td)
            ev = d / "comparative_institutional_evidence.csv"
            with ev.open("a", encoding="utf-8") as fh:
                fh.write("C99,Broken,observed_statutory,Japan\n")
            ok, _, errors = ve.validate_public_evidence(d)
            self.assertFalse(ok)
            self.assertTrue(any("Malformed row" in e for e in errors), errors)

    def test_nc5_invalid_evidence_status_fails(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            d = self._copy_data(td)
            ev = d / "comparative_institutional_evidence.csv"
            text = ev.read_text(encoding="utf-8").replace("proposed_untested", "proven_empirical", 1)
            ev.write_text(text, encoding="utf-8")
            ok, _, errors = ve.validate_public_evidence(d)
            self.assertFalse(ok)
            self.assertTrue(any("invalid evidence_status 'proven_empirical'" in e for e in errors), errors)

    def test_nc6_observed_row_without_source_fails(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            d = self._copy_data(td)
            ev = d / "comparative_institutional_evidence.csv"
            with ev.open("r", encoding="utf-8", newline="") as fh:
                rows = list(csv.reader(fh))
            sid_idx = rows[0].index("source_ids")
            rows[1][sid_idx] = ""
            with ev.open("w", encoding="utf-8", newline="") as fh:
                csv.writer(fh).writerows(rows)
            ok, _, errors = ve.validate_public_evidence(d)
            self.assertFalse(ok)
            self.assertTrue(any("observed case must link at least one source_id" in e for e in errors), errors)

    def test_nc7_proposed_row_claiming_efficacy_fails(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            d = self._copy_data(td)
            ev = d / "comparative_institutional_evidence.csv"
            with ev.open("r", encoding="utf-8", newline="") as fh:
                rows = list(csv.reader(fh))
            lim_idx = rows[0].index("uncertainty_and_limits")
            prop_idx = next(i for i, r in enumerate(rows[1:], 1) if r[rows[0].index("evidence_status")] == "proposed_untested")
            rows[prop_idx][lim_idx] = "Empirical efficacy confirmed in field rollout."
            with ev.open("w", encoding="utf-8", newline="") as fh:
                csv.writer(fh).writerows(rows)
            ok, _, errors = ve.validate_public_evidence(d)
            self.assertFalse(ok)
            self.assertTrue(any("proposed_untested row must explicitly state" in e for e in errors), errors)

    def test_nc8_forbidden_acronym_expansion_fails(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            d = self._copy_data(td)
            ev = d / "comparative_institutional_evidence.csv"
            with ev.open("r", encoding="utf-8", newline="") as fh:
                rows = list(csv.reader(fh))
            name_idx = rows[0].index("case_or_institution")
            rows[-1][name_idx] = "Skill-Portability, Accountability Framework"
            with ev.open("w", encoding="utf-8", newline="") as fh:
                csv.writer(fh).writerows(rows)
            ok, _, errors = ve.validate_public_evidence(d)
            self.assertFalse(ok)
            self.assertTrue(any("forbidden phrase" in e for e in errors), errors)


if __name__ == "__main__":
    unittest.main()
