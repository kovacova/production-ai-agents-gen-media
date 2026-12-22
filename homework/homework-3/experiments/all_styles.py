"""Pip with his pointy snout in 25 more styles, 2 orders each. nose_test.py covers the other five.

    BUCKET=<your bucket> AWS_PROFILE=<storage profile> uv run python <path to this repo>/homework/homework-3/experiments/all_styles.py

One Spot Job, 50 pictures, about $0.30 to $0.40.
"""

import sys  # noqa: E402
from pathlib import Path  # noqa: E402

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "pipeline"))  # hw3_run

import csv

import hw3_run
import nose_test
from batch_jobs import SpotBatch, wait_for_jobs

STYLES = {'s01': ('watercolor-ink',
         'Classic picture-book watercolor and ink illustration',
         'A quiet forest clearing at dusk, soft teal and lavender washes. Loose expressive ink lines, '
         'transparent watercolor washes, white paper showing through, gentle granulation'),
 's02': ('midcentury-gouache',
         "Mid-century 1950s children's book illustration in gouache",
         'Stylized forest with simple geometric trees under a teal-to-lavender sky. Flat chalky colors, '
         'simple bold shapes, limited palette, slight print texture'),
 's03': ('colored-pencil',
         'Warm colored pencil illustration for a picture book',
         'A cozy forest clearing at twilight with fireflies. Visible grainy pencil strokes on toothy paper, '
         'soft layered shading, warm and tender'),
 's05': ('painterly-anime',
         'Lush hand-painted anime film still',
         'A magical forest clearing at golden-to-lavender dusk, glowing particles in the air. Richly painted '
         'background, soft cel-shaded characters, gentle wonder, cinematic light'),
 's06': ('clay-3d',
         'Soft 3D claymation-style render',
         'A miniature forest diorama at twilight with tiny glowing lanterns. Rounded toy-like shapes, '
         'visible clay texture and fingerprints, soft studio lighting, shallow depth of field'),
 's08': ('linocut',
         "Linocut print illustration for a children's book",
         'Stylized forest at night with a big round moon. Bold carved lines, three-color print in teal, '
         'lavender and cream, visible ink texture'),
 's09': ('needle-felt',
         'Needle-felted wool diorama photographed for a picture book',
         'Tiny felted forest with mushrooms and a twilight backdrop. Fuzzy wool fibers, handmade miniature, '
         'soft natural light, macro photo'),
 's10': ('risograph',
         "Risograph-printed children's book illustration",
         'A forest clearing at twilight. Two-tone teal and pink riso inks, grainy halftone texture, slight '
         'misregistration, playful flat shapes'),
 's11': ('chalk-pastel',
         'Soft chalk pastel illustration for a picture book',
         'A dreamy forest clearing at dusk, misty teal and lavender air. Powdery pastel strokes on dark '
         'paper, soft blended edges, glowing highlights'),
 's12': ('crayon-naive',
         "Naive children's crayon drawing style illustration, as if drawn by a talented kid",
         'A simple forest with a big smiling moon. Waxy crayon texture, wobbly outlines, bright happy '
         'colors, charming imperfections'),
 's13': ('stained-glass',
         'Stained glass window illustration',
         'A twilight forest in teal and lavender glass. Bold dark leading lines, jewel-toned glass, light '
         'shining through'),
 's14': ('embroidery',
         'Hand-embroidered textile illustration',
         'A twilight forest stitched in teal and lavender thread. Satin stitches and French knots on linen, '
         'visible thread texture'),
 's15': ('vintage-60s',
         "Vintage 1960s children's picture book illustration",
         'A cozy forest clearing at twilight. Warm muted printed colors, soft grain, gentle linework'),
 's16': ('sumi-ink',
         'Sumi-e ink and soft watercolor illustration',
         'A few misty trees at twilight. Minimal brushwork, lots of empty paper, calm and poetic'),
 's17': ('oil-painting',
         'Rich oil painting on canvas',
         'A cozy forest clearing at twilight. Visible impasto brushstrokes, warm glazes'),
 's18': ('papercraft-popup',
         '3D pop-up paper book scene',
         'A cozy forest clearing at twilight. Folded paper layers, soft shadows, photographed'),
 's19': ('ukiyo-e',
         'Japanese woodblock print',
         'A cozy forest clearing at twilight. Flat color areas, fine outlines, washi paper texture'),
 's20': ('art-nouveau',
         'Art Nouveau illustration',
         'A cozy forest clearing at twilight. Flowing organic lines, ornamental floral border, muted gold '
         'and teal'),
 's24': ('low-poly',
         'Isometric low-poly 3D render',
         'A cozy forest clearing at twilight. Faceted shapes, soft pastel lighting'),
 's25': ('knitted',
         'Knitted wool and crochet scene',
         'A cozy forest clearing at twilight. Visible yarn stitches, cozy and handmade'),
 's26': ('origami',
         'Folded origami paper scene',
         'A cozy forest clearing at twilight. Crisp creases, pastel papers, soft studio light'),
 's27': ('scandi-folk',
         'Scandinavian folk-art gouache illustration',
         'A cozy forest clearing at twilight. Decorative flowers, flat symmetric shapes'),
 's28': ('comic-ink',
         'Bold comic book illustration',
         'A cozy forest clearing at twilight. Strong ink lines, halftone dots, vibrant flat colors'),
 's29': ('flat-cartoon',
         "Modern flat children's TV cartoon",
         'A cozy forest clearing at twilight. Clean shapes, bright limited palette'),
 's30': ('pixel-16bit',
         '16-bit retro video game pixel art',
         'A cozy forest clearing at twilight. Limited palette, crisp pixels')}

if __name__ == "__main__":
    with (hw3_run.DATA / "orders.csv").open(newline="", encoding="utf-8") as f:
        orders = {o["id"]: o for o in csv.DictReader(f)}
    nose_test.STYLES = STYLES  # same prompt, different styles
    # Short wish and greeting: these are style tests, and a Job's injected files share a 64 KB limit.
    rows = [{**orders[k], "id": f"{s}-{k}", "wish": "Style test", "greeting": "Style test",
             "prompt": nose_test.prompt(s, orders[k])} for s in STYLES for k in ("k27", "k40")]
    assert len({r["prompt"] for r in rows}) == 50
    size = sum(len(",".join(r.values())) + 6 for r in rows) + (hw3_run.HERE / "pipeline" / "flux_worker.py").stat().st_size
    print("pictures:", len(rows), "injected, encoded:", size * 4 // 3, "bytes")
    assert size * 4 // 3 < 63_000
    batch = SpotBatch(hw3_run.BUCKET, run_id="hw3-flux-all-1")
    job = hw3_run.submit_worker(batch, "all", rows)
    print("Job:", job, flush=True)
    print(wait_for_jobs({"all": job}))
    out = hw3_run.HERE / "runs" / "flux-all-1"
    out.mkdir(parents=True, exist_ok=True)
    for r in rows:
        batch.image("all", r["id"]).save(out / f"{r['id']}-{STYLES[r['id'][:3]][0]}.png")
    print("DONE")
