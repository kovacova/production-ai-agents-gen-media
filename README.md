# Production AI Agents for Generative Media

My homework and capstone for the DataTalksClub course [Production AI Agents for Generative Media](https://github.com/DataTalksClub/production-ai-agents-for-media-generation).

<img src="hw3/runs/final-200/k120-frosty-blue.png" width="400" alt="A girl in a lilac dress with Pip in a snowy forest"> <img src="hw3/runs/final-200/k135-blush-lavender.png" width="400" alt="A child in an astronaut costume and plaid pajamas with Pip">

*Two of the 200 Christmas cards from [Homework 3](#homework-3-factory-scale-challenge), each showing a child with their gift and Pip (k120 and k135).*

## Homework 1: GPU Media Worker

**Idea:** Pip, the small glowing guardian spirit of *Hollow*, shown in 10 moods. It's the start of a consistent mascot set.

![Pip in 10 moods](hw1/runs/pip-grid.png)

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

- Notebook: [hw1/hw1-pip.ipynb](hw1/hw1-pip.ipynb)
- Images and timings: [hw1/runs/](hw1/runs/) ([metrics.json](hw1/runs/metrics.json))

## Homework 2: Media Agent

**Idea:** an agent that starts its own GPUs to make Leo's birthday card (a red bicycle), and a judge agent that reviews keyframes before any video is made.

![One of the keyframe options for Leo's card](hw2/out/jobs/images-20261214-102545/image-0.png)

| | |
|---|---|
| Agent model | GLM-5.3-Flash on Nebius Token Factory, with fallbacks |
| Image model | Sana 1600M, 832×480 |
| Run | Nebius Serverless AI Endpoint and Job, started by the agent |
| GPU | H100, spot, `eu-north1`, $2.07/h |

| Question | Answer |
|---|---|
| Q1. Tool calls in the Endpoint run | **3** (`start_endpoint`, `generate_image`, `stop_endpoint`) |
| Q2. Keyframe options made | **4** |
| Q3. Cost per image in the Job | **≈ $0.03** (208 s for 4 images, $0.119 per Job) |
| Q4. PASS count with the shorter brief | **2** |
| Q5. Verdicts matching the reference | **15** of 15 |
| Q6. Reviews with one batch | **2** (no PASS, so no video) |

- Notebooks: [hw2/hw2-03-gpu-tools.ipynb](hw2/hw2-03-gpu-tools.ipynb) (Q1–Q3) and [hw2/hw2-04-judge-loop.ipynb](hw2/hw2-04-judge-loop.ipynb) (Q4–Q6)
- Generated images and timings: [hw2/out/](hw2/out/) ([metrics.json](hw2/out/jobs/images-20261214-102545/metrics.json))
- The helper scripts and the images in [hw2/judge-fixtures/](hw2/judge-fixtures/) come from the course.

## Homework 3: Factory Scale Challenge

**Idea:** Pip, the little ghost bunny from Homework 1, brings every child their Christmas gift. Each of the 200 orders gets a misty snowy watercolor card: the child using their gift, Pip floating beside them, lanterns, candles and soft bokeh, and white space on top for a greeting.

![All 200 final pictures, grouped by palette](hw3/runs/final-200/contact-sheet.jpg)

| | |
|---|---|
| Image model | FLUX.2 klein 4B (Apache 2.0), with Pip's reference picture, 512×512, 4 steps |
| Worker | The course's Module 1 worker, with only the drawing step swapped for FLUX ([flux_worker.py](hw3/flux_worker.py)) |
| Run | 9 Nebius Serverless AI Jobs: 8 groups of 25, plus the replacement for the interrupted group |
| GPU | H100, Spot (`--preemptible --follows-spot-price`), `eu-north1`, $2.15/h (Nebius price list at launch) |
| Limits, set before launch | Budget $6, deadline 150 min, minimum judge pass rate 30% after 25 reviews |
| Palettes | Six palettes, one per order from a hash of its ID. Frosty blue gets a double share (52 of 200). |

| Question | Answer |
|---|---|
| Q1. Minutes from the first Job submission to the end of the run | **45.4** |
| Q2. Most Spot Jobs running at the same time | **2** |
| Q3. Estimated cost, including recovery and reviews | **$2.77** (GPU $2.7556 for 1.28 GPU hours + judge $0.0166) |
| Q4. Saved pictures the replacement drew again | **0** |

**Outcome:** all groups finished within the limits. 200 of 200 orders have a complete PNG, and the homework judge (`review_picture` with my brief) passed 170 of 200.

**Proof of resume:** group `g01` was cancelled after 5 pictures. k01 to k05 were saved, with their SHA-256 fingerprints. The replacement Job got only k06 to k25, and its illustration timings show it drew exactly those 20. None of the 5 were redrawn, and their fingerprints were unchanged after recovery ([before-resume.json](hw3/runs/hw3-pip/before-resume.json), [details.json](hw3/runs/hw3-pip/details.json)).

**Cost per Job:** each Job took about 8.5 minutes for 25 pictures, startup included (about $0.30). The interrupted Job cost $0.35, because it waited a minute to be cancelled.

**My own stricter eval** ([eval_pip.py](hw3/eval_pip.py), rubric v6) passes 102 of 200. Pip looks like Pip in 98% of the pictures, and none of them have legs or arms. Most of the fails are older children who look too young: 54 of the 73 teenagers. 12 pictures show the wrong gift, mostly for vague gift names.

- Notebook: [hw3/hw3-pip.ipynb](hw3/hw3-pip.ipynb). The run itself: [hw3_run.py](hw3/hw3_run.py)
- Results: [summary.json](hw3/runs/hw3-pip/summary.json) and [details.json](hw3/runs/hw3-pip/details.json)
- All 200 pictures: [hw3/runs/final-200/](hw3/runs/final-200/)
- Every test picture, with both judges' scores and my stars: [gallery](hw3/runs/gallery.html) (download it and open it in a browser)
- Error analysis of the final 200, by failure type, palette and age, plus where the two judges disagree and the top 5 fixes: [ERROR-ANALYSIS.md](hw3/ERROR-ANALYSIS.md)
- How the prompt and style developed over 11 rounds, with the failures each round found: [PROMPT-NOTES.md](hw3/PROMPT-NOTES.md)

## Capstone

In planning. It will live in [capstone/](capstone/).
