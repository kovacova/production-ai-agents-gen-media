"""Save every final picture from the bucket to runs/final-200/, with a contact sheet by palette.

    BUCKET=<your bucket> AWS_PROFILE=<storage profile> uv run python <path to this repo>/homework/homework-3/pipeline/final_pictures.py

Free: it only downloads. Each file is checked against the SHA-256 the runner recorded in the bucket.
"""

import hashlib
import json
from concurrent.futures import ThreadPoolExecutor

import hw3_run
from batch_jobs import SpotBatch
from PIL import Image, ImageDraw, ImageFont
from spot_resume import fingerprints

ORDER = ["frosty-blue", "classic-teal", "blush-lavender", "midnight-indigo", "christmas-red-green", "amber-candlelight"]
OUT = hw3_run.HERE / "runs" / "final-200"


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    details = json.loads((hw3_run.OUT / "details.json").read_text())
    batch = SpotBatch(hw3_run.BUCKET, run_id=hw3_run.RUN_NAME)
    found = {}
    for label in details["jobs"]:
        for order_id, info in fingerprints(batch, label).items():
            found.setdefault(order_id, info)
    orders = hw3_run.read_orders()

    def download(order: dict) -> None:
        info = found.get(order["id"])
        if info:
            data = batch.s3.get_object(Bucket=batch.bucket, Key=info["key"])["Body"].read()
            assert hashlib.sha256(data).hexdigest() == info["sha256"], order["id"]
            (OUT / f"{order['id']}-{order['palette']}.png").write_bytes(data)

    with ThreadPoolExecutor(8) as pool:
        list(pool.map(download, orders))
    reviews = [{"id": i, "verdict": r["verdict"], "problems": "; ".join(r.get("reasons") or [])}
               for i, r in details["reviews"].items()]
    (OUT / "reviews.json").write_text(json.dumps(reviews, indent=1) + "\n")

    tile, cols, bar = 200, 13, 44
    groups = [(p, [o for o in orders if o["palette"] == p and o["id"] in found]) for p in ORDER]
    height = sum(bar + -(-len(g) // cols) * tile for _, g in groups)
    sheet, y = Image.new("RGB", (cols * tile, height), "white"), 0
    draw, font = ImageDraw.Draw(sheet), ImageFont.load_default(size=26)
    for palette, group in groups:
        draw.text((10, y + 8), f"{palette.replace('-', ' ')} ({len(group)})", fill="black", font=font)
        y += bar
        for n, o in enumerate(group):
            with Image.open(OUT / f"{o['id']}-{palette}.png") as picture:
                sheet.paste(picture.convert("RGB").resize((tile, tile), Image.LANCZOS), (n % cols * tile, y + n // cols * tile))
        y += -(-len(group) // cols) * tile
    sheet.save(OUT / "contact-sheet.jpg", quality=86)
    print(len(found), "pictures saved to", OUT)


if __name__ == "__main__":
    main()
