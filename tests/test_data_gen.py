"""Tests for deterministic synthetic dataset generation."""

from __future__ import annotations

import json
from pathlib import Path

from src.matcher.data_gen import generate_dataset


def _read_jsonl(path: Path) -> list[dict]:
    with path.open("r", encoding="utf-8") as f:
        return [json.loads(line) for line in f]


def test_two_runs_with_seed_42_are_byte_identical(tmp_path: Path) -> None:
    run1_dir = tmp_path / "run1"
    run2_dir = tmp_path / "run2"

    paths1 = generate_dataset(output_dir=run1_dir, seed=42)
    paths2 = generate_dataset(output_dir=run2_dir, seed=42)

    for key in ("candidates", "jobs", "outcomes"):
        assert paths1[key].read_bytes() == paths2[key].read_bytes(), f"{key}.jsonl differed between runs"


def test_dataset_counts_and_schemas(tmp_path: Path) -> None:
    paths = generate_dataset(output_dir=tmp_path, seed=42)

    candidates = _read_jsonl(paths["candidates"])
    jobs = _read_jsonl(paths["jobs"])
    outcomes = _read_jsonl(paths["outcomes"])

    assert len(candidates) == 300
    assert len(jobs) == 60
    assert len(outcomes) == 1200

    for c in candidates:
        assert {"candidate_id", "city", "years_exp", "raw_skills", "resume_text"} <= c.keys()
    for j in jobs:
        assert {"job_id", "title", "required_skills", "preferred_skills", "created_at"} <= j.keys()
    for o in outcomes:
        assert {"candidate_id", "job_id", "applied_at", "shortlisted"} <= o.keys()
        assert o["shortlisted"] in (0, 1)


def test_realistic_messiness_and_fresh_grads(tmp_path: Path) -> None:
    paths = generate_dataset(output_dir=tmp_path, seed=42)
    candidates = _read_jsonl(paths["candidates"])

    fresh_grads = [c for c in candidates if c["years_exp"] == 0]
    assert len(fresh_grads) > 0

    all_skills = [s for c in candidates for s in c["raw_skills"]]
    assert any(s != s.strip() for s in all_skills), "Expected trailing/leading whitespace messiness"
    assert any(s.islower() for s in all_skills), "Expected lowercase skill variants"
