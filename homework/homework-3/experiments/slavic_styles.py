"""Pip in 10 Slavic folk art styles, 2 orders each, with his pointy snout.

    BUCKET=<your bucket> AWS_PROFILE=<storage profile> uv run python <path to this repo>/homework/homework-3/experiments/slavic_styles.py

One Spot Job, 20 pictures, about $0.30.
"""

import sys  # noqa: E402
from pathlib import Path  # noqa: E402

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "pipeline"))  # hw3_run

import csv

import hw3_run
import nose_test
from batch_jobs import SpotBatch, wait_for_jobs

STYLES = {  # prefix: (name, lead, details)
    "l01": ("slavic-fairytale-book", "Early 1900s Slavic fairytale book illustration",
            "Ornate folk-pattern borders framing the scene, flat watercolor colors, fine ink outlines"),
    "l02": ("wycinanki", "Polish wycinanki folk paper-cut",
            "Symmetrical layered colored paper, rooster and flower motifs, bold flat colors"),
    "l03": ("petrykivka", "Ukrainian Petrykivka decorative painting",
            "Lush stylized flowers and berries, brush-stroke petals, rich reds, yellows and greens "
            "on a dark background"),
    "l04": ("khokhloma", "Khokhloma folk painting in red, black and gold",
            "Swirling berries and leaves on lacquered wood"),
    "l05": ("gzhel", "Gzhel blue-and-white painted porcelain style",
            "Cobalt brushwork on white"),
    "l06": ("palekh", "Palekh lacquer miniature painting",
            "Jewel-like tiny details on deep black lacquer, gold highlights"),
    "l07": ("cicmany", "Slovak Čičmany folk pattern illustration",
            "White geometric symbols painted on dark wooden walls, village setting"),
    "l08": ("czech-village-cartoon", "Classic Czech children's book village cartoon",
            "Gentle rounded figures, snowy village, warm humor, watercolor"),
    "l09": ("matryoshka", "Painted wooden matryoshka doll style",
            "Glossy lacquer, folk florals, round shapes"),
    "l10": ("vyshyvanka-embroidery", "Slavic cross-stitch embroidery",
            "Red and black geometric motifs on linen, visible stitches"),
}

if __name__ == "__main__":
    with (hw3_run.DATA / "orders.csv").open(newline="", encoding="utf-8") as f:
        orders = {o["id"]: o for o in csv.DictReader(f)}
    nose_test.STYLES = STYLES  # same prompt, different styles
    rows = [{**orders[k], "id": f"{s}-{k}", "prompt": nose_test.prompt(s, orders[k])}
            for s in STYLES for k in ("k27", "k40")]
    assert len({r["prompt"] for r in rows}) == 20
    batch = SpotBatch(hw3_run.BUCKET, run_id="hw3-flux-slavic-1")
    job = hw3_run.submit_worker(batch, "slavic", rows)
    print("Job:", job, flush=True)
    print(wait_for_jobs({"slavic": job}))
    out = hw3_run.HERE / "runs" / "flux-slavic-1"
    out.mkdir(parents=True, exist_ok=True)
    for r in rows:
        batch.image("slavic", r["id"]).save(out / f"{r['id']}-{STYLES[r['id'][:3]][0]}.png")
    print("DONE")
