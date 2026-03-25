# Future plan: HTML report templates (deferred refactor §6)

## Goal

Separate **data gathering** from **presentation** for:

- `training.data.visualize_experiment` (large inline HTML + JS in Python)
- `training.train.training_report_html` (SFT run `training.html`)

## Motivation

Hand-built f-string HTML is hard to review, diff, and reuse. Moving to **Jinja2** (or similar) templates, or emitting **JSON + a small static HTML/JS viewer**, would shrink Python modules and make UI tweaks safer.

## Proposed steps

1. Inventory all dynamic fields and filters (confidence, date window, failure cards, Chart.js series).
2. Choose templating: Jinja2 templates under `server/training/templates/` or a minimal Vite-free static asset.
3. Migrate `visualize_experiment.py` first (largest file); keep golden HTML snapshots or snapshot tests if feasible.
4. Migrate `training_report_html.py` second (Chart.js + Tailwind CDN).

## Out of scope for the main training refactor

Deferred to a dedicated follow-up; no behavioral change required for SFT correctness.
