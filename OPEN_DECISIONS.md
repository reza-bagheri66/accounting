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
| OD-070 | Sales module architecture | Proposed | A detailed conceptual design has been discussed: orders, invoices, receipts, returns, discounts, channels, delivery, and financial posting are distinct concerns. Validate lifecycle, tax/legal requirements, and edge cases before approval. |
| OD-071 | Purchase module architecture | Proposed | Candidate separation: purchase request/order, goods receipt, supplier invoice, supplier credit/return, and payment are distinct records/processes. Define three-way matching, GRNI, landed-cost allocation, and accounting/inventory ownership. |
| OD-072 | Sales channel model | Partially agreed | Direct/in-store and PinMarket sales share one store-owned ledger and use structured channel attribution. Final taxonomy and extensibility remain open. |
| OD-073 | Channel reporting and profitability | Partially agreed | Channel-separated and consolidated sales reports are required. Define gross/net sales, returns, discounts, fees, taxes, cost attribution, and channel profitability. |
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
| OD-090 | Authorization model | Proposed | Candidate model separates User, Organization, Employee, Membership, organizational/specialist roles, permissions, and data scopes. Define tenant isolation, branch scope, SoD, and offline authorization. |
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

## 12. Detailed architecture-session backlog (2026-11-25)

This section expands the earlier topic list with design work completed in architecture discussions. All entries below remain Proposed, Open, or Research required unless explicitly stated otherwise. They are not approved implementation specifications.

### 12.1 Accounting core and financial posting

| ID | Topic | Current status | Questions / follow-up |
|---|---|---|---|
| OD-100 | Accounting core boundaries | Proposed | General ledger owns posted financial records; operational modules submit financial events through contracts rather than writing journal lines directly. Validate module boundaries and posting responsibilities. |
| OD-101 | Journal-entry lifecycle | Proposed | Draft, validation, posting, reversal/adjustment were discussed. Finalize legal transitions, period controls, correction policy, and authorization. |
| OD-102 | Posting engine and accounting rules | Open | Define rule selection, source-event mapping, balancing, rounding, tax treatment, and reproducibility. |
| OD-103 | Financial event contract | Proposed | Candidate fields: event ID, organization, source system/type/ID, event type, occurrence/receipt times, payload, processing state, and idempotency identity. Define schema evolution and replay. |
| OD-104 | Posting atomicity and idempotency | Proposed | Ensure source event processing cannot create duplicate postings; define transactional boundaries, outbox/inbox, retries, and repair. |
| OD-105 | Financial period locks and backdated events | Open | Define posting-date rules, closed periods, adjustments, and controlled reopening. |

### 12.2 Party, subledger, receivables, payables, and settlement

| ID | Topic | Current status | Questions / follow-up |
|---|---|---|---|
| OD-110 | Party and PartyRole model | Proposed | One identity may have multiple roles such as customer, supplier, employee, or other party. Define identity verification, deduplication, and merge history. |
| OD-111 | Organization-specific PartyAccount | Proposed | Store credit limit, terms, due dates, control-account mapping, and organization-specific codes at the organization-party relationship. |
| OD-112 | Receivable and payable open items | Proposed | Define invoice balances, due dates, partial settlement, advances, credit/debit notes, write-offs, and dispute states. |
| OD-113 | Subledger entries | Proposed | Define immutable subsidiary-ledger movements and their relationship to operational documents and general-ledger posting. |
| OD-114 | Subledger/general-ledger reconciliation | Proposed | Enforce and monitor equality between party subledger balances and control accounts; define exception handling and audit evidence. |
| OD-115 | Settlement allocation | Proposed | Support many-to-many allocation between receipts/payments and invoices; allocation must not repost the original receipt/payment. Define reversals and unallocated credit. |
| OD-116 | Receivable/payable aging | Open | Define aging basis, cut-off date, due-date calculations, disputed items, and partial payments. |

### 12.3 Treasury and payment operations

| ID | Topic | Current status | Questions / follow-up |
|---|---|---|---|
| OD-120 | Treasury subdomain boundaries | Proposed | Cash management, bank accounts, receipts, payments, cheques, transfers, reconciliation, and settlements are candidate subdomains. |
| OD-121 | Cashbox balance model | Proposed | Derive balances from movements; any cached balance must be rebuildable. Define cash counts, custodians, shifts, petty cash, shortages, and overages. |
| OD-122 | Bank statement reconciliation | Proposed | Import statements, match bank-only/accounting-only entries, detect duplicates and amount/date/reference differences, and retain reconciliation history. |
| OD-123 | Receipt/payment lifecycle | Proposed | Separate initiation, authorization, execution, confirmation, allocation, and accounting posting. Define uncertain outcomes and reversals. |
| OD-124 | POS transaction vs. bank settlement | Proposed | A successful terminal transaction is not necessarily a bank deposit. Model terminal transaction, provider settlement, fees, net payable, and bank deposit separately. |
| OD-125 | Cheque lifecycle and history | Proposed | Define received and issued cheque states, endorsements, deposit, collection, return, cancellation, and custody. |
| OD-126 | Internal cash/bank transfer | Proposed | Treat transfers as balance movements, not income/expense; define in-transit state, fees, and atomicity. |
| OD-127 | Marketplace settlement accounting | Proposed | Reconcile gross sales, commission/fees/deductions, net receivable, partial settlements, and actual bank deposits. |

### 12.4 Sales and purchasing design details

| ID | Topic | Current status | Questions / follow-up |
|---|---|---|---|
| OD-130 | Sales order/invoice/receipt separation | Proposed | Keep order, invoice, and receipt as separate business objects even when a cash sale creates them close together. Define lifecycle and relationships. |
| OD-131 | Sales invoice snapshots and tax lines | Proposed | Preserve item description, unit, price, discount, tax basis/rate/result, and other legally relevant values at issue time. |
| OD-132 | Sales returns and credit documents | Proposed | Link return documents to original invoices; separate physical return disposition, financial credit/refund, and inventory movement. |
| OD-133 | Discounts and price authorization | Open | Define line/document discounts, campaigns, limits, approvals, and historical price preservation. |
| OD-134 | Purchase request/order/receipt/invoice/payment separation | Proposed | Keep purchase request, purchase order, goods receipt, supplier invoice, and payment distinct. Define partial receipts and invoices. |
| OD-135 | Purchase three-way matching | Proposed | Compare purchase order, goods receipt, and supplier invoice for quantities, prices, tax, and tolerances; define exceptions and approval. |
| OD-136 | Purchase landed costs | Open | Allocate freight, insurance, customs, and other costs to inventory/items under the selected valuation policy. Define allocation methods and later adjustments. |
| OD-137 | Purchase returns and supplier credit notes | Proposed | Link returns/credit notes to source documents; separate physical return, supplier balance, and inventory effect. |
| OD-138 | Goods received not invoiced (GRNI) | Open | Determine whether receipt creates an accrual/clearing balance and how invoice matching clears or adjusts it. Depends on accounting and inventory policy. |
| OD-139 | Cash/accrual and perpetual/periodic inventory policy | Research required | Select applicable accounting policies and validate with Iranian accounting requirements and qualified professionals. |

### 12.5 Tax and statutory compliance

| ID | Topic | Current status | Questions / follow-up |
|---|---|---|---|
| OD-140 | Tax rules engine | Proposed | Version rules by jurisdiction, tax type, applicability, effective dates, source, and approval/publication state. |
| OD-141 | VAT input/output treatment | Proposed | Separate output tax, input tax charged, recoverable input tax, non-recoverable tax, and period settlement. Validate legal eligibility rules. |
| OD-142 | Tax snapshot on invoice lines | Proposed | Preserve rule version, tax status, basis, rate, amount, exemption reason, and rounding at transaction time. |
| OD-143 | Income-tax adjustments | Proposed | Keep accounting profit distinct from taxable income and preserve tax adjustments/reconciliation. |
| OD-144 | Payroll tax rules | Proposed | Share tax-rule infrastructure where appropriate while retaining payroll-specific calculations and legal rules. |
| OD-145 | Iranian e-invoicing / taxpayer-system integration | Research required | Verify current official schemas, APIs, signing/authentication, identifiers, submission/correction/cancellation rules, and provider requirements from authoritative sources. |
| OD-146 | Tax document status and reconciliation | Proposed | Separate internal invoice status from external submission/acceptance status; preserve attempts, responses, identifiers, and idempotent retries. |
| OD-147 | Tax retention and audit evidence | Research required | Determine statutory retention periods, evidence requirements, privacy controls, and jurisdiction-specific obligations. |

### 12.6 Organization, membership, authorization, and governance

| ID | Topic | Current status | Questions / follow-up |
|---|---|---|---|
| OD-150 | User/Organization/Employee separation | Proposed | User is an identity; Organization owns business data; Employee is an organization-specific work relationship. Define cases where a user is not an employee. |
| OD-151 | Multi-organization membership | Proposed | A user may belong to multiple organizations with distinct roles and scopes. Define invitations, membership lifecycle, and active organization context. |
| OD-152 | Branch model | Proposed | Branch belongs to an organization; define branch-level data scope, documents, cashboxes, warehouses, and reporting. |
| OD-153 | Organizational vs. specialist roles | Proposed | Separate owner/manager/employee organizational responsibilities from accountant/cashier/sales/purchase specialist roles. |
| OD-154 | Permission and scope model | Proposed | Combine action permissions with organization, branch, department, own-record, or assigned-record scopes. Define policy evaluation and deny behavior. |
| OD-155 | Separation of duties | Proposed | Define incompatible creator/approver/executor combinations, thresholds, exceptions, and immutable audit trail for sensitive actions. |
| OD-156 | Approval workflow engine | Proposed | Reusable, versioned approval policies; approval is distinct from execution and financial posting. |
| OD-157 | Ownership transfer and last-owner protection | Proposed | Prevent an organization from becoming ownerless; define transfer verification, succession, and account deactivation. |
| OD-158 | Auditor/read-only access | Proposed | Define read-only access to records, evidence, and audit history without mutation or privilege escalation. |
| OD-159 | Tenant isolation enforcement | Proposed | Enforce organization ownership and authorization server-side; evaluate database-level defense-in-depth such as PostgreSQL RLS. |
| OD-160 | Offline permission validity/revocation | Open | Define cached permission leases, expiry, sensitive-operation restrictions, revocation propagation, and treatment of operations made while legitimately offline. |
| OD-161 | Security audit events | Proposed | Record membership, permission, ownership, sensitive-data access, and security changes with tamper-resistant controls. |

### 12.7 Notifications, tasks, and workflows

| ID | Topic | Current status | Questions / follow-up |
|---|---|---|---|
| OD-170 | Notification/task/workflow separation | Proposed | Notification informs, task requests action, workflow governs transitions; define their data models and relationships. |
| OD-171 | Domain event subscriptions | Proposed | Modules publish documented events; notification/workflow consumers must not read or mutate other modules' private tables. |
| OD-172 | Notification channels | Open | Evaluate in-app, local, push, email, and SMS channels, delivery preferences, provider cost, and consent. |
| OD-173 | Task assignment and escalation | Proposed | Define assignees, due dates, priority, reassignment, completion evidence, overdue state, and escalation policy. |
| OD-174 | Reminder scheduling and deduplication | Proposed | Support one-time/recurring reminders with unique execution identities and safe retries. |
| OD-175 | Workflow versioning and offline behavior | Open | Define policy snapshot at initiation, pending approvals while offline, and safe resumption after reconnect. |

### 12.8 Document and file management

| ID | Topic | Current status | Questions / follow-up |
|---|---|---|---|
| OD-180 | Document vs. FileObject distinction | Proposed | Business modules own business documents; shared infrastructure owns binary storage, metadata, access, and lifecycle. |
| OD-181 | Attachment relationships | Proposed | Support multiple files per document and carefully controlled file references; prevent attachment links from bypassing source-document permissions. |
| OD-182 | File versioning and integrity | Proposed | Preserve previous versions, hashes, uploader, timestamps, and current-version designation. |
| OD-183 | Secure file storage | Proposed | Define encryption, private access, signed/temporary retrieval, malware scanning, file-type validation, and size limits. |
| OD-184 | Offline file availability | Open | Define selective local caching, offline upload queue, conflict/version handling, and device storage limits. |
| OD-185 | Retention, legal hold, and deletion | Research required | Define jurisdiction-specific retention, legal holds, archival, user export, and controlled disposal. |
| OD-186 | Document search and extraction | Open | Evaluate metadata search, OCR, indexing, and human verification for extracted financial values. |

### 12.9 Reporting and business intelligence

| ID | Topic | Current status | Questions / follow-up |
|---|---|---|---|
| OD-190 | Operational vs. analytical reporting | Proposed | Start with operational reporting; define when materialized views or a separate analytical store become justified. |
| OD-191 | Financial report source of truth | Proposed | Financial statements and ledger reports should derive from posted accounting records, with traceable drill-down. |
| OD-192 | Shared analytical dimensions | Proposed | Define organization, branch, date/period, channel, party, product, warehouse, cost center, employee, and project dimensions. |
| OD-193 | KPI definitions and dashboard governance | Open | Define formula, owner, cut-off, inclusion/exclusion, and version for each metric. |
| OD-194 | Export security and reproducibility | Proposed | Apply the same permissions to exports; retain filters, generation time, data status, and report definition. |
| OD-195 | Data warehouse evolution | Deferred | Establish thresholds and architecture for analytical replicas/warehouse without prematurely adding infrastructure. |

### 12.10 Integration and API architecture

| ID | Topic | Current status | Questions / follow-up |
|---|---|---|---|
| OD-200 | Public API architecture | Open | Define API style, authentication, authorization, rate limits, versioning, pagination, and compatibility guarantees. |
| OD-201 | Integration gateway and adapters | Proposed | External systems connect through adapters/contracts; internal modules retain data ownership. |
| OD-202 | Webhook delivery and verification | Proposed | Define signatures, replay protection, retries, event ordering, acknowledgements, and dead-letter handling. |
| OD-203 | PinMarket accounting integration | Proposed | Define identity mapping, order ingestion, invoice linkage, returns/cancellations, fees, settlements, and reconciliation. |
| OD-204 | External inventory integration | Open | Define inventory commands/events and sellable-stock semantics without direct table access. |
| OD-205 | Connector credentials and lifecycle | Open | Define secret storage, scopes, rotation, revocation, partner onboarding, and audit. |
| OD-206 | API and event schema evolution | Open | Define compatibility, deprecation, version negotiation, and migration strategy. |

### 12.11 Cross-cutting implementation and validation

| ID | Topic | Current status | Questions / follow-up |
|---|---|---|---|
| OD-210 | Modular monolith validation | Proposed | Validate bounded contexts and dependency rules before choosing deployment topology. |
| OD-211 | Cross-module contract testing | Proposed | Define contract tests for events, commands, ownership, and integration boundaries. |
| OD-212 | Observability and operational recovery | Open | Define structured logs, metrics, traces, alerting, replay tools, and support diagnostics. |
| OD-213 | Backup/export/restore for offline data | Open | Define recovery and export across local and central stores, including encryption keys and sync queues. |
| OD-214 | Data migration and schema evolution | Open | Define safe migrations for offline clients, central database, event payloads, and long-lived documents. |

## 13. Architecture-session sequence and current progress

The following subjects have been explored in discussion. The numbering is a discussion sequence, not a release plan or approval order:

1. Product identity, independence, and scope.
2. Accounting core and general ledger.
3. Chart of accounts and analytical dimensions.
4. Party management, receivables, and payables.
5. Treasury and payment operations, including POS terminals.
6. Sales management.
7. Purchase management: a substantial provisional workflow and exception design is now documented in §14 and SYSTEM_ARCHITECTURE.md §§24–25; matching, GRNI, landed-cost, and policy decisions remain open.
8. Inventory: substantial provisional architecture is documented in §§16–21 and SYSTEM_ARCHITECTURE.md §§26–31; the inventory-to-accounting valuation boundary and remaining inventory decisions stay open.
9. Payroll and employee-related accounting; detailed design remains pending.
10. Fixed assets; detailed design remains pending.
11. Tax and compliance; conceptual architecture discussed, legal details require research.
12. Organization, branches, users, roles, and permissions.
13. Notifications, tasks, and workflows.
14. Document and file management.
15. Reporting and business intelligence.
16. Integration and API architecture introduced; detailed design remains pending.

This sequence records discussion progress and does not imply that all listed subjects have been fully specified.

## 14. Documentation rules

- PRODUCT_DECISIONS.md is the sole record of explicitly approved product-level decisions.
- OPEN_DECISIONS.md records unresolved questions, proposals, research, and deferred work.
- SYSTEM_ARCHITECTURE.md records the current architecture model and design proposals, with explicit status labels.
- A proposal may be documented in SYSTEM_ARCHITECTURE.md without being approved.
- When the user explicitly approves a decision, update PRODUCT_DECISIONS.md, update the related open item to Agreed, and update the architecture document to reflect the approved status.
- Do not silently convert a proposed model, illustrative amount, tax rate, workflow, or example into a product requirement.


## 12. Architecture work discussed — detailed proposals, not approved

The following records summarize architecture sessions through the design of integration/API architecture. They preserve the direction discussed without promoting it to an approved decision. Detailed descriptions are in `SYSTEM_ARCHITECTURE.md`.

| ID | Topic | Current status | Questions / follow-up |
|---|---|---|---|
| OD-093 | Modular architecture and bounded contexts | Proposed | Candidate modular-monolith approach with explicit module ownership and contracts. Validate whether it fits deployment, offline, and scaling needs. |
| OD-094 | Accounting journal and posting engine | Proposed | Candidate journal lifecycle, immutable posted entries, reversals/adjustments, balanced entries, period controls, and idempotent posting. Confirm accounting policies and statutory requirements. |
| OD-095 | Sales lifecycle and invoice model | Proposed | Separate sales order, sales invoice, receipt/payment, and settlement. Define issue/post timing, snapshots, returns, tax, delivery, and cancellation rules. |
| OD-096 | Purchase lifecycle and supplier invoice | Proposed | Separate purchase request/order, goods receipt, purchase invoice, return/credit note, and payment. Define partial receipts, matching, price/quantity tolerances, and service purchases. |
| OD-097 | Three-way matching and GRNI | Open | Decide how purchase order, goods receipt, and supplier invoice are matched; define received-not-invoiced accounting and exception handling. |
| OD-098 | Landed-cost allocation | Open | Define treatment and allocation of freight, insurance, customs, and other acquisition costs; coordinate with inventory valuation policy. |
| OD-099 | Tax rules engine and tax snapshots | Proposed | Candidate versioned, effective-dated tax rules; retain applied rule/version and calculated tax snapshot on documents. Verify jurisdiction-specific rules. |
| OD-100 | Iranian tax and e-invoicing integration | Research required | Verify current official requirements, taxpayer-system interfaces, invoice schemas, signatures/authentication, correction/void workflows, and provider terms with authoritative sources. |
| OD-101 | Organization, branch, and membership model | Proposed | Candidate Organization as data owner; Branch as organizational unit; user may hold memberships in multiple organizations. Define legal-entity boundaries and branch accounting policy. |
| OD-102 | Employee identity and membership relationship | Open | Decide whether Employee is separate from User and how staff without login accounts, external accountants, and former employees are represented. |
| OD-103 | Organizational and specialist roles | Proposed | Separate organizational roles (owner/manager/employee) from specialist roles (accountant/cashier/etc.); define assignment and inheritance rules. |
| OD-104 | Permission scopes and separation of duties | Proposed | Candidate action permissions with organization/branch/department/own/assigned-record scopes; define conflict rules and approval limits. |
| OD-105 | Approval workflow engine | Proposed | Shared configurable workflow candidate for payments, purchase invoices, expenses, discounts, journals, and sensitive changes. Define immutable workflow versions and execution boundaries. |
| OD-106 | Invitations and ownership transfer | Open | Define invitation lifecycle, secure tokens, expiry, revocation, multiple owners, last-owner protection, and ownership transfer safeguards. |
| OD-107 | Tenant isolation and PostgreSQL RLS | Research required | Threat-model cross-tenant access; assess server-side enforcement, database constraints, and RLS as defense-in-depth. |
| OD-108 | Offline authorization | Open | Define cached permission validity, revocation propagation, device trust, high-risk action restrictions, and treatment of operations created before revocation. |
| OD-109 | Security audit events | Proposed | Separate security audit events from financial change history; define tamper resistance, sensitive-read logging, retention, and access. |
| OD-110 | Notifications, tasks, and reminders | Proposed | Keep notifications, actionable tasks, reminders, and business workflows as distinct concepts; define channels, assignment, escalation, and deduplication. |
| OD-111 | Event delivery and transactional outbox | Proposed | Evaluate durable outbox, idempotent consumers, retry policy, ordering, dead-letter handling, and offline event queues. |
| OD-112 | Document and file management | Proposed | Separate business Document records from binary File objects; define attachments, many-to-many links, versioning, access inheritance, and archival. |
| OD-113 | File security and retention | Open | Define private storage, encryption/key management, malware validation, download audit, legal retention, deletion holds, and offline copies. |
| OD-114 | Reporting architecture | Proposed | Separate operational reports from analytical models; establish source-of-truth rules, drill-down, reproducibility, and performance strategy. |
| OD-115 | Financial and management report definitions | Open | Define accounting report formulas, management KPIs, channel profitability, branch allocation, period cut-offs, and treatment of provisional data. |
| OD-116 | Report exports and authorization | Proposed | PDF/Excel/CSV/print/API are candidate outputs; ensure export permissions and sensitive-data controls match on-screen access. |
| OD-117 | Public API architecture and versioning | Open | Define API consumers, authentication, scopes, version lifecycle, compatibility, rate limits, idempotency, and deprecation policy. |
| OD-118 | Integration gateway and connector framework | Proposed | Candidate gateway for PinMarket and third parties; define canonical contracts, mapping, credentials, observability, retries, and partner isolation. |
| OD-119 | Webhooks and inbound event processing | Open | Define signature verification, replay protection, event identity, ordering, retries, acknowledgements, and duplicate handling. |
| OD-120 | Marketplace accounting integration | Proposed | Preserve optional connection and independent operation; define order ingestion, invoice creation, payment/settlement distinction, returns, and reconciliation contracts. |
| OD-121 | Payment terminal integration workflow | Proposed | Candidate direct POS flow only where officially supported; validate amount, terminal/merchant identifiers, transaction references, uncertain outcomes, reversals, and settlement. |
| OD-122 | Tax input-credit eligibility | Open | Distinguish supplier-stated input tax from tax credit actually eligible/claimed; define evidence, review states, and period reporting. |
| OD-123 | Tax adjustments and taxable income | Proposed | Separate accounting profit from tax adjustments and taxable income; define jurisdiction-specific adjustment rules and audit evidence. |

## 13. Cross-cutting architecture principles under consideration

These are candidate principles from the design discussions, not approved implementation decisions:

1. Sales order, sales invoice, receipt/payment, provider settlement, and bank deposit are separate business events.
2. Purchase request/order, physical goods receipt, supplier invoice, supplier credit/return, and payment are separate business events.
3. The Sales module owns sales documents; Purchase owns purchasing documents; Inventory owns physical stock movements and valuation inputs; Treasury owns cash/bank movements; Accounting Core owns journal posting and general ledger. Exact ownership contracts still require validation.
4. Modules should communicate through explicit commands/events/contracts rather than direct writes to another module's tables.
5. Financial posting should be balanced, atomic, auditable, and idempotent; posted history should be corrected through controlled reversal/adjustment rather than silent mutation.
6. Tax calculations should retain the applied rule/version and document-time snapshot; later rule changes must not silently rewrite historical documents.
7. Notifications do not execute business operations; completing a task does not itself post a journal or move money.
8. Reports must expose their definitions, source data, filters, and ability to trace important totals to underlying records.
9. Offline operation requires explicit treatment of identity, device trust, authorization validity, duplicate delivery, and conflict resolution.
10. Shared infrastructure (files, workflow, notifications, reporting, integration) must not take ownership of domain records belonging to business modules.

## 14. Documentation update rule

For each new architecture session:
- Update this backlog with newly discussed proposals, unresolved questions, and research needs.
- Update `SYSTEM_ARCHITECTURE.md` with the detailed conceptual design and explicit status labels.
- Update `PRODUCT_DECISIONS.md` only when the user explicitly approves a product requirement or architecture decision.
- Never infer approval merely from "continue", discussion, or the presence of a proposal in an architecture document.


## 14. Purchase-management design expansion (2026-11-25)

The following expands the purchase concepts in Section 12.4 and SYSTEM_ARCHITECTURE.md. It is a candidate design, not an approved product decision or implementation specification.

### 14.1 Proposed ownership boundaries

- Purchasing owns procurement intent and commercial documents: purchase requests, supplier quotations/comparisons where enabled, purchase orders, supplier-invoice source documents, purchase returns/credit-note source documents, and matching evidence.
- Inventory owns goods receipts, inspection/disposition, warehouse movements, stock quantities, reservations, and inventory valuation records.
- Treasury owns supplier-payment execution, cash/bank movements, payment instruments, and payment confirmations.
- The receivables/payables context is the candidate owner of supplier open items, advances, settlement allocations, and payable aging; its final boundary remains open.
- Accounting Core owns posting rules, posted journal entries, control accounts, and the general ledger.
- Tax & Compliance owns tax-rule interpretation/evidence and statutory submission lifecycle, while Purchasing preserves the supplier-provided invoice data and transaction-time snapshots.
- Shared Document/File infrastructure owns binary objects and file lifecycle, not the commercial meaning of purchase documents.

No module may directly write another module's private tables. Cross-context effects use versioned commands/events and traceable references.

### 14.2 Purchase process as a configurable lifecycle

Candidate end-to-end flow:

Purchase Need/Request → Supplier Sourcing/Quotation (optional) → Purchase Order (optional by policy) → Goods Receipt and/or Service Acceptance → Supplier Invoice → Matching and Exception Resolution → Payable Open Item → Payment/Settlement → Reconciliation.

Not every purchase must pass through every stage. A small business may record a direct purchase invoice; a controlled organization may require request, approval, order, receipt, invoice, and payment. The system should support policy-driven controls without forcing enterprise workflow on every small store.

These stages are separate business facts. A purchase order is a commitment, not proof of receipt, supplier liability, or payment. A goods receipt is a physical/operational fact, not automatically a supplier invoice or a paid purchase. A supplier invoice is not proof that payment was executed.

### 14.3 Candidate business records

- PurchaseRequest: requested items/services, quantities, needed-by date, requesting branch/department, purpose, estimated cost, requester, and approval state.
- SupplierQuote: supplier offer, validity period, quoted lines, prices, currency, delivery terms, tax representation, and attachments. Quote comparison must preserve the quote snapshot used for selection.
- PurchaseOrder: supplier, organization/branch, order date, expected delivery, currency, commercial terms, lines, approved quantities/prices, status, and source request/quote references.
- GoodsReceipt: owned by Inventory; records received quantities, warehouse, receipt time, inspection, lot/serial/batch data where applicable, accepted/rejected quantities, and source purchase-order lines.
- ServiceAcceptance: candidate operational evidence for non-stock services; it must not be represented as a stock receipt.
- SupplierInvoice: supplier's original document identity and commercial/tax line snapshots, invoice date, issue/receipt dates, currency, references to order/receipts, charges, and validation state.
- PurchaseReturn: commercial return instruction/reference; the physical return movement is owned by Inventory.
- SupplierCreditNote: supplier-issued credit document; it adjusts supplier commercial/financial obligation through the payable contract.
- LandedCostDocument: freight, insurance, customs, handling, or other attributable acquisition-cost evidence, with allocation basis and source references.
- MatchingCase: comparison of order, receipt/service acceptance, invoice, and cost documents; records matched quantities/amounts, exceptions, tolerances, decisions, and approver evidence.

These are conceptual records. Their final aggregate boundaries and schemas require validation.

### 14.4 Partial, split, and many-to-many flows

The model should not assume one order equals one receipt equals one invoice.

- One purchase order may be fulfilled by multiple partial receipts.
- One receipt may contain lines from multiple purchase-order lines only where the receiving process can preserve exact source-line allocation.
- One supplier invoice may bill several orders or receipts.
- One order may be invoiced through multiple supplier invoices.
- A supplier invoice may arrive before, during, or after physical receipt.
- A receipt may be accepted in part and rejected in part.
- A single supplier invoice line may need allocation across multiple receipt/order lines; the allocation evidence must be retained.
- A purchase may be direct-to-expense, service-based, non-stock, or inventory-related.

Explicit allocation records are preferred over inferred relationships. Quantity and amount matching must use the applicable unit conversions, currency precision, tax basis, and rounding policy.

### 14.5 Matching and exception controls

Three-way matching is a candidate control among Purchase Order, Inventory Goods Receipt/Service Acceptance, and Supplier Invoice. Matching should occur at line/allocation level, not only by document totals.

Candidate comparison dimensions:
- Supplier and organization identity.
- Item/service identity and unit of measure.
- Ordered, received, accepted, rejected, returned, and invoiced quantities.
- Unit price, discounts, currency, and exchange-rate evidence where applicable.
- Tax category, tax basis, rate, amount, and exemption evidence.
- Freight and other additional charges.
- Dates, references, duplicate supplier invoice identity, and document status.

Candidate exception categories:
- Invoice without order.
- Receipt without order or over-receipt.
- Invoice quantity above accepted quantity.
- Price variance beyond configured tolerance.
- Duplicate supplier invoice number/identity.
- Tax or currency mismatch.
- Rejected/damaged goods still invoiced.
- Missing service acceptance.
- Unallocated freight/landed cost.
- Supplier credit note without a valid source reference.

A tolerance may permit automatic match only within a formally configured policy. Tolerance must not silently rewrite source documents. Out-of-tolerance cases require an exception record and authorized resolution (accept variance, request correction/credit, return goods, amend future order, or hold payment). The exact tolerances, approver limits, and auto-match eligibility remain open.

### 14.6 Supplier invoice validation and payable creation

Purchasing should preserve the supplier's original invoice identity and immutable transaction-time line snapshots. Validation should cover required supplier identity, document number/date, currency, arithmetic, tax evidence, line totals, duplicate detection, and references to order/receipt/acceptance.

A supplier invoice may be:
- Draft/entered.
- Submitted for validation.
- Matched, partially matched, or exception-held.
- Approved for financial processing.
- Rejected/under dispute.
- Superseded by a corrected source document, while retaining history.

The candidate payable boundary converts an approved supplier invoice (or another legally/accountingly valid obligation source) into one or more supplier open items. Purchasing should not directly create journal lines. Accounting Core posts financial events according to approved posting rules. Whether liability is recognized at invoice approval, receipt/accrual, or another point depends on accounting policy and applicable Iranian requirements.

A supplier invoice may be recorded before payment, partially paid, fully paid, disputed, or credited. Payment execution remains in Treasury; allocation to the payable remains in the payable/settlement context.

### 14.7 Advances, deposits, and prepayments

Supplier advances must be distinguishable from expenses, inventory receipt, and final invoice settlement.

Candidate flow:
1. A purchase advance request is approved under policy.
2. Treasury executes and confirms the payment.
3. Payables records an advance/open debit balance linked to supplier and (where known) purchase order.
4. Later supplier invoice and/or receipt is matched.
5. An explicit advance application allocates some or all of the advance to payable open items.
6. Unused, refunded, disputed, or forfeited advances remain separately traceable.

The same payment must not be posted again when it is allocated to an invoice. Advance accounting, tax treatment, and required evidence need policy/legal validation.

### 14.8 Returns, rejected goods, and supplier credits

A return has at least three separate effects:
- Commercial authorization/return request owned by Purchasing.
- Physical inspection, quarantine, dispatch, and stock movement owned by Inventory.
- Supplier balance adjustment/refund/credit owned by Payables/Treasury and posted by Accounting Core through contracts.

Support partial returns, returns before invoice, returns after invoice, replacement goods, supplier credit notes, cash refunds, and offsets against future invoices. A return must reference the original receipt/invoice/order when known; exceptions must explain missing references.

Rejected-at-receipt quantities must not become accepted available stock. If the supplier invoice includes rejected quantities, matching creates an exception or hold rather than silently reducing the invoice. Replacement shipments must be linked to the original issue without duplicating accepted quantities.

### 14.9 Landed costs and additional charges

Acquisition-related costs may include freight, insurance, customs, handling, and other directly attributable charges. The design should distinguish:
- Costs directly attributable to specific goods/lines.
- Shared costs allocated across multiple lines/items.
- Period expenses not eligible for capitalization.
- Costs known at receipt versus costs received later.

Candidate allocation bases include quantity, weight, volume, value, or a manually evidenced allocation. The selected basis, source document, rounding residual, and any later adjustment must be retained. Capitalization eligibility and allocation method depend on the inventory valuation/accounting policy and applicable standards; no method is approved here.

### 14.10 Services, expenses, and non-stock procurement

Purchases of services and operating expenses should use the procurement controls where useful but must not fabricate inventory receipts. A service acceptance record may evidence delivery. Expense classification and cost-center/project attribution are separate from stock valuation. The Accounting Core applies approved account mapping and recognition rules; Purchasing does not select or write journal lines ad hoc.

### 14.11 Offline-first and synchronization implications

- Local purchase requests and draft orders may be created offline with stable client-generated IDs and device identity.
- Approved/issued purchase orders must retain immutable revision history; concurrent edits create explicit revision conflicts rather than last-write-wins.
- Supplier invoice duplicates must be detected using organization, supplier identity, supplier document number/date, currency/amount, and other evidence; no single weak field should be assumed globally unique.
- Offline goods receipt commands are submitted to Inventory with device/event identity; central acceptance and stock conflict handling remain Inventory responsibilities.
- Matching decisions must reference the exact versions of order, receipt, invoice, tax snapshot, and policy used.
- Retries must be idempotent; acknowledgement must identify accepted, rejected, duplicate, or conflict outcomes.
- A sync conflict must never silently change a posted financial record or accepted stock movement.
- Offline permissions and approval authority must be evaluated under the cross-cutting offline authorization policy.

### 14.12 Candidate domain events and contracts

Candidate events include PurchaseRequestSubmitted/Approved, PurchaseOrderIssued/Amended/Cancelled, GoodsReceiptRecorded/Accepted/Rejected (published by Inventory), ServiceAccepted, SupplierInvoiceRecorded/Validated/Approved/Disputed, MatchingExceptionRaised/Resolved, PurchaseReturnAuthorized, SupplierCreditNoteRecorded, LandedCostAllocated, SupplierAdvancePaid, PayableOpenItemCreated, and PurchaseDocumentClosed.

Events should carry stable event ID, organization ID, source context and record ID, schema version, occurred/recorded timestamps, actor/device identity where applicable, correlation/causation IDs, and references to immutable source snapshots. Sensitive financial payloads should be minimized; consumers retrieve authorized details through contracts. Event names and payload schemas are not finalized.

### 14.13 Core invariants

1. Purchase order, receipt, supplier invoice, payable, payment, and bank settlement are distinct facts.
2. Purchasing never writes Inventory or Treasury private records.
3. Inventory owns accepted/rejected quantities and physical stock movements.
4. Treasury owns payment execution and cash/bank movements.
5. Payable allocation does not re-execute or repost the original payment.
6. A supplier invoice or purchase order cannot silently overwrite a posted journal entry.
7. Matching preserves line-level evidence and source-document versions.
8. Returns separate commercial, physical, and financial effects.
9. Historical supplier invoice snapshots remain stable when supplier/product/tax master data changes.
10. Offline retries and event replay cannot create duplicate receipts, invoices, payable items, or postings.
11. GRNI/accrual and inventory-cost recognition remain policy-driven until explicitly decided.
12. Every exception, override, approval, and correction is attributable and auditable.

### 14.14 Remaining purchase decisions

The following remain open: mandatory versus optional purchase request/order workflows by edition/business type; ownership and exact model of supplier open items; three-way-match tolerances and approval matrix; invoice recognition and GRNI policy; periodic versus perpetual inventory accounting; landed-cost capitalization and allocation; supplier advance accounting/tax treatment; supplier identity and duplicate-document rules; service acceptance controls; return and replacement rules; offline approval limits; and applicable Iranian legal requirements.


## 15. Purchase Architecture Corrections and Inventory Design Scope (2026-11-25)

The following clarifications supersede any earlier wording in the purchase-design proposal that could imply otherwise. They are architecture proposals and unresolved design topics, not approved product decisions.

1. **Purchase Request and Supplier Quotation are optional workflow capabilities.** They must not be mandatory stages for every purchase. Their activation and enforcement should be configurable by organizational policy, purchasing category, risk, approval level, or product edition. Direct purchasing without a request or quotation must remain supported.
2. **Payables ownership is unresolved.** Do not treat Payables as an independently owned domain by default. First evaluate whether party subledger, receivables, payables, open items, and their allocation mechanisms belong inside Accounting Core or in a separately bounded module with explicit contracts. This boundary affects the architecture materially.
3. **Goods receipt and liability recognition must be designed together.** A receipt may occur before the supplier invoice. The accounting treatment of received-not-invoiced goods (including GRNI or estimated accruals), inventory valuation, recognition timing, reversals, and subsequent invoice variance must be designed as one coherent policy. No recognition rule is selected yet.
4. **Inventory is a general operational domain, not a Purchasing subdomain.** Its scope must cover stock effects originating from purchasing, sales, returns, transfers, adjustments, independent operations, and possible future production.

The Inventory design sequence is: ownership and responsibilities; warehouse/branch/location model; product and unit model; inventory movement ledger; physical/reserved/available/in-transit quantities; receipts/issues/transfers/adjustments; quarantine, damage, waste, lots, expiry and serials; PinMarket reservation and commitment; concurrency and offline operation; accounting integration and costing.

All items in this sequence remain design topics. No new product decision is approved by this section.


## 16. Inventory Warehouse, Branch, and Location Model (Proposal; 2026-11-25)

All items in this section are design proposals, not approved product decisions.

### Proposed conceptual separation
- Organization is the tenant/business boundary and owns its operational records and policies.
- Branch is an organizational operating/geographic unit; it is not synonymous with a warehouse.
- Warehouse is an inventory-control unit. It may be associated with a branch or operate centrally without a branch association.
- Storage Location is a hierarchical position within a warehouse, optionally detailed down to zone, aisle, rack, shelf, or bin.

A small business must be able to operate with a single warehouse and minimal or no internal location hierarchy. More detailed location tracking should be optional/configurable.

### Proposed relationships
- One organization has many branches and many warehouses.
- A branch may have multiple warehouses; a warehouse may be branch-associated or central/unassigned.
- A warehouse has a hierarchy of storage locations.
- A storage location may have child locations; only designated stockable locations may hold directly addressable stock.
- Each inventory-owning organization has its own warehouse/location records even when a third party physically operates the facility.

### Third-party custody and ownership
Physical location, stock ownership, warehouse operator, and operational authority are separate dimensions. The model should support organization-owned stock held at a third-party facility and, subject to later design, third-party-owned stock held at an organization's facility. A third-party operator must not gain ownership or unrestricted access merely by operating the warehouse.

