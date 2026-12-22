"""Does Pip get his pointy snout? 5 orders in two styles, plus 3 block-world styles on 2 orders.

    BUCKET=<your bucket> AWS_PROFILE=<storage profile> uv run python <path to this repo>/homework/homework-3/experiments/nose_test.py

One Spot Job, 16 pictures, about $0.30, with the tighter Pip reference and the snout in the prompt.
"""

import sys  # noqa: E402
from pathlib import Path  # noqa: E402

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "pipeline"))  # hw3_run

import csv
import hashlib

import hw3_run
from batch_jobs import SpotBatch, contact_sheet, wait_for_jobs

HAIR = ["long braids", "a curly bob", "two pigtails", "a high ponytail", "short messy hair", "afro puffs",
        "straight hair with bangs", "a buzz cut", "wavy shoulder-length hair", "a short curly afro"]
SKIN = ["fair", "light", "medium", "olive", "brown", "deep brown"]
PAJAMAS = ["star-print", "striped", "mint green", "lavender", "red plaid", "sunny yellow"]
ACTIONS = {"k27": "singing into their new microphone", "k40": "building a tower with their new building blocks"}
STYLES = {  # prefix: (name, lead, setting and details)
    "s04": ("paper-collage", "Paper cut-out collage illustration for a picture book",
            "Layered forest of cut paper trees, teal and lavender sky. "
            "Hand-painted tissue paper textures, torn edges, layered paper with soft shadows"),
    "s07": ("cozy-digital", "Cozy digital painting for a children's storybook",
            "A forest clearing under a teal-to-lavender twilight sky, warm lantern glow. "
            "Soft textured brushes, gentle glow, rich but calm colors"),
    "s21": ("voxel-world", "Blocky voxel art world, everything built from cubes, the child and Pip too",
            "Chunky pixel-textured blocks, square trees, isometric view, daylight turning to twilight"),
    "s22": ("pixel-block-texture", "Cube-shaped world with low-resolution 16x16 pixel textures, the child and Pip blocky too",
            "A cozy forest of blocky trees at dusk, crisp nearest-neighbor pixel art"),
    "s23": ("voxel-diorama", "Cozy voxel diorama, the child and Pip built from tiny cubes too",
            "A tiny cube-built forest island floating in space, soft tilt-shift lighting, glowing lanterns"),
}
TESTS = [(s, k) for s in ("s04", "s07") for k in ("k31", "k36", "k35", "k40", "k27")]
TESTS += [(s, k) for s in ("s21", "s22", "s23") for k in ("k27", "k40")]


def prompt(style: str, order: dict) -> str:
    _, lead, details = STYLES[style]
    n = int(hashlib.sha256(order["id"].encode()).hexdigest(), 16)  # same looks as the notebook
    age, gift = int(order["age"]), hw3_run.hero_gift(order["wishlist"])
    child = (f"A small {age}-year-old toddler" if age <= 3 else f"A small {age}-year-old child" if age <= 12
             else f"A tall {age}-year-old teenager who looks almost grown-up,")
    return (
        f"{lead}. {child} with {HAIR[n % 10]} and {SKIN[n // 10 % 6]} skin, wearing {PAJAMAS[n // 60 % 6]} pajamas, "
        f"happily {ACTIONS.get(order['id'], f'playing with their new {gift}')}, "
        f"with the {gift} large and clearly visible. "
        f"Floating beside them is Pip, his whole body clearly visible: a small white ghost bunny with no arms and "
        f"no legs, long ears, and a small pointed snout ending in a tiny pink tip, seen in three-quarter side "
        f"profile, exactly like the reference image. {details}."
    )


if __name__ == "__main__":
    with (hw3_run.DATA / "orders.csv").open(newline="", encoding="utf-8") as f:
        orders = {o["id"]: o for o in csv.DictReader(f)}
    rows = [{**orders[k], "id": f"{s}-{k}", "prompt": prompt(s, orders[k])} for s, k in TESTS]
    assert len({r["prompt"] for r in rows}) == 16
    print(rows[4]["prompt"])
    batch = SpotBatch(hw3_run.BUCKET, run_id="hw3-flux-nose-1")
    job = hw3_run.submit_worker(batch, "nose", rows)
    print("Job:", job, flush=True)
    print(wait_for_jobs({"nose": job}))
    out = hw3_run.HERE / "runs" / "flux-nose-1"
    out.mkdir(parents=True, exist_ok=True)
    images = {r["id"]: batch.image("nose", r["id"]) for r in rows}
    for name, picture in images.items():
        picture.save(out / f"{name}-{STYLES[name[:3]][0]}.png")
    contact_sheet([{"id": r["id"], "name": STYLES[r["id"][:3]][0]} for r in rows], images).save(
        out / "contact-sheet.png")
    print("DONE")
