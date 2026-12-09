"""Project 07: Governed Banking Customer REST API with RBAC & BOLA Enforcement."""

from __future__ import annotations

import json
from fastapi import FastAPI, Header, HTTPException, status
from fastapi.testclient import TestClient

CUSTOMERS: dict[str, dict[str, str]] = {
    "CUST-000001": {"customer_id": "CUST-000001", "full_name": "Synthetic Customer 0001", "segment": "PREMIER"},
    "CUST-000002": {"customer_id": "CUST-000002", "full_name": "Synthetic Customer 0002", "segment": "RETAIL"},
}

app = FastAPI(title="Project 07 Banking Customer API", version="1.0.0")


@app.get("/customers/{customer_id}")
def get_customer(
    customer_id: str,
    x_role: str = Header(default="ANALYST"),
    x_assigned_customer: str = Header(default=""),
) -> dict[str, str]:
    if x_role not in {"ADMIN", "AUDITOR"} and x_assigned_customer != customer_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="BOLA defense: caller is not authorized for this customer.",
        )
    record = CUSTOMERS.get(customer_id)
    if record is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Customer not found.")
    return record


def run_demo() -> dict[str, object]:
    client = TestClient(app)
    allowed = client.get(
        "/customers/CUST-000001",
        headers={"X-Role": "ANALYST", "X-Assigned-Customer": "CUST-000001"},
    )
    denied = client.get(
        "/customers/CUST-000002",
        headers={"X-Role": "ANALYST", "X-Assigned-Customer": "CUST-000001"},
    )
    return {
        "project": "07_banking_customer_api",
        "allowed_status": allowed.status_code,
        "bola_denied_status": denied.status_code,
    }


if __name__ == "__main__":
    print(json.dumps(run_demo(), indent=2))