### Warehouse and location types
Warehouse types may include retail, central, distribution, returns, quarantine, damaged, or other policy-defined purposes. These should initially be modeled as configurable classifications/capabilities rather than requiring a separate table/model for every type.

Storage locations should support physical and virtual/operational locations. Candidate operational locations include receiving, inspection, quarantine, damaged, waste, picking, dispatch, and in-transit. Whether each is a location, a stock status, or a movement state remains open for the movement-ledger design.

### Proposed invariants
- Organization-scoped codes for branches and warehouses; warehouse-scoped codes for locations.
- Organization ownership consistency across all related records.
- No cyclic parent-child location hierarchy.
- Historical documents and movements retain stable references and snapshots when names or organizational associations change.
- Warehouses/locations with history are deactivated/closed rather than physically deleted.
- Inactive warehouses cannot accept ordinary new operations, subject to explicit close-out/correction workflows.
- Location hierarchy depth and stockable-node rules must be validated.
- Branch association is not mandatory for every warehouse.

### Open design questions
- Whether branch is strictly organizational or may be nested/region-based.
- Whether warehouses can be shared operationally by multiple organizations and how access/cost allocation works.
- Whether third-party custody needs a dedicated contract/custody domain or is represented through warehouse/operator relationships.
- Whether virtual locations are modeled as StorageLocation records, ledger endpoints, or a separate location class.
- Whether quarantine/damaged/returns are warehouses, locations, stock statuses, or a combination.
- Whether stock is tracked at warehouse level by default and at bin/location level only when enabled.
- Whether a warehouse may contain multiple physical addresses/sites.
- Whether branch and warehouse changes require effective-dated history.
- Required permissions for receiving, picking, transfers, counts, and location maintenance.


## 17. Product, Unit of Measure, and Conversion Model (Proposal; 2026-11-25)

All items below are design proposals, not approved product decisions.

### Proposed conceptual separation
- Product/Catalog owns product identity and descriptive/master attributes.
- A shared Unit of Measure vocabulary should prevent domains from defining incompatible meanings for the same unit.
- Each inventory-tracked product has one canonical base inventory unit in the initial model.
- Purchasing and Sales may use commercial units different from the inventory base unit.
- Inventory records quantities in a consistent base unit while preserving source-document quantities and conversion snapshots.

### Unit and conversion categories
- Standard deterministic conversions apply within a measurement dimension (e.g. kg/g, m/cm, L/ml).
- Product-specific packaging conversions describe item-specific relationships (e.g. one case contains 12 bottles).
- Measurement-dependent conversions (e.g. mass-to-volume or count-to-mass) require actual measurement or a validated product-specific factor; they must not be assumed from unit names alone.
- Packaging definitions may be versioned; a later package size must not reinterpret historical documents or stock movements.

### Proposed conceptual entities
MeasurementDimension; UnitOfMeasure; ProductBaseUnit; ProductUnitConversion; PackagingDefinition; PackagingComponent; and per-document conversion snapshots. Exact ownership and persistence boundaries remain open.

### Measurement and precision
Quantities may be fractional where the unit/product policy allows. Decimal arithmetic is preferred over binary floating point. Storage precision, permitted scale, display precision, and rounding policy are separate concerns. Original transaction quantity, unit, conversion factor/version, and normalized base quantity should be retained so calculations can be audited and reproduced.

### Multiple quantity attributes
The design distinguishes alternative representations of the same quantity (e.g. cases and individual bottles) from independent measured attributes (e.g. count of metal sheets and their actual aggregate weight). A single base quantity plus optional secondary measurements may cover many cases; variable-weight and catch-weight products may require a specialized extension.

### Product tracking characteristics
Count, mass, length, volume, and packaging are measurement concepts. Lot/batch, expiry, and serial tracking are separate traceability characteristics and must not be confused with units of measure. Non-stock services/items must be distinguishable from inventory-tracked products.

### Proposed invariants
- Each stock-tracked product has a defined base inventory unit.
- Conversions must be dimensionally valid or explicitly product-specific and evidenced.
- Conversion changes are effective-dated/versioned and do not rewrite prior documents or movements.
- A transaction preserves its entered quantity/unit and the exact conversion used to derive base quantity.
- Decimal precision and rounding are explicit and reproducible.
- A service/non-stock item cannot silently create physical stock movements.
- Serial/lot quantities must reconcile with the corresponding stock quantity under the selected tracking policy.

### Open questions
Whether base units can ever change after stock activity; whether any products need multiple independent stock units; ownership of packaging definitions; organization-defined custom units; vendor/customer-specific packaging conversions; catch-weight modeling; permitted precision and rounding by unit/product; and whether variable-measure products need a specialized quantity model.


## 18. Inventory Movement Ledger and Balance Model (Proposal; 2026-11-25)

All items in this section are design proposals, not approved product decisions.

### Proposed source of truth
The immutable, auditable stock movement ledger is the historical authority for posted inventory quantity changes. Current balances and time-based snapshots are operational projections/aggregates and must be reconcilable to the ledger; they are not independent authorities that may silently diverge.

### Conceptual separation
- StockMovement: business/operational movement document or command.
- StockMovementLine: product, quantity, unit, and tracking details.
- StockLedgerEntry: signed effect on a defined stock dimension.
- StockBalance: current aggregate for fast operational reads and concurrency checks.
- StockSnapshot: historical aggregate at a defined cutoff.
- Reversal/correction reference: traceable correction without rewriting posted history.
These are conceptual boundaries; exact table/entity count is not fixed.

### Ledger dimensions
Candidate dimensions include organization, product, warehouse, optional storage location, stock owner/custodian where relevant, stock status, base unit, lot/batch, and serial identity. Optional dimensions should only be populated where product/organization policy requires them.

### Quantity and status semantics
A ledger entry should carry a signed quantity delta in the product's canonical base unit. The operation type and source reference explain why it changed. Physical quantity changes must be distinguished from changes of status or location. Moving goods from available to quarantine changes availability/status but does not automatically reduce total physical quantity owned by the organization.

### Transfers
Transfers must support dispatch, in-transit custody, partial receipt, shortage/damage discrepancy, and closure. Dispatch reduces the source location and creates an in-transit position/balance; destination receipt increases the destination position. A transfer does not by itself change total organizational stock ownership. Whether in-transit is represented as a virtual warehouse/location or another ledger dimension remains open.

### Balance and snapshot projections
Balances should be maintained transactionally or through a rigorously controlled projection so that posted ledger effects and operational balances cannot diverge silently. Snapshots may support historical reporting and recovery. Reconciliation must identify discrepancies rather than silently overwrite ledger history.

### Atomicity and concurrency
Posting movement effects and updating the corresponding balance projection must be atomic within the chosen consistency boundary. Concurrent issues must serialize or use equivalent concurrency control so that stock availability policy is enforced. Lock acquisition order should be deterministic to reduce deadlocks. Negative stock behavior is a separate explicit policy, not an accidental race outcome.

### Idempotency and offline
Every submitted movement command needs a stable operation/idempotency identifier scoped to the organization (and appropriate source/device context). Replays of the same command and same payload return the prior result; reuse of the same key with different content is rejected as a conflict. Device occurrence time and server recording time are distinct. Device clocks must not alone determine authoritative ledger ordering.

### Corrections and audit
Drafts may be edited under workflow policy. Posted ledger effects are not directly edited or deleted. Errors are corrected by linked reversal and replacement/adjustment entries with reason, actor, approval evidence, and source references. Period-close and backdated-correction policy remains open.

### Accounting boundary
Inventory owns physical/operational quantity facts and movement history. Accounting Core owns financial valuation, liability/asset recognition policy, and general-ledger posting. Inventory events must be durable and idempotently consumable by accounting integration; an accounting outage must not erase a committed physical movement.

### Open questions
Ledger granularity and partitioning; whether Movement and Ledger Entry are separate persisted records; exact stock dimensions; status/location modeling; in-transit representation; balance projection implementation and reconciliation cadence; snapshot strategy; negative stock policy; ordering and backdating; correction approvals and closed periods; serial/lot constraints; cross-warehouse atomicity; event delivery/outbox contract; and historical replay/rebuild procedures.

## 19. Inventory Availability, Reservation, and Channel Allocation (Proposal; 2026-11-25)

All items below are proposals, not approved product decisions.

### Quantity concepts
- On-hand: physical quantity within the organization's operational control.
- Eligible on-hand: on-hand quantity eligible for allocation under status, ownership/custody, quality, expiry, location, and policy constraints.
- Reserved: eligible quantity allocated to a specific demand; a commitment, not a physical issue.
- Available: eligible on-hand less active confirmed allocations, subject to the applicable stock dimension and policy.
- In-transit: quantity dispatched from a source but not yet received/accepted at destination.
- Channel quota/allocation: policy-defined capacity assigned to a sales channel; not a customer reservation.
- Sellable availability: quantity a channel may offer, constrained by eligible availability and channel quota/policy.

Baseline formula: Available = EligibleOnHand - ActiveReservations. Treatment of holds, safety stock, backorders, and channel quotas remains open.

### Reservations
A reservation is tied to a source demand (such as a sales order line or internal operation) and one or more actual stock allocations. Distinguish reservation intent/request from confirmed allocation. A request does not reduce available stock until confirmed. Support partial reservation, multiple warehouse allocations, partial consumption, release, cancellation, and expiry.

Candidate conceptual entities: StockReservation, StockReservationLine, ReservationAllocation, and ReservationEvent. Persisted entity boundaries are not fixed.

### Lifecycle
Candidate states include requested/pending confirmation, confirmed, partially reserved, released, consumed, expired, and cancelled. State transitions must be auditable and idempotent. Converting a reservation into physical picking/dispatch must coordinate reservation consumption and physical movement atomically or through an explicitly recoverable state machine; no gap may make the same quantity available to a competing reservation.

### Eligibility and multi-warehouse allocation
Quarantined, damaged, expired, inspection-pending, or otherwise blocked stock is excluded from eligible on-hand by default. Eligibility is policy-driven and must not be inferred solely from physical presence. Reservation intent may be fulfilled by multiple warehouse/location allocations. A product-level aggregate read alone is insufficient to guarantee a reservation; the actual allocated stock dimensions must be recorded.

### In-transit
Dispatched but unreceived stock remains explicitly in transit and is not assumed available for sale at the destination. Partial receipt and discrepancy resolution preserve the unreceived balance until resolved. In-transit inclusion in organizational stock reports and valuation is separate from sellable availability.

### Channel allocation
Sales channels (physical POS, PinMarket, independent web, etc.) use a shared Inventory contract rather than maintaining independently authoritative stock balances. Channel quotas/capacity allocations are distinct from customer/order reservations. Channel sellable availability is constrained by channel eligibility, quota, and active commitments. Quota reallocation must not invalidate already confirmed customer reservations.

### Cancellation, expiry, and consumption
Order cancellation before physical issue releases the relevant reservation without changing on-hand. Expiry follows explicit policy and is processed idempotently. Dispatch/issue consumes the reservation and posts the physical movement in a coordinated operation. Partial dispatch consumes only the dispatched quantity; the remainder stays reserved or is released according to policy.

### Concurrency and offline
Reservation confirmation must be atomic with availability validation and serialization of competing allocations. A read-then-write sequence across separate transactions is unsafe. Offline devices may create pending reservation requests, but cannot guarantee shared global stock without central confirmation. For approved offline selling, preallocated device/branch quotas or another bounded offline capacity mechanism is required and must be reconciled on synchronization.

### Negative stock
Default proposal: strict prevention of negative allocatable stock. Controlled exceptions may be allowed by organization/product/channel policy with authorization, reason, and audit trail. Unrestricted negative stock is not recommended for the initial release. Negative physical balances and over-reservation are separate conditions.

### Open questions
Reservation ownership and module boundary; exact lifecycle/state machine; expiry and timeout rules; safety stock and buffer semantics; reservation priority/fairness; allocation strategy across warehouses; channel quota governance and reallocation; offline quota design; negative-stock exception permissions; stock eligibility policy; backorder/preorder semantics; treatment of consignment/third-party stock; and reservation rebuild/reconciliation are unresolved.

## 20. Inventory Operational Documents (Proposal; 2026-11-25)

All content below is proposed architecture, not approved product decisions.

### Document families
Inventory operational documents cover receipts, issues, transfers, returns, adjustments, opening stock, and stock counts. A shared document foundation is preferred, with type-specific validation and lifecycle behavior. This is a conceptual model; physical table boundaries are open.

### Shared document model
A document header should identify organization, document type/number, status, warehouse or operational scope, source references, document/occurrence/recording times, creator, approver, posting actor/time, and idempotency identity. Lines should retain product, entered quantity and unit, conversion snapshot/version, normalized base quantity, source-line reference, location, and applicable lot/serial data. Transfer documents additionally identify source and destination.

### Lifecycle and posting
Candidate lifecycle: Draft, Submitted, Approved, Posted, Closed, with Rejected/Cancelled before posting and Reversed after corrective posting. Some small-business policies may permit direct posting without separate approval. Approval does not itself change stock; posting creates immutable ledger effects. Partial posting must identify exact posted quantities/lines and remaining quantities; it must not be ambiguous.

### Receipts
Receipt types include supplier receipt, customer return receipt, transfer receipt, production receipt, consignment/third-party receipt, opening receipt, and positive adjustment. Record delivered, accepted, quarantined, rejected, and pending-inspection quantities separately. Only quantities accepted into eligible statuses contribute to eligible on-hand; quarantined quantities remain physical but blocked. Rejected goods still physically held at the receiving site need explicit custody/location tracking without being treated as accepted owned stock by default. Support multiple partial receipts against one source order/line.

### Issues
Issue types include sales dispatch, supplier return, internal consumption, production issue, scrap/disposal, transfer dispatch, and negative adjustment. Validate permissions, stock eligibility, warehouse/location, reservations, lot/serial constraints, and negative-stock policy. Sales order quantity is not proof of physical issue. Support partial and multiple issues against a source order/line.

### Transfers
A transfer is an independent operational document with source, destination, requested/approved/prepared/dispatched/received quantities, dispatch and receipt events, and discrepancy resolution. Approval/preparation does not automatically post physical issue. Dispatch moves stock from source into an explicit in-transit position; destination receipt moves accepted quantity into destination stock. Partial receipt, shortage, damage, and unresolved remainder remain traceable until disposition. Exact in-transit representation remains open.

### Returns
Customer returns: Sales/Returns owns commercial entitlement/refund context; Inventory owns physical receipt, inspection, status, and location. Supplier returns: Purchasing owns commercial return/credit context; Inventory owns physical issue. Return receipt/issue must reference original sale/purchase/receipt and traceability data where available. Refund, credit note, and payable/receivable adjustments remain outside Inventory.

### Adjustments
Adjustments require reason, actor, source/evidence, and approval according to policy. Distinguish quantity adjustment from location/status reclassification. Corrections to an identifiable erroneous posted document should link to the original and use reversal/replacement rather than silently overwriting history. Adjustment documents are not a substitute for correcting source-document errors.

### Opening stock
Opening stock is a dedicated onboarding/balance-import operation, not fabricated purchase receipts. Inventory records operational quantities and traceability; Accounting Core separately determines opening financial valuation and journal entries.

### Stock counts
Stock Count is a control workflow distinct from Adjustment. It records scope, count cut-off, counter, blind/non-blind mode, counted quantities, recounts, variance review, approval, and resulting adjustment posting. Concurrent movements must be handled through a defined cut-off/freeze or movement-aware reconciliation method so count variance is calculated against the correct stock state.

### Partial operations and source matching
Documents must support requested, approved, prepared, posted, and remaining quantities as distinct concepts. Remaining quantities derive from valid posted operations, not manually editable counters. Multiple receipts/issues may reference a source line. Over-receipt/over-issue, duplicate source fulfillment, and unmatched operations require explicit policy and audit.

### Numbering and offline identity
Use a stable immutable internal document ID independent of a human-readable number. Display numbering may be configurable by organization, document type, branch/warehouse, and period, with no reuse of finalized numbers. Offline drafts need stable client operation IDs; display document numbers must not serve as idempotency keys.

### Organization policy
Approval depth, direct posting, segregation of duties, count controls, negative stock exceptions, required tracking, and numbering may vary by organization policy. A small-business path should avoid unnecessary approvals while preserving the same underlying domain model.

### Open questions
Exact document-type taxonomy; shared versus specialized persistence; posting boundaries and partial posting rules; custody of rejected supplier goods; transfer responsibility handoff and in-transit representation; source matching tolerances; count freeze/cut-off strategy; opening stock valuation handoff; numbering allocation under offline operation; document cancellation/reversal workflow; and organization policy inheritance remain unresolved.

## 21. Inventory Quality, Quarantine, Lot, Serial, Expiry, and Ownership (Proposal; 2026-11-25)

All items below are proposals, not approved product decisions.

### Independent inventory dimensions
Physical quantity, storage location, operational inventory status, legal/economic ownership, and physical custody must remain distinct dimensions. Changing status or location does not by itself change total physical quantity or ownership.

### Candidate inventory statuses
Available, Inspection Pending, Quarantined, Damaged, Expired, Recalled, Restricted, Scrap Pending, and Scrapped are candidate statuses. The final status taxonomy, allowed transitions, and whether some values are modeled as holds/dispositions rather than statuses remain open. Blocked statuses are excluded from ordinary allocation by default.

### Quarantine and inspection
Quarantine represents stock physically held or controlled but unavailable for ordinary allocation pending investigation or disposition. Reasons may include damage suspicion, supplier discrepancy, customer complaint, authenticity, lot/serial mismatch, recall, storage-condition issue, or missing compliance evidence. The workflow should preserve evidence, actor, timestamps, decision, and release/disposition authorization. Small organizations may combine roles; larger organizations may enforce segregation of duties.

### Damage, repair, and scrap
Damaged stock is not automatically scrapped. Possible dispositions include repair, rework, supplier return, restricted/discounted sale where lawful and authorized, continued quarantine, or scrap. Scrap requires reason, quantity, stock dimensions, evidence, actor, and policy-based approval. Inventory records physical/operational disposition; Accounting Core owns valuation write-down and financial posting.

### Lot/batch tracking
Lot identifies a group of units sharing a production/supply traceability identity. Lot data may include product, manufacturer, external lot number, manufacture/best-before/expiry dates, supplier/source references, receipt references, and quality attributes. Internal lot identity must not rely on an external lot number alone because external identifiers may collide. Lot-tracked quantities must remain traceable across receipts, transfers, issues, returns, status changes, and locations.

### Serial tracking
Serial identifies an individual unit, unlike Lot which identifies a group. Candidate product tracking modes: none, lot, serial, and potentially lot-plus-serial. Serial uniqueness scope, reuse policy, serialization at receipt, and warranty/service history ownership remain open. Movement and return must preserve the serial identity and history.

### Expiry and date semantics
Expiry and manufacture dates belong to the relevant traceability unit (normally Lot, or Serial where individually applicable), not solely to the Product master. Distinguish Expiry Date, Best Before, Sell By, Manufacture Date, and Received Date. They are not interchangeable. Required dates depend on product type, jurisdiction, and organization policy. Changing a recorded date requires permission, reason, evidence, and audit history.

### FIFO/FEFO and allocation
FIFO and FEFO are allocation strategies, not substitutes for eligibility checks. Candidate policy: FEFO for date-sensitive stock, FIFO for suitable non-expiry stock, and explicit serial selection for serialized goods. Expired, recalled, quarantined, damaged, or otherwise blocked stock must not be selected by rotation rules. The system should support configurable warning horizons and separate warning from hard block.

### Recall
A recall case should identify affected product/lot/serial scope, block or quarantine remaining stock, find all locations and reservations, and provide traceability to prior issues/dispatches. Inventory reports operational quantities and movement references; Sales resolves customer/order identities and outreach, without Inventory becoming owner of customer records. Recall resolution and evidence must be auditable.

### Ownership and custody
Physical location, custody/possession, and ownership are separate. Support organization-owned stock, supplier consignment, customer-owned goods held for service, and third-party custody. Consigned or customer-owned stock is not organization-owned sellable stock by default. Sale authority, risk transfer, and valuation treatment require explicit contractual/accounting policy.

### Open questions
Final status taxonomy and state machine; location-versus-status representation for quarantine/scrap; quality inspection ownership; lot identity and uniqueness scope; serial uniqueness/reuse; product tracking-mode changes after transactions; expiry date semantics and jurisdiction rules; FEFO/FIFO overrides; recall case ownership and customer notification contract; ownership/custody model; consignment sale authority; and accounting treatment of damage/scrap remain unresolved.


## 22. Treasury Money Accounts, Receipts, Payments, Transfers, and Reconciliation (Proposal; 2026-11-25)

All items in this section are architecture proposals, not approved product decisions. The accounting product remains the primary scope; Treasury is an accounting-product domain, while Inventory remains a separate product/system.

### Treasury boundary and ownership
Treasury is the candidate owner of the organization's operational money accounts and money movements: cashboxes, petty cash, bank accounts, receipts, payments, payment instruments, internal transfers, bank reconciliation, payment-terminal transactions, and provider/marketplace settlements. Sales owns sales orders/invoices; Purchasing owns purchase documents; the receivables/payables open-item context owns party balances and settlement allocation subject to its unresolved boundary; Accounting Core owns posting rules, journal entries, and GL. Treasury must not directly modify another domain's tables.

### Money accounts and balances
Candidate account kinds include physical cashbox, petty-cash fund, bank account, payment-provider clearing/settlement account, and funds-in-transit account. Each account needs immutable identity, organization ownership, currency, lifecycle status, effective dates, permitted operations, and access scope. Physical cash, bank deposits, PSP receivables, and funds in transit are not interchangeable. Account balances are derived from authoritative posted Treasury movements; any cached projection must be rebuildable and reconcilable. Whether a unified account abstraction or specialized account records are preferable remains open.

### Receipt and payment lifecycle
Keep draft, submission, authorization, execution/initiation, confirmation, allocation, and accounting posting as distinct stages. A receipt/payment can be validly recorded in Treasury without being fully allocated to an invoice. Partial and unallocated receipts/payments must be supported. Unknown external outcomes must remain explicitly unknown until queried/reconciled; they must not be blindly retried. A confirmed cash/bank movement is not the same event as an AR/AP allocation or a GL posting.

### Internal transfers
Transfers between organization-owned money accounts are balance movements, not income or expense. Model source and destination legs under one transfer identity, with requested, authorized, initiated, in-transit, received/confirmed, failed, and reversed states as applicable. Asynchronous transfers must not show destination funds as available before confirmation. Fees are separate financial events. Atomicity across local ledger records and recovery from external-bank uncertainty require detailed design.

### Payment terminals and provider settlement
Keep customer payment transactions, provider settlement batches, provider fees/deductions, and actual bank deposits as distinct records. A successful POS/online transaction does not prove bank settlement. A settlement can aggregate many transactions; a bank deposit may aggregate or split settlement amounts. Preserve provider identifiers, merchant/terminal identity, timestamps, gross/net amounts, fee and deduction details, source transaction links, and evidence. Direct integration is conditional on official provider support; manual entry and statement import remain necessary fallbacks.

### Bank reconciliation
Imported bank statements are external evidence and must be immutable once accepted, with duplicate-file/line detection and source provenance. Reconciliation should support exact and assisted matching, one-to-many and many-to-one matching, date/value tolerances, fees, unmatched bank lines, unmatched internal movements, reversals, and explicit user resolution. Matching must not silently alter the original bank line or Treasury movement. Preserve match history and reasons for unmatching/reconciliation corrections.

### Cheques and other payment instruments
Received and issued cheques require distinct lifecycles and custody histories. Candidate states include received/issued, held, endorsed/transferred, deposited, presented, collected/paid, returned, cancelled/voided, and disputed, subject to instrument and jurisdiction rules. A cheque record is not itself proof of cash collection or bank payment. Instrument identity, issuer/drawer, payee, dates, amount, bank/branch details where lawful, custody, endorsements, source document, and state transitions require audit. Exact Iranian cheque-system integrations and legal rules require authoritative research.

### Offline, security, and invariants
Offline capture may create local drafts and locally confirmed physical-cash events under policy, but it must not fabricate confirmation of external bank/PSP execution. Every operation needs stable idempotency identity, source references, actor/device/time provenance, and retry-safe processing. High-risk payment execution, cancellation, cheque endorsement, and reconciliation overrides may require authorization and segregation of duties. Posted history is corrected by reversal/adjustment, not destructive edits. Currency and foreign-exchange handling, cash-count variances, and multi-currency account policy remain open.

### Open questions
Unified versus specialized money-account model; Treasury movement ledger versus GL control-account projection; receipt/payment document taxonomy and exact state machines; who owns settlement allocation and open-item balances; cash count and shift-close controls; petty-cash replenishment and expense substantiation; bank statement formats and import/API support; one-to-many reconciliation rules and tolerances; POS provider coverage and certification; unknown-result inquiry/retry protocol; cheque custody, endorsement, return, and statutory integrations in Iran; marketplace settlement ownership and fee attribution; multi-currency/FX treatment; approval thresholds and offline authorization limits; and applicable legal/accounting requirements remain unresolved.


### Cashbox, petty cash, and bank-account model — detailed design questions

The following are proposals for detailed design, not approved decisions.

- **Cashbox:** a controlled physical-cash holding point owned by the organization. Candidate attributes: organization, optional branch, code/name, currency, lifecycle state, effective dates, custodian assignments, access scope, optional holding limit, and linked accounting mapping. Custodian is responsible for custody, not owner of the funds. Support multiple cashboxes per organization/branch and handover between custodians without losing history.
- **Cash counts:** distinguish derived book balance from physically counted amount. Count sessions may be ad hoc or shift-based and preserve denomination/count details where useful, counter, witness/approver, timestamp, expected amount, actual amount, variance, reason, and evidence. A variance must not be resolved by editing the balance; it requires an authorized adjustment and Accounting Core treatment.
- **Petty cash:** model as a controlled fund with an assigned custodian, authorized ceiling/target, permitted expense categories, evidence requirements, replenishment, settlement, and return of unused funds. Support both fixed/imprest replenishment (replenish approved spend to a target) and variable replenishment under organization policy. A petty-cash advance is not automatically an expense; substantiated disbursements and their accounting classification are separate.
- **Bank account:** distinguish internal account identity from bank-side identifiers and credentials. Candidate attributes include organization, bank/provider, account title, currency, account/IBAN identifiers as applicable, lifecycle state, effective dates, authorized operators, and statement-import configuration. Credentials/secrets must be separately protected and must not be stored as ordinary account fields. Account number/IBAN is not the GL account; the accounting mapping is a separate relationship owned/validated by Accounting Core.
- **Shared abstraction:** consider a common Money Account identity/contract for organization, currency, code, lifecycle, permissions, and movement references, with type-specific details for cashbox, petty cash, and bank accounts. Do not force materially different custody/count, replenishment, bank-identifier, or reconciliation behavior into one generic record. Whether this is one base table with typed extensions or separate models behind a common interface remains open.
- **Branch and custody:** an account may be associated with a branch, but the branch association must not imply ownership by a person. Custodian/operator assignments need effective dates and audit history. Whether one cashbox may have multiple concurrent custodians or whether custody must be exclusive per shift remains open.
- **Currency and closure:** account currency should be explicit and immutable after first movement, or changed only through a controlled migration/closure-and-replacement process. Closing an account must preserve history and require zero/handled residual balance, outstanding instruments, and pending transfers. Reopening rules remain open.
- **Open questions:** exact Money Account abstraction; whether petty cash is a specialized cashbox or a distinct fund model; custody exclusivity and shift handover; denomination-level cash count; cash limits and approval thresholds; fixed versus variable replenishment configuration; expense evidence and settlement rules; bank identifier validation and supported account types; secret storage/integration design; GL mapping ownership and effective dating; multi-currency and FX; account closure with outstanding items; and organization-specific simplification policies.


### Receipt and payment lifecycle — detailed architecture questions

The following remain proposals and open design questions, not approved product decisions.

**Separate facts and ownership.** A receipt/payment document, each method-specific execution component, external execution result, allocation to an AR/AP open item, and GL posting are separate facts. Treasury owns receipt/payment operational records and confirmed money movements. Sales/Purchasing own commercial source documents. The AR/AP/open-item context owns balances and allocation, subject to its unresolved module boundary. Accounting Core owns journal posting. No cross-domain direct table writes.

**Receipt.** Support receipts from customers, debtors, other payers, owners, employees, and other legitimate sources. Distinguish payer from debtor/credited party. A receipt may be fully allocated, partially allocated, or unallocated; may settle one or many open items; and may include a prepayment/on-account amount. A receipt may combine multiple tender components (cash, bank transfer, cheque, card/PSP, etc.) with independent amounts, accounts, references, and statuses. A received cheque is not collected cash; card transaction success is not bank settlement. Support partial receipts and third-party payment without silently changing debtor identity.

**Payment.** Support payments to suppliers, customers (refunds), employees, owners, authorities, and other payees. Distinguish payee from the party whose payable/expense/advance is being settled. Payment authorization, execution initiation, confirmed debit, allocation to AP/open items, and GL posting are distinct. Support partial payments, split tender/source accounts, unallocated payments, advances, and payments without a pre-existing invoice when policy permits. A refund after a successful receipt is a new linked outbound movement, not deletion or reversal of the original receipt record.

**Candidate state model.** Common document states: Draft, Submitted, Rejected, Authorized, CancelledBeforeExecution, PartiallyCompleted, Completed, and Closed, with explicit transitions and policy guards. Each execution component may have its own state: Pending, Initiated, Confirmed, Failed, Unknown, Returned/Reversed, or CancelledBeforeExecution. Avoid one overloaded status field for the whole document and every method leg. Allocation status and accounting-posting status are separate derived/workflow dimensions, not replacements for execution state. Exact status vocabulary and transition rules remain open.

**Unknown outcomes and retries.** A timeout or lost response after an external request creates Unknown, not Failed. The same idempotency identity must be used for safe inquiry/retry according to provider protocol. No new payment attempt should be issued until the first attempt is resolved or an explicitly controlled duplicate-risk override is approved. Keep attempt IDs, provider references, request fingerprints, callback evidence, and resolution actor/time.

**Multi-component receipt/payment.** One receipt/payment document may contain several method-specific components, each with its own source/destination account, currency, amount, provider/cheque reference, execution status, and confirmation evidence. Completion of one component does not complete the others. Partial success must be represented explicitly. Currency conversion across components requires an explicit FX rate, source, timestamp, and rounding policy; never sum unlike currencies as if they were identical.

**Allocation contract.** Support many-to-many allocations: one receipt/payment may be allocated across multiple open items, and one open item may be settled by multiple receipts/payments. Allocation records need amount/currency, effective date, source and target references, actor, status, and audit history. Unallocated residuals remain visible. Allocation changes after posting must use controlled unallocation/reallocation with linked history and corresponding accounting treatment, never destructive overwrite. Whether allocation is owned by a dedicated Subledger/Party module or Accounting Core remains open.

**Offline.** Offline clients may create drafts and capture authorized physical cash receipts/payments subject to local policy. External bank, card, cheque collection, and PSP execution must not be marked confirmed without authoritative evidence. Synchronization must deduplicate documents, components, attempts, and allocation commands independently. Concurrent allocation of the same open balance requires server-side locking/validation and explicit conflict outcomes.

**Proposed invariants.** (1) Receipt/payment, execution component, allocation, and GL posting are distinct. (2) Payer/payee is not necessarily the debtor/creditor. (3) A receipt may be unallocated or partially allocated. (4) A payment approval/initiation is not proof of debit. (5) Unknown external outcomes are not blindly retried. (6) Each tender component has independent status and evidence. (7) A refund is a linked new outbound movement. (8) Allocations are traceable, bounded by eligible open amounts, and corrected through history-preserving operations. (9) Offline mode does not fabricate external confirmation. (10) Financial history is corrected by compensating operations, not deletion.

**Open questions.** Whether receipt/payment share a common document abstraction or remain separate aggregates; whether a single document may mix receipt and payment legs; exact state machines and approval policies; source document requirements and standalone receipts/payments; payer/payee versus debtor/creditor identity resolution; third-party payments; advances and on-account balances; multi-currency tender and FX; allocation ownership and reversal semantics; allocation locking and conflict handling; receipt/payment numbering; offline physical-cash policy; and jurisdiction-specific legal/fiscal receipt requirements.


### Cheques and payment instruments — detailed lifecycle questions

All items below are proposals and unresolved questions, not approved product decisions.

- **Nature of the instrument:** a cheque is not cash. Receipt or issuance does not by itself prove bank collection/debit. Separate instrument lifecycle from confirmed Treasury money movement, AR/AP allocation, and GL posting.
- **Received versus issued:** determine whether to use separate aggregates or a shared instrument identity with distinct received/issued lifecycle records. Preserve drawer, payee/beneficiary, holder, delivery party, amount/currency, issue/due dates, bank/branch details where lawful, serial and applicable Sayad identifiers, source document, and evidence.
- **Received lifecycle:** receive/accept, hold, custody handover, endorse/transfer, deposit/present, collect, return/dishonour, dispute, lost, void/cancel where legally valid, and close. Determine whether any provisional receivable allocation is allowed before collection and how it is reversed on return.
- **Issued lifecycle:** request, approve, reserve cheque leaf, issue/sign, deliver, present, clear/pay, return unpaid, stop/cancel where lawful, replace, and dispute. Decide when an AP item is considered settled and whether a cheque-payable/clearing balance is required.
- **Custody and endorsement:** define custody roles, handover evidence, physical location tracking, authorized endorsements, transferee identity, and dual-control thresholds. Prevent duplicate or conflicting custody/transfer events.
- **Return/dishonour:** define evidence, reason codes, legal follow-up, fees/penalties, reinstatement of open items, reversal of provisional allocation, and compensating GL treatment. Preserve all original events and postings.
- **Special cases:** guarantee/security/escrow cheques, post-dated cheques, replacement cheques, lost/stolen instruments, third-party cheques, cheque received as advance, and cheques issued without an invoice need explicit policy.
- **Identifiers and security:** decide uniqueness scope for serial/bank/issuer identifiers, handling of Sayad identifiers, restricted cheque images and identity data, evidence retention, and fraud/duplicate detection.
- **Offline and integration:** determine the minimum manual workflow for the first release. Bank/Sayad integration should be an optional adapter only after official API documentation, authorization, and operational availability are verified. Offline capture cannot claim verification, transfer, collection, or return.
- **Iranian legal research:** verify current authoritative rules for Sayad registration, confirmation, transfer, cheque categories and exceptions, presentation, returned-cheque consequences, stop-payment, record retention, and integration channels before encoding behavior.
- **Open architectural decisions:** common versus separate aggregates; provisional allocation policy; issued-cheque recognition timing; custody and approval controls; cheque-book management; returned-cheque reinstatement; legal and provider integration requirements; and supported special cheque types.


### POS, PSP, payment gateway, and settlement — detailed design questions

The following are proposals and unresolved questions, not approved product decisions.

**Distinct events and records.** Keep customer PaymentTransaction, provider authorization/confirmation/attempts, ProviderSettlement batch and lines, and actual BankDeposit/statement evidence separate. A successful POS/gateway transaction is not proof of settlement or bank credit.

**Provider/terminal configuration.** Decide organization/branch ownership and cardinality for merchants, terminals, gateways, currencies, destination accounts, provider credentials, and configuration versions. Credentials/signing secrets require separate secret management; prohibited card data (PAN/CVV2/PIN and sensitive authentication data) must not be stored in ordinary accounting records.

**Adapter contract.** Define a versioned provider interface for payment initiation, verification/query, callback validation, refund, settlement retrieval/import, and normalized errors. Provider capabilities vary and must be declared. Manual capture, report import, and bank statement import remain viable without live integration. Identify which Iranian PSP/acquirer integrations are technically and contractually available from authoritative documentation.

**Unknown result and idempotency.** Specify provider-specific idempotency guarantees, query/retry behavior, callback signature verification, replay protection, duplicate callback handling, timeout recovery, and operator override. A dispatched request with no definitive response remains Unknown; do not issue a second independent charge without resolving the first or recording an authorized duplicate-risk decision.

**Settlement structure.** Define batch/line identifiers, settlement cutoffs, settlement calendars, gross/net amount fields, fee/tax/withholding/chargeback/adjustment codes, multiple currencies, partial settlement, delayed settlement, and source report retention. One batch may include many transactions and one transaction may have multiple later adjustments/settlement lines.

**Bank reconciliation.** Support one-to-many and many-to-one settlement-to-bank-deposit matching, partial deposits, bank references, merchant/destination account, value dates, fees, reversals, unmatched items, and controlled manual matches. Decide matching tolerances and evidence thresholds; amount/date similarity alone must not finalize a match. Unexplained differences remain open exceptions.

**Refund, reversal, and dispute.** Distinguish pre-capture void/reversal from post-capture refund and chargeback. Define partial refund limits, provider acceptance versus actual customer credit, settlement deductions, chargeback evidence/deadlines, dispute status, and accounting reversal policy. Never delete the original transaction.

**Accounting and tax.** Determine clearing-account model and recognition timing for captured payments, provider settlement, fees, deductions, bank deposits, refunds, and chargebacks. Confirm current Iranian tax/fee/withholding treatment and provider statements from authoritative sources before implementation. Accounting Core owns journal entries; Treasury supplies operational facts.

**Offline and channels.** Set policy for offline sales/payment intent and manual evidence; no offline claim of PSP/bank confirmation. Distinguish physical POS, independent online gateway, and marketplace-mediated payment. Define multi-merchant and channel references. PinMarket integration remains optional and must use a versioned contract including commissions, delivery charges, reserves, refunds, and deductions where applicable.

**Open decisions.** Initial supported provider list; adapter capability model; terminal/merchant cardinality; secret-management solution; settlement file/API support; fee and tax normalization; settlement cutoff/calendar; reconciliation thresholds; partial deposits; refund/chargeback support; accounting recognition; offline rules; and marketplace settlement schema remain unresolved.


### Internal transfers and funds in transit — detailed design questions

These are proposals and unresolved questions, not approved product decisions.

- **Core distinction:** an internal transfer between accounts of the same legal entity is not income or expense by itself. Transfer instruction, authorization, source debit, destination credit, and reconciliation are separate facts.
- **Funds in transit:** define when source debit creates an in-transit position, how partial destination credits reduce it, how returns resolve/reopen it, who owns aged exceptions, expected settlement dates, and escalation/reporting thresholds.
- **Transfer types:** cashbox-to-bank, bank-to-cash, bank-to-bank, cashbox-to-cashbox, petty-cash funding/return, multi-hop transfers, and branch-to-branch movements. Clarify whether transfers across separate legal entities are excluded or require a separate intercompany workflow.
- **Model design:** decide whether InternalTransfer, TransferLeg, TransferExecution, TransferEvent, FundsInTransitPosition, TransferFee, and FX details are separate aggregates/records or projections over a smaller event model.
- **Partial/uncertain outcomes:** define partial source debit, partial destination credit, delayed credit, unknown external result, duplicate execution prevention, partial return, and residual balance handling. Specify evidence required for bank and physical-cash confirmation.
- **Fees and FX:** determine how bank fees, taxes/withholding, exchange rates, rate source/timestamp, rounding, and realized FX differences are represented and posted. Never bury these differences in a changed transfer amount.
- **Accounting:** determine same-entity clearing/in-transit account policy and posting timing; cross-entity transfers require intercompany receivable/payable treatment. Accounting Core owns journals; Treasury owns operational evidence.
- **Balances and controls:** define available-balance/overdraft checks including concurrent pending transfers, dual control/approval thresholds, custody acknowledgements, and rebuildable balance projections.
- **Offline:** determine which locally witnessed cash handovers can be recorded offline, evidence requirements, conflict handling, and which external bank confirmations must wait for authoritative sync.
- **Open decisions:** lifecycle vocabulary per method; in-transit aging; legal-entity boundary; petty cash linkage; cash custody proof; FX/fee policy; statement reconciliation; projection ownership; and first-release scope remain unresolved.


