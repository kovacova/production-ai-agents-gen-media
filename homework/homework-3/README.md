# Homework 3: Factory Scale Challenge

**Idea:** Pip, the little ghost bunny from Homework 1, brings every child their Christmas gift. Each of the 200 orders gets a misty snowy watercolor card: the child using their gift, Pip floating beside them, lanterns, candles and soft bokeh, and white space on top for a greeting.

![All 200 final pictures, grouped by palette](runs/final-200/contact-sheet.jpg)

| | |
|---|---|
| Image model | FLUX.2 klein 4B (Apache 2.0), with Pip's reference picture, 512×512, 4 steps |
| Worker | The course's Module 1 worker, with only the drawing step swapped for FLUX ([flux_worker.py](pipeline/flux_worker.py)) |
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

### What Homework 3 cost in total

Q3 covers only the final run, as the homework asks. This is everything, previews and style tests included.

| Part | Cost | Source |
|---|---|---|
| Final run, H100 Spot | ≈ $1.82 billed ($2.76 estimated, 1.28 GPU hours) | Nebius usage, and [details.json](runs/hw3-pip/details.json) |
| Final run, class judge | $0.017 (200 reviews, included in the Token Factory row) | Token counts in details.json |
| All preview and style rounds, H100 Spot | ≈ $5.48 billed (about 15 test Jobs) | Nebius usage before the final run |
| All judges and evals on Token Factory | ≈ $0.21: 1,536 calls, 1.59 M tokens in, 0.17 M out | Cached results, at Gemma 3 27B's list price ($0.10 / $0.30 per M) |
| Object storage | $0.03 | Nebius usage |
| **Total** | **≈ $7.54** | |

The Token Factory row counts 336 class-judge reviews across all rounds, 785 strict-eval scores (rubrics v1 to v6) and 200 focused Pip checks. It's a floor: a few calls that failed and were retried aren't cached.

**Estimate vs. invoice:** the run script counts each Job from creation to its last picture, at the Spot price at launch. Nebius billed less for the final run ($1.82 against $2.76), likely because queueing and startup time before the GPU starts aren't billed. Q3 stays at the submitted $2.77.

**Outcome:** all groups finished within the limits. 200 of 200 orders have a complete PNG, and the homework judge (`review_picture` with my brief) passed 170 of 200.

**Proof of resume:** group `g01` was cancelled after 5 pictures. k01 to k05 were saved, with their SHA-256 fingerprints. The replacement Job got only k06 to k25, and its illustration timings show it drew exactly those 20. None of the 5 were redrawn, and their fingerprints were unchanged after recovery ([before-resume.json](runs/hw3-pip/before-resume.json), [details.json](runs/hw3-pip/details.json)).

**Cost per Job:** each Job took about 8.5 minutes for 25 pictures, startup included (about $0.30). The interrupted Job cost $0.35, because it waited a minute to be cancelled.

**My own stricter eval** ([eval_pip.py](evals/eval_pip.py), rubric v6) passes 102 of 200. Pip looks like Pip in 98% of the pictures, and none of them have legs or arms. Most of the fails are older children who look too young: 54 of the 73 teenagers. 12 pictures show the wrong gift, mostly for vague gift names.

- Notebook: [hw3-pip.ipynb](hw3-pip.ipynb). The run itself: [hw3_run.py](pipeline/hw3_run.py)
- Results: [summary.json](runs/hw3-pip/summary.json) and [details.json](runs/hw3-pip/details.json)
- All 200 pictures: [runs/final-200/](runs/final-200/)
- Every test picture, with both judges' scores and my stars: [gallery](runs/gallery.html) (download it and open it in a browser)
- Error analysis of the final 200, by failure type, palette and age, plus where the two judges disagree and the top 5 fixes: [ERROR-ANALYSIS.md](ERROR-ANALYSIS.md)
- How the prompt and style developed over 11 rounds, with the failures each round found: [PROMPT-NOTES.md](PROMPT-NOTES.md)

## Folder layout

```
hw3-pip.ipynb       the notebook: orders, previews, the full run and the results
PROMPT-NOTES.md     how the prompt and style developed, round by round
ERROR-ANALYSIS.md   what went wrong in the final 200, and the fixes
pipeline/           the run itself: hw3_run.py (runner), flux_worker.py, final_pictures.py, gallery.py
evals/              eval_pip.py (strict eval), pip_check.py (Pip-only pass), judge_rounds.py
experiments/        the one-off style and prompt tests behind each preview round
data/               orders.csv, the course's kids-200-original.csv, Pip's reference picture
runs/               every picture, contact sheet, review and summary
```

[Back to the repo overview](../../README.md)
