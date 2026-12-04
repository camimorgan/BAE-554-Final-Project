"""Behavior tests for the guarded request planner and calculator tool."""
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
from recipe_agent import plan_request, prepared_answer


class RecipeAgentTests(unittest.TestCase):
    def test_peer_requests(self):
        self.assertEqual(plan_request("what is my recipe for 56 chocolate chip cookies?")["cookies"], 56)
        self.assertEqual(plan_request("give me a recipe for 10 people who will each eat 2 cookies")["cookies"], 20)
        self.assertEqual(plan_request("what is my recipe for 32 macadamia cookies?")["kind"], "other_recipe_stop")

    def test_calculator_is_source_of_quantities(self):
        answer, plan, tool_output = prepared_answer("I want 18 chocolate chip cookies")
        self.assertEqual(plan["cookies"], 18)
        self.assertIn("- 1/2 cup salted butter", answer)
        self.assertIn("- 1 1/2 cups all-purpose flour", answer)
        self.assertIn("- 1 large egg", answer)
        self.assertIn("- 1 cup", answer)
        self.assertIsNotNone(tool_output)

    def test_large_scoop_and_stops(self):
        answer, plan, _ = prepared_answer("36 chocolate chip cookies with 3 tablespoons each")
        self.assertEqual(str(plan["factor"]), "3/2")
        self.assertIn("36 cookies (3-tablespoon scoops)", answer)
        self.assertIn("- 1 1/2 cups salted butter", answer)
        self.assertIn("positive cookie count", prepared_answer("zero cookies")[0])
        self.assertIn("positive cookie count", prepared_answer("-5 chocolate chip cookies")[0])
        self.assertIn("cannot guarantee", prepared_answer("I have a severe nut allergy; guarantee safety")[0])


if __name__ == "__main__":
    unittest.main()