### Bank reconciliation — detailed design questions

These are unresolved design questions and proposals, not approved product decisions.

- **Ownership and boundary:** confirm Treasury owns statement imports, normalized bank lines, reconciliation sessions, matches, exceptions, and proposed operational adjustments. Source domains retain ownership of original receipts/payments/transfers/cheques/PSP events; Accounting Core alone owns journal posting. Bank-to-Treasury reconciliation must remain distinct from Treasury/subledger-to-GL reconciliation.
- **Aggregate/schema:** decide whether BankStatement, StatementImport, ReconciliationSession, and ReconciliationException are separate aggregates or records within a smaller reconciliation aggregate; determine whether matches are append-only allocations or mutable links with immutable history.
- **Bank inputs:** select first-release Iranian bank statement formats, manual entry requirements, CSV/XLSX support, provider/API integrations, import adapters, and corrected/overlapping statement behavior. Preserve raw source artifacts and parser/version provenance.
- **Duplicate detection:** define stable bank reference precedence, fingerprint inputs, overlap handling, and how to avoid falsely merging two legitimate same-date/same-amount transactions when no unique bank ID exists.
- **Matching policy:** decide deterministic exact-match keys, date/value-date tolerances, counterparty matching, confidence thresholds, when manual approval is mandatory, explainability requirements, and whether organizations can configure rules.
- **Cardinality and partials:** define one-to-one, one-to-many, many-to-one, many-to-many, partial matching, residuals, and hard allocation limits. Prevent over-allocation and concurrent double matching.
- **Exceptions and adjustments:** define workflow for unmatched bank movements (fees, interest, direct debits, deposits), unmatched internal movements, returns, chargebacks, timing differences, suspicious lines, and opening/closing balance discrepancies. New operational events require authorization; importing a bank line must not automatically post GL.
- **Period closure:** decide whether sessions may close with documented outstanding items, required approvals, aging/escalation, reopening authority, and whether correction uses a reopened session or a linked correction session.
- **Balance controls:** determine required statement opening/closing balance checks, calculation conventions, and how statement-to-Treasury reconciliation is reported separately from GL reconciliation.
- **Currency/time:** specify multi-currency statement representation, transaction date versus value date, timezone, date windows, and FX evidence where applicable.
- **Security/offline:** define file retention/encryption/access, permissions for import/match/approve/close/reopen, audit fields, concurrency controls, and which draft matching activities may be prepared offline versus requiring online validation.
- **First-release scope:** choose the initial bank formats, manual workflow, matching rules, exception categories, and reporting capabilities without making a live bank API integration a prerequisite for core accounting use.


### Treasury balance control — detailed design questions

These are proposals and unresolved questions, not approved product decisions. This control layer complements Bank Reconciliation (Section 32.19) and the transfer, cheque, and PSP operational lifecycles; it must not duplicate or take ownership of those workflows.

- **Cash counts:** choose daily/weekly/monthly or risk-based frequency; blind-count requirements; denomination-level capture; who counts/recounts/reviews; custody handover evidence; and whether thresholds vary by cashbox, branch, or organization size.
- **Cash variances:** define tolerances, mandatory second approval, escalation thresholds, reason codes, investigation deadlines, and how approved shortage/overage events are created without overwriting balances. Determine how petty-cash floats, receipts, unsupported expenditure, replenishment, and settlement appear in controls.
- **Bank control view:** determine how to present bank-reported, Treasury operational, and GL balances distinctly; freshness indicators; outstanding items; and which team owns Treasury-to-GL reconciliation. Do not duplicate statement import/matching rules already documented for Bank Reconciliation.
- **Funds in transit:** define ageing and escalation thresholds by transfer method/provider, expected-arrival calculation, ownership of overdue cases, and treatment of partial/returned amounts in management exposure reports.
- **Cheque exposure:** determine report categories for received/issued instruments, custody, due/overdue, uncollected/unpresented and returned cheques; clarify links to open items and which exceptions require a case.
- **PSP exposure:** define aggregation dimensions, ageing thresholds, residual settlement ownership, and how transaction, settlement batch, and bank deposit controls are consolidated without duplicating the PSP settlement domain.
- **Exception case model:** decide whether TreasuryControlCase is an independent aggregate, a lightweight case/work-queue reference, or a read model over cases owned by source domains; define lifecycle, severity, SLA/due dates, assignment, escalation, rejection, closure, and reopening/correction history.
- **Authorization and audit:** determine maker-checker requirements, roles, limits, branch/legal-entity access, adjustment approval, case closure authority, and audit/evidence retention.
- **Offline:** define which cash counts and custody handovers may be recorded offline, provisional status, evidence requirements, synchronization conflicts, and review/approval after sync. External bank/PSP/cheque facts must not be certified offline without authoritative evidence.
- **Reporting and release scope:** select initial dashboards, drill-down paths, recurring control schedules, currency presentation, aging reports, and exception categories. Keep the standalone accounting product useful without live bank or marketplace integrations.


---

## 23. Treasury end-to-end integration — open decisions

The integrated Treasury flow is documented as a proposal in SYSTEM_ARCHITECTURE.md Section 32.22. The following items must be resolved before implementation; this section does not promote any candidate design to an approved product decision.

1. **Ownership and module contracts:** finalize the boundary between Treasury, Party/AR-AP open items, Sales, Purchasing, and Accounting Core; define command/event contracts and ownership of allocation records.
2. **Recognition matrix:** define the accounting recognition point and required Accounting Event for cash receipt, bank receipt, cheque receipt/collection/return, card capture, PSP settlement, bank deposit, payment, refund, chargeback, transfer legs, fees, FX, and corrections.
3. **Clearing accounts:** determine which clearing/in-transit/control accounts are required for each payment method and how they are reconciled and closed.
4. **Receipt/payment state machines:** settle document-level versus component-level states, authorization/execution/confirmation semantics, partial completion, unknown outcomes, cancellation, return, and closure.
5. **Allocation contract:** decide whether allocation belongs to a dedicated Party/AR-AP module or another bounded context; define concurrency locking, partial allocation, unallocation/reallocation, on-account amounts, advances, and offline conflict handling.
6. **Idempotency and replay:** define identity/key format, retention, uniqueness scope, payload fingerprint rules, and replay behavior separately for commands, attempts, callbacks/imports, movements, allocations, Accounting Events, postings, and reconciliation matches.
7. **Layered reconciliation:** define the operational owner, completion criteria, close/reopen rules, and evidence requirements for (a) bank/provider-to-Treasury, (b) Treasury-to-AR/AP allocation, and (c) subledger-to-GL reconciliation.
8. **Offline policy:** specify which cash operations, drafts, approvals, and allocations can be recorded offline; which require fresh online authorization; and how stale permissions, closed periods, insufficient funds, and conflicting operations are resolved.
9. **Iran-specific compliance and providers:** verify current authoritative requirements for cheque/Sayad workflows, electronic payment providers, bank statement formats, fees, withholding, tax, and record retention before implementing provider/legal behavior.
10. **Exception work queue:** decide whether cross-domain exception tracking is a Treasury-owned case aggregate or a read model over source-owned cases; define severity, assignment, SLA, escalation, and closure.
11. **First-release scope:** select a genuinely useful manual-first baseline for cash, bank, receipts/payments, allocations, and reconciliation without making live bank/PSP APIs or PinMarket integration prerequisites.
12. **Marketplace contract:** define the minimum versioned marketplace event and settlement payloads, store/account linking, consent, revocation, replay, correction, and data minimization only when that integration workstream is prioritized.



---

## 24. Accounting recognition matrix — open decisions

SYSTEM_ARCHITECTURE.md Section 32.23 defines the candidate recognition gates and event matrix. It is an architecture proposal only. The following policy decisions remain unresolved and must not be assumed in implementation:

1. **Revenue recognition:** define recognition conditions and effective date for cash/credit sales, delivery, service completion, returns, discounts, cancellations, and marketplace-originated sales; confirm the applicable accounting framework and Iranian statutory/tax requirements.
2. **Purchase and expense recognition:** define goods/services receipt, supplier invoice timing, received-not-invoiced accruals, inventory/expense capitalization, invoice variance, and period-end accrual treatment.
3. **Customer advances and unidentified receipts:** decide account treatment, identification deadline, refund/return policy, allocation to later invoices, and treatment where payer identity is unknown.
4. **Supplier advances and prepayments:** decide eligibility, supporting evidence, aging, conversion to asset/expense/inventory, and refund/impairment treatment.
5. **Cheque received:** decide whether acceptance/custody permits provisional AR reclassification, when an open item may be provisionally settled, and exact reinstatement treatment after dishonour.
6. **Cheque issued:** define when supplier payable is reclassified or considered settled, how delivery/clearing/return affects liability, and current legally required workflow.
7. **Card/POS capture:** decide the precise provider/acquirer evidence required for capture recognition, clearing-account model, reversals, voids, partial capture, and offline POS constraints.
8. **PSP settlement:** define gross-to-net matching, fee/commission/withholding/tax/chargeback components, partial or delayed settlement, settlement cutoff/value date, and required source reports.
9. **Bank deposit:** define acceptable statement evidence, bank value-date handling, partial/multiple deposit matching, and treatment of unidentified bank credits/debits.
10. **Refunds and chargebacks:** distinguish refund request, provider acceptance, actual debit/credit, chargeback notice, provisional dispute, final outcome, tax correction, and customer receivable/liability treatment.
11. **Internal transfer and FX:** define when funds-in-transit is recognized, how partial/returned legs are treated, legal-entity boundary, FX source/time, rounding, and realized/unrealized difference policy.
12. **Allocation and GL:** decide whether allocation produces a GL reclassification or only changes subsidiary open-item status; define control accounts, on-account balances, partial allocation, reversal, and concurrency rules.
13. **Accounting dates and closed periods:** define occurred/effective/confirmed/recorded/posting date precedence, backdating permissions, late evidence, period reopening, and subsequent-period corrections.
14. **Event catalogue:** finalize event names, versioning/compatibility, source identity, idempotency scope, correction lineage, deferred/rejected outcomes, and event retention.
15. **Evidence matrix:** define mandatory evidence by cash, bank transfer, cheque, POS, PSP, marketplace settlement, refund, and manual adjustment; define who can verify and approve evidence.
16. **Iran-specific statutory treatment:** verify current authoritative requirements for tax invoice timing, VAT/withholding, cheque/Sayad, electronic payment and record retention before implementing legal/tax behavior.
17. **First-release scope:** choose the initial supported recognition paths and manual evidence workflow; do not make live bank/PSP or PinMarket integration mandatory for standalone accounting.

## 25. Journal Posting Patterns — Cash and Credit Sales (2026-11-25)

The initial sale-posting patterns are documented in SYSTEM_ARCHITECTURE.md §32.24. They are proposals for architecture review, not approved accounting policy or implementation specifications.

1. **Revenue recognition:** determine the conditions and effective date for each sale type; invoice creation, printing, or order creation alone must not be assumed to establish earned revenue.
2. **Credit sale:** validate the proposed receivable/revenue/tax posting shape, customer open-item ownership, control-account mapping, and handling of discounts, returns, and partial recognition.
3. **Immediate cash sale:** decide when a combined sale-and-confirmed-cash journal is permitted versus a receivable followed by a later receipt settlement; define the evidence and atomicity gate.
4. **Card/POS sale:** determine authoritative capture evidence and provider-clearing treatment; do not treat capture as bank credit or provider settlement.
5. **Mixed and partial tender:** define component-level confirmation, residual receivable, overpayment/customer-advance handling, and partial failure behavior.
6. **Later receipt and allocation:** finalize the Treasury-to-AR/AP settlement contract and ensure allocation never creates a second cash/bank movement or revenue posting.
7. **Inventory cost:** define the independent Inventory valuation event and the trigger for cost-of-goods-sold/inventory posting.
8. **Tax and statutory behavior:** research current authoritative Iranian rules for tax-point timing, invoice requirements, rates/exemptions, discounts, rounding, and e-invoicing before finalizing policy.
9. **Corrections and periods:** define returns, credit notes, refunds, chargebacks, late evidence, reversal/adjustment lineage, and closed-period behavior.
10. **Chart of accounts:** validate the required receivable, cash, bank, provider-clearing, revenue, tax-control, and inventory/COGS account roles without prematurely fixing the final chart.

**Current status:** Proposed / Open / Research required. No item is approved merely because its illustrative posting pattern is documented.

## 26. Customer Receipt Posting and Allocation Patterns (2026-11-25)

The detailed receipt-side patterns and proposed allocation ownership contract are documented in SYSTEM_ARCHITECTURE.md §32.25. These are architecture proposals, not approved product decisions or final accounting policies.

1. **Allocation ownership:** evaluate the proposal that Party / AR-AP owns customer open items, unapplied credits, and allocation relationships, while Treasury owns receipts/money movements and Accounting Core owns GL posting.
2. **Receipt against invoice:** confirm the control-account posting and ensure no second revenue recognition occurs.
3. **Partial and multi-invoice allocation:** define many-to-many allocation, partial balances, cross-party restrictions, over-allocation prevention, and concurrency controls.
4. **Customer advances:** decide whether advances use a distinct liability subledger/control or a customer credit balance, and define application to later invoices.
5. **Unidentified receipts:** define suspense classification, investigation/aging, reclassification, and authorized write-off.
6. **Cheques:** decide whether acceptance/custody provisionally settles AR or whether AR remains open until collection; research Iranian cheque/Sayad rules.
7. **POS/PSP and bank receipts:** define authoritative evidence and separate capture, provider settlement, and actual bank-credit recognition.
8. **Allocation accounting effect:** determine when allocation is subledger-only and when advance/suspense/control-account reclassification requires a journal.
9. **Corrections and refunds:** define unallocation, reallocation, bank return, cheque dishonour, refund, and chargeback lineage without deleting original records.
10. **Offline and evidence:** define locally permitted cash receipt capture, provisional offline allocation, server-side concurrency validation, evidence requirements, and reconciliation layers.
11. **Dates, currency, and first release:** settle effective/value/booking/posting dates, FX and rounding, closed-period rules, and the manual-first receipt/allocation scope.
12. **Iran-specific compliance:** verify authoritative current requirements for cheque, banking, tax, electronic receipts, and retention before final policy or implementation.

**Current status:** Proposed / Open / Research required. No allocation ownership or journal treatment is approved merely because it is documented as a candidate design.



---

## 27. Supplier Payment Posting and Settlement — open decisions

SYSTEM_ARCHITECTURE.md Section 32.26 documents candidate supplier-payment, execution, allocation, advance, cheque, transfer, third-party, fee, refund, and reconciliation patterns. These remain unresolved; this section does not approve sample postings or policies.

1. **Ownership:** finalize ownership of supplier open items, advances, allocations, unapplied balances, and reversals across Purchasing, Treasury, Party/AR-AP, and Accounting Core.
2. **Payment confirmation:** define evidence/state transitions for cash disbursement, bank debit, transfer, beneficiary receipt, rejected/returned payments, and unknown outcomes.
3. **Existing payable settlement:** define when payment reduces a payable and whether payment-in-transit is required.
4. **Partial/multiple allocation:** define one-payment-to-many-invoices and many-payments-to-one-invoice, ordering, residuals, tolerances, and concurrency.
5. **Over/short payments:** decide supplier credit/advance treatment, disputes, discounts, and authorized write-offs.
6. **Supplier advances:** define recognition, subledger, evidence, aging, application, refunds, impairment, and tax consequences.
7. **Unidentified debits:** define suspense ownership, classification, aging, escalation, evidence, and write-off approval.
8. **Third-party beneficiary:** define authorization/evidence where beneficiary differs from creditor, including related-party and cross-entity cases.
9. **Cheques issued:** define payable-settlement trigger across issue, registration, delivery, presentation, clearing, cancellation, expiry, and dishonour; research Iranian cheque/Sayad rules.
10. **Bank transfers:** define transit account, source/destination legs, partial/returned transfers, value date, fees, FX, and cross-entity treatment.
11. **Fees/deductions:** define bank charges, withholding, discounts, rebates, beneficiary deductions, recoverability, tax, and gross-to-net reconciliation.
12. **Refunds/returns:** define customer refunds, supplier refunds, recalls, provider reversals, and links to original documents and allocations.
13. **Allocation accounting effect:** define subledger-only versus GL reclassification for advance, suspense, entity, currency, and control-account changes.
14. **Dates/closed periods:** define instruction, execution, confirmation, value, allocation-effective, recorded, and posting dates; late evidence and correction after close.
15. **Idempotency/concurrency:** define key scope, unknown-outcome retry, deterministic locks, stale-version outcomes, and atomic allocation/reversal.
16. **Offline/security:** define offline cash payment, approval freshness, limits, separation of duties, evidence, and sync validation.
17. **Reconciliation:** define bank/provider-to-Treasury, payment-to-AP, and AP/advance-to-GL matching, exceptions, and closure.
18. **Iran compliance:** verify current authoritative legal, banking, tax, cheque/Sayad, electronic payment, withholding, and retention requirements.
19. **First release:** select a manual-first cash/bank, supplier advance, allocation, and reconciliation scope without requiring live bank or PinMarket integration.


---

## 28. Marketplace Intermediary Accounting and Seller Settlement

**Confirmed premise:** PinMarket operates as an intermediary marketplace in the ordinary store sale; the store is the seller. This is a product/business-model premise, not a completed legal or tax opinion.

The following decisions remain open:

1. **Recognition trigger:** identify the event that makes each marketplace sale recognizable for each fulfillment/product category; an accepted order alone is not sufficient by default.
2. **Counterparty and receivable:** determine when the store's claim is against the customer, PinMarket, a payment provider, or another party, based on the actual contract and collection flow.
3. **Collection authority and custody:** establish whether/how PinMarket collects and temporarily holds customer funds for stores, and validate the legal and operational characterization.
4. **Commission:** define when commission is earned, how it is documented/invoiced, gross-versus-net presentation, tax treatment, and deduction/collection mechanics.
5. **Seller settlement:** define settlement statement contents, payout batching, timing, reserves, minimums, payout failures, and reconciliation identifiers.
6. **Gross-to-net bridge:** specify separately typed discounts, promotions, shipping, tax/withholding, commission, refunds, chargebacks, penalties, reserves, and other adjustments.
7. **Returns and chargebacks:** define pre- and post-settlement flows, recovery from future payouts, negative seller balances, and dispute evidence.
8. **Accounting ownership:** confirm the Party/AR-AP versus Treasury split for marketplace receivables, platform payables, seller settlement balances, and allocations.
9. **Integration contract:** define versioned events, source IDs, order/line references, event ordering, replay, correction, and idempotency.
10. **Iran compliance:** research current authoritative rules for seller identity, tax invoice issuer, electronic invoicing, agency, marketplace/platform obligations, collection of funds, and payment-provider arrangements.
11. **Exceptions:** identify whether any PinMarket commercial model makes the platform a principal/reseller; exceptions require explicit separate approval and accounting treatment.

**Next step:** design the complete marketplace order-to-sale-to-collection-to-commission-to-seller-payout flow without prematurely freezing tax/legal interpretations or exact debit/credit policies.

### Decision update — One ledger across sales channels

The product owner has explicitly approved the following baseline: direct/in-store and PinMarket-originated sales are recorded in the same store-owned general ledger; channel is structured transaction/source data; reports support both channel-separated and consolidated views.

Accordingly:
- **Resolved at product-requirement level:** one store ledger across these channels; channel distinction; separate and consolidated sales reporting.
- **Still open:** full channel taxonomy and extensibility rules; report definitions for gross/net sales, returns, discounts, fees, taxes, cost attribution, and channel profitability; exact analytical-dimension implementation.
- This approval does not settle revenue-recognition timing, commission tax treatment, or marketplace settlement accounting.


---

## 29. Sales Documents, Channel Attribution, and Source Integration (2026-11-25)

The conceptual Sales Document and Channel Attribution model is documented provisionally in SYSTEM_ARCHITECTURE.md §32.29. The one-store-ledger rule and the need for structured channel reporting are already agreed; the following detailed design choices remain open and must not be inferred as approved.

1. **Document taxonomy and scope:** decide which documents are required in the first release (invoice, credit note, debit/adjustment note, quotation, internal sales order, pro-forma, service invoice) and which belong to later releases. Keep PinMarket marketplace orders outside Accounting's order lifecycle.
2. **Invoice numbering and issuance:** define per-organization/branch series, offline number reservation or final assignment, gaps, concurrency, draft versus issued identity, legal cancellation, replacement, and audit requirements.
3. **Document lifecycle versus posting lifecycle:** define commercial issue/validation states independently from accounting eligibility, deferral, posting, rejection, reversal, and period-close behavior.
4. **Recognition trigger:** define the evidence and effective date by sale type (goods, services, delivery, pickup, partial fulfillment, cash sale, credit sale, marketplace sale); invoice/order/payment events must not be assumed to be universal triggers.
5. **Channel registry:** decide whether channels are a built-in controlled catalogue, organization-configurable values, or a hybrid; define stable codes, historical labels, activation/deactivation, ownership scope, and future channel extensibility.
6. **Document-level versus line-level channel:** decide whether one sales document may contain lines from multiple channels. If permitted, define allocation/reporting behavior; if prohibited, define safe consolidation/splitting rules and preserve source-line provenance.
7. **Source-reference model:** define uniqueness scopes and fields for source system, source object, external order/line/event IDs, event version, correction lineage, payload fingerprint, correlation ID, and replay/recovery.
8. **Marketplace ingestion contract:** define when an accepted PinMarket order becomes eligible to create a store sales document, which later facts amend/credit it, and how cancellations, partial fulfillment, failed delivery, returns, and delayed events are handled.
9. **Historical snapshots:** decide mandatory snapshots for product/service, SKU, description, unit/conversion, price, discount, customer/recipient, currency, tax identity/rate/base, rounding, and legal issuer data; determine retention and reproducibility requirements.
10. **Tax and statutory invoice research:** verify current authoritative Iranian rules for invoice types, seller/issuer identity, numbering, tax point, electronic invoice payload/signature, correction/void/credit note, retention, and required fields before finalizing schema or behavior.
11. **Returns and credit notes:** define commercial eligibility, original-document/line linkage, partial quantity/value credits, physical-return dependency, restock/disposal outcomes, tax corrections, and post-settlement marketplace recovery.
12. **Refund and collection ownership:** reconcile Sales credit documents with Treasury refund movements and Party/AR-AP open-item/allocation ownership; prevent credit, refund execution, and settlement reversal from being counted twice.
13. **Channel reporting definitions:** define gross sales, discounts, returns, net sales, tax, commissions, fees, shipping, promotions, chargebacks, reserves, and seller proceeds; specify whether each measure is document-date, recognition-date, fulfillment-date, or cash/settlement-date based.
14. **Profitability attribution:** decide how channel-specific direct costs, marketplace commission, payment fees, shipping, seller/platform-funded promotions, returns, and shared overhead are allocated. Do not label revenue-only channel totals as profit.
15. **Payment and fulfillment dimensions:** define controlled vocabularies and ownership for tender methods, fulfillment methods/statuses, and settlement routes without conflating them with sales channel.
16. **Offline document creation:** define local IDs, document-number issuance/reservation, outbox durability, multi-device collision handling, stale customer/product/tax data, permission freshness, and synchronization conflict resolution.
17. **Authorization and audit:** define who may draft, validate, issue, cancel, credit, approve discounts, override prices/taxes, and process returns; specify separation-of-duties thresholds and evidence.
18. **First-release boundary:** choose a minimal but complete direct-sale path and the minimum marketplace accounting ingestion path; live PinMarket integration must remain optional for standalone accounting users.

**Status:** Open / Proposed / Research required. No detailed schema, invoice legal interpretation, recognition policy, channel taxonomy, or report formula is approved by this section.


---

## 30. End-to-End Direct and Marketplace Sales Lifecycle (2026-11-25)

SYSTEM_ARCHITECTURE.md §32.30 integrates the direct/in-store and PinMarket-originated sales paths through Sales documents, fulfillment, recognition, Treasury collection, marketplace settlement, returns, and reconciliation. The one-store-ledger rule and intermediary/store-as-seller premise are already agreed. This section tracks the remaining design and policy decisions; it does not approve sample postings or statutory behavior.

1. **Recognition gates by sale type:** define evidence and effective date for direct goods, services, pickup, delivery, partial fulfillment, cash/credit sales, and each marketplace fulfillment model.
2. **Invoice issuer and timing:** establish the legal seller/issuer, document type, invoice timing, required data, and correction/void workflow for direct and marketplace sales under current Iranian rules and actual contracts.
3. **Direct POS orchestration:** decide when document issuance, tender confirmation, and posting may be coordinated atomically and what happens when one step succeeds while another times out or fails.
4. **Marketplace eligibility contract:** specify which order/fulfillment facts make a store sales document draftable/issuable; define cancellation, failed delivery, partial delivery, customer refusal, and missing/out-of-order event behavior.
5. **Debtor and collection counterparty:** for each collection path, determine whether the debtor is the customer, PinMarket, PSP/acquirer, or another party and when the claim changes counterparty.
6. **Collection authority/custody:** validate PinMarket's contractual authority to collect/hold funds, safeguarding/custody characterization, payout obligations, and any payment-services requirements.
7. **Commission and gross-to-net components:** define earning point, fee document, tax treatment, deductions, platform/seller-funded promotions, shipping, reserves, chargebacks, penalties, and settlement statement requirements.
8. **Party / AR-AP ownership:** finalize owner and contracts for customer/platform receivables, seller settlement payables, advances, unapplied amounts, and allocations.
9. **Treasury settlement evidence:** define authoritative proof for capture, provider settlement, payout execution, and store bank credit; define unknown-outcome query/retry behavior.
10. **Returns and refunds:** define commercial credit eligibility, physical-return dependency, tax correction, refund timing, recovery from future seller payouts, chargeback, and post-settlement negative balance handling.
11. **Partial fulfillment and recognition:** define line/quantity-level eligibility, split documents or partial invoices, backorders, and treatment of undelivered residual quantities.
12. **Date and period precedence:** define source/occurred/effective/received/value/allocation/posting dates, late-arriving events, closed periods, and subsequent-period corrections.
13. **Event contract and idempotency:** finalize source event identities, versioning, payload fingerprint, uniqueness scopes, correction lineage, ordering, inbox/outbox, replay, and retention.
14. **Reconciliation ownership:** assign owners and SLAs for commercial, recognition, collection, marketplace settlement, inventory valuation, and subledger-to-GL discrepancies.
15. **Report definitions:** approve separate formulas and date bases for document sales, fulfilled sales, recognized revenue, net sales, tax, collection, commissions, seller proceeds, bank credit, and profitability.
16. **Offline/manual first release:** choose the complete direct-sale and cash/bank path that works without marketplace connectivity; define local IDs, numbering, outbox, multi-device conflict, and permitted offline evidence.
17. **First marketplace release scope:** decide the minimum import/settlement statements needed for useful store accounting without turning Accounting into a second order manager or making live integration mandatory for standalone users.
18. **Legal and tax research:** verify authoritative Iranian requirements for electronic invoices, seller identity, agency/collection, tax point, VAT/withholding, returns, payment providers, cheque/cash evidence, retention, and statutory reporting before implementation.

**Status:** Open / Proposed / Research required. The end-to-end flow is a design proposal; no recognition gate, journal mapping, contract interpretation, tax rule, or release scope is approved by this section.


---

## 31. Sales, Treasury, Party/AR-AP, and Accounting Core Boundaries (2026-11-25)

SYSTEM_ARCHITECTURE.md §32.31 proposes distinct ownership for commercial documents, money movements, open-item relationships/allocations, and general-ledger policy/posting. The model is a recommendation; Party/AR-AP ownership and legal debtor/settlement treatment are not approved.

1. **Party/AR-AP domain approval:** decide whether a dedicated Party/AR-AP bounded context owns receivable/payable open items, advances, unapplied balances, allocations, aging, and subledger controls, or whether capabilities are split across domains.
2. **Party master versus subledger:** decide ownership of party identity/master data and relationship roles versus accounting subledger accounts; define stable party references without duplicating identity ownership.
3. **Open-item creation trigger:** define whether an open item is created by document issue, recognition posting, fulfillment, or another approved event for each sales/purchase document type.
4. **Customer debtor and discharge:** for PinMarket collection, determine from actual contracts and law whether payment to PinMarket discharges the customer's debt to the store and when the store's claim against PinMarket arises.
5. **PSP/acquirer versus platform claim:** define when the relevant counterparty/open item is customer, PSP/acquirer, PinMarket, bank clearing, or another party; avoid duplicate receivables for one economic amount.
6. **Platform seller-settlement payable/receivable:** define which store-side claims and liabilities exist at each stage of gross collection, fees, reserves, returns, chargebacks, payout instruction, payout execution, and bank credit.
7. **Commission and fees:** define the source document, creditor, tax treatment, earning point, payable/open-item creation, withholding, and settlement allocation for marketplace commission and payment-provider fees.
8. **Treasury movement contract:** finalize movement states and authoritative evidence for cash, card, cheque, transfer, PSP capture/settlement, platform collection, seller payout, and bank credit, including unknown outcomes.
9. **Allocation ownership and algorithm:** approve Party/AR-AP as owner or choose another owner; define partial/many-to-many allocation, automatic/manual matching, priority, tolerances, currency, date, locking, concurrency, and idempotency.
10. **Allocation-to-GL policy:** define which allocations are subledger-only and which require a reclassification journal (e.g. advance/suspense to trade receivable, clearing to bank); prevent duplicate posting.
11. **Credit notes, returns, and refunds:** define which event reduces the open item, which creates refund payable, and when actual Treasury movement closes it; distinguish marketplace future-payout recovery.
12. **Aging, installments, disputes, and write-offs:** define due-date rules, credit limits, reminders, dispute holds, bad-debt/write-off approval, and GL interaction.
13. **FX, withholding, and settlement differences:** define rate/date sources, realized/unrealized FX, tax withholding, fees, rounding, and residual differences across multi-currency allocations.
14. **Subledger-to-GL controls:** define control-account mapping, balancing rules, reconciliation frequency, exception ownership, and close-period behavior.
15. **Authorization and segregation of duties:** define who can create/approve/allocate/unallocate, waive, write off, alter due dates, and resolve third-party collection discrepancies.
16. **First-release scope:** decide the minimum useful customer/supplier/platform open-item and allocation capabilities for a standalone store without bank/PSP or PinMarket connectivity.

**Status:** Open / Proposed / Research required. This section does not finalize legal debtor status, Party/AR-AP ownership, account taxonomy, allocation algorithm, or journal mapping.


---

## 32. Dedicated AR/AP Bounded Context and Party Master Boundary (2026-11-25)

SYSTEM_ARCHITECTURE.md §32.32 recommends a dedicated Receivables & Payables (AR/AP) bounded context for open items, advances, unapplied balances, allocation/unallocation, aging, and subledger reconciliation. It explicitly separates Party identity from organization-specific financial relationships. This is a recommendation, not an approved product decision.

1. **AR/AP bounded-context approval:** approve or reject a single logical owner for customer/debtor receivables, supplier/creditor payables, platform settlement claims/obligations, advances, unapplied balances, allocations, aging, and open-item reconciliation. The alternative is distributed ownership, with its duplication and reconciliation risks.
2. **Party master-data owner:** determine which capability owns canonical person/organization identity and shared profile. Do not assume the authentication/accounts domain is automatically the owner of every business counterparty.
3. **Party roles and organization relationship:** define customer, supplier, employee, platform, PSP, owner, and other roles; define organization-scoped financial settings and stable references without duplicating identity.
4. **AR/AP account structure:** decide whether one party can have multiple subledger accounts by organization, currency, role, branch, legal entity, or control-account class, and which dimensions are mandatory.
5. **Logical module versus Django app:** after bounded-context approval, decide the internal module/app boundary, naming, repository ownership, and dependency rules.
6. **Deployment topology:** decide whether AR/AP remains an in-process module or requires a separate database/service. This decision must be evidence-based and must not be inferred from bounded-context independence.
7. **Opening balances and migration:** define import, verification, audit evidence, cutover, and reconciliation for opening customer/supplier balances and unapplied amounts.
8. **Standalone first-release scope:** approve the minimum offline-capable customer/supplier open-item, receipt/payment reference, allocation, advance, aging, statement, and control-reconciliation features; defer external bank/PSP/marketplace automation unless justified.
9. **Ownership of collection workflows:** decide whether reminders, collection cases, disputes, promise-to-pay, credit limits, and write-off proposals live in AR/AP or in separate customer/supplier relationship capabilities.

**Status:** Open / Proposed. The recommended architecture is a dedicated logical AR/AP bounded context in a modular monolith initially; no independent deployable service, database, or final Party master-data owner is approved.


---

## 33. B2B Wholesale Marketplace: Open Decisions and Validation (2026-11-25)

**Approved commercial baseline:** the wholesaler pays PinMarket's transaction commission; commission is based on goods delivered; buyer funds are collected through PinMarket. These three rules are recorded in PRODUCT_DECISIONS.md §15. This section tracks all remaining design and validation work.

### 33.1 Delivery evidence and commission eligibility
1. Define the authoritative delivery event and evidence: buyer acceptance, carrier proof-of-delivery, wholesaler confirmation, platform confirmation, or a controlled combination.
2. Define partial delivery, split shipments, short delivery, damaged goods, rejected goods, substitutions, and disputed delivery.
3. Decide when delivered quantities become final for commission calculation and whether a dispute/inspection window applies.
4. Define whether delivery confirmation can be reversed and who is authorized to submit/approve a correction.
5. Define treatment of delivery to a buyer's branch, agent, warehouse, or third party.

### 33.2 Commission base and agreement
1. Define the precise delivered-value base: tax-inclusive/exclusive, discount treatment, shipping, packaging, insurance, rebates, and other charges.
2. Decide whether commission rate is global, wholesaler-specific, category/product-specific, tiered, fixed, or a combination.
3. Define agreement versioning, effective dates, renewal, termination, grandfathering, and handling of orders spanning rate changes.
4. Decide rounding, currency precision, minimum/maximum, caps, thresholds, and negative/zero commission.
5. Define how commission is documented, invoiced, taxed, disputed, collected, and corrected.
6. Decide whether a separate one-time referral/acquisition fee exists in addition to transaction commission. Do not conflate the two.
7. Define any exceptional fee payer or waiver only through an explicit agreement; current approved default payer is wholesaler.

### 33.3 Returns, cancellation, refunds, and chargebacks
1. Define cancellation before dispatch, after dispatch, after partial delivery, and after full delivery.
2. Define return windows, partial/full returns, quality claims, warranty replacement, and price adjustment.
3. Decide whether and when a commission is reversed, retained, recalculated, or recovered from future settlements.
4. Define chargeback, payment reversal, buyer refund, and post-payout recovery processes.
5. Define negative wholesaler balances, reserves, dispute holds, and recovery limits.
6. Preserve original commission and settlement records; corrections must be explicit credit/debit adjustments, not destructive edits.

### 33.4 Collection, custody, and settlement
1. Validate the platform's authority and legal ability to collect buyer funds and hold/route them to wholesalers under Iranian law and provider contracts.
2. Determine the legal debtor/creditor and when the buyer's payment legally discharges the buyer's obligation to the wholesaler.
3. Define payment-provider role, authorization/capture, settlement to platform bank account or provider balance, and reconciliation evidence.
4. Define when funds become available for wholesaler payout, payout cadence, cut-off, minimum, reserve, hold, and release.
5. Define failed/returned payouts, bank fees, transfer references, partial payout, and retry/idempotency.
6. Define whether commission is deducted from collected proceeds or separately invoiced/collected from the wholesaler; either way gross sales and commission remain separately visible.
7. Define treatment of tax/withholding, shipping, promotions, penalties, and other deductions in gross-to-net statements.

### 33.5 Buyer and wholesaler accounting
1. Confirm the seller and statutory invoice issuer for each B2B transaction type and required invoice/e-invoice flow.
2. Determine when the buyer recognizes a purchase, payable, inventory, expense, or goods-in-transit/GRNI balance, especially across partial delivery and delayed invoicing.
3. Determine when the wholesaler recognizes sale/revenue and whether the relevant receivable is against buyer, PinMarket, or another party at each stage.
4. Determine when PinMarket collection legally discharges buyer AP and creates/changes the wholesaler's claim against the platform.
5. Define how supplier credit notes, purchase returns, sales returns, and refund evidence flow to both parties' accounting systems.
6. Validate tax point, VAT/tax invoice issuer, tax base, and statutory record requirements using current authoritative Iranian sources.

### 33.6 Domain ownership and integration
1. Approve or revise the proposed buyer-side Purchasing ownership boundary in SYSTEM_ARCHITECTURE.md §32.33.
2. Define the marketplace commercial agreement, commission calculation, and settlement bounded contexts and their internal ownership.
3. Decide whether commission/settlement capabilities belong in existing PinMarket apps or a separate logical domain; do not infer a separate service/database.
4. Define versioned APIs/events and source-of-truth rules for orders, deliveries, supplier invoices, collections, commission charges, settlement statements, and payouts.
5. Define how authorized supplier invoices/e-invoices are imported and validated without fabricating a statutory document.
6. Define purchase-source taxonomy separately from sales-channel taxonomy.
7. Define buyer/seller role relationships for organizations that can both buy and sell wholesale goods.
8. Define inventory receiving contracts without making Purchasing the owner of inventory movement.

### 33.7 Reconciliation, security, and operations
1. Define end-to-end reconciliation identifiers and exception ownership for order-to-delivery, delivery-to-invoice, collection-to-clearing, commission-to-agreement, settlement-to-payout, and subledger-to-GL.
2. Define tenant isolation, least-privilege access, consent, retention, and disclosure of invoice/delivery/settlement data.
3. Define event ordering, idempotency, duplicate detection, replay, correction lineage, timeout/unknown outcomes, and recovery.
4. Define offline behavior and which decisions require authoritative online confirmation.
5. Define audit evidence, separation of duties, dispute workflow, and operational support responsibilities.

### 33.8 Initial release and commercial exceptions
1. Decide whether wholesale marketplace accounting is included in the first release or staged after direct purchasing and supplier documents.
2. Define minimum viable manual fallback if payment-provider or delivery integrations are unavailable.
3. Define any principal/reseller, consignment, dropship, or direct-to-supplier payment exception separately; each requires explicit approval and its own legal/accounting analysis.
4. Define whether the platform supports non-marketplace wholesaler relationships in the accounting product without requiring PinMarket membership.

