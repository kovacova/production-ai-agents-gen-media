# Homework 1: GPU Media Worker

**Idea:** Pip, the small glowing guardian spirit of *Hollow*, shown in 10 moods. It's the start of a consistent mascot set.

![Pip in 10 moods](runs/pip-grid.png)

| | |
|---|---|
| Model | Sana 1600M (`Efficient-Large-Model/Sana_1600M_1024px_diffusers`) |
| Modality | Image, 512×512 |
| Run | Nebius Serverless AI Endpoint, called from my laptop |
| GPU | L40S, preemptible, `eu-north1`, $0.81/h |
| Median generation time | **4.03 s** per image (10 images, one run, warm-up excluded) |
| Projected cost per asset at N = 1000 | **≈ $0.00097** |

The cost per asset at N = 1000 is `F / N + c`:
- `F` is the startup plus model load, about 300 s (an estimate) at $0.81/h, so $0.0675 per run.
- `c` is the median generation time at $0.81/h, so $0.000906 per image.

- Notebook: [hw1-pip.ipynb](hw1-pip.ipynb)
- Images and timings: [runs/](runs/) ([metrics.json](runs/metrics.json))

[Back to the repo overview](../../README.md)
