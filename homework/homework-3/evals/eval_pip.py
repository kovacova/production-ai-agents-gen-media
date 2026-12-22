"""Pip eval suite: score folders of pictures against a checklist built from our real failures.

The homework's own judge (`review_picture`) gives one PASS/RETRY per picture. That hid what
went wrong: marshmallow Pip, bunny ears on the kids, teens drawn as toddlers, two Pips, fake
signatures, and broken anatomy. This suite scores each failure separately, so preview rounds, styles and models
can be compared criterion by criterion.

    uv run python <path to this repo>/homework/homework-3/evals/eval_pip.py runs/marshmallow-pip runs/hw3-preview-2 runs/styles-1 runs/hw3-flux-1

Folders are relative to homework/homework-3/. Each PNG's name must contain its order ID (k27.png, s05-k27.png).
The order's age and hero gift come from data/kids-200-original.csv, so every round is scored against
the same facts whatever prompt drew it. Pip's reference picture (data/pip-reference.png) is shown to
the judge next to each picture.

Writes runs/eval/results.jsonl (cached by picture and rubric, so reruns are free) and
runs/eval/report.md. Optional: runs/eval/labels.csv with your own yes/no labels
(columns: file, plus any criterion names) adds a judge-vs-human agreement table.
"""

from __future__ import annotations

import asyncio
import csv
import hashlib
import json
import os
import re
import sys
from collections import defaultdict
from pathlib import Path

from pydantic import BaseModel, Field

HERE = Path(__file__).resolve().parents[1]  # the homework-3 folder
COURSE = next(
    (p for p in [*(c for base in HERE.parents
                   for c in (base, base / "production-ai-agents-for-media-generation")), Path.cwd()]
     if (p / "03-batch-media-generation-at-scale").is_dir()),
    Path.cwd(),
)
sys.path.insert(0, str(COURSE / "03-batch-media-generation-at-scale" / "code"))

from pydantic_ai import Agent, BinaryContent, PromptedOutput  # noqa: E402

import module2  # noqa: E402  (reads NEBIUS_API_KEY from Module 2's .env)

RUBRIC_VERSION = "pip-eval-v6"
OUT = HERE / "runs" / "eval"
REFERENCE = Path(os.getenv("PIP_REFERENCE", str(HERE / "data" / "pip-reference.png")))
CONCURRENCY = 4
PRICE = module2.LLMPrice(input_per_m=0.10, output_per_m=0.30)

# Required criteria decide "all_pass"; reported ones are tracked but never fail a picture.
REQUIRED = [
    "child_present",
    "child_is_human",
    "anatomy_ok",
    "age_matches",
    "child_has_no_animal_ears",
    "exactly_one_pip",
    "pip_matches_reference",
    "pip_has_no_limbs",
    "pip_has_two_ears",
    "gift_in_use",
    "gift_matches_request",
]
# TODO v7: add "skin_tone_natural" to REQUIRED: the child's skin is a natural human skin tone,
# not green, grey, blue or another unnatural color (k109 in the final 200 passed v6 with green skin).
# Also ask anatomy_ok about a missing lower body (k114 ends at the waist and passed).
REPORTED = ["pip_pointy_snout", "no_text_or_signature"]
CRITERIA = REQUIRED + REPORTED


