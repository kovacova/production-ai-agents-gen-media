"""Run inside the course worker container: the Module 1 worker, drawing with FLUX.2 klein 4B.

The course image draws with Sana from text alone. This script keeps the course worker
(`batch_inference.run`: card.json, illustration.png and metrics_batch.json in the same places),
and swaps only the illustration model for FLUX.2 klein 4B (Apache 2.0), which can take a
reference image. Pip's reference picture is read from the mounted bucket.

    python /app/flux_worker.py CSV OUT N PAUSE_AFTER REF REGION PLATFORM PRESET

PAUSE_AFTER > 0 makes the worker wait for cancellation after that many saved pictures
(the same idea as lesson 3.2's pause_worker.py). 0 means draw everything.
"""

import hashlib
import signal
import sys
from pathlib import Path

import batch_inference as worker
from PIL import Image

MODEL = "black-forest-labs/FLUX.2-klein-4B"
SIZE = 512  # same as the Sana worker, so review_picture's size check still applies
STEPS = 4  # klein is step-distilled
GUIDANCE = 1.0  # ignored by the distilled model


def main(csv: str, out: str, n: str, pause_after: str, ref: str, region: str,
         platform: str, preset: str) -> None:
    pause_after_n = int(pause_after)
    reference = Image.open(ref).convert("RGB")
    reference.thumbnail((768, 768))
    saved = {"count": 0}

    def load_flux():
        import torch
        from diffusers import Flux2KleinPipeline

        pipe = Flux2KleinPipeline.from_pretrained(MODEL, torch_dtype=torch.bfloat16).to("cuda")
        pipe.set_progress_bar_config(disable=True)
        return pipe

    def draw_flux(pipe, prompt: str) -> Image.Image:
        # The worker saves each picture before asking for the next one, so pausing here
        # means exactly `pause_after` complete PNGs are in the bucket.
        if pause_after_n and saved["count"] == pause_after_n:
            worker.log(f"Paused after {pause_after_n} pictures. Cancel this Job from the notebook.")
            signal.pause()
        import torch

        seed = int(hashlib.sha256(prompt.encode()).hexdigest()[:8], 16)
        generator = torch.Generator(device="cuda").manual_seed(seed)
        picture = pipe(
            image=[reference],
            prompt=prompt,
            height=SIZE,
            width=SIZE,
            num_inference_steps=STEPS,
            guidance_scale=GUIDANCE,
            generator=generator,
        ).images[0]
        saved["count"] += 1
        return picture

    # run() looks these up at call time, so the rest of the course worker is unchanged.
    worker.load_image_model = load_flux
    worker.draw_illustration = draw_flux
    worker.run(
        n=int(n),
        out=Path(out),
        steps=(worker.Step.TEXT, worker.Step.ILLUSTRATION),
        kids_csv=Path(csv),
        region=region,
        platform=platform,
        preset=preset,
        billing=worker.Billing.PREEMPTIBLE,
    )


if __name__ == "__main__":
    main(*sys.argv[1:9])
