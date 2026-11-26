from decimal import Decimal
from django.test import SimpleTestCase

from journal.domain import (
    CURRENCY_ID,
    JournalValidationError,
    LineInput,
    Side,
    canonical_test_amount,
    validate_balanced_lines,
)


class JournalDomainContractTests(SimpleTestCase):
    def valid_lines(self):
        return [
            LineInput("TEST-LINE-001", "TEST-ACCOUNT-A", Side.DEBIT, Decimal("125.50")),
            LineInput("TEST-LINE-002", "TEST-ACCOUNT-B", Side.CREDIT, Decimal("125.50")),
        ]

    def test_baseline_fixture_is_exactly_balanced(self):
        result = validate_balanced_lines(self.valid_lines())
        self.assertEqual(result.currency_id, CURRENCY_ID)
        self.assertEqual(result.debit_total, Decimal("125.50"))
        self.assertEqual(result.credit_total, Decimal("125.50"))

    def test_unbalanced_journal_is_rejected(self):
        lines = self.valid_lines()
        lines[1] = LineInput("TEST-LINE-002", "TEST-ACCOUNT-B", Side.CREDIT, Decimal("125.49"))
        with self.assertRaises(JournalValidationError):
            validate_balanced_lines(lines)

    def test_float_is_rejected(self):
        with self.assertRaises(JournalValidationError):
            canonical_test_amount(125.50)

    def test_zero_and_negative_amounts_are_rejected(self):
        for value in (Decimal("0.00"), Decimal("-0.01")):
            with self.subTest(value=value), self.assertRaises(JournalValidationError):
                canonical_test_amount(value)

    def test_rounding_and_unsupported_scale_are_rejected(self):
        for value in (Decimal("1.001"), Decimal("1.000")):
            with self.subTest(value=value), self.assertRaises(JournalValidationError):
                canonical_test_amount(value)

    def test_currency_mixing_is_rejected(self):
        lines = self.valid_lines()
        lines[1] = LineInput("TEST-LINE-002", "TEST-ACCOUNT-B", Side.CREDIT, Decimal("125.50"), "OTHER")
        with self.assertRaises(JournalValidationError):
            validate_balanced_lines(lines)

    def test_duplicate_or_empty_line_identity_is_rejected(self):
        lines = self.valid_lines()
        lines[1] = LineInput("TEST-LINE-001", "TEST-ACCOUNT-B", Side.CREDIT, Decimal("125.50"))
        with self.assertRaises(JournalValidationError):
            validate_balanced_lines(lines)

    def test_single_line_is_rejected(self):
        with self.assertRaises(JournalValidationError):
            validate_balanced_lines(self.valid_lines()[:1])
