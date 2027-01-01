"""Regression checks for the optional comparator, using the synthetic inventory pair."""

from pathlib import Path
import unittest

if __package__:
    from .check_handoff import compare
else:
    from check_handoff import compare


EXAMPLES = Path(__file__).resolve().parents[1] / "Examples"


def example(kind):
    path = EXAMPLES / f"SFS-Inventory-PartialStack-r2-{kind}.md"
    return path.read_text(encoding="utf-8")


class HandoffTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.archive = example("Research")
        cls.handoff = example("DesignInput")
        cls.row = next(line for line in cls.handoff.splitlines() if line.startswith("| F02 |"))

    def rejects(self, before, after):
        self.assertIn(before, self.handoff)
        with self.assertRaises(ValueError):
            compare(self.archive, self.handoff.replace(before, after))

    def test_synthetic_pair(self):
        result = compare(self.archive, self.handoff)
        self.assertIn("Inventory-PartialStack r2", result)
        self.assertIn("2 Essential, 0 Experiment, 0 Later, 0 Excluded", result)

    def test_legacy_archive_fourth_column_and_source_ids(self):
        archive = self.archive.replace("| Disposition |", "| Change from r1 |")
        archive = archive.replace("**Study** · Inventory-PartialStack · r2",
                                  "**System Feature Specification · Inventory-PartialStack · r2 · unknown**")
        compare(archive + "\nA04 G02 P01 RQ03 S01 T04 CD03\n", self.handoff)

    def test_ambiguous_archive_or_invented_decision(self):
        with self.assertRaises(ValueError):
            compare("**Study** · Other · r2\n" + self.archive, self.handoff)
        with self.assertRaises(ValueError):
            compare(self.archive, self.handoff + "\nD99\n")

    def test_disconnected_or_empty_feature(self):
        self.rejects(self.row, "\n" + self.row)
        self.rejects(self.row, "| F02 | Explain the result | Essential | |")

    def test_identity_and_status(self):
        for old, new in [
            ("Inventory-PartialStack", "Different-Study"), ("r2", "r3"),
            ("**APPROVED FOR DESIGN INPUT**", "**DRAFT**"),
            ("**APPROVED FOR DESIGN INPUT**", "> **APPROVED FOR DESIGN INPUT**"),
            ("Synthetic rehearsal only.", ""),
        ]:
            with self.subTest(old=old, new=new):
                self.rejects(old, new)
        draft = self.archive.replace("APPROVED FOR DESIGN INPUT", "DRAFT")
        with self.assertRaises(ValueError):
            compare(draft, self.handoff)

    def test_register_corruption(self):
        for replacement in [
            "", self.row + "\n" + self.row, self.row.replace("F02", "**F02**"),
            self.row.replace("F02", "F03"), self.row.replace("Explain", "Hide"),
            self.row.replace("Essential", "Later"), self.row.replace("Essential", "Unknown"),
            self.row + "\n" + self.row.replace("F02", "F03"),
            self.row + "\n\n" + self.row.replace("F02", "F03"),
        ]:
            with self.subTest(replacement=replacement):
                self.rejects(self.row, replacement)

    def test_labels(self):
        self.rejects("C01", "C010")
        self.rejects("D1", "AD1")

    def test_sections_and_prompts(self):
        self.rejects("## 3. Approved requirements", "## 2. System purpose")
        self.rejects("## 10. Approval record", "")
        for extra in [
            "## 11. References", "### 7. Research record", "### Marketplace comparison",
            "### Designer intake prompt", "> Start designing this feature.",
            "Begin full system design for the attached document.",
        ]:
            with self.subTest(extra=extra):
                with self.assertRaises(ValueError):
                    compare(self.archive, self.handoff + "\n" + extra + "\n")

    def test_wording_requires_separate_semantic_review(self):
        # Preserving all labels cannot prove fidelity to the underlying decision.
        compare(self.archive, self.handoff.replace("must confirm again", "may skip confirmation"))


if __name__ == "__main__":
    unittest.main()
