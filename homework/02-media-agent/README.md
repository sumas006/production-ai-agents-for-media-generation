# Homework 2: Media Agent — Byte Brew Coffee Ad

## Overview
A hybrid multi-agent media pipeline built with PydanticAI on Nebius Token Factory and Nebius Serverless AI:
1. **Plan (`Qwen/Qwen3-30B-A3B-Instruct-2507`)**: Converts `brief.yaml` into a keyframe prompt and 5-second motion prompt.
2. **Keyframe (`Efficient-Large-Model/Sana_1600M_1024px_diffusers` on L40S)**: Generates an `832x480` keyframe via a cached, traced tool (`generate_image`).
3. **Judge (`google/gemma-3-27b-it` vision)**: Scores the keyframe against `rubric.yaml` (`v1`) and returns `PASS`, `RETRY` (with a targeted fix), or `WEAK`.
4. **Video (`Wan-AI/Wan2.2-I2V-A14B-Diffusers` on H100)**: Runs as a deferred long-running tool with a local ticket (`intent` -> `video_id` -> download -> delete), capped at 2 video generations total.

## Files
* [brief.yaml](brief.yaml) — Byte Brew coffee ad brief
* [fixture_keyframe.png](fixture_keyframe.png) — Intentional `RETRY` fixture (daylight mug with `"CAFFFÉ"` text, missing developer)
* [fixture_recovery_events.jsonl](fixture_recovery_events.jsonl) — Trace showing `Attempt 1: RETRY` -> `Attempt 2: PASS` (`16 events, 0 problems`)
* [events.jsonl](events.jsonl) — Final end-to-end run trace (`19 events, 0 problems`, `stop_reason: done`)
* [metrics.json](metrics.json) — Run metrics summary
* [final_keyframe.png](final_keyframe.png) — Passing keyframe (`832x480`)
* [final_video.mp4](final_video.mp4) — Final 5-second `832x480` video clip
* Runner script: [`02-multi-agent-media-workflows/code/review_loop.py`](../../02-multi-agent-media-workflows/code/review_loop.py)

## Cost & Trace Summary (Normal Run: `20261211T210726Z-cd56`)
* **Steps (model requests + tool calls):** `8`
* **Keyframe attempts before `PASS`:** `1` (`2.55 s`)
* **Video generation time (`t_gen_s`):** `58.501 s` (Wan2.2-I2V-A14B on preemptible `H100` at `$2.07/h`)
* **Rejected share:** `0.0%` (normal run passed on attempt 1; fixture run separately verified `RETRY` recovery)

| Step | Cost (USD) |
|---|---|
| Plan + Generator LLM (`Qwen3-30B-A3B`) | `$0.001022` |
| Keyframe image (`Sana` on `L40S` @ `$0.7492/h`) | `$0.000531` |
| Judge (`Gemma 3 27B` vision) | `$0.000278` |
| Video (`Wan2.2-I2V-A14B` on `H100` @ `$2.07/h`) | `$0.033638` |
| **Total marginal cost per video** | **`$0.035469`** (`~$0.0355`) |

## Human Video Check
The 5-second `832x480` clip matches the brief: the developer at his late-night desk beside the unbranded laptop lifts the steaming white mug to his lips and takes a slow sip, with no logos or readable code.
