"""Proposed VS001 contract, deliberately not implemented."""
from financial_core.errors import CapabilityNotImplementedError


def holding_period_return(initial_price: float, final_price: float, income: float) -> float:
    """Return a non-annualized decimal HPR (future implementation)."""
    raise CapabilityNotImplementedError("VS001 HPR is not implemented; see SDK-006")
