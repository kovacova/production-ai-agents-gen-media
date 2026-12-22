"""Five finalist styles, made from my starred pictures, on 8 different children each.

    BUCKET=<your bucket> AWS_PROFILE=<storage profile> uv run python <path to this repo>/homework/homework-3/experiments/shortlist.py

One Spot Job, 40 pictures, about $0.30 to $0.40.
"""

import sys  # noqa: E402
from pathlib import Path  # noqa: E402

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "pipeline"))  # hw3_run

import csv

import hw3_run
import nose_test
from batch_jobs import SpotBatch, wait_for_jobs

PIP = ("Pip, a little bedsheet ghost with a bunny head, floating right beside the child at shoulder height, like in "
       "the reference image: a small round head with long upright ears, a small pointed snout ending in a tiny pink "
       "tip, big black eyes, and a smooth white sheet body with a wavy scalloped hem and empty air under it, "
       "seen in three-quarter side profile")
PINES = "snow-dusted pine trees"
STYLES = {  # prefix: (name, lead, setting and details)
    "f1x": ("misty-snowy-watercolor", "Loose watercolor and delicate ink vignette on white paper",
            f"Misty {PINES} in pale green and teal, a few small warm lanterns, soft falling snow. The scene bleeds "
            "and fades into clean white paper at the edges, wet-in-wet washes, light splatters. "
            "Generous empty white space above the scene for a greeting, no text"),
    "f2x": ("cozy-digital-christmas", "Cozy digital painting for a children's storybook",
            f"A snowy forest clearing with {PINES} under a teal-to-lavender twilight sky, warm lantern glow, a few "
            "fairy lights. Soft textured brushes, gentle glow, rich but calm colors"),
    "f3x": ("paper-collage-christmas", "Paper cut-out collage illustration for a picture book",
            "Layered forest of cut paper pine trees with torn white paper snow, teal and lavender sky, a few glowing "
            "paper lanterns. Hand-painted tissue paper textures, torn edges, layered paper with soft shadows"),
    "f4x": ("canadian-cozy-folk", "Cheerful Canadian naive folk painting on board",
            "A snowy village with little wooden houses and pine trees, red and black buffalo plaid blankets, warm "
            "lit windows. Flat bright colors, simple shapes"),
    "f5x": ("folk-embroidery-christmas", "Slavic folk embroidery on natural linen, everything stitched with thread",
            "Cross-stitch and satin stitch, red and evergreen Christmas motifs, small stitched pine trees and "
            "snowflakes in a border around the scene, visible thread texture"),
}
ORDERS = ["k31", "k36", "k27", "k100", "k38", "k74", "k45", "k40"]  # ages 1, 4, 4, 7, 10, 12, 15 and 17


def prompt(style: str, order: dict) -> str:
    before, rest = nose_test.prompt(style, order).split(" Floating beside them is ")
    return f"{before} Beside them is {PIP}. {rest.split('exactly like the reference image. ', 1)[1]}"


if __name__ == "__main__":
    with (hw3_run.DATA / "orders.csv").open(newline="", encoding="utf-8") as f:
        orders = {o["id"]: o for o in csv.DictReader(f)}
    nose_test.STYLES = STYLES
    rows = [{**orders[k], "id": f"{s}-{k}", "wish": "Style test", "greeting": "Style test",
             "prompt": prompt(s, orders[k])} for s in STYLES for k in ORDERS]
    assert len({r["prompt"] for r in rows}) == 40
    size = sum(len(",".join(r.values())) + 8 for r in rows) + (hw3_run.HERE / "pipeline" / "flux_worker.py").stat().st_size
    assert size * 4 // 3 < 64_000, size * 4 // 3  # injected files share 64 KB per Job
    print(rows[3]["prompt"])
    batch = SpotBatch(hw3_run.BUCKET, run_id="hw3-flux-shortlist-1")
    job = hw3_run.submit_worker(batch, "shortlist", rows)
    print("Job:", job, flush=True)
    print(wait_for_jobs({"shortlist": job}))
    out = hw3_run.HERE / "runs" / "flux-shortlist-1"
    out.mkdir(parents=True, exist_ok=True)
    for r in rows:
        batch.image("shortlist", r["id"]).save(out / f"{r['id']}-{STYLES[r['id'][:3]][0]}.png")
    print("DONE")
