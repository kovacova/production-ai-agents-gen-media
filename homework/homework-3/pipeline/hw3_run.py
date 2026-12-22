"""Homework 3: Factory Scale Challenge. Pip storybook illustrations for 200 orders.

Runs from the root of the course repository, with this repo cloned inside it or next to it:

    export BUCKET=<your bucket>  AWS_PROFILE=<storage profile>  SPOT_RATE=<USD per H100 Spot hour>
    uv run python <path to this repo>/homework/homework-3/pipeline/hw3_run.py

What it does:
1. Splits the 200 orders in data/orders.csv into 8 groups of 25.
2. Runs the groups on Spot H100 Jobs (`--preemptible --follows-spot-price`, 1 h timeout),
   at most PARALLEL at a time. Group g01 uses lesson 3.2's pausing worker. After 5 pictures
   reach the bucket, the script cancels that Job, saves the IDs and SHA-256 fingerprints of the
   complete PNGs, and gives a replacement Job only the missing orders.
3. Reviews every saved picture with lesson 3.3's `review_picture` against a per-order brief.
4. Enforces a budget, a deadline and a minimum judge pass rate, chosen before launch.
5. Writes runs/<run>/summary.json (homework template) and details.json (all evidence).

Rerunning with the same RUN_NAME reuses the Job receipts, so nothing is submitted twice.
"""

from __future__ import annotations

import asyncio
import csv
import hashlib
import io
import json
import os
import sys
import time
from datetime import UTC, datetime
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]  # the homework-3 folder
DATA = HERE / "data"
# This repo is cloned inside the course repo, or next to it.
COURSE = next(
    (p for p in [*(c for base in HERE.parents
                   for c in (base, base / "production-ai-agents-for-media-generation")), Path.cwd()]
     if (p / "03-batch-media-generation-at-scale").is_dir()),
    Path.cwd(),
)
CODE = COURSE / "03-batch-media-generation-at-scale" / "code"
if not CODE.is_dir():
    sys.exit("Run this from the root of the course repository.")
sys.path.insert(0, str(CODE))
sys.path.insert(0, str(COURSE / "01-consistent-media-generation-on-serverless-gpus" / "code"))

from PIL import Image  # noqa: E402

from batch_costs import review_picture  # noqa: E402
from batch_jobs import TERMINAL, SpotBatch  # noqa: E402
import module2  # noqa: E402
from module2 import LLMPrice, check_judge_account  # noqa: E402
from spot_resume import (  # noqa: E402
    cancel_and_wait,
    drawn_order_ids,
    fingerprints,
    finished_time,
    first_snapshot,
    job_info,
    picture_keys,
    submit_pausing_worker,
)

_course_live_judge = getattr(module2.live_judge, "course_version", module2.live_judge)


def live_judge():
    """The course judge, sending one system message. Gemma's server rejects two in a row."""
    judge = _course_live_judge()
    model = judge.model
    judge.model = type(model)(
        model.model_name,
        provider=model._provider,
        profile={**model.profile, "openai_chat_supports_multiple_system_messages": False},
    )
    return judge


live_judge.course_version = _course_live_judge
module2.live_judge = live_judge  # so the notebook's own import gets it too

# ---- Limits and settings, chosen before launch ------------------------------------------------
RUN_NAME = os.getenv("RUN_NAME", "hw3-pip")
BUCKET = os.environ["BUCKET"]
PARALLEL = int(os.getenv("PARALLEL", "2"))  # free preemptible VM slots in the region
GROUP_SIZE = 25
INTERRUPTED = "g01"
PAUSE_AFTER = 5
SPOT_RATE = float(os.getenv("SPOT_RATE", "2.07"))  # USD per Spot H100 hour (1gpu-16vcpu-200gb)
JUDGE_PRICE = LLMPrice(input_per_m=0.10, output_per_m=0.30)  # Gemma 3 27B list price
BUDGET_USD = float(os.getenv("BUDGET_USD", "8.00"))
# "flux": FLUX.2 klein 4B with Pip's reference picture (flux_worker.py). "sana": the course worker.
WORKER = os.getenv("WORKER", "flux")
PIP_REFERENCE = Path(os.getenv("PIP_REFERENCE", str(DATA / "pip-reference.png")))
DEADLINE_MIN = float(os.getenv("DEADLINE_MIN", "150"))
MIN_PASS_RATE = float(os.getenv("MIN_PASS_RATE", "0.30"))
MIN_REVIEWS_FOR_PASS_CHECK = 25
EXPECTED_JOB_MIN = 15  # startup + model download and load + 25 pictures
POLL_S = 15
REVIEW_CONCURRENCY = 4

