"""Level 05, Module 03: SQLAlchemy 2.0, Alembic, ACID & Locking."""

from __future__ import annotations

from decimal import Decimal
from typing import Any

from sqlalchemy import Integer, Numeric, String, create_engine, select, update
from sqlalchemy.orm import DeclarativeBase, Mapped, Session, mapped_column


class Base(DeclarativeBase):
    pass


class LedgerAccount(Base):
    __tablename__ = "ledger_accounts"

    account_id: Mapped[str] = mapped_column(String(20), primary_key=True)
    currency: Mapped[str] = mapped_column(String(3), nullable=False)
    balance: Mapped[Decimal] = mapped_column(Numeric(18, 2), nullable=False)
    version: Mapped[int] = mapped_column(Integer, nullable=False, default=1)


def _setup_session() -> Session:
    engine = create_engine("sqlite:///:memory:", echo=False)
    Base.metadata.create_all(engine)
    session = Session(engine)
    session.add_all(
        [
            LedgerAccount(account_id="ACC-100001", currency="GBP", balance=Decimal("1000.00"), version=1),
            LedgerAccount(account_id="ACC-200002", currency="GBP", balance=Decimal("250.00"), version=1),
        ]
    )
    session.commit()
    return session


def example_sqlalchemy2_decimal_ledger_crud() -> dict[str, Any]:
    """Run typed SQLAlchemy 2.0 queries returning exact Decimal balances."""
    with _setup_session() as session:
        stmt = select(LedgerAccount).where(LedgerAccount.currency == "GBP").order_by(LedgerAccount.account_id)
        accounts = list(session.scalars(stmt))
        total = sum((a.balance for a in accounts), Decimal("0.00"))
        assert len(accounts) == 2
        assert total == Decimal("1250.00")
        return {"count": len(accounts), "total_gbp": total}


def example_acid_transfer_rollback() -> dict[str, Decimal]:
    """Verify ACID rollback restores both accounts when a transfer invariant fails."""
    with _setup_session() as session:
        try:
            with session.begin_nested():
                src = session.get(LedgerAccount, "ACC-100001")
                dst = session.get(LedgerAccount, "ACC-200002")
                assert src is not None and dst is not None
                transfer = Decimal("1500.00")
                dst.balance += transfer
                src.balance -= transfer
                if src.balance < Decimal("0.00"):
                    raise ValueError("Insufficient funds")
        except ValueError:
            pass

        src_after = session.get(LedgerAccount, "ACC-100001")
        dst_after = session.get(LedgerAccount, "ACC-200002")
        assert src_after is not None and dst_after is not None
        assert src_after.balance == Decimal("1000.00")
        assert dst_after.balance == Decimal("250.00")
        return {"src_balance": src_after.balance, "dst_balance": dst_after.balance}


def example_optimistic_locking_conflict() -> dict[str, Any]:
    """Detect stale concurrent updates via optimistic version compare-and-swap."""
    with _setup_session() as session:
        # Writer 1 succeeds on version 1 -> version 2
        res1 = session.execute(
            update(LedgerAccount)
            .where(LedgerAccount.account_id == "ACC-100001", LedgerAccount.version == 1)
            .values(balance=Decimal("900.00"), version=2)
        )
        # Writer 2 tries with stale version 1 -> 0 rows updated (conflict!)
        res2 = session.execute(
            update(LedgerAccount)
            .where(LedgerAccount.account_id == "ACC-100001", LedgerAccount.version == 1)
            .values(balance=Decimal("800.00"), version=2)
        )
        session.commit()
        assert res1.rowcount == 1
        assert res2.rowcount == 0
        return {"writer1_updated": res1.rowcount, "writer2_conflict_rows": res2.rowcount}


def example_pessimistic_lock_and_isolation_matrix() -> dict[str, Any]:
    """Compile a SELECT ... FOR UPDATE statement and map SQL isolation guarantees."""
    stmt = select(LedgerAccount).where(LedgerAccount.account_id == "ACC-100001").with_for_update()
    compiled_sql = str(stmt.compile())
    isolation_matrix = {
        "READ_COMMITTED": {"dirty_read": "prevented", "non_repeatable_read": "possible", "phantom_read": "possible"},
        "REPEATABLE_READ": {"dirty_read": "prevented", "non_repeatable_read": "prevented", "phantom_read": "pg_prevented"},
        "SERIALIZABLE": {"dirty_read": "prevented", "non_repeatable_read": "prevented", "phantom_read": "prevented"},
    }
    assert "FOR UPDATE" in compiled_sql.upper()
    return {"compiled_sql": compiled_sql, "isolation_levels": list(isolation_matrix.keys())}


def example_alembic_migration_spec_validator() -> dict[str, Any]:
    """Validate an expand-and-contract zero-downtime Alembic migration plan."""
    migration_steps = [
        {"rev": "20260115_01", "phase": "expand", "op": "add_nullable_column_iban_hash", "reversible": True},
        {"rev": "20260115_02", "phase": "backfill", "op": "chunked_backfill_iban_hash", "reversible": True},
        {"rev": "20260115_03", "phase": "contract", "op": "set_not_null_and_drop_legacy", "reversible": True},
    ]
    assert all(step["reversible"] for step in migration_steps)
    assert [s["phase"] for s in migration_steps] == ["expand", "backfill", "contract"]
    return {"step_count": len(migration_steps), "zero_downtime_pattern": "expand_backfill_contract"}


def run_all() -> dict[str, Any]:
    return {
        "sqlalchemy2_decimal_ledger_crud": example_sqlalchemy2_decimal_ledger_crud(),
        "acid_transfer_rollback": example_acid_transfer_rollback(),
        "optimistic_locking_conflict": example_optimistic_locking_conflict(),
        "pessimistic_lock_and_isolation_matrix": example_pessimistic_lock_and_isolation_matrix(),
        "alembic_migration_spec_validator": example_alembic_migration_spec_validator(),
    }


if __name__ == "__main__":
    results = run_all()
    print(f"Executed {len(results)} examples successfully.")
