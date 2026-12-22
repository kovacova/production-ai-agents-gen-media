"""Can FLUX spell? Ask FLUX.2 klein to write a Christmas greeting inside four pictures.

    BUCKET=<your bucket> AWS_PROFILE=<storage profile> uv run python <path to this repo>/homework/homework-3/experiments/text_test.py

One Spot Job, about $0.28. Kept apart from the homework run and its judge counts.
"""

import sys  # noqa: E402
from pathlib import Path  # noqa: E402

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "pipeline"))  # hw3_run

import csv

import hw3_run
from batch_jobs import SpotBatch, contact_sheet, wait_for_jobs

COZY = ("Cozy digital painting for a children's storybook",
        "A forest clearing under a teal-to-lavender twilight sky, warm lantern glow. "
        "Soft textured brushes, gentle glow, rich but calm colors")
COLLAGE = ("Paper cut-out collage illustration for a picture book",
           "Layered forest of cut paper trees, teal and lavender sky. "
           "Hand-painted tissue paper textures, torn edges, layered paper with soft shadows")
CHILD = {
    "k27": "A small 4-year-old child with short messy hair and fair skin, wearing mint green pajamas, "
           "happily singing into their new microphone",
    "k40": "A tall 17-year-old teenager who looks almost grown-up, with a short curly afro and medium skin, "
           "wearing sunny yellow pajamas, happily building a tower with their new building blocks",
}
TESTS = [  # id, order, style, where the text goes, exact text
    ("t01", "k27", COZY, "A hand-lettered banner above them reads", "Merry Christmas, {name}!"),
    ("t02", "k40", COLLAGE, "A hand-lettered banner above them reads", "Merry Christmas, {name}!"),
    ("t03", "k27", COZY, "Glowing letters in the sky read", "Merry Christmas"),
    ("t04", "k40", COLLAGE, "A cut-paper sign reads", "Happy Holidays from Pip"),
]

if __name__ == "__main__":
    with (hw3_run.DATA / "orders.csv").open(newline="", encoding="utf-8") as f:
        orders = {o["id"]: o for o in csv.DictReader(f)}
    rows = []
    for test, order_id, (lead, style), where, text in TESTS:
        order = orders[order_id]
        text = text.format(name=order["name"])
        rows.append({**order, "id": f"{test}-{order_id}", "prompt": (
            f'{lead}. {CHILD[order_id]}. {where} "{text}". Floating beside them is Pip, his whole body clearly '
            f"visible: a small white ghost bunny with no arms and no legs, exactly like the reference image. {style}."
        )})
        print(rows[-1]["id"], "should read:", text)
    batch = SpotBatch(hw3_run.BUCKET, run_id="hw3-text-1")
    job = hw3_run.submit_worker(batch, "text", rows)
    print("Job:", job, flush=True)
    print(wait_for_jobs({"text": job}))
    out = hw3_run.HERE / "runs" / "text-test"
    out.mkdir(parents=True, exist_ok=True)
    images = {r["id"]: batch.image("text", r["id"]) for r in rows}
    for name, picture in images.items():
        picture.save(out / f"{name}.png")
    contact_sheet([{"id": r["id"], "name": r["id"]} for r in rows], images).save(out / "contact-sheet.png")
    print("DONE")