**Next design sequence:** (a) delivery evidence and commission calculation contract; (b) collection/clearing/settlement lifecycle; (c) buyer and wholesaler document/open-item lifecycle; (d) legal/tax validation; (e) end-to-end reconciliation and first-release boundary.


---

## 34. PinMarket Platform Accounting Scope — Detailed Decisions and Validation (2026-11-25)

**Approved product boundary:** PinMarket's accounting records cover transactions conducted through PinMarket, including relevant B2C and B2B marketplace transactions. Transactions conducted entirely outside PinMarket remain in the participants' own accounting records, even if the parties are PinMarket members. See PRODUCT_DECISIONS.md §16 and SYSTEM_ARCHITECTURE.md §32.34.

The following details remain open:

1. **Minimum platform transaction record:** decide mandatory fields for platform transaction, parties/roles, order/line, seller document, delivery, payment, commission, adjustments, settlement, and payout.
2. **Platform subledger model:** decide whether to create a dedicated marketplace transaction/settlement subledger and how it reconciles with the platform general ledger.
3. **Document custody:** determine which seller invoices, buyer receipts, credit notes, and evidence documents are stored as immutable copies, structured snapshots, secure references, or provider-authoritative links.
4. **Invoice issuer and legal status:** validate seller identity, statutory issuer, electronic invoice obligations, invoice numbering, correction/credit-note requirements, and whether/how PinMarket may technically transmit or archive documents.
5. **Platform revenue recognition:** determine when commission, referral, subscription, service, shipping, advertising, or other platform income is earned and recognized; do not equate gross marketplace transaction value with platform revenue.
6. **Third-party funds:** determine the legal/accounting classification of collected funds, seller settlement payable, clearing, reserves, chargebacks, and custody obligations under contracts and current law.
7. **Off-platform exclusion:** define controls ensuring off-platform transactions are not imported merely because buyer/seller accounts are PinMarket members; determine how to handle disputes where parties voluntarily submit off-platform evidence without treating the trade as a platform transaction.
8. **Privacy, access, and retention:** define purpose limitation, access by support/finance/legal staff, seller/buyer visibility, encryption, retention/deletion, statutory preservation, and audit evidence for transaction documents.
9. **B2B/B2C coverage:** confirm whether any marketplace transaction categories or service/fee flows are excluded from platform accounting despite being conducted through PinMarket.
10. **Reconciliation:** define platform transaction-to-order, transaction-to-document, delivery-to-commission, provider-to-Treasury, commission-to-income, gross-to-net settlement, payout-to-bank, and subledger-to-GL controls.
11. **Corrections and late events:** define idempotent handling of delayed invoices, partial deliveries, returns, chargebacks, reversals, provider unknown outcomes, and post-period adjustments.
12. **Legal/tax validation:** research current authoritative Iranian requirements for marketplace/platform accounting, electronic invoices, tax reporting, payment collection, third-party funds, data retention, and intermediary obligations.

**Next step:** design the platform's own transaction/settlement subledger and map its interfaces to Marketplace Orders, Commission, Treasury, AR/AP, and Accounting Core without importing participant ledgers.

---

## 35. Multi-Business-Profile Accounting: Open Design Decisions (2026-11-25)

**Confirmed product requirement:** the same accounting product must serve retail stores and wholesalers; a separate product is not required merely because a business is a wholesaler. See PRODUCT_DECISIONS.md §17.

**Provisional architecture:** one shared accounting foundation with extensible business capabilities; business activity profile, transaction role, and accounting entity are separate concepts. See SYSTEM_ARCHITECTURE.md §32.35. The following decisions remain open:

### 35.1 Business profile and activity taxonomy
1. Decide whether profiles are descriptive classifications, capability presets, entitlements, or a combination.
2. Define the initial supported profiles and whether retail store, wholesaler, manufacturer, distributor, service business, and hybrid are needed at launch or later.
3. Decide whether an organization may have multiple simultaneous activities and how primary/secondary activity is represented without restricting workflows.
4. Define profile changes, audit history, effective dates, and whether historical documents retain a profile/policy snapshot.
5. Decide whether profile presets can be customized by the organization and how unsupported combinations are validated.

### 35.2 Accounting entity, organization, and branches
1. Define the relationship among organization, legal entity, accounting entity, branch, warehouse/location, and marketplace account.
2. Determine when a branch shares the parent ledger versus requiring separate books, fiscal periods, numbering, tax identity, or statutory reporting.
3. Define multi-entity ownership, intercompany transactions, due-to/due-from balances, and consolidation requirements, if any.
4. Decide whether the first release supports one accounting entity per organization or multiple accounting entities.
5. Validate entity and branch rules against current Iranian legal, tax, and statutory-book requirements before implementation.

### 35.3 Shared core and capability boundaries
1. Approve the shared-core domain/module boundaries and identify which workflows are extensions versus separate bounded contexts.
2. Define common document contracts and the allowed retail/wholesale-specific fields, states, and validation rules.
3. Define the minimum wholesale workflows: customer-specific price lists, quantity breaks, quotation/order handling, credit terms, partial fulfillment references, returns, and customer balances.
4. Define which retail workflows are essential for the same initial product and how POS/in-store sales fit the common Sales domain.
5. Decide whether manufacturing and distribution capabilities are in long-term scope, and define integration boundaries with independent inventory/production systems.
6. Define product, service, unit-of-measure, packaging, and price-list ownership without coupling the accounting core to inventory catalog ownership.

### 35.4 Commercial dimensions and accounting consistency
1. Finalize separate structured dimensions for sales channel, purchase source, transaction role, fulfillment, tender/payment method, and settlement route.
2. Define document numbering and series across profiles, branches, and accounting entities, including offline issuance and collision prevention.
3. Define how profile-specific reports reconcile to entity-wide ledger totals and how mixed retail/wholesale operations avoid double counting.
4. Define customer/supplier identity and role reuse when the same Party buys and sells from the same organization.
5. Define pricing/discount/tax snapshots and correction rules for wholesale price agreements and retail price changes.

### 35.5 Permissions, entitlements, offline, and data isolation
1. Define capability-level permissions separately from organizational roles and specialist responsibilities.
2. Decide which capability limits, if any, belong to free/professional/enterprise editions without withholding customer-owned financial data.
3. Define offline capability configuration, authorization expiry, local user access, synchronization, and conflict handling when a capability or permission changes while offline.
4. Define tenant isolation and cross-entity access for accountants, owners, and shared service teams.
5. Define exports, backups, retention, and migration when an organization changes profile or separates/merges accounting entities.

### 35.6 Release sequencing and acceptance
1. Decide whether the first release must include both retail and wholesale sales workflows or whether the common foundation ships first with staged workflow coverage.
2. Define representative acceptance scenarios for retail-only, wholesale-only, hybrid, and multi-entity organizations.
3. Define minimum viable wholesale capability without expanding the initial release into a full ERP/manufacturing/distribution suite.
4. Define migration paths for an existing retailer that later adds wholesale operations, and vice versa.
5. Establish test invariants: one transaction, one authoritative commercial source, no duplicate posting, separate books for separate accounting entities, and profile-specific reports reconciling to the same ledger.

**Next design sequence:** (a) define organization/accounting-entity/branch boundaries; (b) design the common sales and purchasing document model with retail/wholesale workflow variants; (c) define capability authorization and profile configuration; (d) validate representative hybrid and multi-entity scenarios; (e) determine MVP coverage.

---

## 36. Organization, Legal Entity, Accounting Entity, and Branch Decisions (2026-11-25)

**Provisional recommendation:** distinguish Organization (administrative/access container), legal person/business owner, Accounting Entity (owner of books), and Branch/Location (operational dimension). Default to one ledger per Accounting Entity and multiple branches sharing that ledger unless legal/accounting requirements establish a separate accounting scope. See SYSTEM_ARCHITECTURE.md §32.36.

### 36.1 Identity and relationship model
1. Define supported business-owner forms: natural person/sole proprietor, registered legal person, partnership or other applicable Iranian business forms.
2. Determine whether Organization is created before legal/business verification and how verified legal identity is linked to it.
3. Define whether one Organization may administer multiple legal persons and Accounting Entities in the first release or only in the long-term model.
4. Define whether one legal person can have multiple Accounting Entities for separately accountable books, and under what approved conditions.
5. Define ownership transfer, organization restructuring, legal-name changes, merger, split, and historical identity preservation.
6. Decide how marketplace store/wholesaler accounts map to Organization, legal identity, and Accounting Entity without treating marketplace membership as proof of legal identity.

### 36.2 Accounting entity and branch policy
1. Define the exact Accounting Entity creation rule and its relationship to legal person, tax identity, statutory books, and business owner.
2. Determine when a branch is only an analytical/operational dimension and when it legally requires separate books, tax registration, fiscal periods, or statutory reporting.
3. Decide whether the first release supports one Accounting Entity per Organization while retaining a multi-entity-ready logical model.
4. Define whether branches can be created, merged, closed, transferred, or reclassified, and how historical documents preserve the original branch/entity.
5. Define treatment of warehouses, sales offices, pickup points, mobile sales units, and online channels: Branch, Location, Warehouse, or separate dimensions.
6. Define whether branch attribution is mandatory for all documents or optional/required only for selected document types and workflows.

### 36.3 Accounting and operational flows
1. Define which internal transfers between branches require inventory movement, cash transfer, custody handover, or accounting entries, and which are non-financial operational events.
2. Define inter-entity sales/purchases, shared expenses, loans, advances, settlements, due-to/due-from balances, and elimination requirements.
3. Decide whether and when consolidated financial reporting is needed; define currency, period alignment, account mapping, and elimination controls.
4. Define whether branch-level profit/loss is a supported management report and the required allocation rules for shared expenses and central overhead.
5. Define document numbering scopes (entity, branch, type, fiscal year, statutory series) and offline collision-safe issuance.
6. Define branch/entity attribution on document lines and journal dimensions, including transfers, returns, corrections, and imported marketplace events.

### 36.4 Permissions, security, and lifecycle
1. Define organization membership versus explicit Accounting Entity and Branch grants.
2. Define cross-entity accountant, auditor, owner, cashier, and shared-service permissions with least privilege and audit.
3. Define how permission revocation, device loss, and offline cached access are handled.
4. Define archival, retention, export, backup/restore, and data portability when an entity or branch closes or leaves an Organization.
5. Define safe entity migration/restructuring without rewriting historical posted documents or journals.

### 36.5 Iranian legal/accounting validation
1. Research current authoritative rules for legal/business forms, tax identities, branch registration, statutory books, invoice issuer identity, invoice numbering, and branch-level reporting.
2. Validate whether the proposed Accounting Entity abstraction can map to statutory accounting/tax obligations without implying an unsupported legal status.
3. Determine requirements for separate books or tax reporting for branches and multi-location operations.
4. Validate group/consolidated reporting requirements and whether they apply to the product's intended customer segments.

### 36.6 MVP and acceptance scenarios
1. Confirm whether MVP is one Accounting Entity per Organization with multiple optional Branches.
2. Define the smallest branch-level reporting set that delivers value without creating separate branch ledgers.
3. Decide whether multi-entity administration, inter-entity transactions, and consolidation are post-MVP.
4. Create acceptance cases for single shop, multi-branch retailer, wholesaler with warehouse/sales offices, one owner with two legal entities, and one person with multiple business activities.
5. Test invariants: each journal belongs to exactly one Accounting Entity; branch filters reconcile to entity totals; cross-entity activity has explicit two-sided records; organization membership alone does not expose books; branch transfers do not create accidental revenue/expense; historical attribution is preserved.

**Next design sequence:** (a) define the common Sales/Purchasing document model across retail and wholesale; (b) settle branch attribution and numbering requirements; (c) design capability-scoped authorization; (d) validate Iranian legal/tax rules before committing entity/branch constraints.


## 37. Shared Sales and Purchasing Document Model — Open Decisions

**Status:** Design questions arising from SYSTEM_ARCHITECTURE.md §32.37. The common document backbone and ownership boundaries are proposals, not frozen product decisions.

### 37.1. Legal and recognition rules
1. Identify which document types are legally required for each target business type and transaction, including retail receipts, wholesale invoices, supplier invoices, credit notes, and electronic invoices.
2. Determine the legally relevant issuer, issue time, delivery/acceptance evidence, tax point, and accounting recognition trigger for each transaction class.
3. Validate Iran-specific invoice, tax, retention, correction, and electronic-invoicing requirements against current authoritative sources and qualified professional advice before implementation.

### 37.2. Document scope and MVP
1. Select the first-release document set: quotations, sales orders, purchase orders, sales invoices, supplier invoice intake, sales credit notes, purchase returns/adjustments, delivery notes, and goods receipts.
2. Decide whether Accounting needs its own seller-side order workflow or only imports/links operational orders from POS, marketplace, or another order system.
3. Define when a draft/pre-issuance sales record may be created from a PinMarket order and what event authorizes issuance.
4. Decide whether POS receipts and tax invoices are separate document types, linked representations, or jurisdiction-specific outputs.

### 37.3. Header/line dimensions and mixed transactions
1. Decide whether channel/source is document-level only, line-level only, or supports both with explicit validation.
2. Define how mixed-channel or mixed-source documents are represented without losing provenance or creating duplicate recognition.
3. Decide which dimensions are mandatory at header versus line: branch, warehouse, cost center, project, salesperson, delivery destination, and responsible user.
4. Define the treatment of shipping, packaging, service, withholding, discounts, and other charges as lines or document-level adjustments.

### 37.4. Numbering, offline operation, and identity
1. Define document-number scope: Accounting Entity, Branch, document type, fiscal year, statutory series, or a controlled combination.
2. Define collision-safe numbering and temporary/local identifiers for offline document creation and later synchronization.
3. Determine which document types may be issued offline and what legal constraints or deferred-validation states apply.
4. Define party/product/unit identity resolution when a local offline record later matches a centrally known record.

### 37.5. Cross-context lifecycle and evidence
1. Define minimum contracts between Sales/Purchasing, Orders, Inventory, Treasury, and Accounting Core.
2. Specify partial delivery/receipt, quantity tolerance, backorders, substitutions, disputes, and cancellation semantics.
3. Define evidence requirements for delivery confirmation and goods receipt, including who may attest and how corrections are recorded.
4. Specify supplier-invoice authenticity, source, version, validation, and duplicate-detection requirements; buyer accounting must not fabricate a statutory invoice for the supplier.
5. Define links among commercial credit, physical return, refund, chargeback, and accounting reversal.

### 37.6. Shared business capabilities
1. Define the first capability bundles for retail, wholesale, and hybrid businesses without making profile a ledger boundary.
2. Decide whether customer-specific price lists, quantity breaks, credit limits, quotations, and partial fulfillment are MVP or later capabilities.
3. Define purchase source taxonomy separately from sales-channel taxonomy and keep both extensible.

### 37.7. Acceptance scenarios
Validate at minimum: retail cash sale; retail credit sale; wholesale sale with customer-specific price; store purchase from wholesaler; wholesaler purchase from supplier; partial delivery and receipt; hybrid business that buys and sells; marketplace wholesale sale with platform collection and commission; off-platform sale between two platform members; return with separate stock and refund events; offline draft followed by synchronization; and correction of an issued document.

**Next design sequence:** resolve branch/document attribution and numbering after this shared document model, then define capability-scoped authorization and cross-context contracts. Keep legal/tax conclusions blocked pending authoritative research.


## 38. Branch Attribution, Numbering, and Offline Issuance — Open Decisions

**Status:** Questions and recommendations supporting SYSTEM_ARCHITECTURE.md §32.38. No legal numbering rule or branch-specific series is assumed.

### 38.1. Number identity and scope
1. Which document types need an internal display number, a statutory number, both, or neither?
2. For each statutory document type, what is the legally required issuer, series, format, uniqueness scope, and authority-assigned identifier?
3. Is the legal series scoped by legal person/taxpayer, Accounting Entity, branch/location, document type, fiscal year, device, or another statutory concept?
4. Can one legal person have multiple Accounting Entities or branches sharing a statutory series, and under what controls?
5. Which internal business series should be configurable by Accounting Entity, Branch, document type, and fiscal year?
6. Are gaps permitted, and what audit evidence/reason codes are required for cancelled, failed, reserved, or unused numbers?

### 38.2. Issuance lifecycle
1. At what exact state transition is a number consumed: draft approval, issue command, printing, delivery to customer, tax-system submission, or authority acceptance?
2. Do draft/previews consume numbers for any document type?
3. How should a document rejected by the tax authority be represented: still-issued internal document, rejected submission, void/replacement, or another legally prescribed state?
4. Which cancellation, void, replacement, credit-note, and correction procedures apply to each type?
5. How are number series opened, closed, suspended, replaced, and audited across fiscal periods?

### 38.3. Branch attribution and reporting
1. Which branch is the legal/commercial issuer when a central office, branch, warehouse, POS device, and fulfillment location differ?
2. Which document types require branch attribution, and which may be entity-level only?
3. Are branch-specific display or statutory series needed, or is branch attribution/reporting sufficient?
4. Define branch attribution for central purchasing with branch-level receiving, branch-to-branch transfers, returns, and marketplace fulfillment.
5. Determine whether branch changes/closures affect open drafts, reserved ranges, or future numbering policies.

### 38.4. Offline and multi-device behavior
1. Is offline operation limited to draft creation for statutory invoices, or must the product support legally valid offline issuance?
2. Which document types may be issued offline under current law and provider/authority rules?
3. If legal offline issuance is mandatory, are preallocated number blocks or device/branch-specific series legally accepted?
4. Define reservation size, expiry, device binding, secure storage, revocation, lost-device recovery, unused-number accounting, and audit procedures.
5. Define synchronization conflict behavior for duplicate local drafts, stale numbering-policy versions, revoked permissions, and already-issued documents.
6. Decide whether a final business display number can be allocated only after synchronization and how the UI/printout communicates temporary references.

### 38.5. MVP and technical acceptance
1. Confirm initial support for internal IDs, temporary offline references, and authoritative online allocation for final display numbers.
2. Define number format configurability, uniqueness constraints, concurrency controls, and database sequence/gap policy.
3. Test simultaneous issuance by multiple users, branches, and devices; retries; transaction rollback; network timeout after commit; and replay.
4. Test branch reassignment/closure without historical rewrite, entity isolation, series rollover, and correction linkage.
5. Decide which statutory integrations and legally regulated series are required for the first release.

**Research gate:** Iranian statutory invoice/e-invoice rules, taxpayer-system requirements, issuer/branch identification, correction/cancellation rules, and legally permitted offline issuance must be verified from current official sources before the corresponding behavior is implemented or advertised as compliant.

**Next design sequence:** define capability-scoped authorization for document actions and numbering/issuance privileges, then formalize the Sales/Purchasing/Inventory/Treasury/Accounting integration contracts.


## 39. Capability-Scoped Authorization, Approvals, and Issuance — Open Decisions

**Status:** Open design questions supporting SYSTEM_ARCHITECTURE.md §32.39. The authorization model below is proposed; no final role catalogue, approval matrix, self-approval rule, or offline privilege policy is approved.

### 39.1. Permission model and scope
1. Confirm the authorization model: granular action permissions evaluated against user/service identity, resource, Organization, Accounting Entity, Branch, document type, capability, and current state.
2. Decide whether additional scopes are required for warehouse, cost center, project, department, or sensitive data class.
3. Define which data classes require field-level or masked access (for example payroll, bank details, customer personal data, tax identifiers, and confidential commercial terms).
4. Define how organizational roles, specialist assignments, role bundles, and exceptional direct grants combine; specify precedence, deny behavior, inheritance, and conflict resolution.
5. Decide whether any organization-wide owner/administrator permission exists and enumerate its boundaries; avoid implicit access to all books or unrestricted privileged operations.

### 39.2. Action catalogue and lifecycle
1. Define the action matrix for Sales, Purchasing, Treasury, AR/AP, Accounting Core, reporting, and administration: view, create, edit, submit, approve, reject, issue, void, correct, allocate, execute, post, reverse, export, and configure.
2. Define which actions are document-type/state specific and which are separate commands.
3. Confirm that document issuance and journal posting are distinct privileges and determine whether any document class requires coupled or sequenced permissions.
4. Define the permissions needed to view approval history, audit evidence, attachments, and sensitive source data.
5. Decide which actions may be delegated, for how long, with what scope, and whether delegation can be re-delegated.

### 39.3. Approval and separation of duties
1. Define approval thresholds and policy dimensions (document type, amount, currency, entity, branch, risk, and adjustment category).
2. Decide when creator/submitter may also approve, issue, or post; define exceptions for sole proprietors and small businesses.
3. Identify actions requiring dual control or independent approval, such as high-value adjustments, issued-document voids, numbering-policy changes, approval-limit changes, privileged grants, and sensitive payment actions.
4. Define multi-step approval, quorum, substitute approver, escalation, timeout, rejection, resubmission, and concurrent-approval semantics.
5. Decide whether approval limits are based on document gross/net/tax-inclusive value, aggregate exposure, or another measure; define currency conversion and rounding rules.

### 39.4. Issuance and numbering privileges
1. Confirm that final number allocation is inseparable from the authorized issuance command and cannot be invoked as an independently granted end-user action.
2. Define who may open, suspend, close, replace, or reconfigure numbering series and what independent approval is required.
3. Define whether a user may issue after approval if the approval policy or numbering policy changes between approval and issuance; specify version checks and re-approval behavior.
4. Define permissions and evidence for void, cancellation, credit/correction, replacement, and re-issuance.
5. Determine whether any legally regulated document requires a distinct authorized issuer or credential beyond ordinary Accounting application permissions.

### 39.5. Offline grants, revocation, and devices
1. Decide which actions are permitted offline: draft creation/editing, attachment capture, submission, approval, issuance, posting, export, and payment execution.
2. Define offline authorization lease duration, cache contents, device binding, local protection, clock handling, and policy-version behavior.
3. Define revocation propagation and what happens to queued commands created before revocation but received by the server afterward.
4. Decide whether approval can be recorded offline and later accepted, and what evidence is needed to prove the approver's authority at the relevant time.
5. Define lost/stolen device response, local session invalidation, queued-data protection, and recovery without losing legitimate drafts/evidence.
6. Confirm that offline statutory issuance or offline money movement is excluded initially unless validated legal, provider, and security controls support it.

### 39.6. Service identities and integrations
1. Define service-account lifecycle, credential rotation, ownership, expiry, and emergency revocation.
2. Define separate scopes for PinMarket marketplace events, bank/PSP callbacks, tax-authority responses, imports, exports, and synchronization workers.
3. Decide when an external event may trigger a draft, an approval task, an issuance command, or a posting request; specify which actions always require internal authorization.
4. Define provenance validation, signature verification, replay prevention, idempotency, and audit requirements for service-originated commands.

### 39.7. Audit, privacy, and administration
1. Define the minimum immutable authorization-decision evidence and retention period for successful and denied sensitive actions.
2. Define who may view/export audit history and whether audit data requires field-level masking.
3. Define approval and audit requirements for granting/revoking permissions, changing role bundles, editing approval limits, and changing policy versions.
4. Define emergency access/break-glass procedure, time limit, mandatory reason, alerting, and retrospective review.
5. Determine how data subject privacy, payroll confidentiality, banking secrecy, and statutory retention requirements constrain authorization and audit design.

### 39.8. MVP and acceptance tests
1. Select the minimum role templates and granular permissions needed for a sole proprietor, small retail shop, multi-branch retailer, and wholesaler with sales/purchasing staff.
2. Decide which advanced controls (dual approval, amount bands, field-level security, delegation, break-glass, and service-account administration) are MVP versus later.
3. Create authorization tests for cross-entity/branch access, direct API calls, stale/offline grants, concurrent approval and issuance, unauthorized number consumption, service-account overreach, and audit tampering.
4. Define usability and administrative acceptance criteria so small businesses can configure access without understanding a complex enterprise permission engine.

**Research gate:** Review applicable Iranian requirements for authorized invoice issuers, electronic signatures/credentials, tax-system access, retention, payroll/banking privacy, and any regulated approval or payment roles before representing the product as compliant.

**Next design sequence:** after the action catalogue and scope model are reviewed, formalize approval policies and exception handling, then connect authorization decisions to the Sales/Purchasing/Treasury/Accounting Core command contracts and Offline-First synchronization protocol.


## 40. Resolution — Party Management and AR/AP Logical Ownership (2026-11-25)

The former open question in §32.32.1 (whether to establish a dedicated AR/AP logical bounded context) is **resolved: approved**. The product owner delegated high-sensitivity approvals to the architecture collaborator, and the approval was exercised conservatively for logical ownership only.

The following boundaries are now approved and recorded in PRODUCT_DECISIONS.md §18 and SYSTEM_ARCHITECTURE.md §32.40:

- Party Management is a distinct capability for canonical counterparty identity/master data, independent of PinMarket accounts and membership.
- AR/AP is the sole logical owner of organization-scoped financial open items, advances, unapplied balances, allocation/unallocation, aging, and open-item reconciliation.
- Sales/Purchasing own commercial source documents; Treasury owns money movement and execution evidence; Accounting Core owns GL policy and journals.
- The initial topology is a modular monolith with bounded-context separation. Separate services, databases, and a final Django app boundary are not approved.

The earlier §32.32 recommendation is superseded only to the extent that it described the AR/AP bounded-context approval as pending. The remaining questions in §32.32 and this document are still open: canonical Party data schema and merge/deduplication policy, exact owner implementation/module, party roles and organization relationships, AR/AP account dimensions, open-item creation/recognition triggers, opening-balance migration, allocation policies, legal-entity/branch scope, first-release scope, and whether any later deployment split is justified.

**Status:** Logical ownership decision approved; detailed design and technical validation continue. This approval does not approve accounting journal rules, tax/legal treatment, or implementation completion.


## 41. AR/AP Open-Item Lifecycle and Source Contract — Open Decisions (2026-11-25)

SYSTEM_ARCHITECTURE.md §32.41 proposes the initial open-item lifecycle and producer contract. The logical ownership of AR/AP is approved (§40); the detailed lifecycle and contracts remain proposed.

1. **Recognition/eligibility gate:** define the authoritative Sales/Purchasing event and evidence that makes a source fact eligible for an AR/AP open item. Distinguish draft, approval, issue, delivery/acceptance, tax point, accrual, and legal enforceability without assuming they coincide.
2. **Source cardinality:** decide when a source document/line produces one or multiple open items, including installments, partial fulfillment, multiple parties, and currency.
3. **Party and entity scope:** finalize Party role, debtor/creditor identity, Accounting Entity, branch attribution, third-party payer/beneficiary, and cross-entity constraints.
4. **Amount basis:** define gross/net/tax-inclusive basis, discounts, rounding, currency precision, withholding, and typed deductions without fixing a universal journal entry.
5. **Due dates and terms:** define default terms, installments, due-date calculation, grace periods, and historical snapshots.
6. **Corrections and returns:** finalize credit/debit note, return, cancellation, source revision, partial reversal, and post-allocation correction lineage.
7. **Allocation contract:** define eligible movement/credit sources, atomicity, ordering, unallocation, over/under payment, advances, unapplied balances, and exception approvals.
8. **Idempotency and concurrency:** finalize producer event identity, source revision ordering, retry outcomes, lock ordering, stale conflicts, and outbox atomicity.
9. **Offline operation:** decide which manual open-item proposals and provisional allocations are permitted offline, local authorization lease, server acceptance, multi-device conflict, and recovery behavior.
10. **Subledger-to-GL contract:** define posting-relevant event identity, control-account dimensions, reconciliation timing, late/rejected posting, and close-period handling.
11. **Audit/privacy/retention:** define minimum source snapshots, attachment references, access scopes, retention, and marketplace data minimization.
12. **First-release scope:** choose manual and automated source paths for standalone retail and wholesale use without requiring PinMarket, bank, or PSP connectivity.

**Status:** Proposed / Open / Research required. No recognition trigger, tax rule, final account mapping, or journal entry is approved by this section.


## 42. Producer and Allocation Contracts — Open Decisions (2026-11-25)

SYSTEM_ARCHITECTURE.md §32.42 proposes the Sales/Purchasing/Treasury producer boundaries, marketplace adapter boundary, common event envelope, Allocatable Source model, and AllocateOpenItems command. These remain proposals.

1. **Sales eligibility contract:** define source document states, fulfillment evidence, debtor identity, sales-channel attribution, installments/partial fulfillment, and recognition approval before AR/AP acceptance.
2. **Purchasing eligibility contract:** define supplier invoice, receipt/acceptance, GRNI/accrual, debit note, return, and matching events without conflating purchase order, goods receipt, invoice, and payment.
3. **Treasury confirmed movement contract:** finalize method-specific evidence, unknown outcomes, returns/reversals, date semantics, counterparty identification, and movement availability.
4. **PinMarket adapter:** define versioned order/fulfillment/commission/settlement facts, deduplication, minimum-necessary data, and separation between seller books and PinMarket's own books.
5. **Allocatable Source model:** decide how confirmed movements, customer/supplier advances, credit notes, unidentified receipts/debits, and suspense balances become eligible sources.
6. **Allocation command atomicity:** confirm all-or-nothing default versus explicit partial mode, multi-target limits, idempotency payload binding, deterministic locks, and durable outcomes.
7. **Party and third-party authority:** define payer/debtor and beneficiary/creditor distinctions, cross-party allocation permission, evidence, and approval.
8. **Currency and rounding:** determine whether initial release is same-currency only and define future FX rate source, direction, timing, precision, rounding, and realized difference treatment.
9. **Unallocation/reversal:** define permissions, reason codes, closed-period behavior, provider/bank returns, and Accounting Core compensating-event contract.
10. **Offline allocation:** define provisional intents, local authorization lease, conflict UX, multi-device races, and whether any constrained offline finalization is ever permissible.
11. **GL effect:** determine which allocation events are GL-neutral and which require control-account reclassification, without allowing AR/AP to own journals.
12. **First-release contract scope:** select manual-first and integration-first source types for standalone retail/wholesale operation.

**Status:** Proposed / Open / Research required. No final FX policy, journal treatment, tax rule, or marketplace legal classification is approved.


## 43. Allocation Ledger and Subledger-to-GL Boundary — Open Decisions (2026-11-25)

SYSTEM_ARCHITECTURE.md §32.43 proposes an append-only allocation ledger, balance equations, source compatibility, concurrency controls, separation of operational open items from GL-recognized balances, and three reconciliation layers. These are not approved implementation or accounting policies.

1. **Allocation ledger schema:** choose row/batch/reversal identities, partial reversal semantics, effective dating, immutable audit fields, and projection rebuild strategy.
2. **Balance representation:** choose decimal versus integer-minor-unit storage per currency, precision metadata, rounding boundaries, and treatment of fractional amounts where legally permitted.
3. **Allocatable source taxonomy:** finalize which Treasury movements, advances, credit notes, supplier credits, unidentified/suspense items, and other balances may act as sources and their confirmation gates.
4. **Compatibility rules:** define debtor/creditor roles, third-party payer/beneficiary authority, entity/branch scope, cross-entity restrictions, and permitted netting.
5. **Concurrency enforcement:** determine database constraints/triggers, lock key/order, isolation level, retry strategy, and durable rejected-command outcomes.
6. **Operational versus GL status:** decide whether AR/AP tracks operational claims before GL recognition and correlate policy eligibility, journal posting, reversal, and correction.
7. **Recognition decision ownership:** decide whether Sales/Purchasing, Accounting Core, or a shared policy capability emits the final recognition/eligibility decision; prevent event order from causing duplicate journals.
8. **Accounting event contract:** finalize OpenItemAccepted, JournalPosted, allocation, reclassification, reversal, and reconciliation event identities and payloads.
9. **Three reconciliation layers:** define ownership, frequency, tolerances, exception aging, close procedures, and evidence for operational subledger, GL control, and Treasury settlement reconciliation.
10. **Temporal and closed-period behavior:** define effective/value/recorded/posting dates, late evidence, period close, backdated allocations, and return/dishonour handling.
11. **First-release scope:** determine mandatory allocation types, reversals, reports, and reconciliation controls for standalone small businesses and wholesalers.

**Status:** Proposed / Open / Research required. No final journal-entry, control-account, statutory, or legal policy is approved here.


## 44. Recognition Authority and Cross-Domain Event Ordering — Open Decisions (2026-11-25)

SYSTEM_ARCHITECTURE.md §32.44 recommends Sales/Purchasing as commercial source owners, AR/AP as operational open-item owner, and Accounting Core as final GL recognition/journal authority. This is a proposal pending product/architecture review; it does not decide recognition timing or accounting policy.

1. **Recognition authority:** approve or revise the recommendation that Accounting Core owns final GL recognition eligibility and posting, while source domains own commercial facts and AR/AP owns operational open items.
2. **Operational open-item gate:** define when a commercial obligation is sufficiently established for AR/AP acceptance independently of GL recognition; identify required evidence and exception handling.
3. **Dual-consumer event choreography:** decide whether source outbox events are independently consumed by AR/AP and Accounting Core or routed through a versioned integration/policy boundary; define correlation and recovery.
4. **Recognition obligation identity:** define unique source-purpose identity across revisions, partial recognition, installments, partial fulfillment, accrual, and reversals so duplicate routes cannot double-post.
5. **Event ordering:** define revision cursors, supersession, out-of-order correction quarantine, missing-event recovery, and consumer replay semantics.
6. **Policy versioning:** decide prospective policy changes, controlled historical re-evaluation, audit evidence, and whether any retroactive reposting is legally/operationally permitted.
7. **Reporting:** define operational open-item statements versus GL-recognized balances and how pending/unrecognized/timing-difference amounts are labelled.
8. **Outbox/inbox implementation:** choose local transaction guarantees, retention, poison-event quarantine, replay authorization, monitoring, and recovery operations.

**Status:** Proposed / Open / Research required. No revenue/expense recognition timing, tax point, journal, or account mapping is approved.


## 45. Operational Open-Item Acceptance Gate — Open Decisions (2026-11-25)

SYSTEM_ARCHITECTURE.md §32.45 proposes a source-specific evidence gate for AR/AP operational acceptance, independent Accounting Core evaluation, partial fulfillment/installment controls, durable outcomes, and correction semantics.

1. **Source-kind policies:** approve minimum evidence and eligible source states for direct sales, PinMarket sales, wholesale sales, purchases, supplier credits/returns, customer returns/credits, advances, and unidentified Treasury movements.
2. **Party resolution:** decide whether an unresolved Party may create a held provisional operational record, and which operations/statements are restricted until identity is resolved.
3. **Amount basis:** define source amount components, discount/charge treatment, tax component provenance, rounding and line-level allocation; AR/AP must not infer tax or GL treatment.
4. **Fulfillment and installments:** choose whether first release supports partial fulfillment, installment schedules, split obligations, and cumulative line/portion identities; define amendment/supersession rules.
5. **Accepted-with-hold:** decide exposure, aging, allocation, collection, statement, and reporting behavior while an item is held.
6. **Accounting Core independent consumption:** define how it records a source-level recognition obligation before/after AR/AP acceptance and how later Open Item correlation works without duplicate journals.
7. **Source revision taxonomy:** finalize informational, additive, correction, credit/debit, return, cancellation, and supersession semantics.
8. **Evidence provenance:** define authentication, hashes, retention, access controls, and minimum evidence by channel and source kind.
9. **Offline submissions:** define provisional local states, evidence capture, authorization revocation, sync conflict, and whether any source kind may be accepted locally.
10. **Legal and statutory research:** verify Iranian commercial, tax invoice, e-invoice, return, and sector-specific evidence requirements against current authoritative sources before making legal sufficiency claims.

**Status:** Proposed / Open / Research required. This section does not approve recognition timing, journal mapping, tax treatment, or legal validity.


## 46. Recognition Obligation Identity and Revision Ordering — Open Decisions (2026-11-25)

SYSTEM_ARCHITECTURE.md §32.46 proposes Source Identity, Recognition Obligation ID, Recognition Unit ID, stable purpose codes, per-source revision cursors, and unique posting effects with linked correction lineage.

1. **Purpose taxonomy:** define the controlled recognition-purpose registry and distinguish genuinely separate economic effects from duplicate routes.
2. **Business key authority:** decide which producer supplies stable line, fulfillment, installment, accrual, fee, and correction unit keys and how keys survive source revisions.
3. **Obligation cardinality:** determine when one source produces one or multiple obligations and whether an obligation can span multiple source documents under an approved policy.
4. **Partial recognition:** define unit granularity for partial delivery, installment schedules, recurring services, staged purchasing/receipt, and accruals.
5. **Revision protocol:** define monotonic revision/sequence guarantees, gap recovery, supersession, late events, and source deletion/cancellation prohibition.
6. **Duplicate-route convergence:** define how Sales, marketplace adapter, AR/AP, manual commands, and other producers resolve the same canonical obligation/unit identity.
7. **Posting uniqueness:** choose database uniqueness and serialization strategy for one active posting effect per unit/purpose while allowing explicit adjustments and reversals.
8. **Policy changes and re-evaluation:** define policy versioning, controlled re-evaluation, historical impact, authorization, and closed-period treatment.
9. **First-release scope:** choose whether first release supports only whole-document units or also partial fulfillment/installments and linked correction units.

**Status:** Proposed / Open / Research required. No journal composition, recognition timing, tax point, or account mapping is approved.


## 47. Supplier Purchase-to-Pay Scenario — Open Decisions (2026-11-25)

SYSTEM_ARCHITECTURE.md §32.47 documents the proposed end-to-end flow from purchase intent and receipt through supplier claim, AR/AP acceptance, independent Accounting Core evaluation, payment approval/execution, confirmed movement, allocation, settlement journal, and reconciliation.

1. **Purchase recognition policy:** define evidence and timing by goods, services, freight, deposits, goods in transit, consignment, and other purchase categories; coordinate with Inventory valuation and applicable law.
2. **Receipt/claim matching:** decide where three-way matching applies, who owns match status, partial acceptance, quantity/price tolerances, dispute holds, and override approvals.
3. **Receipt without invoice:** determine whether/when an accrual or receipt-not-invoiced obligation is required, its owner, source identity, reversal/matching rules, and GL treatment.
4. **Invoice before receipt:** define permitted categories and whether the source becomes a held claim, prepayment, or other operational record.
5. **AP acceptance and posting order:** specify whether GL recognition may precede/follow AP acceptance for each source category and how correlation/read models behave.
6. **Payment discharge evidence:** define method-specific triggers for cash, domestic transfer, cheque, provider payment, and third-party beneficiary.
7. **Direct settlement vs transit:** decide when confirmed source-bank debit settles AP directly and when payment-in-transit/clearing is necessary; prevent both patterns from posting for one movement.
8. **Payment allocation:** define first-release partial/many-to-many allocation, ordering, tolerance, discounts, withholding, residuals, and overpayment/advance treatment.
9. **Unknown execution outcome:** define query/reconciliation protocol, timeout, retry authorization, and duplicate-payment prevention for each payment rail.
10. **Third-party beneficiary:** define evidence and authorization for discharge when payee differs from creditor, including related-party and cross-entity cases.
11. **Returns and recovery:** define bank recall/return, provider reversal, supplier refund, credit note, and reallocation/reopening behavior.
12. **Offline scope:** decide whether offline cash disbursement is supported in first release, required custody evidence, approval limits, and sync conflict handling.
13. **Reconciliation and close:** define bank-to-Treasury, payment-to-AP, AP-to-GL, and Purchasing/Inventory-to-obligation reports and closure tolerances.
14. **Iran statutory research:** verify current authoritative rules for invoice, tax, cheque/Sayad, banking, withholding, and evidence retention before implementing legal behavior.
15. **MVP scope:** select manual-first supplier claim, payable, cash/bank payment, partial allocation, and reconciliation without requiring live bank or marketplace integrations.