class Scorecard(BaseModel):
    child_present: bool = Field(description="A human child or teenager is clearly in the picture.")
    child_is_human: bool = Field(
        description="The child is a living human, not turned into a doll, toy, figurine, "
        "statue, matryoshka or decoration. Fail if the child IS the object."
    )
    anatomy_ok: bool = Field(
        description="Hard fail if false. Every person and Pip has normal anatomy: no missing, "
        "extra or merged limbs, hands, fingers, eyes or faces; no body cut off, melted or fused "
        "into objects or other figures; no floating disembodied heads or limbs."
    )
    apparent_age: str = Field(description="toddler, child or teenager, as the person looks.")
    age_matches: bool = Field(description="The person's apparent age group matches the order's.")
    child_has_no_animal_ears: bool = Field(
        description="The human has no bunny ears, animal ears, hood ears or ear headband."
    )
    pip_count: int = Field(description="How many Pip-like spirit creatures appear (0, 1, 2...).")
    exactly_one_pip: bool
    pip_matches_reference: bool = Field(
        description="Pip looks like the reference: small white ghost bunny, long ears, "
        "big black eye(s), body tapering into a wispy ghost tail, no legs or paws, not a blob."
    )
    pip_pointy_snout: bool = Field(
        description="Pip's face ends in a small pointed, tapered snout with a tiny pink tip, "
        "like the reference, not a flat round face."
    )
    pip_ear_count: int = Field(description="How many ears Pip has, counted one by one.")
    pip_has_two_ears: bool = Field(description="Pip has exactly two long ears, no more and no fewer.")
    pip_has_no_limbs: bool = Field(
        description="Pip has NO legs, feet, paws or arms: his body tapers into a single "
        "wispy scalloped ghost tail and he floats. Fail if any leg, foot, paw or arm is visible."
    )
    gift_in_use: bool = Field(description="The hero gift is clearly visible and being used.")
    gift_matches_request: bool = Field(
        description="The gift the child holds is clearly the requested gift, not a similar-looking "
        "object, e.g. a wand is not a stick or pole."
    )
    no_text_or_signature: bool = Field(
        description="No lettering, logos, watermarks or artist signatures anywhere, "
        "including tiny scribbles in a corner."
    )
    notes: str = Field(description="One short sentence on the main problem, or 'clean'.")


INSTRUCTIONS = (
    "You are a strict art director checking children's storybook illustrations of Pip, a mascot. "
    "The FIRST image is Pip's official reference design. The SECOND image is the illustration "
    "to check. Check anatomy first and be harsh about it. Answer every field literally from what is visible in the SECOND image. Look "
    "closely at the corners for tiny signatures. Do not give credit for things the prompt "
    "probably asked for but the picture does not show."
)


def judge() -> Agent:
    model = module2.judge_model()
    # Gemma's server rejects two system messages in a row (see hw3_run.live_judge).
    model = type(model)(
        model.model_name,
        provider=model._provider,
        profile={**model.profile, "openai_chat_supports_multiple_system_messages": False},
    )
    response_format = {
        "type": "json_schema",
        "json_schema": {"name": "scorecard", "schema": Scorecard.model_json_schema()},
    }
    return Agent(
        model,
        output_type=PromptedOutput(Scorecard),
        instructions=INSTRUCTIONS,
        model_settings={"temperature": 0, "extra_body": {"response_format": response_format}},
    )


def orders() -> dict[str, dict]:
    with (HERE / "data" / "kids-200-original.csv").open(newline="", encoding="utf-8") as f:
        rows = {r["id"].strip(): r for r in csv.DictReader(f)}
    for row in rows.values():
        gift = row["wishlist"].split(",")[0].strip().lower()
        for article in ("a ", "an ", "the "):
            gift = gift.removeprefix(article)
        age = int(row["age"])
        row["hero_gift"] = gift
        row["age_group"] = "toddler" if age <= 3 else "child" if age <= 12 else "teenager"
    return rows


def group_of(folder: str, file: str) -> str:
    """Folder, plus the style prefix (s05-...) when there is one."""
    match = re.match(r"(s\d+[a-z-]*?)-k\d+", file)
    return f"{folder}/{match.group(1)}" if match else folder


async def score(agent: Agent, sem: asyncio.Semaphore, path: Path, order: dict,
                reference: bytes, cache: dict) -> dict:
    data = path.read_bytes()
    key = hashlib.sha256(data + reference + RUBRIC_VERSION.encode()).hexdigest()
    if key in cache:
        return cache[key]
    task = (
        f"Order: a {order['age']}-year-old ({order['age_group']}). "
        f"Hero gift to be used: {order['hero_gift']}."
    )
    async with sem:
        run = await agent.run([
            task,
            BinaryContent(data=reference, media_type="image/png"),
            BinaryContent(data=data, media_type="image/png"),
        ])
    card = run.output.model_dump()
    usage = run.usage  # a property in this pydantic-ai version
    result = {
        "key": key,
        "file": str(path.relative_to(HERE)),
        "order": order["id"],
        **card,
        "all_pass": all(card[c] for c in REQUIRED),
        "tokens_in": usage.input_tokens,
        "tokens_out": usage.output_tokens,
    }
    cache[key] = result
    print(f"{result['file']}: {'PASS' if result['all_pass'] else 'fail'} · {card['notes']}", flush=True)
    return result


