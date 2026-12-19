"""Seeded synthetic dataset generator for candidates, jobs, and outcomes."""

from __future__ import annotations

import argparse
import json
import random
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Any

DEFAULT_SEED = 42
DEFAULT_OUTPUT_DIR = Path("data/synthetic")
ANCHOR_UTC = datetime(2026, 6, 1, 0, 0, 0, tzinfo=timezone.utc)
SIX_MONTHS_DAYS = 180

CITIES = [
    "Lahore",
    "Karachi",
    "Islamabad",
    "Bengaluru",
    "Hyderabad",
    "Austin",
    "Toronto",
    "London",
    "Berlin",
    "Remote",
]

# Canonical skill -> realistic messy variants (mixed casing, whitespace, aliases)
SKILL_VARIANTS: dict[str, list[str]] = {
    "Python": ["Python", "python ", "PYTHON", "python3", " py"],
    "JavaScript": ["JavaScript", "javascript", "JS", "js "],
    "TypeScript": ["TypeScript", "typescript", "TS", "ts"],
    "Node.js": ["Node.js", "NodeJS", "nodejs ", "node js"],
    "React": ["React", "react ", "ReactJS", "react.js"],
    "FastAPI": ["FastAPI", "fastapi", "fast api"],
    "Django": ["Django", "django ", "DJANGO"],
    "PostgreSQL": ["PostgreSQL", "Postgres", "postgres ", "psql"],
    "Docker": ["Docker", "docker ", "DOCKER"],
    "Kubernetes": ["Kubernetes", "k8s", "K8s ", "kubernetes"],
    "Scikit-Learn": ["Scikit-Learn", "scikit-learn", "sklearn", "SKLearn "],
    "PyTorch": ["PyTorch", "pytorch", "PyTorch "],
    "SQL": ["SQL", "sql ", "Sql"],
    "Git": ["Git", "git ", "GIT"],
    "AWS": ["AWS", "aws ", "Amazon Web Services"],
}

CANONICAL_SKILLS = list(SKILL_VARIANTS.keys())

JOB_TEMPLATES: list[tuple[str, list[str], list[str]]] = [
    ("Backend Python Engineer", ["Python", "FastAPI", "PostgreSQL", "Docker"], ["Redis", "AWS", "Git"]),
    ("Full Stack Engineer", ["JavaScript", "TypeScript", "React", "Node.js"], ["PostgreSQL", "Docker", "AWS"]),
    ("Machine Learning Engineer", ["Python", "Scikit-Learn", "PyTorch", "SQL"], ["Docker", "FastAPI", "AWS"]),
    ("Data Engineer", ["Python", "SQL", "PostgreSQL", "Docker"], ["AWS", "Kubernetes", "Git"]),
    ("Junior Software Developer", ["Python", "Git", "SQL"], ["JavaScript", "Docker", "FastAPI"]),
    ("DevOps Engineer", ["Docker", "Kubernetes", "AWS", "Git"], ["Python", "PostgreSQL"]),
]


def _pick_messy_skill(rng: random.Random, canonical: str) -> str:
    variants = SKILL_VARIANTS.get(canonical, [canonical])
    return rng.choice(variants)


def _normalize_for_match(skill: str) -> str:
    cleaned = skill.strip().lower().replace(".", "").replace("-", "").replace(" ", "")
    alias_map = {
        "python3": "python",
        "py": "python",
        "js": "javascript",
        "ts": "typescript",
        "nodejs": "nodejs",
        "reactjs": "react",
        "postgres": "postgresql",
        "psql": "postgresql",
        "k8s": "kubernetes",
        "sklearn": "scikitlearn",
        "amazonwebservices": "aws",
    }
    return alias_map.get(cleaned, cleaned)


def generate_candidates(rng: random.Random, count: int = 300) -> list[dict[str, Any]]:
    """Generate synthetic candidate profiles including sparse/fresh-grad cases."""
    candidates: list[dict[str, Any]] = []
    for idx in range(1, count + 1):
        is_fresh_grad = rng.random() < 0.22
        years_exp = 0 if is_fresh_grad else rng.randint(1, 12)
        num_skills = rng.randint(1, 2) if is_fresh_grad else rng.randint(3, 7)

        chosen_canonical = rng.sample(CANONICAL_SKILLS, k=num_skills)
        raw_skills = [_pick_messy_skill(rng, s) for s in chosen_canonical]
        city = rng.choice(CITIES)

        if is_fresh_grad:
            resume_text = f"Recent CS graduate in {city}. Familiar with {', '.join(raw_skills)}."
        else:
            resume_text = (
                f"Software engineer based in {city} with {years_exp} years of experience. "
                f"Core stack: {', '.join(raw_skills)}. Built production services and APIs."
            )

        candidates.append(
            {
                "candidate_id": f"cand_{idx:04d}",
                "city": city,
                "years_exp": years_exp,
                "raw_skills": raw_skills,
                "resume_text": resume_text,
            }
        )
    return candidates