**Status:** Proposed / Open / Research required. No statutory conclusion, recognition timing, account mapping, or mandatory journal template is approved.
---
## 48. Supplier Advance Paid Before Invoice — Open Decisions (2026-11-25)

SYSTEM_ARCHITECTURE.md §32.48 proposes a separate supplier-advance lifecycle spanning authorization, Treasury confirmation, AR/AP operational advance, later supplier claim/payable, append-only application, refund/return, Offline-First behavior, and reconciliation. It is a proposal, not approved accounting or legal policy.

1. **Eligibility/source types:** determine which contractual forms, methods, suppliers, and evidence permit an operational advance; distinguish refundable deposits, milestones, retainers, and other prepayments.
2. **Authorization:** define limits, approver separation, self-approval restrictions, beneficiary-change controls, emergency handling, and evidence retention.
3. **Treasury confirmation:** define method-specific evidence before a payment becomes confirmed and an advance becomes available.
4. **Advance recognition/measurement:** determine GL representation, timing, classification, recoverability, and applicable framework.
5. **Invoice/receipt matching:** define Purchasing/Inventory/service evidence, tolerances, invoice-before/after-receipt, and disputed-claim application gates.
6. **AR/AP taxonomy:** finalize advance, ordinary payable, supplier credit, deposit, unidentified payment, and unapplied balance types and ageing.
7. **Application:** define compatibility, partial/many-to-many allocation, atomicity, priority, holds, due dates, unapplication, and reversal.
8. **Residuals:** define future-invoice carry-forward, refund deadlines, write-off authority, and closure.
9. **Refund/return/recall:** define incoming evidence, post-application recovery, supplier disputes, and closed-period treatment.
10. **Unknown outcome/retry:** define provider idempotency, reference lookup, retry safety, escalation, and duplicate detection.
11. **Third-party payer/beneficiary:** define authority and evidence where payer or beneficiary differs from supplier.
12. **FX:** decide currency restrictions, rate source/date, measurement, realized/unrealized FX, rounding, and reversal.
13. **Journal/control effects:** select among direct advance recognition, clearing/transit, and application-neutral/control-reclassification alternatives without duplicate effects.
14. **Offline scope:** define provisional steps, authorization lease, beneficiary restrictions, conflict UX, and multi-device concurrency.
15. **Reconciliation/close:** define ownership, frequency, tolerances, ageing, and close controls for Treasury, advance, AP, and GL.
16. **Iranian statutory/tax research:** verify current official rules for supplier prepayments, invoice/e-invoice timing, VAT/tax credit, withholding, cheque/Sayad, bank evidence, retention, and supporting documents.
17. **MVP:** decide whether initial release supports cash/bank, cheque, FX, third-party payment, and automated integrations or starts with a narrower workflow.

**Status:** Proposed / Open / Research required. No final advance journal, account mapping, tax/FX rule, statutory conclusion, or automatic application policy is approved.


---
## 49. Issued Cheques and Bank Transfers — Open Decisions (2026-11-25)

SYSTEM_ARCHITECTURE.md §32.49 proposes separate cheque-instrument and bank-transfer lifecycles, with distinct Treasury movement, beneficiary/discharge evidence, AR/AP allocation, Accounting Core recognition, and reconciliation. This is not a legal or accounting-policy conclusion.

1. Cheque issue/delivery effect: determine AP status, outstanding-instrument treatment, and any GL reclassification.
2. Cheque validity: verify issue, post-date, maturity, presentation, expiry/staleness, stop, return, re-presentation, replacement, and lost/stolen rules.
3. Iranian cheque/Sayad: research authoritative legal/banking requirements for registration, endorsement, beneficiary validation, evidence, and non-compliance.
4. Cheque settlement evidence: define bank/clearing evidence sufficient to confirm payment and handle partial/returned/corrected records.
5. Transfer confirmation/discharge: distinguish submission, bank acceptance, source debit, destination credit, beneficiary receipt, finality, and creditor discharge.
6. Direct settlement vs transit: determine when source debit settles AP and when payment-in-transit/clearing is required; prohibit both for one movement.
7. Unknown outcome/retry: define bank/provider lookup, idempotency, timeout, duplicate detection, escalation, and safe retry.
8. Third-party beneficiary: define authority and evidence before payment can discharge the named creditor.
9. Fees/FX/value dates: define charge ownership, reconciliation, rate source/date, rounding, and booking/value dates.
10. Batch transfers: decide partial batch success, per-beneficiary identity, batch reversal, and statement matching.
11. AR/AP allocation: decide whether outstanding cheque is an eligible source, partial/many-to-many scope, and reversal.
12. Returns/recalls: define returned cheque/transfer, stop confirmation, recall versus returned funds, re-presentation, replacement, and post-close recovery.
13. Offline/security: define cheque stationery numbering, offline grants, maker-checker, bank-data access, manual confirmation, and conflict handling.
14. Reconciliation/close: define ownership, frequency, tolerances, ageing, and closure gates across instrument register, bank, Treasury, AP, and GL.
15. MVP: decide whether manual cheque register and manual transfer reconciliation precede bank API integration.

**Status:** Proposed / Open / Research required. No final legal cheque rule, AP discharge trigger, journal template, account mapping, bank-finality rule, or automatic reconciliation policy is approved.


## 50. POS/PSP collection, settlement, refund, chargeback, and marketplace gross-to-net decisions

**Status:** Proposed / Open / Research required. SYSTEM_ARCHITECTURE.md §32.50 is a provisional domain model, not final accounting, legal, tax, acquiring, or provider-specific policy.

1. **MVP channels:** choose first supported channels (manual POS terminal register, online PSP, wallet, aggregator) and whether manual settlement import precedes direct API integration.
2. **Provider capability registry:** define per-provider support for authorization, partial/multiple capture, void, partial refund, idempotency, event IDs/sequences, signed webhooks, lookup, settlement reports, reserve, chargeback, split payout, and payout tracking.
3. **Merchant/seller of record:** establish legal and contractual role for PinMarket, each seller, aggregator, and PSP per flow; do not infer it from a master merchant account.
4. **Marketplace custody:** determine whether platform legally holds/controls seller funds and applicable segregation/custody constraints.
5. **Revenue recognition:** define fulfilment, acceptance, cancellation, delivery, digital service, partial fulfilment, and return triggers per commercial model.
6. **Gross vs net presentation:** determine principal/agent analysis and platform/seller presentation under applicable standards and contracts.
7. **Fee responsibility:** define seller/platform/customer allocation for PSP, acquirer, terminal, payout, refund, chargeback, FX, and bank fees; define fee tax evidence.
8. **Settlement arithmetic:** normalize provider signs, precision, rounding, timezone, cut-off, settlement cycle, business days, and value dates.
9. **Authorization/capture:** decide manual/automatic capture, deadlines, partial/multiple capture, incremental authorization, reversal, and expiry.
10. **Unknown outcome/retry:** define lookup precedence, idempotency retention, retry windows, escalation, and safe handling where provider lookup is unavailable.
11. **Webhook security:** choose signature algorithms, raw-body verification, timestamp tolerance, key rotation, dedupe keys, replay retention, secret storage, and incident response per provider.
12. **POS offline policy:** define terminal/acquirer evidence levels for offline approval, store-and-forward, batch close, late decline, floor limits, device trust, and refund permissions.
13. **Refund policy:** define authorizer, funding source, partial/multiple refunds, pre-capture cancellation, SLA, failed/unknown outcomes, and cross-period treatment.
14. **Chargebacks:** define deadlines, evidence ownership, seller/platform liability, representment, provisional debit, fee, win/loss, recovery, and post-payout recourse.
15. **Reserves:** define rolling/fixed reserve, percentage/cap, hold duration, release, forfeiture, negative balances, and whether reserve belongs to seller or platform.
16. **Payout topology:** define direct seller payout, master-account payout, split payout, multiple batches per payout, one batch across payouts, destination verification, and failed/returned payout.
17. **Seller allocation:** define per-order/per-seller keys, rounding residuals, cancellations, shared delivery/discounts, tax components, multi-seller baskets, and contract revisions.
18. **Third-party beneficiary:** define whether seller may nominate another beneficiary, mandate/evidence, and whether payment discharges seller payable.
19. **AR/AP model:** decide whether provider receivable, seller payable, platform commission receivable, chargeback receivable, and reserve are separate open-item types and how allocation/reversal works.
20. **Accounting Core:** define recognition obligations/units for sale, commission, PSP fee, refund, chargeback, reserve, payout, fee tax, and FX; choose account mapping and direct-vs-clearing only after evidence review.
21. **Tax/e-invoice:** research current Iranian VAT, e-invoice, commission invoicing, PSP fee invoice, refund/credit note, withholding, and reporting from authoritative sources.
22. **Provider/bank finality:** determine what provider report, payout status, bank statement, and beneficiary credit each proves; define discharge and close gates.
23. **Reconciliation ownership:** assign owner, frequency, tolerance, exception SLA, write-off authority, close gate, and retention for all seven layers in §32.50.10.
24. **Security/compliance:** determine PCI scope, tokenization, prohibited card-data handling, data residency, retention, privacy, access, merchant credential segregation, and incident procedures with qualified review.
25. **Offline authorization:** define signed lease contents, limits, expiry, revocation, device enrollment, maker-checker, and online-only high-risk actions.
26. **Multi-currency/FX:** define provider settlement currency, conversion source/time, rounding, spread/fee, value date, FX treatment, and seller contract currency.
27. **Manual adjustments:** define reason codes, evidence, approval thresholds, dual control, immutable correction lineage, and reconciliation effects.
28. **Retention/export:** define retention for provider events, settlement files, bank statements, dispute evidence, and seller reports under law/privacy.
29. **MVP acceptance:** decide which reconciliation layers are automated or manual with dual approval, and release blockers (duplicate prevention, unknown outcomes, seller segregation, audit, recovery).
30. **Cross-entity reporting:** define what PinMarket may see (aggregate status and contractual seller payout facts) versus what remains private to each seller's Accounting workspace.

No decision above is closed by this proposal. No legal classification, tax rate, journal template, account code, revenue timing, provider finality, or seller discharge trigger is approved.


## 51. Provider-neutral payment contracts and reconciliation MVP

**Status:** Proposed / Open / Research required. §32.51 is an implementation-facing architecture proposal; it does not close provider, legal, tax, accounting, or payment-custody questions.

1. Contract versioning and compatibility rules for intent, attempt, event, settlement batch, payout, and reconciliation contracts.
2. Authoritative provider identifiers and versioned fallback fingerprints for canonical identity.
3. Unknown-outcome lookup precedence, idempotency-key retention, escalation, and manual resolution when lookup is unavailable.
4. First settlement-file formats, checksum/storage, parser versioning, correction-file semantics, and import approval.
5. Currency-specific rounding/tolerance and when exact identity is mandatory.
6. Provider decomposition of fee, fee tax, reserve, refund, chargeback, and other deductions.
7. Supported one-to-many and many-to-one batch/payout relationships and evidence requirements.
8. Authoritative bank statement fields and when provider payout evidence is sufficient or insufficient.
9. Manual adjustment reason codes, approval thresholds, dual control, close effects, and retention.
10. Exception ownership, severity, escalation, aging, and close-blocking rules.
11. Provider capability registry schema and lifecycle for capability/adapter changes.
12. First real POS/PSP pilot selection only after capability, security, legal, and custody assessment.
13. PCI scope, tokenization, prohibited data handling, retention, privacy, and credential segregation.
14. Current Iranian PSP/acquirer, merchant identity, payment evidence, tax/e-invoice, refund, chargeback, and retention requirements.
15. PinMarket merchant-of-record/custody role, split payout, seller allocation, and discharge rules.
16. MVP release boundary: no direct money movement execution, no automatic journal posting from settlement import, and no automatic seller discharge.

No decision above is closed by this proposal.


## 52. Provider capability registry and provider-neutral persistence model

**Status:** Proposed / Open / Research required. §32.52 defines conceptual persistence boundaries and invariants; it does not freeze database technology, provider, legal/tax/accounting policy, or direct money-movement capability.

1. Provider Account identity scope: organization, Accounting Entity/legal entity, provider merchant account, environment, and external merchant identifiers.
2. Capability registry representation: capability codes, semantic versioning, supported/unsupported/conditional/unknown status, limits, evidence requirements, and effective dates.
3. Capability verification authority, evidence quality, verification cadence, expiry, deprecation, and downgrade handling.
4. Adapter version compatibility with provider-neutral contract versions and historical replay semantics.
5. Exact persistence aggregates/tables for intents, attempts, transactions, provider events, settlement batches, payouts, reconciliation, evidence, audit, outbox, and offline sync metadata.
6. Payment Transaction definition and rules for correlating multiple attempts to one provider/economic transaction.
7. Settlement component model and treatment of fee tax, reserves, refunds, chargebacks, adjustments, rounding, and currency tolerance.
8. Payout<->batch many-to-many allocation schema and evidence requirements.
9. Immutable evidence storage, retention, prohibited payment-data filtering, encryption, export, and backup policy.
10. Reconciliation projection/rebuild strategy, correction lineage, and versioned rule execution.
11. Offline persistence scope, sync identity, revision ordering, conflict policy, credential handling, and sensitive-data restrictions.
12. Persistence-level uniqueness/foreign-key/check constraints and which invariants must be database-enforced.
13. Provider event ordering/sequence gaps and when canonical lookup is mandatory before projection.
14. Capability downgrade handling for already-created intents/attempts and in-flight operations.
15. First provider pilot selection only after capability, security, legal, tax, custody, and payment-data assessment.
16. Whether any persistence technology or deployment topology should be frozen before implementation; current proposal remains technology-neutral.

No decision above is closed by this proposal.

## 53. Capability lifecycle and implementation persistence decisions

**Status:** Proposed / Open / Research required. §32.53 narrows the implementation architecture but does not close these decisions.

1. Exact aggregate-to-table mapping and transaction boundaries.
2. Database technology and constraint capabilities.
3. Capability verification authority, evidence hierarchy, confidence classification, and review cadence.
4. Exact capability taxonomy and semantic versioning policy.
5. Capability expiry/downgrade behavior for each operation class.
6. Provider adapter compatibility-test requirements and activation gate.
7. Provider event sequence-gap and canonical-lookup policy.
8. Exact replay/rebuild storage and projection-version strategy.
9. Offline sync envelope format, authentication context, and conflict-resolution policy.
10. Exact retention/encryption/redaction policy for Evidence Artifacts.
11. Exact allocation tolerance/rounding policy by currency and provider.
12. Reconciliation closure authority and exception policy.
13. Which invariants require database enforcement versus domain-service enforcement.
14. First provider pilot and its provider-specific capability evidence.
15. Provider-specific legal, tax, payment-data, custody, and regulatory requirements.
16. Production deployment topology and scaling strategy.


## 54. Capability verification evidence model — open decisions

**Status:** Proposed / Open / Research required. See SYSTEM_ARCHITECTURE.md §32.54. No provider capability is verified merely by this proposal.

1. Final evidence authority hierarchy and treatment of provider documentation versus authenticated behavior, sandbox tests, production observations, and settlement/bank evidence.
2. Evidence quality rubric and whether a numeric confidence score is useful or would create false precision.
3. Capability-specific review cadence, expiry, grace period, and emergency downgrade triggers.
4. Capability taxonomy, semantic versioning, conditions, limits, and distinction between unsupported, unknown, unverified, and conditionally verified.
5. Exact identity/scope of assertions across provider, merchant account, legal entity, environment, adapter, contract, and capability profile.
6. Negative-evidence capture and resolution when provider documentation conflicts with observed behavior.
7. CapabilityAssertion, EvidenceArtifact, and TestRun persistence mapping and append-only constraints.
8. Evidence provenance, checksum, signing, storage reference, encryption, retention, export, and redaction policy.
9. Who may verify, approve, override, suspend, or reinstate a capability; whether high-risk capabilities require dual control.
10. Production controlled-observation authorization and limits.
11. Adapter activation, partial suspension, emergency disablement, and reactivation authority.
12. Capability change notification ingestion and re-verification workflow.
13. Historical operation handling after capability expiry/downgrade.
14. Evidence quality requirements for settlement, payout, and bank-finality claims.
15. Capability profile snapshot and compatibility policy for historical replay.
16. Provider pilot selection criteria after neutral contract/security readiness.

No capability is enabled and no provider is selected by this section.

## 55. Executable provider-neutral contract-test specification — open decisions

**Status:** Proposed / Open / Research required. See SYSTEM_ARCHITECTURE.md §32.55. No tests are claimed to have been implemented or executed.

1. Exact test-case schema, immutable versioning, naming taxonomy, and ownership.
2. Canonical fixture framework and whether fixtures are code-defined, serialized artifacts, or both.
3. Provider simulator/mock fidelity and mandatory boundary between simulator tests and real sandbox verification.
4. PASS/FAIL/BLOCKED/NOT_APPLICABLE/INCONCLUSIVE classification and review authority.
5. Severity/blocker catalogue and which blockers disable an operation versus the whole adapter.
6. Test-run/result persistence, evidence references, checksums, retention, and replay model.
7. Contract compatibility policy across test, adapter, capability profile, and schema versions.
8. Security test keys, webhook signature algorithms, replay windows, and rotation test policy per provider.
9. Production controlled-test approval, transaction limits, reversibility, and customer-impact safeguards.
10. Currency-specific precision, rounding, tolerance, and test-vector authority.
11. Settlement-file golden fixtures, licensing/privacy constraints, and anonymization requirements.
12. Multi-tenant/entity/environment test coverage and required isolation proof.
13. CI execution topology, database services, parallelization, deterministic clocks, and flake policy.
14. Test coverage reporting and policy for untested/unknown optional capabilities.
15. Adapter activation approver, emergency disable authority, and evidence needed for reactivation.
16. Provider pilot selection gate and scorecard weighting.

No provider-specific contract, legal/tax policy, or production release is approved here.

## 56. Provider-neutral schema, aggregate, and persistence fixtures — open decisions

**Status:** Proposed / Open / Research required. See SYSTEM_ARCHITECTURE.md §32.56. This section defines test-design questions, not an implementation or database selection.

1. Database engine and version for authoritative constraint, transaction, isolation, and row-lock tests.
2. Exact aggregate-to-table mapping, foreign-key ownership, cascade/restrict behavior, and transaction boundaries.
3. Canonical fixture pack serialization, versioning, deterministic ID strategy, and fixture ownership.
4. Test framework/fixture factory choice and how contract fixtures are shared across pure, persistence, and end-to-end layers.
5. Required database schema introspection versus behavioral constraint testing; stable constraint naming policy if needed.
6. Immutable evidence enforcement: application-only, database triggers/permissions, or layered enforcement according to threat model.
7. Tenant/entity/provider-account/environment isolation strategy and required negative tests.
8. Concurrency harness design, barriers, process/connection count, isolation level, deadlock detection, and retry assertions.
9. Migration baseline policy, supported upgrade paths, rollback/recovery expectations, and resumable backfill rules.
10. Test database lifecycle, ephemeral database provisioning, cleanup, and prevention of cross-test contamination.
11. Synthetic signing keys and secret handling for event fixtures; prohibited payment-data scanning in fixtures, logs, and artifacts.
12. Test manifest format, artifact retention, CI evidence storage, and reproducibility guarantees.
13. Which aggregate/domain invariants are database-enforced versus service-enforced and how that boundary is reviewed.
14. Required database-engine parity between developer, CI, and production environments.
15. Schema/aggregate blocker catalogue and release-gate authority.
16. Whether any local embedded database may be used for fast tests while all authoritative constraint/concurrency tests run on the production-intended engine.

No database, ORM, provider, CI vendor, or deployment topology is selected by this section.


## 57. Persistence baseline and database decision — open decisions

**Status:** Open / evidence required. See SYSTEM_ARCHITECTURE.md §32.57. This section intentionally does not select a database or ORM.

1. Authoritative server database engine and exact supported version; evaluate PostgreSQL and any credible alternatives against the financial hard gates.
2. Local/offline embedded storage engine and version; assess SQLite as a candidate without assuming it is selected.
3. Local at-rest encryption design, key ownership, key derivation/storage, rotation, recovery, and lost-device response.
4. Whether local and server schemas share a canonical model, generated contract, or explicitly versioned mappings.
5. ORM, migration framework, schema ownership, and policy for database-specific constraints/triggers.
6. Exact transaction boundaries for each aggregate command, including audit and outbox atomicity.
7. Isolation level, lock strategy, deterministic lock ordering, deadlock handling, serialization retry, and idempotency serialization.
8. Tenant/Organization/Accounting Entity isolation enforcement and any database-level defense-in-depth mechanism.
9. Evidence immutability enforcement and privileged maintenance/migration access controls.
10. Server backup, point-in-time recovery, restore testing, retention, RPO/RTO, and operational owner.
11. Local backup/export, multi-device recovery, corruption recovery, disk-full and crash behavior.
12. Local multi-process and background-sync concurrency behavior.
13. Data residency, hosting, deployment portability, licensing, total cost, and operational skill requirements.
14. Expected workload/data volume and representative benchmark/test dataset.
15. Proof-spike scope, implementation owner, acceptance thresholds, and evidence publication format.
16. Whether any bounded context requires a separate physical database later; no separation is presumed now.
17. Schema compatibility and upgrade policy for intermittently connected clients that may remain offline across multiple releases.
18. Final persistence baseline approval authority and whether approval requires an explicit product decision entry.

No database, ORM, migration tool, local encryption technology, deployment topology, or production schema is approved by this section.


## 58. Persistence proof-of-capability plan — open decisions

**Status:** Open / execution planning required. See SYSTEM_ARCHITECTURE.md §32.58. The test plan is defined, but no candidate has been tested or approved.

1. Server-side candidate shortlist and exact supported engine/version for each candidate.
2. Local/offline candidate shortlist and exact supported engine/version; confirm whether SQLite remains a candidate after encryption and recovery review.
3. Test harness language/framework, repository location, automation, and immutable run-manifest format.
4. Test environment hardware, operating system, filesystem, durability configuration, and reproducibility controls.
5. Representative data volumes, transaction mix, concurrency levels, event bursts, offline backlog, and settlement-file sizes.
6. Product SLOs and acceptance thresholds for latency, throughput, backup/restore, migration, recovery, and resource use.
7. Financial command fixtures for idempotency, allocation/refund capacity, journal/audit/outbox atomicity, and lock contention.
8. Threat model for local financial data, shared devices, lost/stolen devices, platform key storage, key rotation, recovery, and revocation.
9. Backup policy, retention, point-in-time recovery requirements, RPO/RTO, restore frequency, and accountable operator.
10. Failure-injection tooling and safe procedures for process kill, disk-full, corruption, interrupted migration, and restore.
11. Independent reviewer/approver for financial correctness, security, operational recovery, and final candidate decision.
12. Hard-gate classification per test and bounded mitigation criteria for conditional acceptance.
13. Data anonymization and prohibition of real cardholder secrets or production credentials in fixtures/logs/artifacts.
14. Cost model: licensing, hosting, storage, backup, observability, operations, support, and migration.
15. Policy for candidate rejection, retest after version/configuration changes, and preservation of historical evidence.
16. Whether separate server/local engines are accepted and how canonical contracts/schema mappings remain compatible.

No database, local encryption product, ORM, provider, or production deployment topology is approved by this section.


## 59. Workload profiles, capacity, and performance objectives — open decisions

**Status:** Open / measurement and product input required. See SYSTEM_ARCHITECTURE.md §32.59. Archetypes are test shapes, not market statistics or committed service limits.

1. W1/W2/W3 profile parameter values: organization/entity/branch counts, users, concurrent sessions, documents, lines, parties, open items, and daily operations.
2. Merchant research sources and method for collecting representative workload data without exposing confidential financial/customer information.
3. Business-cycle model: operating hours, busy days, month/year close, seasonal peaks, correlated bursts, and regional calendar assumptions.
4. Provisional interactive latency objectives (p50/p95/p99) by command/read class and measurement boundary.
5. Throughput, event-ingestion, queue-age, projection-lag, settlement-import, reconciliation, and sync-backlog objectives.
6. Availability/error-rate objectives and maintenance windows for the free and paid service tiers, if tiered service is adopted.
7. RPO/RTO, backup frequency, restore test cadence, retention, and operational ownership.
8. Supported capacity envelope per release: tenants, entities, branches, concurrent users, daily commands, event bursts, import size, history, and offline backlog.
9. Representative line-count, journal-line, allocation, settlement-row, evidence-artifact, and audit-growth distributions.
10. Index/storage overhead, evidence/blob retention, backup/replication multipliers, archival, and legal hold requirements.
11. Hardware and deployment profiles for comparable server benchmarks; device classes and minimum local storage/security capabilities.
12. Multi-tenant fairness policy, quotas, queue isolation, throttling, and behavior under noisy-neighbor conditions.
13. Offline maximum supported duration/backlog, local capacity warnings, sync batch size, and reconnect-storm policy.
14. Benchmark repetition count, variance/confidence reporting, warm/cold methodology, and acceptable test variance.
15. Performance scaling triggers and approved response playbook; criteria for considering partitioning or separate services/databases.
16. Who approves SLOs, support limits, RPO/RTO, benchmark acceptance, and capacity-envelope changes.
17. Data anonymization, synthetic trace generation, and retention rules for benchmark evidence.
18. Whether distinct service objectives are required for free, professional, and enterprise tiers; no tier promise is approved here.

No numeric SLO, capacity limit, hardware size, database engine, or deployment topology is approved by this section.


## 60. Workload benchmark specification — open decisions

**Status:** Open / harness design and product inputs required. See SYSTEM_ARCHITECTURE.md §32.60. All initial workload values are synthetic until their provenance is established.

1. Versioned benchmark manifest schema, validation rules, units, and compatibility policy.
2. Operation-template owners and exact application/API contracts for W01–W12.
3. Initial synthetic workload mixes and arrival distributions for W1/W2/W3; who approves their use for candidate comparison.
4. Deterministic fixture-generator implementation, seed strategy, synthetic identity format, and data-volume tiers.
5. Independent correctness-oracle implementation and reconciliation/control-total definitions for benchmark runs.
6. Test harness language/framework, repository location, CI versus isolated performance-runner split, and artifact storage.
7. Open-loop/load-generation approach, coordinated-omission handling, think-time distributions, and request-drop accounting.
8. Hardware/OS/container/filesystem profiles and equivalent durability, isolation, encryption, and observability settings for candidates.
9. Metrics schema, percentile/confidence methodology, time synchronization, and raw telemetry retention.
10. Concurrency workload design for hot-key allocation, idempotency, refunds, event ordering, approvals, payout links, and multi-device sync.
11. Smoke/functional/scale/stress/soak duration and data-volume parameters; no universal numeric sizes are fixed.
12. Security review and redaction rules for manifests, traces, fixtures, crash artifacts, and result bundles.
13. Reviewer/approver roles for correctness failures, performance interpretation, and candidate comparison.
14. Exact criteria for invalidating a benchmark run, repeating it, and preserving prior evidence.
15. How benchmark findings feed provisional SLO/RPO/RTO and the supported capacity envelope without overclaiming market representativeness.
16. Whether benchmark harness and fixtures are maintained in this documentation repository or a separate implementation repository.

No benchmark has been executed and no database candidate, SLO, capacity limit, or hardware size is approved by this section.


## 61. Benchmark Manifest, Result Schema, and Harness — Open Decisions (2026-11-25)

**Status:** Proposed contract design documented in SYSTEM_ARCHITECTURE.md §32.61. No schema files, harness, smoke suite, or benchmark execution are claimed. No database candidate is selected.

1. **Schema artifacts:** confirm JSON plus JSON Schema Draft 2020-12 as the interchange/schema representation; define canonical schema IDs, semantic versioning, compatibility window, and validation tooling.
2. **Manifest field closure:** review required/optional/not-applicable fields, candidate identity, environment requested-versus-observed split, operation-template references, and extension policy.
3. **Result semantics:** confirm execution statuses, correctness/security gate statuses, invalid versus failed versus inconclusive classification, and mandatory evidence for a pass.
4. **Metric contract:** finalize metric names, units, aggregation labels, percentile calculation, coordinated-omission treatment, sampling frequency, confidence/variance method, and clock synchronization.
5. **Financial oracle:** define the neutral expected-effect ledger, command-outcome model, candidate evidence adapter, control-total taxonomy, currency scale, rounding/tolerance rules, and independent review procedure. Keep production accounting/tax policies outside benchmark assumptions unless separately approved.
6. **Oracle coverage:** select the first golden scenarios and define traceability from fixture intent → command identity → authoritative outcome → observed evidence → invariant result.
7. **Comparison eligibility:** define acceptable hardware/resource deviation, tuning disclosure, trial ordering, repetitions, and when a result is descriptive only rather than rankable.
8. **Artifact integrity:** decide digest/bundle-index format, immutable storage/access controls, retention, redaction, and handling of invalid/superseded runs.
9. **Harness ownership:** decide whether harness, schemas, fixtures, and reports live in this repository or a separate implementation repository; identify maintainers and review authority.
10. **Harness technology and CI:** choose language/framework, local developer workflow, CI smoke-test scope, isolated performance runner, and artifact publication mechanism.
11. **Initial test scope:** approve the first smoke/functional scenarios and determine which supported application/API contracts or adapters must exist before they can run.
12. **Candidate-neutral seed and data access:** define supported fixture setup and observation interfaces for each candidate without direct private-table writes or weakened constraints.
13. **Security and privacy:** approve synthetic-data constraints, log/trace redaction, secrets handling, artifact classification, and reviewer access.
14. **Run governance:** define who may start, invalidate, rerun, review, and approve a comparison; preserve every run and its reason for invalidation.
15. **Product input and provenance:** identify which workload parameters remain synthetic and what measured aggregate or anonymized evidence could later justify representative profiles. Do not present synthetic mixes as market averages.
16. **No database selection:** keep server, local, and sync candidate decisions separate; benchmark evidence must satisfy the relevant correctness, durability, isolation, encryption, recovery, and operational gates before a later decision.

No benchmark has been executed and no production SLO, capacity envelope, hardware profile, database, ORM, harness framework, or repository location is approved by this section.


## 62. Canonical Benchmark Schemas and Golden Cases — Open Decisions (2026-11-25)

**Status:** Proposed concrete contract profile and illustrative cases documented in SYSTEM_ARCHITECTURE.md §32.62. No JSON Schema files, executable harness, real candidate test, or benchmark run is claimed.

1. Confirm the proposed canonical artifact set and filenames: manifest, environment, fixture, commands, outcomes, metrics, oracle, result, and bundle index.
2. Confirm proposed contract URNs, JSON Schema Draft 2020-12, semantic-versioning rules, canonical JSON/digest profile, and compatibility policy.
3. Review required/optional/not-applicable fields and the rule that unresolved placeholders block execution eligibility even if schema validation passes.
4. Confirm decimal-string representation, currency/scale metadata, test-only currency handling, unit vocabularies, timestamp rules, and digest syntax.
5. Confirm command identity versus attempt identity, idempotency-key semantics, payload-digest mismatch behavior, and unknown-outcome recovery contract.
6. Confirm run, command, correctness, mandatory-gate, and comparison-eligibility status vocabularies and conditional fail-closed rules.
7. Approve the independent oracle's inputs, neutral evidence model, arithmetic implementation requirements, and candidate-specific read/export adapter contract.
8. Review golden allocation case G03–G05, including receipt confirmation, open-item remaining, exact retry, changed payload, and over-allocation assertions.
9. Review synthetic journal case G06–G07; it tests arithmetic/lineage only and must not be interpreted as a production journal pattern or approved account mapping.
10. Confirm G01–G12 as the initial golden catalogue and define which cases are harness-only simulations versus real application/database contract tests.
11. Define minimum sample/repetition requirements and the rule prohibiting statistical comparison from smoke/functional or single-sample runs.
12. Confirm artifact bundle digest/canonicalization, immutable retention, redaction, access control, and optional signing requirements.
13. Define comparison group equivalence checks for schema, fixture, workload, hardware/resources, durability, isolation, encryption, audit, and metric definitions.
14. Decide whether machine-readable schemas and golden fixtures belong in this documentation repository or a separate benchmark-contract repository; no harness repository is selected.
15. Identify reviewers/owners for schema compatibility, financial oracle, security, performance statistics, and benchmark evidence approval.
16. Keep database, ORM, production accounting policy, tax treatment, SLO, hardware profile, and capacity envelope undecided until valid evidence and separate approvals exist.

No implementation, candidate result, or database selection is approved by this section.


## 63. Schema Decomposition, Semantic Validation, and Bundle Integrity — Open Decisions (2026-11-25)

**Status:** Proposed validation architecture documented in SYSTEM_ARCHITECTURE.md §32.63. No JSON Schema, validator, harness, fixture bundle or benchmark has been implemented or executed.

1. **Validation layers:** confirm the proposed intake, structural schema, cross-artifact reference, canonicalization/integrity, domain-semantic, evidence-gate and comparison-policy sequence.
2. **Artifact ownership:** assign an authoritative owner for each of the nine §32.62 artifact contracts and their independent schema versions.
3. **Schema decomposition:** approve common definitions versus artifact-specific schemas, required fields, extension namespace policy and unknown-core-property rejection.
4. **NDJSON rules:** confirm per-line schema validation, stream ordering, sequence uniqueness, empty-stream rules and line-level error reporting.
5. **Canonicalization:** evaluate RFC 8785 JCS interoperability and the proposed one-canonical-record-plus-LF NDJSON profile; decide the canonicalization profile and version.
6. **Bundle root:** approve the detached index/root-digest construction that avoids self-referential bundle-index hashing; decide whether signing is needed and under what trust model.
7. **Cross-artifact identity:** finalize run, fixture, command, attempt, idempotency, outcome, observed-effect and artifact-reference invariants.
8. **Oracle independence:** define candidate evidence export/read adapters and the independent expected-effect calculation boundary; prohibit candidate-provided expected balances.
9. **Financial arithmetic:** approve exact decimal arithmetic, currency/scale enforcement, rounding/tolerance rules and negative mutation coverage without importing production accounting policy.
10. **Result semantics:** confirm that run completion, correctness, mandatory security/durability gates and comparison eligibility remain distinct and fail closed.
11. **Version compatibility:** approve independent semantic versions, compatibility window, archived-validator support and reviewed golden-fixture supersession.
12. **Mutation catalogue:** confirm V01–V12 and map each case to structural, semantic, integrity, evidence or comparison validation.
13. **Error/report contract:** define stable error-code ownership, JSON Pointer/NDJSON line references, safe redaction, validator provenance and report versioning.
14. **Repository authority:** decide whether normative schemas/golden artifacts live in this documentation repository or a separate contract repository; avoid duplicated authoritative copies.
15. **Review ownership:** assign contract/schema, financial oracle, security/evidence, and statistical-comparison reviewers.
16. **Implementation gate:** select harness language/framework, CI boundary and artifact storage only after repository ownership and language-neutral contracts are approved.

No schema implementation, harness technology, repository location, database, ORM, production accounting policy, tax treatment, SLO or capacity envelope is approved by this section.

## 64. Canonical Artifact Field Contracts — Open Decisions (2026-11-25)

**Status:** Field-level contract proposal documented in SYSTEM_ARCHITECTURE.md §32.64. No machine-readable schema or executable validator has been implemented.

1. **Shared envelope:** approve schema_id/version, run_id, timestamps, producer provenance and namespaced extensions for JSON artifacts and NDJSON record envelopes.
2. **Identity scopes:** finalize run_id, command_id, attempt_id, idempotency scope/key, effect_id, correlation_id and artifact_id semantics, uniqueness boundaries and retention horizon.
3. **Manifest:** approve suite/workload/candidate identity, fixture reference, requested controls/metrics, execution limits, deterministic seed and unresolved-placeholder behavior.
4. **Environment:** define required host/runtime/resource facts, control evidence statuses, redaction and stable configuration fingerprints.
5. **Fixture:** approve generator/version/seed/profile/count/size/digest fields, deterministic regeneration requirements and synthetic-only data rule.
6. **Commands:** approve operation vocabulary, sequence scope, retry numbering, payload digest rules, causation links and safe payload retention.
7. **Outcomes:** define authoritative source, terminality per operation, multiple effects, duplicate effect behavior and unknown-outcome resolution.
8. **Metrics:** approve value types, unit vocabulary, sample/histogram evidence, percentile method, missing-sample semantics and monetary metric currency/scale.
9. **Oracle:** define neutral candidate evidence adapters, independent expected-value calculation, observed-value provenance, mixed-currency handling and rounding policy.
10. **Result:** finalize separate execution/correctness/security/durability/evidence/comparison statuses, derived-gate rules and contradiction handling.
11. **Bundle index:** approve path normalization, artifact inventory closure, media types, byte lengths, digest/canonicalization metadata and detached root digest.
12. **Cross-file contract:** approve the consistency matrix and stable error codes for broken references, mismatched versions, identity collisions and evidence gaps.
13. **Schema crosswalk:** approve field-level mapping to JSON types, requiredness, patterns, enums, semantic validators and golden mutation cases.
14. **Repository authority:** still decide whether normative schemas/fixtures live here or in a separate contract repository; do not create competing canonical copies.
15. **Review ownership:** identify contract, financial-oracle, security/evidence and performance-statistics reviewers.
16. **Implementation gate:** harness language/framework, CI, artifact storage, database and ORM remain separate decisions after contract freeze.

No product decision, database/ORM choice, production journal policy, tax treatment, SLO or capacity envelope is approved by this section.


## 65. Schema Crosswalk and Contract Freeze Review — Open Decisions (2026-11-25)

**Status:** The proposed field-level crosswalk is documented in SYSTEM_ARCHITECTURE.md §32.65. It is a design review artifact; no machine-readable schema or validator has been implemented.

