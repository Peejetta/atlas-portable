"""Convert dollars at the boundary, keeping ledger arithmetic integral."""

from decimal import Decimal
from fractions import Fraction
from math import ceil

MICRO_PER_USD = 1_000_000


def to_micro(usd: str | int | Decimal) -> int:
    """Round a charge or price up to the next micro-dollar."""
    if isinstance(usd, bool) or not isinstance(usd, (str, int, Decimal)):
        raise ValueError("expected a decimal USD amount")
    return ceil(Fraction(Decimal(usd)) * MICRO_PER_USD)


def from_micro(micro: int) -> Decimal:
    return Decimal(micro) / MICRO_PER_USD


def format(micro: int) -> str:
    return f"US${from_micro(micro):.6f}"
