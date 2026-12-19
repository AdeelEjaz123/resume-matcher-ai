# Resume Matcher AI

A reproducible, CPU-friendly resume-to-job matching system built without paid API keys.

## Repository Layout

```text
resume-matcher-ai/
├── src/matcher/
│   ├── __init__.py
│   ├── data_gen.py        # Seeded synthetic candidates, jobs & outcomes
│   ├── taxonomy/          # Week 2 skill normalizer
│   ├── ranking/           # Week 3 hybrid matcher
│   ├── safety/            # Week 4 fairness & prompt guardrails
│   └── api/               # Week 3 FastAPI routes
├── tests/
│   └── test_data_gen.py   # Proves two runs with seed=42 match identically
├── data/synthetic/        # Generated JSONL files
├── requirements.txt       # Pinned versions
├── .env.example           # Placeholder config only
└── README.md
```

## Quick Start (3 Steps)

1. **Create a virtual environment and install dependencies:**
   ```bash
   python -m venv .venv
   # Windows PowerShell: .venv\Scripts\Activate.ps1
   # macOS/Linux: source .venv/bin/activate
   pip install -r requirements.txt
   ```

2. **Generate the synthetic dataset (`seed=42`):**
   ```bash
   python -m src.matcher.data_gen
   ```
   This writes `candidates.jsonl` (300 rows), `jobs.jsonl` (60 rows), and `outcomes.jsonl` (1,200 rows) to `data/synthetic/`.

3. **Run the test suite:**
   ```bash
   python -m pytest tests -v
   ```
