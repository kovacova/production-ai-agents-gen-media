"""Pip in 7 Canadian styles, 2 orders each, with his pointy snout.

    BUCKET=<your bucket> AWS_PROFILE=<storage profile> uv run python <path to this repo>/homework/homework-3/experiments/canada_styles.py

One Spot Job, 14 pictures, about $0.30.
"""

import sys  # noqa: E402
from pathlib import Path  # noqa: E402

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "pipeline"))  # hw3_run

import csv

import hw3_run
import nose_test
from batch_jobs import SpotBatch, wait_for_jobs

STYLES = {  # prefix: (name, lead, details)
    "c01": ("northern-landscape-modernism", "Bold 1920s Canadian landscape modernism painting",
            "Thick expressive brushwork, wind-bent pines, rugged lakes, vivid autumn and winter colors"),
    "c02": ("maritime-naive-folk", "Cheerful Maritime naive folk painting on board",
            "Flat bright colors, simple shapes, oxen, flowers and a snowy village"),
    "c03": ("northern-color-bands", "Vivid northern naive painting",
            "Swirling bands of saturated color in the sky, simple black outlined figures, snowy Yukon landscape"),
    "c04": ("west-coast-forest", "Swirling expressionist West Coast rainforest painting",
            "Towering cedars in rhythmic green and blue brush strokes"),
    "c05": ("cutout-animation", "1970s Canadian cut-out animation still",
            "Paper puppet characters, textured paper backgrounds, gentle humor"),
    "c06": ("quebec-folk-carving", "Québécois folk wood carving",
            "Hand-painted carved figures, chunky shapes, painted wood grain"),
    "c07": ("northern-cabin-cozy", "Woodcut-inspired picture book illustration of a cozy northern cabin",
            "Red and black buffalo plaid blankets, snow outside the window, warm stove light"),
}

if __name__ == "__main__":
    with (hw3_run.DATA / "orders.csv").open(newline="", encoding="utf-8") as f:
        orders = {o["id"]: o for o in csv.DictReader(f)}
    nose_test.STYLES = STYLES  # same prompt, different styles
    rows = [{**orders[k], "id": f"{s}-{k}", "prompt": nose_test.prompt(s, orders[k])}
            for s in STYLES for k in ("k27", "k40")]
    assert len({r["prompt"] for r in rows}) == 14
    batch = SpotBatch(hw3_run.BUCKET, run_id="hw3-flux-canada-1")
    job = hw3_run.submit_worker(batch, "canada", rows)
    print("Job:", job, flush=True)
    print(wait_for_jobs({"canada": job}))
    out = hw3_run.HERE / "runs" / "flux-canada-1"
    out.mkdir(parents=True, exist_ok=True)
    for r in rows:
        batch.image("canada", r["id"]).save(out / f"{r['id']}-{STYLES[r['id'][:3]][0]}.png")
    print("DONE")
