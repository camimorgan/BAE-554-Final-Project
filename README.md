# BAE 554 Final Project: Chocolate Chip Cookie Batch Planner

This repository contains a Hermes skill for scaling a 36-cookie chocolate chip cookie recipe to a requested yield or batch multiplier. The topic has instructor approval for this project.

- [Skill instructions and base recipe](skill/SKILL.md)
- [Ingredient scaling script](skill/scripts/scale_recipe.py)

To check the scaling calculation locally, run from the repository root:

```bash
python skill/scripts/scale_recipe.py --cookies 18
python skill/scripts/scale_recipe.py --multiplier 1.5
```

The project report, agent evaluation, sanitized configuration, and saved traces are still being prepared. This commit is not the final submission.