OUT = HERE / "runs" / RUN_NAME
OUT.mkdir(parents=True, exist_ok=True)


def log(message: str) -> None:
    print(f"{datetime.now().strftime('%H:%M:%S')} {message}", flush=True)


def now() -> datetime:
    return datetime.now(UTC)


def read_orders() -> list[dict[str, str]]:
    with (DATA / "orders.csv").open(newline="", encoding="utf-8") as stream:
        return list(csv.DictReader(stream))


def hero_gift(wishlist: str) -> str:
    """The first gift on the list is the one the child uses in the scene."""
    gift = wishlist.split(",")[0].strip().lower()
    for article in ("a ", "an ", "the "):
        if gift.startswith(article):
            return gift[len(article):]
    return gift


def submit_worker(batch: SpotBatch, label: str, rows: list[dict[str, str]],
                  pause_after: int = 0) -> str:
    """Submit one Job with the chosen worker. pause_after > 0 waits for cancellation."""
    if WORKER == "sana":
        if pause_after:
            return submit_pausing_worker(batch, label, rows, pause_after)
        return batch.submit(label, rows)
    if not PIP_REFERENCE.is_file():
        raise FileNotFoundError(f"Pip's reference picture is missing: {PIP_REFERENCE}")
    from batch_jobs import PLATFORM, PRESET

    # Injected files share a 64 KB limit per Job, so Pip goes through the bucket, mounted at /data.
    reference_key = f"{batch.prefix}/pip-reference.png"
    batch.s3.put_object(Bucket=batch.bucket, Key=reference_key, Body=PIP_REFERENCE.read_bytes(),
                        ContentType="image/png")
    command = (
        f"/app/flux_worker.py /inputs/kids.csv /data/{batch.prefix}/{label} {len(rows)} "
        f"{pause_after} /data/{reference_key} {batch.region} {PLATFORM} {PRESET}"
    )
    files = ((HERE / "pipeline" / "flux_worker.py", "/app/flux_worker.py"),)
    return batch.submit(label, rows, worker_command=command, extra_files=files)


def brief_for(order: dict[str, str]) -> str:
    """The judge's checklist. The notebook can replace this before the run."""
    return (
        f"Storybook scene: {order['prompt']}\n"
        f"Must show: a child using this gift: {hero_gift(order['wishlist'])}.\n"
        "Must not show: lettering or logos."
    )


def save(name: str, value: object) -> None:
    (OUT / name).write_text(json.dumps(value, indent=2, sort_keys=False) + "\n")


