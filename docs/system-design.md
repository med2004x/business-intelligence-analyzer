# System Design

## KPI Model

Each unit includes:

- revenue
- gross margin
- retention rate
- growth rate
- operating expense ratio

Revenue contributes scale context, but profitability and retention carry more weight so high-volume but structurally weak units do not dominate rankings.

## Classification

The analyzer returns:

- numeric score out of 100
- grade from `A` to `D`
- tier of `accelerate`, `stable`, `watch`, or `intervene`

## Batch Mode

Batch mode accepts JSON or CSV. Each row is validated independently so malformed input can be surfaced early while keeping the scoring logic deterministic.
