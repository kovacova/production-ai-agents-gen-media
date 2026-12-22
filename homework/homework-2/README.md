# Homework 2: Media Agent

**Idea:** an agent that starts its own GPUs to make Leo's birthday card (a red bicycle), and a judge agent that reviews keyframes before any video is made.

![One of the keyframe options for Leo's card](out/jobs/images-20261214-102545/image-0.png)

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

- Notebooks: [hw2-03-gpu-tools.ipynb](hw2-03-gpu-tools.ipynb) (Q1–Q3) and [hw2-04-judge-loop.ipynb](hw2-04-judge-loop.ipynb) (Q4–Q6)
- Generated images and timings: [out/](out/) ([metrics.json](out/jobs/images-20261214-102545/metrics.json))
- The helper scripts and the images in [judge-fixtures/](judge-fixtures/) come from the course.

[Back to the repo overview](../../README.md)
