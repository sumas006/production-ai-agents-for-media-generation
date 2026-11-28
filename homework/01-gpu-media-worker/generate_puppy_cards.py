"""Homework 1: Generate 10 holiday gift cards featuring a black-and-tan Cavapoo puppy
on a Nebius Serverless AI Sana Endpoint, and compute Lesson 05 cost metrics.
"""
from __future__ import annotations

import argparse
import json
import statistics
import sys
import time
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]
MODULE_CODE = REPO_ROOT / "01-consistent-media-generation-on-serverless-gpus" / "code"
sys.path.insert(0, str(MODULE_CODE))

import common  # noqa: E402
from image import ImageGenerator  # noqa: E402
from models import SANA  # noqa: E402

PUPPY_DESC = (
    "a tiny adorable black-and-tan Cavapoo puppy with glossy curly black fur, "
    "floppy feathered black ears, warm chestnut-tan eyebrows, tan muzzle, "
    "tan chest markings, and tan paws"
)

PROMPTS = [
    f"Cozy holiday greeting card illustration of {PUPPY_DESC}, sitting on a cream knitted blanket beside a glowing fireplace and red stockings, warm golden bokeh lights, painterly storybook style",
    f"Festive holiday gift card of {PUPPY_DESC}, wearing a tiny red velvet Santa hat with white fluffy trim, peeking out of a wrapped green gift box with a gold ribbon, soft studio lighting",
    f"Winter wonderland holiday card of {PUPPY_DESC}, sitting in soft freshly fallen snow wearing a miniature plaid scarf, pine trees with twinkling fairy lights behind, warm cinematic glow",
    f"Warm holiday greeting card of {PUPPY_DESC}, curled up in front of a decorated Christmas tree with golden ornaments and wrapped presents, cozy indoor lighting, crisp digital illustration",
    f"Playful holiday card of {PUPPY_DESC}, tilting its head next to a plate of gingerbread cookies and a steaming mug of hot cocoa on a rustic wooden table, warm festive atmosphere",
    f"Whimsical holiday gift card of {PUPPY_DESC}, sitting inside a vintage red wooden sled surrounded by pine cones, holly berries, and soft snowfall, storybook watercolor and gouache style",
    f"Cozy Christmas Eve card of {PUPPY_DESC}, sitting on a window seat looking out at a starry snowy night sky, candlelit lantern beside it, warm amber indoor glow",
    f"Cheerful holiday card of {PUPPY_DESC}, wearing reindeer antler headband and a cozy red sweater, sitting on a woven rug with twinkling string lights, crisp studio portrait",
    f"Festive New Year holiday card of {PUPPY_DESC}, sitting beside a golden sparkler glow and champagne-gold ribbons on a dark velvet backdrop, joyful warm bokeh",
    f"Classic holiday postcard of {PUPPY_DESC}, sitting happily next to a miniature snowman wearing a red scarf in a sunlit snowy garden, charming storybook illustration",
]


def main() -> None:
    parser = argparse.ArgumentParser(description="Generate 10 Homework 1 holiday gift cards.")
    parser.add_argument("--startup-s", type=float, default=60.0, help="Console startup time (s) to reach RUNNING")
    parser.add_argument("--price-per-hour", type=float, default=0.75, help="GPU hourly price in USD/h (preemptible L40S)")
    parser.add_argument("--api-price", type=float, default=0.04, help="Comparison per-call API price in USD/image")
    parser.add_argument("--size", type=str, default=SANA.size, help="Image size WxH (e.g. 512x512 or 1024x1024)")
    parser.add_argument("--out-dir", type=str, default="", help="Output directory (defaults to runs/hw1-<timestamp>)")
    args = parser.parse_args()

    base, token = common.setup_endpoint(MODULE_CODE / ".env")
    out_dir = Path(args.out_dir) if args.out_dir else REPO_ROOT / "runs" / f"hw1-{int(time.time())}"
    out_dir.mkdir(parents=True, exist_ok=True)

    print("Waiting for Endpoint /v1/models readiness...")
    t0 = time.monotonic()
    models_resp = common.wait_ready(base, token, deadline_s=600)
    ready_wait_s = time.monotonic() - t0
    print(f"Endpoint ready in {ready_wait_s:.2f} s: {models_resp}")

    gen = ImageGenerator(base, token, model=SANA.model)
    latencies: list[float] = []
    assets: list[dict] = []

    for i, prompt in enumerate(PROMPTS, start=1):
        img_path = out_dir / f"card_{i:02d}.png"
        gen.generate_image(prompt, out=img_path, seed=100 + i, size=args.size)
        latencies.append(gen.last_s)
        rec = common.asset_record(img_path)
        rec["index"] = i
        rec["latency_s"] = round(gen.last_s, 3)
        rec["prompt"] = prompt
        assets.append(rec)
        print(f"[{i:02d}/10] {img_path.name} generated in {gen.last_s:.2f} s ({rec['bytes'] / 1024:.1f} KB)")

    cost = common.calculate_cost(
        startup_s=args.startup_s,
        ready_s=ready_wait_s,
        latency_s=latencies,
        price_per_hour=args.price_per_hour,
        counts=(1, 10, 100, 1000),
        api_price=args.api_price,
    )

    summary = {
        "model": SANA.model,
        "gpu": "L40S",
        "size": args.size,
        "startup_s": args.startup_s,
        "ready_wait_s": round(ready_wait_s, 3),
        "price_per_hour_usd": args.price_per_hour,
        "api_price_usd": args.api_price,
        "latency_s": [round(x, 3) for x in latencies],
        "median_latency_s": round(statistics.median(latencies), 3),
        "cost": cost,
        "assets": assets,
    }
    common.write_json(out_dir / "hw1_metrics.json", summary)

    print("\n=== Homework 1 Summary ===")
    print(f"Output directory : {out_dir}")
    print(f"Median gen time  : {summary['median_latency_s']:.3f} s")
    print(f"Fixed run cost   : ${cost['fixed_run_usd']:.5f}")
    print(f"Marginal / asset : ${cost['marginal_compute_usd']:.5f}")
    print(f"Projected N=1000 : ${cost['projected_compute_usd_per_asset']['1000']:.5f} / asset")
    print(f"API breakeven    : {cost['breakeven_assets']} assets (vs ${args.api_price:.4f}/image)")
    print("\nIMPORTANT: Stop/delete your Endpoint in the Nebius Console now!")


if __name__ == "__main__":
    main()
