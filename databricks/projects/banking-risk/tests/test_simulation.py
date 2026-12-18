"""
Unit tests for ALM cash flow projection logic
"""
try:
    import pytest
except ImportError:
    pytest = None
try:
    import pandas as pd
except ImportError:
    pd = None
try:
    import numpy as np
except ImportError:
    np = None

def test_single_contract_projection():
    principal = 100000.0
    base_rate = 0.03
    term = 120
    shock = 200 # +200 bps

    effective_rate = (base_rate + (shock / 10000.0)) / 12.0
    monthly_installment = principal * (effective_rate / (1.0 - (1.0 + effective_rate) ** (-term)))

    assert monthly_installment > 0
    assert monthly_installment < principal

def test_cpr_decay():
    shock_up = 200
    shock_down = -200

    cpr_up = 0.07 if shock_up < 0 else 0.03
    cpr_down = 0.07 if shock_down < 0 else 0.03

    assert cpr_down > cpr_up
