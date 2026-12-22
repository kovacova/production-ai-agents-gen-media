"""Prompts for two double-exposure styles. christmas_styles.py draws them."""

import sys  # noqa: E402
from pathlib import Path  # noqa: E402

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "pipeline"))  # hw3_run

import nose_test

STYLES = {"d01": ("double-exposure-child", "", ""), "d02": ("double-exposure-pip", "", "")}
PIP = ("Pip, a small white ghost bunny with no arms and no legs, long ears, and a small pointed snout ending in a "
       "tiny pink tip, seen in three-quarter side profile, exactly like the reference image")
FOREST = ("a magical Christmas forest at night, with snow-covered pines, warm twinkling fairy light"
          "s, glowing lanterns, gently falling snow and a starry sky")
SPACE = "Generous empty white space above for a greeting, no text"


def prompt(style: str, order: dict) -> str:
    # The child sentence is the same as in every other test: "A small 4-year-old child with ... clearly visible."
    child = nose_test.prompt(style, order).removeprefix(". ").split(" Floating beside")[0]
    if style == "d01":
        return (f"Double exposure artwork on a clean white background. {child} The child's silhouette is filled with "
                f"{FOREST}. Glowing among the trees is {PIP}. "
                f"The edges of the forest fade into the clean white background. {SPACE}.")
    return (f"Double exposure artwork on a clean white background: a large silhouette of {PIP}. The silhouette is "
            f"filled with {FOREST}. Inside the forest: {child} "
            f"The edges fade into the clean white background. {SPACE}.")
