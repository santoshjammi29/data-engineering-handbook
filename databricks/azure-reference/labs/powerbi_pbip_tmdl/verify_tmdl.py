"""Stdlib-only validator for the PBIP / TMDL Direct Lake star schema starter."""

from __future__ import annotations

from pathlib import Path

ROOT = Path(__file__).resolve().parent


def main() -> int:
    model = (ROOT / "model.tmdl").read_text(encoding="utf-8")
    rels = (ROOT / "relationships.tmdl").read_text(encoding="utf-8")
    fact = (ROOT / "tables" / "FactOrders.tmdl").read_text(encoding="utf-8")
    rls = (ROOT / "roles" / "RegionAccess.tmdl").read_text(encoding="utf-8")

    assert "defaultMode: directLake" in model, "Model should target Direct Lake mode"
    assert "crossFilteringBehavior: oneDirection" in rels, "Star schema joins must be single-direction"
    assert "bothDirections" not in rels, "Avoid bi-directional filtering ambiguity"
    assert "summarizeBy: none" in fact and "measure 'Total Revenue EUR'" in fact, (
        "Fact columns must disable implicit summarization and expose explicit DAX measures"
    )
    assert "DIVIDE(" in fact, "Use DIVIDE() for safe zero-denominator handling"
    assert "USERPRINCIPALNAME()" in rls, "Dynamic RLS role must filter on USERPRINCIPALNAME()"

    print("✓ Power BI PBIP/TMDL semantic model checks passed.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
