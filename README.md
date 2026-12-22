# Production AI Agents for Generative Media

My homework and capstone for the DataTalksClub course [Production AI Agents for Generative Media](https://github.com/DataTalksClub/production-ai-agents-for-media-generation). Every homework stars Pip, the little ghost bunny mascot of my project *Hollow*.

<img src="homework/homework-3/runs/final-200/k120-frosty-blue.png" width="400" alt="A girl in a lilac dress with Pip in a snowy forest"> <img src="homework/homework-3/runs/final-200/k135-blush-lavender.png" width="400" alt="A child in an astronaut costume and plaid pajamas with Pip">

*Two of the 200 Christmas cards from [Homework 3](homework/homework-3/): each shows a child with their gift and Pip.*

## Homework

| | Topic | What I built | Key result |
|---|---|---|---|
| [Homework 1](homework/homework-1/) | GPU media worker | Pip in 10 moods, from Sana 1600M on a Nebius serverless L40S endpoint | 4.03 s median per image, about $0.001 per image at 1,000 images |
| [Homework 2](homework/homework-2/) | Media agent | An agent that starts its own GPUs to make a birthday card, and a judge agent that reviews keyframes before any video is made | 15 of 15 judge verdicts match the reference |
| [Homework 3](homework/homework-3/) | Factory scale | 200 personalized Christmas cards on Nebius Spot H100 Jobs with FLUX.2 klein and a Pip reference image, a planned interruption and resume, two judges and an error analysis | 200 of 200 done in 45 min for $2.77, with 0 pictures redrawn after the resume. The whole homework, previews included: about $7.54 billed |

### Homework 1: GPU Media Worker

Pip, the glowing guardian spirit of *Hollow*, in 10 moods, as the start of a consistent mascot set. Sana 1600M runs on a Nebius Serverless AI endpoint (preemptible L40S) and is called from my laptop. Includes the cost model per asset (`F / N + c`). [Read more](homework/homework-1/)

### Homework 2: Media Agent

An agent (GLM on Nebius Token Factory) that starts and stops its own GPU endpoint and Job to make Leo's birthday card, plus a judge agent that reviews the keyframes before any video gets made. [Read more](homework/homework-2/)

### Homework 3: Factory Scale Challenge

Pip brings 200 children their Christmas gifts. Each order gets a misty watercolor card in one of six palettes, drawn by FLUX.2 klein 4B with Pip's reference picture on 9 Spot H100 Jobs. One Job is cancelled on purpose after 5 pictures, and a replacement draws only the missing 20, with fingerprints to prove nothing was redrawn. Every picture is reviewed by the course judge and by my own stricter eval, and an error analysis compares them. Twelve rounds of prompt and style tests led to the final look. [Read more](homework/homework-3/)

![All 200 final cards, grouped by palette](homework/homework-3/runs/final-200/contact-sheet.jpg)

## Capstone

In planning. It will live in [capstone/](capstone/).

## Layout

```
homework/
  homework-1/   notebook, images and timings
  homework-2/   notebooks, agent and GPU helpers, generated keyframes
  homework-3/   run script, FLUX worker, eval, notebook, notes, all pictures and results
capstone/       planned
hw1/ hw2/ hw3/  copies of the submitted notebooks and notes at their original links, kept until grading is done
```
