"""Proposed VS001 contract, deliberately not implemented."""
from collections.abc import Sequence
from financial_core.errors import CapabilityNotImplementedError


def present_value(cashflows: Sequence[float], rate: float) -> float:
    """Discount periodic signed flows indexed from t=0 (future implementation)."""
    raise CapabilityNotImplementedError("VS001 PV is not implemented; see SDK-006")
