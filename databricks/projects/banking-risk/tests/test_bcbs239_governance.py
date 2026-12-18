"""
Test Suite: BCBS 239 Data Lineage & Governance Integrity
=========================================================
Handbook: R12 enterprise-banking-risk-alm-lakehouse
Standard: BCBS 239 Principles 1, 2, 3 (Governance, Architecture, Accuracy)
"""

import unittest
from src.common.bcbs239_lineage_validator import (
    BCBS239LineageValidator,
    DataLineageNode,
    build_sample_lineage_graph,
)


class TestBCBS239Governance(unittest.TestCase):
    """Tests BCBS 239 automated lineage validator and governance rules."""

    def test_sample_lineage_compliance(self):
        """The reference lakehouse lineage graph must be 100% compliant with BCBS 239."""
        graph = build_sample_lineage_graph()
        validator = BCBS239LineageValidator(graph)
        report = validator.run_full_validation()
        assert report["overall_status"] == "COMPLIANT"
        assert report["principles_passed"] == report["principles_validated"]

    def test_p1_governance_flags_unassigned_owner(self):
        """Critical risk node with unassigned owner fails P1."""
        unowned_node = DataLineageNode(
            node_id="UNOWNED_TABLE",
            system_name="databricks",
            table_name="bronze.credit_defaults",
            data_owner="",
            classification="critical_risk_data",
            upstream_nodes=["SOURCE"],
            checksum="sha256:123"
        )
        validator = BCBS239LineageValidator([unowned_node])
        p1_result = validator.validate_p1_governance()
        assert p1_result.passed is False
        assert any("no assigned data owner" in f for f in p1_result.findings)

    def test_p2_data_architecture_flags_orphan_node(self):
        """Regulatory node without upstream lineage fails P2."""
        orphan_node = DataLineageNode(
            node_id="ORPHAN_TABLE",
            system_name="databricks",
            table_name="gold.untraceable_risk",
            data_owner="Risk Team",
            classification="regulatory",
            upstream_nodes=[],
            checksum="sha256:456"
        )
        validator = BCBS239LineageValidator([orphan_node])
        p2_result = validator.validate_p2_data_architecture()
        assert p2_result.passed is False
        assert any("no documented upstream" in f for f in p2_result.findings)

    def test_p3_accuracy_flags_missing_checksum(self):
        """Critical risk node without integrity checksum fails P3."""
        no_checksum_node = DataLineageNode(
            node_id="NO_CHECKSUM",
            system_name="databricks",
            table_name="bronze.counterparty",
            data_owner="Credit Risk",
            classification="critical_risk_data",
            upstream_nodes=["SOURCE"],
            checksum=None
        )
        validator = BCBS239LineageValidator([no_checksum_node])
        p3_result = validator.validate_p3_accuracy()
        assert p3_result.passed is False
        assert any("no integrity checksum" in f for f in p3_result.findings)