def report(results: list[dict]) -> str:
    groups: dict[str, list[dict]] = defaultdict(list)
    for r in results:
        folder = Path(r["file"]).parent.name
        groups[group_of(folder, Path(r["file"]).name)].append(r)
    head = "| Group | n | " + " | ".join(c.replace("_", " ") for c in CRITERIA) + " | **all pass** |"
    lines = [
        f"# Pip eval ({RUBRIC_VERSION})",
        "",
        "Share of pictures meeting each criterion. Required criteria decide **all pass**; "
        "`no text or signature` is reported only.",
        "",
        head,
        "|" + "---|" * (len(CRITERIA) + 3),
    ]
    for name, rows in sorted(groups.items()):
        n = len(rows)
        cells = [f"{sum(r[c] for r in rows) / n:.0%}" for c in CRITERIA]
        lines.append(f"| {name} | {n} | " + " | ".join(cells)
                     + f" | **{sum(r['all_pass'] for r in rows)}/{n}** |")
    tokens_in = sum(r["tokens_in"] for r in results)
    tokens_out = sum(r["tokens_out"] for r in results)
    lines += ["", f"Judge: {module2.VISION_MODEL}. Tokens {tokens_in:,} in / {tokens_out:,} out, "
              f"about ${PRICE.cost(tokens_in, tokens_out):.4f}."]

    labels_file = OUT / "labels.csv"
    if labels_file.exists():
        with labels_file.open(newline="") as f:
            labels = {row["file"]: row for row in csv.DictReader(f)}
        by_file = {r["file"]: r for r in results}
        lines += ["", "## Judge vs. human labels", "", "| Criterion | Labelled | Agreement |",
                  "|---|---|---|"]
        for c in CRITERIA:
            pairs = [
                (by_file[f][c], row[c].strip().lower() in {"1", "y", "yes", "true"})
                for f, row in labels.items() if f in by_file and row.get(c, "").strip()
            ]
            if pairs:
                agree = sum(a == b for a, b in pairs)
                lines.append(f"| {c.replace('_', ' ')} | {len(pairs)} | {agree / len(pairs):.0%} |")
    return "\n".join(lines) + "\n"


async def main(folders: list[str]) -> None:
    if not REFERENCE.is_file():
        sys.exit(f"Pip's reference picture is missing: {REFERENCE}")
    OUT.mkdir(parents=True, exist_ok=True)
    cache_file = OUT / "results.jsonl"
    cache = {}
    if cache_file.exists():
        for line in cache_file.read_text().splitlines():
            row = json.loads(line)
            cache[row["key"]] = row
    known = orders()
    reference = REFERENCE.read_bytes()
    agent, sem = judge(), asyncio.Semaphore(CONCURRENCY)
    tasks = []
    for folder in folders:
        for path in sorted((HERE / folder).glob("*.png")):
            match = re.search(r"k\d+", path.stem)
            if not match or match.group(0) not in known:
                print(f"skip {path.name}: no order ID in the name")
                continue
            tasks.append(score(agent, sem, path, known[match.group(0)], reference, cache))
    results = await asyncio.gather(*tasks)
    cache_file.write_text("".join(json.dumps(r) + "\n" for r in cache.values()))
    text = report(results)
    (OUT / "report.md").write_text(text)
    print("\n" + text)


if __name__ == "__main__":
    asyncio.run(main(sys.argv[1:] or ["runs/marshmallow-pip", "runs/hw3-preview-2"]))
