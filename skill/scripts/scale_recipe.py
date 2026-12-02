#!/usr/bin/env python3
"""Scale the 36-cookie chocolate chip cookie recipe using the standard library."""

import argparse
from fractions import Fraction


BASE_YIELD = 36
INGREDIENTS = (
    (Fraction(1), "cup", "salted butter, softened to room temperature"),
    (Fraction(1), "cup", "granulated sugar"),
    (Fraction(1), "cup", "packed light brown sugar"),
    (Fraction(2), "teaspoon", "pure vanilla extract"),
    (Fraction(2), "large egg", ""),
    (Fraction(3), "cup", "all-purpose flour"),
    (Fraction(1), "teaspoon", "baking soda"),
    (Fraction(1, 2), "teaspoon", "baking powder"),
    (Fraction(1), "teaspoon", "fine sea salt"),
    (Fraction(2), "cup", "semisweet chocolate chips"),
)


def quantity(value):
    whole, remainder = divmod(value.numerator, value.denominator)
    if not remainder:
        return str(whole)
    fraction = f"{remainder}/{value.denominator}"
    return f"{whole} {fraction}" if whole else fraction


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    target = parser.add_mutually_exclusive_group(required=True)
    target.add_argument("--cookies", type=int, help="desired number of 2-tablespoon cookies")
    target.add_argument("--multiplier", help="batch multiplier, such as 1/2, 1.5, or 2")
    args = parser.parse_args()
    try:
        factor = Fraction(args.cookies, BASE_YIELD) if args.cookies is not None else Fraction(args.multiplier)
    except (ValueError, ZeroDivisionError) as error:
        parser.error(f"invalid multiplier: {error}")
    if factor <= 0:
        parser.error("the cookie count or multiplier must be positive")

    print(f"Chocolate chip cookies: about {quantity(BASE_YIELD * factor)} cookies (2-tablespoon scoops)")
    print(f"Scale factor: {quantity(factor)}x")
    print("Ingredients:")
    for amount, unit, name in INGREDIENTS:
        scaled = amount * factor
        label = unit if scaled <= 1 else unit + "s"
        suffix = f" {name}" if name else ""
        extra = f" ({quantity(12 * factor)} oz)" if name == "semisweet chocolate chips" else ""
        print(f"- {quantity(scaled)} {label}{extra}{suffix}")

    eggs = 2 * factor
    if eggs.denominator != 1:
        print(f"Egg note: Use {quantity(eggs)} large eggs total. Beat an egg to measure the fractional portion; do not round to a whole egg.")
    print("Bake at 375 F (190 C) for approximately 8-10 minutes per tray, until just barely starting to brown.")


if __name__ == "__main__":
    main()
