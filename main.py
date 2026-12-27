#!/usr/bin/env python3
"""One-line pancake recipe: score candidates, write the untied winner.

Benchmark (from the brief): a complete, cookable one-sentence recipe with
flour/liquid ratio in grams, named leavening, egg/fat/sugar/salt, rest in
minutes, pan heat, per-side timing, a bubble flip cue, and one memorable
trick; at least 6 quantified specifics, dense within the 200-char cap.
"""
import os
import re

CAP = 200

# (recipe, trick distinctiveness 0-5, fluency 0-5) -- all original lines.
CANDIDATES = [
    # Whipped white folded in after the rest (so it cannot deflate) plus
    # brown butter: height and flavour in one move.
    ("Mix 200g flour (4:5), 250ml buttermilk, 10g baking powder, 3g soda, "
     "25g sugar, 3g salt, 1 yolk, 30g brown butter; rest 10min, fold whipped "
     "white, fry 60ml at 175°C till bubbles pop, 2min, flip 1min.", 5, 5),
    # Lemon zest and brown butter, but no soda/acid pair and no stated ratio.
    ("Mix 200g flour, 10g baking powder, 25g sugar, 3g salt with 250ml "
     "buttermilk, 1 egg, 30g brown butter and lemon zest; rest 10min, fry "
     "60ml scoops at 175C till bubbles pop, 2min, flip for 1min.", 3, 4),
    # Lid-steaming for height, but no stated ratio and plainer fat.
    ("Mix 200g flour, 10g baking powder, 3g soda, 25g sugar, 3g salt, then "
     "250ml buttermilk, 1 egg, 30g butter; rest 10min, fry 60ml at 175C "
     "under a lid 30sec, flip when bubbles pop, 2min then 1min.", 4, 4),
    # Soda-water splash last; no acid leavening pair, no stated ratio.
    ("Mix 190g flour, 10g baking powder, 25g sugar, 3g salt, 200ml milk, "
     "1 egg, 30g butter; rest 10min, splash in 50ml soda water, fry 60ml "
     "at 175C till bubbles pop, 2min, flip 1min.", 4, 4),
    # Ricotta for tenderness; vaguer heat, no portion size.
    ("Whisk 180g flour, 10g baking powder, 25g sugar, 3g salt, 150g ricotta, "
     "180ml milk, 1 egg, 20g butter; rest 10min, fry on medium heat till "
     "bubbles pop, 2min, flip 1min.", 4, 3),
    # Cornstarch swap for a tender crumb; no soda, no stated ratio.
    ("Mix 170g flour, 30g cornstarch, 10g baking powder, 25g sugar, 3g salt, "
     "250ml buttermilk, 1 egg, 30g butter; rest 10min, fry 60ml at 175C "
     "till bubbles pop, 2min, flip 1min.", 4, 4),
    # Malted milk powder; no acid pair, no portion, longer rest.
    ("Mix 200g flour, 20g malted milk powder, 10g baking powder, 20g sugar, "
     "3g salt, 250ml milk, 1 egg, 30g butter; rest 15min, fry at 175C till "
     "bubbles pop, 2min, flip 1min.", 3, 4),
    # Mayonnaise instead of butter; no soda, no stated ratio.
    ("Mix 200g flour, 10g baking powder, 25g sugar, 3g salt, 250ml "
     "buttermilk, 1 egg, 40g mayonnaise; rest 10min, fry 60ml at 175C till "
     "bubbles pop, 2min, flip 1min.", 4, 3),
]

