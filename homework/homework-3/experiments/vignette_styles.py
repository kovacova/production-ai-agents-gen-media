"""The first try at card styles that fade into white paper, with a misty forest. christmas_styles.py replaced it.

    BUCKET=<your bucket> AWS_PROFILE=<storage profile> uv run python <path to this repo>/homework/homework-3/experiments/vignette_styles.py

One Spot Job, 16 pictures, about $0.30.
"""

import sys  # noqa: E402
from pathlib import Path  # noqa: E402

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "pipeline"))  # hw3_run

import csv

import hw3_run
import nose_test
from batch_jobs import SpotBatch, wait_for_jobs

SPACE = "Generous empty white space above the scene for a greeting, no text"
STYLES = {  # prefix: (name, lead, details)
    "w01": ("watercolor-vignette", "Loose watercolor vignette on white paper",
            "A misty pine forest scene in soft greens and teal that bleeds and fades into clean white paper "
            f"at the edges, wet-in-wet washes, light splatters. {SPACE}"),
    "w02": ("round-speckled-vignette", "Storybook illustration composed inside a soft round shape on plain white paper",
            "The speckled, splattered edges of the round shape dissolve into the white paper. Layered misty pine "
            f"silhouettes behind the child, soft greens and teal. {SPACE}"),
    "w03": ("layered-silhouette-fade", "Storybook illustration with layered misty pine forest silhouettes",
            "The trees fade from deep green to pale mist, and the whole scene fades out to pure white at the top "
            f"and sides. {SPACE}"),
    "w04": ("snowy-vignette", "Delicate watercolor and ink winter vignette",
            f"Snowy pines and soft lantern glow, the scene fading into white paper all around. {SPACE}"),
}

if __name__ == "__main__":
    with (hw3_run.DATA / "orders.csv").open(newline="", encoding="utf-8") as f:
        orders = {o["id"]: o for o in csv.DictReader(f)}
    nose_test.STYLES = STYLES  # same prompt, different styles
    rows = [{**orders[k], "id": f"{s}-{k}", "prompt": nose_test.prompt(s, orders[k])}
            for s in STYLES for k in ("k27", "k40", "k31", "k36")]
    assert len({r["prompt"] for r in rows}) == 16
    batch = SpotBatch(hw3_run.BUCKET, run_id="hw3-flux-vignette-1")
    job = hw3_run.submit_worker(batch, "vignette", rows)
    print("Job:", job, flush=True)
    print(wait_for_jobs({"vignette": job}))
    out = hw3_run.HERE / "runs" / "flux-vignette-1"
    out.mkdir(parents=True, exist_ok=True)
    for r in rows:
        batch.image("vignette", r["id"]).save(out / f"{r['id']}-{STYLES[r['id'][:3]][0]}.png")
    print("DONE")
