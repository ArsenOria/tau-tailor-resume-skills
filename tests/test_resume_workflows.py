"""Exercise both portable command line entry points with local fixtures."""

import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest


ROOT = Path(__file__).resolve().parents[1]
GAP = ROOT / "skills/jd-keyword-gap/scripts/compare_keywords.py"
AUDIT = ROOT / "skills/resume-bullet-tailor/scripts/verify_resume.py"
EXAMPLES = ROOT / "examples"


def run(script, *args):
    return subprocess.run([sys.executable, "-B", str(script), *map(str, args)],
                          capture_output=True, encoding="utf-8", check=False)


class ResumeWorkflowsTests(unittest.TestCase):
    def assert_report(self, script, left, right, expected):
        process = run(script, EXAMPLES / left, EXAMPLES / right)
        self.assertEqual(process.returncode, 0, process.stderr)
        self.assertEqual(process.stdout, (EXAMPLES / expected).read_text(encoding="utf-8"))
        self.assertEqual(process.stderr, "")

    def reports_from_text(self, script, left, right):
        with tempfile.TemporaryDirectory() as work:
            master = Path(work) / "first.md"
            second = Path(work) / "second.md"
            master.write_text(left, encoding="utf-8")
            second.write_text(right, encoding="utf-8")
            process = run(script, master, second)
        self.assertEqual(process.returncode, 0, process.stderr)
        return process.stdout

    def test_exact_gap(self):
        self.assert_report(GAP, "master-resume.md", "job-description.txt", "keyword-gap.md")

    def test_exact_audit(self):
        self.assert_report(AUDIT, "master-resume.md", "proposed-resume.md", "resume-audit.md")

    def test_gap_respects_token_boundaries_and_negative_or_weak_evidence(self):
        report = self.reports_from_text(
            GAP, "Built a NoSQL store.\nLearning Python.\nNo Tableau experience.\nUsed Tableau daily.\n",
            "Required:\n- SQL\n- Production Python\n- Tableau\n",
        )
        self.assertIn("| SQL | Absent |", report)
        self.assertIn("| Python | Weak | L3 | L2: Learning Python.", report)
        self.assertIn("| Tableau | Covered | L4 | L4: Used Tableau daily.", report)

    def test_gap_alias_and_markup_escaping(self):
        report = self.reports_from_text(
            GAP, "Prepared PowerBI reports | for R&D.\nUsed C++ for pipelines.\n",
            "Preferred: Power BI; C++\n",
        )
        self.assertIn("| Power BI | Covered | L1 | L1: Prepared PowerBI reports &#124; for R&amp;D.", report)
        self.assertIn("| C++ | Covered |", report)

    def test_title_requires_a_role_header(self):
        report = self.reports_from_text(
            GAP, "Summary | Senior Data Analyst\nData Analyst | Opaline | 2024–2026\n",
            "Title: Senior Data Analyst\n",
        )
        self.assertIn("| Senior | Weak | L1 | L1: Summary", report)
        self.assertIn("| Analyst | Covered | L1 | L2: Data Analyst", report)

    def test_compound_requirements_preserve_common_alternatives_and_parallel_terms(self):
        report = self.reports_from_text(
            GAP, "Used SQL and stakeholder management.\nBuilt an R&D dashboard.\n",
            "Required:\n- SQL and stakeholder management\n- Python or R\n",
        )
        self.assertIn("| Required | stakeholder management | Covered |", report)
        self.assertIn("| Required (alternatives) | Python | Absent |", report)
        self.assertIn("| Required (alternatives) | R | Absent |", report)

    def test_employment_changes_and_ambiguous_headers_get_review(self):
        report = self.reports_from_text(
            AUDIT, "Noli Venn\nExperience\nAnalyst | Opaline | 2020–2023\n- Saved 5 hours.\n",
            "Other Venn\nExperience\n- Saved 5 hours.\nAnalyst | Opaline | 2020–2024\n- Saved 5 hours.\n",
        )
        self.assertIn("Other Venn | Review |", report)
        self.assertIn("Experience line needs a role, employer and dates header", report)
        self.assertIn("Employer, role or dates absent as a source header", report)
        self.assertIn("Quantity or unit absent in this scope: 5 hours", report)

    def test_quantities_cannot_move_across_roles_or_claims(self):
        report = self.reports_from_text(
            AUDIT,
            "Analyst | Opaline | 2020–2023\n- Saved 12% processing time.\nReporter | Bluemeadow | 2019–2020\n- Used SQL.\n",
            "Analyst | Opaline | 2020–2023\n- Reduced defects by 12%.\nReporter | Bluemeadow | 2019–2020\n- Saved 12% processing time.\n",
        )
        self.assertIn("Reduced defects by 12%. | Review | Changed claim or metric context", report)
        self.assertIn("Saved 12% processing time. | Review | Quantity or unit absent in this scope: 12%", report)

    def test_case_space_and_order_differences_still_match_within_the_same_role(self):
        report = self.reports_from_text(
            AUDIT,
            "## Experience\n## Analyst | Opaline | 2020–2023\n- Used SQL.\n- Audited 7 reports.\n",
            "Experience\nRole: analyst | OPALINE | 2020–2023\n* Audited 7 reports.\n1. used   SQL.\n",
        )
        self.assertEqual(report.count("| Matched |"), 3)
        self.assertNotIn("| Review |", report)

    def test_input_errors_have_no_traceback(self):
        with tempfile.TemporaryDirectory() as work:
            empty = Path(work) / "empty.txt"
            bad = Path(work) / "bad.txt"
            empty.write_bytes(b"")
            bad.write_bytes(b"\xff")
            for script in (GAP, AUDIT):
                for invalid in (empty, bad, Path(work) / "missing.txt"):
                    with self.subTest(script=script.name, invalid=invalid.name):
                        process = run(script, invalid, EXAMPLES / "job-description.txt")
                        self.assertEqual(process.returncode, 2)
                        self.assertIn("Error:", process.stderr)
                        self.assertNotIn("Traceback", process.stderr)

    def test_each_skill_has_triggers_and_cases(self):
        for skill in ("jd-keyword-gap", "resume-bullet-tailor"):
            evals = ROOT / "tests" / skill / "evals"
            triggers = json.loads((evals / "triggers.json").read_text(encoding="utf-8"))
            self.assertGreaterEqual(len(triggers["should_trigger"]), 3)
            self.assertGreaterEqual(len(triggers["should_not_trigger"]), 3)
            self.assertGreaterEqual(len(list((evals / "cases").glob("*/case.json"))), 2)


if __name__ == "__main__":
    unittest.main()
