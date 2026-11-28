# Homework 1: GPU Media Worker — Puppy Holiday Gift Cards

## Creative Idea
Personalized holiday gift cards featuring a black-and-tan Cavapoo puppy across 10 festive winter and Christmas scenes, testing prompt consistency across a 10-asset batch on a single warm GPU endpoint.

## Run Configuration
* **Model:** `Efficient-Large-Model/Sana_1600M_1024px_diffusers` (Sana 1.6B)
* **Modality:** Image (`512x512` PNG)
* **Deployment:** Nebius Serverless AI Endpoint (`eu-north1`)
* **GPU:** Preemptible `NVIDIA L40S` (`gpu-l40s-a`, `1gpu-8vcpu-32gb`) at `$0.7492/h`
* **Script:** [generate_puppy_cards.py](generate_puppy_cards.py)

## Measurements & Cost Analysis (Lesson 05 Model)
* **Startup time (`t_start`):** `129.0 s`
* **Readiness / model load wait (`t_ready`):** `5.44 s`
* **First image (cold warmup):** `6.32 s`
* **Images 2–10:** `2.36 s` – `2.49 s`
* **Median generation time (`t_gen`):** `2.412 s`
* **Fixed run cost (`F`):** `$0.02798`
* **Marginal cost per asset (`c`):** `$0.00050`
* **Projected cost per asset at N = 1000:** `$0.00053`
* **Self-host breakeven (vs. `$0.04/image` API):** `1` asset

Full metrics: [hw1_metrics.json](hw1_metrics.json)

## Sample Outputs
<p>
  <img src="samples/card_01.png" width="320" alt="Holiday card 1: puppy by fireplace">
  <img src="samples/card_02.png" width="320" alt="Holiday card 2: puppy in Santa hat">
</p>
