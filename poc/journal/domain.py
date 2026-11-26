"""Pure, test-only validation for the JOURNAL-POC-MONEY-001 profile."""

from dataclasses import dataclass
from decimal import Decimal, InvalidOperation
from enum import StrEnum
from typing import Iterable


CURRENCY_ID = "TEST-CURRENCY-001"
QUANTUM = Decimal("0.01")
MAX_AMOUNT = Decimal("10000000000000000")


class JournalValidationError(ValueError):
    pass


class Side(StrEnum):
    DEBIT = "DEBIT"
    CREDIT = "CREDIT"


@dataclass(frozen=True, slots=True)
class LineInput:
    line_id: str
    account_id: str
    side: Side
    amount: Decimal
    currency_id: str = CURRENCY_ID


@dataclass(frozen=True, slots=True)
class Balance:
    currency_id: str
    debit_total: Decimal
    credit_total: Decimal


def canonical_test_amount(value: Decimal) -> Decimal:
    if not isinstance(value, Decimal):
        raise JournalValidationError("amount must be Decimal; floats and integers are forbidden")
    if not value.is_finite():
        raise JournalValidationError("amount must be finite")
    if value <= 0:
        raise JournalValidationError("line amount must be positive")
    if value.as_tuple().exponent < -2:
        raise JournalValidationError("amount scale exceeds the two-decimal test profile")
    if value >= MAX_AMOUNT:
        raise JournalValidationError("amount exceeds the test profile magnitude")
    try:
        normalized = value.quantize(QUANTUM)
    except InvalidOperation as exc:
        raise JournalValidationError("amount cannot be represented by the test profile") from exc
    if normalized != value:
        raise JournalValidationError("amount requires rounding, which is forbidden")
    return normalized


def validate_balanced_lines(lines: Iterable[LineInput], currency_id: str = CURRENCY_ID) -> Balance:
    items = tuple(lines)
    if len(items) < 2:
        raise JournalValidationError("a journal requires at least two lines")

    line_ids = [line.line_id for line in items]
    if any(not value for value in line_ids) or len(set(line_ids)) != len(line_ids):
        raise JournalValidationError("line identities must be non-empty and unique")

    debit = Decimal("0.00")
    credit = Decimal("0.00")
    for line in items:
        if not line.account_id:
            raise JournalValidationError("account identity is required")
        if line.currency_id != currency_id:
            raise JournalValidationError("all lines must use the explicit test currency")
        amount = canonical_test_amount(line.amount)
        if line.side == Side.DEBIT:
            debit += amount
        elif line.side == Side.CREDIT:
            credit += amount
        else:
            raise JournalValidationError("line side must be explicitly DEBIT or CREDIT")

    if debit != credit:
        raise JournalValidationError("journal is not balanced")
    return Balance(currency_id=currency_id, debit_total=debit, credit_total=credit)