def generate_jobs(rng: random.Random, count: int = 60) -> list[dict[str, Any]]:
    """Generate synthetic job postings spanning 6 months."""
    jobs: list[dict[str, Any]] = []
    start_utc = ANCHOR_UTC - timedelta(days=SIX_MONTHS_DAYS)

    for idx in range(1, count + 1):
        title, req_base, pref_base = rng.choice(JOB_TEMPLATES)
        req_skills = [_pick_messy_skill(rng, s) for s in req_base if s in SKILL_VARIANTS]
        pref_skills = [_pick_messy_skill(rng, s) for s in pref_base if s in SKILL_VARIANTS]

        offset_seconds = rng.randint(0, SIX_MONTHS_DAYS * 86400 - 3600)
        created_at = (start_utc + timedelta(seconds=offset_seconds)).isoformat()

        jobs.append(
            {
                "job_id": f"job_{idx:03d}",
                "title": title,
                "required_skills": req_skills,
                "preferred_skills": pref_skills,
                "created_at": created_at,
            }
        )
    return jobs


def generate_outcomes(
    rng: random.Random,
    candidates: list[dict[str, Any]],
    jobs: list[dict[str, Any]],
    count: int = 1200,
) -> list[dict[str, Any]]:
    """Generate synthetic application outcomes after each job's created_at."""
    outcomes: list[dict[str, Any]] = []
    for _ in range(count):
        cand = rng.choice(candidates)
        job = rng.choice(jobs)

        job_created = datetime.fromisoformat(job["created_at"])
        max_delta = max(60, int((ANCHOR_UTC - job_created).total_seconds()))
        applied_at = (job_created + timedelta(seconds=rng.randint(60, max_delta))).isoformat()

        cand_norm = {_normalize_for_match(s) for s in cand["raw_skills"]}
        req_norm = {_normalize_for_match(s) for s in job["required_skills"]}
        overlap = len(cand_norm & req_norm) / max(1, len(req_norm))

        prob = min(0.92, 0.12 + 0.60 * overlap + (0.10 if cand["years_exp"] >= 2 else 0.0))
        shortlisted = 1 if rng.random() < prob else 0

        outcomes.append(
            {
                "candidate_id": cand["candidate_id"],
                "job_id": job["job_id"],
                "applied_at": applied_at,
                "shortlisted": shortlisted,
            }
        )
    return outcomes


def _write_jsonl(path: Path, rows: list[dict[str, Any]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8", newline="\n") as f:
        for row in rows:
            f.write(json.dumps(row, ensure_ascii=False) + "\n")


def generate_dataset(output_dir: Path = DEFAULT_OUTPUT_DIR, seed: int = DEFAULT_SEED) -> dict[str, Path]:
    """Generate candidates, jobs, and outcomes JSONL files deterministically."""
    rng = random.Random(seed)
    candidates = generate_candidates(rng, count=300)
    jobs = generate_jobs(rng, count=60)
    outcomes = generate_outcomes(rng, candidates, jobs, count=1200)

    output_dir.mkdir(parents=True, exist_ok=True)
    paths = {
        "candidates": output_dir / "candidates.jsonl",
        "jobs": output_dir / "jobs.jsonl",
        "outcomes": output_dir / "outcomes.jsonl",
    }
    _write_jsonl(paths["candidates"], candidates)
    _write_jsonl(paths["jobs"], jobs)
    _write_jsonl(paths["outcomes"], outcomes)
    return paths


def main() -> None:
    parser = argparse.ArgumentParser(description="Generate seeded synthetic resume-matcher data.")
    parser.add_argument("--seed", type=int, default=DEFAULT_SEED, help="Random seed (default: 42)")
    parser.add_argument(
        "--output-dir",
        type=Path,
        default=DEFAULT_OUTPUT_DIR,
        help="Output directory for JSONL files",
    )
    args = parser.parse_args()
    paths = generate_dataset(output_dir=args.output_dir, seed=args.seed)
    for name, path in paths.items():
        print(f"Wrote {name}: {path}")


if __name__ == "__main__":
    main()
