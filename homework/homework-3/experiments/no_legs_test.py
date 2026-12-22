"""Pip has no legs. Two ways to say it, in the four finalist styles, 3 orders each.

    BUCKET=<your bucket> AWS_PROFILE=<storage profile> uv run python <path to this repo>/homework/homework-3/experiments/no_legs_test.py

One Spot Job, 24 pictures, about $0.30. Asking for "no arms and no legs" kept giving him legs,
so both versions only describe what he does have.
"""

import sys  # noqa: E402
from pathlib import Path  # noqa: E402

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "pipeline"))  # hw3_run

import csv

import christmas_styles
import hw3_run
import nose_test
from batch_jobs import SpotBatch, wait_for_jobs

HEAD = ("a small round head with long upright ears, a small pointed snout ending in a tiny pink tip, "
        "big black eyes, and")
PIP = {
    "a": (f"Pip, the small white ghost bunny from the reference image, floating in mid-air: {HEAD} a soft body that "
          "tapers into one wispy scalloped ghost tail, seen in three-quarter side profile"),
    "b": (f"Pip, a little bedsheet ghost with a bunny head, hovering high above the snow like in the reference image: "
          f"{HEAD} a smooth white sheet body with a wavy scalloped hem and empty air under it, "
          "seen in three-quarter side profile"),
}
STYLES = {
    **{k: christmas_styles.STYLES[k] for k in ("w01", "w02", "w03")},
    "s04": ("paper-collage-christmas", "Paper cut-out collage illustration for a picture book",
            f"The scene is {christmas_styles.FOREST}. Hand-painted tissue paper textures, torn edges, "
            "layered paper with soft shadows"),
}


def prompt(style: str, order: dict, pip: str) -> str:
    """The usual prompt with a new sentence for Pip."""
    before, rest = nose_test.prompt(style, order).split(" Floating beside them is ")
    details = rest.split("exactly like the reference image. ", 1)[1]
    return f"{before} Beside them is {PIP[pip]}. {details}"


if __name__ == "__main__":
    with (hw3_run.DATA / "orders.csv").open(newline="", encoding="utf-8") as f:
        orders = {o["id"]: o for o in csv.DictReader(f)}
    nose_test.STYLES = STYLES
    rows = [{**orders[k], "id": f"{s}{v}-{k}", "prompt": prompt(s, orders[k], v)}
            for s in STYLES for v in PIP for k in ("k27", "k40", "k36")]
    assert len({r["prompt"] for r in rows}) == 24
    print(rows[6]["prompt"], rows[9]["prompt"], sep="\n\n")
    batch = SpotBatch(hw3_run.BUCKET, run_id="hw3-flux-nolegs-1")
    job = hw3_run.submit_worker(batch, "nolegs", rows)
    print("Job:", job, flush=True)
    print(wait_for_jobs({"nolegs": job}))
    out = hw3_run.HERE / "runs" / "flux-nolegs-1"
    out.mkdir(parents=True, exist_ok=True)
    for r in rows:
        batch.image("nolegs", r["id"]).save(out / f"{r['id']}-{STYLES[r['id'][:3]][0]}.png")
    print("DONE")
