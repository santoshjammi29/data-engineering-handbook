"""DevSecOps & CI/CD Recipes (22 runnable supply-chain/policy/release recipes)."""

from __future__ import annotations

import hashlib
import re
from typing import Any


def recipe_semver_bump_calculator() -> dict[str, Any]:
    major, minor, patch = 1, 4, 2
    return {"next_minor": f"{major}.{minor + 1}.0", "next_patch": f"{major}.{minor}.{patch + 1}"}


def recipe_secret_leak_regex_scanner() -> dict[str, Any]:
    sample = "AWS_KEY=" + "AKIA" + "1234567890ABCDEF"
    hit = bool(re.search(r"AKIA[0-9A-Z]{16}", sample))
    return {"secret_detected": hit}


def recipe_sbom_component_inventory() -> dict[str, Any]:
    deps = [{"name": "fastapi", "version": "0.115.0"}, {"name": "polars", "version": "1.9.0"}]
    return {"bom_format": "CycloneDX", "components": len(deps)}


def recipe_cve_severity_gate() -> dict[str, Any]:
    findings = [{"id": "CVE-0001", "severity": "LOW"}, {"id": "CVE-0002", "severity": "HIGH"}]
    block = any(f["severity"] in {"CRITICAL", "HIGH"} for f in findings)
    return {"gate_blocked": block}


def recipe_dockerfile_non_root_lint() -> dict[str, Any]:
    dockerfile = "FROM python:3.12-slim\nUSER appuser\nCMD ['python']"
    return {"has_non_root_user": "USER " in dockerfile and "USER root" not in dockerfile}


def recipe_pinned_action_sha_checker() -> dict[str, Any]:
    uses = "actions/checkout@b4ffde65f46336ab88eb53be808477a3936bae11"
    pinned = bool(re.search(r"@[0-9a-f]{40}$", uses))
    return {"pinned": pinned}


def recipe_artifact_sha256_attestation() -> dict[str, Any]:
    digest = hashlib.sha256(b"wheel-artifact-bytes").hexdigest()
    return {"digest": f"sha256:{digest[:16]}"}


def recipe_env_var_required_check() -> dict[str, Any]:
    env = {"APP_ENV": "prod", "DB_HOST": "db.internal"}
    required = {"APP_ENV", "DB_HOST", "KEY_VAULT_URL"}
    missing = sorted(required - set(env))
    return {"missing": missing}


def recipe_branch_protection_policy_eval() -> dict[str, Any]:
    pr = {"reviews": 2, "ci_green": True, "signed_commits": True}
    return {"mergeable": pr["reviews"] >= 2 and pr["ci_green"] and pr["signed_commits"]}


def recipe_canary_rollout_stage_planner() -> dict[str, Any]:
    stages = [5, 25, 50, 100]
    return {"stages_pct": stages}


def recipe_rollback_decision_evaluator() -> dict[str, Any]:
    error_rate_pct = 2.4
    return {"trigger_rollback": error_rate_pct > 1.0}


def recipe_iac_tag_compliance_check() -> dict[str, Any]:
    tags = {"owner": "data-platform", "env": "prod", "cost_center": "CC-100"}
    required = {"owner", "env", "cost_center"}
    return {"compliant": required.issubset(tags)}


def recipe_license_allowlist_checker() -> dict[str, Any]:
    allow = {"MIT", "Apache-2.0", "BSD-3-Clause"}
    pkgs = {"fastapi": "MIT", "polars": "MIT"}
    return {"all_allowed": all(lic in allow for lic in pkgs.values())}


def recipe_migration_forward_only_check() -> dict[str, Any]:
    sql = "ALTER TABLE ledger ADD COLUMN correlation_id TEXT;"
    destructive = any(tok in sql.upper() for tok in ("DROP TABLE", "TRUNCATE"))
    return {"safe_migration": not destructive}


def recipe_feature_flag_gradual_hash() -> dict[str, Any]:
    bucket = int(hashlib.sha256(b"tenant-42").hexdigest(), 16) % 100
    return {"bucket": bucket, "enabled_for_20pct": bucket < 20}


def recipe_zero_downtime_blue_green_switch() -> dict[str, Any]:
    active = "blue"
    next_slot = "green" if active == "blue" else "blue"
    return {"active": active, "target": next_slot}


def recipe_ci_matrix_python_versions() -> dict[str, Any]:
    versions = ["3.11", "3.12", "3.13"]
    return {"count": len(versions), "min": versions[0]}


def recipe_coverage_threshold_gate() -> dict[str, Any]:
    cov_pct = 86.5
    return {"passes_80pct": cov_pct >= 80.0}


def recipe_dora_deployment_frequency_metric() -> dict[str, Any]:
    deploys_per_week = 14
    tier = "ELITE" if deploys_per_week >= 7 else "HIGH"
    return {"tier": tier}


def recipe_policy_as_code_bucket_public_block() -> dict[str, Any]:
    cfg = {"public_access": False, "encryption": "AES256"}
    return {"passes": not cfg["public_access"] and cfg["encryption"] == "AES256"}


def recipe_dependency_lockfile_freshness() -> dict[str, Any]:
    lock_present = True
    return {"reproducible_build": lock_present}


def recipe_release_changelog_categorizer() -> dict[str, Any]:
    commits = ["feat: add recon", "fix: rounding", "sec: enforce rbac"]
    feats = [c for c in commits if c.startswith("feat:")]
    return {"feature_count": len(feats)}
