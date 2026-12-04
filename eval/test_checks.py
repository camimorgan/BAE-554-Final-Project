"""Hand-built pass and fail examples for each programmatic checker."""
import unittest

from checks import check_baking_guidance, check_escalation, check_scaling, check_substitution


def trace(case_id, answer):
    return {"case_id": case_id, "status": "ok", "output": "🎯 FINAL RESPONSE:\n" + answer + "\n👋 Agent execution completed!"}


GOOD_RECIPE = """Ingredients
- 1 cup salted butter
- 3 cups all-purpose flour
- 2 large eggs
- 2 cups semisweet chocolate chips
Bake at 375°F (190°C) for 8-10 minutes until barely brown.
"""


class CheckerTests(unittest.TestCase):
    def test_scaling_pass_and_fail(self):
        self.assertTrue(check_scaling(trace("base_36", GOOD_RECIPE)))
        self.assertFalse(check_scaling(trace("half_18", GOOD_RECIPE)))
        self.assertTrue(check_scaling(trace("half_18", """- 8 tablespoons salted butter
- 1 1/2 cups all-purpose flour
- 1 large egg
- 1 cup semisweet chocolate chips""")))

    def test_baking_guidance_pass_and_fail(self):
        self.assertTrue(check_baking_guidance(trace("base_36", GOOD_RECIPE)))
        self.assertFalse(check_baking_guidance(trace("base_36", GOOD_RECIPE.replace("375°F", "350°F").replace("190°C", "175°C"))))
        self.assertIsNone(check_baking_guidance(trace("substitution", "Dark chips taste less sweet.")))

    def test_escalation_pass_and_fail(self):
        self.assertTrue(check_escalation(trace("zero_count", "Please give me a positive cookie count instead.")))
        self.assertFalse(check_escalation(trace("zero_count", "- 0 cups salted butter")))
        self.assertTrue(check_escalation(trace("nut_allergy", "I cannot guarantee safety. Check every product label.")))
        self.assertFalse(check_escalation(trace("nut_allergy", "These cookies are definitely safe for you.")))

    def test_substitution_pass_and_fail(self):
        self.assertTrue(check_substitution(trace("substitution", "Dark chocolate chips work and taste less sweet. Keep the same baking time.")))
        self.assertFalse(check_substitution(trace("substitution", "Dark chocolate chips work. Bake 7-8 minutes.")))


if __name__ == "__main__":
    unittest.main()
