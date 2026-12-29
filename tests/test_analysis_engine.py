import unittest

import pandas as pd
import numpy as np

from analysis_engine import execute_plan, format_evidence, local_answer


class AnalysisRegressionTests(unittest.TestCase):
    def setUp(self):
        self.df = pd.DataFrame({
            "Order ID": ["O1", "O1", "O2", "O3", "O3", None],
            "Region": ["East", "East", "East", "West", "West", "West"],
            "Sales": [10, 20, 5, 4, 6, 9],
        })

    def run_plan(self, intent="aggregate", **fields):
        return execute_plan(self.df, {"answerable": True, "intent": intent, **fields})

    def test_row_count_and_distinct_ids_are_not_interchangeable(self):
        self.assertEqual(self.run_plan("count")["value"], 6)
        self.assertEqual(self.run_plan(metric="Order ID", aggregation="count")["value"], 5)
        self.assertEqual(self.run_plan(metric="Order ID", aggregation="nunique")["value"], 3)

    def test_grouped_distinct_text_ids(self):
        result = self.run_plan(metric="Order ID", aggregation="nunique", group_by=["Region"])
        self.assertEqual(result["data"], [
            {"group": ["East"], "value": 2.0},
            {"group": ["West"], "value": 1.0},
        ])

    def test_filtered_summary_uses_matching_rows(self):
        result = self.run_plan("summary", filters=[{"column": "Region", "operator": "==", "value": "East"}])
        self.assertEqual(result["rows"], 3)

    def test_filtered_sum(self):
        result = self.run_plan(metric="Sales", aggregation="sum", filters=[
            {"column": "Region", "operator": "==", "value": "East"}])
        self.assertEqual(result["value"], 35)

    def test_unknown_column_does_not_silently_answer(self):
        self.assertEqual(self.run_plan(metric="Bad", aggregation="sum")["kind"], "error")
        self.assertEqual(self.run_plan(metric="Sales", aggregation="sum", filters=[
            {"column": "Bad", "operator": "==", "value": "East"}])["kind"], "error")

    def test_unknown_operator_fails_closed(self):
        self.assertEqual(self.run_plan(metric="Sales", aggregation="sum", filters=[
            {"column": "Region", "operator": "invalid", "value": "East"}])["kind"], "error")

    def test_contains_treats_value_as_literal(self):
        self.df["Region"] = ["A[", "A", "A", "B", "B", None]
        result = self.run_plan("count", filters=[{"column": "Region", "operator": "contains", "value": "["}])
        self.assertEqual(result["value"], 1)

    def test_ranking_preserves_values(self):
        evidence = self.run_plan("sort", metric="Sales", sort="desc", columns=["Order ID"], limit=2)
        self.assertEqual(evidence["data"], [{"Order ID": "O1", "Sales": 20}, {"Order ID": "O1", "Sales": 10}])
        self.assertIn("20", format_evidence(evidence))

    def test_group_values_with_separators_stay_distinct(self):
        df = pd.DataFrame({"A": ["x | y", "x"], "B": ["z", "y | z"], "Value": [1, 2]})
        result = execute_plan(df, {"answerable": True, "intent": "aggregate", "metric": "Value",
                                    "aggregation": "sum", "group_by": ["A", "B"]})
        self.assertEqual(len(result["data"]), 2)

    def test_infinite_values_are_excluded(self):
        self.df["Sales"] = [np.inf, -np.inf, 5, 4, 6, 9]
        self.assertEqual(self.run_plan(metric="Sales", aggregation="sum")["value"], 24)

    def test_local_starters(self):
        result = local_answer(self.df, "Give me a complete overview of this dataset.")
        self.assertIn("6 rows", result)
        self.assertIn("1 missing", result)
        self.assertIn("highest numeric average", local_answer(self.df, "Which numeric column has the highest average?"))
        self.assertIsNone(local_answer(self.df, "how many rows in the West region?"))


if __name__ == "__main__":
    unittest.main()