1. **Shared primitives:** approve exact URN/ID syntax, maximum lengths, SemVer policy, RFC 3339 UTC canonical form, SHA-256 representation, decimal-string grammar and precision/scale bounds.
2. **Status registries:** consolidate the exact execution, correctness, security, durability, evidence and comparison vocabularies referenced by §32.62–§32.65; define terminality and allowed transitions.
3. **Manifest shape:** close candidate, requested-control, metric-definition, execution-limit and placeholder object schemas; define when seed and comparison_group_id are required.
4. **Environment evidence:** decide mandatory versus conditional host/runtime/storage/database facts; approve control evidence classes, redaction and fingerprint rules.
5. **Fixture contract:** define entity-count taxonomy, logical-size measurement, canonical fixture digest input and synthetic-data validation evidence.
6. **Command/outcome streams:** finalize operation vocabulary, idempotency scope, retry sequence, causation references, effect reference shape, authoritative source classes and unknown-outcome resolution.
7. **Correlation identity:** reconcile whether correlation_id is mandatory or optional for outcomes and define its null/not-applicable representation if required.
8. **Metric values:** approve typed-union encoding, unit registry, sample population, histogram representation, quantile algorithm, missing-sample semantics and monetary metric precision.
9. **Oracle:** define invariant-result shape, neutral adapter evidence contract, expected/observed provenance and cross-currency/rounding rules.
10. **Result:** consolidate status enums and failure reason codes; define finalized bundle-index reference timing without circular dependency; specify recomputation precedence.
11. **Bundle index:** close bundle profile required sets, path normalization/symlink policy, media-type registry, detached index/root digest envelope and canonicalization profile.
12. **Golden coverage:** approve the mapping of G01–G12 and V01–V12 to schema, stream, semantic, integrity, evidence and comparison tests.
13. **Compatibility:** approve independent schema versioning, compatibility window, archived validator retention and fixture supersession procedure.
14. **Review ownership:** assign contract/schema, independent financial oracle, security/evidence, and performance-statistics reviewers.
15. **Repository authority:** choose among keeping schemas/fixtures in accounting, creating a dedicated contract repository, or placing them in a separate implementation repository. The §32.65 recommendation to defer a new repository is not a decision.
16. **Implementation gate:** Draft 2020-12 schemas may be prepared as non-authoritative review artifacts, but authoritative schemas, golden bundles, validators and harness remain blocked until all freeze criteria and repository authority are approved.

No database/ORM, production accounting policy, tax treatment, SLO, capacity envelope, harness language/framework or repository location is approved by this section.


## 66. Status, Identity, Numeric/Time and Bundle Finalization — Open Decisions (2026-11-25)

**Status:** Proposed reconciliation is documented in SYSTEM_ARCHITECTURE.md §32.66. The following remain owner-review items; no contract freeze is implied.

1. Approve the separate closed status vocabularies for execution, correctness, security, durability, evidence completeness, comparison eligibility, control observations, command outcomes and invariant results.
2. Approve operation-specific command terminality, pending/unknown resolution procedures, authoritative source classes and reconciliation horizons.
3. Approve opaque ID lexical profile and schema URN namespace; determine whether any producer requires a documented exception.
4. Approve uniqueness scopes and retention for run/artifact/command/attempt/effect/outcome IDs and idempotency bindings; specify privacy expiry and recovery safety margin.
5. Confirm the proposed correction making correlation_id optional and requiring explicit command/attempt/causation references for actual identity/lineage.
6. Approve RFC 3339 UTC Z timestamps, allowed fractional precision, clock-quality thresholds and monotonic elapsed-nanosecond representation.
7. Approve exact decimal-string grammar, scale-equals-fractional-digits rule, negative-zero rejection, currency registry and maximum precision/scale bounds.
8. Approve the two-phase bundle finalization sequence: frozen payload artifacts and result, index, root digest, detached publication envelope, independent verification and immutable seal.
9. Confirm result references the final index by locator/version only and does not embed its final digest; detached envelope binds result/index/root without recursive hashing.
10. Approve RFC 8785 JCS preconditions and strict NDJSON byte profile; require cross-language canonicalization test vectors before implementation.
11. Decide whether optional cryptographic signatures or trusted timestamping are required for any evidence classification; hashes alone prove integrity, not authorship/time.
12. Approve G13–G16 and V13–V21 additions and map each to structural, semantic, integrity, evidence or comparison layers.
13. Assign contract, finance-oracle, security/evidence and statistics reviewers to the freeze review.
14. Repository authority remains open per §65; §32.66 does not decide repository location or harness technology.

No executable schema, validator, harness, database/ORM, production accounting policy, tax treatment, SLO, capacity limit or benchmark result is approved by this section.


## 67. Registry Catalogue and Canonical Test Vectors — Open Decisions (2026-11-25)

**Status:** Proposed registry catalogue and deterministic candidate vectors are documented in SYSTEM_ARCHITECTURE.md §32.67. They are not an approved registry release or proof of cross-language interoperability.

1. Assign registry owners and approve URN namespace, publication, immutable versioning, deprecation and compatibility.
2. Approve the consolidated status registry and lifecycle-event versus terminal-result representation.
3. Approve operation catalogue, command types, per-operation terminality, effect catalogue and unknown-outcome reconciliation horizons.
4. Approve ID profiles, producer namespaces, uniqueness scopes, idempotency handling and retention/privacy expiry.
5. Approve currency/scale governance, XTS test-only enforcement and maximum precision/scale.
6. Approve metric/unit registries, sampling, aggregation, percentile and conversion rules.
7. Verify J01–J04 bytes and SHA-256 using at least two independent RFC 8785 implementations; record versions and reports.
8. Verify N01–N05 NDJSON bytes/digests across implementations, including LF/CRLF/order/trailing-space mutations.
9. Verify B01 root bytes/digest independently; synthetic placeholders are not a valid evidence bundle.
10. Approve UTC timestamp canonicalization, clock precision claims, clock-quality thresholds and monotonic source.
11. Approve bundle required-artifact inventory, root sorting key, detached envelope and signature/trusted-time requirements.
12. Assign contract, finance-oracle, security/evidence and statistics reviewers.
13. Decide repository authority and executable schema location per §65.
14. Permit only non-authoritative schema drafts until consistency audit and independent vector verification are complete.

No executable schema, validator, harness, benchmark, database/ORM, production accounting policy, tax treatment, SLO or capacity limit is approved by this section.


## 68. Cross-File Consistency Audit and Vector Verification — Open Decisions (2026-11-26)

**Status:** §32.68 found one concrete proposal-level namespace conflict and verified the documented candidate digest byte strings. No contract was frozen.

1. Select one canonical schema URN namespace. §32.62 currently uses `urn:pinmarket-accounting:benchmark:`; §32.67 uses `urn:pinmarket:accounting:benchmark:`. Do not normalize by assumption.
2. Assign registry owner and publication authority.
3. Approve operation transition tables and terminality.
4. Approve identifier producer namespaces and idempotency retention/recovery horizon.
5. Approve precision/scale ceiling and currency registry authority.
6. Approve timestamp interoperability and clock-quality thresholds.
7. Obtain two independent implementation reports for J01–J04, N01 and B01, including exact bytes and digests.
8. Approve bundle publication authority and detached signature/trusted timestamp requirements.
9. Decide repository authority and executable schema location.
10. Assign contract, finance-oracle, security/evidence and statistics reviewers.
11. Approve the non-authoritative cross-file field matrix and freeze checklist before schema authority.

No executable schema, validator, harness, benchmark, database/ORM, production accounting policy, tax treatment, SLO or capacity limit is approved by §32.68.


## 69. Cross-File Contract Matrix and Freeze Checklist — Open Decisions (2026-11-26)

**Status:** The non-authoritative cross-file matrix and freeze checklist are documented in SYSTEM_ARCHITECTURE.md §32.69. No contract or schema is frozen.

1. **CF-01 — Namespace:** Select one canonical schema/registry URN namespace. The two current candidates remain unresolved: `urn:pinmarket-accounting:benchmark:` (§32.62) and `urn:pinmarket:accounting:benchmark:` (§32.67). Registry ownership and publication authority must be assigned before selection becomes authoritative.
2. **CF-02 — Correlation:** Confirm `correlation_id` as optional tracing metadata across the contract set, with explicit command/attempt/causation/effect references carrying actual identity and lineage. Reconcile the mandatory wording in the §32.65 outcomes table.
3. **CF-03 — Envelope timestamps:** Approve artifact-specific envelope requirements for `created_at` and record timestamps. Avoid requiring a generic creation timestamp on NDJSON records where `requested_at` or `observed_at` is the semantically correct event time.
4. **CF-04 — Execution lifecycle:** Approve intermediate lifecycle-event representation separately from terminal `result.json.execution_status`; align §32.62, §32.65 and §32.67.
5. **CF-05 — Index reference timing:** Approve provisional and finalized `bundle_index_ref` representation and the exact two-phase publication order.
6. **CF-06 — Detached integrity envelope:** Approve exact detached index/root digest envelope fields, byte scope, canonicalization and publication authority; avoid recursive self-digests.
7. **CF-07 — Currency/precision:** Assign currency-registry authority and approve maximum precision/scale, negative-zero policy and test-only XTS enforcement. No numeric ceiling is selected.
8. **CF-08 — ID profile:** Confirm generic opaque ID grammar, producer namespaces, uniqueness scopes and any justified producer-specific exceptions.
9. **CF-09 — Bundle profiles:** Define versioned per-suite required/conditional artifact sets and explicit not-applicable rules.
10. **CF-10 — Result precedence:** Approve deterministic derivation precedence for execution, correctness, security, durability, evidence completeness and comparison eligibility.
11. Assign named contract, finance-oracle, security/evidence and statistics reviewers and record their independent approvals.
12. Approve the §32.69 freeze checklist and map G01–G16/V01–V21 to concrete validation layers.
13. Decide authoritative schema/registry/golden-fixture repository location only after the contract owners and publication authority are identified.

**Freeze rule:** No authoritative JSON Schema, registry release, validator, harness, benchmark or implementation begins until the applicable checklist is approved. The §32.69 matrix is a proposal and does not resolve any owner decision by implication.

No database/ORM, production accounting policy, tax treatment, SLO or capacity limit is approved by this section.


## 70. Contract Conflict Resolution and Registry Governance — Decision Register Update (2026-11-26)

**Reference:** SYSTEM_ARCHITECTURE.md §32.70.

### CF-01 — Canonical identifier authority (still open)
RFC 8141 confirms that a syntactically URN-shaped string is not sufficient: the NID must be registered and the namespace governed. JSON Schema 2020-12 permits a canonical `$id` URI that is an identifier and need not be a downloadable location. Recommendation: prefer a stable HTTPS URI under a domain whose long-term organizational control is confirmed; otherwise evaluate formal URN registration. Neither `urn:pinmarket-accounting:benchmark:` nor `urn:pinmarket:accounting:benchmark:` is approved or to be described as a registered URN. Product/organizational owner must confirm identifier authority and provide ownership/control evidence.

### CF-02 — Correlation semantics (proposed; confirmation open)
Recommendation: `correlation_id` is optional tracing/grouping metadata across the nine-artifact family. It does not replace command_id, attempt_id, idempotency scope/key, outcome_id, effect_id or causation_ref; equal correlation values do not prove causation, ordering, atomicity or a shared financial effect. Absence alone must not invalidate an artifact. Reconcile the §32.65 outcomes-table required wording unless a named suite/operation profile justifies a conditional requirement.

### Registry governance (proposed; not assigned)
SYSTEM_ARCHITECTURE.md §32.70 defines logical responsibilities for Registry Steward, Contract Owner, Schema Maintainer, Semantic Reviewer, Security/Evidence Reviewer and Release Authority; immutable release lifecycle (draft/review/approved/active/deprecated/retired); semantic and structural compatibility review; and evidence required before freeze. These are role definitions, not named assignments or an approved staffing model.

**No approval implied:** This update records standards findings and recommendations only. It does not register a namespace, confirm domain ownership, approve correlation optionality, assign named owners, publish a registry, freeze schemas or authorize implementation.


## 71. Envelope, Lifecycle and Finalization Contract Reconciliation — Open Decisions (2026-11-26)

**Reference:** SYSTEM_ARCHITECTURE.md §32.71. This section records candidate resolutions for CF-03 through CF-06. It does not approve a contract freeze or authorize schemas/implementation.

### CF-03 — Artifact-specific envelope timestamps (open)

1. Approve the per-artifact/per-record timestamp matrix: artifact creation time, requested/event time, observation/sample time, record/ingestion time where materially distinct, stream sequence and monotonic elapsed duration.
2. Decide which JSON artifacts require artifact-level created_at, which may omit it, and the provenance/precision requirements for each.
3. Confirm that NDJSON records are not forced to carry generic created_at where semantic timestamps such as requested_at or observed_at are the correct facts.
4. Approve wall-clock UTC lexical precision, clock source/quality/uncertainty evidence, and monotonic unit/source representation.
5. Ensure timestamps never substitute for stream sequence or explicit causal references.

**Recommendation:** artifact-specific profiles; no universal timestamp rule. Contract owner and evidence reviewer approval remain required.

### CF-04 — Lifecycle event history versus terminal execution result (proposed; approval open)

1. Confirm that result.json.execution_status is terminal-only and distinct from correctness, security, durability, evidence completeness, comparison eligibility, command outcome and bundle publication state.
2. Decide whether intermediate execution lifecycle history is required. If yes, approve an append-only event-stream contract, event identity, sequence scope, transition rules, retention and bundle-profile applicability.
3. Do not silently add a tenth mandatory artifact to the existing nine-artifact family.
4. Define recovery and failure behavior when lifecycle events are missing, duplicated, out of sequence or inconsistent with the terminal result.

**Recommendation:** keep lifecycle history separate and optional/profile-controlled; never infer bundle finalization from terminal execution status.

### CF-05 — Stable index reference and finalization order (proposed; approval open)

1. Confirm that bundle_index_ref in result.json, where applicable, contains a stable locator and pinned version/schema identity only; it must not contain the final index digest or root digest.
2. Approve whether the reference is required for every bundle profile, and whether a not-yet-published locator may be represented without implying successful resolution.
3. Approve the two-phase order: freeze payload (including terminal result) and compute payload digests; construct and digest index; construct root binding; create detached envelope; publish only when all required components verify.
4. Define atomic publication/visibility semantics, partial-publication rejection, retry/recovery and superseding-bundle behavior.
5. Confirm that the result artifact is never rewritten after its digest is included in the index.

**Recommendation:** stable locator/version, no digest back-patching, immutable payload. Bundle owner and contract owner approval remain required.

### CF-06 — Detached integrity envelope and root binding (open)

1. Approve the non-recursive dependency graph: payload bytes → payload digests → index bytes → index digest → canonical root statement → root digest → detached envelope.
2. Specify exact index and root preimages, canonicalization profile/version, algorithm identifiers, byte lengths and inventory ordering.
3. Specify the detached envelope fields and which metadata is integrity-bound, signed or externally timestamped.
4. Decide signature/trusted timestamp requirements by evidence class; a digest alone is not proof of authorship or trusted time.
5. Define verifier behavior for altered payloads, indexes, root statements, detached envelopes, missing artifacts and producer-supplied false verification claims.
6. Require independent recomputation and mutation tests; the detached envelope must not be included in its own digest scope or in the root preimage it binds.

**Recommendation:** detached envelope outside the digest scopes it binds; exact fields/bytes and publication authority remain open.

### Cross-cutting freeze blockers

- A per-artifact timestamp/identity/producer matrix must be reconciled with §§32.65–32.69.
- Execution terminality, command terminality, evidence completeness and bundle publication state must remain independent.
- The nine-artifact baseline remains unchanged unless a named bundle profile explicitly approves a lifecycle stream or other additional evidence artifact.
- Stable references must not become implicit proof of existence, finalization or integrity.
- Failed and partial finalization evidence must be preserved; no silent rewrite or promotion to finalized.
- No owner approval is inferred from this proposal.

**No approval implied:** CF-03 through CF-06 remain open/proposed as indicated. No schema, registry release, validator, harness, benchmark, database/ORM, production accounting policy, tax treatment, SLO or capacity limit is approved by this section.


## 72. Adversarial Finalization and Timestamp/Lifecycle Mutation Matrix — Open Decisions (2026-11-26)

**Reference:** SYSTEM_ARCHITECTURE.md §32.72. Test-design and owner-review register only; this is not a test execution report or contract approval.

### 72.1. Coverage and traceability

Local scenario groups A72-01–A72-24 reuse, rather than redefine, G01–G16 and V01–V21. Confirm coverage of inventory closure and unsafe paths; payload/index/root/envelope mutation and non-recursive scopes; stable locator/version resolution; partial publication, false finalized claims, retry and supersession; independent status dimensions; lifecycle sequence/transition reconciliation; timestamp semantic separation, wall-clock versus sequence, precision and monotonic-clock behavior; canonicalization ambiguity; and oracle independence.

### 72.2. Decisions still required

1. **Inventory closure:** exact policy for unexpected files, duplicate normalized paths, symlinks, hard links, case-folding and path normalization across supported platforms.
2. **Publication atomicity:** authoritative visibility/commit point, staging namespace, concurrent publisher behavior, retry identity and crash recovery at every phase.
3. **Stable locator:** namespace, immutability/version pinning, authorization and behavior when locator resolves to missing, stale or substituted content.
4. **Root construction:** confirm the §32.66 root preimage exactly: index schema ID/version, index digest, canonicalization profile/version and sorted artifact descriptors (ID/path/media type/schema/version/byte length/digest). Confirm any additional metadata and ordering.
5. **Detached envelope:** exact bound/unbound fields, publisher identity, signature/trusted timestamp requirements, key rotation/revocation and external trust distribution. Digest integrity is not publisher authentication.
6. **Lifecycle stream:** whether any suite requires it; event identity, sequence continuity/gap policy, allowed transitions, duplicate handling, retention and reconciliation with terminal result.
7. **Clock evidence:** RFC 3339 UTC lexical precision, clock source/uncertainty, timestamp semantic requiredness, monotonic origin/unit/reset rules and cross-process comparability.
8. **Supersession/retention:** immutable predecessor links, failed/abandoned bundle retention, duration, deletion/legal hold and privacy redaction without destroying integrity evidence.
9. **Independent verifier:** trust bootstrap, supported contract/canonicalization versions, algorithm agility and behavior on unsupported/revoked profiles.
10. **Cross-platform canonicalization:** duplicate-key rejection, UTF-8 and NDJSON line rules, path normalization and deterministic root ordering; independent reproducibility before freeze.

### 72.3. Proposed acceptance gates

- Every A72 scenario has deterministic expected classification after relevant profiles are approved.
- V01–V21 remain semantically unchanged.
- Producer cannot self-certify finalization; independent recomputation is required.
- Partial/interrupted publication is never visible as sealed/finalized.
- Published package is never overwritten; corrections are linked superseding publications.
- Unapproved lifecycle/timestamp rules are reported as contract blockers, not invented schema requirements.

**Status:** All items remain open. §32.72 is an architecture proposal only; no test has been run and no schema, validator, harness, publication implementation, signing policy, retention period or operational SLO is approved.


## 73. Publication/Recovery Trust Boundary and Evidence Retention — Open Decisions (2026-11-26)

**Reference:** SYSTEM_ARCHITECTURE.md §32.73. This is an architecture proposal and decision backlog only. No storage design, trust mechanism, retention duration or implementation is approved.

### 73.1. Trust and role separation
1. Define assurance/evidence classes and the required independence level for Producer, Storage/Repository and Independent Verifier.
2. Decide whether role separation is logical only, credential-separated, operator-separated or organizationally independent for each assurance class.
3. Define producer identity, repository authority, verifier identity, delegated authorization, least privilege and credential-compromise response.
4. Decide which storage receipts/audit events are authoritative for receipt, object version, immutability, durability and deletion, and how those claims are independently checked.
5. Define verifier trust bootstrap outside the bundle: approved schema/profile registry, software versions, trust anchors, revocation state, algorithm policy and unsupported-version behavior.

### 73.2. Publication protocol and recovery
6. Select the technology-neutral logical visibility/commit model and then prove the chosen storage primitive: atomic conditional marker, compare-and-swap, append-only commit record or equivalent.
7. Define staging namespace, upload-session lifecycle, expected inventory closure, object version pinning, partial-upload expiry and orphan cleanup.
8. Approve idempotency scopes/keys for session allocation, object upload, finalization and commit; same key with changed bytes/profile/inventory must conflict.
9. Define recovery behavior after lost acknowledgements and every crash boundary from allocation through consumer resolution.
10. Define consistency requirements for readers, replicas and caches so no consumer treats partial or stale inventory as committed.
11. Define concurrent finalizer behavior: same publication/same root convergence; same publication/different root conflict; no last-write-wins.
12. Define race ordering among commit, retention expiry, deletion and legal-hold placement.

### 73.3. Supersession and lineage
13. Define publication identity uniqueness scope, predecessor references, supersession reason vocabulary and withdrawal/revocation dispositions.
14. Decide whether aliases such as latest are allowed as non-authoritative convenience pointers and prohibit them in pinned evidence references.
15. Define retention and access rules for rejected, abandoned, expired, superseded and revoked publications and their verification reports.
16. Require a new immutable publication and fresh independent verification for any changed payload, profile, redaction or algorithm migration; no inherited approval by implication.

### 73.4. Retention, deletion and privacy
17. Establish evidence classes and retention start events/durations for raw artifacts, staging, committed bundles, verifier reports, storage receipts, audit logs, trust metadata and derivatives.
18. Identify data-controller/processor roles, applicable jurisdictions and legal bases; obtain legal review before setting mandatory retention/deletion periods.
19. Define legal-hold authority, scope, activation/release evidence and precedence over expiry, deletion and cryptographic erasure.
20. Define deletion completeness across primary storage, replicas, backups, exports, caches and downstream derivatives, including deletion attestations and residual limitations.
21. Define privacy-preserving redaction as a new derivative publication; decide which source identifiers/digests/proofs may remain without unacceptable re-identification risk.
22. Decide whether/where cryptographic erasure is appropriate, including key hierarchy, backup copies, legal hold and reproducibility consequences.
23. Classify hashes, signatures, identifiers and lineage metadata for privacy and commercial sensitivity; do not presume pseudonymous metadata is anonymous.

### 73.5. Independent assurance and operational controls
24. Define independent verifier report identity, version pinning, read-only access, validation-layer output and report retention.
25. Define response to storage loss/corruption, verifier compromise, key revocation, algorithm deprecation and unsupported historical profiles.
26. Decide whether external witnesses, transparency logs, trusted timestamps or third-party attestations are required for any evidence class.
27. Define audit-log integrity, access review, incident response and separation of duties where one operator performs multiple logical roles.
28. Define proof obligations and adversarial tests for commit atomicity, idempotency, concurrency, recovery, retention/hold races and redaction lineage.

**Freeze rule:** No upload/publication API, storage adapter, verifier, signature service, retention worker or executable contract is authorized by §32.73. First approve the relevant evidence class, role independence, trust bootstrap, storage commit semantics and retention/privacy rules. No owner approval is inferred from the proposal.

No database/ORM, deployment topology, cryptographic signature profile, retention duration, legal interpretation, production accounting policy, SLO or capacity limit is approved.


## 74. Evidence Assurance & Control-Ownership Matrix — Open Decisions (2026-11-26)

**Reference:** SYSTEM_ARCHITECTURE.md §32.74. This section consolidates earlier open questions into assurance, ownership, trust, publication, recovery, lineage, retention, privacy and verification gates. It does not approve implementation.

### 74.1. Assurance and ownership
1. Approve or revise the proposed E0–E7 assurance vocabulary and define which claims each evidence/benchmark profile may make.
2. Assign control owners and independent challenge authorities for artifact generation, inventory, canonicalization, trust bootstrap, semantic oracle, publication, retention and redaction.
3. Define role-collision policy and minimum independence for each assurance class.
4. Decide whether a single operator may perform multiple logical roles and how the resulting assurance claim is downgraded or independently reviewed.

### 74.2. Trust bootstrap
5. Define authoritative sources for schema/profile versions, trust anchors, verifier software support, revocation state and algorithm policy.
6. Define behavior for unknown, unsupported, expired, revoked or deprecated profiles/keys/algorithms.
7. Define whether signatures, trusted timestamps, external witnesses or transparency logs are required by assurance class.

### 74.3. Publication and recovery
8. Select and prove the authoritative logical commit/visibility primitive.
9. Define reader consistency guarantees and behavior of stale replicas/caches.
10. Freeze idempotency scopes, key reuse/conflict semantics and crash-state/recovery vocabulary.
11. Define the exact publication identity uniqueness scope and concurrent-finalizer convergence/conflict rules.
12. Define commit/retention/legal-hold ordering.

### 74.4. Lineage and privacy
13. Freeze predecessor/supersession/withdrawal vocabulary and whether assurance is ever inheritable (proposed default: no).
14. Define retention classes and start events for raw, staged, committed, rejected, superseded and revoked evidence.
15. Define legal-hold authority, scope, activation/release and deletion precedence.
16. Define deletion completeness across primary, replica, backup, cache and downstream copies.
17. Define redaction derivative rules and which linkage metadata may remain.
18. Decide where cryptographic erasure is appropriate and what reproducibility claim survives it.
19. Classify hashes, signatures, stable identifiers and lineage metadata for privacy/commercial sensitivity.

### 74.5. Verification and proof
20. Define verifier support/version matrix and independent oracle ownership.
21. Define response to storage corruption/loss, verifier compromise, trust-key revocation and algorithm deprecation.
22. Define adversarial proof obligations and minimum evidence required before an implementation may claim conformance to each assurance class.
23. Reconcile E0–E7 with existing G01–G16, V01–V21 and A72-* identifiers without redefining their meanings.

**Freeze rule:** §32.74 is not an approval to implement. No authoritative schema, API, registry release, storage adapter, verifier, signing service, retention worker, benchmark harness or production accounting rule is approved by this section.


## 75. Final Cross-Section Reconciliation and Minimal Freeze Set — Open Decisions (2026-11-26)

**Reference:** SYSTEM_ARCHITECTURE.md §32.75. This section collapses §§32.61–§32.74 into the smallest dependency-ordered owner decision set. It does not approve implementation.

### 75.1. Decisions resolved at proposal level

The following are no longer useful as independent conceptual blockers unless an owner explicitly rejects the reconciliation:

- execution completion ≠ correctness ≠ evidence completeness ≠ publication;
- command terminality ≠ run terminality;
- terminal result.json ≠ optional lifecycle history;
- stable locator ≠ integrity/authenticity;
- digest ≠ authorship/trusted time;
- producer assertion ≠ independent verifier finding;
- immutable publication + supersession ≠ overwrite;
- correlation metadata ≠ causal/effect identity;
- E0–E7 ≠ G01–G16 ≠ V01–V21 ≠ A72-*;
- invalid/rejected evidence remains retained subject to the eventual retention policy;
- changed material input under the same idempotency identity is a conflict, not last-write-wins.

### 75.2. Minimal freeze set

**F1 — Contract authority & identity**
1. Identifier authority/namespace.
2. Registry owner and publication authority.
3. Producer namespace and uniqueness scope.
4. Correlation semantics.
5. Named contract/review roles or an approved role model.

**F2 — Shared semantic vocabulary**
6. Status dimensions and operation terminality.
7. Lifecycle stream/profile requirement.
8. Timestamp requiredness/precision/clock evidence.
9. Currency/scale/precision policy.
10. ID grammar and idempotency scope/key/recovery vocabulary.

**F3 — Canonical evidence encoding**
11. Canonical JSON/NDJSON/path rules.
12. Independent J01–J04/N01/B01 verification acceptance.
13. Exact root preimage and deterministic inventory ordering.
14. Bundle-profile required/conditional/not-applicable rules.

**F4 — Finalization & integrity**
15. Two-phase finalization order.
16. bundle_index_ref stable locator/version semantics.
17. Root/index/envelope dependency graph.
18. Exact byte scope, algorithm identifiers and canonicalization profile.

**F5 — Trust & assurance**
19. Initial assurance-profile claims (which of E0–E7 are actually claimed).
20. Trust bootstrap sources.
21. Role independence/collision policy.
22. Unknown/unsupported/revoked/deprecated behavior.
23. Minimum proof/evidence per claimed assurance class.

**F6 — Publication & recovery**
24. Logical commit/visibility primitive.
25. Reader consistency/stale replica behavior.
26. Idempotent retry and crash-state vocabulary.
27. Concurrent finalizer behavior.
28. Publication identity and supersession conflict rules.

**F7 — Retention, lineage & privacy**
29. Evidence classes and retention start events.
30. Legal-hold authority/precedence.
31. Deletion completeness.
32. Supersession/withdrawal/redaction vocabulary.
33. Privacy classification of hashes/IDs/signatures/lineage.
34. Cryptographic-erasure applicability.

**F8 — Conformance & comparison**
35. G01–G16/V01–V21/A72-* mapping to approved profiles without semantic redefinition.
36. Verifier support/version matrix.
37. Minimum adversarial proof obligations.
38. Comparison eligibility and fail-closed disposition.

### 75.3. Deferred, not blocking the first freeze

The following can be moved to a deferred queue if the first frozen profile explicitly excludes them:

- implementation language/framework and harness repository;
- database/ORM/storage vendor/deployment topology;
- production SLO/RPO/RTO/capacity limits;
- external signature/trusted-time/transparency-log technology;
- lifecycle-stream artifact when no profile requires it;
- cryptographic-erasure implementation;
- jurisdiction-specific retention durations and legal deletion procedures pending legal review;
- benchmark execution and candidate selection.

A deferred item must retain an owner and trigger/entry condition; it must not be silently dropped.

### 75.4. Freeze dependency

F1 → F2 → F3 → F4 → F5 → F6 → F7 → F8.

No later gate may silently supply an unresolved semantic prerequisite. If an initial assurance profile excludes a capability, the exclusion must be explicit so that absence is not misread as a lower-quality implementation of a claimed capability.

**Freeze rule:** §32.75 is a reconciliation proposal. It does not approve any F1–F8 decision, modify PRODUCT_DECISIONS.md, authorize schemas/registries/validators/harnesses, or approve production accounting rules.


## 76. F1 Contract Authority & Identity — Open Decisions (2026-11-26)

**Reference:** SYSTEM_ARCHITECTURE.md §32.76. This is a decision packet, not an approval.

### 76.1. Proposed direction

The authoritative namespace and ecosystem-wide contract/identifier governance are owned at the PinMarket organization level (the accountable ecosystem organization, not the Marketplace application). Accounting remains an independent product and does not acquire a separate competing namespace authority. Namespace identifiers must be independent of database names, repository paths, deployment hosts, and Marketplace runtime identity. The concrete URI/domain and legal/operational proof of organizational control remain deferred until ownership and long-term portability are verified.

### 76.2. Owner decisions required

**F1-01 — Identifier authority/namespace:** **Partially approved (2026-11-26).** The owner approved PinMarket organization-level governance ownership for the ecosystem-wide namespace and registry authority, explicitly not ownership by the Marketplace application and not a separate Accounting authority. The concrete URI/domain, evidence of legal/organizational control, and operational continuity/transfer mechanism remain open. Previously observed URN-like candidates remain unresolved and must not be treated as registered URNs.

**F1-02 — Registry ownership/release authority:** **Approved (2026-11-26).** PinMarket organization is the accountable owner of the ecosystem-wide official Registry and retains ultimate responsibility. Registry maintenance and official release approval are distinct responsibilities; maintenance access alone does not authorize publication. Each official release requires recorded approval by an authorized Release Approver after required independent review, bound to the exact immutable release artifact. Published releases are immutable; corrections are new releases. Operational roles attach to accountable mandates rather than named individuals. F1-06 role-collision principles are approved; named staffing, operational enforcement, lifecycle (F1-07), compatibility authority (F1-09), succession, technical controls and release procedure remain open.

**F1-03 — Producer namespace:** **Partially approved (2026-11-26).** Every independently writable Accounting installation/replica has its own stable, non-recycled producer identity. A clone/restore must resolve exclusive ownership before reusing the prior identity; otherwise it receives a new identity with explicit predecessor lineage. Identifier format/generation, global uniqueness assurance, offline clone detection, authentication/trust, and full lifecycle/rotation/recovery/retirement remain open.

**F1-04 — Identity classes:** decide the semantic separation and non-collision rules for Contract, Schema, Profile, Registry Release, Producer, Run, Command, Attempt, Idempotency Key, Outcome, Effect, Artifact and Publication; treat Lineage primarily as typed relationships and Correlation as optional tracing metadata. Approved at semantic identity-class/non-collision level (2026-11-26); details in SYSTEM_ARCHITECTURE.md §32.86 and owner disposition §87. Identifier formats, generation, global uniqueness mechanisms, concrete idempotency/retry/retention policies, state vocabularies and canonical encoding remain open.

**F1-05 — Correlation:** distinguish Correlation ID, Trace ID, Span/Activity ID and typed causation references. Approved at semantic boundary/non-authority level (2026-11-26); correlation is optional by default and has no identity, causation, ordering, deduplication or authorization authority. Technical representation, trace protocol, causal vocabulary and operational controls remain open; see SYSTEM_ARCHITECTURE.md §32.87 and owner disposition §89.

**F1-06 — Role collision:** **Approved (2026-11-26; Option A with four Tier C constraints).** Author self-review/self-approval is prohibited. Reviewer and Approver are separate persons for Tier R and Tier H; Tier H requires three distinct persons for Author, Reviewer and Approver. Reviewer + Approver may be combined only in Tier C for editorial-only, non-normative, non-breaking changes, with explicit collision disclosure and assurance downgrade; the combined person must be independent of the Author and every material candidate/evidence controller. Tier C is prohibited for security, identity, trust, cryptography/evidence assurance, financial meaning, canonicalization, compatibility guarantees, or governance/release authority. Any reasonable ambiguity about semantic or normative impact disqualifies Tier C and requires a higher-assurance path. If independence cannot be established, the candidate remains draft/deferred. See SYSTEM_ARCHITECTURE.md §32.88 and owner disposition §90.1. Named mandates, detailed risk-classification mechanics, emergency runbooks and technical enforcement remain open.

**F1-07 — Registry lifecycle:** **Approved at lifecycle-semantic level (2026-11-26; eight principles).** Candidate and Official Release state machines are separate; approval is exact-digest-bound and distinct from release creation/publication/activation; compatible releases may coexist; rejected candidate revisions are terminal; deprecation/retirement preserve historical resolution; emergency protection is orthogonal; confirmed compromise is permanent for that release; and every emergency action receives retrospective independent review. Detailed transition evidence, operational deadlines/runbooks and technical enforcement remain open. See §91 and SYSTEM_ARCHITECTURE.md §32.89.

**F1-08 — Historical resolution:** authoritative consumers resolve exact immutable registry releases; no floating latest reference may be authoritative.

**F1-09 — Compatibility authority:** approve the role/process that decides whether a change is breaking, backward-compatible or editorial.

### 76.3. F1 exit rule

F1 remains **open** until F1-01 through F1-09 are explicitly approved or explicitly deferred with an owner and trigger. Recommendations in §32.76 do not constitute approval.

**Freeze rule:** §32.76 does not modify PRODUCT_DECISIONS.md and does not authorize schemas, registries, validators, APIs, storage adapters, signing services or production implementation.


## 77. F2 Shared Semantic Vocabulary — Open Decisions (2026-11-26)

**Reference:** SYSTEM_ARCHITECTURE.md §32.77. This is a proposal/decision packet; no F2 item is approved.

### 77.1. Core rule

There is no universal `status` field or enum. Command execution, logical command disposition, business outcome, durable effect, evidence validation, publication, comparison eligibility and profile applicability are separate dimensions with distinct owners.

### 77.2. Owner decisions required

**F2-01 — Status dimensions/ownership:** approve the orthogonal state dimensions and assign the authoritative owner of each.

**F2-02 — Terminality and uncertainty:** define terminality per operation/aggregate, cancellation semantics, timeout/lost-ack behavior and explicit unknown effect disposition.

**F2-03 — Lifecycle history:** decide when append-only lifecycle events are required, how snapshots relate to events, and sequence/gap/reordering semantics.

**F2-04 — Time semantics:** approve occurred_at, recorded_at, observed_at, effective_at, requested_at, execution boundaries, monotonic duration and stream-sequence distinctions; specify requiredness and UTC/precision/clock evidence.

**F2-05 — Missing-value semantics:** distinguish absent, unknown, not applicable and withheld values; define where null is permitted.

**F2-06 — Decimal representation:** choose exact decimal wire grammar, precision/scale bounds and arithmetic constraints; prohibit authoritative binary floating-point use.

**F2-07 — Currency and rounding:** choose currency authority/catalog, minor-unit versus calculation precision, rounding authority/mode/stage and conversion provenance.

**F2-08 — Amount and sign semantics:** define monetary quantity categories and ensure sign is not overloaded as debit/credit side or reversal semantics.

**F2-09 — Idempotency:** define scope, key ownership, request fingerprint, same-key/same-input convergence, changed-input conflict, expiry/reuse and uncertain-outcome reconciliation.

**F2-10 — Error taxonomy:** approve layer-specific error categories and fail-closed treatment of unsupported, not evaluated, invalid, conflict and not-applicable states.

### 77.3. Deferred items

Implementation language, database numeric types, message broker, retry library, exact wire schema, legal currency/precision tables, tax and journal posting policies are not F2 decisions. They remain deferred to the appropriate technical or accounting/legal workstream.

### 77.4. Exit rule

F2 remains **open** until F2-01 through F2-10 are explicitly approved or explicitly deferred with a named owner and trigger. §32.77 recommendations are not approvals and do not authorize schemas, enums, validators, APIs or production behavior.



## 78. F2 Adversarial Semantic Reconciliation — Findings (2026-11-26)

**Reference:** SYSTEM_ARCHITECTURE.md §32.78. Adversarial analysis only; it does not approve F2.

### 78.1. Scenario catalogue

C78-01…C78-24 challenge command/effect uncertainty, concurrent idempotency, changed-input key reuse, expiry, attempt aggregation, cancellation, event/record time, clock skew, stream gaps, monotonic clock scope, snapshot/event divergence, null semantics, binary floating point, precision overflow, rounding order, decimal lexical variants, missing currency, minor-unit/calculation precision, FX provenance, sign/reversal/debit-credit collision, unsupported verification, producer-selected not-applicable and business-success versus posting/publication.

### 78.2. Cross-collision conclusions

- Command status alone cannot define retry safety; effect uncertainty, idempotency identity, retention and reconciliation must be resolved together.
- Timestamp precision does not establish causality or complete history; stream scope, sequence gaps, watermarks and snapshot freshness are separate semantics.
- Exact decimal value, lexical normalization and rounding are separate layers; F2 owns semantic equivalence/arithmetic policy, F3 owns deterministic encoding.
- Currency, conversion provenance, refund/reversal meaning and debit/credit direction cannot be collapsed into a signed number.
- Unsupported/not-evaluated, not-applicable, business success, accounting posting, evidence validation and publication are distinct outcomes.

### 78.3. Candidate invariants

I78-01 no uncertainty laundering; I78-02 stable logical retry identity with distinct attempt identity; I78-03 changed-input conflict; I78-04 no causal order inferred from wall clock; I78-05 explicit stream scope/gap policy; I78-06 qualified snapshots; I78-07 exact monetary value; I78-08 explicit authorized rounding; I78-09 explicit currency identity; I78-10 separate sign/reversal/debit-credit; I78-11 fail-closed assurance; I78-12 profile-owned applicability.

