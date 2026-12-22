"""Three more finalists with soft fairy-light bokeh, on the same 8 children as shortlist.py.

    BUCKET=<your bucket> AWS_PROFILE=<storage profile> uv run python <path to this repo>/homework/homework-3/experiments/shortlist_bokeh.py

One Spot Job, 24 pictures, about $0.30.
"""

import sys  # noqa: E402
from pathlib import Path  # noqa: E402

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "pipeline"))  # hw3_run

import csv

import hw3_run
import nose_test
import shortlist
from batch_jobs import SpotBatch, wait_for_jobs

BOKEH = "warm out-of-focus golden fairy lights glowing as soft round bokeh orbs"
STYLES = {  # prefix: (name, lead, setting and details)
    "f6x": ("misty-watercolor-bokeh", "Loose watercolor and delicate ink vignette on white paper",
            f"Misty {shortlist.PINES} in pale green and teal, with {BOKEH} between the pale trees, gentle depth, "
            "soft falling snow. The scene bleeds and fades into clean white paper at the edges, wet-in-wet washes. "
            "Generous empty white space above the scene for a greeting, no text"),
    "f7x": ("cozy-digital-bokeh", "Cozy digital painting for a children's storybook",
            f"A snowy forest clearing with {shortlist.PINES} under a teal-to-lavender twilight sky, with {BOKEH} in "
            "the blurred background, shallow depth of field. Soft textured brushes, gentle glow, rich but calm colors"),
    "f8x": ("paper-collage-bokeh", "Photograph of a handmade paper cut-out diorama for a picture book",
            f"Layered forest of cut paper pine trees with torn white paper snow, teal and lavender paper sky, with "
            f"{BOKEH} in the blurred background, shallow depth of field. Torn edges, soft shadows"),
}

if __name__ == "__main__":
    with (hw3_run.DATA / "orders.csv").open(newline="", encoding="utf-8") as f:
        orders = {o["id"]: o for o in csv.DictReader(f)}
    nose_test.STYLES = STYLES
    rows = [{**orders[k], "id": f"{s}-{k}", "prompt": shortlist.prompt(s, orders[k])}
            for s in STYLES for k in shortlist.ORDERS]
    assert len({r["prompt"] for r in rows}) == 24
    print(rows[3]["prompt"])
    batch = SpotBatch(hw3_run.BUCKET, run_id="hw3-flux-bokeh-1")
    job = hw3_run.submit_worker(batch, "bokeh", rows)
    print("Job:", job, flush=True)
    print(wait_for_jobs({"bokeh": job}))
    out = hw3_run.HERE / "runs" / "flux-bokeh-1"
    out.mkdir(parents=True, exist_ok=True)
    for r in rows:
        batch.image("bokeh", r["id"]).save(out / f"{r['id']}-{STYLES[r['id'][:3]][0]}.png")
    print("DONE")
