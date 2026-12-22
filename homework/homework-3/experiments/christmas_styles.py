"""Pip in 4 Christmas forest card styles that fade into white paper, 4 orders each, with his pointy snout.

    BUCKET=<your bucket> AWS_PROFILE=<storage profile> uv run python <path to this repo>/homework/homework-3/experiments/christmas_styles.py

One Spot Job, 24 pictures, with the double exposures from double_exposure.py, about $0.30.
"""

import sys  # noqa: E402
from pathlib import Path  # noqa: E402

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "pipeline"))  # hw3_run

import csv

import double_exposure
import hw3_run
import nose_test
from batch_jobs import SpotBatch, wait_for_jobs

FOREST = ("a magical Christmas forest at night, with snow-covered pines, warm twinkling fairy light"
          "s, glowing lanterns, gently falling snow and a starry sky")
SPACE = "Generous empty white space above the scene for a greeting, no text"
STYLES = {  # prefix: (name, lead, details)
    "w01": ("watercolor-vignette", "Loose watercolor vignette on white paper",
            f"The scene is {FOREST}. It bleeds and fades into clean white paper at the edges, wet-in-wet washes, "
            f"light splatters. {SPACE}"),
    "w02": ("round-speckled-vignette", "Storybook illustration composed inside a soft round shape on plain white paper",
            f"Inside the round shape is {FOREST}. Its speckled, splattered edges dissolve into the white paper. "
            f"{SPACE}"),
    "w03": ("layered-silhouette-fade", "Storybook illustration with layered paper-soft pine forest silhouettes",
            f"The scene is {FOREST}. It fades out to pure white at the top and sides. {SPACE}"),
    "w04": ("snowy-vignette", "Delicate watercolor and ink winter vignette",
            f"The scene is {FOREST}, fading into white paper all around. {SPACE}"),
}

if __name__ == "__main__":
    with (hw3_run.DATA / "orders.csv").open(newline="", encoding="utf-8") as f:
        orders = {o["id"]: o for o in csv.DictReader(f)}
    nose_test.STYLES = STYLES | double_exposure.STYLES  # same prompt, different styles
    rows = [{**orders[k], "id": f"{s}-{k}", "prompt": nose_test.prompt(s, orders[k])}
            for s in STYLES for k in ("k27", "k40", "k31", "k36")]
    rows += [{**orders[k], "id": f"{s}-{k}", "prompt": double_exposure.prompt(s, orders[k])}
             for s in double_exposure.STYLES for k in ("k27", "k40", "k31", "k36")]
    assert len({r["prompt"] for r in rows}) == 24
    batch = SpotBatch(hw3_run.BUCKET, run_id="hw3-flux-xmas-1")
    job = hw3_run.submit_worker(batch, "xmas", rows)
    print("Job:", job, flush=True)
    print(wait_for_jobs({"xmas": job}))
    out = hw3_run.HERE / "runs" / "flux-xmas-1"
    out.mkdir(parents=True, exist_ok=True)
    for r in rows:
        batch.image("xmas", r["id"]).save(out / f"{r['id']}-{(STYLES | double_exposure.STYLES)[r['id'][:3]][0]}.png")
    print("DONE")
