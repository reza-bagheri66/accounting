# PinMarket Accounting — Open Decisions & Architecture Backlog

This document tracks unresolved product and architecture questions, proposals, assumptions, and items requiring research. Its purpose is to preserve them for later review.

**Important:** An item in this document is NOT an approved product or architecture decision unless its status is explicitly changed to **Agreed** and the agreement is recorded in `PRODUCT_DECISIONS.md`.

## Status vocabulary

- **Open** — unresolved; alternatives and consequences still need evaluation.
- **Proposed** — a candidate direction has been suggested, but not approved.
- **Research required** — external, legal, regulatory, vendor, or technical verification is needed.
- **Deferred** — intentionally postponed until a dependency or design stage is reached.
- **Agreed** — explicitly approved; move or summarize the decision in `PRODUCT_DECISIONS.md`.

## 1. Product scope and release planning

| ID | Topic | Current status | Questions / follow-up |
|---|---|---|---|
| OD-001 | Initial free-edition scope | Open | Which capabilities are included in the first useful release, and which are deferred? |
| OD-002 | Professional and enterprise editions | Open | Which advanced features, limits, deployment options, and support capabilities distinguish editions? |
| OD-003 | Payroll, fixed assets, and tax modules | Deferred | Define scope, dependencies, and release priority after core accounting. |
| OD-004 | Supported business types | Open | Identify initial target businesses and industry-specific requirements. |
| OD-005 | Multi-currency support | Open | Decide whether it is required in the first release and define exchange-rate and revaluation rules. |

## 2. Overall architecture and technology

| ID | Topic | Current status | Questions / follow-up |
|---|---|---|---|
| OD-010 | Modular monolith vs. services | Proposed | A modular monolith is a candidate starting point; validate boundaries, deployment, scaling, and operational complexity before deciding. |
| OD-011 | Application/client technology | Open | Evaluate desktop, web, mobile, and hybrid options against offline-first requirements and device integrations. |
| OD-012 | Local database technology | Open | Evaluate local persistence, durability, encryption, migrations, backup, and multi-device behavior. |
| OD-013 | Central database technology | Open | Select based on integrity, concurrency, reporting, operations, and hosting requirements. |
| OD-014 | Module boundaries and ownership | Open | Define bounded contexts, data ownership, internal contracts, and allowed dependencies. |
| OD-015 | Multi-tenant and organization model | Open | Define tenant isolation, organization membership, branches, and data partitioning. |
| OD-016 | Backup, restore, and disaster recovery | Open | Define local and central backup, recovery objectives, export, and restore testing. |

## 3. Offline-first and synchronization

| ID | Topic | Current status | Questions / follow-up |
|---|---|---|---|
| OD-020 | Synchronization protocol and engine | Open | Choose transport, protocol, scheduling, retries, acknowledgements, and versioning. |
| OD-021 | Event/outbox and idempotency design | Proposed | Evaluate durable local operation queues, unique event IDs, idempotent processing, and replay safety. |
| OD-022 | Conflict resolution policy | Open | Define conflict handling by data type; financial postings must never be silently overwritten. |
| OD-023 | Concurrent offline and online sales | Open | Define behavior when multiple devices sell or reserve the same stock while disconnected. |
| OD-024 | Device identity and lifecycle | Open | Define device registration, revocation, ownership, key rotation, and lost-device handling. |
| OD-025 | Offline permissions and approvals | Open | Decide how role changes, approval limits, and revoked access behave while a device is offline. |
| OD-026 | Local data security | Open | Define encryption at rest, key management, session security, and protection on shared devices. |

## 4. Accounting core and chart of accounts

| ID | Topic | Current status | Questions / follow-up |
|---|---|---|---|
| OD-030 | Chart-of-accounts structure | Proposed | Group / control / subsidiary account concepts have been discussed; determine final hierarchy and flexibility. |
| OD-031 | Fixed, flexible, or hybrid account coding | Proposed | Hybrid template plus organization-level extensions is a candidate; define constraints and migration. |
| OD-032 | Analytical dimensions | Proposed | Evaluate party, branch, sales channel, cost center, project, and other dimensions separately from account hierarchy. |
| OD-033 | Subsidiary ledgers and general ledger | Proposed | Design receivables/payables subledgers and enforce reconciliation with control accounts. |
| OD-034 | Journal lifecycle and posting rules | Proposed | Finalize draft, validation, posting, reversal, period closing, and correction rules. |
| OD-035 | Accounting periods and year-end closing | Open | Define period locking, adjustments, opening balances, and reopening authorization. |
| OD-036 | Currency precision and rounding | Open | Define currency precision, tax rounding, line/document rounding, and balancing tolerances. |
| OD-037 | Iranian accounting and tax rules | Research required | Verify applicable accounting standards, tax, VAT, invoicing, and statutory reporting requirements with authoritative sources and qualified experts. |
| OD-038 | Audit trail and immutable financial history | Proposed | Define audit records, actor attribution, evidence retention, and correction workflows. |

## 5. Party management, receivables, and payables

| ID | Topic | Current status | Questions / follow-up |
|---|---|---|---|
| OD-040 | Shared Party identity model | Proposed | One party identity may hold multiple roles (customer, supplier, employee); define identity matching and duplicate resolution. |
| OD-041 | Organization-specific party account | Proposed | Define organization-specific customer/supplier settings, credit limits, terms, and account mapping. |
| OD-042 | Receivable/payable document model | Open | Define invoices, debit/credit notes, advances, deposits, and other open items. |
| OD-043 | Settlement allocation model | Proposed | Many-to-many allocation between receipts/payments and invoices; define unallocated balances and reversals. |
| OD-044 | Aging and due-date calculations | Open | Define aging buckets, due-date rules, partial settlements, and reporting cut-off behavior. |
| OD-045 | Party subledger reconciliation | Proposed | Define continuous reconciliation, exception detection, and repair procedures. |

