import copy
import json
import subprocess
import sys
import unittest
from pathlib import Path

from ado.core import plan
from ado.__main__ import unique_object

FIXTURE = Path(__file__).resolve().parents[1] / "examples/synthetic.json"


class PlanTests(unittest.TestCase):
    def setUp(self):
        self.data = json.loads(FIXTURE.read_text(encoding="utf-8"))

    def test_demo(self):
        result = plan(self.data)
        self.assertEqual(result["next_candidate"], "study-scheduling")
        self.assertEqual(result["reported_pareto"], ["G1", "G2"])
        self.assertEqual(result["incomparable_measurements"], ["missing", "other"])
        self.assertEqual(result["gaps"]["latency"], 10)
        self.assertIsNone(result["gaps"]["transfer"])
        self.assertEqual(len(result["unexplored"]), 8)
        self.assertEqual(result["authority"], "PROPOSAL_ONLY")

    def test_no_mutation(self):
        before = copy.deepcopy(self.data)
        self.assertEqual(plan(self.data), plan(self.data))
        self.assertEqual(before, self.data)

    def test_zero_budget(self):
        self.data["budget"] = 0
        self.assertIsNone(plan(self.data)["next_candidate"])

    def test_unapproved_and_over_budget(self):
        reasons = {x["id"]: x["reason"] for x in plan(self.data)["excluded_candidates"]}
        self.assertEqual(reasons, {"unapproved": "UNAPPROVED", "too-expensive": "OVER_BUDGET"})

    def test_stale_candidate(self):
        self.data["candidates"][0]["architecture"] = "old"
        self.assertEqual(plan(self.data)["next_candidate"], "study-adaptive")

    def test_nonpositive(self):
        c = self.data["candidates"][0]
        c.update(gain=0, information=0, novelty=0, risk=1)
        self.assertEqual(plan(self.data)["next_candidate"], "study-adaptive")

    def test_invalid_inputs(self):
        mutations = [
            lambda d: d.update(budget=-1),
            lambda d: d.update(budget=True),
            lambda d: d.update(schema_version=True),
            lambda d: d["gaps"][0].update(current=float("nan")),
            lambda d: d["gaps"][0].update(direction="other"),
            lambda d: d["candidates"][0].update(cost=0),
            lambda d: d["candidates"][0].update(gain=1.1),
            lambda d: d["candidates"][0].update(approved="yes"),
            lambda d: d["candidates"][0].update(gap="absent"),
            lambda d: d["candidates"][0].update(command="echo forbidden"),
            lambda d: d["coverage"].append(d["coverage"][0]),
            lambda d: d["measurements"][0]["values"].update(cost=float("inf")),
            lambda d: d["measurements"][0]["values"].pop("cost"),
            lambda d: d["objectives"].clear(),
            lambda d: d["domains"].append(d["domains"][0]),
            lambda d: d["gaps"].append(d["gaps"][0]),
        ]
        for mutation in mutations:
            with self.subTest(mutation=mutation):
                d = copy.deepcopy(self.data)
                mutation(d)
                with self.assertRaises(ValueError):
                    plan(d)

    def test_equal_points_are_nondominated(self):
        self.data["measurements"].append(
            {"id":"equal", "manifest":self.data["manifest"],
             "values":{"quality":.8,"cost":4}})
        self.assertEqual(plan(self.data)["reported_pareto"], ["G1","G2","equal"])

    def test_tie_break(self):
        c = copy.deepcopy(self.data["candidates"][0])
        c["id"] = "aaa"
        self.data["candidates"].append(c)
        self.assertEqual(plan(self.data)["next_candidate"], "aaa")

    def test_duplicate_json_key(self):
        with self.assertRaises(ValueError):
            json.loads('{"x":1,"x":2}', object_pairs_hook=unique_object)

    def test_cli(self):
        result = subprocess.run([sys.executable, "-m", "ado", str(FIXTURE)],
                                capture_output=True, text=True, check=True)
        self.assertEqual(json.loads(result.stdout)["authority"], "PROPOSAL_ONLY")


if __name__ == "__main__":
    unittest.main()