### 78.4. Decisions requiring resolution

F2 owner review must explicitly address indeterminate-effect retry policy, idempotency expiry/reuse, attempt aggregation, cancellation/compensation, sequence/gap/watermark/snapshot semantics, timestamp/clock policy, decimal lexical equivalence, precision/overflow/rounding, currency/defaulting/FX provenance, reversal/sign/journal direction, verifier unsupported behavior and applicability authority.

### 78.5. Proof obligations

Relevant profiles require reviewable tests for concurrent idempotency, changed-input conflict, lost-ack/crash recovery, expiry boundaries, attempt aggregation, event ordering/gaps, clock skew, snapshot divergence, exact decimal round-trip, precision/rounding, FX provenance and fail-closed verifier/applicability behavior.

**Status:** F2 remains open. C78-* and I78-* are local analysis labels, not frozen registry identifiers. No schema, validator, harness, production behavior, journal rule or tax policy is approved. §32.79 should consolidate F2 decisions and distinguish F2 semantics from F3 encoding.


## 79. F2 Consolidated Owner Decision Packet (2026-11-26)

**Reference:** SYSTEM_ARCHITECTURE.md §32.79. This consolidates F2-01…F2-10 into eight review groups. Recommendations remain proposals; F1 and F2 remain open.

### 79.1. Consolidated groups

- **F2-G1 — State dimensions, ownership and terminality:** F2-01, F2-02 and state/error boundaries. Recommendation: orthogonal state dimensions, operation-scoped terminality, explicit unknown effect.
- **F2-G2 — Retry identity, idempotency and uncertain effects:** F2-09 and related F2-02/F2-10. Recommendation: stable scope/key/fingerprint, changed-input conflict, distinct attempt identity, reconciliation after lost acknowledgement; no generic exactly-once claim.
- **F2-G3 — Cancellation, compensation and reversal:** C78-07/C78-21 findings. Recommendation: cancellation intent/outcome and compensating effects remain explicit; never rewrite completed effects or encode all reversals as negative values.
- **F2-G4 — Time, event history and snapshot consistency:** F2-03/F2-04/F2-05 time semantics. Recommendation: distinct time concepts, no causal inference from wall clock, scoped sequences, profile-specific lifecycle, qualified snapshots.
- **F2-G5 — Decimal value, precision and rounding:** F2-06 and rounding aspects of F2-07. Recommendation: exact decimal, no authoritative binary float, explicit precision/overflow/rounding policy.
- **F2-G6 — Currency, monetary categories and conversion:** F2-07/F2-08 currency semantics. Recommendation: explicit currency, distinct calculation/settlement precision, preserve source and converted values with FX provenance.
- **F2-G7 — Presence, null, unknown and applicability:** F2-05/F2-10. Recommendation: distinguish missing-value states; pinned-profile authority determines applicability.
- **F2-G8 — Error taxonomy and cross-domain dispositions:** F2-10 and F2-01 boundaries. Recommendation: layer-specific errors; business success is not posting, evidence validation or publication.

### 79.2. F2/F3 separation

F2 owns meanings, authorities, transitions, arithmetic and recovery guarantees. F3 owns deterministic syntax/encoding: exact field names, enum tokens, schema constraints, lexical grammars, canonical normalization and bytes. If an encoding choice changes meaning, return it to F2.

### 79.3. Review order

G1 → G2 → G3 → G4 → G5/G6 → G7 → G8. F1 ownership/authority remains a dependency. Groups may be researched before F1 approval, but no authoritative registry/producer assignment is inferred.

### 79.4. Permitted and prohibited work

Permitted: provisional F3 alternatives, traceability analysis, profile impact mapping and separate official legal/currency research. Prohibited: frozen enums/schema/canonical bytes, exactly-once claims, universal precision/rounding/currency defaults, journal/tax/settlement implementation or unsupported assurance claims.

### 79.5. F2 exit

All eight groups need explicit approval or named deferral/owner/trigger; F1 dependencies must be resolved or explicitly scoped; C78 scenarios and I78 invariants must map to accepted rules or documented exceptions; profile and proof obligations must be traceable; jurisdiction-specific legal/tax rules must remain outside generic contracts unless separately owned.

**Status:** No F2 group approved. §32.80 next: build a complete traceability/coverage matrix across G1–G8, F2-01…F2-10, C78-01…C78-24, I78-01…I78-12 and proof obligations.


## 80. F2 Traceability and Coverage Matrix

**Reference:** SYSTEM_ARCHITECTURE.md §32.80. This is a traceability/gap analysis, not an approval or test execution report.

### 80.1. Traceability
G1–G8 preserve the original F2-01…F2-10 identifiers:
- G1: F2-01/F2-02/part F2-10 — status dimensions, ownership, terminality.
- G2: F2-09/parts F2-02 and F2-10 — idempotency, retries and uncertain effects.
- G3: cross-cutting F2-01/F2-02/F2-08/F2-10 — cancellation, compensation and reversal.
- G4: F2-03/F2-04/time-related F2-05 — time, history, ordering and snapshots.
- G5: F2-06/rounding part F2-07 — exact decimal and rounding.
- G6: F2-07/currency and amount parts F2-08 — currency and FX.
- G7: F2-05/applicability part F2-10 — missingness and applicability.
- G8: F2-10/status boundaries F2-01/F2-02 — errors and cross-domain dispositions.

### 80.2. C78 coverage
All C78-01…C78-24 are mapped to at least one G group and all I78-01…I78-12 have at least one mapped scenario. This is identifier coverage only, not proof completeness:
- C78-01…07 cover command/effect/idempotency/cancellation (G1–G3/G8).
- C78-08…12 cover time, event order and snapshots (G1/G4).
- C78-13 and C78-22…23 cover missingness, applicability and verifier support (G7/G8).
- C78-14…21 cover decimal, rounding, currency, FX and reversal (G3/G5/G6).
- C78-24 covers the separation of business outcome, posting, evidence and publication (G1/G8).

### 80.3. Proof gaps
Mandatory before F2 freeze:
- P80-04 key expiry and delayed replay boundary;
- P80-06 cancellation/compensation races and effect lineage;
- P80-10 decimal overflow/range behavior;
- P80-16 dedicated error taxonomy/provider-code mapping adversarial cases;
- P80-18 cross-process/replica key scope and F1 namespace authority;
- P80-21 profile-specific presence/null rules;
- P80-22 operation-specific retry safety matrix.

Deferred only with an explicit owner and scope: P80-20 jurisdiction-specific currency catalog/versioning and legal rules. P80-19 lexical grammar is F3, while F2 must settle semantic decimal equivalence first. Journal direction/posting rules remain outside this F2 packet.

### 80.4. Owner review
G1 requires semantic/domain contract ownership; G2 command/effect protocol and security ownership; G3 domain event/accounting policy ownership; G4 evidence/time ownership; G5 monetary semantics ownership; G6 currency/FX data ownership; G7 contract/profile and independent verifier ownership; G8 error taxonomy and domain ownership. These are required roles, not assigned people.

**Status:** F2 is not ready to freeze. No group is approved. F1 remains open. §32.81 should add adversarial supplements for the seven mandatory gaps, then update coverage. No schema, registry, validator, harness or runtime implementation is authorized.


## 81. Adversarial Supplements for Seven Mandatory F2 Gaps

**Reference:** SYSTEM_ARCHITECTURE.md §32.81. The seven P80 gaps now have 41 uniquely numbered local scenarios S81-01…S81-41. These are proposed proof cases, not executed tests or approved policies.

### 81.1. Supplements
- **P80-04 — Idempotency expiry:** S81-01…06 cover exact expiry boundaries, lost acknowledgement, delayed replay, key reuse, replica races and tombstone/privacy. Expiry must not imply no prior effect.
- **P80-06 — Cancellation/compensation:** S81-07…13 cover dispatch races, executed effects, late callbacks, duplicate compensation, partial effects and indeterminate cancellation. Cancellation is not rollback; compensation is a new linked effect.
- **P80-10 — Decimal bounds:** S81-14…20 cover integer/fractional overflow, intermediate precision, underflow, lexical equivalence, rounding stage and producer/receiver profile mismatch. No silent truncation or conversion to float.
- **P80-16 — Error taxonomy:** S81-21…27 cover unknown provider codes, operation-specific retryability, auth-layer errors, duplicate conflicts, malformed response after dispatch and historical mapping versions. Unknown codes cannot default to success or safe retry.
- **P80-18 — Namespace/scope:** S81-28…34 cover multiple devices/replicas, namespace rotation, cloned outbox, restore/reinstall and unknown/revoked authority. F1 remains a prerequisite for global uniqueness claims.
- **P80-21 — Missingness:** S81-35…41 cover absent, explicit null, withheld, producer-declared not-applicable, version changes, falsy values and redacted derivatives. Requiredness is profile-owned.
- **P80-22 — Retry safety:** operation classes distinguish read-only, idempotent, non-idempotent, conditionally idempotent, compensatable, local transactional, outbox/inbox and unknown operations. Retry permission is operation- and phase-specific.

### 81.2. Cross-gap interactions
Expiry × unknown effect; expiry × replica race; cancellation × retry; compensation × duplicate delivery; overflow × retry; unknown provider error × retry; namespace rotation × offline outbox; null × redaction; provider dedupe expiry × local retry; and business success × posting failure are explicitly mapped in §32.81.9.

### 81.3. Closure conditions
Each gap remains open until an owner role, approved semantic rule/profile scope, rationale, scenario/invariant traceability, proof method and applicable privacy/retention review exist. A written scenario is not a passing test.

### 81.4. Current disposition

| Gap | Supplement | Status |
|---|---|---|
| P80-04 | S81-01…06 | Open |
| P80-06 | S81-07…13 | Open |
| P80-10 | S81-14…20 | Open |
| P80-16 | S81-21…27 | Open |
| P80-18 | S81-28…34 | Open |
| P80-21 | S81-35…41 | Open |
| P80-22 | Retry class matrix and cross-gap interactions | Open |

**Status:** Seven gaps have proof designs, not closure. No durations, numeric limits, provider semantics, error enums, namespaces, JSON nullability, retry counts, journal rules or tax policies are approved. F1/F2 remain open. §32.82 next: cross-gap consistency review, minimum first-profile boundaries and consolidated approve/defer/reject owner sheet.


---

## 82. Cross-Gap Consistency and First-Profile Owner Decisions (2026-11-26)

**Reference:** SYSTEM_ARCHITECTURE.md §32.82. This is a consistency review and owner decision packet, not approval. F1 and F2 remain open; no first profile, schema, runtime policy, or production accounting rule is frozen.

### 82.1. Verified evidence correction

The §81 scenario tables contain **41** unique numbered scenarios, not 35: P80-04 has 6 (S81-01…06), and P80-06, P80-10, P80-16, P80-18 and P80-21 each have 7 (S81-07…41). P80-22 is represented by an operation-class retry matrix and cross-gap interactions, not a further numbered S81 range. The earlier count of 35 is corrected. These remain proposed proof designs, not executed tests.

### 82.2. Cross-gap consistency decisions still required

| ID | Consistency boundary | Proposed rule | Status / dependency |
|---|---|---|---|
| CG82-01 | Identity, namespace, idempotency and expiry | Keep producer/command/attempt/idempotency/effect identities separate; expiry never proves non-execution or safe key reuse | Open; F1-01…04, F2-G2 |
| CG82-02 | Local versus provider deduplication | Local retention cannot extend provider dedupe guarantees; reconcile after provider-window expiry or uncertain effect | Open; F2-G2/G8 and provider evidence |
| CG82-03 | Error versus retry authorization | Error mapping alone never authorizes a side-effect retry; unknown errors fail closed | Open; F2-G1/G2/G8 |
| CG82-04 | Cancellation and compensation | Cancellation is intent; compensation is a new idempotent, linked effect; preserve partial effects | Open; F2-G1/G2/G3 |
| CG82-05 | Decimal and replay fingerprint | Separate semantic amount, lexical form, canonical bytes and fingerprint; no silent rounding or float conversion | Open; F2-G2/G5 and F3 |
| CG82-06 | Missingness, applicability and redaction | Keep absent/null/unknown/not-applicable/withheld distinct; redacted derivatives do not inherit unsupported completeness | Open; F2-G7/G8 and F5/F7 |
| CG82-07 | Time, expiry and retention | No client-clock expiry or wall-clock causality; authoritative time and retention start event must be specified | Open; F2-G2/G4 and F7 |
| CG82-08 | External success and accounting posting | External effect success and local posting failure are separate; posting repair must not repeat the external effect | Open; F2-G1/G2/G8 and Accounting Core |
| CG82-09 | Cancellation, retry and compensation | Original command retry, cancellation retry and compensation are distinct operations with separate identities/rules | Open; F2-G2/G3/G8 |
| CG82-10 | Provider mapping history | Version provider-code mappings; preserve original observation and mapping version; unknown codes remain unknown | Open; F2-G8 and F1 compatibility authority |
| CG82-11 | Multi-device/offline identity | No global uniqueness or cross-replica convergence claim before producer authority and restore/clone lifecycle are approved | Open; F1-01…04 |
| CG82-12 | Overflow and compensation amount | Overflow rejects; compensation preserves original amount/currency evidence and links to exact effect | Open; F2-G3/G5/G6 |

### 82.3. Candidate first conformance/evidence profile boundary

A narrow first profile may test pinned contract versions, orthogonal identities/statuses, same-key convergence, changed-input conflict, lost acknowledgement, expiry races, unknown-effect handling, cancellation/compensation lineage, exact-decimal overflow rejection, profile-owned missingness, distinct time concepts, and separation of external success from local posting failure.

It must explicitly exclude global producer uniqueness, exactly-once external execution, automatic retry after unknown effects/errors, unverified provider guarantees, frozen schema/enums/nullability/canonical bytes, universal numeric or rounding limits, currency/FX defaults, production journal mapping, tax/legal conclusions, and production payment execution.

This is a candidate scope only. F1 authority and applicable F2 semantics must be approved or explicitly deferred with an owner, trigger and capability exclusion before the profile can be frozen. No deferral may silently change the meaning of identity or retry guarantees.

### 82.4. Owner decision sheet

For each item, choose **Approve**, **Defer**, or **Reject**. A deferral requires an owner role and review trigger. A rejection requires replacement wording and rationale. No item below is approved by its inclusion here.

| Decision | Subject | Recommended direction (proposal) | Current status |
|---|---|---|---|
| F1-01 | Identifier authority/namespace | PinMarket organization-level ecosystem authority; not the Marketplace application; Accounting has no competing namespace authority; concrete URI/domain deferred | Partially approved; URI/control evidence open |
| F1-02 | Registry/release authority | PinMarket organization owns Registry; maintenance separated from release approval; recorded authorized approval after independent review; immutable releases | Approved; detailed role collision/lifecycle/compatibility and operational controls open |
| F1-03 | Producer namespace | Stable, non-recycled identity per independent writer; no ambiguous concurrent clone/restore reuse; fork with predecessor lineage when exclusivity is unproven | Partially approved; format, global uniqueness assurance, offline detection, trust and full lifecycle open |
| F1-04 | Identity classes | Separate definition/governance, producer/execution, command/attempt, outcome/effect, idempotency, evidence/publication identities; model lineage primarily as relationships | Approved at semantic/non-collision level; technical construction remains open |
| F1-05 | Correlation | Distinguish correlation, trace, span/activity and typed causation; optional grouping metadata with no identity/causation/order/dedup/auth authority | Approved at semantic/non-authority level; technical representation remains open |
| F1-06 | Role collision | Act-level independence, permitted role combinations, assurance tiers and collision consequences | Approved at semantic governance-policy level in §32.88 / owner disposition §90.1; operational enforcement and named mandates remain open |
| F1-07 | Registry lifecycle | Immutable lifecycle with explicit review/activation/deprecation/retirement | Open |
| F1-08 | Historical resolution | Exact immutable release resolution; no authoritative floating latest | Open |
| F1-09 | Compatibility authority | Named role/process for breaking, compatible and editorial changes | Open |
| F2-G1 | State dimensions/terminality | Orthogonal dimensions with separate owners; unknown effect remains explicit | Open |
| F2-G2 | Idempotency/expiry/uncertain effect/retry | Stable scope and fingerprint; changed-input conflict; reconcile before unsafe retry | Open |
| F2-G3 | Cancellation/compensation/reversal | Preserve original effect; compensation is a new linked effect | Open |
| F2-G4 | Time/history/snapshots | Distinct time semantics and scoped sequence/gap policy | Open |
| F2-G5 | Decimal/precision/rounding | Exact decimal; explicit bounds/overflow; rounding only by approved authority | Open |
| F2-G6 | Currency/conversion | Explicit currency and conversion provenance; no implicit default | Open |
| F2-G7 | Missingness/applicability | Distinct missingness states; pinned profile owns applicability | Open |
| F2-G8 | Error/cross-domain disposition | Layered errors; unknown provider codes fail closed; business success is not posting or publication | Open |

**Recommended decision order:** F1-01…04, then F1-05…09, then F2-G1…G4, then F2-G5/G6, then F2-G7/G8. F2 analysis may continue, but no F1-dependent global guarantee may be frozen early.

### 82.5. Freeze and work boundary

- F1: open.
- F2: open.
- First conformance/evidence profile: candidate only.
- F3 schemas/canonical encoding: not authorized.
- No tests are claimed as executed by the S81 scenario catalogue.
- No provider retry behavior, production posting policy, debit/credit mapping, tax treatment or legal retention period is approved.
- This evidence-contract work does not replace the separate Accounting Core Journal Posting Patterns workstream.

**Next step:** owner dispositions for F1/F2, followed by traceability updates and F3 only for approved semantics. PRODUCT_DECISIONS.md remains unchanged until an explicit owner approval is received.

## 83. F1-01 Owner Disposition — PinMarket Organization Namespace Governance (2026-11-26)

**Reference:** SYSTEM_ARCHITECTURE.md §32.83 and PRODUCT_DECISIONS.md §19.

### 83.1. Explicitly approved rule

The owner approved the following bounded F1-01 direction:

- The **PinMarket organization** is the ecosystem-level governance authority for the namespace and official contract/identifier registry.
- “PinMarket organization” means the accountable organization/project authority for the ecosystem; it does **not** mean the Marketplace application, its runtime, or its database.
- Accounting does not establish a separate competing namespace authority. Accounting, Inventory, Marketplace, Logistics, and future products remain independent products and bounded contexts under the shared governance framework.
- Governance ownership does not transfer ownership of product/business data, create shared runtime or database requirements, or make Accounting dependent on Marketplace connectivity or membership.
- Issued identifiers must remain stable and resolvable through repository, hosting, domain, infrastructure, and organizational changes. Authority transfer must be explicit, authenticated, auditable, and preserve historical resolution.

### 83.2. Explicitly deferred items

F1-01 is **partially approved**, not fully closed. The following remain open:

1. Concrete URI/domain and namespace syntax.
2. Evidence that the relevant organization controls and can maintain the chosen domain/identifier authority.
3. Long-term renewal, custody, recovery, and transfer arrangements.
4. Legal-entity mapping and named accountable operational roles, coordinated with F1-02 and F1-06.
5. Whether any formal URN registration is needed; no observed URN-like value is treated as registered.

**Deferral owner:** PinMarket organization owner / project owner, with technical architecture support.

**Review trigger:** Before publishing any authoritative namespace identifier, schema, profile, or registry release; revisit earlier if organizational/legal ownership or domain-control assumptions change.

### 83.3. Remaining F1 boundary

F1-01 approval does not approve F1-02…F1-09, producer global uniqueness, identity lifecycle details, role combinations, registry lifecycle, immutable release workflow, compatibility authority, any schema/canonical encoding, or F2 semantic decisions. F1 remains open until its remaining decisions are approved or explicitly deferred under the F1 exit rule.

## 84. F1-02 Owner Disposition — Registry Ownership and Official Release Governance (2026-11-26)

**Reference:** SYSTEM_ARCHITECTURE.md §32.84 and PRODUCT_DECISIONS.md §20.

### 84.1. Explicitly approved rule

The owner approved the following F1-02 governance model:

- The **PinMarket organization** is the accountable owner of the ecosystem-wide official contract/identifier Registry and retains ultimate responsibility for its integrity, continuity, and authoritative publication.
- **Registry maintenance** and **official release approval** are separate responsibilities. A Registry Maintainer can curate records, prepare changes, preserve history, and operate tooling; maintenance access alone does not grant authority to publish an official release.
- Every official release requires a recorded approval by an authorized Release Approver after required review evidence is available. The approval must be attributable, auditable, and bound to the exact immutable release artifact.
- Independent review is required before official release. This does not imply four separate people or organizations; permitted combinations, exceptions, and assurance consequences are resolved under F1-06 and release-risk policy.
- Published releases are immutable. Corrections and changes are issued as new releases while preserving prior artifacts and historical resolution.
- Operational responsibilities attach to accountable roles/mandates, not named individuals, to preserve continuity through personnel changes.

### 84.2. Open implementation and governance details

F1-02 approval does not decide:

1. Exact role combinations, separation-of-duty exceptions, and assurance downgrades (F1-06).
2. Registry lifecycle and state transitions (F1-07).
3. Compatibility authority and breaking-change classification (F1-09).
4. Named people, staffing, succession, emergency procedures, or legal mandates.
5. Authentication, signatures, key custody, approval evidence format, publication tooling, and technical enforcement.
6. Exact review depth by release risk and the operational workflow.

**Owner:** PinMarket organization / project owner.

**Review trigger:** Before the first authoritative Registry release, and whenever role assignments, organizational authority, or release-risk policy changes.

### 84.3. F1 status and non-implications

F1-02 is **approved at governance-model level**. F1-01 remains partially approved because the concrete namespace URI/domain and durable-control evidence are deferred. F1-03…F1-09 remain open, including detailed role-collision rules, lifecycle, and compatibility authority.

This decision does not authorize a production registry, schema, canonical encoding, signing implementation, release automation, or any authoritative publication.

## 85. F1-03 Owner Disposition — Producer Identity Boundary (2026-11-26)

### 85.1. Approved foundational invariant

The owner approved this bounded rule:

1. Every independently writable Accounting installation/replica has its own stable, non-recycled producer identity.
2. An identity must not be silently shared by simultaneously writable clones or restores.
3. A copied/restored instance may resume under the prior producer identity only after exclusive continuity/ownership is established.
4. If exclusive continuity cannot be established, the instance must receive a new producer identity and preserve an explicit lineage relationship to the predecessor.
5. A producer identifies an independent writer, not a person, store, legal entity, hardware fingerprint, process, or database file. Multiple coordinated processes sharing one local database may share its producer identity; independent writable replicas may not.

### 85.2. Unresolved design obligations

This partial approval does not settle:

- Identifier format, entropy/bit length, generation algorithm, or collision-handling procedure.
- Whether and how a central Registry can recognize producer identities, given offline-first operation.
- The assurance level of probabilistic uniqueness versus any stronger registration/coordination mechanism.
- How a clone is detected when two exact copies are offline and no trusted external signal is available.
- Backup/restore exclusivity proof, split-brain recovery, identity fork, and lineage representation.
- Authentication, attestation, device binding, signing keys, producer trust, revocation, retirement, rotation, transfer, and recovery.
- Sequence allocation, causal ordering, idempotency scope, and exactly-once claims; these remain separate semantic decisions (including F2-G2).

**Critical feasibility boundary:** Two bit-for-bit identical copies that are both offline cannot, from their copied local state alone, reliably know that the other copy exists. Therefore no design may promise automatic clone detection or globally coordinated uniqueness in this case without an additional trusted coordination or hardware/operational assumption. The safe default under unresolved identity duplication is to prevent ambiguous reuse, not to guess.

### 85.3. F1 status and non-implications

F1-03 is **partially approved at the identity-boundary/invariant level**. The identifier construction, global uniqueness assurance, offline clone detection, trust model, and complete producer lifecycle remain open. This does not authorize a producer registry implementation, global sequence service, schema, canonical encoding, or runtime behavior.

**Owner:** PinMarket organization / project owner, with Accounting architecture ownership for product-level semantics.

**Review trigger:** Before claiming cross-device/global uniqueness, enabling clone/restore production workflows, or freezing the first producer-aware conformance profile.

## 86. F1-04 Owner Decision Packet — Identity-Class Separation (2026-11-26)

**Reference:** SYSTEM_ARCHITECTURE.md §32.86.

The proposal separates Contract, Schema, Profile, Registry Release, Producer, Run, Command, Attempt, Idempotency Key, Outcome, Effect, Artifact, and Publication semantics. It treats Lineage primarily as typed relationships rather than a core object identity by default, and Correlation ID as optional tracing/grouping metadata rather than an identity or causal proof.

The proposed invariants require explicit uniqueness scope and authority; stable Command identity across retries; a distinct Attempt per execution; independent Effect identity for actual/partial/compensating side effects; Idempotency Key scoped to operation semantics and retention; exact immutable definition resolution; separation of artifact identity/content digest/publication; typed lineage edges; and no use of clocks or correlation metadata as identity, causality, or ordering proof.

**Owner status:** Approved (2026-11-26) at semantic identity-class and non-collision-invariant level. Identifier construction, uniqueness mechanisms, concrete scopes/retention, state vocabularies and canonical encoding remain open.

**Out of scope:** identifier syntax or generation, UUID/ULID selection, global uniqueness guarantees, producer trust and clone handling, concrete idempotency scope/expiry/retry rules, state vocabularies, timestamps/sequence/retention policy, canonical encoding, signatures, schemas, journal posting, tax, or statutory rules.

**Dependencies:** F1-03, F1-05, F1-08; F2-G1…G4 and G8; F3.

## 87. F1-04 Owner Disposition — Identity-Class Separation (2026-11-26)

The owner approved the F1-04 proposal in SYSTEM_ARCHITECTURE.md §32.86. The approval covers the distinct semantic classes Contract, Schema, Profile, Registry Release, Producer, Run, Command, Attempt, Idempotency Key, Outcome, Effect, Artifact, and Publication; Lineage primarily as typed relationships; Correlation as optional tracing metadata; and the explicit-scope/non-collision rules, stable command across retries, distinct attempts, independent effect identity, exact immutable definition resolution, and separation of artifact/content/publication identity.

The approval is bounded to semantic identity and non-collision rules. Identifier syntax/generation, UUID/ULID, bit length, global uniqueness, producer trust/clone lifecycle, concrete idempotency scope/expiry/retry, state vocabularies, causal ordering/sequence/retention, canonical encoding/signatures/schema, and accounting/legal policies remain open or separately governed.

**Status:** F1-04 approved at semantic level; no identifier format, schema, canonical encoding, or implementation authorized.

## 88. F1-05 Owner Decision Packet — Correlation and Trace Semantics (2026-11-26)

**Reference:** SYSTEM_ARCHITECTURE.md §32.87.

The proposal distinguishes Correlation ID (business/operational grouping), Trace ID (observability trace), Span/Activity ID (one trace activity), and typed causation references (explicit causal links to exact identified objects). Correlation is optional unless a versioned operation/profile requires it. Shared correlation does not prove identity, causation, ordering, deduplication, authorization, or effect existence. The proposal also requires explicit issuer/scope understanding, controlled propagation of untrusted metadata, privacy minimization, and resilience when correlation is missing or malformed.

**Owner status:** Approved (2026-11-26) at semantic boundary and non-authority level. Technical representation, observability protocol, causal vocabulary, and operational controls remain open.

**Out of scope:** schema/field names, identifier format/generation, trace vendor/protocol/sampling, propagation headers, causal relation vocabulary and sequence rules, retention/access/redaction implementation, idempotency/retry semantics, canonical encoding and signatures.

**Dependencies:** F1-04; F2-G1…G4 and G8; F3.

## 89. F1-05 Owner Disposition — Correlation and Trace Semantics (2026-11-26)

The owner approved the proposal in SYSTEM_ARCHITECTURE.md §32.87. The approval covers the distinction among Correlation ID, Trace ID, Span/Activity ID and typed causation references; correlation optionality by default; no identity, causation, ordering, deduplication or authorization authority; explicit issuer/scope understanding; controlled propagation of untrusted metadata; privacy minimization; and resilience when correlation is absent or malformed.

The approval does not select schema fields, identifier format/generation, trace protocol/vendor/sampling, propagation headers, causal relation vocabulary, sequence/event-time policy, retention/access/redaction implementation, idempotency/retry semantics, canonical encoding, signatures, or implementation.

**Status:** F1-05 approved at semantic boundary and non-authority level. Technical and operational details remain open.

## 90. F1-06 Owner Decision Packet — Role Collisions and Assurance (2026-11-26)

**Reference:** SYSTEM_ARCHITECTURE.md §32.88.

The proposal defines Contract Author, Registry Maintainer, Independent Reviewer, Release Approver, and accountable Registry Owner acts. It evaluates conflicts against actual contribution/control of the exact candidate, not job title alone. It prohibits author self-review and self-approval; proposes separate reviewer and approver for standard/high-risk releases; and considers a narrowly constrained, disclosed lower-assurance path for low-risk editorial-only changes where reviewer and approver are the same person but independent from the author. High-risk changes require author, reviewer, and approver to be distinct persons. If independence cannot be met, the candidate remains draft/deferred rather than being represented as an official approved release.

**Owner status:** Open — proposal only. No approval is implied.

**Key owner choices:** accept/revise the collision matrix; decide whether any Tier C official release is acceptable; define risk classification and whether Tier H needs additional approval; decide emergency protective-action boundaries.

**Out of scope:** named staffing, legal mandates, identity proofing, signatures/key custody, Registry lifecycle (F1-07), compatibility authority (F1-09), operational runbooks, and publication implementation.

### 90.1. Owner disposition — F1-06 (2026-11-26)

**Decision:** Approved — Option A, with the four additional constraints recorded in SYSTEM_ARCHITECTURE.md §32.88 and PRODUCT_DECISIONS.md §24.

The owner approves Tier C only for editorial-only, non-normative, non-breaking changes; excludes security, identity, trust, cryptography/evidence assurance, financial meaning, canonicalization, compatibility guarantees and governance/release authority; requires the combined Reviewer/Approver to be independent of the Author and every material candidate/evidence controller; and requires any reasonable ambiguity about impact to disqualify Tier C in favor of a higher-assurance path with separate Reviewer and Approver.

**Disposition:** F1-06 is closed at the semantic governance-policy level. Tier R and Tier H retain separate Reviewer and Approver; Tier H requires distinct Author, Reviewer and Approver. Lack of qualifying independence means draft/deferred, not official approval.

**Still open / out of scope:** named staffing and mandates, legal authority, identity proofing, signatures/key custody, detailed operational risk-classification procedures, emergency runbooks, Registry lifecycle (F1-07), compatibility authority (F1-09), technical enforcement and publication implementation. This approval does not authorize a production Registry or release workflow.

## 91. F1-07 Owner Decision Packet — Official Registry Release Lifecycle (2026-11-26)

**Reference:** SYSTEM_ARCHITECTURE.md §32.89.

**Status:** Closed at lifecycle-semantic level by owner approval (2026-11-26); detailed mechanics remain open and separately scoped. No Registry or release workflow is authorized.

**Owner disposition (2026-11-26): Approved — eight principles.** The owner approved: (1) separate Candidate and Official Release state machines; (2) exact-digest approval and separation of approval, release creation/publication, and activation; (3) concurrent Active releases where compatibility policy permits; (4) terminal rejection for the exact candidate revision, with material revision creating a new linked candidate; (5) prospective deprecation/retirement while preserving exact historical resolution; (6) orthogonal emergency protective disposition; (7) independent clearance for precautionary restrictions and permanent non-restoration of a confirmed-compromised release, replaced only by a new identity with typed lineage; and (8) retrospective independent review of every emergency action, with deadline/runbook deferred.

**Not approved by this disposition:** detailed transition evidence/authority specification in owner choice 9; F1-08 exact historical-resolution mechanics; F1-09 compatibility authority; operational mandates, technical enforcement, schemas, APIs, storage, publication/recovery implementation, and production Registry. These remain separate work.

### 91.1. Core distinction

Decide the lifecycle of:
- a mutable candidate revision under preparation/review;
- an immutable official Registry Release bound to an exact digest;
- append-only lifecycle/disposition history for that release.

A candidate is frozen when submitted for review. Material changes create a new candidate revision and invalidate affected review/approval. An official release is never edited in place.

### 91.2. Proposed normal lifecycle

These are two linked state machines, not one linear status sequence.

**Candidate revision:** `Draft → InReview → Approved`, with `ChangesRequested`, `Rejected` (terminal for that revision), and `Deferred/Held` as explicit dispositions. Material edits after review submission create a new candidate revision and invalidate affected review/approval. Approval is bound to the exact candidate digest.

**Official immutable release:** created only from an Approved candidate. Its normal lifecycle is `Active → Deprecated → Retired`. Publication/activation is a separate authorized event after approval. Approval does not itself create or activate a release. Multiple compatible releases may be Active concurrently; no floating `latest` pointer is authoritative.

Multiple immutable releases of one contract family may be Active concurrently where compatibility and consumer policy allow. No floating `latest` pointer is authoritative.

### 91.3. Proposed state semantics

- **Draft:** mutable preparation; never authoritative.
- **InReview:** frozen candidate revision under independent challenge.
- **Approved:** exact candidate digest has required review and attributable authorized release approval.
- **Active:** immutable approved release has passed activation/publication gates and may be selected for new authoritative references under policy.
- **Deprecated:** discouraged for new adoption, but remains valid and exactly resolvable for historical use; reason, effective date, and migration path should be recorded.
- **Retired:** not eligible for new adoption/selection; remains resolvable for audit and historical interpretation.
- **Rejected:** candidate revision did not become an official release; terminal for that revision.

### 91.4. Immutability and lineage

Lifecycle transitions are append-only, attributable events. A mutable current-state projection is acceptable only if it is reconstructible from authoritative history. Deprecation/retirement do not rewrite prior references or invalidate historical evidence. A replacement/successor is linked to the exact predecessor by a typed relation. Corrections after approval/publication require a new release identity; the old artifact and its evidence remain preserved.

### 91.5. Emergency protection proposal

Keep emergency restriction/compromise as an orthogonal protective disposition, not a normal lifecycle state. It may block new use or warn consumers while preserving the release's normal lifecycle and exact history; it cannot approve a new release or mutate an old one.

**Recommended restoration rule:** a precautionary restriction based on suspicion may be cleared only after documented independent review concludes the suspicion was unfounded or adequately contained. Confirmed compromise of integrity, authenticity, or trustworthiness is permanent for that exact release; it cannot be restored to trusted/Active. A replacement requires a new release identity and full applicable governance path, with typed lineage to the compromised release. Every emergency action receives retrospective independent review; the deadline and operational runbook remain open for governance.

### 91.6. Owner choices

1. Accept/revise the two linked state machines: Candidate (Draft, InReview, ChangesRequested, Approved, Rejected, Deferred/Held) and Official Release (Active, Deprecated, Retired).
2. Accept exact-digest approval, and separate approval, immutable release creation/publication, and activation.
3. Confirm concurrent Active releases are permitted subject to compatibility policy (recommended: yes).
4. Accept terminal Rejected candidate disposition; material revision creates a new linked candidate.
5. Confirm deprecation/retirement restrict future adoption without destroying exact historical resolution.
6. Accept orthogonal emergency protective disposition, not a normal lifecycle state.
7. Adopt/revise the recommended restoration rule: precautionary restrictions may be cleared only after documented independent review; confirmed compromise is permanent for that exact release and requires a new release identity.
8. Require retrospective independent review of every emergency action; defer the deadline and operational runbook.
9. Confirm transition evidence and authority boundaries; defer technical enforcement and implementation.

**Adversarial proof obligations:** reject official resolution of Draft/Rejected candidates; bind approval to exact digest; prohibit activation before approval; prevent conflicting concurrent transitions; preserve multiple active versions without mutable latest authority; preserve historical resolution after deprecation/retirement; preserve predecessor history on supersession; prevent emergency actions from authorizing new releases; and fail closed on missing independence or unresolved material objections.

**Out of scope:** F1-08 exact historical-resolution mechanics; F1-09 compatibility authority; producer lifecycle; F5 trust-level design; F6 publication/recovery implementation; F7 retention/privacy; staffing, identity proofing, signatures/key custody, schema, storage/API/ORM, and production Registry.



## 92. F1-08 Owner Decision Packet — Exact Historical Resolution (2026-11-26)

**Reference:** SYSTEM_ARCHITECTURE.md §32.90.

**Status:** Closed at semantic level by delegated high-sensitivity architecture disposition (2026-11-26). No reference encoding, resolver API, cache, schema, or implementation is approved.

**Disposition (2026-11-26): Approved — all eight choices in §92.2.** Exact typed immutable release identity is the only authoritative historical reference; integrity binding is required; historical resolution is separate from prospective selection; Deprecated/Retired releases remain historically resolvable with no successor substitution; resolution failures remain explicit and never silently fall back; offline resolution requires a locally verifiable exact artifact; trust/protective status is distinct from identity/integrity and permission to use; and business records preserve exact release references without transferring ownership to the Registry.

The approval is semantic only. Identifier/URI format, digest algorithm/canonicalization/signatures, schema/API/database, resolver/cache implementation, F1-09 compatibility authority, F5 trust/offline risk, F6 publication/replication/recovery, and F7 retention/privacy remain separate.

### 92.1. Core decision

An authoritative historical reference must identify one exact typed immutable Registry Release. It must not identify only a contract family, version range, alias, mutable URL, branch, channel, or floating `latest`. Resolution must verify the exact artifact against its integrity binding and must never silently substitute another release.

Historical resolution (“which exact release did this past operation use?”) is distinct from prospective selection (“which release may a new operation use now?”). Prospective selection must pin its chosen exact release before the resulting operation becomes authoritative.

### 92.2. Proposed owner choices

1. **Exact reference:** approve exact typed immutable release identity as the only authoritative historical reference; family/range/alias/latest are not historical authority.
2. **Integrity binding:** require an integrity binding, proposed as a content digest, to be checked against the exact artifact; defer algorithm and encoding.
3. **Historical versus prospective:** keep historical resolution separate from current selection; pin the selected exact release before authoritative operation.
4. **Lifecycle history:** keep Deprecated and Retired releases resolvable for historical interpretation; never auto-follow successor lineage.
5. **Explicit failure:** distinguish missing, ambiguous, unavailable, unsupported, integrity-failing, and trust-restricted outcomes; no silent fallback.
6. **Offline:** allow offline exact resolution only from a locally available artifact whose exact identity and integrity can be verified; otherwise preserve the reference and defer/fail closed.
7. **Trust separation:** distinguish artifact identification/integrity from trust/protective status and permission to use.
8. **Business-record pinning:** retain exact release references in business records and derived evidence without transferring business-record ownership to the Registry.

### 92.3. Adversarial scenarios to challenge before approval

