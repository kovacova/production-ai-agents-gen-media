"""A second, focused eval pass that looks only at Pip: ears, arms, legs, size and which way he faces.

    uv run python <path to this repo>/homework/homework-3/evals/pip_check.py runs/final-200

The general eval (eval_pip.py) answered "two ears" for every picture, even for one with three.
Asking one narrow question at a time, and making the judge describe each ear before counting,
is harsher. Results are cached in runs/eval/pip-check.jsonl. Cost: about $0.02 for 200 pictures.
"""

import asyncio
import hashlib
import json
import sys
from pathlib import Path

from pydantic import BaseModel, Field
from pydantic_ai import Agent, BinaryContent, PromptedOutput

import eval_pip

VERSION = "pip-check-v1"
OUT = eval_pip.OUT / "pip-check.jsonl"


class PipCheck(BaseModel):
    ears_described: str = Field(description="Describe every ear-like shape on Pip's head, one by one, "
                                "with where it attaches (left, right, top, side, back).")
    ear_count: int = Field(description="The number of ears you just described.")
    has_arms_or_flaps: bool = Field(description="Pip has any arm, hand, paw, flipper or stubby flap sticking out of his body.")
    has_legs_or_feet: bool = Field(description="Pip has any leg, foot or paw under his body.")
    pip_height_vs_child: str = Field(description="Pip's height compared with the child's: 'much smaller', "
                                     "'about half', 'about the same' or 'taller'.")
    facing: str = Field(description="'profile' if one eye is visible, 'front' if both eyes look at the viewer.")
    notes: str = Field(description="One short sentence on anything odd about Pip, or 'clean'.")


INSTRUCTIONS = (
    "You check ONE character, Pip, in a children's illustration. The FIRST image is Pip's reference: a "
    "small white bedsheet ghost with a bunny head, exactly TWO long upright ears, no arms, no legs. The "
    "SECOND image is the illustration. Ignore the child and the background. Look at Pip very closely and be "
    "harsh: extra ears, a third ear sticking out sideways, little arms or flaps, and a Pip as big as the "
    "child are common mistakes. Describe each ear before you count them."
)


def agent() -> Agent:
    base = eval_pip.judge()
    response_format = {"type": "json_schema", "json_schema": {"name": "pip", "schema": PipCheck.model_json_schema()}}
    return Agent(base.model, output_type=PromptedOutput(PipCheck), instructions=INSTRUCTIONS,
                 model_settings={"temperature": 0, "extra_body": {"response_format": response_format}})


async def main(folders: list[str]) -> None:
    cache = {}
    if OUT.exists():
        cache = {r["key"]: r for r in map(json.loads, OUT.read_text().splitlines())}
    ref, judge, sem = eval_pip.REFERENCE.read_bytes(), agent(), asyncio.Semaphore(16)

    async def one(path: Path) -> None:
        data = path.read_bytes()
        key = hashlib.sha256(data + VERSION.encode()).hexdigest()
        if key in cache:
            return
        async with sem:
            run = await judge.run(["Check Pip.", BinaryContent(data=ref, media_type="image/png"),
                                   BinaryContent(data=data, media_type="image/png")])
        cache[key] = {"key": key, "file": str(path.relative_to(eval_pip.HERE)), **run.output.model_dump(),
                      "tokens_in": run.usage.input_tokens, "tokens_out": run.usage.output_tokens}

    await asyncio.gather(*(one(p) for f in folders for p in sorted((eval_pip.HERE / f).glob("*.png"))))
    OUT.write_text("".join(json.dumps(r) + "\n" for r in cache.values()))
    rows = [r for r in cache.values() if any(r["file"].startswith(f) for f in folders)]
    print(len(rows), "checked;", sum(r["ear_count"] != 2 for r in rows), "not two ears;",
          sum(r["has_arms_or_flaps"] for r in rows), "arms;", sum(r["has_legs_or_feet"] for r in rows), "legs;",
          sum(r["facing"] == "front" for r in rows), "front;",
          sum(r["pip_height_vs_child"] in ("about the same", "taller") for r in rows), "as tall as the child")


if __name__ == "__main__":
    asyncio.run(main(sys.argv[1:] or ["runs/final-200"]))
