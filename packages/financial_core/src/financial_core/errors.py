"""Proposed error taxonomy; final API requires ADR approval."""
class InputValidationError(ValueError):
    """Invalid input type or representation."""

class DomainError(ValueError):
    """Input outside the declared mathematical domain."""

class NumericalError(ArithmeticError):
    """Numerical result cannot be represented reliably."""

class CapabilityNotImplementedError(NotImplementedError):
    """Capability belongs to a later vertical slice."""
