"""The winner, misty snowy watercolor, with lanterns and candles in six color palettes on 6 children.

    BUCKET=<your bucket> AWS_PROFILE=<storage profile> uv run python <path to this repo>/homework/homework-3/experiments/palettes.py

One Spot Job, 36 pictures, about $0.35. It also tries a new way to describe older children,
who looked too young in every earlier round.
"""

import sys  # noqa: E402
from pathlib import Path  # noqa: E402

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "pipeline"))  # hw3_run

import csv

import hw3_run
import nose_test
import shortlist
from batch_jobs import SpotBatch, wait_for_jobs

COLORS = {  # prefix: (name, colors)
    "p1x": ("classic-teal", "Soft teal and pale green pines, warm gold lantern light"),
    "p2x": ("christmas-red-green", "Deep evergreen pines with cranberry red berries and ribbons, warm candlelight"),
    "p3x": ("frosty-blue", "Icy blue and silver pines in cool moonlight, the tiny candle flames are the only warm color"),
    "p4x": ("amber-candlelight", "Honey and amber glow everywhere, cream-colored snow, sepia ink lines"),
    "p5x": ("blush-lavender", "Blush pink and lavender twilight, rose-gold lanterns"),
    "p6x": ("midnight-indigo", "Deep navy and indigo night sky melting into the white paper, golden lanterns"),
}
LEAD = "Loose watercolor and delicate ink vignette on white paper"
SCENE = (f"Misty forest of {shortlist.PINES} with glowing paper lanterns and little lit candles in the snow, "
         "out-of-focus fairy lights as soft round bokeh orbs, soft falling snow")
FADE = ("The scene bleeds and fades into clean white paper at the edges, wet-in-wet washes. "
        "Generous empty white space above the scene for a greeting, no text")
STYLES = {k: (name, LEAD, f"{SCENE}. {colors}. {FADE}") for k, (name, colors) in COLORS.items()}
ORDERS = ["k31", "k27", "k36", "k74", "k45", "k40"]  # ages 1, 4, 4, 12, 15 and 17


def who(age: int) -> str:
    if age <= 3:
        return f"A small {age}-year-old toddler"
    if age <= 8:
        return f"A small {age}-year-old child"
    if age <= 12:
        return f"A {age}-year-old preteen, tall and slim with long legs,"
    return f"A {age}-year-old high school student, tall like an adult with long legs and a mature face,"


def prompt(style: str, order: dict) -> str:
    text = shortlist.prompt(style, order)
    start, end = text.index(". ") + 2, text.index(" with ", text.index(". "))
    text = f"{text[:start]}{who(int(order['age']))}{text[end:]}"
    return text.replace("happily playing with", "happily using") if int(order["age"]) > 8 else text


if __name__ == "__main__":
    with (hw3_run.DATA / "orders.csv").open(newline="", encoding="utf-8") as f:
        orders = {o["id"]: o for o in csv.DictReader(f)}
    nose_test.STYLES = STYLES
    rows = [{**orders[k], "id": f"{s}-{k}", "wish": "Style test", "greeting": "Style test",
             "prompt": prompt(s, orders[k])} for s in STYLES for k in ORDERS]
    assert len({r["prompt"] for r in rows}) == 36
    size = sum(len(",".join(r.values())) + 8 for r in rows) + (hw3_run.HERE / "pipeline" / "flux_worker.py").stat().st_size
    assert size * 4 // 3 < 64_000, size * 4 // 3  # injected files share 64 KB per Job
    print(rows[0]["prompt"], rows[3]["prompt"], rows[5]["prompt"], sep="\n\n")
    batch = SpotBatch(hw3_run.BUCKET, run_id="hw3-flux-palette-1")
    job = hw3_run.submit_worker(batch, "palette", rows)
    print("Job:", job, flush=True)
    print(wait_for_jobs({"palette": job}))
    out = hw3_run.HERE / "runs" / "flux-palette-1"
    out.mkdir(parents=True, exist_ok=True)
    for r in rows:
        batch.image("palette", r["id"]).save(out / f"{r['id']}-{STYLES[r['id'][:3]][0]}.png")
    print("DONE")