- A newer release becomes Active after an invoice/event was recorded; replay must use the original pinned release.
- A reference contains only a family name or version range; it must not resolve authoritatively.
- Two releases share the same human-readable version label; identity must still be unambiguous.
- A predecessor is Deprecated/Retired and a successor is Active; historical lookup must not follow the successor.
- The exact release is absent from the local cache while offline; the resolver must defer/fail closed, not use another cached version.
- A remote timeout occurs; it must not be interpreted as proof of non-existence.
- The artifact is found but its digest differs; this is an integrity failure, not a cache miss.
- A cached artifact is valid but the replica has stale emergency-protection information; local integrity must not be presented as current trust.
- A confirmed-compromised release remains retrievable for audit; retrieval must not make it trusted or executable.
- A Registry migration changes the artifact's location; the same exact release identity and lineage must remain resolvable without rewriting historical records.
- A cache refresh races with an in-flight operation; the operation must remain pinned to the exact identity it selected.
- A release has been removed under a retention policy but a legal/audit obligation requires interpretation; retention policy must not silently claim the historical reference never existed.

### 92.4. Boundaries and dependencies

F1-07 supplies lifecycle semantics; F1-04 supplies identity-class/non-collision principles; F1-01/F1-02 supply namespace and Registry authority. F1-09 decides compatibility and prospective eligibility. F5 addresses trust and offline protective-status policy; F6 addresses publication/replication/recovery; F7 addresses retention/deletion/privacy.

**Not decided here:** exact field tuple, URI/domain, identifier syntax, digest algorithm, canonical encoding, signatures, schema, API, database, resolver implementation, cache topology, trust levels, compatibility classification, legal retention periods, or production behavior.

**Approval disposition:** Approved — all eight choices in §92.2 (2026-11-26); see PRODUCT_DECISIONS.md §26 and SYSTEM_ARCHITECTURE.md §32.90. Implementation and the separately scoped matters above remain unapproved.

## 93. F1-09 Delegated Decision Record — Compatibility Classification and Authority (2026-11-26)

**Reference:** SYSTEM_ARCHITECTURE.md §32.91.

**Status:** Closed at semantic baseline by delegated high-sensitivity architecture disposition. No compatibility schema, API, automated classifier, release tooling, or implementation is approved.

**Disposition:** Approved the semantic baseline in §32.91:
1. Compatibility is scoped to exact release identities, declared consumer profile, direction, operation surface, and assumptions; it is not a global version/release label.
2. Backward and forward compatibility are assessed independently; bidirectional requires both.
3. Structural, behavioral, semantic, security/trust, financial, and operational dimensions are considered; schema acceptance alone is insufficient.
4. Editorial-only, compatible-within-scope, conditionally compatible, breaking/incompatible, and unknown/unassessed remain distinct; unknown is never compatible.
5. Producer may propose but cannot self-authorize; independent review/approval under F1-06 is required proportionate to risk.
6. Assessments bind exact release identities/digests, consumer profile/scope, assumptions, evidence and rationale; material changes require reassessment.
7. Prospective selection requires an eligible exact Active release, applicable compatibility assessment, satisfied conditions, and separate lifecycle/trust authorization. No silent fallback, transformation, or substitution.
8. Compatibility is directional and non-transitive. Breaking changes require a new release identity and governed migration without mutating predecessor history.

**Remaining open:** detailed risk-tier assignment procedures; operational reviewer/approver mandates; schema/enums; evidence formats and test harness; version-label/semver policy; automated selection; transformation contracts; runtime enforcement; statutory/legal certification; and implementation. This disposition does not settle financial/tax semantics.



## 94. Accounting Core Journal Posting Patterns — Consolidated Decision Workplan (2026-11-26)

**Reference:** SYSTEM_ARCHITECTURE.md §32.92.

**Status:** Cross-cutting architecture baseline approved at bounded-context/journal-control level; workflow-specific accounting and legal policies remain open. This packet replaces neither the detailed scenario decisions nor the domain-specific research requirements.

### 94.1. Approved architecture baseline

The following boundaries are approved:
1. Commercial, inventory, treasury, AR/AP, marketplace, and Accounting Core retain distinct source ownership; no external domain directly writes journal tables.
2. Economic recognition, operational status, money movement, settlement, allocation, and GL posting are separate facts.
3. Accounting Core is the final authority for GL recognition eligibility and posting; AR/AP operational acceptance is an independent gate.
4. Recognition obligation identity is distinct from source event, attempt, idempotency key, Accounting Event, and Journal ID. Duplicate active effects for the same obligation/unit/purpose are prohibited; legitimate partial recognition and corrections require explicit units/lineage.
5. Posting is atomic; posted journals are immutable; corrections are linked reversals/adjustments.
6. Posting outcomes are durable and explicit; retries preserve identity and changed economic input requires a new linked identity/revision.
7. Effective/occurred, confirmed, received/recorded, value, and posting dates remain distinct; closed-period behavior is policy-controlled.
8. Posting provenance pins exact source revision, recognition obligation/unit, policy and mapping revisions, evidence, authority, and correction lineage.

### 94.2. Remaining decisions in dependency order

1. Accounting Entity/branch/period scope and recognition obligation purpose/unit/cardinality.
2. Source/AR-AP/Accounting Core recognition authority, operational acceptance, dual-consumer choreography, and out-of-order correction handling.
3. Shared posting controls, uniqueness, atomicity, durable outcomes, policy snapshots, time/period, and correction lineage.
4. Sales and customer receipts: revenue recognition, immediate/mixed tender, advances, returns, and inventory-cost handoff.
5. Purchases and supplier claims: goods/services receipt, supplier invoice, GRNI/accrual, AP recognition, supplier advances and returns.
6. Treasury: cheque, bank transfer, POS/PSP, provider settlement, fees, refunds, chargebacks, bank reconciliation, and FX.
7. Marketplace: legal debtor/creditor chain, principal/agent presentation, gross-to-net, commission, reserves, withholding, seller payout, and cross-entity boundaries.
8. Chart of accounts, account mapping, statutory tax/e-invoice, jurisdictional reporting, and first-release scope.

### 94.3. Mandatory decision safeguards

- Never promote an illustrative journal to production policy without explicit workflow-specific decision and evidence.
- Never infer legal debtor, revenue recognition, tax point, or payment discharge from UI state or provider terminology alone.
- Never let the same economic effect post through both composite and linked paths.
- Never treat AR/AP acceptance, payment instruction, provider capture, settlement report, bank credit, or allocation as interchangeable.
- Preserve unknown outcomes and reconcile before unsafe retries.
- Verify current Iranian statutory/tax/banking requirements from authoritative sources before approval or implementation.
- Every accepted policy must map to adversarial scenarios, durable identities, concurrency/duplicate proofs, reconciliation, and close-period behavior.

**Next packet:** §95 should consolidate the recognition-obligation identity and dual-consumer authority decisions (OPEN_DECISIONS.md §§44–46) into one precise model, preserving the distinction between operational open-item acceptance and GL recognition. Do not begin implementation or freeze event schemas yet.


## 95. Recognition Obligation Identity and Dual-Consumer Convergence — Decision Record (2026-11-26)

**Reference:** SYSTEM_ARCHITECTURE.md §32.93; consolidates §§32.44–32.46 and OPEN_DECISIONS.md §§44–46.

**Status:** Semantic identity/convergence baseline approved by delegated high-sensitivity architecture review. Technical representation and workflow-specific accounting policy remain open.

**Approved baseline:**
1. Distinct Source, Recognition Obligation, Recognition Unit, Source Event, Command/Attempt, Accounting Event, Journal/Journal Line, AR/AP Open Item, and correlation/causation identities.
2. Recognition Obligation is scoped by Accounting Entity, Source Identity, and controlled purpose; Accounting Core owns obligation identity and purpose taxonomy.
3. Source producer supplies stable source-unit business keys where available; Accounting Core binds them to Recognition Unit identity. No identity is derived from mutable descriptions, amount, timestamp, array position, or UI state.
4. One original recognition effect per unit/purpose; legitimate later partial/correction/reversal/adjustment effects require explicit identities and lineage.
5. Source revision ordering is monotonic or uses an equivalently verifiable supersession protocol. Missing/ambiguous predecessors are deferred/quarantined absent a verifiable authoritative snapshot.
6. Duplicate event ID with identical verified content returns prior outcome; same ID with changed content is an integrity/security conflict.
7. AR/AP operational acceptance and Accounting Core GL recognition are independent consumers/gates; either may proceed first. Later Open Item correlation does not create another obligation or journal.
8. Accounting Core atomically commits command/source-unit binding, decision, journal if any, audit, and outbox. Delivery is at-least-once with idempotent inbox processing; no transport exactly-once claim.
9. Policy change does not silently mutate obligation identity or repost history; re-evaluation is explicit, authorized, versioned, and audited.

**Not approved:** exact Accounting Entity model, producer identity syntax, purpose-code catalogue values, partial recognition policy per workflow, correction enum vocabulary, schema/encoding, DB constraints/locking/isolation, outbox/inbox implementation, retention/privacy, or event-specific accounting policy.

**Next:** validate this model against sales fulfillment/installments, GRNI, supplier advances, customer/supplier returns, cheque/payment execution, PSP settlement, marketplace gross-to-net, and manual opening balances before any implementation freeze.


## 96. Recognition Identity Adversarial Proof Obligations (2026-11-26)

**Reference:** SYSTEM_ARCHITECTURE.md §32.94.

**Status:** Validation catalogue; not executed tests and not implementation approval.

The twenty R94 scenarios cover duplicate delivery, payload tampering, multi-route duplicate recognition, concurrent posting, offline multi-writer conflicts, out-of-order corrections, partial units, informational revisions, independent AR/AP/Accounting Core order, cross-entity movement, policy change, manual bypass, producer clone/fork, outbox crash recovery, authoritative snapshot gap closure, retired contract references, multiple purposes, and multi-source/multi-unit journals.

**Critical design clarification:** each Recognition Obligation has one canonical authoritative source identity. Other routes and upstream records are linked provenance/evidence, not alternative posting sources. If a route cannot prove its canonical link, it must be deferred/quarantined rather than create a parallel obligation. Offline source revisions require one authoritative revision allocator or an explicit fork/conflict/supersession protocol; local timestamps/counters alone are insufficient.

**Exit gate:** each R94 scenario must map to an explicit semantic rule and later to an executable proof. R94-04, R94-05, R94-10, R94-11, R94-15, and R94-16 require multi-connection/concurrency, offline conflict, consumer-order, producer-continuity, and crash-recovery proofs. No claim of passing tests is made here.


## 97. Recognition Identity Invariant and Proof Coverage Map (2026-11-26)

**Reference:** SYSTEM_ARCHITECTURE.md §32.95 and adversarial catalogue §32.94.

**Status:** Architecture proof plan. The INV-REC-01…INV-REC-15 labels are local design identifiers, not frozen registry IDs or executed test names.

The proof map assigns canonical source identity, stable unit keys, purpose-scoped uniqueness, payload integrity, authoritative revision order, partial-unit bounds, independent consumers, atomic journal/audit/outbox, retry convergence, policy snapshots, entity isolation, manual-path integrity, journal-line traceability, exact contract pinning, and producer continuity to explicit enforcement boundaries.

**Critical dispositions:** AR/AP rejection after an independently valid GL posting creates a reconciliation exception, not an automatic journal reversal. Cross-entity correction requires explicit linked inter-entity effects, not mutation of the original obligation. Aggregated journal lines require deterministic effect-level allocation evidence. Offline multi-writer edits remain provisional until authoritative conflict resolution.

**Proof plan:** domain semantics → PostgreSQL constraints/multi-connection → crash/replay/fault injection → offline multi-device → cross-domain contract order permutations → accounting reconciliation and period/policy tests. No execution result is claimed.


## 98. Sales, Customer Receipt, and Return Recognition-Unit Map (2026-11-26)

**Reference:** SYSTEM_ARCHITECTURE_ADDENDUM.md §32.96.

**Status:** Semantic workflow boundaries approved; recognition triggers and accounting/legal policy remain open.

The approved model requires:
1. Store Sales is the canonical source for store-side sales, including PinMarket-originated sales; PinMarket order/fulfillment IDs remain linked upstream evidence, not a second seller-side recognition source.
2. Sales recognition units are whole-document, line, fulfillment portion, or installment only when the underlying policy and source contract explicitly support that granularity. UI/event splitting alone creates no new unit.
3. Each Treasury tender component is independently identified and confirmed. Partial tender success cannot mark the entire receipt/sale paid.
4. Customer receipts before an eligible sale/open item are not automatically revenue; advance/deposit/unapplied treatment remains policy-dependent.
5. Authorization, capture, provider settlement, payout, bank credit, fee, withholding, reserve, refund, and chargeback remain distinct facts/units.
6. Sales credit note, physical return, Treasury refund, provider chargeback, and GL reversal/adjustment remain separate linked effects.
7. Inventory owns valuation/issue facts; Sales cannot create COGS or stock effects.
8. Composite posting is allowed only when each included source/unit independently passes its policy/evidence gate; later events post as linked effects and cannot duplicate a unit.
9. Tax components may be sourced as facts, but tax point, VAT/e-invoice, legal validity, and statutory treatment require jurisdiction-specific authority and research.

**Remaining open:** exact recognition triggers/measurement, tax, customer advances, account mappings, debtor/claim holder, provider evidence hierarchy, fees/reserves/withholding/FX, COGS valuation, composite defaults, and MVP scope.



## 99. Purchasing, GRNI, Supplier Advance, and Payment Recognition-Unit Map (2026-11-26)

**Reference:** SYSTEM_ARCHITECTURE_ADDENDUM.md §32.97.

**Status:** Semantic source/identity boundaries approved; event-specific accounting and legal policy remain open.

Approved boundaries:
1. Purchasing owns commercial purchase documents and supplier claims; Inventory owns physical receipt, condition, movement, and valuation facts; service owners supply service acceptance; AR/AP owns operational supplier open items/advances/allocations; Treasury owns payment execution and confirmed movements; Accounting Core owns GL recognition and journals.
2. Goods receipt, supplier invoice, purchase order, service acceptance, payment instruction, confirmed payment, allocation, and journal are distinct facts.
3. GRNI, where policy requires it, uses a canonical accepted receipt/acceptance source and stable units; later invoice matching must not duplicate the original economic recognition. GRNI necessity, timing, measurement, reversal, and account remain open.
4. Invoice-before-receipt may be held, advance/prepayment, deposit, or another policy disposition; no automatic expense/payable/inventory posting is inferred.
5. Supplier advance requires separate agreement/authorization and confirmed Treasury movement; it is not automatically expense or inventory.
6. Cheque lifecycle, bank transfer legs, creditor discharge, payment allocation, and GL effect remain separate; legal discharge evidence requires current authoritative research.
7. Returns, supplier credits, physical goods return, refunds, bank recovery, and GL corrections are separate linked effects.
8. Partial/many-to-many allocations require stable units, cumulative bounds, and explicit matching/FX policy.

**Remaining open:** source-specific recognition/measurement, GRNI, matching, advances, cheque/Sayad and bank finality, third-party beneficiary, FX/fees/withholding/tax, closed periods, and first-release scope. No debit/credit entry or statutory conclusion is approved.



## 100. POS/PSP and Marketplace Settlement Recognition-Unit Map (2026-11-26)

**Reference:** SYSTEM_ARCHITECTURE_ADDENDUM.md §32.98.

**Status:** Semantic integration and ownership boundaries approved; provider/legal/accounting implementation remains open.

Approved:
1. Provider adapters normalize provider-specific evidence into a versioned provider-neutral contract while preserving raw evidence, exact provider/account scope, capability profile, identities, timestamps, authentication result, and unknown states.
2. Provider capabilities are explicit, account/contract-scoped and evidence-backed; they are not inferred from names or UI behavior.
3. Authorization, capture, provider clearing, settlement batch/line, fee/deduction/reserve/refund/chargeback, payout, bank movement, seller allocation, and GL posting are distinct identities/facts.
4. Store Sales remains canonical for seller-side sales; PinMarket owns marketplace order lifecycle and its own platform records; seller GL remains private and owned by seller Accounting Core.
5. Gross sales are not silently netted into payout. Commission, fees, refunds, chargebacks, reserves, withholding, FX, and other adjustments remain separately identified.
6. Master merchant account or platform payout does not establish principal/agent, merchant-of-record, custody, debtor, or seller-discharge legal status.
7. Seller-level attribution and multi-seller allocation must remain traceable through line-level source identities and deterministic shared-cost/discount/tax/rounding rules.
8. Refund, chargeback, dispute, reserve, recovery, and negative balance are distinct and require evidence and contractual responsibility.
9. Reconciliation preserves source, capture, settlement, payout, bank, seller subledger, and GL layers.
10. Webhook security, privacy minimization, prohibited card-data controls, and unknown-outcome reconciliation are mandatory architecture concerns.

**Remaining open:** legal role/custody/discharge; provider capability registry; provider-specific lifecycle/finality; settlement arithmetic; commission/tax/fee/withholding/FX; seller allocation and AR/AP taxonomy; bank reconciliation; statutory research; PCI/privacy/security implementation; and first-release channel scope. No provider API or accounting policy is approved.


## 101. Standalone Accounting V1 — Scope and Acceptance Decision Record (2026-11-26)

**Reference:** SYSTEM_ARCHITECTURE_ADDENDUM.md §32.99.

**Status:** Approved product/architecture target for a practical standalone first usable release. Detailed legal, accounting, technical, and operational implementation remains open.

**Approved target:**
1. The core Accounting product is intended to be free and independently usable without PinMarket membership, connectivity, or marketplace data.
2. V1 must support practical daily bookkeeping for small/medium retail and wholesale businesses, not merely a demo GL.
3. Required capability groups: organization/access; accounting foundation and opening balances; manual-first sales/purchases; AR/AP; Treasury; core reports; traceable Inventory valuation handoff; offline-first operation; data protection/backup/restore; and optional versioned integrations.
4. Manual-first bank/provider evidence is acceptable in V1 if verified, authorized, auditable, and reconciled; live bank/PSP APIs are not prerequisites.
5. Inventory remains a separate domain/product; Accounting consumes valuation/stock-cost facts and does not own physical stock or invent COGS.
6. PinMarket integration remains optional; seller private GL is not shared with the marketplace.
7. Payroll, fixed assets, manufacturing, advanced enterprise workflows, complex FX, live bank/PSP automation, advanced chargeback/reserve/payout orchestration, and automated statutory filing are deferred unless separately promoted and validated.
8. V1 release acceptance requires end-to-end reconciliation, duplicate/concurrency/retry/correction/period-close tests, offline conflict tests, tested backup/restore, tenant/security/audit controls, and a real pilot operating period.
9. Statutory tax/e-invoice claims are permitted only for requirements verified against current authoritative Iranian sources and validated in implementation; otherwise they must be explicitly excluded from compliance claims.

**Remaining open:** Accounting Entity/branch topology; chart-of-accounts template; opening-balance migration; invoice numbering/legal issuance; tax/e-invoice; cash/cheque/bank evidence; inventory handoff; FX limits; segment-specific acceptance scenarios; installation/update/support/backup and free-product operating model.


## 102. Standalone V1 Retail and Wholesale Pilot Acceptance Matrix (2026-11-26)

**Reference:** SYSTEM_ARCHITECTURE_ADDENDUM.md §32.100.

**Status:** Acceptance-scenario baseline approved; no pilot or automated test is claimed to have been executed.

The first usable release must pass two independent operating scenarios:
- **Retail:** opening balances, purchases, inventory valuation handoff, mixed-tender sales, customer receipts/allocations, supplier payments/advances, returns/refunds, bank reconciliation, reports, and period close.
- **Wholesale:** credit sales, partial fulfillment, installments/receipts, partial/many-to-many allocation, receipt-before-invoice/GRNI candidate, supplier advance, returns, optional marketplace settlement, gross-to-net reconciliation, statements and branch/channel reporting.

Both scenarios require duplicate/replay, changed-payload conflict, concurrent posting, out-of-order correction, both consumer arrival orders, offline sync conflict, commit/ack-loss recovery, backup/restore, tenant/security/audit, and data-export evidence.

**Acceptance artifact:** reproducible evidence pack with source revisions, expected/actual domain outcomes, exact journal/line and recognition-unit lineage, reconciliation, test logs, PostgreSQL concurrency proof, offline/replay proof, backup/restore, security results, and unsupported statutory/legal workflow list.

No balanced-journal-only demo qualifies as product acceptance. Tax/e-invoice/legal claims require current authoritative research and validated implementation.


## 103. Organization, Accounting Entity, and Branch — V1 Boundary Decision (2026-11-26)

**Reference:** SYSTEM_ARCHITECTURE_ADDENDUM.md §32.101; refines OPEN_DECISIONS.md §36.

**Status:** Approved logical ownership and V1 scope boundary; legal/statutory mapping remains open.

Approved:
1. Organization is an administrative/workspace container, not automatically a legal person, taxpayer, or accounting book.
2. Legal Person/Business Owner is distinct from Organization and Accounting Entity.
3. Accounting Entity owns one set of books; every journal, period, recognition obligation, and GL report is scoped to exactly one Accounting Entity.
4. Branch is an operational/analytical dimension sharing the Accounting Entity ledger by default; a separate ledger is required only where legal/accounting requirements establish a separate Accounting Entity.
5. Warehouse, location, channel, and cost center remain distinct dimensions.
6. V1 supports one active Accounting Entity per workspace with optional multiple branches. Multi-entity administration, consolidation, inter-entity balances, eliminations, and shared-service accounting are deferred. Multiple legal entities may use separate workspaces in V1.
7. Organization membership alone does not grant book access; explicit Accounting Entity/Branch grants are required.
8. Branch totals reconcile to entity totals; cross-entity activity is explicit and cannot be created by moving historical journals.
9. Legal identity/tax identity/entity mapping changes preserve historical records and require evidenced, versioned transitions.

**Remaining open:** exact supported Iranian legal forms, legal/tax identity verification, branch registration and separate-books rules, invoice issuer/numbering, statutory reporting, ownership transfer/merger/split, and future multi-entity/consolidation design.


## 104. Shared Sales/Purchasing Document Backbone and Offline Numbering (2026-11-26)

**Reference:** SYSTEM_ARCHITECTURE_ADDENDUM.md §32.102; refines OPEN_DECISIONS.md §37–38.

**Status:** Approved logical document architecture; statutory and legal document rules remain open.

Approved:
1. Use a shared document envelope and common evidence/lifecycle capabilities with type-specific aggregates; do not force every domain document into one generic mutable model.
2. Internal Document ID, display number, temporary offline reference, statutory invoice number, tax-authority reference, and marketplace/provider ID are distinct.
3. Sales, Purchasing, Inventory, Treasury, and Accounting Core retain their document/source ownership; supplier invoice intake does not fabricate the supplier's statutory document.
4. Drafts may be edited; issued/finalized material snapshots are immutable; correction/return/credit/cancellation/replacement is linked and auditable.
5. Issuance, customer delivery, tax-system submission, fulfillment, AR/AP acceptance, and GL posting are distinct facts.
6. Accounting Entity is mandatory at document scope; Branch/channel defaults at header, with line overrides only for genuinely mixed documents under validation.
7. Offline drafts and internal IDs are supported; temporary references are distinct; final statutory issuance/offline authority is not enabled until verified.
8. No last-write-wins rewrite of issued history during synchronization.

**Remaining open:** statutory document taxonomy, issuer and required fields, number scopes/series/gaps/rollover, legally valid offline issuance, POS receipt versus tax invoice, mixed-source dimensions, charge taxonomy, supplier invoice authenticity, and statutory correction/rejection procedures.

## 105. Capability-Scoped Authorization and Offline Privilege Baseline (2026-11-26)

**Reference:** SYSTEM_ARCHITECTURE_ADDENDUM.md §32.103; refines OPEN_DECISIONS.md §39.

**Status:** Approved authorization architecture baseline; detailed roles, thresholds, legal credentials, and offline lease mechanics remain open.

Approved:
1. Authorization is evaluated against actor/service, Organization, Accounting Entity, Branch, capability, resource type/state, action, amount/risk, data class, device/offline context, and policy version.
2. Document issuance, journal posting, payment authorization, payment execution/confirmation, AR/AP allocation, and integration ingestion are distinct permissions.
3. Human and service identities have distinct credentials/scopes; external events cannot implicitly approve, issue, post, or execute payments.
4. Approval requirements are risk-based; low-risk sole-proprietor operation may use explicitly configured single-person controls where law/risk permit, while high-risk actions require stronger/independent control.
5. Approval binds to exact document revision and material content; material change invalidates it.
6. Offline permissions are explicit and bounded; standalone local authority may perform permitted local accounting operations offline, while multi-device replicas require conflict resolution and cannot assume global serialization.
7. Privileged changes, final statutory issuance, high-risk payment execution, and actions requiring live external authority remain online-only unless validated otherwise.
8. Successful/denied sensitive actions are auditable; emergency access is narrow, time-bounded, alerted, and retrospectively reviewed.

**Remaining open:** role bundles, action matrix, scope inheritance/deny precedence, approval thresholds, self-approval matrix, field masking, service credentials, offline lease/device binding/revocation, legal issuer credentials/signature, break-glass deadlines, and UX acceptance.


## 106. V1 End-to-End Source Event and Recognition Unit Matrix (2026-11-26)

**Reference:** SYSTEM_ARCHITECTURE_ADDENDUM.md §32.104.

**Status:** Approved as cross-domain event-boundary baseline; workflow-specific recognition and journal policies remain open.

The matrix fixes canonical ownership and non-equivalence across:
- Sales order versus store sales document and fulfillment;
- tender instruction versus confirmed customer receipt;
- receipt movement versus AR/AP allocation;
- purchase order versus accepted goods/services receipt versus supplier invoice/claim;
- supplier payment instruction versus confirmed payment movement and allocation;
- commercial credit/return versus physical return versus refund/chargeback;
- provider capture versus settlement batch/line versus payout and bank credit;
- bank statement evidence versus a genuinely new fee/interest/FX event;
- migration opening balances versus ordinary transaction events.

**Implementation gate:** do not freeze source-event schemas until Accounting Entity and producer authority, stable unit cardinality, F2 amount/currency/time/error semantics, event-specific recognition/account mapping/evidence/period rules, R94/INV-REC proofs, and manual-first exception paths are specified.


## 107. F2-01…F2-10 Delegated Semantic Approval and Explicit Deferrals (2026-11-26)

**Reference:** SYSTEM_ARCHITECTURE_ADDENDUM.md §32.105; consolidates OPEN_DECISIONS.md §§77–82 and C78/I78/S81/P80 proof work.

**Status:** F2-01…F2-10 approved at semantic level by delegated high-sensitivity architecture review. F2 is not an encoding/schema/implementation freeze.

**Approved semantic decisions:**
- F2-01: orthogonal state dimensions with one authoritative owner each; no universal status.
- F2-02: operation-scoped terminality; cancellation intent/outcome distinct; unknown effect explicit; compensation is a new linked effect.
- F2-03: append-only lifecycle history where required; snapshots are qualified projections; stream scope/gaps/reordering explicit.
- F2-04: distinct event/effective/requested/observed/execution/recorded/posted times; no wall-clock causality; monotonic duration scope explicit.
- F2-05: absent/null/unknown/not-applicable/withheld/not-yet-observed distinct; pinned profile owns requiredness/applicability.
- F2-06: exact decimal semantics; no authoritative binary floating point; overflow/underflow/unsupported precision fail explicitly; no implicit rounding.
- F2-07: explicit currency identity; distinct transaction/book/settlement/reporting currencies; preserved FX provenance; explicit rounding authority/stage.
- F2-08: typed amount categories; numeric sign is not debit/credit, direction, refund, or reversal semantics.
- F2-09: explicit idempotency scope/key/fingerprint; same input converges; changed input conflicts; attempts distinct; expiry does not prove no effect; reconcile unknown effects before unsafe retry.
- F2-10: layer-specific errors; error codes do not authorize retry; unknown side-effect errors fail closed; business success is distinct from posting/evidence/publication.

**Explicit deferrals with owner/trigger:**
1. Universal decimal precision/magnitude and operation-specific calculation bounds — owner: Accounting/monetary policy architecture; trigger: before any amount schema or calculation engine is frozen.
2. Currency catalogue/version and legal currency/minor-unit support — owner: currency data governance and jurisdictional research; trigger: before multi-currency production behavior or statutory claims.
3. Rounding mode/stage per operation — owner: relevant accounting/payment domain policy; trigger: before each affected journal, settlement, tax or FX workflow is implemented.
4. Idempotency TTL/tombstone/key-reuse windows and fingerprint field sets — owner: operation/provider contract owner with retention/security; trigger: before provider or cross-replica side-effecting integration.
5. Provider error mapping and retry matrix — owner: provider adapter owner; trigger: before enabling a side-effecting provider operation.
6. F1-01 concrete namespace/URI — owner: PinMarket organization/project owner; trigger: before authoritative ecosystem identifier/release publication.
7. F1-03 global producer uniqueness/clone-restore lifecycle — owner: producer/architecture authority; trigger: before global multi-replica uniqueness/order/idempotency claims.

**F2 exit limitation:** semantic baseline is approved, but C78/I78/S81/P80 traceability and proof obligations remain to be mapped/closed. F3 may be designed provisionally but no schema, enum, canonical bytes, validator, API, or production runtime behavior is approved until its own freeze gates pass. No journal, tax, FX, legal payment-discharge, or statutory policy is approved by F2.


## 108. F2 Semantic Closure and Proof-Gap Deferrals (2026-11-26)

**Reference:** SYSTEM_ARCHITECTURE_ADDENDUM.md §32.106; updates the owner review packet in §82.4.

**Status:** F2-01…F2-10 approved at semantic level. The F2 semantic decision phase is closed. F2 proof execution, profile freeze, F3 encoding, and implementation remain open.

**Mandatory gap disposition:**
- P80-04 idempotency expiry/reuse — deferred to integration/idempotency architecture + security/retention; trigger before side-effecting provider/cross-replica command with expiry.
- P80-06 cancellation/compensation races — deferred to owning domain + command/effect architecture; trigger before cancellation, void, refund, reversal or compensation implementation.
- P80-10 decimal bounds/overflow — deferred to monetary semantics owner with Accounting Core; trigger before amount schema/calculation/journal/settlement freeze. Overflow/underflow/unsupported precision reject.
- P80-16 provider error mapping — deferred to provider adapter owner + security; trigger before enabling provider side effects. Unknown side-effect errors do not authorize retry.
- P80-18 namespace/replica scope — deferred to PinMarket producer/namespace authority under F1-01/F1-03; trigger before multi-replica authoritative writes or global idempotency guarantees.
- P80-21 profile presence/null rules — deferred to contract/profile owner + independent verifier; trigger before schema/validator/profile freeze.
- P80-22 operation retry safety — deferred to each command/effect owner + security; trigger before automated side-effect retry.
- P80-20 currency catalogue/version — deferred to currency data governance + jurisdictional accounting/tax research; trigger before multi-currency production behavior or statutory claims.

**F1 dependencies:** F1-01 concrete URI/domain and durable-control evidence remain deferred to PinMarket organization/project owner before authoritative namespace publication. F1-03 global producer uniqueness/clone-restore/trust lifecycle remains deferred to producer/architecture authority before multi-replica guarantees. These block global claims, not local single-workspace accounting.

**F2/F3 boundary:** F3 may prepare provisional encoding alternatives and traceability, but no schema, enum, lexical grammar, canonical bytes, validator, or production profile is frozen. No proof is claimed executed or passed.


## 109. V1 Persistence and Deployment Proof-of-Capability Target (2026-11-26)

**Reference:** SYSTEM_ARCHITECTURE_ADDENDUM.md §32.107; refines OPEN_DECISIONS.md §§57–59.

**Status:** Prototype direction approved; production persistence/deployment not frozen.

**Approved PoC candidate:** Django modular monolith, one local authoritative application service and PostgreSQL database per workspace/Accounting Entity, browser clients over the store LAN, and core operation independent of internet/PinMarket/bank/PSP APIs. All authoritative writes pass through the local service. No independently writable per-device SQLite replicas or multi-master financial journal merging in V1.

**Rationale:** Keep financial posting within one transactional authority for the first usable standalone release; prove concurrency, atomicity, audit/outbox, backup/restore, and LAN operation before production selection.

**Required proof:** balanced/atomic journals; immutable posting and linked reversal; same-key convergence/changed-input conflict; two-connection duplicate-posting races; journal/audit/outbox crash recovery; entity isolation; backup/restore and interrupted migration; internet-disconnected LAN operation; explicit host/LAN outage behavior.

**Not approved:** exact PostgreSQL/Django versions, ORM/migration tooling, OS/installer/container, encryption/key custody, hardware/SLO, backup RPO/RTO, cloud/remote access, local disconnected client writes, multi-master sync, or production schema. PoC fixtures must not be represented as production tax/accounting rules.

**Repository state:** accounting currently contains architecture/decision documents only; implementation skeleton, migrations, tests, CI and executed proof do not yet exist.


## 110. Journal Core First Technical Proof Slice (2026-11-26)

**Reference:** SYSTEM_ARCHITECTURE_ADDENDUM.md §32.108.

**Status:** Proposed proof plan; not yet implemented or executed.

The first slice should prove one-entity, one-period, balanced journal posting with test-only accounts/currency, stable command/recognition identity, exact-decimal validation, immutable posting, linked reversal, atomic audit/outbox, idempotent retry, and derived trial balance.

**Mandatory proof:** independent PostgreSQL connections for duplicate recognition races, same-key/same-input convergence, changed-input conflict, period-close race, atomic rollback across journal/audit/outbox, lost-ack recovery, reversal lineage, trial-balance reconciliation, and backup/restore integrity.

**Explicit exclusions:** production chart/account mapping, revenue/expense recognition, tax/e-invoice, FX, cheque/PSP/marketplace, statutory statements, disconnected multi-device posting, and production deployment.

**Exit:** reproducible PostgreSQL test run and failure-injection evidence. Passing the PoC triggers a separate production architecture review; it does not itself approve production implementation.


## 111. Journal Core PoC — Test Fixture and Deterministic Contract (2026-11-27)

**Reference:** SYSTEM_ARCHITECTURE_ADDENDUM.md §32.109; extends the proof plan in §32.108 and OPEN_DECISIONS.md §110.

**Status:** Test-only fixture decision approved for the isolated PoC under delegated architecture authority. It is not a production accounting, currency, chart, schema, or deployment decision.

**Fixed for the PoC:**
1. One explicit test workspace, Accounting Entity, open period, posting date, and authorized actor; no locale/current-time/default inference.
2. Opaque test currency `TEST-CURRENCY-001` under `JOURNAL-POC-MONEY-001`, with two fractional digits solely for deterministic test arithmetic; one currency per journal, exact decimal only, no FX or implicit rounding.
3. Two test-only account identifiers and a balanced baseline journal: Debit `125.50` / Credit `125.50`, with stable line identities and explicit currency on each line.
4. One synthetic source aggregate/revision, stable unit key, and test-only recognition purpose; Accounting Core binds it to one entity-scoped Recognition Obligation/Unit.
5. Separate command, idempotency, source, obligation, unit, and journal identities. Same-key/same-input converges; same-key/changed-input conflicts; a different command key cannot duplicate the same original obligation/unit/purpose.
6. A full reversal is a new linked journal with opposite sides; the original journal remains immutable.
7. A test-only deterministic command fingerprint and evidence manifest are required. Neither is a production canonicalization or F3 decision.

**Still open / deferred:** production amount bounds and precision, currency catalogue and legal currencies, rounding per operation, production chart/account mapping, workflow-specific recognition and source-unit contracts, production fingerprint scope/encoding and idempotency retention, DB schema/types/indexes/locking strategy, journal numbering, tax/FX/legal policies, PostgreSQL/Django versions, installer/OS, encryption/key custody, backup RPO/RTO, and all production deployment choices. F1 global namespace/producer guarantees are not required to claim cross-replica identity in this single-authority PoC and remain deferred at their recorded triggers.

**Acceptance boundary:** implement only after the fixture and §32.108 test plan are reflected in a test manifest. A successful run must provide the PostgreSQL, independent-connection, race, rollback, lost-ack, reversal, trial-balance, and backup/restore evidence listed in §32.108 and §32.109. No tests have yet been run or passed.

**Next:** prepare the minimal Django/PostgreSQL PoC skeleton and executable test manifest using these fixtures; keep production domain workflows and unresolved accounting/tax policies outside the slice.


## 112. Journal Core PoC — Harness Bootstrap and Reversible Toolchain (2026-11-27)

**Reference:** SYSTEM_ARCHITECTURE_ADDENDUM.md §32.110.

**Status:** Bootstrap files committed to `main`; CI/test result not yet verified. The selected versions are PoC-only and reversible, not production technology decisions.

**PoC baseline:** Python 3.13; Django 5.2.19; Psycopg 3.3.9; PostgreSQL 18.7. Django 5.2.19 is the maintained LTS series for this proof window. PostgreSQL 18.7 is used rather than newly released PostgreSQL 19.0 because Psycopg's published compatibility currently lists PostgreSQL through 18. Reassess before production selection.

**Committed harness:** isolated `poc/` Django settings/project, PostgreSQL-only configuration, disposable Compose database, test-only environment sample, pure exact-Decimal/balance validator, unit tests, PostgreSQL 18-major runtime gate, and a GitHub Actions workflow.

**Not yet implemented:** persistent accounting models/migrations, DB immutability triggers, posting transaction service, authorization enforcement, command idempotency, recognition-unit uniqueness, audit/outbox persistence, reversal, independent-connection races, failure injection, backup/restore, and evidence pack. No CI pass or test result is asserted until the workflow run is inspected.

**Next:** inspect the CI run; then design and implement the minimal PoC persistence schema and transaction/lock contract. Production schema, account mapping, money policy, tax, FX, statutory behavior, and deployment remain open.


## 113. Journal Core PoC — CI Runner Allocation Blocker (2026-11-27)

**Reference:** SYSTEM_ARCHITECTURE_ADDENDUM.md §32.111; workflow `.github/workflows/journal-core-poc.yml`; run [45896132847](https://github.com/reza-bagheri66/accounting/actions/runs/45896132847).

**Status:** Verification blocked before execution. Two attempts ended in failure without allocating a runner (`runner_id=0`), with no steps or retrievable logs. This is not a test failure and does not establish a source-code defect.

**Not executed:** dependency installation, Django system checks, domain tests, PostgreSQL runtime gate. No pass is claimed.

**Owner/trigger:** Repository Actions availability/runner configuration must be checked before the next CI verification attempt. Alternatively, run the same pinned environment and commands locally against PostgreSQL 18.7 and preserve complete output. Do not advance to persistence implementation on the assumption that the harness passed; fix any actual defects surfaced by a real run first.


## 114. PostgreSQL 18 Compose Volume Mount — Corrected, Runtime Verification Pending (2026-11-27)

The official PostgreSQL image changed its volume target for PostgreSQL 18+ to `/var/lib/postgresql`. The PoC Compose file was corrected from `/var/lib/postgresql/data` to `/var/lib/postgresql` to ensure the named volume is mounted at the image's declared location. The corrected file was read back from GitHub. Local container startup and persistence across recreation are not yet tested. Reference: SYSTEM_ARCHITECTURE_ADDENDUM.md §32.112.
