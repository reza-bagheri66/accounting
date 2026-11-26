import uuid

from django.db import models
from django.db.models import Q


class AccountingEntity(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    name = models.CharField(max_length=160)
    created_at = models.DateTimeField(auto_now_add=True)


class AccountingPeriod(models.Model):
    class Status(models.TextChoices):
        OPEN = "OPEN", "Open"
        CLOSED = "CLOSED", "Closed"

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    entity = models.ForeignKey(AccountingEntity, on_delete=models.PROTECT)
    starts_on = models.DateField()
    ends_on = models.DateField()
    status = models.CharField(max_length=8, choices=Status.choices, default=Status.OPEN)

    class Meta:
        constraints = [
            models.CheckConstraint(condition=Q(ends_on__gte=models.F("starts_on")), name="poc_period_dates_valid"),
            models.UniqueConstraint(fields=["entity", "starts_on", "ends_on"], name="poc_period_entity_dates_uniq"),
        ]


class LedgerAccount(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    entity = models.ForeignKey(AccountingEntity, on_delete=models.PROTECT)
    code = models.CharField(max_length=32)
    name = models.CharField(max_length=160)
    is_active = models.BooleanField(default=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(fields=["entity", "code"], name="poc_account_entity_code_uniq"),
        ]


class RecognitionUnit(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    entity = models.ForeignKey(AccountingEntity, on_delete=models.PROTECT)
    canonical_source_ref = models.CharField(max_length=180)
    purpose_code = models.CharField(max_length=64)
    unit_key = models.CharField(max_length=180)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["entity", "canonical_source_ref", "purpose_code", "unit_key"],
                name="poc_recognition_unit_identity_uniq",
            ),
        ]


class JournalEntry(models.Model):
    class Status(models.TextChoices):
        DRAFT = "DRAFT", "Draft"
        POSTED = "POSTED", "Posted"

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    entity = models.ForeignKey(AccountingEntity, on_delete=models.PROTECT)
    period = models.ForeignKey(AccountingPeriod, on_delete=models.PROTECT)
    recognition_unit = models.ForeignKey(
        RecognitionUnit, null=True, blank=True, on_delete=models.PROTECT
    )
    reversal_of = models.OneToOneField(
        "self", null=True, blank=True, on_delete=models.PROTECT, related_name="reversal"
    )
    currency_code = models.CharField(max_length=8)
    status = models.CharField(max_length=8, choices=Status.choices, default=Status.DRAFT)
    posted_at = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["recognition_unit"],
                condition=Q(recognition_unit__isnull=False, reversal_of__isnull=True),
                name="poc_original_journal_per_recognition_unit_uniq",
            ),
            models.CheckConstraint(
                condition=(
                    Q(status="DRAFT", posted_at__isnull=True)
                    | Q(status="POSTED", posted_at__isnull=False)
                ),
                name="poc_journal_status_posted_at_consistent",
            ),
        ]


class PostingCommand(models.Model):
    class Outcome(models.TextChoices):
        PENDING = "PENDING", "Pending"
        POSTED = "POSTED", "Posted"
        REJECTED = "REJECTED", "Rejected"
        DUPLICATE = "DUPLICATE", "Duplicate"

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    entity = models.ForeignKey(AccountingEntity, on_delete=models.PROTECT)
    idempotency_key = models.CharField(max_length=180)
    request_fingerprint = models.CharField(max_length=64)
    outcome = models.CharField(max_length=10, choices=Outcome.choices, default=Outcome.PENDING)
    journal = models.OneToOneField(
        JournalEntry, null=True, blank=True, on_delete=models.PROTECT, related_name="posting_command"
    )
    error_code = models.CharField(max_length=64, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(fields=["entity", "idempotency_key"], name="poc_command_entity_key_uniq"),
        ]


class JournalLine(models.Model):
    class Side(models.TextChoices):
        DEBIT = "DEBIT", "Debit"
        CREDIT = "CREDIT", "Credit"

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    journal = models.ForeignKey(JournalEntry, on_delete=models.PROTECT, related_name="lines")
    account = models.ForeignKey(LedgerAccount, on_delete=models.PROTECT)
    side = models.CharField(max_length=6, choices=Side.choices)
    amount = models.DecimalField(max_digits=38, decimal_places=12)
    memo = models.CharField(max_length=240, blank=True)

    class Meta:
        constraints = [
            models.CheckConstraint(condition=Q(amount__gt=0), name="poc_journal_line_amount_positive"),
            models.CheckConstraint(condition=Q(side__in=["DEBIT", "CREDIT"]), name="poc_journal_line_side_valid"),
        ]


class AuditEvent(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    entity = models.ForeignKey(AccountingEntity, on_delete=models.PROTECT)
    event_type = models.CharField(max_length=80)
    subject_id = models.CharField(max_length=80)
    payload = models.JSONField(default=dict)
    created_at = models.DateTimeField(auto_now_add=True)


class OutboxMessage(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    entity = models.ForeignKey(AccountingEntity, on_delete=models.PROTECT)
    event_type = models.CharField(max_length=80)
    dedupe_key = models.CharField(max_length=180)
    payload = models.JSONField(default=dict)
    created_at = models.DateTimeField(auto_now_add=True)
    published_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(fields=["entity", "dedupe_key"], name="poc_outbox_entity_dedupe_uniq"),
        ]