## 6. Treasury and payment operations

| ID | Topic | Current status | Questions / follow-up |
|---|---|---|---|
| OD-050 | Treasury module boundaries | Proposed | Cash, bank, receipts, payments, cheques, transfers, reconciliation, and settlements are candidate subdomains. |
| OD-051 | Cash register and cash-count model | Proposed | Define multiple cashboxes, custodians, shifts, cash counts, shortages, and overages. |
| OD-052 | Bank account and statement model | Proposed | Define bank accounts, statement import formats, transaction matching, and reconciliation workflow. |
| OD-053 | Payment terminal integration | Proposed | Support direct terminal integration where a PSP/device provides an approved SDK/API/protocol; retain manual and statement-import alternatives. |
| OD-054 | Payment terminal identity | Proposed | Consider a PaymentTerminal record with internal ID, terminal ID, merchant ID, PSP, linked bank account, branch, and cashbox. Verify which identifiers are actually available and safe to store. |
| OD-055 | POS transaction verification | Open | Define trusted success confirmation, reference identifiers (e.g. RRN/trace), duplicate detection, timeout, reversal, and uncertain-result handling. |
| OD-056 | Desktop/local bridge for terminals | Open | Determine whether browser clients require a local agent/bridge, and evaluate desktop and Android Smart POS integration options. |
| OD-057 | Cheque lifecycle | Proposed | Define received/issued cheque states, endorsements, deposit, collection, return, cancellation, and full status history. |
| OD-058 | Internal fund transfers | Proposed | Treat transfers between organization-owned cash/bank accounts as transfers, not income or expense; define fees and in-transit states. |
| OD-059 | Payment provider settlement | Proposed | Reconcile gross transactions, fees, deductions, net settlements, and bank deposits. |
| OD-060 | Payment provider/PSP coverage | Research required | Identify Iranian PSPs, terminal models, official SDK/API access, certification, commercial conditions, and supported connection methods. |

## 7. Sales, purchasing, and sales channels

| ID | Topic | Current status | Questions / follow-up |
|---|---|---|---|
| OD-070 | Sales module architecture | Open | Define quotations, orders, invoices, returns, discounts, taxes, delivery, and cancellation lifecycle. |
| OD-071 | Purchase module architecture | Open | Define purchase orders, invoices, returns, landed costs, supplier credits, and approval workflow. |
| OD-072 | Sales channel model | Proposed | Represent channel as structured transaction data; support physical, PinMarket, and external online channels. |
| OD-073 | Channel reporting and profitability | Open | Define gross/net sales, returns, discounts, fees, taxes, cost attribution, and channel profitability. |
| OD-074 | Marketplace-originated sale ingestion | Proposed | Use controlled, traceable, idempotent integration; avoid manual duplicate entry. |
| OD-075 | Payment timing vs. sale recognition | Proposed | Keep sale, receivable creation, payment capture, provider settlement, and bank deposit as distinct events. |

## 8. Inventory and external integrations

| ID | Topic | Current status | Questions / follow-up |
|---|---|---|---|
| OD-080 | Accounting–inventory contract | Open | Define commands/events, ownership, versioning, retries, and failure recovery without direct cross-system table writes. |
| OD-081 | Stock valuation and accounting integration | Open | Select valuation policy and define when inventory movements create accounting effects. |
| OD-082 | Online stock reservation | Open | Define available, reserved, held, damaged, and sellable quantities and reservation expiry. |
| OD-083 | Offline inventory conflict policy | Open | Define behavior for simultaneous offline sales, stock adjustments, and online reservations. |
| OD-084 | External integration framework | Open | Define connector contracts, credentials, event delivery, observability, and partner onboarding. |

## 9. Users, permissions, and governance

| ID | Topic | Current status | Questions / follow-up |
|---|---|---|---|
| OD-090 | Authorization model | Open | Translate organizational and specialist roles into granular permissions, scopes, approval limits, and separation of duties. |
| OD-091 | Approval workflows | Open | Define approval policies for payments, discounts, journals, refunds, and sensitive changes. |
| OD-092 | Audit and retention policy | Research required | Determine legal retention, privacy, and audit requirements for financial and personal data. |

## 10. Design topics currently in progress

The following topics have been discussed in architecture sessions but are not yet approved as final designs:

1. **Party Management:** shared party identity, customer/supplier roles, and organization-specific financial relationships.
2. **Receivables and Payables:** customer and supplier subsidiary ledgers, control accounts, advances, and open-item balances.
3. **Settlement Allocation:** many-to-many allocation of receipts/payments to invoices, including unallocated amounts.
4. **Treasury:** cashboxes, bank accounts, receipts, payments, cheques, transfers, reconciliation, and marketplace settlements.
5. **Payment Terminal Integration:** direct integration where officially supported, plus manual and statement-import fallbacks.
6. **Sales and Purchasing:** document lifecycle, returns, discounts, taxes, and their financial effects.
7. **Marketplace Settlement:** gross sales, fees, deductions, net payable, and actual bank deposit as distinct concepts.

## 11. Review and decision workflow

When an open item is discussed:

1. Record alternatives, assumptions, constraints, and consequences here.
2. Do not treat a suggested option as approved merely because it appears in this backlog.
3. When explicitly agreed, update the relevant section of `PRODUCT_DECISIONS.md`.
4. Change the corresponding item here to **Agreed**, link or name the decision section, and retain enough context to understand why it was decided.
5. If a decision is later revisited, record the review and rationale rather than silently erasing history.

## Document Status

Living backlog. This document is intentionally broader than the approved product-decision record. Items may be added, refined, split, deferred, or closed as architecture work progresses.
