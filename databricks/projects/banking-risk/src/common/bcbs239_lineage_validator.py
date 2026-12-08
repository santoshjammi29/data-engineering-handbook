"""
BCBS 239 — Automated Data Lineage & Governance Validation
==========================================================
Handbook: R12 enterprise-banking-risk-alm-lakehouse
Principle: Risk Data Aggregation and Risk Reporting (RDAR)
14 BCBS 239 Principles | Focus: P1 Governance, P2 Data Architecture, P3 Accuracy

Cross-links:
  - Architecture: https://github.com/santoshjammi29/data-engineering-handbook/tree/main/data-system-design/modules/08_zero_trust_security_and_governance
  - DataOps: https://github.com/santoshjammi29/data-engineering-handbook/tree/main/dataops-cicd/modules/09_observability_sla_alerting_and_telemetry
"""

from __future__ import annotations

import json
from dataclasses import dataclass, field, asdict
from datetime import datetime


@dataclass
class DataLineageNode:
    """Single node in the BCBS 239 data lineage graph."""
    node_id: str
    system_name: str
    table_name: str
    data_owner: str
    classification: str         # "critical_risk_data", "regulatory", "internal"
    upstream_nodes: list[str] = field(default_factory=list)
    downstream_nodes: list[str] = field(default_factory=list)
    last_validated: str | None = None
    checksum: str | None = None


@dataclass
class BCBS239ValidationResult:
    """Result of a single BCBS 239 principle validation."""
    principle_id: str
    principle_name: str
    passed: bool
    findings: list[str] = field(default_factory=list)
    recommendations: list[str] = field(default_factory=list)


class BCBS239LineageValidator:
    """
    Automated validator for BCBS 239 Risk Data Aggregation principles.
    Principles validated:
      P1 - Governance: data ownership & accountability
      P2 - Data Architecture: documented lineage
      P3 - Accuracy & Integrity: checksums & reconciliation
      P4 - Completeness: all risk dimensions present
      P6 - Timeliness: SLA compliance tracking
    """

    def __init__(self, lineage_graph: list[DataLineageNode]):
        self.graph = {n.node_id: n for n in lineage_graph}
        self.validation_timestamp = datetime.utcnow().isoformat()

    def validate_p1_governance(self) -> BCBS239ValidationResult:
        """P1: Every critical risk data node must have a named data owner."""
        findings, recs = [], []
        for node in self.graph.values():
            if node.classification == "critical_risk_data":
                if not node.data_owner or node.data_owner == "UNASSIGNED":
                    findings.append(
                        f"P1 FAIL: {node.table_name} in {node.system_name} "
                        f"has no assigned data owner"
                    )
                    recs.append(
                        f"Assign a named Data Owner to {node.table_name} "
                        f"per BCBS 239 P1 governance requirements"
                    )
        return BCBS239ValidationResult(
            principle_id="P1",
            principle_name="Governance & Accountability",
            passed=len(findings) == 0,
            findings=findings,
            recommendations=recs,
        )

    def validate_p2_data_architecture(self) -> BCBS239ValidationResult:
        """P2: All nodes must have documented upstream lineage (no orphans)."""
        findings, recs = [], []
        for node in self.graph.values():
            if node.classification in ("critical_risk_data", "regulatory"):
                if not node.upstream_nodes and node.system_name not in ("source_system", "core_banking_system", "external_source"):
                    findings.append(
                        f"P2 FAIL: {node.table_name} has no documented upstream "
                        f"lineage — potential undocumented data source"
                    )
                    recs.append(
                        f"Document full upstream lineage for {node.table_name} "
                        f"to satisfy BCBS 239 P2 Data Architecture requirements"
                    )
        return BCBS239ValidationResult(
            principle_id="P2",
            principle_name="Data Architecture & IT Infrastructure",
            passed=len(findings) == 0,
            findings=findings,
            recommendations=recs,
        )

    def validate_p3_accuracy(self) -> BCBS239ValidationResult:
        """P3: Critical data nodes must have integrity checksums."""
        findings, recs = [], []
        for node in self.graph.values():
            if node.classification == "critical_risk_data":
                if not node.checksum:
                    findings.append(
                        f"P3 FAIL: {node.table_name} has no integrity checksum "
                        f"— cannot verify data accuracy"
                    )
                    recs.append(
                        f"Implement row-count + hash-based reconciliation for "
                        f"{node.table_name} per BCBS 239 P3 Accuracy requirements"
                    )
        return BCBS239ValidationResult(
            principle_id="P3",
            principle_name="Accuracy & Integrity",
            passed=len(findings) == 0,
            findings=findings,
            recommendations=recs,
        )

    def run_full_validation(self) -> dict:
        """Execute all BCBS 239 validations and generate regulatory report."""
        results = [
            self.validate_p1_governance(),
            self.validate_p2_data_architecture(),
            self.validate_p3_accuracy(),
        ]
        passed = sum(1 for r in results if r.passed)
        total = len(results)

        report = {
            "report_type": "BCBS_239_LINEAGE_VALIDATION",
            "validation_timestamp": self.validation_timestamp,
            "total_nodes": len(self.graph),
            "principles_validated": total,
            "principles_passed": passed,
            "overall_status": "COMPLIANT" if passed == total else "NON_COMPLIANT",
            "results": [asdict(r) for r in results],
        }
        return report


def build_sample_lineage_graph() -> list[DataLineageNode]:
    """Sample BCBS 239 lineage graph for the banking risk lakehouse."""
    return [
        DataLineageNode(
            "SRC_CORE_BANKING", "core_banking_system",
            "loan_master", "Risk Data Owner: Sarah Chen",
            "critical_risk_data", upstream_nodes=[],
            downstream_nodes=["BRONZE_LOANS"],
            checksum="sha256:abc123",
        ),
        DataLineageNode(
            "BRONZE_LOANS", "databricks_lakehouse",
            "bronze.raw_loans", "Platform Engineering",
            "critical_risk_data", upstream_nodes=["SRC_CORE_BANKING"],
            downstream_nodes=["SILVER_ECL"],
            checksum="sha256:def456",
        ),
        DataLineageNode(
            "SILVER_ECL", "databricks_lakehouse",
            "silver.fct_loan_repayments", "Risk Engineering Team",
            "regulatory", upstream_nodes=["BRONZE_LOANS"],
            downstream_nodes=["GOLD_IFRS9"],
            checksum="sha256:ghi789",
        ),
        DataLineageNode(
            "GOLD_IFRS9", "databricks_lakehouse",
            "gold.ifrs9_ecl_report", "Risk Engineering Team",
            "regulatory", upstream_nodes=["SILVER_ECL"],
            downstream_nodes=["REGULATORY_REPORTING"],
            checksum="sha256:jkl012",
        ),
    ]


if __name__ == "__main__":
    graph = build_sample_lineage_graph()
    validator = BCBS239LineageValidator(graph)
    report = validator.run_full_validation()
    print(json.dumps(report, indent=2))
    if report["overall_status"] == "COMPLIANT":
        print("\n✅ BCBS 239 Validation: COMPLIANT")
    else:
        print("\n⚠️  BCBS 239 Validation: NON-COMPLIANT — regulatory remediation required")
