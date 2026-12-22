"""Run the homework judge on the style tests and save its verdicts next to the pictures.

    BUCKET=<your bucket> AWS_PROFILE=<storage profile> uv run python <path to this repo>/homework/homework-3/evals/judge_rounds.py

About one cent for 100 pictures. Verdicts are cached, so rerunning only pays for new pictures.
"""

import sys  # noqa: E402
from pathlib import Path  # noqa: E402

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "pipeline"))  # hw3_run

import asyncio
import csv
import json

import hw3_run
from batch_costs import review_picture
from batch_jobs import SpotBatch
from module2 import live_judge

ROUNDS = {  # folder in runs/: (run ID, Job label)
    "flux-palette-1": ("hw3-flux-palette-1", "palette"),
    "flux-shortlist-1": ("hw3-flux-shortlist-1", "shortlist"),
    "flux-bokeh-1": ("hw3-flux-bokeh-1", "bokeh"),
    "marshmallow-pip": ("hw3-preview-1", "preview"),
    "hw3-preview-2": ("hw3-preview-2", "preview"),
    "hw3-flux-1": ("hw3-flux-1", "preview"),
    "flux-nose-1": ("hw3-flux-nose-1", "nose"),
    "flux-all-1": ("hw3-flux-all-1", "all"),
    "flux-slavic-1": ("hw3-flux-slavic-1", "slavic"),
    "flux-canada-1": ("hw3-flux-canada-1", "canada"),
    "flux-vignette-1": ("hw3-flux-vignette-1", "vignette"),
    "flux-double-1": ("hw3-flux-double-1", "double"),
    "flux-xmas-1": ("hw3-flux-xmas-1", "xmas"),
    "flux-felt-1": ("hw3-flux-felt-1", "felt"),
    "flux-nolegs-1": ("hw3-flux-nolegs-1", "nolegs"),
}


async def main() -> None:
    with (hw3_run.DATA / "orders.csv").open(newline="", encoding="utf-8") as f:
        orders = {o["id"]: o for o in csv.DictReader(f)}
    judge, slots = live_judge(), asyncio.Semaphore(8)
    for folder, (run_id, label) in ROUNDS.items():
        out = hw3_run.HERE / "runs" / folder
        if not list(out.glob("*k[0-9]*.png")) or (out / "reviews.json").exists():
            continue
        batch = SpotBatch(hw3_run.BUCKET, run_id=run_id)
        ids = sorted({p.stem if "-" not in p.stem else "-".join(p.stem.split("-")[:2]) for p in out.glob("*k[0-9]*.png")})

        async def review(row_id: str) -> dict:
            order = orders[row_id.split("-")[-1]]
            key = f"{batch.prefix}/{label}/cards/{row_id}/card.json"
            card = json.loads(batch.s3.get_object(Bucket=batch.bucket, Key=key)["Body"].read())
            row = {**order, "id": row_id, "prompt": card["kid"]["prompt"]}
            async with slots:
                r = await review_picture(batch, label, run_id, row, judge, brief=hw3_run.brief_for(row))
            return {"id": row_id, "verdict": r["verdict"], "problems": "; ".join(r.get("reasons") or [])}

        reviews = await asyncio.gather(*(review(i) for i in ids))
        (out / "reviews.json").write_text(json.dumps(reviews, indent=1) + "\n")
        print(folder, sum(r["verdict"] == "PASS" for r in reviews), "of", len(reviews), "passed", flush=True)


if __name__ == "__main__":
    asyncio.run(main())
