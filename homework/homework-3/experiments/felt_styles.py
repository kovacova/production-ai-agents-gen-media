"""Two needle-felt photo styles, 4 orders each: Pip and the child as tiny wool figures.

    BUCKET=<your bucket> AWS_PROFILE=<storage profile> uv run python <path to this repo>/homework/homework-3/experiments/felt_styles.py

One Spot Job, 8 pictures, about $0.30.
"""

import sys  # noqa: E402
from pathlib import Path  # noqa: E402

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "pipeline"))  # hw3_run

import csv

import hw3_run
import nose_test
from batch_jobs import SpotBatch, wait_for_jobs

FOREST = {
    "f01": "They stand on a snowy felt forest floor with tiny felt pines",
    "f02": ("They are inside a magical Christmas forest diorama with snow-covered felt pines, glowing lanterns "
            "and twinkling lights"),
}
STYLES = {"f01": ("photoreal-needle-felt", "", ""), "f02": ("felt-christmas-diorama", "", "")}


def prompt(style: str, order: dict) -> str:
    # The child sentence is the same as in every other test.
    child = nose_test.prompt(style, order).removeprefix(". ").split(" Floating beside")[0]
    return (
        f"Photorealistic macro photograph of a handmade needle-felted wool miniature scene. {child} The child is a "
        f"tiny felted wool figure with visible fuzzy fibers, wool hair and a simple felt face. Floating beside them "
        f"is Pip, also needle-felted from white wool, his whole body clearly visible: a small white ghost bunny with "
        f"no arms and no legs, long ears, a scalloped ghost hem, and a small pointed snout ending in a tiny pink tip, "
        f"seen in three-quarter side profile, the same design as the reference image. {FOREST[style]}. "
        f"Warm golden fairy-light bokeh, very shallow depth of field, cozy Christmas mood."
    )


if __name__ == "__main__":
    with (hw3_run.DATA / "orders.csv").open(newline="", encoding="utf-8") as f:
        orders = {o["id"]: o for o in csv.DictReader(f)}
    nose_test.STYLES = STYLES
    rows = [{**orders[k], "id": f"{s}-{k}", "prompt": prompt(s, orders[k])}
            for s in STYLES for k in ("k27", "k40", "k31", "k36")]
    assert len({r["prompt"] for r in rows}) == 8
    print(rows[0]["prompt"])
    batch = SpotBatch(hw3_run.BUCKET, run_id="hw3-flux-felt-1")
    job = hw3_run.submit_worker(batch, "felt", rows)
    print("Job:", job, flush=True)
    print(wait_for_jobs({"felt": job}))
    out = hw3_run.HERE / "runs" / "flux-felt-1"
    out.mkdir(parents=True, exist_ok=True)
    for r in rows:
        batch.image("felt", r["id"]).save(out / f"{r['id']}-{STYLES[r['id'][:3]][0]}.png")
    print("DONE")