CHECKS = [
    ("stated ratio", lambda t: bool(re.search(r"\(\d+:\d+\)", t))),
    ("flour grams", lambda t: bool(re.search(r"\d+g flour", t))),
    ("liquid ml", lambda t: bool(re.search(r"\d+ml (buttermilk|milk)", t))),
    ("baking powder", lambda t: "baking powder" in t),
    ("soda + acid", lambda t: "soda," in t and "buttermilk" in t),
    ("egg", lambda t: bool(re.search(r"1 (egg|yolk)", t))),
    ("fat grams", lambda t: bool(re.search(r"\d+g (brown )?butter", t))),
    ("sugar grams", lambda t: bool(re.search(r"\d+g sugar", t))),
    ("salt grams", lambda t: bool(re.search(r"\d+g salt", t))),
    ("rest minutes", lambda t: bool(re.search(r"rest \d+min", t))),
    ("pan heat", lambda t: bool(re.search(r"\d+°?C", t))),
    ("bubble flip cue", lambda t: "bubbles pop" in t),
    ("per-side timing", lambda t: bool(re.search(r"\dmin, flip", t))),
    ("portion ml", lambda t: bool(re.search(r"fry \d+ml", t))),
]


def specifics(text):
    """Count quantified specifics: every number carrying a unit or ratio."""
    return re.findall(r"\d+(?::\d+)?(?:g|ml|min|sec|°C|C)?", text)


def completeness(text):
    return {name: bool(fn(text)) for name, fn in CHECKS}


def ratio_matches(text):
    """The stated ratio must be the flour:liquid amounts, reduced.

    A decorative "(4:5)" that disagrees with the grams/millilitres in the
    same line would mislead a cook scaling the recipe, so verify the
    arithmetic instead of trusting the parenthesis: 200g flour to 250ml
    buttermilk reduces by their gcd (50) to exactly 4:5.
    """
    from math import gcd

    stated = re.search(r"(\d+)g flour \((\d+):(\d+)\), (\d+)ml", text)
    if not stated:
        return False
    flour, left, right, liquid = (int(g) for g in stated.groups())
    step = gcd(flour, liquid)
    return (flour // step, liquid // step) == (left, right)


def main():
    rows = []
    for i, (text, trick, fluency) in enumerate(CANDIDATES, 1):
        # Gate assertions for every candidate, winner or not.
        assert 1 <= len(text) <= CAP, (i, len(text))
        assert "\n" not in text
        assert text.count(".") == 1 and text.endswith("."), text  # one sentence
        spec = specifics(text)
        checks = completeness(text)
        pass1 = sum(checks.values()) * 10 + min(len(spec), 14)
        pass2 = pass1 + trick * 4 + fluency * 2
        rows.append((i, text, spec, checks, trick, fluency, pass1, pass2))
        missed = [n for n, ok in checks.items() if not ok]
        print(f"#{i} chars={len(text)} specifics={len(spec)} {spec} "
              f"checks={sum(checks.values())}/{len(CHECKS)} missed={missed} "
              f"trick={trick} fluency={fluency} pass1={pass1} pass2={pass2}")

    # Two passes must agree on an untied winner.
    for label, idx in (("pass1 completeness", 6), ("pass2 +trick/fluency", 7)):
        ranked = sorted(rows, key=lambda r: r[idx], reverse=True)
        assert ranked[0][idx] > ranked[1][idx], (label, "tie at top")
        print(f"{label}: winner #{ranked[0][0]} ({ranked[0][idx]}) "
              f"over #{ranked[1][0]} ({ranked[1][idx]})")

    winner = max(rows, key=lambda r: r[7])
    text = winner[1]
    assert 170 <= len(text) <= 198, len(text)
    assert len(winner[2]) >= 6, winner[2]
    assert all(winner[3].values()), winner[3]
    # The trick must survive in the winning line, not just in its score:
    # whipped white folded in after the rest is what lifts these pancakes.
    assert "fold whipped white" in text, text
    assert ratio_matches(text), text
    print(f"WINNER #{winner[0]} chars={len(text)} specifics={len(winner[2])} "
          f"ratio_verified={ratio_matches(text)}")
    print(text)

    os.makedirs("/output", exist_ok=True)
    with open("/output/entry.txt", "w", encoding="utf-8") as f:
        f.write(text)


if __name__ == "__main__":
    main()
