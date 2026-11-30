"""Require an explicit review of disagreements introduced by a repair."""
from __future__ import annotations

import json
from pathlib import Path

from rsa_formalizer.stages.utils.common import RunnerError

FILENAME = "regression_reviews.json"
MAX_REPORT_BYTES = 1024 * 1024


def new_disagreements(before: dict, candidate: dict) -> list[dict]:
    """Find new oracle disagreements without treating the oracle as correct."""
    baseline = {row["id"]: row for row in before["cases"]}
    result = []
    for current in candidate["cases"]:
        prior = baseline[current["id"]]
        reasons = []
        if prior.get("final_answer_aligned") is True and current.get("final_answer_aligned") is False:
            reasons.append("new_final_answer_disagreement")
        old_quantities = {row["quantity"] for row in
                          (prior.get("computation_graph_alignment") or {}).get("value_mismatches", [])
                          if row.get("quantity")}
        new_quantities = {row["quantity"] for row in
                          (current.get("computation_graph_alignment") or {}).get("value_mismatches", [])
                          if row.get("quantity")}
        if new_quantities - old_quantities:
            reasons.append("new_intermediate_value_disagreement")
        if reasons:
            result.append({
                "case_id": current["id"], "reasons": reasons,
                "new_intermediate_quantities": sorted(new_quantities - old_quantities),
                "before_catala_answer": prior.get("catala_answer"),
                "candidate_catala_answer": current.get("catala_answer"),
                "llm_final_answer": current.get("llm_final_answer"),
            })
    return result


def validate(path: Path, expected_ids: list[str], snapshot_hash: str) -> dict:
    """Check coverage and form only; legal correctness remains the agent's judgment."""
    if path.is_symlink():
        raise RunnerError(f"{FILENAME} must be a regular JSON file, not a symlink")
    try:
        if path.stat().st_size > MAX_REPORT_BYTES:
            raise RunnerError(f"{FILENAME} exceeds the 1 MiB report limit")
        report = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError) as error:
        raise RunnerError(f"missing or invalid {FILENAME}: {error}") from error
    if (not isinstance(report, dict)
            or set(report) != {"candidate_snapshot_sha256", "reviews"}
            or report["candidate_snapshot_sha256"] != snapshot_hash
            or not isinstance(report["reviews"], list)):
        raise RunnerError(f"{FILENAME} must contain the latest candidate_snapshot_sha256 and a reviews list")
    rows = report["reviews"]
    seen = set()
    for number, row in enumerate(rows, 1):
        if not isinstance(row, dict) or set(row) != {"case_id", "explanation"}:
            raise RunnerError(f"regression review {number} must contain exactly case_id and explanation")
        case_id, explanation = row["case_id"], row["explanation"]
        if not isinstance(case_id, str) or not case_id.strip() or case_id in seen:
            raise RunnerError(f"regression review {number} has a missing or duplicate case_id")
        seen.add(case_id)
        if (not isinstance(explanation, str) or not explanation.strip()
                or len(explanation) > 1200 or any(c in explanation for c in "\r\n")):
            raise RunnerError(f"{case_id}: explanation must be a nonempty single line of at most 1200 characters")
    missing, extra = sorted(set(expected_ids) - seen), sorted(seen - set(expected_ids))
    if missing or extra:
        raise RunnerError(f"regression review coverage mismatch (missing={missing}, unexpected={extra})")
    return report
