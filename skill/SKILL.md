---
name: chocolate-chip-cookies
description: Give the 36-cookie chocolate chip cookie recipe, scale its ingredients for a requested yield or multiplier, and help with baking questions.
metadata:
  hermes:
    tags: [baking, cookies, recipe]
---

# Chocolate Chip Cookies

## When to Use

Use when someone wants to bake these chocolate chip cookies, adjust the batch size, troubleshoot the dough, or substitute an ingredient.

Do not use for unrelated recipes or general nutrition advice.

## Procedure

1. Use the base recipe below when the user gives no batch size. Do not require a question before giving the default recipe.
2. For a requested cookie count, calculate `scale factor = requested cookies / 36`. For a requested multiplier, use that multiplier directly. Multiply every ingredient quantity by the factor, including leaveners, salt, vanilla, and chocolate chips. State the resulting approximate yield and keep the 2-tablespoon, 40–45 g scoop size unless the user requests another size.
3. Show usable measurements. Keep exact fractional quantities when practical; give teaspoons or tablespoons for small volumes. For a fractional egg, explain how to beat an egg and measure the needed fraction instead of rounding to a whole egg. If a requested yield cannot divide evenly into whole scoops, describe the yield as approximate.
4. Scale ingredients, not oven temperature or the 8–10 minute baking time for the same scoop size. Bake in batches if necessary. Baking time may change if the user changes cookie size; use the visual doneness cue.
5. Give the ingredient list followed by numbered baking steps when providing a full recipe. Include oven temperature, baking time, and the barely-browning cue. For substitutions, state the likely effect on flavor or texture. If dietary suitability depends on a product, ask the user to check its label.

For batch scaling, run `python3 scripts/scale_recipe.py --cookies 18` for a requested yield or `python3 scripts/scale_recipe.py --multiplier 1.5` for a multiplier, from this skill's folder. The script uses only Python's standard library and prints the scaled ingredients and baking reminder. Use its amounts in the response; include the full baking steps above when the user asks for the full recipe. If Python is unavailable, apply the same calculation manually.

This skill and its calculator already exist. For a cookie request, read this skill if needed, run the calculator when scaling, and answer the user directly. Do not create or edit a skill, recipe file, or other persistent artifact to answer a baking question.

## Stop and ask a person when

- The requested yield or multiplier is missing, ambiguous, zero, or negative. Ask for a positive number before scaling.
- The user reports an allergy or dietary restriction and asks whether a substitution is safe. Ask them to check the specific ingredient labels and consult an appropriate qualified person when needed; do not claim safety from the recipe alone.

## Base recipe (about 36 cookies)

Each cookie uses approximately 2 tablespoons of dough and weighs about 40–45 g before baking.

### Equipment

Measuring cups and spoons, a mixer (stand or hand), spatula, cookie scoop, baking sheets, parchment paper or silicone baking mats, and a cooling rack. Three baking sheets are convenient but not required.

### Ingredients

- 1 cup salted butter, softened to room temperature
- 1 cup granulated sugar
- 1 cup packed light brown sugar
- 2 teaspoons pure vanilla extract
- 2 large eggs
- 3 cups all-purpose flour
- 1 teaspoon baking soda
- 1/2 teaspoon baking powder
- 1 teaspoon fine sea salt
- 2 cups (12 oz) semisweet chocolate chips

### Instructions

1. Preheat the oven to 375°F (190°C). Line baking sheets with parchment paper or silicone baking mats.
2. In a medium bowl, mix the flour, baking soda, baking powder, and salt. Set aside.
3. Cream the softened butter, brown sugar, and granulated sugar on medium-high speed for 1 minute.
4. Add the eggs and vanilla. Beat on medium-high speed for another 1 minute, until light and fluffy.
5. Add the dry ingredients and mix on medium speed until just incorporated.
6. Stir in the chocolate chips until evenly distributed.
7. Scoop 2–3 tablespoons of dough per cookie and place the dough balls evenly spaced on the prepared baking sheets. A 2-tablespoon scoop should make dough balls weighing about 40–45 g.
8. Bake for approximately 8–10 minutes, until the cookies are just barely starting to brown.
9. Let the cookies rest on the baking sheet for 5 minutes, then transfer them to a cooling rack.

## Verification

For a scaled recipe, check the factor and every ingredient against the 36-cookie base recipe. Check that the stated yield matches the factor at the stated scoop size, and that the response includes 375°F (190°C), approximately 8–10 minutes, and the barely-browning doneness cue.