class Run:
    def __init__(self, batch: SpotBatch, orders: list[dict[str, str]]) -> None:
        self.batch = batch
        self.orders = orders
        self.by_id = {o["id"]: o for o in orders}
        state_file = OUT / "state.json"
        self.state = json.loads(state_file.read_text()) if state_file.exists() else {}
        self.state.setdefault("jobs", {})  # label -> {job_id, ids, kind}
        self.state.setdefault("observed_end", {})  # label -> first time seen terminal
        self.state.setdefault("stop_reason", None)
        self.groups = {
            f"g{n + 1:02d}": orders[start : start + GROUP_SIZE]
            for n, start in enumerate(range(0, len(orders), GROUP_SIZE))
        }
        self.queue = [g for g in self.groups if g not in self.labels_for_groups()]
        self.reviews: dict[str, dict] = {}  # order id -> review
        self.review_tasks: list[asyncio.Task] = []
        self.reviewed_labels: set[str] = set()  # cached verdicts make re-reviews free
        self.sem = asyncio.Semaphore(REVIEW_CONCURRENCY)
        self.judge = live_judge()
        self.before: dict | None = None

    # -- bookkeeping ---------------------------------------------------------------------------
    def persist(self) -> None:
        save("state.json", self.state)

    def labels_for_groups(self) -> set[str]:
        return {meta["group"] for meta in self.state["jobs"].values()}

    def active(self) -> dict[str, str]:
        return {
            label: meta["job_id"]
            for label, meta in self.state["jobs"].items()
            if label not in self.state["observed_end"]
        }

    def first_submit(self) -> datetime | None:
        times = [datetime.fromisoformat(m["submitted"]) for m in self.state["jobs"].values()]
        return min(times) if times else None

    def gpu_seconds_so_far(self) -> float:
        total = 0.0
        for label, meta in self.state["jobs"].items():
            start = datetime.fromisoformat(meta["submitted"])
            end = self.state["observed_end"].get(label)
            total += ((datetime.fromisoformat(end) if end else now()) - start).total_seconds()
        return total

    def judge_usd(self) -> float:
        return sum(
            JUDGE_PRICE.cost(r.get("tokens_in", 0), r.get("tokens_out", 0))
            for r in self.reviews.values()
        )

    def spend(self) -> float:
        return self.gpu_seconds_so_far() / 3600 * SPOT_RATE + self.judge_usd()

    # -- submission ----------------------------------------------------------------------------
    def submit(self, label: str, group: str, rows: list[dict[str, str]], kind: str) -> None:
        if label in self.state["jobs"]:
            return
        job_id = submit_worker(self.batch, label, rows, PAUSE_AFTER if kind == "pausing" else 0)
        self.state["jobs"][label] = {
            "job_id": job_id,
            "group": group,
            "kind": kind,
            "ids": [r["id"] for r in rows],
            "submitted": now().isoformat(),
        }
        self.persist()
        log(f"submitted {label} ({kind}, {len(rows)} orders) -> {job_id}")

    def fill_slots(self) -> None:
        if self.state["stop_reason"]:
            return
        while self.queue and len(self.active()) < PARALLEL:
            group = self.queue.pop(0)
            rows = self.groups[group]
            if group == INTERRUPTED:
                self.submit(f"{group}-first", group, rows, "pausing")
            else:
                self.submit(group, group, rows, "standard")

    # -- the interruption ----------------------------------------------------------------------
    def check_interruption(self) -> None:
        label = f"{INTERRUPTED}-first"
        meta = self.state["jobs"].get(label)
        if not meta or f"{INTERRUPTED}-resume" in self.state["jobs"]:
            return
        state = job_info(meta["job_id"])["status"]["state"]
        count = sum(1 for _ in picture_keys(self.batch, label))
        if count < PAUSE_AFTER and state not in TERMINAL:
            return
        log(f"{label}: {count} pictures in the bucket, state {state}. Cancelling.")
        final = cancel_and_wait(meta["job_id"], label)
        self.state["observed_end"].setdefault(label, now().isoformat())
        self.before = first_snapshot(self.batch, label)  # before-resume.json in the bucket
        save("before-resume.json", self.before)
        log(f"{label} stopped ({final}). Saved complete PNGs: {sorted(self.before)}")
        remaining = [r for r in self.groups[INTERRUPTED] if r["id"] not in self.before]
        self.persist()
        # The replacement takes the next free slot, ahead of the remaining groups.
        if len(self.active()) < PARALLEL and not self.state["stop_reason"]:
            self.submit(f"{INTERRUPTED}-resume", INTERRUPTED, remaining, "replacement")
        else:
            self.state["pending_resume"] = [r["id"] for r in remaining]
            self.persist()

    def submit_pending_resume(self) -> None:
        ids = self.state.get("pending_resume")
        if ids and len(self.active()) < PARALLEL and not self.state["stop_reason"]:
            rows = [self.by_id[i] for i in ids]
            self.submit(f"{INTERRUPTED}-resume", INTERRUPTED, rows, "replacement")
            self.state.pop("pending_resume")
            self.persist()

    # -- reviews -------------------------------------------------------------------------------
    async def review_one(self, label: str, job_id: str, order: dict[str, str]) -> None:
        async with self.sem:
            try:
                result = await review_picture(
                    self.batch, label, job_id, order, self.judge, brief=brief_for(order)
                )
            except Exception as exc:  # keep going; the error is recorded
                result = {"id": order["id"], "verdict": "ERROR", "reasons": [repr(exc)]}
            result["label"] = label
            if result["verdict"] != "MISSING":
                self.reviews[order["id"]] = result
            log(f"review {label} {order['id']} {result['verdict']}")

    def schedule_reviews(self, label: str) -> None:
        if label in self.reviewed_labels:
            return
        meta = self.state["jobs"][label]
        ids = meta["ids"]
        if meta["kind"] == "pausing":
            before = self.before or first_snapshot(self.batch, label)
            ids = [i for i in ids if i in before]
        for order_id in ids:
            self.review_tasks.append(
                asyncio.create_task(self.review_one(label, meta["job_id"], self.by_id[order_id]))
            )
        self.reviewed_labels.add(label)

    # -- recovery for real Spot losses on other groups -----------------------------------------
    def maybe_retry(self, label: str, state: str) -> None:
        meta = self.state["jobs"][label]
        if state == "COMPLETED" or meta["kind"] != "standard":
            return
        done = fingerprints(self.batch, label)
        missing = [self.by_id[i] for i in meta["ids"] if i not in done]
        if missing and not self.state["stop_reason"]:
            log(f"{label} ended {state} with {len(missing)} missing. Queuing one recovery Job.")
            self.submit(f"{label}-retry", meta["group"], missing, "recovery")

    # -- limits --------------------------------------------------------------------------------
    def check_limits(self) -> None:
        if self.state["stop_reason"]:
            return
        start = self.first_submit()
        reason = None
        if start and (now() - start).total_seconds() / 60 > DEADLINE_MIN:
            reason = f"deadline of {DEADLINE_MIN:.0f} min reached"
        elif self.spend() > BUDGET_USD:
            reason = f"budget of ${BUDGET_USD:.2f} reached"
        else:
            judged = [r for r in self.reviews.values() if r["verdict"] not in {"MISSING", "INVALID"}]
            if len(judged) >= MIN_REVIEWS_FOR_PASS_CHECK:
                rate = sum(r["verdict"] == "PASS" for r in judged) / len(judged)
                if rate < MIN_PASS_RATE:
                    reason = (
                        f"judge pass rate {rate:.0%} below the {MIN_PASS_RATE:.0%} floor "
                        f"after {len(judged)} reviews"
                    )
        if reason:
            log(f"STOP: {reason}. No new Jobs will be submitted.")
            self.state["stop_reason"] = reason
            self.queue.clear()
            self.state.pop("pending_resume", None)
            if "deadline" in reason or "budget" in reason:
                for label, job_id in self.active().items():
                    log(f"cancelling {label} {job_id}")
                    cancel_and_wait(job_id, label)
                    self.state["observed_end"].setdefault(label, now().isoformat())
            self.persist()

    # -- main loop -----------------------------------------------------------------------------
    async def run(self) -> None:
        estimate = 9 * EXPECTED_JOB_MIN / 60 * SPOT_RATE + 200 * 0.0004
        log(f"Pre-launch estimate ${estimate:.2f} against a ${BUDGET_USD:.2f} budget.")
        if estimate > BUDGET_USD:
            raise SystemExit("The estimate is over budget. Raise BUDGET_USD or lower the rate.")
        if self.before is None and f"{INTERRUPTED}-resume" in self.state["jobs"]:
            self.before = first_snapshot(self.batch, f"{INTERRUPTED}-first")
        self.fill_slots()
        while True:
            self.check_interruption()
            for label, job_id in list(self.active().items()):
                state = job_info(job_id)["status"]["state"]
                if state in TERMINAL:
                    self.state["observed_end"][label] = now().isoformat()
                    self.persist()
                    log(f"{label} {job_id} {state}")
                    self.maybe_retry(label, state)
            for label in self.state["jobs"]:
                if label in self.state["observed_end"]:
                    self.schedule_reviews(label)
            await asyncio.sleep(0)  # let reviews progress
            self.check_limits()
            self.submit_pending_resume()
            self.fill_slots()
            if not self.active() and not self.queue and not self.state.get("pending_resume"):
                break
            await asyncio.sleep(POLL_S)
        log("All Jobs finished. Waiting for the last reviews.")
        if self.review_tasks:
            await asyncio.gather(*self.review_tasks)
        self.state["run_end"] = now().isoformat()
        self.persist()
        self.report()

    # -- report --------------------------------------------------------------------------------
    def report(self) -> None:
        jobs = {}
        intervals = []
        gpu_seconds = 0.0
        for label, meta in self.state["jobs"].items():
            job = job_info(meta["job_id"])
            created = datetime.fromisoformat(job["metadata"]["created_at"])
            try:
                fallback = "before-resume.json" if meta["kind"] == "pausing" else None
                finished = finished_time(self.batch, label, job, fallback_key=fallback)
            except ValueError:
                finished = datetime.fromisoformat(self.state["observed_end"][label])
            seconds = (finished - created).total_seconds()
            gpu_seconds += seconds
            intervals.append((created, finished))
            jobs[label] = {
                "job_id": meta["job_id"],
                "kind": meta["kind"],
                "state": job["status"]["state"],
                "orders": len(meta["ids"]),
                "created_at": created.isoformat(),
                "finished_at": finished.isoformat(),
                "elapsed_s": round(seconds, 1),
                "gpu_usd": round(seconds / 3600 * SPOT_RATE, 4),
            }
        events = sorted([(s, 1) for s, _ in intervals] + [(e, -1) for _, e in intervals])
        peak = running = 0
        for _, step in events:
            running += step
            peak = max(peak, running)

        # Complete, readable PNGs across every attempt.
        complete: dict[str, dict] = {}
        for label in self.state["jobs"]:
            for order_id, info in fingerprints(self.batch, label).items():
                complete.setdefault(order_id, {**info, "label": label})

        before = self.before or first_snapshot(self.batch, f"{INTERRUPTED}-first")
        after = fingerprints(self.batch, f"{INTERRUPTED}-first")
        unchanged = {
            i: before[i]["sha256"] == after.get(i, {}).get("sha256")
            and before[i]["last_modified"] == after.get(i, {}).get("last_modified")
            for i in before
        }
        resume_label = f"{INTERRUPTED}-resume"
        drawn = (
            drawn_order_ids(self.batch, resume_label)
            if resume_label in self.state["jobs"]
            else set()
        )
        redrawn = sorted(drawn & set(before))

        judged = [r for r in self.reviews.values() if r["verdict"] not in {"MISSING", "INVALID"}]
        accepted = sum(r["verdict"] == "PASS" for r in judged)
        tokens_in = sum(r.get("tokens_in", 0) for r in self.reviews.values())
        tokens_out = sum(r.get("tokens_out", 0) for r in self.reviews.values())
        judge_usd = JUDGE_PRICE.cost(tokens_in, tokens_out)
        gpu_usd = gpu_seconds / 3600 * SPOT_RATE
        total = gpu_usd + judge_usd
        start = min(s for s, _ in intervals)
        end = datetime.fromisoformat(self.state["run_end"])
        last_job_end = max(e for _, e in intervals)

        stop = self.state["stop_reason"]
        outcome = (
            f"Stopped early: {stop}. {len(complete)} of 200 orders have a complete PNG."
            if stop
            else f"Finished all groups within limits. {len(complete)} of 200 orders have a "
            f"complete PNG; {accepted} of {len(judged)} reviewed pictures passed the judge."
        )
        summary = {
            "records": len(self.orders),
            "completed_records": len(complete),
            "outcome": outcome,
            "job_ids": [m["job_id"] for m in self.state["jobs"].values()],
            "peak_parallel_jobs": peak,
            "actual_wall_min": round((end - start).total_seconds() / 60, 1),
            "total_cost_usd": round(total, 4),
            "accepted_illustrations": accepted,
            "reviewed_illustrations": len(judged),
            "completed_before_interruption": sorted(before),
            "generated_on_resume": sorted(drawn),
            "regenerated_count": len(redrawn),
        }
        details = {
            "run_name": RUN_NAME,
            "limits": {
                "budget_usd": BUDGET_USD,
                "deadline_min": DEADLINE_MIN,
                "min_pass_rate": MIN_PASS_RATE,
                "min_reviews_before_pass_check": MIN_REVIEWS_FOR_PASS_CHECK,
                "parallel_jobs": PARALLEL,
            },
            "worker": WORKER,
            "image_model": "black-forest-labs/FLUX.2-klein-4B" if WORKER == "flux" else "Sana 1600M",
            "stop_reason": stop,
            "prices": {
                "spot_usd_per_hour": SPOT_RATE,
                "judge_usd_per_million": JUDGE_PRICE.model_dump(),
            },
            "first_submission": start.isoformat(),
            "last_job_finished": last_job_end.isoformat(),
            "run_end_after_reviews": end.isoformat(),
            "jobs_wall_min": round((last_job_end - start).total_seconds() / 60, 1),
            "gpu_hours": round(gpu_seconds / 3600, 4),
            "gpu_usd": round(gpu_usd, 4),
            "judge_tokens": {"in": tokens_in, "out": tokens_out},
            "judge_usd": round(judge_usd, 4),
            "jobs": jobs,
            "interruption": {
                "interrupted_job": f"{INTERRUPTED}-first",
                "replacement_job": resume_label,
                "before_resume_fingerprints": before,
                "fingerprints_unchanged_after_recovery": unchanged,
                "drawn_on_resume": sorted(drawn),
                "redrawn_ids": redrawn,
            },
            "verdicts": {
                v: sum(r["verdict"] == v for r in self.reviews.values())
                for v in sorted({r["verdict"] for r in self.reviews.values()})
            },
            "reviews": dict(sorted(self.reviews.items())),
            "palettes": {o["id"]: o.get("palette", "") for o in self.orders},
            "missing_orders": sorted(set(self.by_id) - set(complete)),
        }
        save("summary.json", summary)
        save("details.json", details)
        self.batch.s3.put_object(
            Bucket=self.batch.bucket,
            Key=f"{self.batch.prefix}/summary.json",
            Body=json.dumps(summary, indent=2).encode(),
            ContentType="application/json",
        )
        self.contact_sheet(complete)
        log("summary.json:\n" + json.dumps(summary, indent=2))

    def contact_sheet(self, complete: dict[str, dict]) -> None:
        """One 20 x 10 grid of every order, plus a few full-size samples."""
        tile, columns = 128, 20
        sheet = Image.new("RGB", (columns * tile, (len(self.orders) // columns) * tile), "white")
        samples = OUT / "samples"
        samples.mkdir(exist_ok=True)
        for index, order in enumerate(self.orders):
            info = complete.get(order["id"])
            if not info:
                continue
            obj = self.batch.s3.get_object(Bucket=self.batch.bucket, Key=info["key"])
            data = obj["Body"].read()
            if hashlib.sha256(data).hexdigest() != info["sha256"]:
                continue
            with Image.open(io.BytesIO(data)) as image:
                picture = image.convert("RGB")
            if index < 8:
                picture.save(samples / f"{order['id']}.png")
            picture.thumbnail((tile, tile))
            sheet.paste(picture, ((index % columns) * tile, (index // columns) * tile))
        sheet.save(OUT / "contact-sheet.jpg", quality=85)


async def main() -> None:
    orders = read_orders()
    batch = SpotBatch(BUCKET, run_id=RUN_NAME)
    batch.show_account()
    await check_judge_account()
    log(f"Run {RUN_NAME}: {len(orders)} orders, worker {WORKER}, parallel {PARALLEL}, spot ${SPOT_RATE}/h")
    started = time.monotonic()
    await Run(batch, orders).run()
    log(f"Done in {(time.monotonic() - started) / 60:.1f} min.")


if __name__ == "__main__":
    asyncio.run(main())
