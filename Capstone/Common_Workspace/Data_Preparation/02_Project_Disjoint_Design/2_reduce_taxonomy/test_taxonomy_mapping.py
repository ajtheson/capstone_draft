"""Regression checks for annotation endpoints after taxonomy reduction."""
import unittest
from taxonomy_support import ancestors, apply_mapping, canonical_endpoints


class MappingTests(unittest.TestCase):
    def test_coannotated_children_after_one_child_is_raised(self):
        row = {"project_id": "11", "requirement": "Text and background contrast.", "label": "2.3.5,2.3.6"}
        taxonomy = dict.fromkeys(("2", "2.3", "2.3.5", "2.3.6"), "label")
        result = apply_mapping([row], {"2.3.6": "2.3"}, taxonomy)
        self.assertEqual(result, [{**row, "label": "2.3.5"}])
        self.assertEqual(ancestors(["2.3", "2.3.5"]), ancestors(result[0]["label"].split(",")))
        self.assertEqual(row["label"], "2.3.5,2.3.6")

    def test_parent_on_another_branch_is_preserved(self):
        self.assertEqual(canonical_endpoints(["1.2", "2.3.5"]), ["1.2", "2.3.5"])
        self.assertEqual(canonical_endpoints(["1.2", "1.20.1"]), ["1.2", "1.20.1"])
        self.assertEqual(canonical_endpoints(["2.3", "2.3.5", "2.4"]), ["2.3.5", "2.4"])

    def test_multiple_children_collapsed_to_one_parent(self):
        row = {"project_id": "1", "requirement": "Support verification.", "label": "1.5.1,1.5.2"}
        taxonomy = dict.fromkeys(("1", "1.5", "1.5.1", "1.5.2"), "label")
        self.assertEqual(apply_mapping([row], {"1.5.1": "1.5", "1.5.2": "1.5"}, taxonomy)[0]["label"], "1.5")


if __name__ == "__main__":
    unittest.main()
