
# PinMarket Accounting — System Architecture

**Document type:** Living architecture design  
**Repository:** reza-bagheri66/accounting  
**Branch:** main  
**Status:** Architecture proposal; not an implementation specification  
**Last updated:** 2026-11-25

---

## 1. Purpose and document authority

This document consolidates the architecture discussed so far for the independent PinMarket Accounting product.

It describes candidate module boundaries, ownership rules, conceptual data models, integration contracts, and cross-cutting requirements. It is a design baseline for continued review, not proof that the proposed details have been approved or implemented.

The authority of project documents is:

1. PRODUCT_DECISIONS.md — explicitly agreed product and architectural principles.
2. OPEN_DECISIONS.md — unresolved decisions, proposals, assumptions, and research tasks.
3. SYSTEM_ARCHITECTURE.md — current architecture model, including proposals that still require approval.

If this document conflicts with an explicitly agreed decision in PRODUCT_DECISIONS.md, the decision record takes precedence. Unapproved options must remain labelled as proposals.

## 2. Product context and constraints

### 2.1 Product identity

The accounting system is an independent product. It must serve stores and wholesalers whether or not they use PinMarket. Marketplace integration is optional.

### 2.2 Product requirements already agreed

- Offline-First is a foundational requirement.
- Essential business operations must remain available during loss of connectivity.
- Synchronization must prevent duplicate operations, data loss, and silent financial/inventory inconsistency.
- Accounting and inventory are independent systems with separately owned data.
- Cross-system communication uses explicit contracts, not direct writes into another system's tables.
- Sales must be distinguishable by channel, including physical/in-store, PinMarket, and other online/external channels.
- Channel is structured transaction data, and both channel-specific and consolidated reporting are required.
- Marketplace-originated sales must be ingested through a controlled, traceable, duplicate-safe integration flow.
- The free edition must be useful, and customers must retain access to and export of their data.

### 2.3 Constraints not yet resolved

The following are not selected: local database, central database, client technology, synchronization protocol, deployment topology, final module decomposition, Iranian accounting policy details, tax/legal implementation, and initial release scope.

## 3. Candidate high-level architecture

A modular monolith is a candidate starting topology, subject to validation. The architecture should enforce module boundaries even if modules initially run in one deployable application.

Candidate logical layers:

1. Client/UI: web, desktop, or mobile experiences; exact client mix remains open.
2. Local application/data layer: local persistence, local operation queue, device identity, offline access, and local security.
3. Synchronization layer: upload/download, acknowledgements, idempotency, conflict handling, and schema compatibility.
4. Application/domain modules: sales, purchasing, inventory integration, treasury, party, payroll, fixed assets, tax, and related contexts.
5. Accounting core: accounting periods, chart of accounts, journal entries, posting rules, ledger, and financial controls.
6. Integration layer: PinMarket and third-party adapters, public APIs, webhooks, and provider connections.
7. Shared platform capabilities: identity/access, audit, documents/files, notifications/tasks/workflows, reporting, and observability.

Conceptual flow:

Client applications ↔ Local offline data and operations ↔ Synchronization ↔ Business modules ↔ Accounting Core

Business modules also communicate with external systems through an Integration Gateway and use shared platform capabilities through documented contracts.

This is a logical architecture, not a selected process or deployment topology.

## 4. Module boundaries and data ownership

The key rule is that each business capability owns its authoritative records. Other modules use documented commands, queries, or events rather than modifying private tables.

| Context/module | Candidate ownership |
|---|---|
| Organization & Access | Organizations, branches, memberships, roles, permissions, scopes |
| Party Management | Shared party identity and organization-party relationships |
| Sales | Quotations/orders, sales invoices, discounts, sales returns, sales channel |
| Purchasing | Purchase requests/orders, supplier invoices, purchase returns, supplier credits |
| Inventory | Warehouses, stock, reservations, movements, costing/valuation |
| Treasury | Cashboxes, bank accounts, receipts, payments, cheques, transfers, reconciliations |
| Accounting Core | Chart of accounts, periods, journal entries, posting, general ledger |
| Receivables/Payables | Open-item and settlement detail, subject to final ownership decision |
| Payroll | Payroll periods, calculations, employee compensation documents |
| Fixed Assets | Asset register, depreciation schedules, disposals |
| Tax & Compliance | Tax rules, tax calculations/evidence, statutory submission lifecycle |
| Document & File | Binary storage, file metadata, versions, access and retention |
| Notifications & Workflow | Notifications, tasks, reminders, approval process state |
| Reporting | Read models, report definitions, metrics and analytical outputs |
| Integration | External credentials, mappings, inbound/outbound messages and delivery state |

The exact placement of receivables/payables, settlement allocation, and some document records remains open. This table is a candidate bounded-context map, not a final app/package layout.

## 5. Accounting core

### 5.1 Responsibility

The Accounting Core is the authority for financial posting and the general ledger. Operational modules should not write journal lines directly.

Operational modules produce validated financial events or invoke documented application contracts. The Accounting Core applies accounting rules and produces balanced journal entries.

### 5.2 Candidate core concepts

- ChartOfAccounts / Account
- AccountingPeriod
- JournalEntry
- JournalLine
- PostingRule
- FinancialEvent / PostingRequest
- LedgerBalance or rebuildable balance projection
- Reversal/Adjustment reference
- Audit evidence

### 5.3 Candidate journal lifecycle

Draft → Validated → Posted → Reversed/Adjusted

A posted entry should not be silently edited or deleted. Corrections should use traceable reversal or adjustment entries, subject to period and legal policy.

Candidate posting controls:

- Debit and credit balance.
- Amounts and currency precision follow explicit rules.
- Accounts must be valid and usable for the posting date.
- Accounting period must permit posting.
- Posting is atomic.
- Source event processing is idempotent.
- Actor, source, rule version, and timestamps are traceable.

The final lifecycle, account hierarchy, period policy, and accounting rules remain open.

### 5.4 Financial event contract

Candidate event envelope:

- Unique event ID
- Organization ID
- Source system/module
- Source entity type and ID
- Event type and schema version
- Occurred-at and received-at timestamps
- Currency and relevant amounts
- Payload or reference to immutable source data
- Processing state and failure details
- Idempotency key

The contract must support retries and replay without duplicate posting. A durable outbox/inbox pattern is a candidate implementation.

### 5.5 Illustrative accounting treatment

A simplified credit sale may debit customer receivables and credit sales revenue. A cash sale may debit cash/bank and credit revenue. A marketplace sale whose funds have not yet been settled may create a receivable from the marketplace/provider rather than imply that cash has already arrived.

These are conceptual examples only. Tax, cost of goods sold, inventory valuation, revenue recognition, and applicable Iranian accounting requirements must be specified before production rules are approved.

## 6. Chart of accounts and analytical dimensions

A hierarchical structure such as group/control/subsidiary accounts has been discussed. A hybrid model—system-provided templates with organization-level extension—is a candidate, not an approved choice.

Candidate analytical dimensions include organization and branch, party, sales channel, cost center, project, product/service, warehouse, and employee.

These dimensions should be evaluated separately from the account hierarchy. For example, creating a separate general-ledger account for every customer or every sales channel may create unnecessary account proliferation.

The treatment of subsidiary ledgers, account numbering, account versioning, and Iranian chart-of-account conventions remains open.

## 7. Party, receivables, payables, and settlement

### 7.1 Party identity

A shared Party identity is proposed so one person or legal entity can hold multiple roles, such as customer, supplier, employee, or other party. Organization-specific credit terms and control-account mappings should belong to the relationship between the organization and the party, not to the global identity.

Candidate concepts: Party, PartyRole, OrganizationPartyAccount, Receivable/Payable open item, SubledgerEntry, Settlement, and SettlementAllocation.

### 7.2 Receivables and payables

Sales on credit, purchase invoices, advances, partial settlements, and due dates should be represented as distinct but linked business/financial facts.

A customer receipt or supplier payment may be partially allocated or remain unallocated. Allocation should connect settlements to open items; it must not create a second receipt/payment posting.

A many-to-many allocation model has been proposed: one receipt can settle multiple invoices, and one invoice can be settled by multiple receipts.

### 7.3 Reconciliation

The aggregate party subledger balance should reconcile to the relevant general-ledger control account. The system should identify missing, duplicated, or mismatched subledger and ledger movements and preserve a repair/audit trail.

Exact ownership of receivables/payables and settlement allocation remains open.

## 8. Treasury and payment operations

Candidate treasury subdomains:

- Cash management and cashboxes
- Bank accounts
- Receipts
- Payments
- Cheques
- Internal transfers
- Bank reconciliation
- Payment terminal transactions
- Provider/marketplace settlement

### 8.1 Important event distinctions

The following are not interchangeable:

1. Sale or invoice issuance
2. Creation of a receivable/payable
3. Payment initiation
4. Payment execution/confirmation
5. Allocation to invoices
6. Provider settlement
7. Actual bank deposit

A successful POS transaction does not necessarily mean the bank has already settled the amount.

### 8.2 Cash and bank balances

Cashbox and bank balances should be derived from authoritative movements. Cached balances may be used for performance only if they are rebuildable and reconcilable.

Internal transfers are movements between accounts, not income or expense. Fees should be represented separately.

### 8.3 POS terminals

Direct terminal integration should be supported where an approved PSP/device SDK, API, or protocol exists. Manual entry and statement-import/reconciliation must remain available for unsupported devices.

A candidate PaymentTerminal record may include internal ID, terminal ID, merchant ID, PSP, linked bank account, branch, cashbox, and status. The exact identifiers and verification process depend on provider documentation.

Uncertain terminal outcomes, duplicate callbacks, timeouts, reversals, and settlement delays require explicit state handling and idempotency.

## 9. Sales Management

### 9.1 Distinct business objects

Sales Order, Sales Invoice, and Receipt should be separate objects, even when created close together in a cash sale.

Candidate sales subdomains: quotations, sales orders, sales invoices, sales returns/credit documents, pricing and discounts, sales channels, delivery/fulfillment coordination, customer credits, and reporting.

### 9.2 Invoice data and snapshots

A sales invoice candidate includes organization, branch, customer, date, number, channel, currency, status, creator, and source order.

Lines may preserve product/service identity, description snapshot, quantity, unit, unit price, discount, tax basis/rate/result, and total. Historical invoice values must not silently change when catalog data changes.

### 9.3 Returns and cancellation

A return should reference the original invoice. Physical disposition of returned goods, financial credit/refund, and inventory movement are separate effects owned by their respective contexts.

Cancellation after an invoice is issued or goods delivered must not erase the historical invoice. It should use a permitted cancellation, return, reversal, or adjustment workflow.

### 9.4 Sales channels

The product-level requirement to record channel as structured transaction data is agreed. Candidate initial channels are in-store/physical, PinMarket, and other online/external. The detailed channel registry, attribution rules, fees, returns, and profitability calculations remain open.

## 10. Purchase Management

### 10.1 Distinct business objects

Candidate purchase flow:

Purchase Request → Purchase Order → Goods Receipt → Supplier Invoice → Payment/Settlement

These are separate objects. They may occur partially, asynchronously, or in different periods.

- Purchase Request: internal need/request.
- Purchase Order: commercial commitment to supplier.
- Goods Receipt: physical receipt, owned by Inventory.
- Supplier Invoice: supplier's financial/commercial invoice, managed by Purchasing under the candidate ownership model.
- Payment: cash/bank operation owned by Treasury.

A purchase order alone should not automatically be treated as a paid invoice or posted liability. Whether goods receipt creates an accrual/GRNI entry depends on the selected accounting policy.

### 10.2 Three-way matching

A candidate control compares Purchase Order, Goods Receipt, and Supplier Invoice for quantities, unit prices, tax, and additional costs. Tolerances, partial matching, exceptions, and approvals remain to be defined.

### 10.3 Landed costs and returns

Freight, insurance, customs, and other acquisition costs may need allocation to inventory items. The allocation policy must align with inventory valuation and accounting policy.

Purchase returns and supplier credit notes should reference source documents and separately represent physical stock movement and financial supplier-balance effects.

The periodic/perpetual inventory policy, GRNI treatment, and Iranian legal/accounting requirements remain open.

## 11. Inventory boundary

Inventory is an independent system and owns stock quantities, reservations, warehouse movements, and costing/valuation records.

Accounting consumes inventory-originated financial events through a contract. It must not directly alter inventory tables. Inventory must not directly write general-ledger journal lines.

Open topics include valuation method, timing of cost recognition, stock reservation for marketplace orders, damaged/returned stock, offline stock conflicts, and reconciliation between inventory valuation and ledger control accounts.

## 12. Tax and Compliance

### 12.1 Tax rules

A versioned, effective-dated tax rules engine is proposed. A rule may describe jurisdiction, tax type, applicability, basis, rate/formula, exemption, effective period, legal source, and publication status.

Transactions should preserve the rule version and calculated tax snapshot used at the time. A later rule change must not silently recalculate posted historical documents.

### 12.2 Tax concepts

The design distinguishes output tax, input tax charged, recoverable input tax, non-recoverable tax, income-tax adjustments, and payroll tax.

Tax charged on a supplier invoice is not automatically recoverable input tax. Legal eligibility and supporting evidence must be evaluated.

Accounting profit and taxable income are distinct; tax adjustments should be traceable rather than rewriting accounting records.

### 12.3 E-invoicing integration

A separate Tax Integration Gateway is proposed for preparing, validating, submitting, and tracking statutory electronic invoices.

Internal invoice state must remain separate from external submission/acceptance state. Submission attempts, external identifiers, responses, and retries must be traceable and idempotent.

Current Iranian tax, VAT, e-invoicing, taxpayer-system, signing, correction, cancellation, and retention requirements require research from current authoritative sources and qualified professionals. No tax rate or legal procedure in illustrative examples is a confirmed rule.

## 13. Organization, branches, identity, and access

### 13.1 Conceptual separation

- User: authentication identity.
- Organization: owner of business data.
- Employee: organization-specific work relationship.
- OrganizationMembership: user's membership in an organization.
- Role: organizational or specialist responsibility.
- Permission: allowed action.
- Scope: data range to which permission applies.

A user may belong to multiple organizations and have different roles/scopes in each.

### 13.2 Branches

A Branch belongs to an Organization. Branch may be an analytical and operational dimension for invoices, cashboxes, warehouses, employees, and reports. It should not automatically imply a separate legal entity or independent ledger.

### 13.3 Authorization

A candidate permission decision combines membership, role assignments, action permission, and scope. Candidate scopes include organization, branch, department, own records, and assigned records.

Server-side enforcement is mandatory. Opaque IDs or UI hiding alone are not security boundaries. Database-level defenses such as PostgreSQL Row-Level Security may be evaluated as defense in depth.

### 13.4 Separation of duties and approvals

Sensitive operations may require separate creator, approver, and executor roles. Approval is not equivalent to execution or financial posting.

A reusable, versioned approval workflow is proposed. Ownership transfer, last-owner protection, auditor read-only access, and offline permission leases/revocation require further design.

## 14. Notifications, tasks, and workflows

These concepts are separate:

- Notification informs a user that something happened.
- Task assigns work to a person or group.
- Workflow governs the stages and permitted transitions of a business process.

Business modules should publish documented domain events. Notification/workflow consumers should not mutate other modules' private records.

Candidate channels include in-app, local, push, email, and SMS. Tasks may include assignee, due date, priority, status, linked record, and completion evidence. Reminders need unique execution identities to avoid duplicate delivery.

Offline notifications and tasks must synchronize safely. Completing a task must not itself execute a financial operation.

## 15. Document and File Management

A Document is a business/legal/financial record; a FileObject is binary content such as PDF, image, or spreadsheet.

Business modules own their business documents. Shared file infrastructure owns binary storage, metadata, versions, access control, and retention.

Candidate relationship:

Document ↔ DocumentAttachment ↔ FileObject

A file may be attached to multiple records only if access checks do not allow one document's permission to bypass another's restrictions.

Proposed controls include file versioning, integrity hashes, private storage, encryption, malware scanning, file-type validation, access audit, selective offline caching, and retention/legal-hold policies. Retention periods and deletion obligations require legal research.

## 16. Reporting and Business Intelligence

### 16.1 Reporting categories

Candidate categories include financial, sales, purchasing, inventory, treasury, payroll, tax, and management reporting.

Financial statements and ledger reports should derive from posted accounting records, not simply from unposted sales/purchase documents.

### 16.2 Operational and analytical reporting

Operational reports may query current authoritative module data. Analytical reports may later use aggregates, materialized views, or a separate analytical store. A data warehouse is not assumed necessary for the first release.

### 16.3 Dimensions and traceability

Candidate dimensions include organization, branch, date/period, sales channel, party, product, warehouse, cost center, employee, and project.

Reports should support drill-down to source records and state their generation time, period, filters, and data status. Exports must enforce the same access rules as on-screen reports.

KPI formulas, profitability attribution, and aggregation policies remain open.

## 17. Integration and API

### 17.1 Integration gateway

External systems should connect through documented adapters/contracts. Integration code must not bypass domain ownership by writing directly into private tables.

Candidate capabilities: public API, PinMarket adapter, external inventory/sales adapters, webhook receiver and dispatcher, credential and connection management, mapping and reconciliation, retry/dead-letter handling, observability, and audit.

### 17.2 PinMarket flow

A candidate inbound marketplace flow:

1. Verify sender and message authenticity.
2. Validate schema, tenant/store mapping, and event identity.
3. Deduplicate using stable external IDs/idempotency keys.
4. Create or update the corresponding sales-side order through its application contract.
5. Coordinate inventory fulfillment/reservation through Inventory contracts.
6. Generate financial effects through Accounting Core contracts when the applicable event occurs.
7. Track payment-provider and marketplace settlement separately in Treasury.
8. Reconcile returns, cancellations, fees, and deposits.

Exact event mapping, API versions, authentication, and failure recovery remain open.

### 17.3 API/webhook safety

Evaluate authentication, scopes, rate limits, schema versioning, signatures, replay protection, ordering, retries, acknowledgements, and secret rotation. External messages are untrusted input and must be validated.

## 18. Offline-First and synchronization cross-cutting rules

Offline-first behavior affects every domain, not just the client database.

Candidate requirements:

- Durable local operation queue.
- Stable globally unique operation/event IDs.
- Idempotent command handling.
- Explicit acknowledgement and retry states.
- Versioned schemas and compatibility policy.
- Conflict resolution by domain semantics, not generic last-write-wins.
- Financial postings must never be silently overwritten.
- Device identity, revocation, and key lifecycle.
- Local encryption and secure session handling.
- Offline permission validity and expiry.
- Reconciliation and operator-visible exception handling.

The local/central database technologies and sync protocol remain undecided.

## 19. Audit, security, and observability

Security and audit are cross-cutting capabilities.

Candidate requirements:
- Organization-level tenant isolation.
- Least-privilege authorization.
- Audit of financial, permission, membership, ownership, and sensitive-data operations.
- Tamper-resistant audit storage.
- Secret and credential protection.
- Secure file handling.
- Structured logs, metrics, traces, and operational alerts.
- Recovery/replay tools for failed synchronization and integrations.
- Backup, export, and restore procedures tested across local and central data.

Audit events, business history, and accounting journal history serve different purposes and should not be collapsed into a single mutable log.

## 20. Architecture topics requiring explicit decisions

No final technology or detailed policy selection is made by this document. The following require resolution in OPEN_DECISIONS.md:

- Modular monolith validation and final bounded contexts.
- Local/central database and client technologies.
- Synchronization protocol and conflict policies.
- Chart of accounts and accounting standards.
- Journal lifecycle and period controls.
- Party/subledger ownership and reconciliation.
- Cash, bank, POS, cheque, and settlement rules.
- Inventory valuation and purchase accrual/GRNI.
- Sales/purchase tax and document rules.
- Iranian tax, e-invoicing, payroll, and statutory compliance.
- Multi-tenant isolation and authorization policy.
- Approval, notification, and offline workflow behavior.
- File retention and legal hold.
- Reporting metrics and analytical architecture.
- Public API and PinMarket/external integration contracts.
- Initial release priorities and edition boundaries.

## 21. Architecture discussion progress

The sessions have introduced or explored the following subjects:

1. Product identity, independence, scope, and offline-first requirements.
2. Accounting core and general ledger.
3. Chart of accounts and analytical dimensions.
4. Party, receivables, payables, and settlement allocation.
5. Treasury, bank reconciliation, cheques, POS terminals, and marketplace settlements.
6. Sales management.
7. Purchase management was identified as the next detailed design after sales; its full design remains pending.
8. Inventory/accounting ownership boundary.
9. Payroll and fixed assets remain to be designed in detail.
10. Tax and compliance concepts.
11. Organization, branches, users, roles, and permissions.
12. Notifications, tasks, and workflows.
13. Document and file management.
14. Reporting and business intelligence.
15. Integration and API architecture has been introduced but needs detailed design.

This list is a record of discussion coverage, not a release sequence or approval of every proposal.

## 22. Change control

When a design item is explicitly approved:

1. Record the decision in PRODUCT_DECISIONS.md.
2. Change the related item in OPEN_DECISIONS.md to Agreed and preserve its rationale/reference.
3. Update this document to distinguish approved rules from remaining proposals.
4. Do not silently erase superseded decisions or historical context.

Until then, the designs in this document remain proposals for review.


## 23. Consolidated session notes and explicit caveats

The following refinements capture details emphasized during the architecture discussions. They remain proposals unless independently recorded as agreed in PRODUCT_DECISIONS.md.

### 23.1 Sales and purchase event separation

- A sale, invoice issuance, receivable creation, payment capture, provider settlement, and bank deposit must be modelled as distinct facts.
- A purchase request, purchase order, physical goods receipt, supplier invoice, supplier credit/return, and supplier payment must be distinguishable.
- Cash-sale timing may make some events occur together, but this does not make their business identities interchangeable.
- The exact point at which a sale or purchase is recognized in the general ledger depends on accounting policy and applicable law.

### 23.2 Tax calculation and legal status

- A tax amount stated on a supplier invoice is not automatically a recoverable input-tax credit.
- Tax rules need effective dates and version identity; invoice-time calculation evidence must be retained.
- Accounting profit and taxable income are separate calculations.
- A locally issued invoice, an outbound electronic-invoice submission, and the external authority's response are separate states.
- Iranian statutory schemas, tax rates, deadlines, authentication, and correction/void procedures require current official verification. Illustrative rates or calculations from design discussions are not legal guidance.

### 23.3 Organization and access

- A global login identity must not be confused with an organization's membership or an employee relationship.
- A user's roles and permissions may differ between organizations and branches.
- A permission is meaningful only together with its action and data scope.
- UI hiding and non-guessable identifiers are not sufficient tenant-isolation controls.
- Offline permission caching, revocation timing, and high-risk actions need explicit policies.

### 23.4 Shared infrastructure boundaries

- Notification delivery, task completion, and workflow approval do not themselves execute a financial operation.
- File storage infrastructure does not own the commercial or accounting meaning of the documents to which files are attached.
- Reporting must respect the source module's authority and the user's export permissions.
- Integration adapters must not bypass module ownership through direct table writes.

### 23.5 Current design coverage versus completion

The following areas have been introduced at a conceptual level: accounting core, chart of accounts, party/subledgers, treasury/POS, sales, purchase concepts, tax/compliance, organization/access, notifications/workflow, document/file management, reporting, and integration/API.

This does not mean every area has completed detailed design. In particular, the purchase module, payroll, fixed assets, inventory valuation/accounting contract, Iranian statutory compliance, API contracts, synchronization technology, and release prioritization still require further work.



## 24. Detailed Purchase Management Architecture (Proposal)

This section expands Section 10. The design remains provisional and must not be interpreted as an approved product decision or implementation specification.

### 24.1 Context ownership and dependencies

Purchasing owns procurement intent and commercial source documents: requests, supplier quotations where enabled, purchase orders, supplier-invoice source documents and snapshots, purchase-return/credit-note source documents, and matching evidence.

Inventory owns goods receipts, inspection/disposition, stock movements, quantities, reservations, and valuation. Treasury owns payment execution and cash/bank movements. The Receivables/Payables context is the candidate owner of supplier open items, advances, settlement allocations, and payable aging; this boundary remains unresolved. Accounting Core owns posting rules and posted general-ledger records. Tax & Compliance owns tax-rule interpretation/evidence and statutory submission lifecycle. Shared Document/File infrastructure owns binary storage and file lifecycle, not the business meaning of purchase documents.

All cross-context effects use documented commands/events and stable references. No module directly writes another module's private tables.

### 24.2 Configurable lifecycle

Candidate flow:

Purchase Need/Request → Supplier Sourcing/Quotation (optional) → Purchase Order (optional by policy) → Goods Receipt and/or Service Acceptance → Supplier Invoice → Matching/Exception Resolution → Payable Open Item → Payment/Settlement → Reconciliation.

Not every purchase must pass through every stage. A small business may record a direct purchase invoice; a controlled organization may require request, approval, order, receipt, invoice, and payment. Policy-driven controls should not force enterprise workflow on every small store.

A purchase order is a commitment, not proof of receipt, liability, or payment. A goods receipt is a physical/operational fact, not automatically an invoice or payment. A supplier invoice is not proof that payment was executed.

### 24.3 Candidate records and ownership

- **PurchaseRequest** — requested items/services, quantities, needed-by date, branch/department, purpose, estimated cost, requester, and approval state.
- **SupplierQuote** — supplier offer, validity, quoted lines/prices, currency, delivery terms, tax representation, and attachments. Preserve the selected quote snapshot.
- **PurchaseOrder** — supplier, organization/branch, dates, expected delivery, currency, terms, lines, approved quantities/prices, status, and source request/quote references.
- **GoodsReceipt** — Inventory-owned record of received quantities, warehouse, receipt time, inspection, lot/serial/batch data, accepted/rejected quantities, and source order-line references.
- **ServiceAcceptance** — candidate evidence for non-stock services; not a fabricated stock receipt.
- **SupplierInvoice** — supplier source-document identity, commercial/tax line snapshots, issue/receipt dates, currency, order/receipt references, charges, and validation state.
- **PurchaseReturn** — Purchasing-owned commercial return instruction; physical return movement is Inventory-owned.
- **SupplierCreditNote** — supplier-issued credit source document; payable effects go through the payable contract.
- **LandedCostDocument** — freight, insurance, customs, handling, or other acquisition-cost evidence and allocation basis.
- **MatchingCase** — line-level comparison of order, receipt/service acceptance, invoice, and cost documents, including allocations, exceptions, tolerances, decisions, and approval evidence.

These are conceptual records; final aggregate boundaries and schemas require validation.

### 24.4 Partial and many-to-many procurement

The model must not assume one order equals one receipt equals one invoice.

- One order may be fulfilled by multiple partial receipts.
- One supplier invoice may bill several orders or receipts.
- One order may be invoiced through multiple supplier invoices.
- An invoice may arrive before, during, or after physical receipt.
- A receipt may be accepted in part and rejected in part.
- Invoice lines may be allocated across multiple order/receipt lines.
- Purchases may be inventory-related, direct-to-expense, service-based, or non-stock.

Use explicit allocation records rather than inferred relationships. Quantity and amount matching must respect unit conversions, currency precision, tax basis, and rounding policy.

### 24.5 Matching and exceptions

Three-way matching is a candidate control among Purchase Order, Inventory Goods Receipt/Service Acceptance, and Supplier Invoice. Matching should occur at line/allocation level, not only at document totals.

Compare supplier and organization identity; item/service and unit; ordered, received, accepted, rejected, returned, and invoiced quantities; price, discount, currency and exchange evidence; tax category/basis/rate/amount; additional charges; dates/references; and duplicate invoice identity.

Candidate exceptions include invoice without order, receipt without order or over-receipt, invoice quantity above accepted quantity, price variance beyond tolerance, duplicate supplier invoice, tax/currency mismatch, rejected goods still invoiced, missing service acceptance, unallocated landed cost, and credit note without a valid source.

Configured tolerances may allow automatic matching only under an explicit policy. Tolerance must never silently rewrite source documents. Out-of-tolerance cases create an exception requiring an authorized disposition: accept variance, request correction/credit, return goods, amend a future order, or hold payment. Tolerances, approval limits, and auto-match eligibility remain open.

### 24.6 Supplier invoice and payable lifecycle

Purchasing preserves supplier invoice identity and immutable transaction-time line snapshots. Validation covers supplier identity, document number/date, currency, arithmetic, tax evidence, line totals, duplicate detection, and order/receipt/acceptance references.

Candidate invoice states: Draft/Entered → Submitted for Validation → Matched/Partially Matched/Exception-Held → Approved for Financial Processing, with Rejected/Disputed and Corrected/Superseded paths preserving history.

The candidate payable boundary converts an approved invoice (or another legally/accountingly valid obligation source) into supplier open items. Purchasing does not write journal lines. Accounting Core posts financial events according to approved rules. Whether liability is recognized at invoice approval, receipt/accrual, or another point depends on accounting policy and Iranian requirements.

### 24.7 Advances and prepayments

Supplier advances must remain distinct from expenses, inventory receipts, and final invoice settlement.

Candidate flow: approved advance request → Treasury payment execution/confirmation → supplier advance/open debit balance → later invoice/receipt matching → explicit advance application to payable open items → traceable residual, refund, dispute, or forfeiture.

Allocation must not post or execute the original payment again. Advance accounting, tax treatment, and evidence require policy/legal validation.

### 24.8 Returns, rejected goods, and supplier credits

A return has separate effects:
1. Commercial authorization/return request in Purchasing.
2. Physical inspection, quarantine, dispatch, and stock movement in Inventory.
3. Supplier balance adjustment/refund/credit in Payables/Treasury, with posting by Accounting Core through contracts.

Support partial returns, returns before/after invoice, replacement goods, supplier credit notes, cash refunds, and offsets against future invoices. Link to original receipt/invoice/order when known; record exceptions when references are absent.

Rejected-at-receipt quantities must not become accepted available stock. If an invoice includes rejected quantities, matching creates an exception/hold rather than silently reducing the invoice. Replacement shipments link to the original issue without duplicating accepted quantities.

### 24.9 Landed costs

Distinguish costs directly attributable to goods, shared costs allocated across lines, period expenses not eligible for capitalization, and costs known only after receipt. Candidate allocation bases include quantity, weight, volume, value, or evidenced manual allocation. Preserve source, selected basis, rounding residual, and later adjustments. Capitalization eligibility and method depend on inventory valuation/accounting policy and applicable standards; no method is approved here.

### 24.10 Services and non-stock purchases

Services and operating expenses may use procurement controls but must not create fictitious inventory receipts. Service acceptance may evidence delivery. Expense classification and cost-center/project attribution are separate from stock valuation. Accounting Core applies approved mapping and recognition rules.

### 24.11 Offline-first behavior

- Create local requests and draft orders offline with stable client-generated IDs and device identity.
- Preserve immutable revisions for approved/issued orders; concurrent edits create explicit revision conflicts, not last-write-wins.
- Detect supplier invoice duplicates using organization, supplier identity, supplier document number/date, currency/amount, and corroborating evidence; do not assume one weak field is globally unique.
- Submit offline receipt commands to Inventory with device/event identity; central acceptance and stock conflict handling remain Inventory responsibilities.
- Matching references exact versions of order, receipt, invoice, tax snapshot, and policy.
- Retries are idempotent; acknowledgements distinguish accepted, rejected, duplicate, and conflict outcomes.
- Sync conflicts never silently change posted financial records or accepted stock movements.
- Offline approval authority follows the cross-cutting offline authorization policy.

### 24.12 Candidate events and contracts

Candidate events: PurchaseRequestSubmitted/Approved, PurchaseOrderIssued/Amended/Cancelled, GoodsReceiptRecorded/Accepted/Rejected (published by Inventory), ServiceAccepted, SupplierInvoiceRecorded/Validated/Approved/Disputed, MatchingExceptionRaised/Resolved, PurchaseReturnAuthorized, SupplierCreditNoteRecorded, LandedCostAllocated, SupplierAdvancePaid, PayableOpenItemCreated, and PurchaseDocumentClosed.

Event envelopes should include stable event ID, organization ID, source context/record ID, schema version, occurred/recorded timestamps, actor/device identity where applicable, correlation/causation IDs, and references to immutable source snapshots. Minimize sensitive financial payloads; consumers retrieve authorized details through contracts. Names and payload schemas remain provisional.

### 24.13 Invariants

1. Purchase order, receipt, supplier invoice, payable, payment, and bank settlement are distinct facts.
2. Purchasing never writes Inventory or Treasury private records.
3. Inventory owns accepted/rejected quantities and physical movements.
4. Treasury owns payment execution and cash/bank movements.
5. Payable allocation does not re-execute or repost the original payment.
6. Supplier invoices and purchase orders cannot silently overwrite posted journal entries.
7. Matching preserves line-level evidence and source-document versions.
8. Returns separate commercial, physical, and financial effects.
9. Historical invoice snapshots remain stable when supplier/product/tax master data changes.
10. Offline retries and event replay cannot create duplicate receipts, invoices, payable items, or postings.
11. GRNI/accrual and inventory-cost recognition remain policy-driven until explicitly decided.
12. Every exception, override, approval, and correction is attributable and auditable.

### 24.14 Open design items

Still unresolved: mandatory versus optional request/order workflows by edition/business type; ownership and exact model of supplier open items; three-way-match tolerances and approval matrix; invoice recognition and GRNI; periodic versus perpetual inventory accounting; landed-cost capitalization/allocation; supplier advance accounting/tax; supplier identity and duplicate-document rules; service acceptance controls; return/replacement rules; offline approval limits; and Iranian legal requirements.


## 25. Purchase Corrections and Inventory Domain Boundary (Proposal; 2026-11-25)

This section clarifies and, where necessary, supersedes earlier purchase-workflow wording. It records architecture proposals only; it does not add approved product decisions.

### 25.1 Purchasing workflow optionality

Purchase Request and Supplier Quotation are optional workflow capabilities, not universal prerequisites. A small retailer must be able to record a direct purchase without first creating a request or obtaining quotations. Organizations may enable or require these controls through policy based on purchasing category, value/risk thresholds, approval level, or edition. The workflow must support both lightweight direct purchasing and controlled procurement without forcing every organization through the same sequence.

### 25.2 Payables boundary remains open

No final ownership assignment is made for Payables. Before creating a separate Payables domain, architecture must evaluate:
- whether party subledger and customer/vendor open items are part of Accounting Core;
- whether receivables and payables are separate bounded capabilities or accounting subdomains;
- ownership of allocation, aging, advances, settlement state, and reconciliation references;
- how operational modules request financial recognition without writing journals or mutating another domain's records.

The chosen boundary must preserve one authoritative owner for each financial balance and avoid duplicate ledgers.

### 25.3 Goods receipt and liability recognition

Physical receipt and supplier invoice are distinct business facts, but their inventory and accounting consequences must be designed together. A receipt can precede an invoice. The architecture therefore needs a policy for received-not-invoiced goods, potentially involving GRNI or estimated accruals, together with:
- recognition trigger and accounting date;
- provisional versus final valuation basis;
- treatment of freight and other landed costs;
- invoice-to-receipt variance and later adjustment;
- reversal/correction behavior and period close;
- interaction with periodic or perpetual inventory accounting.

No GRNI, accrual, or liability-recognition policy is selected in this proposal. Accounting Core owns journal posting; Inventory owns physical quantities and movement facts; the final financial treatment depends on approved accounting policy and the selected valuation model.

### 25.4 Inventory as a cross-workflow operational domain

Inventory is a standalone operational domain and is not subordinate to Purchasing. It must support stock movements arising from at least:
- purchasing receipts and supplier returns;
- sales fulfillment and customer returns;
- inter-warehouse and inter-location transfers;
- stock counts, corrections, damage, quarantine, and waste;
- independent opening balances and operational adjustments;
- future production consumption, work-in-progress movements, and finished-goods receipts, if production is introduced.

### 25.5 Proposed ownership boundary

Inventory is the authoritative owner of operational stock state, physical custody/location records, stock movement history, reservations/allocations against stock, stock counts, quarantine and disposition state, and traceability dimensions such as lots, expiry dates, and serial numbers.

It does not own product identity/master description, commercial purchase/sales documents, customer or supplier balances, cash/bank execution, or general-ledger journals. Product/Catalog owns product identity; Purchasing and Sales/Orders own their commercial documents and demand; Treasury owns money movement; Accounting Core owns financial books and posting. Other domains interact through explicit commands, events, and read contracts rather than direct writes to Inventory-owned records.

Physical presence, legal/economic ownership, and operational availability are separate dimensions. The design must allow goods held at a location without being owned by the organization, and organization-owned goods held at a third-party location. This is a capability requirement for further design, not a finalized custody or consignment model.

### 25.6 Boundary invariants

- No external domain directly mutates Inventory-owned tables or ledger entries.
- Commercial authorization does not itself create a physical stock movement.
- A stock movement does not itself imply a supplier liability, customer receivable, cash movement, or journal entry.
- Every accepted movement is traceable to its source operation, actor/device, time, and correction/reversal history.
- Inventory quantity facts and accounting valuation/posting facts remain separately owned but contractually reconcilable.
- Reservation/commitment does not silently reduce physical on-hand quantity; it changes the quantity's operational availability.

The detailed warehouse hierarchy, item/unit model, movement ledger, quantity semantics, document lifecycles, concurrency/offline rules, and costing integration remain to be designed in subsequent sections.


## 26. Inventory Organization, Branch, Warehouse, and Storage Location Model (Proposal; 2026-11-25)

This section defines a proposed conceptual model for the physical and operational structure used by Inventory. It is not an approved product decision.

### 26.1 Organization

Organization is the tenant/business boundary. Inventory records, policies, permissions, and stock ownership must be scoped to an organization. Organization identity should be available for explicit tenant-boundary validation rather than relying solely on indirect joins through a warehouse.

### 26.2 Branch

Branch represents an operating or geographic unit, such as a retail store, distribution center, or office. A branch is not an inventory container and does not automatically imply one warehouse. A branch may have several warehouses and operational areas. Some central warehouses may have no direct branch association.

Proposed attributes include organization, stable code, display name, branch type, address/geographic data where relevant, status, and optionally timezone. Deactivation must preserve historical references.

### 26.3 Warehouse

Warehouse is an inventory-control unit, not necessarily a separate legal entity or a branch. Proposed attributes include organization, optional branch association, stable code, name, classification, status, and operational capabilities/policies.

A common Warehouse model with configurable classifications is preferred over separate models for retail, central, returns, quarantine, and damaged-goods warehouses. A small business should not be forced to model complex logistics structures.

A warehouse record belongs to the organization whose inventory records it controls. Physical ownership of the building and third-party operation are separate facts and must not be inferred from this relationship.

### 26.4 Storage Location

StorageLocation is a hierarchical node within a warehouse. A self-referencing parent relationship can represent zones, aisles, racks, shelves, and bins without requiring a new entity for each physical level.

Candidate attributes: warehouse, parent location, code, name, location type, active state, stockable capability, and display ordering. The design must prevent cycles, enforce warehouse-consistent parentage, and define whether stock may be held at parent nodes or only at leaf/stockable nodes.

The level of detail is configurable: a basic shop may track stock only by warehouse, while a distribution center may require bin-level precision.

### 26.5 Physical custody and stock ownership

The model must distinguish:
- the organization that owns the stock for inventory/accounting purposes;
- the warehouse/location where the stock is physically held;
- the party operating or providing the warehouse;
- the party authorized to execute and confirm operations.

This supports organization-owned stock held by a logistics provider without transferring stock ownership to that provider. Third-party-owned stock held in an organization's facility may also be required, but its accounting and contractual treatment remains to be designed.

### 26.6 Physical and virtual/operational locations

The design should support both physical positions and operational endpoints. Candidate endpoints include receiving, inspection, quarantine, damaged, waste, picking, dispatch, and in-transit. They must not be conflated prematurely with stock condition/status: the later movement-ledger design will decide which concepts are location nodes, stock statuses, or movement states.

### 26.7 Proposed relationships and constraints

- Organization has many branches and warehouses.
- Branch may have many warehouses; warehouse may have zero or one branch association in the initial proposal.
- Warehouse has many StorageLocation nodes.
- StorageLocation may have child nodes in the same warehouse.
- Branch and warehouse codes are unique within their organization; location codes are unique within their warehouse.
- Every related record must pass organization-boundary validation.
- Parent-child location relationships cannot cross warehouses or create cycles.
- Historical references remain stable after names and display attributes change.
- Warehouses and locations with operational history are deactivated/closed, not physically deleted.
- Inactive facilities reject ordinary new operations while allowing explicitly authorized close-out/correction workflows.

### 26.8 Unresolved decisions

Nested branches/regions; shared warehouses; custody contracts and third-party access; physical versus virtual location modeling; quarantine/returns/damaged classification; warehouse-level versus bin-level tracking defaults; multiple physical sites per warehouse; effective-dated branch/warehouse reassignment; and detailed permissions remain open. No implementation schema is frozen by this proposal.


## 27. Product, Unit of Measure, and Conversion Architecture (Proposal; 2026-11-25)

This is a proposed conceptual contract for Inventory and adjacent commercial domains. It does not freeze implementation schema or add approved product decisions.

### 27.1 Product identity versus inventory measurement

Product/Catalog owns product identity, descriptive attributes, classification, and other product-master facts. Inventory owns per-organization/per-facility stock quantities and stock operations. A product's inventory measurement policy describes how its stock is quantified and tracked; it must not be confused with product identity.

A service or non-stock item must be distinguishable from an inventory-tracked product so that commercial documents do not accidentally generate physical stock movements.

### 27.2 Shared unit vocabulary

A shared Unit of Measure vocabulary is preferred over independent unit definitions in Purchasing, Sales, and Inventory. Conceptual entities include MeasurementDimension and UnitOfMeasure. A unit belongs to a dimension such as count, mass, length, area, volume, or time. Organization-defined units, aliases, localization, and custom dimensions remain open.

### 27.3 Base inventory unit

The initial proposal is one canonical base inventory unit per stock-tracked product. All stock movement quantities are normalized to that unit for a given product. Purchasing and Sales may express document quantities in other units, such as case, pack, bottle, or vendor-specific package.

The source document's entered quantity and unit must be preserved alongside the normalized base quantity. The exact conversion factor, conversion definition/version, and relevant package identity must be snapshotted on the transaction/movement so historical quantities remain reproducible.

### 27.4 Conversion classes

1. **Deterministic dimension conversion:** exact unit-scale conversion within the same dimension, such as kilogram to gram or meter to centimeter.
2. **Product-specific packaging conversion:** a product-specific package relationship, such as one case containing a defined number of bottles. Package composition can vary by product and over time.
3. **Measurement-dependent conversion:** conversions such as mass-to-volume or count-to-mass that require an actual measurement or validated product-specific factor. The system must not assume a universal conversion from unit labels.

Conversion chains should resolve to a precise effective factor where possible. Intermediate rounding must not accumulate silently.

### 27.5 Packaging definitions

PackagingDefinition and PackagingComponent are proposed concepts, distinct from generic units. They describe a product's packaging composition and may be versioned/effective-dated. Purchasing may maintain supplier-specific purchase packaging and Sales may maintain sales packaging, while Inventory receives normalized quantities and conversion evidence through contracts. Whether package master data belongs to Catalog, a shared measurement capability, or the commercial domains remains unresolved.

### 27.6 Multiple and variable quantity attributes

The model must distinguish:
- alternate units that represent the same quantity (e.g. cases versus individual bottles);
- independent measured attributes (e.g. sheet count and actual aggregate weight);
- variable/catch-weight quantities where each received or sold unit may have a measured weight/length/volume.

A single base unit with secondary measurements may be sufficient for many products. A specialized catch-weight model may be required for variable-measure goods. No final model is selected.

### 27.7 Precision and arithmetic

Decimal arithmetic is required for stock quantities, conversion factors, and monetary/valuation calculations; binary floating-point must not be used as the authoritative persisted quantity representation. Storage precision, allowed fractional scale, display precision, and rounding rules are separate policy concerns.

The system should retain source quantity/unit, conversion factor/version, normalized base quantity, and any actual measurement evidence. Rounding must occur at explicitly defined boundaries and be reproducible. Product/unit-specific precision must not silently truncate quantities.

### 27.8 Traceability is not measurement

Lot/batch, expiry date, and serial number are traceability dimensions, not units of measure. Their relationship to quantities must be enforced by the selected product tracking policy. A serialized product may have a quantity of ten units and ten serial identities; the serial number is not a substitute for the stock quantity.

### 27.9 Proposed invariants

- Every stock-tracked product has a defined base inventory unit.
- Every movement quantity is normalized to the product's base unit.
- Conversions are dimensionally valid or explicitly product-specific and evidenced.
- Historical documents and movements retain the exact conversion snapshot used.
- A conversion or packaging change affects future operations only unless a controlled migration/reconciliation is explicitly performed.
- Non-stock services do not create stock movements.
- Lot/serial traceability totals reconcile with stock quantities according to policy.
- Decimal precision and rounding are explicit and auditable.

### 27.10 Unresolved design decisions

Base-unit changes after stock activity; multiple independent stock units; ownership of package definitions; custom units and dimensions; supplier/customer-specific packaging; catch-weight and variable-measure products; precision/rounding policy; and the exact shared-service/module boundary for measurement vocabulary remain open.


## 28. Inventory Movement Ledger, Posting, and Balance Architecture (Proposal; 2026-11-25)

This section defines a proposed operational stock ledger model. It does not finalize implementation schema or approved product decisions.

### 28.1 Source of truth and conceptual records

The posted stock movement ledger is the historical authority for inventory quantity effects. Current balance and historical snapshot structures are projections/aggregates for efficient reads, not alternative authorities.

Conceptual records:
- **StockMovement:** the operational movement document/command and lifecycle.
- **StockMovementLine:** product, entered quantity/unit, normalized quantity, and applicable tracking details.
- **StockLedgerEntry:** signed effect on one stock dimension.
- **StockBalance:** current aggregate used for fast reads and availability/concurrency decisions.
- **StockSnapshot:** aggregate at a defined historical cutoff.
- **Correction/Reversal Link:** explicit reference from corrective entries to the original posted effect.

These are conceptual boundaries; they may map to fewer or more physical tables after detailed schema design.

### 28.2 Ledger entry semantics

A ledger entry should identify organization, product, stock location dimensions, base unit, signed quantity delta, operation/source reference, actor/device context, and relevant traceability dimensions. Candidate stock dimensions include warehouse, optional storage location, owner/custodian, stock status, lot/batch, and serial identity.

The signed delta represents a quantity effect; it does not explain the business reason by itself. Movement type and source document remain mandatory for interpretation and audit.

All posted movement quantities are normalized to the product's base inventory unit while the entered source quantity, unit, conversion factor/version, and normalized amount are retained for reproducibility.

### 28.3 Physical quantity versus status/location

The model distinguishes:
- physical quantity entering/leaving the organization's controlled stock;
- movement between warehouses/locations;
- reclassification between stock statuses such as available, quarantine, damaged, or inspection;
- reservations/commitments, which are not physical stock movements.

A status or location change must not accidentally change total physical quantity. The detailed representation—paired ledger entries, transfer between stock dimensions, or a specialized reclassification record—remains to be finalized.

### 28.4 Transfer lifecycle and in-transit stock

A transfer may progress through request/authorization, picking, dispatch, in-transit, partial receipt, discrepancy resolution, and closure. On dispatch, source stock is reduced and stock is represented in an in-transit position. On receipt, the received quantity is moved into the destination position. Partial receipts and shortages/damage must be explicit; dispatch quantity must not be silently assumed to equal receipt quantity.

The in-transit position may be modeled as a virtual warehouse/location or another explicit ledger dimension. Regardless of representation, a normal internal transfer does not change total stock ownership of the organization.

### 28.5 Balance and snapshot projections

StockBalance is maintained for efficient operational reads. Ledger posting and the corresponding balance effect must share a consistency boundary or use a controlled mechanism that prevents a committed ledger entry from being omitted or applied twice to the balance. Reconciliation compares balance projections with ledger-derived totals and reports discrepancies; it must not silently rewrite posted history.

StockSnapshot may support historical reporting, period-end views, recovery, and bounded replay. Snapshot cutoff semantics, rebuild procedure, and retention remain open.

### 28.6 Atomic posting and concurrency

A posting command should validate its source, permissions, stock policy, tracking constraints, and available quantity; serialize competing updates to the affected stock dimensions; write the movement and ledger effects; update balance projections; and persist the idempotent result as one atomic operation within the applicable transaction boundary.

When several stock keys are affected, locks should be acquired in deterministic order. Cross-warehouse or multi-location operations must define whether all effects commit atomically or use an explicit multi-stage workflow. Negative stock is not an implicit database side effect; it requires an explicit organization/product/channel policy.

### 28.7 Idempotency and offline command handling

Each movement command carries a stable client-generated operation identifier scoped to its organization and origin context. The server stores a payload fingerprint and final processing result:
- same key + same payload: return the prior result without duplicating effects;
- same key + different payload: reject and record a conflict;
- new key: validate as a new operation.

Occurrence time supplied by a device is distinct from server recording time and any approved effective date. A device clock cannot independently establish authoritative ledger order. Delayed offline commands require validation against current stock, authorization, and period policy when synchronized.

### 28.8 Immutable posting and correction

Draft documents may be edited under workflow controls. Once posted, ledger effects are immutable. A correction is represented by linked reversal and/or adjustment entries with reason, actor, authorization evidence, and references to the original operation. Backdated corrections and closed-period handling require explicit accounting and inventory policy.

### 28.9 Accounting integration boundary

Inventory emits durable, versioned movement/receipt facts through an idempotent integration contract. Accounting Core independently evaluates recognition, valuation, GRNI/accrual, and journal policy. Inventory does not create or directly mutate journal entries. The integration must support retries, duplicate delivery, traceable processing status, and reconciliation between operational movements and financial postings.

### 28.10 Proposed invariants

- Posted stock history is append-only; no silent edit/delete.
- Every posted effect is attributable to an organization, product, source operation, and actor/device context.
- Ledger quantity is expressed in the canonical base unit.
- Balance projections reconcile to posted ledger effects.
- A committed movement and its balance effect cannot be partially persisted.
- Repeated commands cannot create duplicate stock effects.
- Status/location changes are distinguishable from changes in total physical stock.
- Internal transfers preserve organizational ownership totals, including in-transit quantity.
- Reservations do not masquerade as physical stock movements.
- Accounting posting remains owned by Accounting Core.

### 28.11 Unresolved design topics

Persisted separation of Movement and Ledger Entry; exact ledger dimensions and granularity; transfer/in-transit representation; status reclassification mechanics; reservation ledger boundary; balance projection and snapshot/rebuild strategy; negative stock policy; lock granularity and multi-key atomicity; offline ordering/backdating; correction approval and closed-period policy; event/outbox delivery; and ledger partitioning/retention remain open.

## 29. Inventory Availability, Reservation, and Channel Allocation Architecture (Proposal; 2026-11-25)

This section defines proposed operational semantics for physical stock, commitments, and channel-facing availability. It is not an approved product decision or final database schema.

### 29.1 Distinct quantity concepts
- On-hand: physical quantity within the organization's operational control.
- Eligible on-hand: the portion of on-hand that passes allocation rules for stock status, quality, expiry, ownership/custody, location, and organization policy.
- Reserved: eligible quantity committed to a specific demand and allocated to actual stock dimensions. It is not a physical stock issue.
- Available: eligible on-hand less active confirmed reservations/allocations, subject to applicable policy.
- In-transit: dispatched quantity not yet accepted at destination.
- Channel quota: policy-defined capacity assigned to a channel, not a customer reservation.
- Sellable availability: quantity a channel may offer after eligibility, commitments, and quota rules are applied.

Baseline formula: Available = EligibleOnHand - ActiveReservations. Quota, safety stock, holds, backorders, and other buffers may further constrain channel sellable availability.

### 29.2 Eligibility and status
Physical presence does not imply eligibility. Quarantined, damaged, expired, inspection-pending, recalled, or otherwise blocked stock is excluded by default. Eligibility is determined by explicit policy and traceability dimensions. Status changes do not themselves imply physical quantity loss.

### 29.3 Reservation intent and allocation
Separate a demand's reservation intent/request from confirmed allocation to stock. A pending request does not reduce available quantity. Confirmed allocations identify actual product, warehouse, and applicable location/owner/status/lot/serial dimensions.

Reservations should support multiple allocations, multiple warehouses, partial allocation, partial consumption, release, cancellation, and expiry. Candidate conceptual records include StockReservation, StockReservationLine, ReservationAllocation, and ReservationEvent; final persistence boundaries remain open.

### 29.4 Lifecycle
Candidate states: requested/pending confirmation, confirmed, partially reserved, released, consumed, expired, and cancelled. The state machine, legal transitions, timeout behavior, and approval rules require further design. Every transition is auditable and idempotent.

### 29.5 Consumption and physical issue
Reservation consumption and physical picking/dispatch must be coordinated so the same quantity is never simultaneously free for a competing reservation and still committed to the original demand. The transition should be atomic within one consistency boundary or implemented as a durable, recoverable state machine. Partial dispatch consumes only the dispatched quantity; the remainder stays reserved or is released according to policy.

### 29.6 Multi-warehouse fulfillment
A reservation intent may be allocated across multiple warehouses/locations. Allocation must record the actual stock dimensions and support partial fulfillment. A product-level aggregate availability response is informational and cannot substitute for atomic allocation against specific stock dimensions.

### 29.7 In-transit treatment
In-transit stock is not destination on-hand and is not sellable at the destination by default. It remains explicitly traceable until receipt or discrepancy resolution. Organizational stock reporting and valuation may include in-transit stock under separate rules; sellable availability must not infer destination availability from dispatch alone.

### 29.8 Channel contract and quotas
POS, PinMarket, and independent sales channels consume a shared Inventory availability/reservation contract. They do not own or directly mutate authoritative inventory balances or reservation records.

Channel quota/allocation is distinct from customer reservation. Channel sellable availability is constrained by eligible stock, active commitments, and channel policy. Reallocation of quota must not silently revoke confirmed customer reservations. Inventory (or an explicitly owned inventory policy subdomain) governs quota and availability rules; Sales owns the commercial order and channel context.

### 29.9 Cancellation, expiry, and offline operation
Cancellation before physical issue releases reservation without changing on-hand. Expiry follows explicit policy and is idempotent. Offline devices may queue pending reservation requests, but cannot guarantee global shared availability while disconnected. Offline selling that must be guaranteed requires bounded capacity preallocated to a branch/device or another formally controlled offline quota, reconciled on synchronization.

### 29.10 Concurrency and negative stock
Reservation validation and confirmation must be one atomic operation with appropriate serialization for affected stock dimensions. A separate read followed by a later write is unsafe. Default proposal is to prevent negative allocatable stock. Controlled exceptions require explicit policy, permission, reason, and audit evidence. Unrestricted negative stock is not recommended for initial release. Negative on-hand and over-reservation are distinct invariants.

### 29.11 Proposed invariants
- Reservation is a commitment, not a physical movement.
- Only confirmed allocation reduces available quantity.
- Every confirmed reservation is linked to a source demand and actual stock allocation.
- Blocked stock is not eligible by default.
- In-transit stock is not destination sellable stock by default.
- Reservation release/expiry/consumption is idempotent and auditable.
- Reservation consumption and physical issue cannot expose the same quantity for duplicate allocation.
- Channel quota is not customer reservation.
- All sales channels use the shared Inventory contract.
- Offline global guarantees require preallocated bounded capacity or central confirmation.
- Negative stock exceptions are explicit and auditable.

### 29.12 Unresolved topics
Reservation module ownership; lifecycle state machine; expiry; safety stock and buffers; priority/fairness; multi-warehouse allocation optimization; quota governance; offline capacity design; negative-stock exception model; backorders/preorders; third-party/consignment eligibility; and reservation reconciliation/rebuild remain open.

## 30. Inventory Operational Document Architecture (Proposal; 2026-11-25)

This section describes proposed document workflows for receipts, issues, transfers, returns, adjustments, opening balances, and counts. It does not approve final schema or product policy.

### 30.1 Shared document foundation
Use a shared conceptual InventoryDocument and InventoryDocumentLine foundation, with specialized behavior and validation by document type. The header identifies organization, document type, stable internal ID, display number, status, operational scope, source references, document/occurrence/recording timestamps, creator, approver, posting actor/time, and idempotency identity. Lines preserve product, entered quantity/unit, conversion snapshot/version, normalized base quantity, source-line reference, location, and applicable lot/batch/serial details. Transfer documents additionally identify source and destination.

This is a conceptual boundary; the final physical table structure is not fixed.

### 30.2 Lifecycle and posting boundary
Candidate lifecycle: Draft, Submitted, Approved, Posted, Closed, with Rejected/Cancelled before posting and Reversed after corrective posting. Approval does not itself change stock. Posting creates immutable ledger effects. Small organizations may be allowed to create and post in one authorized operation; larger organizations may require review and segregation of duties. Partial posting must identify exactly which lines and quantities have posted and what remains.

### 30.3 Receipts
Receipt types include supplier receipts, customer returns, transfer receipts, production receipts, consignment/third-party receipts, opening stock, and positive adjustments. Preserve delivered, accepted, quarantined, rejected, and inspection-pending quantities separately. Accepted eligible quantity increases eligible on-hand; quarantined quantity is physical but blocked. Rejected goods still physically held at the receiving site require explicit custody/location tracking and are not automatically treated as accepted owned stock. Support multiple partial receipts against a source order/line.

### 30.4 Issues
Issue types include sales dispatch, supplier return, internal consumption, production issue, scrap/disposal, transfer dispatch, and negative adjustment. Validate permissions, stock eligibility, warehouse/location, reservation linkage, lot/serial constraints, and negative-stock policy. A sales order does not itself prove physical issue. Support partial and multiple issues against a source order/line.

### 30.5 Transfers
A transfer is an independent operational document with source, destination, requested/approved/prepared/dispatched/received quantities, dispatch and receipt events, and discrepancy resolution. Approval or preparation does not automatically post physical issue. Dispatch moves quantity from source into an explicit in-transit position; destination receipt moves accepted quantity into destination stock. Partial receipt, shortage, damage, and unresolved remainder remain traceable until disposition. The exact in-transit representation and responsibility handoff remain open.

### 30.6 Returns
For customer returns, Sales/Returns owns commercial entitlement/refund context; Inventory owns physical receipt, inspection, status, and location. For supplier returns, Purchasing owns commercial return/credit context; Inventory owns physical issue. Return operations reference original sale/purchase/receipt and traceability data where available. Refund, credit note, and payable/receivable effects remain outside Inventory.

### 30.7 Adjustments and corrections
Adjustments require reason, actor, evidence/source, and policy-based approval. Distinguish quantity adjustment from location/status reclassification. If a posted document is known to be erroneous, correct it through linked reversal/replacement rather than silently overwriting it. Adjustment is not a substitute for correcting an identifiable source-document error.

### 30.8 Opening stock
Opening stock is a dedicated onboarding/balance-import operation, not fabricated purchase receipts. Inventory records operational quantities and traceability. Accounting Core independently determines opening financial valuation and journal entries.

### 30.9 Stock counts
Stock Count is a control workflow distinct from Adjustment. It records scope, count cut-off, counter, blind/non-blind mode, counted quantities, recounts, variance review, approval, and resulting adjustment posting. Concurrent movements must be handled through an explicit freeze/cut-off or movement-aware reconciliation method so variance is measured against the correct stock state.

### 30.10 Partial operations and source matching
Requested, approved, prepared, posted, and remaining quantities are distinct. Remaining quantity derives from valid posted operations, not manually editable counters. Multiple receipts/issues may reference a source line. Over-receipt/over-issue, duplicate source fulfillment, and unmatched operations require explicit policy and audit.

### 30.11 Numbering and offline identity
Use a stable immutable internal document ID independent of human-readable numbering. Display numbering may be configured by organization, document type, branch/warehouse, and period, with no reuse of finalized numbers. Offline drafts need stable client operation IDs; display numbers are not idempotency keys.

### 30.12 Organization policy
Approval depth, direct posting, segregation of duties, count controls, negative-stock exceptions, required tracking, and numbering may vary by organization policy. A small-business workflow should avoid unnecessary approvals while preserving the same underlying domain model.

### 30.13 Proposed invariants
- Approval alone does not change stock; posting creates ledger effects.
- Posted documents and ledger effects are not silently edited or deleted.
- Receipts distinguish delivered, accepted, quarantined, rejected, and pending-inspection quantities.
- Issues represent actual physical departure, not merely commercial demand.
- Transfers preserve traceability of dispatch, in-transit quantity, receipt, and discrepancies.
- Returns separate commercial rights/refunds from physical inventory operations.
- Stock Count observes and explains variance; Adjustment posts the approved correction.
- Opening stock is not misrepresented as supplier purchasing.
- Partial fulfillment and remaining quantities are derived from posted facts.
- Offline document identity is independent of display numbering.
- Accounting Core, not Inventory, owns financial journal posting.

### 30.14 Unresolved topics
Document taxonomy and persistence; partial-posting rules; rejected-goods custody; transfer handoff/in-transit representation; source matching and tolerance; count cut-off/freeze strategy; opening valuation handoff; offline numbering; cancellation/reversal workflow; and organization policy inheritance remain open.

## 31. Inventory Quality, Traceability, Expiry, and Custody Architecture (Proposal; 2026-11-25)

This section defines proposed operational and traceability concepts. It is not an approved product decision or final schema.

### 31.1 Independent dimensions
Keep physical quantity, storage location, operational inventory status, legal/economic ownership, and physical custody as distinct dimensions. A status or location change does not by itself change total physical quantity or ownership. A quantity movement, status reclassification, location transfer, and ownership/custody change are different operations and must be distinguishable in history.

### 31.2 Status and eligibility
Candidate statuses include Available, Inspection Pending, Quarantined, Damaged, Expired, Recalled, Restricted, Scrap Pending, and Scrapped. Final taxonomy and transitions remain open. Blocked statuses are excluded from ordinary allocation by default. A quarantine area may be represented as a physical StorageLocation, a status, or both; the location answers where stock is, while status answers whether it is eligible. Avoid making one dimension stand in for the other.

### 31.3 Quarantine and inspection
Quarantine holds physically controlled stock from ordinary allocation pending investigation or disposition. Record reason, source reference, affected quantities and traceability dimensions, evidence, actor, timestamps, inspection results, decision, and release/disposition authorization. Candidate outcomes include release, continued quarantine, repair/rework, supplier return, restricted disposition, or scrap. Organization policy determines required approval and role separation.

### 31.4 Damage, repair, and scrap
Damage does not automatically mean scrap or physical removal. Damaged stock may be repaired, reworked, returned, held, or scrapped. Scrap requires an authorized operational issue/disposition with reason, quantity, stock dimensions, evidence, and audit trail. Inventory owns physical/operational disposition; Accounting Core owns valuation adjustment and financial journal posting.

### 31.5 Lot/batch identity
Lot identifies a group of units sharing production/supply traceability. Candidate attributes include product, internal lot ID, external lot number, manufacturer, manufacture date, expiry/best-before date, supplier/source reference, receipt references, and quality attributes. External lot number alone is not a globally safe identifier; internal identity and a defined uniqueness scope are required. Lot balances and movements remain traceable across receipt, transfer, issue, return, location, and status changes.

### 31.6 Serial identity
Serial identifies an individual physical unit. Candidate product tracking modes are none, lot, serial, or lot-plus-serial. Serial identity must survive receipt, transfer, issue, return, inspection, and recall. Uniqueness scope, reuse, assignment timing, and links to warranty/service history require further design.

### 31.7 Expiry dates and rotation
Expiry/manufacture data belongs to the relevant traceability unit (normally Lot, or Serial when applicable), not solely to Product master. Distinguish Expiry Date, Best Before, Sell By, Manufacture Date, and Received Date. Requiredness and interpretation depend on product, jurisdiction, and organization policy. Changes to recorded dates require authorization, reason, evidence, and immutable history.

FIFO and FEFO are allocation strategies applied only after eligibility filtering. FEFO is suitable for date-sensitive goods; FIFO may suit goods without expiry; serialized goods require explicit unit selection. Expired, recalled, quarantined, damaged, or otherwise blocked stock cannot be selected merely because its date/order makes it first. Warning horizons and hard allocation blocks are separate configurable policies.

### 31.8 Recall
A Recall Case identifies affected product/lot/serial scope, blocks or quarantines remaining stock, finds locations and reservations, and traces prior issues/dispatches. Inventory supplies operational stock and movement references. Sales owns customer/order identities and customer-facing outreach. Recall decisions, notifications handed off, dispositions, and closure evidence must be auditable.

### 31.9 Ownership and custody
Physical location, custody/possession, and ownership are independent. The model should support organization-owned stock, supplier consignment, customer-owned goods held for service, and third-party custody. Consigned or customer-owned goods are not organization-owned sellable stock by default. Sale authority, risk transfer, and valuation treatment depend on explicit commercial and accounting policy.

### 31.10 Proposed invariants
- Status changes do not silently change physical quantity.
- Location, status, ownership, and custody are distinct dimensions.
- Blocked stock is excluded from ordinary allocation by default.
- Damage does not automatically imply scrap.
- Scrap is an auditable operational disposition; financial effects belong to Accounting Core.
- Lot and serial identities remain traceable through all relevant movements.
- Expiry/date semantics are not collapsed into one generic date.
- FIFO/FEFO operate only on eligible stock.
- Recall can identify remaining stock, reservations, and historical dispatch references.
- Supplier-consigned and customer-owned goods are not organization-owned sellable stock by default.

### 31.11 Unresolved topics
Status taxonomy/state machine; quarantine and scrap location semantics; inspection ownership; lot uniqueness; serial uniqueness/reuse; tracking-mode changes; expiry semantics and jurisdiction rules; FIFO/FEFO overrides; recall case ownership and notification contract; ownership/custody modeling; consignment sale authority; and accounting treatment of damage/scrap remain open.


## 32. Treasury Domain and Money-Movement Architecture (Proposal; 2026-11-25)

This is a proposed detailed architecture, not an approved final schema. Treasury is a domain within the independent accounting product. It does not absorb Sales, Purchasing, Party/AR/AP, Inventory, or Accounting Core. Inventory remains a separate system and is not a Treasury subdomain.

### 32.1 Bounded context and ownership
Treasury owns operational money accounts and money-movement facts: cashboxes, petty cash, bank accounts, receipts, payments, payment instruments, internal transfers, bank reconciliation, POS/payment transactions, and provider/marketplace settlements. Sales owns sales documents; Purchasing owns purchase documents; the receivables/payables context owns party open items and settlement allocation pending a final boundary decision; Accounting Core owns accounting periods, posting policies, journal entries, and general ledger. Treasury publishes confirmed movement facts and consumes authorized commands through explicit contracts; it does not write other contexts' tables.

### 32.2 Money-account model
Candidate account kinds are physical cashbox, petty-cash fund, bank account, PSP/provider clearing account, and funds-in-transit account. A common account identity may expose organization, currency, lifecycle state, effective dates, permissions, and account kind, while specialized records retain cashbox custody/count details, bank/provider identifiers, and external configuration. Physical cash, bank balances, provider receivables, and in-transit funds must remain semantically distinguishable. A balance is a projection of valid Treasury movements, not an independently editable source of truth. Cached projections require deterministic rebuild and reconciliation.

### 32.3 Treasury movement ledger and lifecycle separation
Treasury should maintain an auditable movement history for operational money movements. The exact persistence relationship between this movement ledger and Accounting Core journal entries remains open: they are related records with different purposes, not one shared mutable ledger. Distinguish draft, submitted, authorized, initiated/executing, confirmed, failed, unknown, allocated, and accounting-posted states/events as appropriate. Not every movement passes every state. A confirmed money movement, an allocation to an AR/AP open item, and a GL journal posting are separate facts linked by stable references.

Unknown external outcomes are first-class. A timeout after a bank/PSP request must not be interpreted as failure or success. Resolve it through provider inquiry, statement reconciliation, or an explicitly controlled manual process before retrying. Idempotency keys, provider references, and request fingerprints prevent duplicate execution and duplicate ingestion.

### 32.4 Receipts and payments
Receipts and payments are separate business documents with partial amounts, multiple methods, source references, counterparties, and unallocated residuals. A receipt may originate from cash, bank transfer, cheque collection, card/online payment, or a provider settlement context; a payment may be cash, bank transfer, cheque, or supported electronic instrument. The method does not determine whether the amount is allocated to an invoice. Allocation belongs to the AR/AP settlement contract and can be many-to-many; Treasury supplies confirmed movement amounts and identities. A payment request or approval alone does not prove execution.

### 32.5 Cashbox, petty cash, and custody
Cashbox operations should support one or more boxes per organization/branch, named custodians, opening/closing counts, shifts where useful, cash receipts/issues, transfers, and count variance. Physical count is evidence to reconcile against the derived book balance; shortages/overages require reason, actor, approval policy, and explicit financial treatment through Accounting Core. Petty cash should be a controlled fund with custodian, authorized ceiling, disbursement evidence, replenishment, and settlement/expense substantiation; it should not become an untracked generic expense bucket. Small organizations may use a simplified workflow without changing the underlying audit model.

### 32.6 Bank accounts and statement reconciliation
Bank-account configuration should separate internal identity from sensitive external identifiers and credentials. Statement ingestion preserves original source file/response, import metadata, line identity, value/booking dates, amount, currency, description, bank reference, and provenance. Duplicate detection must work across repeated imports. Reconciliation supports exact and assisted matching, one-to-many/many-to-one groups, bank fees, unmatched bank-side and book-side entries, reversals, and controlled unmatching. A match is its own auditable record; it does not rewrite source lines or movements. Imported statement data is evidence, not an instruction to execute payments.

### 32.7 Internal transfers
Represent a transfer as one business identity with linked source and destination legs. Transfer is not revenue or expense. Support immediate local cash transfers and asynchronous bank transfers with an in-transit state. Destination availability begins only after evidence/confirmation. Failed or returned transfers require reversal/return movements. Fees are separate charges and accounting effects. Offline clients may prepare/queue transfer instructions but cannot claim external completion without authoritative confirmation.

### 32.8 POS and payment-provider lifecycle
Separate at least: (a) customer payment transaction, (b) provider settlement batch and its fee/deduction details, and (c) actual bank deposit/statement line. One settlement may aggregate many payment transactions; one deposit may aggregate or split settlement batches. Keep gross transaction amount, refunds/reversals, provider fees, deductions, net settlement, settlement date, bank value date, and provider/bank references separately traceable. A POS success response confirms the customer transaction according to the provider protocol, not necessarily receipt in the organization's bank account. Direct terminal/provider adapters are optional capabilities; manual capture and bank-statement reconciliation remain supported.

A PaymentTerminal candidate record may link internal ID, provider/PSP, terminal ID, merchant identity, branch, cashbox/bank destination, status, and configuration version. Store only identifiers and sensitive data that provider documentation and security review justify. Verify callbacks/signatures, enforce replay protection, deduplicate callbacks, handle timeouts/unknown outcomes, and retain reversal/refund relationships. Provider integration must be adapter-based so the accounting domain is not coupled to one PSP.

### 32.9 Cheques and instruments
Received and issued cheques have separate state machines and custody histories. Candidate events include receipt/issuance, custody handoff, endorsement, deposit/presentation, collection/payment, return, cancellation, and dispute. A cheque is an instrument/claim, not cash merely because it was entered into the system. Collection or payment confirmation creates the corresponding money movement. Preserve source document, parties, amount/currency, issue and due dates, bank details where lawful, custodian, endorsements, evidence, and all state transitions. Iranian cheque-network rules and integration requirements require current authoritative legal/technical research before finalization.

### 32.10 Accounting integration and posting
Treasury emits stable events for confirmed receipts, confirmed payments, transfer legs, fees, bank charges, cash-count variances, cheque collection/return, provider settlement, and bank reconciliation adjustments as applicable. Accounting Core validates accounting period, mapping, dimensions, currency, and posting policy, then creates balanced journal entries atomically with its own posting/outbox guarantees. Treasury must not create GL journal lines directly. Reversal of a posted movement triggers a linked accounting reversal/adjustment through the same contract; it does not delete the original journal.

### 32.11 Offline, concurrency, permissions, and audit
Offline mode may capture drafts and policy-authorized physical-cash events with stable client-generated operation IDs. It must not invent bank/PSP confirmation or allow a queued payment to appear completed. On synchronization, server-side idempotency and conflict policy decide acceptance; financial execution requiring online authorization remains pending. Payment execution, high-value approvals, cheque endorsement, write-off, reconciliation override, and reversal may require role separation and limits. Record actor, device, timestamps, authorization evidence, source references, before/after state, and reason. Finalized financial history is append-only and corrected by linked compensating operations.

### 32.12 Proposed invariants
- Invoice issuance, receivable/payable creation, money movement, allocation, provider settlement, bank deposit, and GL posting are distinct facts.
- A payment initiation or approval is not proof of execution.
- Unknown external outcomes are not blindly retried.
- Internal transfers are not income or expense; their source/destination legs remain linked.
- POS success is not equivalent to provider settlement or bank deposit.
- Provider settlement and bank deposit remain independently reconcilable.
- Treasury balances derive from authoritative movements; caches are rebuildable.
- Bank statement evidence and finalized Treasury movements are not silently overwritten.
- AR/AP allocation and GL posting occur through explicit contracts, not direct table writes.
- Offline capture never fabricates external execution confirmation.
- Corrections preserve original history through reversal/adjustment.

### 32.13 Unresolved design and research
Unified versus specialized money-account persistence; Treasury movement ledger and GL projection/reconciliation contract; exact receipt/payment states; ownership of AR/AP allocation; cash counts, shifts, petty-cash controls; statement formats and bank APIs; matching tolerances and group matching; POS/PSP availability, certification, and adapter contracts; external unknown-result recovery; cheque state machines and Iranian legal integrations; marketplace settlement and fee attribution; multi-currency and FX; approval thresholds and offline limits; and current accounting/legal requirements remain open.


### 32.14 Cashbox, petty cash, and bank-account model

This is a proposed logical model, not a final database schema. It elaborates the account types already identified in Treasury and preserves the distinction between operational money custody and accounting classification.

**Common Money Account identity.** Consider a common account contract carrying immutable internal ID, organization ownership, account code/name, currency, type, lifecycle status, effective dates, permitted operations, and references to movements. Type-specific details remain separate. This can be implemented through a base record plus typed extensions or through specialized records implementing a shared interface; the persistence choice remains open. Do not collapse all account-specific behavior into a generic bag of nullable fields.

**Cashbox.** A Cashbox represents a physical location/control point for organization-owned cash. It may be associated with a branch but is owned by the organization. Candidate fields include code/name, currency, active/closed/blocked state, effective dates, optional holding limit, and custodian assignments. Custodians have responsibility for possession and accountability, not ownership. Support multiple cashboxes and auditable handover. A cashbox's balance is derived from confirmed cash movements, not manually editable.

**Cash count and shift close.** A CashCount session captures the expected book balance at a defined cut-off and the physically counted amount. It may include denomination breakdown, counted by, witnessed/approved by, time, cashbox, shift, evidence, variance, reason, and resolution status. A shift close should define the cut-off and prevent ambiguous overlap between outgoing and incoming custodians. A variance creates a controlled exception; it does not mutate prior movements or overwrite the derived balance. Any approved financial adjustment is sent to Accounting Core through its posting contract. Ad hoc counts should also be supported for small organizations.

**Petty cash.** PettyCash is a controlled fund with custodian, target/ceiling, allowed purposes/categories, disbursement limits, required evidence, replenishment and settlement rules. Support at least two policies: (1) fixed/imprest, where approved substantiated expenditure is replenished toward a configured target; and (2) variable, where replenishment amount follows approved need and policy limits. An advance or transfer into petty cash is not itself an expense. Each disbursement retains payee/purpose/date/amount/evidence and awaits classification/approval as required. Unused funds, unsupported expenditure, and custodian handover require explicit settlement. Whether PettyCash is a specialized Cashbox or a distinct fund aggregate remains unresolved.

**Bank account.** A BankAccount represents an organization's account at a financial institution. Separate internal identity from external identifiers and access secrets. Candidate metadata includes bank/provider, account title, account number/IBAN where applicable, currency, account type, status, opening/closing effective dates, authorized operators, and statement connection/import configuration. Do not store internet-banking passwords or reusable authentication secrets as ordinary account attributes. External credentials, if integration requires them, belong in a dedicated secret-management boundary with least privilege, encryption, rotation, and audit. Bank account identifiers are not GL account codes; Accounting Core owns the mapping from operational account to effective-dated ledger account/dimensions.

**Account lifecycle and closure.** Account activation, blocking, suspension, and closure are explicit audited transitions. Closure must not erase history and should validate or explicitly disposition residual balances, pending transfers, uncleared cheques, unsettled provider amounts, and unreconciled statement lines. Currency should be fixed after first posted movement; a currency change should require a new account or a controlled migration rather than reinterpret historical amounts. Exact reopening and closure policies remain open.

**Branch, custody, and authorization.** Branch association is an operational dimension, not a transfer of ownership. Custodian/operator assignments are effective-dated and auditable. Organization policy may require exclusive custody during a shift, dual control for handover, count witnesses, approval thresholds, and segregation between custodian and approver. Small organizations may simplify role separation without losing event history.

**Accounting relationship.** Treasury records money custody and movements. Accounting Core owns chart-of-account mappings and journal posting. Each operational account may map to one or more ledger accounts/dimensions according to effective-dated policy, but this mapping must not be confused with the bank account/cashbox identity. Cash-count differences, petty-cash expenses, replenishments, and bank charges are posted through explicit Accounting Core contracts; Treasury does not create journal lines itself.

**Proposed invariants.** (1) Organization owns the funds; custodian is accountable but not owner. (2) Cashbox book balance is movement-derived; physical count is independent evidence. (3) Count variance never silently rewrites balance/history. (4) Petty-cash funding/advance is not automatically an expense. (5) Fixed/imprest and variable replenishment are policy choices. (6) Bank identifiers and credentials are separate; secrets are not ordinary account data. (7) Operational account identity and GL mapping are separate. (8) Currency and finalized history cannot be silently reinterpreted. (9) Closure preserves history and explicitly handles outstanding items.

**Unresolved decisions.** Common account persistence; PettyCash versus Cashbox specialization; multiple/exclusive custodians and shift handover; denomination-level count; holding limits and approval thresholds; imprest target/replenishment mechanics; expense evidence and settlement; bank account types/identifier validation; secret-management and provider integration; GL mapping cardinality/effective dating; currency/FX policy; closure/reopening with residual or pending items; and small-organization policy defaults.


### 32.15 Receipt and payment lifecycle architecture

This section defines a proposed logical architecture; it does not finalize the AR/AP ownership decision or prescribe physical database tables.

**32.15.1 Distinct aggregates and facts.** Model at least four distinct facts: (a) Receipt or Payment business document, (b) method-specific execution component/attempt, (c) allocation to an AR/AP open item, and (d) Accounting Core journal posting. They reference each other through stable IDs and versioned contracts. Treasury owns receipt/payment records and money-movement confirmation. The commercial source document remains owned by Sales or Purchasing. The open-item domain owns balances and allocation pending final boundary resolution. Accounting Core owns journal entries and posting policy.

**32.15.2 Receipt aggregate.** A Receipt records the organization's claim that funds were tendered/received from a payer for a stated purpose/source. It should preserve payer identity separately from the debtor or party whose open balance may be credited. It may originate from customer settlement, third-party payment, owner/employee funding, other income, advance/on-account funding, or another authorized source. A receipt can be unallocated, partially allocated, or allocated across several eligible open items. It may contain one or more tender components. The receipt header must not imply that every component has completed successfully; completion is derived from component outcomes under policy.

**32.15.3 Payment aggregate.** A Payment records an authorized disbursement instruction and its resulting money movement(s). Preserve payee separately from the creditor/open item or business purpose being settled. It may pay a supplier balance, customer refund, employee reimbursement, owner withdrawal, authority, or other permitted recipient. Support partial payment, advance, on-account payment, and payment without an invoice where policy allows. Approval or initiation does not prove that funds left the organization's control. A refund after a successful receipt is a new outbound Payment linked to the original receipt/transaction and refund reason; do not delete the original receipt.

**32.15.4 Header and execution-component lifecycle.** Do not use one status field to represent document approval, external execution, allocation, and GL posting. Candidate document-level states are Draft, Submitted, Rejected, Authorized, CancelledBeforeExecution, PartiallyCompleted, Completed, and Closed. Candidate component-level states are Pending, Initiated, Confirmed, Failed, Unknown, Returned/Reversed, and CancelledBeforeExecution. These are candidate vocabularies only; exact transitions depend on method and policy. Allocation and accounting-posting status are separate linked workflow dimensions or derived projections. A mixed tender document is complete only according to explicit completion rules; one successful component cannot hide another failed or pending component.

**32.15.5 Tender components and execution attempts.** A Receipt/Payment may contain multiple components (cash, bank transfer, cheque, POS/card, PSP, or other supported methods). Each component has amount, currency, source/destination Money Account, method, external/internal reference, execution state, confirmation evidence, and stable idempotency identity. If an external provider allows multiple attempts, preserve each attempt and provider reference. Never create a fresh execution attempt merely because a response timed out. Unknown must be resolved through provider inquiry, statement evidence, or controlled manual resolution before retry. Provider callbacks require signature verification, replay protection, and deduplication where applicable.

**32.15.6 Partial completion and multi-currency.** Support partial receipts/payments and partial completion of a multi-component document. Uncompleted amount remains explicit; it must not be silently treated as confirmed. Components in different currencies remain separate amounts. Any FX conversion requires rate, rate source, effective timestamp, base/quote currency, conversion direction, rounding, and realized/unrealized difference policy. No implicit addition of different currencies is permitted.

**32.15.7 Allocation boundary and contract.** Allocation is a many-to-many relationship between confirmed Treasury movement amounts and eligible receivable/payable open items: one receipt/payment may settle several open items, and one open item may be settled by multiple movements. Allocation records include amount/currency, source movement/component reference, target open-item reference, effective date, actor, status, and immutable audit trail. Unallocated residuals remain first-class and reportable. The AR/AP owner validates eligibility, remaining amount, party identity, currency, and period rules; Treasury does not update balances directly. The final choice between dedicated Subledger/Party ownership and Accounting Core ownership remains unresolved. Allocation correction uses explicit unallocation/reallocation commands with history and required accounting consequences.

**32.15.8 Accounting posting contract.** Treasury emits events only for confirmed movements and relevant fees/returns. Accounting Core resolves account mapping, dimensions, tax/period rules, and creates balanced journal entries. A receipt or payment draft, authorization, or pending component must not produce a final cash/bank journal entry. Prepayment/advance and unallocated receipt treatment require explicit accounting policy; do not assume all receipts are revenue or all payments are expense. Posting idempotency and outbox/inbox guarantees prevent duplicate journals. Reversals generate linked compensating journal entries.

**32.15.9 Offline and concurrency.** Offline clients may create drafts and, where policy permits, capture locally witnessed physical cash events. They cannot assert external bank/card/PSP/cheque collection confirmation without authoritative evidence. Each document, component, attempt, and allocation command needs a stable operation ID. On sync, server-side idempotency and open-item locking validate duplicate and over-allocation risks. Conflicts return explicit accepted/rejected/requires-review outcomes; clients must not resolve financial conflicts by last-write-wins.

**32.15.10 Audit and security.** Preserve actor, role, device, source document, payer/payee, counterparty, authorization, timestamps, method, account, external references, evidence, state transitions, reasons, and reversal links. Separate creator, approver, executor, and allocator where risk/policy requires. Sensitive bank/payment credentials are never copied into receipt/payment records. Cancellation is allowed only before execution; after execution, correction requires refund, return, reversal, or compensating movement as applicable.

**32.15.11 Proposed invariants.** Receipt/payment document, tender component, execution attempt, allocation, and GL posting are separate. Payer/payee identity is distinct from debtor/creditor identity. No unconfirmed external execution is treated as completed. Partial/unallocated amounts remain visible. Unknown outcomes are not blindly retried. Mixed tender components retain independent outcomes. Refunds and returns are linked new movements. Allocations cannot exceed eligible open balances except via explicit authorized policy (e.g. on-account credit). Cross-currency amounts require explicit FX evidence. Offline sync is idempotent and conflict-safe. Finalized history is never destructively edited.

**32.15.12 Open decisions.** Common versus separate Receipt/Payment aggregate; whether documents may mix movement directions; detailed state machines per payment method; approval and segregation-of-duty policy; source references and standalone transactions; third-party payer/payee handling; advances/on-account treatment; multi-currency tender and FX; allocation ownership and correction policy; numbering; offline physical cash confirmation; and Iranian legal/electronic receipt requirements require further design and authoritative research.


### 32.16 Cheque and payment-instrument lifecycle architecture

This is a proposed logical architecture, not a finalized schema or legal interpretation. Cheques are payment instruments and claims/obligations; they are not equivalent to cash. Receiving or issuing a cheque does not by itself prove bank collection or debit.

**32.16.1 Separate received and issued lifecycles.** A received cheque places the organization in the holder/beneficiary or collecting-party role; an issued cheque places it in the drawer/issuer or payment-obligor role. Their responsibilities, custody, state transitions, and accounting treatment differ. They may share an instrument identity/value object where appropriate, but must not be forced into one ambiguous lifecycle. Preserve drawer, payee/beneficiary, holder, delivery party, amount, currency, issue date, due date, bank/branch identifiers where lawful, serial/reference, applicable national cheque identifier (e.g. Sayad where relevant), source document, and evidence with restricted access.

**32.16.2 Candidate logical records.** Consider a ChequeInstrument identity; append-only ChequeEvent history; custody/handover records; presentation/deposit records; endorsement/transfer records; return/dishonour records; and evidence attachments. These are conceptual responsibilities, not a commitment to one table per record. Preserve immutable external identifiers and avoid treating an uploaded image as authoritative proof of status.

**32.16.3 Received-cheque lifecycle.** Candidate events include received/accepted, verified (where a permitted authoritative process exists), held in custody, handed over, endorsed/transferred, deposited/presented for collection, collected/paid, returned/dishonoured, cancelled/voided where legally valid, lost, disputed, and closed. The exact transition graph depends on cheque type and current law. A received cheque may be linked to a customer/debtor open item, but allocation and collection are distinct: any provisional allocation/credit policy must be explicit, reversible, and consistent with accounting rules. The cheque must not increase bank-account balance until actual collection is evidenced.

**32.16.4 Issued-cheque lifecycle.** Candidate events include requested, approved, cheque leaf reserved, issued/signed, delivered to payee, presented, paid/cleared, returned/unpaid, stopped/cancelled where legally permitted, replaced, and disputed. Preserve cheque-book/leaf sequence and authorized signatory history where relevant. Issuance/delivery is not equivalent to confirmed bank debit. Whether and when an issued cheque reduces an AP open item or creates a cheque-payable/clearing balance must be governed by explicit accounting policy and instrument status.

**32.16.5 Custody and endorsement.** Each physical or legal custody change records from/to custodian, timestamp, actor, location, reason, evidence, and acknowledgement as policy requires. Endorsement/transfer records the transferor, transferee/beneficiary, date, authority, legal mode, and resulting custody. A cheque cannot be simultaneously available in two custody locations or transferred twice from the same valid state. Lost, stolen, disputed, and stopped instruments require restricted workflows and escalation.

**32.16.6 Presentation, collection, and return.** A presentation record identifies the receiving bank/channel, date, amount, external reference, and evidence. Collection confirmation is a distinct event and may create a confirmed Treasury money movement into the actual destination account. Return/dishonour records reason/code, date, source evidence, bank reference, and any legal follow-up. A return after prior provisional allocation requires a controlled allocation reversal/reinstatement and Accounting Core adjustment; it must not erase the original receipt, allocation, or posting. A returned issued cheque may reinstate or leave an obligation outstanding and may create fees/penalties, subject to verified rules.

**32.16.7 Accounting boundary.** Treasury owns instrument lifecycle, custody, presentation evidence, and confirmed cash/bank movements. The open-item domain owns allocation/reinstatement of receivables/payables through a contract. Accounting Core owns account mapping, recognition timing, journal entries, and compensating entries. Candidate clearing/control accounts (cheques receivable, cheques payable, instruments in collection, returned instruments) require policy and local accounting validation; do not hardcode a universal posting rule. A cheque record is not a journal entry, and no direct GL writes are permitted from Treasury.

**32.16.8 Duplicate, fraud, and access controls.** Enforce uniqueness/idempotency for instrument identifiers in the appropriate issuer/bank/organization scope; detect repeated ingestion and suspicious reuse without assuming serial alone is globally unique. Record source, operator, timestamps, device, authorization, and evidence. Restrict full images, account details, and identity data. Require stronger authorization or dual control for issue, endorsement, custody override, stop/cancel, write-off, and return resolution according to risk. Never allow silent edits to finalized amount, drawer, payee, due date, or external identifier; use correction events and documented replacement/void flows.

**32.16.9 Offline and integration.** Offline mode may capture a draft receipt/issue and custody handover with local provenance, but cannot assert online verification, transfer registration, presentation, collection, or return without authoritative evidence. On sync, deduplicate by stable operation IDs and instrument identity. Bank/Sayad connectivity is an optional adapter behind a versioned provider contract; manual recording and evidence upload remain supported. External responses must be signature/authenticity checked where available, replay-protected, and traceable to provider references. No specific API capability is assumed until official provider documentation and access conditions are verified.

**32.16.10 Iran-specific compliance research.** Before implementation, verify current statutory and regulatory rules for cheque categories, Sayad registration/confirmation/transfer, beneficiary identity, presentation deadlines, returned-cheque status and consequences, stop-payment conditions, legacy/non-Sayad exceptions, data retention, and permitted integration channels against current authoritative Iranian legal and banking sources. This architecture section is not legal advice and does not freeze those rules.

**32.16.11 Proposed invariants.** (1) A cheque is not cash and does not increase bank balance merely on receipt. (2) Received and issued cheques have distinct lifecycles. (3) Issuance/delivery is not confirmed debit. (4) Custody and endorsement history is auditable. (5) Presentation, collection, and return are distinct events. (6) Returned instruments do not erase prior history; related allocations/postings are corrected through linked operations. (7) Treasury owns instrument operations, AR/AP owns open-item allocation, Accounting Core owns GL. (8) Offline mode does not fabricate bank/Sayad confirmation. (9) External identifiers and evidence are protected and deduplicated. (10) Legal rules and integrations are verified before being encoded.

**32.16.12 Open decisions.** Shared versus separate aggregates for received/issued cheques; provisional versus collection-only allocation; handling of guarantee/security/escrow cheques and advances; exact return/reinstatement workflow; custody and dual-control thresholds; cheque-book management; identifier uniqueness scope; support for legacy instruments; minimum viable manual workflow; and current Iranian legal, banking, and API requirements remain open.


### 32.17 POS, payment gateway, PSP transaction, settlement, and refund architecture

This is a proposed logical architecture, not a commitment to a specific PSP, acquiring bank, API, or physical schema. It must support standalone accounting operation without PinMarket and without mandatory live PSP connectivity.

**32.17.1 Separate payment facts.** Keep at least these facts distinct: (a) customer PaymentTransaction, (b) provider-side authorization/confirmation and execution attempts, (c) ProviderSettlement batch and its lines/fees/deductions, and (d) actual BankDeposit/statement evidence. A successful customer transaction is not proof of provider settlement; provider settlement is not proof of bank credit. Each layer has independent identifiers, timestamps, amounts, status, source evidence, and reconciliation state.

**32.17.2 Payment transaction and attempts.** PaymentTransaction records the commercial/payment intent reference, amount/currency, merchant/acquirer/terminal or gateway identity, channel, payer reference where lawful, source document/order reference, and current derived outcome. PaymentAttempt records each request/communication attempt, request fingerprint, stable idempotency key, provider reference, response/callback evidence, and timestamps. A timeout after dispatch is Unknown, not Failed. Never blindly submit a new attempt while the earlier attempt may have succeeded; resolve via provider inquiry, callback, or authoritative reconciliation. Duplicate callbacks and repeated imports must be idempotently ignored while preserving evidence.

**32.17.3 Terminal and gateway configuration.** PaymentTerminal/ProviderEndpoint configuration is organization-owned and may be associated with branch, merchant identity, provider, terminal ID, settlement destination, currency, channel, and effective configuration version. Do not store PAN, CVV2, PIN, or other prohibited sensitive card authentication data. Provider credentials and signing secrets belong in a dedicated secret-management facility with encryption, access minimization, rotation, and audit, not ordinary transaction tables. Configuration changes must be versioned so historic transactions retain the correct provider/merchant context.

**32.17.4 Provider adapters.** Treasury integrates through a versioned provider-adapter contract rather than provider-specific logic spread across the domain. Candidate capabilities include initiate payment, verify/query result, validate callback, request full/partial refund, import/query settlement batches, and normalize provider error/result codes. Capabilities must be declared per adapter; do not pretend a provider supports a feature it does not expose. Manual transaction entry, provider report import, and bank statement import remain first-class fallback paths. PinMarket integration is optional and uses a separate marketplace contract, not a hidden dependency in Treasury.

**32.17.5 Settlement batches and lines.** ProviderSettlement represents a provider-defined settlement group with provider batch/reference, merchant identity, settlement period/date, gross amount, net amount, currency, status, source report and provenance. SettlementLine links a batch to one or more source transactions, refunds, adjustments, or other provider line types. Preserve gross transaction amount, captured amount, refunded amount, fees, taxes/withholdings, chargebacks, other deductions, net payable, and each provider reference independently. One batch may aggregate many transactions; a transaction may have multiple related settlement/adjustment lines over time. Never overwrite source transaction amounts to force agreement with a settlement report.

**32.17.6 Fees and deductions.** Provider fees, taxes, withholding, chargebacks, penalties, and adjustments are separate line-level facts with amount, currency, basis/rate when supplied, effective date, provider evidence, and classification status. Do not infer a fee merely from a net/gross difference unless the source or a controlled investigation establishes it. Unexplained differences remain exceptions. Accounting Core determines GL mapping and tax treatment under current rules; Treasury supplies facts and references.

**32.17.7 Bank deposits and reconciliation.** BankDeposit represents a bank-side credit or statement evidence, with bank account, amount/currency, booking/value dates, bank reference, source statement line, and provenance. Settlement-to-deposit relationship must support one-to-many and many-to-one, partial deposits, delayed deposits, netted fees, reversals, and unmatched items. Reconciliation uses provider references and bank references first where available, then controlled multi-attribute matching (merchant, amount, currency, dates, batch, destination account). Amount/date similarity alone is insufficient for automatic final matching. Manual overrides require actor, reason, evidence, and immutable match history.

**32.17.8 Refunds, reversals, and chargebacks.** Refund is a new linked outbound payment operation referencing the original customer transaction; it may be full or partial and may be asynchronous. Keep refund request, provider acceptance, execution confirmation, settlement deduction, and customer bank/card credit evidence distinct. Enforce cumulative refundable amount not exceeding eligible captured amount, adjusted for prior refunds and provider rules. A reversal/void before capture is distinct from a refund after capture. Chargebacks/disputes are provider events with deadlines, evidence, status, and possible later debit/credit; do not model them as ordinary refunds. Preserve original transaction and all linked compensating events.

**32.17.9 Accounting integration.** Treasury owns transaction execution evidence, provider settlement facts, fees/deductions, and confirmed bank movements. Accounting Core owns journal mapping and posting. Candidate stages may use clearing/receivable accounts: customer payment captured/confirmed; provider settlement recognized; fees/withholdings recognized; bank deposit received; and settlement/clearing balance reconciled. Exact recognition timing and accounts depend on provider contracts and accounting/tax policy. Never post the same economic event twice merely because both a callback and a settlement report arrive. Each event has an idempotent posting key and traceable source references. Refunds, chargebacks, and fees generate linked accounting events through Accounting Core, not direct Treasury GL writes.

**32.17.10 Offline and resilience.** Offline clients may record a sales/payment intent or manual evidence as pending; they must not fabricate provider authorization/capture or bank settlement. On reconnect, query provider using stable references and idempotency identity. Keep provider outage, network timeout, unknown result, rejected transaction, and confirmed failure distinct. Retry policy is adapter-specific and must respect provider idempotency guarantees. Provider report and bank statement imports require duplicate-file/line detection, provenance, schema versioning, and replay-safe ingestion.

**32.17.11 Multi-merchant, channel, and marketplace separation.** Merchant identity, terminal, provider, branch, sales channel, and destination account must be independently identifiable. A single organization may operate multiple merchant contracts or terminals. Physical POS, independent e-commerce gateway, and marketplace-mediated payment are distinct channels. Marketplace settlement may include commissions, delivery charges, refunds, reserves, and other deductions; these must be itemized under a versioned marketplace settlement contract. PinMarket remains optional and does not own the accounting product's internal ledger.

**32.17.12 Proposed invariants.** (1) Customer transaction success, provider settlement, and bank deposit are distinct. (2) Provider settlement lines preserve gross, fees, deductions, refunds, and net separately. (3) One-to-many and many-to-one reconciliation are supported. (4) Unknown external outcomes are not blindly retried. (5) Callbacks and imports are authenticated where supported, deduplicated, and replay-safe. (6) Refunds/chargebacks are linked new events and do not erase originals. (7) Unexplained variances remain open exceptions. (8) Treasury never writes GL directly. (9) Offline mode does not fabricate external confirmation. (10) Provider adapters are optional, versioned, and replaceable; manual workflows remain viable. (11) Card authentication secrets are not stored in transaction records. (12) Marketplace integration is optional and contract-based.

**32.17.13 Open decisions and research.** Supported Iranian PSPs/acquirers and official API availability; terminal/gateway certification and callback security; settlement report formats and identifiers; fee/tax/withholding semantics; settlement calendars and cutoffs; partial/multiple deposits; chargeback/dispute processes; refund and reversal capabilities; multi-merchant structure; bank statement import formats; accounting recognition and tax treatment; secret-management infrastructure; offline limits; and marketplace settlement contract details require further validation. No specific provider capability or legal/tax rule is assumed until verified from authoritative provider and regulatory sources.


### 32.18 Internal transfers and funds-in-transit architecture

This is a proposed logical architecture, not a finalized schema or accounting policy. An internal transfer between accounts owned by the same legal organization is a movement of funds between locations/accounts, not revenue or expense by itself. Fees, FX differences, inter-entity transfers, and other separately evidenced events may have their own financial effects.

**32.18.1 Distinct transfer stages.** Separate transfer instruction/authorization, source debit, destination credit, and final reconciliation. Candidate document states include Draft, Submitted, Authorized, Initiated, PartiallyExecuted, InTransit, Completed, FailedBeforeExecution, Returned, CancelledBeforeExecution, and Exception/UnderInvestigation. These states must not collapse the source-side and destination-side outcomes into one ambiguous success flag. A transfer may complete in stages and may be partially executed or partially returned.

**32.18.2 Transfer aggregate and legs.** InternalTransfer is the business instruction linking source and destination Money Accounts, organization/legal-entity boundary, amount/currency, requested/effective dates, reason, source evidence, creator/approver, and policy. TransferLeg represents source outflow and destination inflow (and any additional legs for multi-stage routing). TransferExecution records provider/bank/cash-handling attempts, external references, and authoritative outcomes. TransferEvent preserves append-only state history. TransferFee and FX details remain separately identified. These are conceptual records, not a commitment to physical tables.

**32.18.3 Funds in transit.** When source debit is confirmed but destination credit is not yet confirmed, the unsettled amount is represented as a funds-in-transit position linked to the original transfer and source evidence. It is not available balance in the destination account and must not disappear from organizational cash visibility. Partial destination credits reduce the open in-transit position by the credited amount; the residual remains outstanding. A return/reversal creates linked compensating events and resolves or reopens the in-transit position as supported by evidence. Aging, expected settlement date, responsible owner, and escalation status should be reportable.

**32.18.4 Transfer types.** Support cashbox-to-bank deposit, bank-to-cash withdrawal, bank-to-bank, cashbox-to-cashbox with custody handover, petty-cash funding/return/settlement, and transfers routed through intermediate accounts/providers. Transfers between branches within the same legal organization remain internal movements, with branch/location attribution but no artificial intercompany income/expense. Transfers between distinct legal entities are not ordinary internal transfers; they require inter-entity receivable/payable/clearing treatment and explicit legal-entity accounting contracts. Whether cross-organization transfers are supported in the same workflow remains open.

**32.18.5 Execution and evidence.** Source debit and destination credit require independent evidence: bank statement/reference, provider confirmation, cash count/receipt, dual custody acknowledgement, or other authorized proof. A source-side successful response does not prove destination credit. A timeout after an external instruction creates Unknown; query/reconcile before retry, preserving idempotency keys and provider references. Offline mode may create a draft/instruction or locally witnessed cash handover under policy, but cannot fabricate bank debit/credit confirmation. Each leg and attempt is independently deduplicated.

**32.18.6 Partial execution and return.** A transfer instruction for 20 units may result in only 15 units leaving the source, or 20 leaving source while only 12 arrive at destination. Model executed, credited, returned, pending, and residual amounts explicitly by currency. Do not silently mark the entire transfer complete or failed. A return is a new linked movement with return date, amount, reason, originating reference, destination/source account, and evidence. Partial returns preserve the unresolved balance and original history.

**32.18.7 Fees and FX.** Bank/provider fees are separate expense/fee facts with currency, amount, source, tax treatment where relevant, and evidence. Distinguish amount debited at source, amount credited at destination, and fees/withholdings; do not hide the difference in a modified transfer amount. Cross-currency transfers preserve source amount/currency and destination amount/currency, FX rate, direction, rate source, effective timestamp, rounding, and realized FX difference. Different currencies are never added as if equivalent. Accounting Core owns journal mapping and FX/fee recognition policy.

**32.18.8 Accounting integration.** Treasury owns transfer instruction, execution evidence, confirmed movements, in-transit exposure, and fees as operational facts. Accounting Core owns posting. For a same-entity same-currency transfer, the economic effect is a reclassification between cash/bank accounts, not revenue/expense. If source debit is confirmed before destination credit, an in-transit/clearing account may be used under posting policy; destination confirmation clears it. Posting keys must be idempotent per confirmed leg/event. Cross-entity transfers require separate intercompany treatment. Treasury must not write GL tables directly.

**32.18.9 Balance and reconciliation invariants.** Money Account balances are derived from confirmed movements and valid postings/projections; no transfer may directly mutate a stored balance without an auditable movement. Projections must be rebuildable and reconcilable to the event/ledger source. Prevent source overdraw according to available-balance policy, including pending holds and concurrent transfers. A destination cannot be credited twice for the same transfer leg. Reconcile internal transfer legs to bank statements/cash handovers and surface aged in-transit items.

**32.18.10 Security and audit.** Preserve organization/legal entity, branch/location, source/destination account, actor, approver, executor, device, timestamps, amount/currency, reason, evidence, external references, fees, FX data, state transitions, and return/reversal links. Apply segregation of duties and thresholds by organization policy. Custody transfers require acknowledgement where policy demands it. Corrections are compensating movements, never destructive edits of confirmed legs.

**32.18.11 Proposed invariants.** (1) Same-entity internal transfer is not revenue/expense by itself. (2) Instruction, source debit, destination credit, and reconciliation are distinct. (3) Source debit without destination credit remains visible as funds in transit. (4) Partial execution/credit/return is represented explicitly. (5) Fees and FX differences are separate facts. (6) Cross-entity transfers use intercompany accounting, not the ordinary internal-transfer shortcut. (7) External unknown outcomes are not blindly retried. (8) Offline mode does not fabricate external confirmation. (9) Account balances derive from auditable movements and are rebuildable. (10) Accounting Core alone posts journals.

**32.18.12 Open decisions.** Whether transfer document and legs are separate aggregates; exact lifecycle per transfer method; in-transit aging and escalation; available-balance/overdraft rules; petty-cash replenishment relationship; cross-entity transfer scope; cash custody proof and dual-control thresholds; multi-currency rate source and accounting policy; fees/withholding classification; manual bank statement workflows; offline cash-handover rules; and projection/reconciliation ownership remain open.


### 32.19 Bank reconciliation architecture

This section describes a proposed architecture for reconciling bank-provided evidence with Treasury's independently recorded operational movements. Bank reconciliation is a control and evidence workflow; it is not itself a receipt, payment, transfer, or general-ledger posting. It must not mutate source commercial documents or directly write Accounting Core tables.

**32.19.1 Independent sources of truth.** The bank statement is external evidence supplied by a bank/provider; Treasury records organizational cash-management instructions and confirmed operational events. Preserve this distinction. A statement import must not silently create or alter a receipt, payment, cheque, transfer, PSP transaction, or journal entry. Reconciliation creates traceable relationships between evidence and internal events, and may raise a proposed new operational event when bank activity has no internal counterpart.

**32.19.2 Conceptual records.** BankStatement represents an imported statement for a Money Account and covered period; BankStatementLine represents each normalized bank movement; StatementImport records source file/API, format, importer, timestamp, parser version, validation result, and idempotency/fingerprint data; ReconciliationSession represents a controlled account/period reconciliation; ReconciliationMatch links statement lines to Treasury events/legs with allocated amounts and evidence; ReconciliationRule represents versioned matching logic; ReconciliationException represents unmatched, ambiguous, partial, inconsistent, or suspicious cases; ReconciliationAdjustment is a proposal/workflow for a separately authorized operational correction. These are logical concepts, not a finalized ORM/schema decision.

**32.19.3 Import and normalization.** Support manual entry and file import (such as CSV/XLSX or bank-specific formats), provider/API imports where legitimately available, and relevant PSP settlement evidence where appropriate. Use versioned import adapters and preserve the original source artifact unchanged, subject to retention/privacy policy. Normalize into a canonical representation while retaining original values and source row identity: bank account identifier, statement period, transaction date, value date, debit/credit direction, amount/currency, running balance if supplied, bank reference/trace ID, counterparty data if supplied, description, source row number, and raw payload reference. Validate account ownership, currency, period, signs, required fields, encoding, totals, and opening/closing balances. Parser corrections create a new import/parser result; they do not overwrite the raw source.

**32.19.4 Duplicate and integrity controls.** Detect duplicate files and duplicate statement lines using bank-provided stable identifiers where available, supplemented by a carefully scoped fingerprint over account, source, dates, direction, amount, reference, and source-row context. A fingerprint is a duplicate-detection aid, not proof that two economically distinct same-amount movements are identical. Preserve import provenance and distinguish re-import, overlapping statement periods, corrected bank statements, and genuinely repeated transactions. Do not discard a row solely because its amount/date match another row.

**32.19.5 Matching engine.** Matching may consider bank reference/trace ID, internal event/provider reference, amount and direction, currency, account, transaction date/value date windows, counterparty identifiers, and known transfer/PSP/cheque relationships. Apply deterministic exact-reference rules first. Amount/date-only similarity is insufficient for an automatic definitive match when ambiguity exists. Matching outcomes should distinguish exact/automatic, suggested/high-confidence, manual, partial, ambiguous, and unmatched. Confidence scoring may prioritize review but must not bypass authorization policy. Rules are versioned, explainable, testable, and report which attributes caused a match.

**32.19.6 Match cardinality and allocation.** Support one-to-one, one-to-many, many-to-one, and controlled many-to-many matching. A single aggregated bank credit may represent multiple receipts or PSP transactions; a single internal event may be represented by split bank movements. ReconciliationMatch stores allocated amount and currency for each relationship. Enforce that cumulative allocations do not exceed the eligible statement-line amount or eligible internal-event amount, unless a separately modeled fee, FX, withholding, or adjustment explains the difference. Partial matches leave explicit residual amounts and do not mark the whole item reconciled.

**32.19.7 Exceptions and outstanding items.** Classify at least: bank line with no internal event; internal event with no bank line; amount/direction/currency mismatch; timing/value-date difference; unrecognized fee/withholding; transfer in transit; cheque not yet presented/cleared; duplicate or corrected statement line; returned/reversed movement; unknown/suspicious counterparty; opening/closing balance discrepancy; and partial/ambiguous match. An internal item not yet appearing on a statement may be a valid outstanding item, not an error. Exceptions require owner, status, reason, evidence, aging, resolution, and audit history. Do not force-match to clear a dashboard.

**32.19.8 Proposed operational adjustments.** For an unexplained bank fee, interest credit, direct debit, or other movement, the system may propose a new Treasury operational event. It must not silently create it or post a journal merely because a statement line exists. The authorized workflow creates a new source event with its own idempotency key and evidence; Accounting Core then applies the relevant posting rules. If the line is a correction/return to an existing movement, create a linked compensating event rather than editing the original confirmed event. Unmatched internal items remain outstanding or are investigated; they are not deleted to force agreement.

**32.19.9 Balance and period controls.** Validate statement opening balance, debit/credit totals, calculated closing balance, and bank-reported closing balance according to the account's statement convention. Reconciliation reports opening/closing balances, imported rows, matched/partially matched/unmatched rows, outstanding internal events, exceptions, and residual amounts. Reconcile bank statement evidence to Treasury account movements separately from reconciling Treasury/subledger balances to the General Ledger. Bank Reconciliation and GL Reconciliation are related but distinct control processes. A session cannot be reported fully reconciled while unexplained balance differences or mandatory exceptions remain; policy may permit controlled closure with documented outstanding items and approval.

**32.19.10 Session lifecycle and correction.** Candidate lifecycle: Draft, Importing, ReadyForMatching, Matching, InReview, ExceptionsOutstanding, PendingApproval, Closed, and Reopened/Correction. Exact states and whether closure with approved outstanding items is allowed remain policy decisions. Closed sessions are immutable for ordinary users. Reopening requires privileged reason and audit trail, or a new correction session linked to the closed session. Never erase prior matches or imported evidence; supersede/void a match through an auditable compensating action.

**32.19.11 Multi-currency, time, and ordering.** A statement line is denominated in the bank account currency unless the bank format explicitly supplies separate original/settlement currencies. Preserve transaction date and value date separately, bank timezone/statement period, and source ordering. Do not compare or aggregate amounts across currencies without an explicit FX relationship and rate evidence. Date-window tolerances are configurable by rule/account and must not mask materially late or suspicious activity.

**32.19.12 Security, concurrency, and offline behavior.** Enforce tenant/legal-entity and Money Account access boundaries. Separate import, view, match, approve, close, and reopen permissions. Record actors, timestamps, source artifacts, parser/rule versions, approvals, and changes. Lock or atomically reserve statement lines and internal-event residual amounts during concurrent matching; prevent double allocation and duplicate adjustment creation. Offline clients may inspect cached data and prepare proposed matches/exceptions, but final shared allocation/closure must be validated against current server state after synchronization. Bank confirmation cannot be fabricated offline.

**32.19.13 Ownership and integration.** Treasury owns statement imports, normalized bank evidence, reconciliation sessions, matches, exceptions, and operational adjustment workflows. Source domains continue to own their original events/documents. Accounting Core owns GL entries and bank-account ledger mapping. Reconciliation emits versioned domain events/commands or uses explicit application contracts; it never directly updates another domain's tables. A match itself normally creates no journal entry; a separately authorized operational event or accounting correction may do so through Accounting Core.

**32.19.14 Proposed invariants.** (1) Raw bank evidence is preserved and traceable. (2) Import is idempotent but does not mistake similar legitimate transactions for duplicates. (3) Matching does not mutate source events. (4) Ambiguous amount/date matches are not silently finalized. (5) Partial allocations and residuals remain explicit. (6) One line/event cannot be over-allocated or concurrently matched twice. (7) Unexplained bank movements require an authorized new event or documented exception. (8) Outstanding internal movements are not deleted to force reconciliation. (9) Bank-to-Treasury reconciliation is distinct from GL reconciliation. (10) Only Accounting Core posts journals. (11) Closed sessions retain immutable audit history. (12) Offline work cannot claim authoritative bank confirmation.

**32.19.15 Open decisions.** Aggregate boundaries; supported Iranian bank formats/providers and API access; duplicate fingerprint strategy; automatic-match confidence/approval policy; one-to-many and many-to-many allocation constraints; tolerances for dates/amounts; handling of corrected/overlapping statements; treatment of unrecognized fees, interest, tax/withholding and direct debits; closure with outstanding items; reopening authority; statement retention/security; bank-to-Treasury versus GL reconciliation ownership; offline scope; and initial release scope remain unresolved.


### 32.20 Treasury balance control and operational reconciliation

This section defines a cross-cutting Treasury control layer over cash and payment instruments. It complements, but does not duplicate, the detailed bank statement matching workflow in Section 32.19 or the operational lifecycles for transfers, cheques, and PSP settlement. The control layer presents reconciled status, outstanding exposure, and exceptions while preserving source-domain ownership. It is not a new ledger and does not directly alter account balances or source documents.

**32.20.1 Control scope.** Provide operational controls for (a) physical cashboxes and petty cash custody, (b) bank-account balance status and reconciliation freshness, (c) funds in transit, (d) received and issued cheque exposure, (e) PSP/gateway settlement exposure, and (f) cross-cutting Treasury exceptions and their resolution. These are control views over existing domain records, not six independent accounting books.

**32.20.2 Cashbox count control.** Distinguish Book Balance (balance derived from posted/confirmed Treasury movements and the relevant ledger projection), Expected Physical Balance (cash expected to be held by the custodian after recorded receipts, payments, transfers, and handovers), and Counted Balance (physical cash actually counted at a defined time). A CashCount session identifies cashbox, branch/location, currency/denomination breakdown where useful, custodian, counter(s), timestamp, count method, expected balance visibility policy, evidence, and approval. Blind count may hide the expected amount from the counter to reduce bias. Recounts and dual verification may be required by organization policy or variance threshold. The variance is an exception, not an automatic expense/income and not permission to overwrite a balance. A separately authorized cash adjustment event may be created after investigation; Accounting Core determines its journal treatment. Count sessions and prior results remain auditable and immutable after approval.

**32.20.3 Cash custody and petty cash.** Track responsibility for physical cash and custody handovers independently of accounting ownership. Expected physical cash must account for approved cashbox movements and acknowledged handovers. Petty-cash accountability should expose advances/floats, documented expenditure, unsubstantiated amounts, replenishments, and settlement due, without treating every transfer of float as an expense. The detailed Petty Cash aggregate/model remains open; control reports consume its authoritative events rather than recreating them.

**32.20.4 Bank-account control view.** Present at least three distinct figures/statuses: bank-reported statement balance and its as-of date; Treasury operational balance/projection from confirmed movements; and corresponding GL balance. Show last imported statement, last completed bank reconciliation, outstanding statement lines, outstanding internal movements, known timing differences, and unresolved exceptions. Do not recompute or duplicate statement-line matching from Section 32.19. A bank/Treasury difference may be explained by timing or unpresented items; a Treasury/GL difference may indicate posting delay, mapping, or accounting-control issues. The view must identify which comparison is failing rather than collapsing all differences into one number.

**32.20.5 Funds-in-transit control.** Consume transfer and settlement records from their owning workflows. Display source/destination accounts, amount/currency, source-debit confirmation, destination-credit evidence, amount credited/returned/residual, expected arrival, elapsed age, last status, owner, and evidence links. Ageing thresholds and escalation are configurable by transfer method, provider, and organization policy. An in-transit item is an outstanding exposure, not automatically an error; overdue, unsupported, partial, or unexplained items become control exceptions. Never mark a transfer complete or mutate its legs merely to clear a dashboard.

**32.20.6 Cheque exposure control.** Provide views over received cheques by custody/presentation/collection/return status and issued cheques by authorization/issue/delivery/presentation/clearance/return status. Report outstanding value, due/overdue items, custody location, responsible person, and linked receivable/payable/open item where available. A received but uncollected cheque is not available cash; an issued but uncleared cheque is not proof that the bank has debited the account. Treasury remains owner of instrument lifecycle; AR/AP or the agreed open-item owner remains responsible for allocation; Accounting Core owns GL recognition.

**32.20.7 PSP settlement exposure control.** Aggregate gross successful transactions, voids/refunds/chargebacks, fees/withholdings, net expected settlement, provider-confirmed settlement, bank deposits, and residual unsettled amount by provider, merchant/terminal, currency, and settlement batch/period as supported. Link each aggregate to the underlying transaction, settlement line, and bank evidence. This is a control/reporting layer over Section 32.17, not a replacement settlement engine. A successful customer payment is not by itself proof of PSP settlement or bank deposit.

**32.20.8 Treasury control case.** A cross-cutting TreasuryControlCase may serve as a unified work queue/reference for exceptions detected by cash counts, bank reconciliation, transfers, cheque operations, PSP settlement, or balance/ledger controls. Conceptual fields include case type/severity, owning domain and source reference, account/cashbox/provider, amount/currency, detected time, owner, status, reason/category, evidence, due date/age, approvals, resolution, and links to corrective events. This case must not take ownership of or duplicate the authoritative source event. Candidate states include Open, Investigating, PendingApproval, Escalated, Resolved, and Rejected/NotAnException; exact lifecycle and whether this is an aggregate or read model remain open. Resolved cases retain their history and evidence.

**32.20.9 Resolution and correction.** A variance is first investigated and classified (timing, missing evidence, bank fee, cash shortage/overage, duplicate, posting/mapping issue, provider delay, return, fraud concern, or other reason). Corrections are made in the owning domain through a new authorized event or compensating operation. If a GL correction is required, it is requested through the Accounting Core contract. Never adjust a displayed or stored balance directly, delete the original movement, or create a journal merely to make a control report equal zero. Preserve who investigated, who approved, the rationale, and the resulting event/posting references.

**32.20.10 Periodic controls and dashboard.** Provide configurable daily/weekly/monthly or event-driven controls, depending on organization policy and account risk. Management views should include cash expected versus counted, bank reconciliation status and freshness, in-transit ageing, outstanding/overdue cheques, PSP settlement ageing, open exception count/value/severity, cases beyond due date, pending approvals, and recurring variances by account/cashbox/provider/location/custodian. Every aggregate supports drill-down to the control case, authoritative source event, statement evidence, and relevant accounting posting. Reports must preserve currency dimensions and never sum unlike currencies without an explicit conversion basis.

**32.20.11 Access, segregation, and audit.** Separate count preparation, count execution, review, adjustment authorization, case ownership, and case closure where risk warrants. Apply configurable thresholds and maker-checker rules. Record actor, role, device/session where appropriate, timestamps, count/evidence provenance, source references, state changes, approvals, and correction links. Restrict cross-branch and cross-entity visibility by organization policy. Concurrent counts/adjustments and case resolution must not produce duplicate events or stale balance projections.

**32.20.12 Offline behavior.** Offline clients may record a locally witnessed cash count or custody handover with device/time/evidence metadata if policy permits. Such records remain provisional until synchronized and validated against current authoritative movements and permissions. Offline data cannot certify bank balances, provider settlement, cheque collection, or any external event without authoritative evidence. Conflicting concurrent counts or handovers become exceptions for resolution; they are not silently merged.

**32.20.13 Ownership and boundaries.** Treasury owns the control workflows and consolidated Treasury exception view. Bank Reconciliation owns statement-line matching/session history as specified in Section 32.19. Transfer, cheque, and PSP workflows retain their own authoritative lifecycles. Source business domains retain their documents. Accounting Core owns GL balances, journal entries, accounting periods, and GL reconciliation. The control layer consumes versioned events/contracts and must not directly update another domain's tables or post journals.

**32.20.14 Proposed invariants.** (1) Book, expected physical, counted, bank-reported, Treasury operational, and GL balances are distinct measures. (2) A count variance is not automatically an expense/income. (3) No control workflow repairs a balance by direct overwrite. (4) Funds in transit, uncleared cheques, and unsettled PSP amounts remain visible as distinct exposures. (5) Control cases reference but do not own source events. (6) Corrections are new authorized events/compensating operations. (7) Currency dimensions are preserved. (8) Dashboards drill down to source evidence and postings. (9) Offline observations remain provisional until validated. (10) Treasury does not post GL directly.

**32.20.15 Open decisions.** Cash count frequency and blind-count policy; denomination-level capture; variance thresholds and dual-control rules; physical custody evidence; petty-cash control model; bank/Treasury/GL dashboard boundaries; ageing thresholds for transfers and PSP settlements; cheque exposure and overdue policies; whether TreasuryControlCase is an aggregate or read model; exception ownership/escalation; offline count conflict handling; and first-release dashboard scope remain unresolved.

---

### 32.21 PinMarket seller experience and accounting integration boundary

This section translates the agreed product boundary in PRODUCT_DECISIONS.md Section 12 into a candidate system architecture. The experience and ownership rules below are agreed; the detailed transport, schema, deployment, and synchronization mechanisms remain proposals until separately decided.

**32.21.1 Separate product experiences.** Maintain two distinct user-facing workspaces:
- **PinMarket `orders` app:** owns marketplace order registration, viewing, management, lifecycle/status changes, and tracking, subject to the marketplace's order policies.
- **PinMarket `stores` app:** owns store profiles and information, store settings, and store staff/employee management and store-to-staff associations. It does not own order registration or order lifecycle management.
- These apps together may contribute to the seller-facing PinMarket experience, but their domain ownership remains separate. Other marketplace capabilities (such as product/listing management, fulfillment integrations, customer communication, and settlement views) remain with their respective owning domains and are not assigned to `stores` merely because they are seller-facing.
- **Accounting Application:** owns the store's accounting experience, including its private books, invoices and accounting documents, receipts/payments, ledgers, financial reports, and offline accounting workflows. It is not a second seller portal and must not expose marketplace order-management commands as accounting features.

The same store identity may be linked across the two products, but shared identity does not merge their responsibilities or data ownership.

**32.21.2 Source-of-truth ownership.** PinMarket is authoritative for marketplace orders, marketplace order state, marketplace commissions/fees, marketplace payment and settlement facts, marketplace refunds/adjustments, and platform-side settlement calculations. The store's Accounting system is authoritative for its own accounting documents, journal entries, chart of accounts, general ledger, and private financial activity. An accounting representation of a marketplace order is an accounting-side record/projection with stable references to marketplace source facts; it does not become the operational order record.

**32.21.3 Behind-the-scenes integration.** Connect the products through a logical Integration Gateway/Sync boundary using versioned commands, events, or APIs. Marketplace events required for the store's accounting should flow to the accounting product without requiring the seller to open the accounting application to manage the order. The integration may deliver order snapshots/references and the financial facts needed for accounting, such as gross amount, discounts, delivery charges where relevant, commissions, fees, refunds, deductions, settlement amounts, and status/evidence references. Exact event granularity and accounting recognition rules remain to be designed. The integration boundary is logical; it does not require a third database or independently deployed service.

**32.21.4 No central copy of private store books.** Do not replicate the store's complete private accounting database or general ledger into PinMarket's marketplace database. PinMarket should retain the marketplace-owned facts needed to operate the marketplace and calculate its own obligations. The accounting product retains the store's private accounting records in the store-controlled accounting environment, subject to its own backup/synchronization design. Marketplace integration must not become a general-purpose central accounting-data collection mechanism.

**32.21.5 Accounting-side ingestion.** The accounting product may ingest marketplace-owned facts necessary to create, update, reconcile, or explain the store's accounting treatment of PinMarket activity. Ingestion must preserve source marketplace IDs, event/version references, effective/occurred timestamps, amounts/currencies, and correction lineage. It must be idempotent and auditable. A correction or refund from PinMarket updates the accounting representation through a traceable adjustment/reversal workflow; it must not silently overwrite a posted accounting entry. Accounting Core remains the only owner of store GL posting.

**32.21.6 No operational commands from Accounting.** The accounting application must not be the channel for accepting/rejecting marketplace orders, changing fulfillment status, editing marketplace listings, or issuing other marketplace operational commands. Those actions belong to the Seller Portal (or its explicitly authorized marketplace clients). Accounting may display marketplace references or read-only context needed to explain an accounting entry, but such context must not imply operational authority.

**32.21.7 Offline and synchronization.** The accounting product's local database and offline queue support the store's accounting operations. Marketplace-owned events may be synchronized into the accounting environment when connectivity is available; the local accounting application may retain the minimum cached marketplace facts needed for accounting continuity and traceability. Offline accounting must not fabricate marketplace order acceptance, shipment, payment-provider confirmation, platform settlement, or other server-authoritative marketplace events. On reconnection, ingestion is validated, deduplicated, ordered/reconciled by source identity and version, and processed with explicit conflict/error handling. Exact cache scope, retention, synchronization directionality, and conflict policies remain open.

**32.21.8 Data minimization and authorization.** Share only the marketplace facts required for the accounting integration and only with the linked store's authorized accounting environment. Do not send private store ledger entries, unrelated sales, internal purchases, payroll, expenses, customer/supplier books, or other non-marketplace accounting records to PinMarket by default. Define consent/linking, tenant/store binding, revocation, access scopes, encryption, audit, and retention in the integration security design. A future explicitly authorized feature may define a narrower data-sharing contract, but no broad access is implied by marketplace membership.

**32.21.9 Failure isolation and observability.** Marketplace order processing must not depend on the accounting application being online. Failed accounting delivery must be retried safely from durable integration records/outbox, with idempotency, bounded retries, dead-letter/manual repair, correlation IDs, and visible delivery status. Accounting ingestion failure must not roll back a valid marketplace order. Conversely, accounting availability and private offline operations must not depend on PinMarket connectivity.

**32.21.10 Architectural invariants.** (1) Seller Portal manages marketplace operations; Accounting manages books. (2) PinMarket owns marketplace orders and platform settlement facts. (3) Accounting owns the store's private ledger and accounting records. (4) Integration is behind the scenes and contract-based. (5) Marketplace facts needed for accounting may flow to the store's accounting environment. (6) The store's complete private accounting database is not copied to PinMarket by default. (7) No direct cross-system table writes. (8) Duplicate and out-of-order delivery must be safe. (9) Accounting outage must not block marketplace operations. (10) Offline accounting must not claim authoritative marketplace actions or external confirmations. (11) The integration boundary does not prescribe a third database or deployment topology.

**32.21.11 Remaining design questions.** Exact marketplace event catalogue and canonical payloads; whether delivery is push, pull, or hybrid; account/store linking and authorization; local cache scope and retention; source event versioning and correction semantics; handling of order cancellation/partial fulfillment/returns/refunds/chargebacks; commission and fee recognition; settlement timing and evidence; mapping marketplace facts to store invoices and open items; offline ingestion behavior; event ordering and replay; revocation and data export; observability and support workflows; and whether any optional, explicitly authorized analytics sharing is appropriate remain open.



**32.21.12 PinMarket app-level responsibility boundary.** The product-level separation in this section is implemented through explicit app/domain ownership:
- `orders` is authoritative for marketplace orders: order registration, order records, order lifecycle/status, and order tracking. Order-related commands and workflows belong here, not in `stores`.
- `stores` is authoritative for store profile/information, store configuration, and store staff/employee administration and the association of staff with a store. It must not become a container for marketplace order workflows.
- **`accounts` app:** owns global user identity, user accounts, authentication, credentials, and the general sign-in mechanism. Other apps consume identity/authentication capabilities through explicit application contracts; they do not create competing global identity stores.
- The staff/store association does not, by itself, make `stores` the owner of global identity, credentials, or authentication; `stores` owns the store-specific staff relationship and administration, while `accounts` remains authoritative for the person's global account. Authorization policy may be enforced through the designated access-control contracts and must not be conflated with store membership.
- The accounting application consumes only the marketplace-originated order and financial facts required for the store's accounting. It does not call into `stores` or `orders` by directly reading or writing their tables; integration uses explicit APIs/events/contracts.
- A seller-facing screen may compose information from these apps, but presentation composition does not change domain ownership. Cross-app workflows must use application contracts and preserve each app's authority.
- The exact internal model boundaries, API/event contracts, and any additional app ownership (catalog, fulfillment, customer communication, etc.) must be documented separately rather than inferred from this clarification.


---

### 32.22 Treasury end-to-end integration and end-to-end financial control

**Status:** Integrated architecture proposal based on the Treasury designs in Sections 32.14–32.20. This section connects the previously described capabilities into one traceable operating model; it does not approve a final database schema, posting policy, provider integration, or release scope.

#### 32.22.1 Purpose and integration principle

Treasury must operate as a coordinated domain without becoming a second General Ledger, an AR/AP subledger, a sales/purchasing document owner, or a provider-specific integration collection. End-to-end consistency is achieved through explicit contracts and linked identities across independently owned facts—not by merging all records into one document or allowing one module to write another module's tables.

The canonical chain is:

**Commercial source document / obligation → Treasury instruction or instrument → execution evidence and confirmed money movement → AR/AP allocation (where applicable) → Accounting Event → Accounting Core journal posting → bank/provider reconciliation → Treasury control and reporting.**

Not every transaction uses every stage. For example, an unallocated customer receipt may have no invoice allocation yet; cash receipt may have no external provider settlement; a cheque received is not collected cash; and an internal transfer is not a sale or expense.

#### 32.22.2 Domain ownership and contracts

- **Sales / Purchasing:** own invoices, credit notes, purchase documents, commercial terms, and the source obligation. They expose stable document references and outstanding commercial context; they do not own money execution.
- **Treasury:** owns money accounts, receipt/payment instructions, method-specific execution components, confirmed cash/bank/provider movements, cheque custody and lifecycle, internal transfers, statement evidence, reconciliation sessions, and Treasury operational exceptions.
- **Party / AR-AP open-item context:** owns party balances and allocations between receipts/payments and receivables/payables, subject to the final module boundary. Treasury provides confirmed movement and document references; it does not silently settle an open item by changing its balance.
- **Accounting Core:** owns posting rules, accounting periods, journal entries, GL balances, and GL reconciliation. It accepts validated Accounting Events through an explicit posting contract; Treasury never writes journal tables or GL balances.
- **Integration adapters:** normalize bank, POS/PSP, cheque-system, and optional marketplace facts into versioned contracts. An adapter is not the owner of the underlying Treasury business record or GL treatment.

Cross-domain communication uses commands for requested actions and events for facts that have occurred. A command being accepted is not proof that its requested external action succeeded. Event consumers must be idempotent and must retain source identity and version.

#### 32.22.3 Canonical transaction identities and traceability

A financial operation may involve several independently meaningful identities. Preserve, rather than collapse, at least:
- the commercial source reference (invoice, credit note, order reference, advance, or other reason);
- the Treasury document identity (receipt, payment, transfer, cheque, or payment transaction);
- each execution component/attempt and its idempotency identity;
- the confirmed movement identity for each account/currency leg;
- the external provider, bank, cheque, or settlement reference;
- each AR/AP allocation identity and target open-item reference;
- the Accounting Event identity and posting/idempotency key;
- the journal entry and line references;
- reconciliation match, statement line, settlement line, and exception/case references.

Use correlation IDs to connect the end-to-end operation, but never use one correlation ID as a substitute for the distinct aggregate IDs or idempotency keys. A correction must point to the fact it corrects and preserve the original history. Reports and audit screens must be able to navigate from a GL line back to its Accounting Event, Treasury movement, execution evidence, and commercial source where applicable.

#### 32.22.4 Receipt flow

1. A receipt is drafted with payer, credited organization/entity, currency, amount, reason/source reference, and one or more tender components.
2. Authorization and policy checks occur before execution where required. Each component identifies its money account/method and has its own amount, currency, status, references, and evidence.
3. Cash physically received may be confirmed with authorized evidence. Bank transfer, cheque, card, and PSP components remain pending/unknown until the relevant authoritative evidence exists. A cheque received is an instrument in custody, not collected cash.
4. Confirmed movements are emitted as immutable Treasury facts. A multi-component receipt can therefore be partially confirmed.
5. Allocation to one or more AR open items is a separate operation. It may be partial or absent; unapplied amounts remain visible as on-account/unallocated balances according to the final subledger policy.
6. Treasury emits the Accounting Event(s) required by the agreed recognition policy. Accounting Core validates period, account mapping, currency, balancing, source identity, and idempotency before posting.
7. Later bank statement or PSP settlement evidence is reconciled against the existing movement. Reconciliation normally creates a match, not a second receipt or journal.

#### 32.22.5 Payment flow

1. A payment is drafted with payee, beneficiary/debtor context where different, reason/source reference, currency, amount, and one or more funding components.
2. Required approval and available-balance/limit checks run against current authoritative state; concurrent requests must not bypass limits.
3. Execution initiation is distinct from confirmed debit. A dispatched request with no definitive response remains **Unknown** and must be queried/reconciled before a new independent attempt.
4. Each confirmed cash/bank/provider outflow is a separate immutable movement. Partial execution, rejection, return, and reversal remain explicit.
5. Allocation to AP open items, advances, refunds, or other settlement targets is distinct from execution. A payment can be confirmed but unallocated.
6. Accounting Events are created only for the economic facts and recognition points required by policy. Accounting Core alone posts journals.
7. Bank/provider evidence is matched to the original movement; a statement line does not silently create a second payment.

#### 32.22.6 Transfers, cheques, and PSP settlement in the integrated flow

- **Internal transfers:** one transfer identity links source and destination legs. Source debit and destination credit are independently confirmed; an amount debited but not yet credited remains a visible funds-in-transit exposure. Same-legal-entity transfer is not income/expense by itself. Fees and FX differences are separate facts.
- **Cheques:** instrument receipt/issuance, custody, endorsement, presentation, collection/clearance, and return are instrument events. Only an authoritative collection/debit event creates the corresponding confirmed money movement. Any provisional AR/AP allocation must be explicitly policy-controlled and reversed through traceable compensating operations if the cheque is returned.
- **POS/PSP:** customer transaction, provider attempt/result, settlement batch/line, and bank deposit are separate facts. Captured payment does not prove settlement; settlement does not prove bank credit. Fees, taxes/withholdings, refunds, chargebacks, and deductions remain itemized and traceable.
- **Marketplace settlement:** PinMarket-originated facts enter only through the optional, versioned marketplace integration. Accounting receives the minimum marketplace facts needed for the store's accounting. The store's private books are not sent back to PinMarket by default.

#### 32.22.7 Accounting Event and posting contract

Treasury emits a versioned Accounting Event only when a defined operational fact reaches the recognition point specified by accounting policy. The event should carry: event type/schema version; organization and legal-entity scope; source domain and immutable source ID/version; event/effective/recorded timestamps; amount and currency; relevant account/party/document references; dimensions such as channel/branch where applicable; evidence references; correction/reversal linkage; and a stable idempotency key.

Accounting Core must validate authorization provenance, open accounting period, currency and precision, account mapping, required dimensions, debit/credit balance, duplicate identity, and correction lineage. A valid event is posted atomically with its journal and durable processing outcome. A rejected or deferred event remains traceable with a reason and can be safely retried after correction; a replay must not create a duplicate journal. Mapping or period changes must not rewrite an already posted journal; corrections use new linked events and entries.

The exact event catalogue and recognition timing are accounting-policy decisions still to be finalized. This contract defines the boundary, not the final debit/credit rules.

#### 32.22.8 Reconciliation as layered control

Keep three related but distinct reconciliation layers:
1. **External evidence ↔ Treasury movement:** bank statement lines against bank movements; PSP settlement lines against payment transactions/fees/refunds; cheque collection/return evidence against instrument and movement records.
2. **Treasury movement ↔ AR/AP allocation:** whether confirmed money movements have been applied to the intended receivable/payable/open item, and whether unapplied residuals remain.
3. **Subledger / Treasury accounting events ↔ General Ledger:** whether all eligible source events were posted exactly once, to the correct accounts/period/dimensions, and whether control-account balances reconcile to their supporting detail.

A successful match in one layer does not imply reconciliation in another. A bank line matched to a Treasury movement does not prove that the related invoice was allocated; an AR allocation does not prove that the GL posting succeeded; and a journal does not prove that a bank deposit occurred. Dashboards must identify the failing layer and drill down to its evidence.

#### 32.22.9 Corrections, reversals, and duplicate prevention

Confirmed financial facts and posted journals are never silently overwritten or deleted. Use append-only state/evidence history and compensating events for refunds, returns, chargebacks, bank corrections, allocation reversals, and journal corrections. A reversal references the original operation and states whether it fully or partially compensates it.

Apply idempotency independently at each boundary: client/offline command, Treasury document creation, execution attempt, provider callback/import, confirmed movement, allocation, Accounting Event ingestion, journal posting, and reconciliation allocation. Do not assume deduplication at one layer protects all downstream layers. Unknown external outcomes are resolved through inquiry or authoritative evidence, not blind retry.

#### 32.22.10 Offline-first operation and synchronization

Offline clients may create drafts, record locally witnessed physical cash events, prepare allocations, and queue permitted commands within cached authorization and policy limits. Each local operation receives a globally unique operation identity and device provenance. On synchronization, the server validates identity, permission freshness, period status, remaining open-item amount, account balance/limits, and duplicate/conflict constraints before accepting shared state.

Offline capture cannot certify external bank debit/credit, PSP authorization/settlement, cheque collection, or marketplace order/payment status without authoritative external evidence. Conflicting allocations, concurrent account usage, stale permissions, closed periods, and duplicate execution attempts must produce explicit accepted/rejected/pending-review outcomes. Never silently merge conflicting financial operations or let local projections override authoritative shared facts.

#### 32.22.11 End-to-end operational controls and observability

Provide a traceable work queue for incomplete chains: receipts/payments awaiting confirmation; confirmed but unallocated amounts; authorized payments with unknown execution outcomes; source debits awaiting destination credits; cheques due or returned; PSP transactions awaiting settlement; settlements awaiting bank deposit; unmatched statement lines; Accounting Events awaiting posting; posted events whose subledger allocation or reconciliation remains incomplete; and Treasury-to-GL differences.

Each item must identify its owning domain, source reference, amount/currency, age, next required action, responsible role, evidence, and escalation status. A cross-domain dashboard may aggregate these states, but the source domain remains authoritative and owns correction. Do not create a generic mega-aggregate that duplicates every source lifecycle.

#### 32.22.12 Security, authorization, and audit

Authorization is checked at the operation boundary and again when queued offline work is synchronized. Separate create, authorize, execute, confirm, allocate, reconcile, post, close, and correct permissions. Apply maker-checker separation and limits according to risk and organization policy. Scope access by organization, legal entity, branch, money account, and assigned responsibility. Preserve actor, device/session, timestamps, approval chain, source/evidence provenance, before/after state references, and correlation IDs. Secrets and prohibited payment-card authentication data never enter ordinary Treasury records.

#### 32.22.13 End-to-end invariants

1. Commercial obligation, Treasury document, execution, money movement, allocation, Accounting Event, journal, and external reconciliation are distinct linked facts.
2. Treasury owns operational money movement; AR/AP owns open-item allocation; Accounting Core alone owns GL posting.
3. No module directly writes another module's tables.
4. Authorization/initiation is not execution confirmation; execution confirmation is not settlement; settlement is not bank deposit.
5. Confirmed money movements are immutable; corrections are linked compensating events.
6. Unallocated receipts/payments and partial movements remain explicit, never silently forced to zero.
7. One-to-many and many-to-one settlement/reconciliation are supported with bounded allocations.
8. Each processing boundary is independently idempotent and auditable.
9. Unknown external outcomes are not blindly retried.
10. Offline work remains provisional where shared or external authority is required.
11. Bank/Treasury, Treasury/AR-AP, and subledger/GL reconciliation remain distinct.
12. Currency, legal-entity, and effective-date boundaries are preserved.
13. Treasury control dashboards aggregate and link source facts; they do not become a parallel ledger or source of truth.
14. PinMarket integration remains optional and does not expose the store's private ledger.

#### 32.22.14 Remaining design decisions

The following remain open: exact receipt/payment and execution state machines; aggregate boundaries for multi-component documents; allocation ownership and locking contract; posting recognition matrix by movement type; chart-of-account mapping and clearing-account policy; treatment of advances, deposits, refunds, and third-party payments; cash-count and custody controls; cheque provisional-allocation policy and current Iranian legal workflow; supported bank/PSP providers and import formats; fee/tax/withholding and FX policies; period-close behavior for pending/unknown operations; offline authorization and conflict policy; Treasury exception-case ownership; operational dashboard and first-release scope; and the exact PinMarket marketplace event catalogue and settlement contract.


---

### 32.23 Treasury accounting recognition matrix

**Status:** Architecture proposal for recognition boundaries and event timing. This matrix is not a finalized chart-of-accounts mapping, debit/credit rulebook, tax policy, or legal opinion. Exact entries depend on the approved accounting policies, commercial source documents, legal entity, currency, applicable Iranian requirements, and the evidence available for each event.

#### 32.23.1 Recognition principles

1. **Economic recognition is not cash recognition.** Revenue, expense, asset, liability, receivable, and payable recognition follows the underlying economic event and applicable accounting policy—not merely the date cash is received or paid.
2. **Instruction is not execution.** Drafting, approval, scheduling, or dispatching a receipt/payment instruction does not establish a completed money movement.
3. **Execution is not settlement.** A successful card capture or PSP transaction may create a claim against a provider/clearing account; it does not prove the provider has settled or the bank has credited the funds.
4. **Settlement is not bank credit.** A provider settlement report and a bank statement credit are separate evidence events and must be reconciled, not counted as two receipts.
5. **Instrument custody is not collection.** Receiving or issuing a cheque is not equivalent to cash collection or bank debit. The instrument and its custody lifecycle remain distinct from confirmed money movement.
6. **Allocation is not a second receipt/payment.** Allocating a confirmed receipt to an invoice or a payment to a payable changes the open-item settlement relationship; it must not create a duplicate cash/bank movement or duplicate income/expense.
7. **Advance is not automatically revenue/expense.** Cash received before earning the related consideration may represent a customer advance/contract liability; cash paid before receiving goods/services may represent a supplier advance/prepayment asset, subject to the applicable policy.
8. **One economic fact, one recognition path.** Each recognized fact has a source identity, event type/version, effective date, evidence, and idempotency key. Later evidence may complete or correct the chain but must not re-recognize the same economic fact.
9. **Recognition date and recording date are distinct.** Preserve occurred/effective date, source-confirmed date, received/recorded date, and posting date. Backdating and closed-period treatment require explicit period policy and authorization.
10. **No inferred entry from resemblance.** Similar amount/date/party is not enough to create a posting. Required source evidence and deterministic matching rules must be satisfied.

#### 32.23.2 Event classes and posting gates

Every candidate event must be classified before it reaches Accounting Core:

- **Economic source event:** sale earned, goods/services received, purchase obligation incurred, credit note, return, or other event that creates/changes an asset, liability, income, or expense.
- **Treasury instruction:** receipt/payment/transfer requested, drafted, authorized, or scheduled. Normally non-posting by itself.
- **Execution evidence:** cash counted/received, bank debit/credit confirmation, provider capture/authorization, cheque collection/return, or other method-specific proof. It may trigger or complete a Treasury recognition event according to policy.
- **Confirmed money movement:** a source/destination account leg that has actually occurred and is supported by evidence. It is distinct from the original instruction and from external settlement.
- **Allocation event:** application, unapplication, or reallocation of an existing receipt/payment against an AR/AP open item. It changes settlement status and possibly subledger control balances according to the chosen subledger design; it does not recreate the movement.
- **Settlement/reconciliation evidence:** provider settlement line, bank statement line, cheque clearing evidence, or match. It confirms/links external evidence and creates a new posting only for a genuinely new economic component such as a fee, interest, withholding, FX difference, or bank charge.
- **Correction event:** return, refund, chargeback, dishonour, reversal, fee correction, or source correction. It is a new linked fact, not an edit/delete of the original.

Accounting Core accepts only a versioned Accounting Event that passes source authorization, evidence sufficiency, effective-period, account mapping, currency, dimensional, balance, correction-lineage, and idempotency validation. A source event may be stored before it is eligible to post; eligibility and posting outcome must be explicit.

#### 32.23.3 Candidate recognition matrix

| Business event | Recognition trigger / gate | What must not trigger duplicate recognition | Candidate accounting interpretation (not final debit/credit) |
|---|---|---|---|
| Credit sale / customer invoice | The sale's revenue-recognition conditions are met and the authorized sales document is finalized under policy | Receipt, invoice print, or order creation alone where performance/recognition conditions are not met | Recognize revenue/tax and customer receivable as applicable; Treasury later settles the receivable |
| Cash sale and cash received together | Sale recognition and verified physical cash receipt are both established; keep their event identities linked | A second posting when the receipt is later allocated or counted in a cash control | Recognize sale and cash/receivable settlement according to the approved combined or linked posting design |
| Customer cash receipt against an existing invoice | Physical cash is received by an authorized custodian and receipt evidence is recorded | Draft receipt, approval alone, later cash count, or invoice allocation | Increase cash and reduce the relevant receivable/open item; allocation must not duplicate the cash movement |
| Customer bank-transfer receipt | Authoritative bank credit or accepted bank evidence is matched to the organization's account | Customer's payment promise, transfer screenshot without validation, or a later imported duplicate statement line | Increase bank balance and settle receivable or record an unapplied/customer-advance balance as appropriate |
| Customer receipt with no identified invoice | Receipt is confirmed; payer/source and classification are recorded to the extent available | Treating the unexplained receipt as earned revenue solely because cash arrived | Hold in an unapplied/identified liability or suspense treatment pending classification; final account policy remains open |
| Customer advance | Confirmed receipt occurs before the related revenue is earned | Recognizing revenue merely on receipt of advance | Recognize cash and customer advance/contract liability as applicable; release to revenue only when recognition conditions are met |
| Cheque received from customer | Instrument is accepted into custody and the approved instrument policy defines whether a provisional instrument receivable/reclassification is recognized; collection is a separate later event | Treating cheque handover as collected cash or as bank credit | Track cheque/instrument exposure separately; on collection, reclassify to bank/cash and settle any provisional treatment; dishonour invokes a linked reversal/reinstatement policy |
| Cheque collected | Authoritative bank collection/credit evidence is received and linked to the cheque | Cheque deposit/presentation alone or an already recognized provisional receipt | Convert the instrument/clearing position to confirmed bank funds; do not recognize customer revenue again |
| Card/POS transaction captured | Provider/acquirer confirms successful capture/financial transaction under its protocol | Terminal approval screen without validated provider evidence, duplicate callback, settlement report, or bank deposit | Recognize a provider receivable/clearing movement and settle customer receivable or record the applicable sales settlement; not yet a bank deposit |
| PSP settlement batch/line | Provider settlement evidence is validated, itemized, and matched to captured transactions and deductions | Reposting gross captured sales or treating the net settlement as a second sale/receipt | Reduce provider clearing receivable; recognize separately supported fees, withholding, adjustments, chargebacks, and net amount due |
| PSP/bank deposit | Actual bank credit is evidenced and matched to one or more settlement lines | Provider's "settled" status without bank credit, or a second posting for the same captured transaction | Reclassify provider settlement receivable to bank; any difference remains an exception or a separately evidenced component |
| Supplier invoice / purchase obligation | Goods/services or other recognition conditions establish the asset/expense and liability under policy; invoice is validated as source evidence | Payment instruction or bank debit alone as proof of expense/asset receipt | Recognize relevant asset/expense and supplier payable; payment settles the payable later |
| Supplier cash/bank payment | Physical cash disbursement or authoritative bank debit is confirmed | Payment draft, approval, dispatch, unknown bank response, or AP allocation alone | Reduce cash/bank and settle payable; if paid before obligation/receipt, classify as advance/prepayment instead |
| Supplier advance | Confirmed payment occurs before the related goods/services or expense recognition | Recognizing purchase expense merely because money was sent | Recognize prepayment/advance asset or other approved balance; clear it when the underlying purchase/expense is recognized |
| Issued cheque | Cheque is validly issued/delivered and the applicable policy identifies the liability reclassification/settlement point | Treating cheque creation or printing as confirmed bank debit | Track issued instrument and any payable/cheque-clearing reclassification; actual bank debit/return is a later event |
| Issued cheque paid/cleared | Authoritative bank debit/clearing evidence is received | Cheque issuance or presentation alone | Clear the instrument/payable position against bank; no duplicate expense or supplier payment |
| Internal transfer | Each source debit and destination credit is independently confirmed; use in-transit accounting when legs occur at different times | Transfer request or one-sided unconfirmed instruction as proof both legs completed | Reclassify between same-entity money accounts; in-transit balance bridges timing. It is not income/expense by itself |
| Transfer fee / bank charge | Fee is supported by bank/provider evidence or a valid contractual charge and is attributable to the organization | Inferring a fee from a net difference without evidence/classification | Recognize a separate expense/liability or clearing adjustment under policy; preserve gross and net values |
| FX conversion / realized difference | Both currency legs and the applicable rate/source/time/rounding evidence are confirmed | Replacing the original amount with a converted amount or hiding residuals in the transfer | Preserve each currency leg; recognize realized FX difference and any fees separately under approved policy |
| Customer refund | Refund is authorized and execution is confirmed; link to original sale/receipt/credit note and distinguish refund liability from cash movement | Refund request/approval alone, or deleting/reducing the original receipt or sale | Recognize the applicable reversal/contra-revenue/tax/receivable effect and confirmed cash/bank outflow as separate linked facts |
| Chargeback / provider reversal | Provider/acquirer supplies authoritative debit/chargeback evidence or a validated dispute outcome | Customer complaint or provisional dispute notice alone, unless policy requires a separate provision | Recognize provider clearing reduction, receivable/chargeback exposure, or reversal according to evidence and policy; preserve original capture |
| Returned/dishonoured received cheque | Authoritative return/dishonour evidence is recorded | Mere overdue status or presentation without a return result | Reverse any provisional settlement/allocation as required and restore the underlying receivable; record fees/penalties separately when supported |
| Bank interest / bank credit adjustment | Statement/evidence identifies the credit and its nature with sufficient certainty | Unmatched amount/date similarity | Recognize interest income, refund, transfer, or suspense item according to verified classification |
| Period-end accrual / valuation | Approved period-end policy and evidence establish an accrual, estimate, impairment, or valuation adjustment | Treasury cash movement alone | Accounting Core creates the authorized accrual/adjustment; later settlement clears/reverses the accrual without duplicating the underlying expense/income |

The table deliberately separates **trigger**, **non-trigger**, and **accounting interpretation**. Exact journal lines and tax treatment are not inferred from this matrix.

#### 32.23.4 Allocation and posting interaction

Allocation is a subledger settlement operation, not a second cash event. The architecture must support these cases without duplicate postings:

- **Receipt before invoice:** retain the confirmed receipt as unapplied/customer advance according to policy. When the invoice/open item is created and eligible, allocation links the existing receipt to it; it does not create a new bank/cash receipt.
- **Invoice before receipt:** recognize the commercial receivable at the appropriate source event. A later confirmed receipt settles it through the allocation contract.
- **Partial receipt/payment:** preserve the confirmed movement amount, allocated amount, and unallocated residual independently. Never force the open item to zero.
- **One receipt to multiple invoices / multiple receipts to one invoice:** create bounded allocation records with concurrency controls and immutable change history.
- **Unallocation/reallocation:** reverse the allocation relationship with a linked operation and apply the new allocation. Do not delete the original receipt, payment, or posted journal.
- **Unknown payer/payee or disputed allocation:** retain an explicit unapplied/suspense state; do not guess the target invoice by amount/date alone.

Whether allocation itself produces a GL reclassification depends on the final AR/AP subledger and control-account design. The same allocation must never independently trigger a duplicate cash/bank posting.

#### 32.23.5 Timing, periods, and late-arriving evidence

For each event preserve at least: source occurred/effective time; source confirmation time; integration received time; accounting posting time; and any external value date. They are not interchangeable.

If evidence arrives late:
- preserve the true source/effective date and the actual receipt/recording date;
- validate whether the original accounting period is open;
- if open and policy permits, post with the authorized effective date;
- if closed, use the approved subsequent-period correction/adjustment workflow or controlled reopening; never silently mutate a closed journal;
- retain both original and corrected event identities and explain the timing difference.

A delayed bank statement import may confirm an earlier movement without creating a second movement. If it reveals a genuinely new fee, interest, return, or difference, create a separate event for that component.

#### 32.23.6 Accounting Event catalogue and minimum payload

Candidate event families include: `RevenueRecognized`, `PurchaseObligationRecognized`, `CustomerReceiptConfirmed`, `CustomerAdvanceReceived`, `SupplierPaymentConfirmed`, `SupplierAdvancePaid`, `ChequeAccepted`, `ChequeCollected`, `ChequeReturned`, `CardCaptured`, `ProviderSettlementConfirmed`, `BankDepositConfirmed`, `TransferSourceDebited`, `TransferDestinationCredited`, `BankFeeRecognized`, `FXDifferenceRecognized`, `RefundConfirmed`, `ChargebackConfirmed`, `AllocationApplied`, `AllocationReversed`, and `CorrectionRecorded`. Names are illustrative and must be versioned before implementation.

Minimum payload should include:
- event type and schema version;
- immutable source domain, aggregate ID, source event ID, and source version;
- organization/legal entity and applicable branch/channel dimensions;
- occurred/effective, confirmed, received, and posting timestamps as applicable;
- amount, currency, precision, and separate gross/fee/tax/net components where relevant;
- party, commercial document, money account, instrument, provider, and settlement references where applicable;
- evidence references and evidence verification state;
- original/corrected/reversed event references;
- authorization provenance and actor/system identity;
- stable idempotency key and correlation ID.

The payload must not contain full card PAN, CVV2, PIN, or other prohibited authentication data. Sensitive bank/cheque identifiers and evidence require access controls and retention rules.

#### 32.23.7 Posting decision outcomes

Accounting Core should return an explicit durable result for every Accounting Event:
- **Accepted and posted:** validated and atomically posted exactly once.
- **Accepted but deferred:** valid source event, but posting waits for a configured condition such as period opening or required mapping approval.
- **Rejected:** invalid schema, unauthorized source, unsupported event, invalid currency/amount, missing required evidence, unbalanced proposed posting, or invalid correction lineage.
- **Duplicate:** same source event/idempotency identity already processed; return the prior outcome and journal reference rather than create another journal.
- **Conflict / review required:** incompatible source versions, ambiguous correction, period conflict, or concurrent state that needs controlled resolution.

Retrying a deferred or transiently failed event must preserve its identity. A corrected payload that changes economic meaning must be a new linked source event/version, not a silent mutation under the same idempotency key.

#### 32.23.8 Invariants

1. Revenue/expense recognition is based on the underlying economic event, not simply cash receipt/payment.
2. Treasury instruction, authorization, execution, settlement, bank credit/debit, allocation, and GL posting are distinct states/facts.
3. Cheque custody/issuance is not cheque collection/payment.
4. Card capture is not PSP settlement; PSP settlement is not bank deposit.
5. Allocation never creates a second cash/bank movement.
6. Advances remain assets/liabilities until the related recognition condition is met.
7. Gross, fee, tax/withholding, net, and FX components remain separately traceable.
8. A late-arriving statement line confirms or adjusts an existing chain; it does not duplicate it.
9. Each source event has one idempotent posting outcome, with explicit duplicate/deferred/rejected/conflict results.
10. Closed-period corrections follow approved policy and preserve original history.
11. Accounting Core owns final journal validation and posting; Treasury supplies verified operational facts.
12. Exact debit/credit, tax, recognition, and legal treatment remain subject to approved policy and authoritative jurisdictional research.

#### 32.23.9 Decisions still required

Finalize: revenue and expense recognition rules by source document; recognition timing for goods received before supplier invoice; customer/supplier advance treatment; provisional cheque accounting and returned-cheque restoration; card capture and provider-clearing model; PSP settlement gross-to-net components; refund and chargeback treatment; bank fee, withholding, and tax recognition; transfer in-transit and FX policy; allocation/GL interaction; event taxonomy and versioning; effective-date and closed-period rules; evidence sufficiency by payment method; and Iran-specific statutory/tax requirements.

### 32.24 Journal Posting Patterns — Cash and Credit Sales

**Status:** Detailed architecture proposal. This section translates the recognition principles in §32.23 into initial sale-posting patterns. It does not approve revenue-recognition policy, tax treatment, chart-of-accounts mappings, or Iranian statutory behavior.

#### 32.24.1 Scope and ownership

This section covers the accounting consequences of a recognized sale and its settlement. It does not transfer ownership of sales documents, customer open items, or money movements to Accounting Core.

- **Sales** owns sales orders where used, sales invoices, sales returns/credit documents, commercial terms, channel attribution, and evidence that the sale document was finalized.
- **Party / AR-AP context** is the candidate owner of customer open items, unapplied customer credits/advances, and settlement allocations. Its final bounded-context ownership remains open.
- **Treasury** owns receipts, tender components, confirmed cash/bank/provider movements, and execution evidence.
- **Accounting Core** owns recognition-rule validation, posting eligibility, journal construction, balanced posting, and GL history.
- **Inventory** independently owns physical stock movements and inventory valuation facts. Accounting receives the appropriate valuation event/contract; Sales must not directly post inventory quantities or cost layers.

No source domain writes Accounting journal tables directly. Cross-domain facts arrive through versioned, authenticated, idempotent contracts.

#### 32.24.2 Preconditions and shared posting rules

A sales order, invoice draft, invoice print, or payment instruction is not by itself sufficient evidence that revenue has been earned. The revenue-recognition trigger and effective date must follow the approved accounting policy and applicable legal framework.

Before posting, Accounting Core validates at least:

- organization/legal entity, branch, accounting period, and posting-date eligibility;
- source document identity, finalization state, and recognition eligibility;
- customer/party and receivable control mapping where a receivable exists;
- currency, precision, amount, and permitted rounding;
- revenue account and applicable tax mapping;
- discount, surcharge, and other line/document adjustments;
- sales channel and required analytical dimensions;
- evidence, actor/authorization provenance, source version, and correction lineage;
- idempotency identity and absence of a prior successful posting for the same economic event.

The invoice must preserve transaction-time snapshots. Later changes to product descriptions, prices, tax configuration, customer details, or chart mappings must not silently rewrite a posted historical sale.

#### 32.24.3 Pattern A — Recognized credit sale

**Business condition:** Revenue-recognition conditions are met, the sales document is finalized under policy, and all or part of the consideration remains receivable from the customer.

Illustrative posting shape, using gross receivable and separating output tax where applicable:

| Debit | Credit |
|---|---|
| Trade receivables — customer/open item (gross amount) | Recognized sales revenue (net amount) |
|  | Output tax payable / tax control (where applicable) |

Notes:

- The receivable is created for the amount legally/contractually due, including applicable tax and other components according to the approved invoice model.
- Revenue is the recognized consideration excluding amounts collected on behalf of tax authorities where the applicable policy requires separate tax liability recognition.
- Discounts, returns, withholding, rounding, and multiple tax treatments require explicit rules; they must not be guessed from the example.
- The posting creates or references a customer open item. It does not create a Treasury receipt.
- A later receipt settles the receivable through a separate Treasury movement and AR/AP allocation flow.
- If invoice issuance precedes the revenue-recognition condition, preserve the commercial document without prematurely posting revenue; any advance, contract liability, or deferred treatment follows approved policy.

#### 32.24.4 Pattern B — Immediate cash sale with confirmed cash tender

**Business condition:** The sale is eligible for revenue recognition and physical cash has actually been received by an authorized cashier/custodian with required evidence as part of the same transaction.

Illustrative posting shape:

| Debit | Credit |
|---|---|
| Cashbox / cash-on-hand (confirmed tender amount) | Recognized sales revenue (net amount) |
|  | Output tax payable / tax control (where applicable) |

For a genuinely immediate cash sale, the proposed default is a combined balanced posting for the recognized sale and its confirmed cash tender, while retaining separate source identities for the sales document and Treasury receipt/movement. This avoids manufacturing a temporary customer receivable solely because two records exist.

Controls:

- The cash tender must be confirmed, not merely drafted, approved, or expected.
- The receipt and cash movement remain Treasury-owned records with their own identifiers and evidence.
- The combined journal must reference both source facts and be idempotent across retries.
- A later cash count or reconciliation confirms/controls the existing movement; it must not post the sale or receipt again.
- If cash was not actually confirmed at the sale-recognition point, use the receivable pattern and settle it when the receipt is confirmed.

#### 32.24.5 Pattern C — Immediate card/POS sale

A successful, authoritative card capture is not a bank deposit. Where the sale is recognized and the acquirer/provider confirms capture under the approved evidence policy, the candidate posting is:

| Debit | Credit |
|---|---|
| POS/PSP receivable or provider-clearing account (captured gross amount) | Recognized sales revenue (net amount) |
|  | Output tax payable / tax control (where applicable) |

- The clearing account represents the organization's claim against the provider/acquirer; it is not the bank account.
- Provider settlement later reduces the clearing receivable and recognizes separately evidenced fees, deductions, withholding, refunds, or other components.
- Actual bank credit is a later, separately evidenced movement that clears the provider-settlement receivable into the bank account.
- A terminal screen, unverified callback, or timeout with unknown outcome must not be treated as confirmed capture.
- Provider transaction, settlement batch/line, and bank deposit retain distinct identities.

#### 32.24.6 Pattern D — Mixed tender or partially paid sale

Where a sale is recognized and several tender components are confirmed at the same time, the composite posting may debit each confirmed destination separately and recognize the remaining unpaid amount as a customer receivable:

| Debit | Credit |
|---|---|
| Cashbox (confirmed cash component) | Recognized sales revenue (net amount) |
| POS/PSP clearing (confirmed card component) | Output tax payable / tax control (where applicable) |
| Trade receivables — customer (unpaid residual, if any) | |

The total debits must equal the total credits. Each tender component retains its own amount, method, source identity, evidence, and confirmation state.

- Do not treat an unconfirmed tender component as cash or bank.
- A residual unpaid amount creates an open item only when the customer is legally/contractually liable for it.
- An excess receipt must not be credited to revenue; classify it as an unapplied receipt/customer advance or another approved liability treatment.
- Partial tender confirmation must be represented explicitly. Do not mark the entire sale as paid merely because one component succeeded.

#### 32.24.7 Pattern E — Later receipt against an already-posted credit sale

When the credit sale has already created a receivable and a later receipt is confirmed, the candidate settlement posting is:

| Debit | Credit |
|---|---|
| Confirmed destination: cashbox, bank, or provider-clearing account | Trade receivables / applicable customer control account |

The receipt is then allocated to one or more customer open items through the Party/AR-AP allocation contract.

- Allocation is not a second receipt and must not create another cash/bank debit.
- Partial receipts leave the remaining open-item balance outstanding.
- Unallocated receipts remain explicitly unapplied/on-account pending classification.
- Reallocation or reversal changes the settlement relationship through traceable compensating operations; it does not erase the original movement or journal.
- If the sale was already posted directly against confirmed cash/clearing in an immediate-sale composite posting, do not post this settlement entry again.

#### 32.24.8 Inventory cost and tax are separate posting concerns

The sale posting above does not, by itself, determine cost of goods sold or inventory reduction.

When applicable inventory issue/fulfillment and valuation conditions are met, Inventory supplies an independently owned, traceable valuation event. Accounting may then post the approved cost effect, illustratively:

| Debit | Credit |
|---|---|
| Cost of goods sold | Inventory asset |

The exact trigger, costing method, valuation amount, returns, negative-stock treatment, and period-end adjustments remain open. A sales invoice must not directly mutate inventory balances or invent a cost amount.

Tax calculation, tax-point timing, invoice obligations, exemptions, rounding, and statutory reporting also remain separate policy-controlled concerns. The example's output-tax line is conditional, not a statement of current Iranian tax rules.

#### 32.24.9 Posting granularity and event identity

Two posting granularities remain technically possible:

1. **Composite immediate-sale posting:** one balanced journal references the recognized sale event and all confirmed tender/movement events when recognition and settlement are established together.
2. **Linked postings:** one journal recognizes the receivable/revenue and later journal(s) record confirmed tender settlement against that receivable.

The proposal is to support both patterns, selected by deterministic policy and evidence timing—not by UI convenience. The same economic sale must never be recognized twice. Source event IDs, Treasury movement IDs, receipt IDs, invoice/open-item IDs, Accounting Event IDs, journal IDs, and correlation IDs remain distinct and traceable.

#### 32.24.10 Corrections, returns, and failure handling

- A posted sale is not edited or deleted to correct price, quantity, tax, customer, or recognition errors. Use linked credit/return/correction documents and compensating journal entries under policy.
- A failed or uncertain POS attempt remains pending/unknown until queried or reconciled; do not create a second independent capture merely because the first response timed out.
- A later refund is a new authorized fact linked to the original sale and receipt. It must distinguish commercial credit/revenue/tax effects from the actual cash/bank/provider outflow.
- Duplicate source events return the prior durable outcome and journal reference.
- A closed-period correction follows approved subsequent-period or controlled-reopening policy; it must preserve the original and correction lineage.

#### 32.24.11 Decisions still open

1. Exact revenue-recognition conditions and effective dates for each sale type, delivery model, service, and marketplace channel.
2. Whether immediate cash/card sales use a composite journal by default or a receivable followed by linked settlement in each supported workflow.
3. Final AR control-account and customer open-item ownership/mapping.
4. Tax-inclusive/exclusive pricing, tax calculation, discounts, rounding, exemptions, and statutory invoice timing.
5. Required evidence and authorization for physical cash, POS capture, and mixed tender.
6. Handling of overpayments, unidentified payers, customer advances, and partial/failed tender components.
7. Inventory issue/valuation trigger and cost-of-goods-sold posting contract.
8. Posting dates, closed-period treatment, and late-arriving evidence.
9. Exact chart-of-accounts roles and mappings; all account names above are conceptual roles, not a finalized chart.
10. Iranian accounting, tax, and e-invoicing requirements requiring authoritative research.

**Design status:** Proposed. No debit/credit rule, tax treatment, or account mapping in this section is an approved production policy.

### 32.25 Customer Receipt Posting and Allocation Patterns

**Status:** Detailed architecture proposal. This section extends §§32.15, 32.22–32.24 by specifying receipt-side accounting patterns and the proposed ownership contract for customer open-item allocation. It does not approve the final AR/AP bounded-context owner, chart of accounts, cheque policy, tax treatment, or statutory rules.

#### 32.25.1 Scope and domain ownership

A customer receipt workflow spans three independently owned concerns:

- **Treasury** owns the Receipt document, tender components, execution attempts, confirmed money movements, cash/bank/provider account references, custody evidence, and operational reconciliation.
- **Party / AR-AP** is the proposed owner of customer open items, customer balance detail, unapplied/on-account credits, and allocation/unallocation relationships between confirmed receipt amounts and eligible open items.
- **Accounting Core** owns posting eligibility, accounting policy, control-account mapping, balanced journal entries, posting dates/period validation, and GL history.

Sales continues to own invoices, credit notes, and commercial documents. A payer may differ from the customer/debtor whose balance is credited; the receipt must preserve both identities and the authority/reason for third-party payment.

**Recommended boundary (not yet approved):** Party / AR-AP should own allocation because allocation changes the settlement relationship between a party and its open items; it does not represent a new money movement. Treasury must not directly update customer balances or invoice settlement fields. Accounting Core must not become the operational owner of receipt allocation merely because it owns the control-account journal.

#### 32.25.2 Distinct receipt, movement, allocation, and posting facts

The model must preserve at least these separate identities:

1. Receipt document ID — the business-level record of the payer's tender/purpose.
2. Tender component ID — one cash, bank, cheque, card, or other method-specific amount.
3. Execution attempt/provider reference — an individual request, response, callback, or inquiry.
4. Confirmed Treasury movement ID — the durable operational movement into a cashbox, bank account, instrument-custody account, or provider clearing account.
5. Customer open-item ID — the receivable/advance/unapplied balance owned by Party / AR-AP.
6. Allocation ID — the relationship between a confirmed movement amount and one or more eligible open items.
7. Accounting Event ID and Journal ID — the accounting recognition input and resulting GL record.
8. Correlation ID — the traceable relationship across source, movement, allocation, and posting.

A receipt header may aggregate several components, but must not imply that every component is confirmed. Each component has its own amount, currency, method, account, status, evidence, and idempotency identity. Allocation status and accounting-posting status remain separate from receipt and component execution status.

#### 32.25.3 Pattern A — Confirmed receipt against an existing customer invoice

**Business condition:** An eligible customer receivable has already been recognized, and an authorized receipt component is confirmed into a cashbox, bank account, or provider-clearing account.

Illustrative posting:

| Debit | Credit |
|---|---|
| Confirmed destination account (cashbox, bank, or PSP clearing) | Trade receivables — customer control |

The confirmed movement reduces the receivable control balance. Party / AR-AP records the allocation against the invoice/open item. The receipt must not credit revenue again.

If the customer and invoice are known but the customer has not yet specified which invoice to settle, the receipt may be credited to that customer's on-account/unapplied subledger balance, subject to policy. It remains unallocated until an authorized allocation is made.

#### 32.25.4 Pattern B — Partial receipt and residual balance

A receipt may settle only part of one open item. The confirmed movement is posted for the actual amount received; the allocation records only the amount assigned to the invoice. The remaining open balance stays outstanding.

For example, if the invoice receivable is 1,000 and the confirmed receipt is 400:

- Treasury movement and GL posting represent 400 only.
- Party / AR-AP allocates 400 to the invoice.
- The invoice retains 600 outstanding.
- No balancing or revenue entry is invented for the unpaid 600.

Amounts must be compared in the same currency. Cross-currency settlement requires an explicit FX rate, source, effective time, conversion direction, rounding, and realized-difference policy.

#### 32.25.5 Pattern C — One receipt allocated to several invoices; several receipts allocated to one invoice

Allocation is a many-to-many relationship:

- one confirmed receipt/component may settle several eligible open items;
- one open item may be settled by several confirmed receipts/components;
- one receipt may include several components, each with its own confirmation and evidence.

The Treasury movement is recorded once per confirmed movement/component. The allocation ledger may contain multiple allocation rows, but those rows do not create repeated cash/bank debits or repeated revenue recognition.

A receipt that covers invoices for multiple customers is not silently distributed. The payer/debtor distinction, authority to pay on behalf of each debtor, and allocation permissions must be validated and audited.

#### 32.25.6 Pattern D — Customer advance or on-account receipt before an invoice

**Business condition:** Funds are confirmed before an eligible invoice/receivable exists, or the payment is explicitly an advance under the applicable commercial/accounting policy.

Illustrative candidate posting:

| Debit | Credit |
|---|---|
| Confirmed destination account | Customer advances / contract liability / approved customer-credit control |

The credit-side account is a policy-dependent liability/control role; it is not revenue merely because money arrived.

When a later invoice is recognized and creates a receivable, applying the advance may require a reclassification:

| Debit | Credit |
|---|---|
| Customer advances / applicable liability control | Trade receivables — customer control |

The exact open-item representation and journal treatment depend on whether customer advances are maintained as a distinct liability subledger or as a controlled credit balance in the customer subledger. The later application must not create a second cash receipt.

An excess amount remaining after invoice allocation stays as an explicit customer credit/advance or is refunded through a new outbound movement under authorization.

#### 32.25.7 Pattern E — Unidentified payer or unidentified bank credit

**Business condition:** A cash/bank/provider credit is confirmed, but the payer, debtor, or business purpose cannot yet be reliably identified.

Candidate posting:

| Debit | Credit |
|---|---|
| Confirmed cash/bank/provider destination | Unidentified receipts / suspense liability control |

The credit is a temporary classification, not income. Preserve the original bank/cash evidence, import identity, amount, currency, dates, and investigation history.

After identification, a controlled reclassification may move the credit to a customer advance, a customer receivable control, another liability, or an appropriately evidenced income account. That reclassification must not create another cash movement. Suspense balances require aging, ownership, investigation status, and escalation; they must not be cleared by arbitrary journal entries.

#### 32.25.8 Pattern F — Receipt by cheque or other payment instrument

Receipt of a cheque is not equivalent to collection or bank credit.

At instrument acceptance/custody, Treasury records the instrument, payer, drawer, amount, dates, custodian, handoffs, deposit/presentation events, and evidence. The accounting treatment before collection remains policy-dependent:

- **Candidate treatment 1:** reclassify the customer receivable to a cheque/instrument receivable when the applicable acceptance conditions permit provisional settlement.
- **Candidate treatment 2:** retain the customer receivable until collection, while tracking the instrument operationally without treating it as cash.

If the instrument is collected, the candidate movement is:

| Debit | Credit |
|---|---|
| Confirmed bank account | Cheques/instruments receivable |

If a previously recognized provisional settlement is dishonoured, restore the customer receivable through a linked compensating entry, preserving the original instrument and allocation history. If the receivable was never provisionally settled, do not create an unnecessary reinstatement journal.

Cheque-network, endorsement, custody, legal settlement, and Sayad requirements require current authoritative Iranian research before final policy.

#### 32.25.9 Pattern G — Card/POS receipt against an existing receivable

Where a customer pays an already-posted invoice by card and authoritative capture evidence satisfies the approved policy, the candidate posting is:

| Debit | Credit |
|---|---|
| PSP/provider clearing receivable | Trade receivables — customer control |

The capture is not a bank deposit. Later provider settlement is a separate event. For a gross settlement amount with separately evidenced fee deductions, the candidate settlement shape is:

| Debit | Credit |
|---|---|
| Bank account (net amount credited) | PSP/provider clearing receivable (gross amount) |
| Provider fee/commission expense (where applicable) | |
| Other evidenced deductions/withholding receivable or control (where applicable) | |

The amounts must reconcile to the provider's settlement statement and actual bank credit. The precise account treatment of taxes, withholding, fees, chargebacks, and settlement timing remains open. If the sale was already posted directly against PSP clearing in an immediate-sale composite journal under §32.24, do not debit clearing or credit receivables again for the same transaction.

#### 32.25.10 Pattern H — Bank transfer, bank statement credit, and unmatched receipt

A payer's transfer instruction or screenshot is not necessarily authoritative evidence that the organization's bank account was credited.

- Before confirmation, retain a pending/unknown receipt component; do not post a confirmed bank debit/credit.
- Once bank/provider evidence confirms the credit, record the Treasury movement and the appropriate Accounting Event.
- If the bank statement shows a credit whose payer or purpose is unknown, use the unidentified-receipt treatment in §32.25.7.
- Repeated statement imports must resolve to the same bank-line identity and must not create duplicate movements or journals.

Booking date, value date, effective date, and accounting posting date remain separately captured and policy-controlled.

#### 32.25.11 Allocation ownership and command contract

**Recommended proposal:** Party / AR-AP owns the allocation ledger and exposes explicit commands/events to Treasury and Accounting Core.

A candidate AllocateReceipt command contains:

- organization/legal-entity and party identity;
- source receipt and confirmed movement/component IDs;
- one or more target open-item IDs and allocation amounts;
- currency and effective date;
- actor, role, device, authorization evidence, and reason;
- command/idempotency ID and expected versions of source and target records;
- optional correlation/reference to the originating commercial document.

Party / AR-AP validates that:

1. the source receipt component is confirmed and has sufficient unallocated amount;
2. each target open item belongs to the correct organization and eligible party, or has explicit third-party allocation authority;
3. currency and amount rules are satisfied;
4. allocation does not exceed the available receipt amount or eligible open balance, except through a separately authorized on-account/overpayment rule;
5. target items are eligible under period, status, dispute, and policy rules;
6. the command is not a duplicate and the referenced versions remain valid.

The allocation operation must be atomic across all affected open items. Concurrent allocation attempts must lock or otherwise serialize the source's available amount and target open-item balances in a deterministic order, then revalidate under the lock. Outcomes must be explicit: accepted, duplicate, rejected, stale/conflict, or requires review.

Treasury receives the allocation result for operational visibility; Accounting Core receives an Accounting Event only where allocation changes GL classification or control-account balances. No context directly mutates another context's private tables.

#### 32.25.12 Does allocation create a journal entry?

Allocation must not automatically create a journal entry. The accounting effect depends on the original posting classification:

- **Same AR control account:** if the receipt was already credited to the customer's AR control and the allocation only links that credit to one or more invoices within the same control account, allocation is normally a subledger-only relationship change; no second GL journal is required.
- **Advance liability to receivable:** if the receipt was originally credited to a distinct customer-advance liability control, applying it to an invoice may require a reclassification from the advance liability to the AR control, as in §32.25.6.
- **Unidentified receipt to identified customer:** moving a confirmed credit from suspense to customer advance/AR may require a controlled reclassification journal; it does not create another cash movement.
- **Reallocation:** moving an amount between invoices under the same customer/control account may be subledger-only. Moving between parties, entities, currencies, or control accounts may require additional authorization and a GL reclassification.

The final policy must ensure the subledger totals reconcile to their GL control accounts. Allocation and GL posting have separate identities and idempotency scopes.

#### 32.25.13 Unallocation, reversal, refund, and return

- **Unallocation** reverses the settlement relationship, not the original receipt or bank/cash movement. It restores the relevant open-item amount and makes the receipt amount available for controlled reallocation.
- **Reallocation** creates new linked allocation records; it must not overwrite or delete the original allocation history.
- **Bank return/reversal or cheque dishonour** is a new confirmed/authoritative reversal/return movement and may reinstate the receivable or restore an unapplied liability according to the original classification.
- **Customer refund** is a new authorized outbound Payment linked to the original Receipt and relevant commercial credit/refund document. It is not an edit or deletion of the receipt.
- If a refund is made after the original receipt was allocated, the system must first determine whether the allocation is reversed, a customer credit balance is created, or another controlled settlement is required. It must not leave both the invoice settled and the refunded amount silently treated as collected.

All corrections preserve source evidence, original posting, actor, reason, timestamps, and compensating lineage.

#### 32.25.14 Offline, security, evidence, and reconciliation

Offline clients may create receipt drafts and capture locally witnessed physical cash receipts only under an explicit local authorization/custody policy. They must not fabricate bank transfer, POS/PSP capture, cheque collection, or bank-credit confirmation.

Offline allocation may be prepared as a proposal against a known local snapshot. Final acceptance must revalidate source unallocated amount and target open-item balances under authoritative concurrency control, unless a future approved single-writer/offline allocation policy explicitly defines safe local finalization.

Every receipt component and allocation command requires stable client-generated identity and independent idempotency. Synchronization must deduplicate receipt documents, tender components, execution attempts, confirmed movements, statement lines, allocation commands, Accounting Events, and journals separately.

Evidence requirements vary by method: cash custody/count evidence; bank statement or bank-confirmation evidence; cheque instrument and custody/collection evidence; signed/verified provider callback or provider report; and actor/approval evidence for manual classification. Preserve original evidence and its provenance.

Reconciliation remains layered:
1. external bank/provider evidence ↔ Treasury movement;
2. confirmed receipt amount ↔ Party / AR-AP allocation and unapplied balance;
3. Party / AR-AP subledger control totals ↔ Accounting Core GL control accounts.

A successful match at one layer does not imply that the other layers are complete.

#### 32.25.15 Proposed invariants

- A receipt document, tender component, execution attempt, confirmed money movement, allocation, Accounting Event, and journal are distinct facts.
- Payer identity and debtor/customer identity are distinct.
- A receipt is not revenue merely because funds were received.
- A confirmed receipt is recorded once; allocation never creates a second cash/bank movement.
- Allocation does not automatically create a journal; only a genuine control-account reclassification does.
- Partial and unapplied amounts remain explicit and reportable.
- Unknown external outcomes are not treated as confirmed and are not blindly retried.
- A cheque in custody is not cash or bank balance.
- POS capture, provider settlement, and bank credit remain separate.
- Allocations are bounded by eligible open balances and are concurrency-safe.
- Unallocation, return, refund, and correction preserve original history.
- Subledger balances reconcile to their corresponding GL control accounts.
- Offline synchronization cannot silently overwrite or duplicate financial facts.

#### 32.25.16 Decisions still open

1. Final owner of customer open items and allocation: dedicated Party/AR-AP bounded context versus another boundary.
2. Whether customer advances are represented as a distinct liability subledger, a controlled customer credit balance, or both by policy.
3. Exact treatment of unidentified receipts, suspense aging, escalation, and write-off approval.
4. When a received cheque provisionally settles an open item versus remaining operational custody only.
5. Authoritative evidence required for cash, bank transfers, POS capture, PSP settlement, cheque collection, and third-party payments.
6. Whether a receipt may span multiple parties/legal entities and what authorization is required.
7. Allocation locking strategy, command idempotency, stale-version outcomes, and offline finalization limits.
8. When allocation is subledger-only versus requiring a GL reclassification, including advance application and suspense clearance.
9. Treatment of overpayments, short payments, deductions, withholding, fees, and multi-currency receipts.
10. Effective-date, value-date, booking-date, posting-date, and closed-period rules.
11. Refund, bank return, cheque dishonour, chargeback, unallocation, and reallocation accounting policies.
12. Iranian legal, cheque/Sayad, banking, tax, electronic receipt, and evidence-retention requirements requiring authoritative research.
13. First-release scope for manual cash/bank receipt capture, unapplied balances, allocation, and reconciliation.

**Design status:** Proposed. The allocation owner and all posting examples remain unapproved until explicitly reviewed. No item in this section is a finalized legal, tax, or accounting policy.



---

## 32.26. Supplier Payment Posting and Settlement Patterns

**Status:** Proposed architecture only. Journal examples, ownership, recognition gates, and legal treatment are not approved policy.

### 32.26.1 Ownership and boundaries
- **Treasury** owns Payment documents, tender components, approvals/execution attempts, confirmed cash/bank/provider movements, payment instruments and custody evidence, clearing/transit accounts, and operational reconciliation.
- **Party / AR-AP** is the candidate owner of supplier/customer open items, payable balances, supplier advances, payment allocations, unapplied balances, and allocation reversals. This ownership remains open.
- **Purchasing** owns purchase orders, supplier invoices, debit notes, purchase returns, and commercial evidence; it does not own bank execution.
- **Accounting Core** owns recognition eligibility, accounting policy, account mapping, balanced journals, period validation, and GL history.
- Banks/provider adapters supply evidence and status; they do not determine the accounting discharge of a supplier liability.
Cross-context changes use versioned contracts/events; no context directly edits another context's private tables.

### 32.26.2 Distinct facts and lifecycle
Keep separate identities for Payment document, payment component, authorization/approval, execution attempt, confirmed Treasury movement, supplier open item, payment allocation, Accounting Event, journal, and correlation/idempotency keys. A bank instruction or acceptance is not necessarily a completed debit. Unknown execution outcomes must be queried/reconciled before retry; blind retry can pay twice. Partial execution, returns, and unapplied balances remain explicit.

### 32.26.3 Payment against an existing supplier invoice
If a supplier invoice has already been recognized and credited to Trade Payables, a confirmed payment of 600 may produce:
- Dr Trade Payables — supplier control 600
- Cr Cash or Bank 600
The payment must not debit purchase expense or inventory a second time. A pending bank instruction is not confirmed bank movement. If a payment-in-transit account is used, its trigger, clearing, and reversal rules must be explicit.

### 32.26.4 Partial and many-to-many allocation
For a payable of 1,000 and confirmed eligible payment of 400, allocate 400 and leave 600 open. One payment may cover multiple invoices; multiple payments may settle one invoice. Cash/bank movement is recorded once; allocations never create duplicate movement or expense postings. Track instructed, executed, returned, allocated, and unapplied amounts distinctly. Reject allocations beyond eligible funds or remaining payable, subject to separately authorized discounts, withholding, deductions, and tolerances.

### 32.26.5 Over/short payment and settlement differences
Each allocation identifies supplier open item, amount, currency, and settlement basis. Allocations plus unapplied balance must reconcile to eligible funds; fees, withholding, discounts, bank deductions, and FX differences are separate typed components. Short payment does not silently close the residual. Overpayment remains unapplied or becomes supplier advance/credit under explicit policy. Do not hide deductions by falsifying payment or allocation amounts.

### 32.26.6 Supplier advances
For a payment before invoice/payable recognition, candidate entry:
- Dr Supplier advances / prepayments (asset)
- Cr Cash or Bank
When a payable is later recognized, applying the advance may reclassify:
- Dr Trade Payables
- Cr Supplier advances / prepayments
Exact sequence depends on goods/services receipt, invoice/tax evidence, and subledger model. An advance is not automatically expense, inventory, or deductible tax. Support partial/multiple applications, refunds, aging, and impairment while preserving original payment history.

### 32.26.7 Unidentified outgoing bank debit
An unmatched bank debit must not be automatically classified as supplier expense or settlement of a named payable. Use a controlled unidentified-debit/payment-clearing/suspense workflow until evidence identifies beneficiary and purpose. Later classification links to payment, supplier, expense, asset, advance, or other obligation without creating a second bank movement. Ownership, aging, escalation, evidence, and write-off approval remain open.

### 32.26.8 Third-party beneficiary
Preserve separately the creditor/supplier, beneficiary/payee, owner of source funds, initiator/approver, legal/business basis, evidence, and allocation target. A third-party payment settles the supplier payable only when authority and evidence establish that it discharges the debt. Otherwise it may be an advance, related-party/employee receivable, other payable, or exception. Cross-entity payments require explicit intercompany/due-to-due-from treatment.

### 32.26.9 Cheques issued
Track preparation/issue, approval, delivery/handover, presentation, bank clearing/debit, cancellation, expiry, and dishonour as distinct events. Candidate policies: keep payable open until authoritative clearing evidence, or reclassify to issued-cheques/payment-instrument control at an approved trigger and clear that control on bank debit. Define when supplier item is settled and how return reinstates liability. Do not record bank movement both at issue and clearing. Current Iranian cheque/Sayad requirements need authoritative research before implementation.

### 32.26.10 Bank transfers and funds-in-transit
Instruction, screenshot, or submitted request is not final debit proof. Preserve source account, beneficiary, amount/currency, instruction/bank references, status, value date, and statement evidence. For same-entity transfers, candidate legs:
- source debit: Dr Funds-in-transit / Cr Source bank
- destination credit: Dr Destination bank / Cr Funds-in-transit
Keep transit balance until destination leg is confirmed. Partial, delayed, rejected, returned, fee-deducted, and FX transfers need explicit handling. Never fabricate destination credit from source debit alone. Cross-entity transfers are not internal cash transfers.

### 32.26.11 Fees, withholding, and net debit
Illustration only: payable 1,000 settled by bank debit 970 plus separately evidenced bank fee 30:
- Dr Trade Payables 1,000
- Cr Bank 970
- Dr Bank charges expense 30
Actual fee/withholding/discount/deduction treatment depends on evidence and jurisdiction. Each component must be typed and counted once; a bank charge separately imported from statement must not be duplicated inside payment gross-to-net matching.

### 32.26.12 Customer refunds and supplier refunds
A customer refund is a new outbound Payment linked to original Receipt, customer allocation/balance, and credit/refund document—not an edit of the Receipt. Distinguish request, approval, execution attempt, confirmed movement, and settlement of customer credit/open item. Reverse or adjust allocations as required so a refunded amount is not still reported as collected. A supplier refund is a new confirmed incoming movement linked to supplier advance/claim/receivable; it is not automatically sales revenue.

### 32.26.13 Allocation contract and concurrency
A candidate AllocatePayment command carries payment/component, supplier/entity, target payable items, amounts/currencies, effective date, actor/authorization, evidence/reason, expected versions, and idempotency key. Validate method-specific confirmation, unallocated eligible funds, target ownership/open balance, currency/rate, deductions, permissions/approvals, and period rules. Allocation is atomic across affected items. Lock source availability and target balances deterministically, then revalidate. Outcomes: accepted, duplicate, rejected, stale/conflict, or review required.

### 32.26.14 Unallocation, returns, and correction
Unallocation reverses settlement relationship, not original payment or bank movement. Reallocation creates new linked records. Bank return, cheque dishonour, provider reversal, or recall is a new evidenced event and may reinstate payable or restore unapplied funds. Corrections use compensating entries and preserve original instruction, attempt, movement, allocation, evidence, actor, reason, and timestamps. Never delete a financial history record to correct it.

### 32.26.15 Offline, security, and reconciliation
Offline clients may prepare drafts and record locally witnessed cash disbursement only under explicit custody/authorization policy. They cannot certify bank debit, cheque clearing, provider execution, or external beneficiary receipt without authoritative evidence. Offline allocations are proposals until final concurrency, balance, approval, and period validation unless a formally approved single-writer model exists. Idempotency scopes are separate for document, component, approval, attempt, movement, statement line, allocation, reversal, event, and journal. Reconcile: (1) bank/provider/cash evidence ↔ Treasury movement; (2) eligible payment ↔ AP allocation/unapplied amount; (3) AP/advance subledger ↔ GL control totals.

### 32.26.16 Proposed invariants
- Intent, approval, attempt, confirmed movement, allocation, event, and journal are distinct.
- Payment against payable does not recognize purchase/expense twice; advance is not automatically expense or settlement.
- Instruction/handover does not prove bank debit/clearing.
- Movement is recorded once; allocation creates no second movement.
- Partial, unapplied, returned, and disputed amounts remain explicit.
- Creditor and third-party beneficiary identities remain distinct.
- Fees, withholding, discounts, and FX differences are separate components.
- Unidentified debits are not automatically expenses.
- Returns, unallocation, and corrections preserve history.
- Subledger reconciles to GL; offline sync cannot fabricate confirmations or duplicate payments.

### 32.26.17 Decisions still open
1. Final owner of supplier open items, advances, and allocations.
2. Evidence/recognition gates for cash disbursement, bank debit, transfer, and beneficiary receipt.
3. Payment-in-transit policy and unknown-outcome handling.
4. Cheque payable-settlement trigger and current Iranian cheque/Sayad rules.
5. Third-party payment authorization and cross-entity treatment.
6. Advance subledger, aging, application, refund, and impairment.
7. Partial/multiple allocation, overpayment, short payment, and tolerance rules.
8. Fees, withholding, discounts, deductions, and net settlement.
9. Unidentified-debit suspense ownership, aging, and write-off controls.
10. FX rates, value dates, realized/unrealized differences, and rounding.
11. Return, recall, rejected transfer, dishonour, and reversal policy.
12. Offline cash payment, approval, execution, and allocation limits.
13. Evidence retention, approvals, segregation of duties, and audit.
14. First-release scope for manual cash/bank payment, advances, allocation, and reconciliation.

**Design status:** Proposed. Ownership, recognition gates, sample postings, and legal/statutory treatment remain unapproved pending review and authoritative research.


---

## 32.27. Marketplace-as-Intermediary: Store Sales, Commission, Collection, and Settlement

**Status:** Architecture consequences of the explicitly confirmed product model; detailed accounting policy and Iranian statutory treatment remain provisional.

### 32.27.1 Business-model premise and ownership

PinMarket acts as an intermediary marketplace. In the ordinary marketplace sale, the participating store is the seller of the goods; PinMarket facilitates discovery/order placement and may facilitate collection and settlement. PinMarket is not modelled as buying the goods and reselling them as principal.

Ownership boundaries:

- **PinMarket Marketplace / Orders:** owns the marketplace order, its operational lifecycle, buyer-facing marketplace facts, cancellation/return workflow, and platform-side commission/fee facts.
- **Store Accounting:** owns the store's sales accounting document, receivable/payable subledger positions, journals, and general ledger.
- **Treasury:** owns actual collection/payment evidence, cash/bank/provider clearing movements, custody/transit, and reconciliation.
- **Party / AR-AP:** candidate owner of the store's customer/platform receivable and payable open items and their allocations; final module ownership remains open.
- **PinMarket settlement function:** owns calculation and evidence of amounts payable to each store under marketplace settlement rules; it must not write into the store's private ledger.

### 32.27.2 One ledger, multiple sales channels

A store's direct sales and PinMarket-originated sales must be recorded in the same store-owned accounting ledger. Channel/source is structured data, not a separate ledger or a second copy of the sale.

Each marketplace-originated accounting record should preserve, as applicable:

- marketplace order ID and order-line ID;
- store/merchant identity;
- accounting document and journal references;
- event type and event/version identity;
- gross item value, discounts, returns, and taxes as separately typed amounts;
- marketplace commission and other fees;
- customer collection, provider settlement, platform retention/deduction, and seller payout references;
- currency, effective time, recorded time, and evidence references.

The accounting system must be able to report marketplace sales separately while retaining consolidated store totals.

### 32.27.3 Separate economic sale from collection and settlement

The order event is not automatically the revenue-recognition trigger. The integration must distinguish at least:

1. Order accepted / confirmed.
2. Fulfillment or delivery milestone, where relevant to the approved recognition policy.
3. Sale/invoice recognition event.
4. Customer payment collection confirmation.
5. Marketplace/provider settlement calculation.
6. Commission/fee recognition or deduction.
7. Seller payout instruction and execution.
8. Bank credit confirmation to the store.
9. Return, refund, chargeback, cancellation, or settlement adjustment.

Each event must be idempotent and independently traceable. An order, a payment authorization, a captured payment, a provider settlement, and a bank credit are not interchangeable facts.

### 32.27.4 Illustrative accounting pattern

Assume a qualifying store sale of 1,000 monetary units and a marketplace commission of 100. The following is only a conceptual example; tax, discount, shipping, recognition timing, and exact control accounts are omitted.

At the store's approved sale-recognition point, a candidate pattern may be:

- Dr Receivable from PinMarket / marketplace settlement clearing: 1,000
- Cr Sales revenue: 1,000

When the commission becomes chargeable under the contract and policy, a candidate pattern may be:

- Dr Marketplace commission expense: 100
- Cr Payable to PinMarket / settlement deduction: 100

When PinMarket collects 1,000 from the customer on the store's behalf, the collection must reduce the relevant customer/platform receivable and create or increase the amount due from PinMarket to the store, or move the balance through the approved clearing design. It must not create a second sale.

When PinMarket pays the net 900 to the store and the bank credit is confirmed, the store records the corresponding settlement against the receivable/clearing and confirms the bank movement. The 900 payout is not a second revenue event. The 100 commission remains separately identifiable and reconcilable.

The exact account mapping depends on whether the customer owes the store directly, whether PinMarket is the contractual collection agent, and how the settlement contract allocates collection, fees, refunds, and chargebacks. These facts must be represented explicitly rather than hidden in a net payout amount.

### 32.27.5 Required invariants

- Store sales are recognized once, in the store's own ledger, when the approved recognition conditions are met.
- PinMarket commission is not netted invisibly against sales revenue.
- Customer collection, provider settlement, platform settlement, and store bank credit are distinct events.
- A net payout must reconcile to gross sales/collections less explicitly identified commissions, refunds, chargebacks, taxes/withholding, reserves, and other authorized adjustments.
- A payout or bank credit never creates a second sale.
- Marketplace events must be duplicate-safe, version-aware, auditable, and linked to the originating order/line.
- PinMarket must not receive the store's general ledger or unrelated private accounting data as a prerequisite for marketplace operation.
- Returns, cancellations, and chargebacks must preserve original sale and settlement history and create linked reversal/adjustment effects according to policy.

### 32.27.6 Open design and validation items

1. Exact event and recognition trigger for each product/fulfillment type.
2. Contractual debtor: customer, PinMarket, or another settlement counterparty at each lifecycle stage.
3. Whether PinMarket is authorized to collect and hold customer funds on behalf of stores, and the legal characterization of that custody.
4. Commission earning point, invoice/statement mechanism, tax treatment, and whether fees are deducted from payout or separately collected.
5. Treatment of shipping, discounts, vouchers, platform-funded promotions, seller-funded promotions, taxes, withholding, reserves, and penalties.
6. Refund, partial return, chargeback, failed delivery, cancellation, and post-settlement recovery.
7. Seller settlement statement, payout batching, minimum thresholds, timing, and reconciliation identifiers.
8. Iranian legal/tax requirements for seller identity, invoice issuer, electronic invoicing, agency, payment collection, and platform obligations.
9. Whether any exceptional PinMarket product category or commercial arrangement departs from the ordinary intermediary model; such exceptions must be explicit and must not silently change the default model.

**Design status:** Intermediary/store-as-seller is the confirmed product premise. Posting examples and detailed lifecycle/accounting rules are proposals pending contractual, legal, tax, and policy validation.

---

## 32.28. Approved Product Rule: One Ledger, Channel-Distinguished Sales

**Status:** The following product rule is explicitly approved. Detailed data model, posting policy, and report calculations remain design work.

- Direct/in-store sales and PinMarket-originated sales are recorded in one accounting ledger owned by the store.
- Each sale carries a structured sales-channel/source dimension; at minimum, direct/in-store and PinMarket channels are distinguishable.
- Channel-specific reports and consolidated cross-channel reports are both required.
- Channel is not a separate ledger, account hierarchy, or reason to post the same economic sale twice.
- Marketplace commission, collection, and settlement remain separately identifiable financial facts; they do not change the one-ledger rule.
- The model should allow additional external/online channels without redesigning the ledger.

This rule concerns the store's accounting organization. It does not mean PinMarket receives a copy of the store's general ledger.


---

## 32.29. Sales Documents and Channel Attribution Model (Proposal; 2026-11-25)

**Status:** Conceptual architecture proposal. It refines the agreed one-store-ledger/channel-reporting requirement and the confirmed marketplace-as-intermediary premise. It does not approve a final schema, statutory invoice format, revenue-recognition policy, tax treatment, or module implementation.

### 32.29.1 Purpose and ownership

The Sales domain owns the store's commercial sales documents and their immutable transaction-time content. Accounting Core owns posting eligibility, accounting policy, journal creation, and general-ledger history. Treasury owns receipts, payment execution/evidence, money movements, and reconciliation. Party / AR-AP remains the candidate owner of customer open items and allocations pending the ownership decision. Inventory owns physical stock movements, reservations, and fulfillment stock facts.

For marketplace-originated activity:
- PinMarket `orders` owns the marketplace order and its operational lifecycle.
- Store Accounting Sales owns the store's accounting sales document (for example, invoice or credit note) and its source links.
- The accounting application is not a second marketplace order-management interface.
- A marketplace order or event may be evidence/input for a sales document; it is not automatically that document and does not by itself settle the recognition point.

For direct sales, the store's Sales domain can originate its own sales document without requiring PinMarket.

### 32.29.2 Distinct records and concepts

Keep these concepts separate even if a simple cash sale creates them in one user interaction:
1. **Sales document:** commercial/accounting source document such as invoice or credit note.
2. **Sales document line:** immutable transaction-time description and amounts for a sold item/service.
3. **Origin/source reference:** link to an internal order, marketplace order/line/event, POS transaction, or other external source.
4. **Fulfillment evidence:** delivery, handover, service completion, or other fulfillment facts owned by the relevant operational context.
5. **Receipt/payment:** customer tender and confirmed money movement, owned by Treasury.
6. **Accounting Event and journal:** recognition and ledger effects owned by Accounting Core.
7. **Return disposition:** physical inspection, restocking, quarantine, or disposal owned by Inventory; commercial credit and refund remain distinct Sales/Treasury effects.

A quotation or sales order may be useful in the standalone Sales workflow, but it must not be conflated with an issued invoice or with a PinMarket marketplace order. The exact first-release scope of quotations and internal sales orders remains open.

### 32.29.3 Candidate document model

A conceptual `SalesDocument` header may carry:
- immutable document identity and tenant/legal-entity/store ownership;
- branch or issuing location, where applicable;
- document type (candidate: invoice, credit note, debit/adjustment document where legally supported);
- document number/series and issue date/time;
- customer/recipient identity snapshot and linked Party identity where known;
- document currency and any required exchange-rate evidence;
- sales channel reference and a transaction-time channel label/code snapshot;
- document origin/source classification and references;
- commercial status (for example Draft, Issued, Cancelled/Void where legally permitted, Superseded);
- totals and typed component summaries (gross lines, discounts, taxable bases, taxes, charges, and payable total);
- creator/issuer, authorization, reason, and evidence references;
- created/recorded timestamps and version/audit metadata.

A conceptual `SalesDocumentLine` may preserve:
- optional product/service master reference (not as a substitute for the snapshot);
- SKU/code and product/service description snapshot;
- quantity, unit identity/name snapshot, and unit conversion basis where relevant;
- unit price and line currency;
- line-level discount and its reason/type;
- tax category, rate, taxable base, tax amount, and exemption/relief evidence as applicable;
- line gross/net totals and rounding basis;
- optional original-invoice line reference for a credit/return document;
- source order-line/reference where the line came from an external or internal order.

This is a conceptual field inventory, not a final relational schema. Avoid copying mutable catalog/customer data as the only historical evidence. Master references support navigation; snapshots preserve what the issued document actually said.

### 32.29.4 Immutable snapshots and correction

Before issue, a draft may be edited under permission and audit rules. Once issued/financially finalized, the document's transaction-time identity, line descriptions, quantities, prices, discounts, tax evidence, and totals must not silently change because a product, customer, unit, price list, or tax configuration later changes.

A correction should use a linked credit note, permitted cancellation/void process, replacement document, or other authorized adjustment that preserves the original and the reason/evidence. Whether a particular document may legally be cancelled, amended, or superseded depends on Iranian statutory requirements and must be researched.

Snapshots should be sufficient to reproduce the historical document and explain its calculations. The exact snapshot scope, retention, signing, numbering, and e-invoice payload are open until statutory research is complete.

### 32.29.5 Channel and source attribution

The approved product rule requires one store-owned ledger with structured channel attribution and both channel-specific and consolidated reporting.

Candidate model:
- A controlled `SalesChannel` reference has a stable code, display name, channel family/type, active/configuration status, and applicable organization scope.
- A sales document records its channel at the document level in the ordinary case. Initial required distinctions are direct/in-store and PinMarket.
- The issued document preserves a stable channel code and display snapshot so later renaming/deactivation does not rewrite historical reporting.
- Source provenance is separate from channel: it identifies the originating system/object and its external IDs.
- An origin reference can preserve source system, source object type, external order ID, external line ID, external event ID/version, and correlation/idempotency identity.
- Campaign, referral, device, terminal, salesperson, branch, and other attribution metadata may be optional dimensions; do not make them mandatory before a demonstrated reporting need.

Do not use free-text labels as the authoritative channel identity. Do not infer channel from payment method, fulfillment provider, customer type, or the fact that an online payment occurred.

A document-level channel is the simplest candidate. Whether mixed-channel source lines may be consolidated into one invoice, or whether each document must have one channel with line-level provenance only, remains an explicit design decision. The system must not silently misattribute a mixed-source document.

### 32.29.6 Channel is not tender, fulfillment, or recognition

Keep at least these dimensions distinct:
- **Sales channel:** where/how the commercial sale originated (direct/in-store, PinMarket, and future channels).
- **Payment/tender method:** cash, card/POS, bank transfer, cheque, wallet, cash-on-delivery, provider, or mixed tender.
- **Fulfillment method/status:** pickup, store delivery, third-party carrier, marketplace logistics, service completion, partial delivery, and returns.
- **Recognition status/date:** whether and when the sale qualifies for accounting recognition under approved policy.
- **Settlement route/counterparty:** customer, payment provider, PinMarket, bank, or other party involved in collection and settlement.

A PinMarket-originated sale paid by cash on delivery remains a PinMarket-channel sale. A direct in-store sale paid by card remains a direct/in-store sale. A sales document may have multiple tender components; this does not create multiple sales documents or duplicate revenue.

### 32.29.7 Lifecycle and posting separation

Candidate commercial document lifecycle:
- Draft → Validated → Issued (or another legally approved final state).
- A legally permitted cancellation/void, credit note, or superseding document creates an explicit linked history; issued records are not physically deleted.
- Rejected or failed issuance attempts remain distinguishable from issued documents.

Accounting posting is a separate state/process, not a synonym for document issuance:
- Not eligible / deferred / eligible for posting;
- posted;
- rejected for policy/validation;
- corrected or reversed through linked accounting events/journals.

Fulfillment, receipt, provider capture, settlement, commission deduction, seller payout, and bank credit each have their own lifecycle and evidence. A single UI action may coordinate several commands, but their identities, outcomes, and failure handling remain separate.

The exact point at which each sale type becomes recognizable is policy-dependent. Order acceptance, invoice creation, delivery, service completion, and payment capture must not be treated as universally interchangeable recognition triggers.

### 32.29.8 Returns, credit notes, and refunds

A customer return can involve several independently owned effects:
1. Sales validates commercial return entitlement and issues the appropriate credit/adjustment document linked to the original invoice/line.
2. Inventory records physical receipt, inspection, restock/quarantine/disposal, and any stock movement.
3. Treasury records an actual refund/payment movement if money is returned, or preserves an amount due/unapplied credit if not yet refunded.
4. Accounting Core posts the approved reversal/adjustment effects under policy.

A credit note is not proof that goods physically returned; a physical return is not proof that money was refunded. Partial returns and partial credits must identify the affected original lines/quantities/amounts. Marketplace-originated returns additionally retain PinMarket order/line/return references and settlement/chargeback links.

### 32.29.9 Ingestion, idempotency, and Offline-First

For marketplace and other external sources, use a controlled inbox/adapter boundary:
- validate tenant/store authorization and source ownership;
- retain source system, event/object IDs, schema version, event time, received time, and payload fingerprint;
- deduplicate using a defined source identity and idempotency scope;
- preserve event ordering/version and detect stale, conflicting, or corrected events;
- map external facts into Sales documents only under the approved recognition/document-creation contract;
- retain correlation from source order/line/event through Sales document/line, Accounting Event, journal, Treasury movement, and settlement record;
- quarantine invalid or ambiguous payloads for review rather than guessing.

The same external order/event replay must not create a second invoice or second revenue posting. A corrected external event must create a traceable correction/revision path rather than overwrite an issued document.

For offline direct sales, the local device may create a locally unique draft/document identity and durable outbox record. On synchronization, server-side validation must preserve idempotency, document-numbering rules, authorization, period constraints, and conflict handling. Offline capture must not fabricate external marketplace, bank, PSP, or delivery confirmations.

### 32.29.10 Reporting implications

At minimum, the model should support:
- gross sales by channel and consolidated;
- discounts and promotional reductions, with funding/ownership distinguishable where relevant;
- returns and credit notes;
- net sales under a clearly defined formula;
- tax bases and tax amounts by applicable treatment;
- marketplace commissions and other fees separately from sales;
- collection, settlement, deductions, refunds, chargebacks, reserves, and net seller proceeds;
- outstanding customer/platform receivables and settlement balances;
- drill-down from report totals to document/line, source order/line/event, receipt/movement, and journal.

Revenue, cash collected, provider settlement, seller payout, and bank credit must not be presented as one interchangeable sales metric. Channel profitability requires explicit allocation rules for commissions, promotions, delivery, payment fees, returns, and shared overhead; it is not solved merely by adding a channel field.

### 32.29.11 Proposed invariants

- One economic sale is represented once in the store's sales/ledger flow.
- Direct and PinMarket sales share the store's ledger; channel remains queryable.
- Sales channel, tender method, fulfillment, recognition, and settlement route are separate dimensions.
- An issued document's historical snapshots do not change with master-data edits.
- Credit notes and corrections link to original documents/lines and preserve history.
- Physical return, commercial credit, refund movement, and accounting reversal are distinct.
- External source references and event identities are retained and duplicate-safe.
- PinMarket order lifecycle remains owned by PinMarket `orders`; Accounting Sales does not become a second order manager.
- Treasury movement and payout do not create a second sale or revenue posting.
- Every report figure can be traced to its underlying documents and source evidence.

### 32.29.12 Decisions and validation still open

See OPEN_DECISIONS.md §29 for the unresolved choices, including document taxonomy/numbering, mixed-channel invoices, source identity and event contracts, recognition gates, snapshot/legal requirements, return/refund ownership, reporting formulas, offline numbering, and Iran-specific invoice/tax rules.

**Design status:** Proposed conceptual model. It is not an approved schema, implementation plan, statutory invoice specification, or final accounting policy.


---

## 32.30. End-to-End Sales Lifecycle: Direct and PinMarket Channels (Proposal; 2026-11-25)

**Status:** Integrated lifecycle proposal built on the approved one-store-ledger rule and confirmed intermediary/store-as-seller model. It is not a finalized recognition policy, posting matrix, Iranian legal/tax interpretation, or implementation specification.

### 32.30.1 Objective and common lifecycle

Both direct/in-store sales and PinMarket-originated sales must converge on the same store-owned Sales and Accounting contracts. Channel changes source ownership and evidence, not the accounting ledger or the identity of the economic sale.

Common conceptual flow:

1. **Commercial initiation:** customer request/order is created in the channel that owns it.
2. **Acceptance and validation:** seller, items, prices, customer, branch, availability, and commercial conditions are validated by their owning contexts.
3. **Fulfillment:** goods are handed over/delivered or service is completed; partial fulfillment and failure remain explicit.
4. **Sales document:** the store's Sales domain creates/validates/issues the relevant invoice or other legally appropriate document and preserves transaction-time snapshots.
5. **Recognition eligibility:** Accounting Core evaluates the applicable policy and evidence to decide whether, when, and for what amount an Accounting Event may be posted.
6. **Collection:** Treasury records tender instructions, attempts, and confirmed cash/bank/provider movements. Collection may happen before, at, or after recognition.
7. **Settlement:** provider/marketplace/bank settlement and deductions are separately evidenced and reconciled.
8. **Returns/corrections:** Sales commercial credit, Inventory physical disposition, Treasury refund/return movement, and Accounting reversal/adjustment are linked but distinct.
9. **Reporting and reconciliation:** reports distinguish commercial sales, recognized revenue, tax, cash collected, unsettled receivables, fees, refunds, and net proceeds.

The steps are not a universal strict sequence. For example, a cash receipt may occur before the invoice, delivery may be partial, or a legally required invoice may be issued at a particular statutory point. The system must preserve actual event times and dependencies rather than force every transaction through one simplistic status field.

### 32.30.2 Direct/in-store path

Candidate direct-sale sequence:

1. A store employee or authorized POS creates a local/direct sale or internal sales order. This is owned by the store's Sales/POS workflow, not PinMarket `orders`.
2. Sales validates customer/recipient data as required, item snapshots, price/discount authorization, branch, currency, and tax configuration.
3. Inventory supplies availability/reservation and fulfillment facts through its contract. Sales/POS must not directly edit Inventory balances.
4. Goods are handed over/delivered or service is completed, with partial quantities and exceptions recorded by the responsible context.
5. Sales issues the invoice/credit document according to the approved document and statutory workflow. The invoice is not silently rewritten after issue.
6. Accounting Core evaluates the relevant recognition policy and evidence. It may accept and post, defer, or reject the event; invoice issuance alone is not universally assumed to recognize revenue.
7. Treasury records each tender component (cash, card/POS, bank transfer, cheque, wallet, or mixed tender) and its execution/confirmation evidence. One receipt may cover one or more eligible documents; an invoice may be paid in multiple receipts.
8. Treasury-to-Party/AR-AP allocation settles the relevant open item under the approved allocation contract. Allocation does not record a second cash movement or revenue.
9. Inventory separately records cost/stock effects under its valuation policy and sends the relevant accounting event/contract to Accounting Core. Sales does not directly post stock quantities or COGS.
10. Sales, Treasury, Inventory, and Accounting provide linked drill-down references for reconciliation and reporting.

For a genuinely immediate cash sale, the system may later support a coordinated workflow that creates the commercial document, confirms the cash receipt, and posts the permitted accounting effects atomically or through a recoverable orchestration. This is a candidate optimization, not permission to collapse document, receipt, movement, and journal identities.

### 32.30.3 PinMarket-originated path

Candidate marketplace sequence:

1. Buyer creates an order in PinMarket. PinMarket `orders` owns acceptance, order lines, seller/store association, operational status, and buyer-facing lifecycle.
2. PinMarket sends only the store-scoped facts required by the store's accounting integration contract. The event envelope identifies source system, order, order line, event type/version, store, currency, effective/recorded times, and idempotency/correlation identity.
3. The accounting integration validates store linkage, authorization/consent, schema version, event authenticity, duplicate/replay status, and source ownership. Invalid or ambiguous events are quarantined; they are not guessed into invoices.
4. The store's Sales domain creates or updates a **pre-issuance commercial record/draft** only when the agreed contract says the received marketplace facts are sufficient. The record retains external order/line/event references. It does not assume the order is already a recognized sale.
5. PinMarket continues to own fulfillment/order state. Relevant fulfillment milestones, cancellations, failed delivery, partial delivery, and return facts are delivered as distinct versioned events.
6. Sales issues the store's legally appropriate document at the approved trigger and under the seller/issuer rules established by contract and Iranian statutory research. PinMarket's order is not copied as a second operational order-management aggregate.
7. Accounting Core evaluates the store's sale-recognition event using the approved evidence/policy. Recognition may depend on delivery, acceptance, service completion, or another rule; order acceptance or customer payment capture alone is not a universal trigger.
8. Customer collection may be performed by the store, PinMarket, or a payment provider according to the actual contract. Treasury records the confirmed collection and the correct counterparty/clearing relationship; a PinMarket collection is not automatically PinMarket revenue.
9. PinMarket calculates seller settlement from separately identified gross amounts, commissions, fees, refunds, chargebacks, reserves, tax/withholding, and authorized adjustments. The settlement statement is evidence/input for reconciliation, not a replacement for the store's source sales documents.
10. Seller payout instruction, payout execution, and the store's bank credit are distinct events. Treasury confirms the store-side movement only with appropriate evidence; an announced or calculated payout is not proof of bank credit.
11. The store's Sales/Accounting records link back to marketplace order/line/event and settlement references. The private general ledger remains in the store's accounting boundary and is not copied to PinMarket.

The marketplace integration must remain optional for standalone accounting customers. Direct sales and manual cash/bank workflows must remain useful without a live PinMarket, bank, or PSP connection.

### 32.30.4 Responsibility and contract matrix

| Fact or operation | Primary owner | Accounting-side responsibility |
|---|---|---|
| Marketplace order and operational status | PinMarket `orders` | Consume permitted source facts; do not manage the order |
| Direct store sale initiation | Store Sales/POS | Create store-owned commercial source record |
| Product and customer master data | Their owning domains | Use references plus transaction-time snapshots |
| Stock availability, reservation, movement | Inventory | Consume contract/events; never mutate Inventory tables |
| Sales invoice/credit note | Store Sales | Preserve immutable document and line history |
| Recognition eligibility and journal | Accounting Core | Validate policy/evidence, dates, periods, balanced posting |
| Cash/bank/provider movement | Treasury | Record confirmed movement and evidence |
| Customer/platform open items and allocations | Party / AR-AP (candidate; owner open) | Link receipt/payment to eligible open items |
| Marketplace commission and seller settlement calculation | PinMarket settlement function under marketplace contract | Import statement/fee facts and reconcile; do not treat net payout as gross sale |
| Seller bank-credit confirmation | Store Treasury / bank evidence | Record only when supported by authoritative evidence |
| Physical customer return | Inventory | Record receipt/inspection/disposition |
| Commercial credit/return document | Store Sales | Link credit to original invoice/line |
| Refund execution | Treasury | Record actual outbound movement separately |
| Ledger posting/correction | Accounting Core | Post approved event once; preserve reversal lineage |

All cross-context interaction must use versioned commands/events or published read contracts. No module directly edits another module's private tables.

### 32.30.5 Recognition and money-flow gates

Keep at least these independent milestones and timestamps:
- order created/accepted;
- fulfillment started/completed or handed over;
- invoice/document issued;
- recognition condition met and effective date;
- Accounting Event accepted/deferred/rejected;
- payment authorized/instructed;
- payment captured/executed/confirmed;
- provider/marketplace settlement calculated/confirmed;
- commission/fee earned, invoiced, deducted, or paid;
- seller payout instructed/executed;
- store bank credit confirmed;
- return/credit/refund/chargeback and any later recovery.

Occurred/effective time, source time, received/recorded time, value date, allocation-effective time, and posting date must not be collapsed into one timestamp. The precedence and closed-period behavior remain policy decisions.

Candidate recognition outcomes:
- **Accepted and posted:** evidence and policy gates pass; balanced journal is committed atomically with its posting identity.
- **Accepted but deferred:** source fact is valid, but recognition date, evidence, period, or dependency is not yet satisfied.
- **Rejected:** invalid source, unauthorized store linkage, impossible transition, or policy violation.
- **Duplicate:** same source event/idempotency identity already processed; return the original outcome/reference.
- **Conflict/review:** stale version, inconsistent correction, missing predecessor, ambiguous fulfillment, or reconciliation discrepancy requires controlled resolution.

A deferred event must be safely reevaluable without creating a second sale. A rejected or quarantined event must not create a partial journal. A posted event must not be edited in place.

### 32.30.6 Gross-to-net marketplace reconciliation

For each settlement batch and store, preserve a typed bridge rather than one opaque net amount. Candidate components include:
- eligible gross seller sales;
- seller-funded discounts/promotions;
- platform-funded discounts/promotions;
- returns and credit notes;
- tax and withholding components;
- marketplace commission and other fees;
- payment-provider fees;
- chargebacks and dispute adjustments;
- reserves/holds/releases;
- prior-period corrections or recoveries;
- net amount payable;
- payout instruction, execution reference, and bank-credit evidence.

Each component must have an owner, source reference, currency, sign/direction, effective date, and idempotency identity. The exact contractual definitions and accounting/tax treatment remain open. A settlement statement must reconcile to source order/line events and store documents; a net amount must never be used to conceal missing gross or deduction components.

### 32.30.7 Cancellation, partial fulfillment, return, and failure scenarios

- **Cancellation before issue/recognition:** update or close the pre-issuance commercial record under Sales rules; preserve the marketplace cancellation event and do not create revenue solely from the cancelled order.
- **Cancellation after an issued document or posted recognition:** do not delete the invoice/journal. Create the legally permitted credit/cancellation/correction document and linked accounting reversal/adjustment.
- **Partial fulfillment:** retain fulfilled and unfulfilled quantities by source line. Recognition and invoicing may be partial only where approved policy and statutory rules allow; remaining quantities stay explicitly open.
- **Failed delivery / customer refusal:** distinguish delivery attempt, failure evidence, order cancellation/return, issued document status, payment capture, and any refund. Do not infer a completed sale from dispatch alone.
- **Partial return:** credit only eligible returned quantities/amounts, link to original lines, and separately record physical stock disposition and any refund or settlement recovery.
- **Refund before/after marketplace payout:** record the commercial credit and actual refund movement once; if PinMarket recovers funds from a future payout, record that recovery as a separate settlement component rather than a second refund.
- **Chargeback:** preserve notice, provisional debit/hold, dispute, final outcome, and any recovery as separate facts. Do not treat a dispute notice as final loss without policy/evidence.
- **Payment captured but sale not recognized:** retain the confirmed receipt/clearing or advance/unapplied balance according to policy; do not force revenue recognition merely to balance the payment.
- **Sale recognized but payment pending:** retain the relevant receivable/open item or platform settlement claim; do not fabricate cash receipt.
- **Unknown provider/payout outcome:** query/reconcile before retry. Do not blindly repeat a capture or payout instruction.
- **Duplicate/out-of-order source event:** deduplicate by source identity, buffer/review missing predecessor versions, and never let a stale event overwrite a newer state.
- **Settlement discrepancy:** preserve statement, source lines, movement evidence, and unmatched difference as a reviewable exception; do not force-match by changing original sale amounts.

### 32.30.8 End-to-end idempotency, atomicity, and traceability

Use separate identities and uniqueness scopes for:
- channel order and order line;
- source event and source event version;
- ingestion attempt and payload fingerprint;
- Sales document and document line;
- Accounting Event and posting/journal;
- receipt/payment and tender component;
- Treasury movement and provider/bank statement line;
- settlement batch and settlement component;
- allocation, credit/return, refund, chargeback, and correction.

The same marketplace order may legitimately produce many distinct events (acceptance, fulfillment, invoice eligibility, capture, settlement, return); therefore order ID alone is not a sufficient deduplication key for every event. Conversely, retries of the same event must not create duplicate documents, movements, or journals.

A practical traceability chain should allow navigation in both directions:
source order/line/event ↔ Sales document/line ↔ recognition Accounting Event/journal ↔ receipt/tender/movement ↔ settlement component/payout/bank evidence ↔ credit/return/refund/correction.

Where a multi-context transaction cannot be one database transaction, use durable inbox/outbox, idempotent consumers, explicit processing states, retry with bounded policy, and reconciliation. Never claim global atomicity across independent systems merely because one UI action initiated the workflow.

### 32.30.9 Reporting and reconciliation views

Provide distinct measures rather than a single ambiguous "sales" total:
- commercial sales documents issued;
- fulfilled/delivered quantities and value;
- recognized revenue by effective/posting period;
- gross sales, discounts, returns, and net sales by channel;
- taxes by applicable basis;
- cash/card/bank/provider collection by tender;
- receivables and unapplied customer receipts;
- marketplace gross collection, commissions/fees, holds, refunds/chargebacks, and seller settlement payable;
- payout executed versus bank credit confirmed;
- inventory cost/COGS under Inventory valuation policy;
- channel contribution/profitability only after explicit cost-allocation rules.

Reconciliation should be layered:
1. **Commercial:** channel order/line ↔ store Sales document/line and fulfillment.
2. **Recognition:** eligible Sales/fulfillment evidence ↔ Accounting Events and journals.
3. **Collection:** receipt/tender ↔ Treasury movement ↔ provider/bank evidence.
4. **Marketplace settlement:** source gross and typed deductions ↔ settlement statement ↔ seller payout ↔ store bank credit.
5. **Inventory valuation:** physical/valuation events ↔ inventory subledger ↔ accounting control totals.

Each mismatch must have a visible status, owner, age, evidence, and resolution history.

### 32.30.10 Proposed end-to-end invariants

- Direct and PinMarket sales converge on one store-owned ledger and the same Accounting Core posting controls.
- PinMarket `orders` remains the owner of marketplace order lifecycle; Accounting Sales owns only store accounting documents.
- One economic sale is recognized at most once, regardless of channel, tender count, retries, or settlement batches.
- Invoice issuance, fulfillment, revenue recognition, collection, provider settlement, commission, payout, and bank credit are distinct facts.
- Marketplace collection and net seller payout do not convert the platform into the seller or make the gross sale platform revenue under the confirmed ordinary intermediary model.
- Commission/fees and all gross-to-net adjustments remain explicit and reconcilable.
- Credit, physical return, refund movement, chargeback, and journal reversal are separate linked effects.
- A source event retry or replay cannot duplicate a document, movement, allocation, or journal.
- Original documents and posted journals remain immutable; correction is linked and auditable.
- Offline operation may capture permitted local/direct facts but cannot fabricate external confirmations.
- Every reported amount is traceable to its source document, event, evidence, and accounting effect.

### 32.30.11 Open decisions and next validation

See OPEN_DECISIONS.md §30. Critical unresolved matters include recognition gates by product/fulfillment type; legal invoice issuer and timing; marketplace collection authority and debtor identity; commission and tax treatment; Party/AR-AP ownership; settlement component contracts; cancellation/return/refund timing; closed-period corrections; and the exact first-release workflow.

**Design status:** Integrated end-to-end proposal. It does not approve exact journal entries, legal/tax interpretations, final state machines, or technical deployment topology.


---

## 32.31. Sales, Treasury, Party/AR-AP, and Accounting Core Ownership Contracts (Proposal; 2026-11-25)

**Status:** Proposed domain ownership and integration contract. It consolidates prior Sales/Treasury posting patterns and marketplace intermediary requirements. Party/AR-AP ownership is a recommended direction, not an approved product decision or final schema.

### 32.31.1 Core ownership rule

The four domains own different facts:
- **Sales owns the commercial obligation/document:** what the store sold, to whom (as commercially identified), under which terms, and what issued invoice/credit document evidences it.
- **Treasury owns the money movement and payment evidence:** what was instructed, attempted, executed, confirmed, returned, deposited, or reconciled, and through which cash/bank/provider/instrument account.
- **Party / AR-AP owns open-item relationships and settlement allocation:** who owes whom, what amount remains open, which advance/unapplied balance exists, and how a confirmed receipt/payment is allocated or reversed against obligations.
- **Accounting Core owns recognition and the general ledger:** whether an event may be posted, which policy and accounts apply, period/date validation, balanced journal creation, and immutable GL history.

A domain may expose commands or read models to another domain, but it must not directly mutate the other's private tables. Shared identity references do not imply shared ownership.

### 32.31.2 Sales boundary

Sales owns:
- sales invoices, credit notes, and other approved commercial sales documents;
- document/line snapshots, prices, discounts, commercial totals, customer-facing terms, and original-document links;
- document issue/correction lifecycle and authorization evidence;
- channel/source attribution and marketplace order/line references;
- commercial return entitlement and credit-document decision.

Sales does not own:
- confirmed cash/bank/provider movement or payment instrument custody;
- customer/platform open-item balances and receipt allocation (candidate Party/AR-AP owner);
- general-ledger journals or posting policy;
- physical stock balance, reservation, inspection, or valuation;
- PinMarket marketplace order lifecycle.

An issued invoice is evidence of a commercial document, not a cash movement and not automatically proof that the related open item is settled. A credit note changes the commercial claim according to policy; it does not prove a refund was executed.

### 32.31.3 Treasury boundary

Treasury owns:
- cash, bank, payment-provider, wallet/clearing, and instrument accounts used to track money custody/movement;
- receipt and payment operational records, tender components, instructions, attempts, approvals, and execution outcomes;
- confirmed incoming/outgoing movements and supporting bank/provider/cash evidence;
- transfers, deposits, cheque custody/presentation/collection/return facts, settlement statements, fees evidenced by providers, and operational reconciliation;
- payment/refund execution and the movement-side reversal/return facts.

Treasury does not own:
- commercial sales/purchase documents;
- the underlying customer/supplier/platform open-item subledger;
- allocation of one receipt/payment to one or more open items as the authoritative owner (candidate Party/AR-AP);
- accounting recognition rules or GL posting.

A receipt record can exist before it is allocated. An allocation cannot fabricate a movement. A payment instruction or pending provider response is not a confirmed movement. Treasury must expose explicit states and evidence, including unknown outcome where a timeout makes execution uncertain.

### 32.31.4 Party / AR-AP boundary — recommended ownership

Recommended scope for a dedicated Party / AR-AP domain:
- party relationship references relevant to receivables/payables, while public identity/master ownership remains with the identity/party master domain;
- customer, supplier, employee, platform, payment provider, and other counterparty subledger accounts as applicable;
- open items generated by approved source documents/events;
- debit/credit balance, due dates, installments, aging, disputes, advances, deposits, unapplied receipts/payments, and settlement claims;
- allocation and unallocation of confirmed Treasury movements or credit documents against open items;
- many-to-many and partial allocations, residual balances, write-off proposals, and controlled adjustments;
- links to originating Sales, Purchasing, Treasury, marketplace settlement, and Accounting Core references.

Party / AR-AP does not own:
- the invoice or credit note itself;
- actual cash/bank movement or provider execution;
- account mapping, recognition policy, journal creation, or GL history;
- PinMarket's platform-side ledger or the private ledgers of other stores.

This domain should own the operational subledger state, not create a competing general ledger. Its balances must reconcile to the corresponding Accounting Core control accounts through defined posting events and reconciliation reports.

The exact treatment of customer balances versus platform settlement claims, supplier payables, and third-party collections must be modeled as typed party/open-item relationships. Do not assume every amount due from a customer, PSP, or PinMarket is the same receivable type.

### 32.31.5 Accounting Core boundary

Accounting Core owns:
- posting eligibility and policy evaluation;
- event-to-account mapping and control-account rules;
- journal entry construction, balancing, period validation, and posting;
- journal immutability, reversals, corrections, audit trail, and close controls;
- subledger-to-GL reconciliation contracts and control totals.

Accounting Core does not own the source commercial or operational facts. It consumes approved events and references from Sales, Treasury, Party/AR-AP, Inventory, Purchasing, and marketplace integration. It must reject, defer, or quarantine incomplete/unauthorized inputs rather than invent missing evidence.

Subledgers may calculate operational balances, but GL balances remain the authoritative accounting-book totals. A subledger balance is not an independent second general ledger.

### 32.31.6 Marketplace intermediary: who owes whom?

Do not collapse the following relationships into one generic "customer balance":

**Case A — Customer owes the store and pays the store directly**
- Sales creates the store's commercial document.
- Party/AR-AP creates/maintains the customer's open item when the approved recognition/document policy requires it.
- Treasury confirms the customer's payment.
- Party/AR-AP allocates the confirmed receipt to the customer open item.
- Accounting Core posts the sale/receivable and receipt effects under the approved policy.

**Case B — PinMarket collects from the customer as the store's collection agent**
- Sales still records the store's sale, subject to document and recognition rules.
- The actual legal debtor/claim holder and moment of discharge must follow the marketplace contract and applicable law. If the customer's payment discharges the customer obligation and creates a claim against PinMarket, Party/AR-AP must represent the resulting platform settlement receivable/claim as a distinct open item or controlled reclassification.
- Treasury records collection/clearing evidence and the actual counterparty/account through which funds are held or processed.
- PinMarket's amount due to the store remains distinguishable from the customer's original obligation; the system must not leave both balances open for the same economic amount unless they represent genuinely distinct legal claims.
- Commission and other fees are separately evidenced and settled; net payout does not rewrite gross sales.

**Case C — PSP/acquirer holds or settles the funds**
- Determine the contractual debtor and claim holder. A PSP clearing receivable, customer receivable, and PinMarket settlement receivable are not interchangeable labels.
- Treasury owns capture/settlement/bank evidence; Party/AR-AP owns the open-item relationship to the counterparty; Accounting Core owns any reclassification/posting.
- Do not assume that payment authorization, capture, PSP settlement, PinMarket settlement, and bank credit occur simultaneously.

**Case D — PinMarket pays the store after deductions**
- Import a typed settlement statement with gross eligible sales, credits/returns, commission, other fees, reserves, chargebacks, tax/withholding, prior-period adjustments, and net payable.
- Party/AR-AP allocates the confirmed settlement/payout against the appropriate platform receivable/payable open items.
- Treasury confirms actual payout and bank credit separately.
- Accounting Core posts the approved settlement and fee events once.
- Any unexplained difference remains a reconciliation exception, not an arbitrary expense or reduction of revenue.

These are conceptual patterns only. The contract may produce a different debtor/creditor chain; Iranian law and actual payment/agency contracts must be validated before selecting the production accounting treatment.

### 32.31.7 Allocation contract between Treasury and Party/AR-AP

Proposed command boundary:
1. Treasury confirms a receipt/payment movement and publishes a stable movement identity, amount, currency, direction, counterparty, value/effective date, account, and evidence status.
2. Party/AR-AP accepts an allocation command referencing that confirmed movement and one or more eligible open items.
3. Party/AR-AP validates tenant, party/counterparty, currency, direction, remaining amount, due/open status, authorization, and concurrency under deterministic locks.
4. Party/AR-AP commits allocation records and resulting subledger balances atomically and idempotently.
5. Accounting Core receives the resulting posting-relevant allocation/reclassification event only when policy requires a GL effect.
6. Treasury does not update open-item balances directly; Party/AR-AP does not mark a bank movement confirmed.
7. Unallocation/reallocation is a new linked command preserving the original allocation and reason; it is not a destructive edit.

For same-control-account allocation (for example, a confirmed customer receipt allocated to an already recognized customer receivable), the allocation may be subledger-only and produce no additional GL journal. If allocation moves value between different control accounts (for example, customer advance/suspense to trade receivable, or platform clearing to bank), Accounting Core may need a separately authorized reclassification journal. The exact mapping remains policy-driven.

### 32.31.8 Source-document and event contracts

Candidate event/command responsibilities:
- Sales → Party/AR-AP: create/update eligible receivable or credit open item from an issued/approved commercial document; include document/line identity, party, amount, currency, due date, and source revision.
- Treasury → Party/AR-AP: publish confirmed movement/receipt/payment availability for allocation; include stable movement identity and evidence.
- Party/AR-AP → Accounting Core: publish open-item creation, advance recognition/reclassification, allocation effects requiring GL, unallocation/reversal, write-off, and subledger control totals.
- Accounting Core → domains: publish posting accepted/deferred/rejected outcome and journal reference without transferring GL ownership.
- PinMarket integration → Sales/Treasury/Party-AR-AP: deliver signed/versioned source order, fulfillment, collection, settlement, fee, refund, and chargeback facts only to the domains authorized to consume them.
- Treasury → Accounting Core: publish confirmed money movements, transfers, fees, refunds, and settlement movements; the event identity must not be reused as a Sales recognition event.

Every message needs tenant/store scope, source domain, event identity/version, correlation identity, occurred/effective/recorded dates, currency and amount semantics, and idempotency contract. Do not use amount/date/party heuristics as a substitute for stable source identity.

### 32.31.9 Reconciliation and control ownership

- **Sales ↔ Party/AR-AP:** issued documents/credit notes versus open items and customer/platform balances.
- **Treasury ↔ Party/AR-AP:** confirmed receipts/payments versus allocated, unapplied, and reversed movement amounts.
- **Party/AR-AP ↔ Accounting Core:** open-item subledger control totals versus GL control accounts, including advances, suspense, and reclassifications.
- **Treasury ↔ Accounting Core:** confirmed movement/settlement/fee facts versus cash, bank, clearing, and transit accounts.
- **Marketplace settlement ↔ store domains:** gross source sales, credit/return events, typed deductions, platform claims, payout execution, and bank credit.
- **All domains:** unmatched, duplicate, stale, and conflicting events must be visible with an owner, evidence, age, and resolution history.

No single domain should silently "fix" another domain's balance. Resolution must occur through an authorized source correction, allocation, movement, or accounting adjustment with linked evidence.

### 32.31.10 Proposed invariants

- Sales document issuance does not confirm payment or allocation.
- Treasury movement confirmation does not by itself identify the invoice/open item being settled.
- Party/AR-AP allocation does not create a second movement or revenue event.
- Accounting Core posting does not take ownership of commercial, movement, or open-item source records.
- Each confirmed movement is recorded once; each allocation is separately identified and reversible.
- A single economic receivable is not duplicated across customer and platform merely because collection passes through an intermediary.
- Platform receivable, PSP clearing, customer receivable, seller settlement payable, commission payable, and bank balance remain distinct typed relationships.
- Subledger balances reconcile to GL control accounts; neither side silently overwrites the other.
- Corrections and unallocations preserve original evidence and history.
- All cross-domain changes use explicit contracts, idempotency, authorization, and audit.

### 32.31.11 Open decisions

See OPEN_DECISIONS.md §31. In particular: final Party/AR-AP ownership approval; legal debtor and discharge point for intermediary collection; platform/PSP clearing and settlement account taxonomy; source-document triggers for open-item creation; allocation rules and cross-control-account posting; aging/credit limits/disputes; write-off/FX/withholding; and first-release scope.

**Design status:** Recommended ownership and contract model. No legal debtor conclusion, account mapping, exact journal entry, or final Party/AR-AP module approval is made here.


---

## 32.32. Dedicated AR/AP Bounded Context Versus Distributed Ownership (Recommendation; 2026-11-25)

**Status:** Recommended logical architecture; not yet an approved product decision. This section evaluates the ownership alternatives. It does not mandate a separate Django app, database, process, or deployable service.

### 32.32.1 Recommendation

Establish a dedicated **Receivables & Payables (AR/AP) bounded context** as the authoritative owner of financial open items and their allocation lifecycle.

It should own customer/debtor receivables, supplier/creditor payables, platform settlement claims/obligations, advances, deposits, unapplied balances, due dates, aging, allocation/unallocation, and open-item reconciliation.

The context should reference shared Party identities and roles, but should not own the canonical public identity, authentication credentials, or global person/organization profile.

Prefer the name **Receivables & Payables** or **Open Items & Settlement** over using "Party" alone as the module name. "Party" is the counterparty dimension; AR/AP is the financial capability.

### 32.32.2 Why distributed ownership is rejected

If Sales owns customer receivables while Purchasing owns supplier payables and Treasury owns allocations, the same lifecycle capabilities become fragmented:
- partial and many-to-many allocation logic is duplicated;
- one receipt can be matched differently by separate modules;
- unapplied balances and advances have no consistent owner;
- third-party payer/beneficiary rules are implemented repeatedly;
- aging, statements, dispute holds, write-offs, and subledger reconciliation become inconsistent;
- marketplace claims against PinMarket or a PSP do not fit cleanly into customer-only Sales or supplier-only Purchasing models.

Sales and Purchasing must remain owners of their commercial source documents. They should publish eligible receivable/payable facts to AR/AP; they should not own the resulting open-item ledger.

Treasury must remain owner of payment/receipt execution and confirmed movement evidence. It should publish confirmed movements for allocation; it should not decide which invoices are settled.

Accounting Core must remain owner of GL policy and journals. It should consume AR/AP posting-relevant events and reconcile control accounts; it should not become the operational owner of every open item and allocation.

### 32.32.3 Why AR/AP should not be absorbed into Treasury or Accounting Core

**Not Treasury:** money custody/movement and the obligation being settled are different facts. A confirmed bank receipt can remain unidentified or unapplied; an invoice can remain open before any movement exists. Combining them makes the money-operation lifecycle responsible for commercial debt semantics.

**Not Accounting Core:** open-item operations include due dates, installment schedules, statements, collection follow-up, disputes, allocation matching, unapplied amounts, and counterparty-level balances. These are operational subledger capabilities. Accounting Core should own the accounting policy and GL representation, not every operational workflow.

**Not Sales/Purchasing:** the same open-item and allocation mechanics apply across sales, purchases, platform settlements, advances, refunds, and other counterparty obligations. Keeping one owner avoids separate AR and AP engines with incompatible rules.

### 32.32.4 Party identity versus financial relationship

Keep three concepts distinct:

1. **Party identity:** canonical person/organization identity and shared profile, owned by a Party Management/master-data capability or an explicitly designated existing identity domain.
2. **Party role/relationship:** a party may act as customer, supplier, employee, platform, payment provider, owner, or another role. Role assignments and organization-specific relationships must be explicit and auditable.
3. **AR/AP account and open items:** a store/legal entity's financial relationship with a referenced party, including account settings, terms, credit limits (if enabled), control-account mapping reference, open items, advances, and allocations.

AR/AP must not create a new global party identity merely because it needs a customer or supplier account. It may maintain organization-scoped financial settings and subledger accounts against stable Party IDs. A party may hold multiple roles without creating duplicate identities.

The precise owner of Party master data remains an architecture decision; this recommendation does not assume that the existing accounts/authentication domain should own all business counterparties.

### 32.32.5 Proposed responsibility matrix

| Capability | Authoritative owner | Contract/consumer relationship |
|---|---|---|
| Party identity and shared profile | Party master-data capability (owner to be decided) | Referenced by Sales, Purchasing, Treasury, AR/AP |
| Customer/supplier commercial document | Sales / Purchasing | Publishes eligible source facts to AR/AP |
| Receipt/payment and confirmed movement | Treasury | Publishes confirmed movement for allocation |
| Open items, advances, unapplied balances | AR/AP | Consumes eligible documents and movement references |
| Allocation/unallocation and aging | AR/AP | Publishes accounting-relevant effects to Accounting Core |
| Recognition policy, account mapping, journal and GL | Accounting Core | Consumes approved source events |
| Marketplace order lifecycle and platform settlement statement source | PinMarket orders / marketplace integration | Sends authorized source facts; does not own store AR/AP or store GL |

### 32.32.6 Internal architecture and deployment recommendation

Treat AR/AP as a separate bounded context even if the first implementation is a module inside a modular monolith.

Recommended constraints:
- its own domain model, application services/commands, validation rules, and repository/table ownership;
- no direct cross-domain writes to Sales, Purchasing, Treasury, Party master, or Accounting Core tables;
- stable references to source documents, parties, movements, and journal/posting outcomes;
- explicit APIs/events and read models for statements and operational screens;
- tenant/store/legal-entity scoping on every open item and allocation;
- independent tests for allocation invariants, concurrency, idempotency, and subledger reconciliation.

Do not split it into a separately deployed service or database merely to claim domain independence. Deployment separation should follow demonstrated requirements for independent scaling, security, availability, data residency, team ownership, or release cadence. Offline-first constraints and transactional allocation may favor an in-process module and a single local transactional database initially.

### 32.32.7 Minimum useful standalone capability — candidate scope

For a useful standalone first release, consider:
- customer and supplier open-item registers;
- manual opening balances with auditable provenance;
- invoice/credit-note source references or controlled manual documents;
- receipt/payment references and manual confirmation where no bank integration exists;
- partial and many-to-many allocations;
- advance and unapplied balances;
- due dates, basic aging, party statements, and overdue views;
- unallocation/reallocation with reason and history;
- subledger-to-GL control totals and exception reports.

Marketplace settlement automation, PSP/bank connectivity, automated collection, credit scoring, complex dunning, multi-entity consolidation, and advanced dispute/write-off workflows can be staged later. This is a candidate scope, not an approved release commitment.

### 32.32.8 Key design invariants

- Each open item has exactly one authoritative AR/AP owner and one source lineage.
- Source documents remain owned by Sales/Purchasing; movement evidence remains owned by Treasury.
- An open item may exist without a payment; a confirmed movement may exist without an allocation.
- Allocation changes open-item settlement state but never creates a second receipt/payment movement.
- Every allocation is bounded by the remaining eligible amount and currency/party rules.
- Advances and unapplied amounts remain visible, typed, and attributable; they are not silently treated as revenue or expense.
- AR/AP operational balances reconcile to Accounting Core control accounts through explicit, auditable contracts.
- Store-specific AR/AP data remains private to that store's accounting boundary.
- A logical bounded context does not imply a separate deployable service.

### 32.32.9 Decisions still required

See OPEN_DECISIONS.md §32. The key decision is approval of AR/AP as an independent logical bounded context. Party master-data ownership, legal-entity/branch scoping, open-item creation triggers, account taxonomy, and first-release scope remain separate decisions.

**Recommendation:** approve independent logical ownership for AR/AP, while deferring the Django app name, database topology, and service deployment choice until technical architecture validation.


---

## 32.33. B2B Wholesale Marketplace: Purchasing, Collection, Commission, and Settlement (2026-11-25)

**Status:** Hybrid section. The three commercial rules in §15 of PRODUCT_DECISIONS.md are approved. The domain allocation and workflow below are recommended architecture, not an approved implementation or legal/accounting policy. Open questions are tracked in OPEN_DECISIONS.md §33.

### 32.33.1 Confirmed commercial baseline

For the ordinary PinMarket-mediated wholesale transaction:

1. The wholesaler pays PinMarket's transaction commission.
2. Commission is based on goods actually delivered.
3. The buyer's funds are collected through PinMarket, followed by settlement to the wholesaler under the applicable agreement.

This does not convert PinMarket into the principal/reseller. The wholesaler remains the commercial seller in the ordinary model; the store/business buyer remains the buyer. The legal characterization of collection, debt discharge, statutory invoicing, and tax treatment must be validated against contracts and current law.

### 32.33.2 Two-sided marketplace transaction and independent books

A single marketplace transaction has two separate accounting perspectives:

- **Wholesaler's books:** its own sales document, sales/revenue recognition under its policy, receivable/claim arising from the sale and collection arrangement, commission expense/payable to PinMarket where applicable, and settlement reconciliation.
- **Buyer store's books:** its own purchase document, supplier payable or other appropriate obligation, purchase/inventory/expense recognition under its policy, and payment/settlement evidence.
- **PinMarket's books:** platform collection and custody/clearing liabilities as legally appropriate, commission revenue/receivable, amounts payable to the wholesaler, refunds/chargebacks, and settlement movements.

The exact debtor/creditor at each stage is contract-dependent. Do not assume that the buyer always owes the wholesaler after PinMarket collection, or that PinMarket is automatically the legal debtor, without reviewing the buyer terms, wholesaler agreement, payment-provider arrangement, and applicable law.

The same economic transaction must not create duplicate sales or purchases. Each organization records its own side using shared external transaction references while retaining its own private ledger and accounting policies.

### 32.33.3 Recommended ownership boundaries

| Capability / fact | Recommended authoritative owner | Boundary |
|---|---|---|
| B2B marketplace order and operational lifecycle | PinMarket `orders` | Accounting must not recreate marketplace order management |
| Wholesaler sales document | Wholesaler Accounting — Sales | Supplier remains responsible for its own commercial document and historical snapshot |
| Buyer store purchase document | Buyer Accounting — Purchasing | Imports authorized supplier/marketplace facts; owns the buyer's accounting-side purchase record |
| Physical dispatch and delivery evidence | Marketplace logistics/order workflow, with evidence from responsible parties | Delivery evidence is a source fact; it is not itself a universal accounting journal |
| Inventory receipt and stock movement | Independent Inventory system | Purchasing does not directly own or mutate inventory balances |
| Buyer payment collection and payout execution | PinMarket Treasury / payment integration | Separates instruction, provider confirmation, custody/clearing, and bank payout |
| Contract and commission calculation | PinMarket marketplace commercial/commission capability | Not calculated independently by either party's Accounting Core |
| Wholesaler's commission payable and buyer/seller open items | Relevant organization's AR/AP | Each accounting tenant owns its own open items and allocations |
| General ledger and journal posting | Each organization's Accounting Core | Platform, wholesaler, and buyer retain separate books |

The table is a recommended logical ownership map. It does not prescribe separate databases, services, Django apps, or deployment topology.

### 32.33.4 Purchasing boundary on the buyer side

Establish Purchasing as the buyer-side accounting domain, distinct from PinMarket `orders` and distinct from Inventory.

Recommended responsibilities:
- supplier and purchase-document references;
- purchase invoice and supplier credit/return documents;
- immutable supplier/product/quantity/price/discount/tax snapshots as legally required;
- source provenance (direct purchase, PinMarket wholesale marketplace, other supplier channel);
- matching authorized marketplace order/line facts, delivery confirmations, receiving evidence, and supplier invoice lines;
- partial delivery and partial invoice matching;
- discrepancy, rejection, cancellation, return, and correction workflows;
- publishing eligible supplier obligations to AR/AP and accounting-relevant facts to Accounting Core.

A marketplace order is not automatically a purchase invoice. A delivery event is not automatically proof that all invoice and tax requirements are met. A supplier-issued invoice or electronic invoice must retain its issuer, authenticity/validation state, source ID, version, and evidence. Do not fabricate a statutory supplier invoice inside the buyer's accounting product.

Purchasing must not directly write Inventory tables. It sends an authorized receipt/expected-receipt contract or consumes inventory receipt evidence through the independent Inventory boundary.

### 32.33.5 Purchase source versus sales channel

Keep the buyer's **purchase source** separate from the previously agreed **sales channel** dimension.

Candidate purchase-source values include direct supplier purchase, PinMarket wholesale marketplace, and other external channels. This is an extensible proposal, not a frozen taxonomy.

The buyer's purchases from wholesalers through PinMarket belong in the same buyer-owned accounting ledger as other purchases. The source dimension supports filtering, reconciliation, and reporting; it must not create a separate ledger or duplicate purchase recognition.

A business may act as a wholesaler in one transaction and as a buyer in another. Buyer/seller roles are transaction-specific relationships, not permanent mutually exclusive organization types.

### 32.33.6 Delivery-based commission engine

The platform commission capability should consume validated delivery facts and calculate commission under the effective commercial agreement version.

Recommended agreement fields:
- contracting parties and payer (confirmed payer: wholesaler);
- commission type and rate/formula;
- effective-from/effective-to and immutable version;
- eligible product/category/order scope;
- commission base definition and included/excluded amounts;
- treatment of discounts, tax, shipping, packaging, and other charges;
- partial delivery, split shipment, substitution, short delivery, and quantity adjustment rules;
- cancellation, rejection, return, refund, chargeback, and post-settlement recovery;
- rounding, currency, minimum/maximum, tier, and fixed-fee rules if used;
- invoice/documentation, tax, collection, deduction, and dispute terms.

The engine should calculate against delivered quantities/values, not order totals by default. Each calculation must preserve the delivery evidence, order/line IDs, agreement version, input amounts, formula version, adjustments, and result so it can be reproduced and audited.

The commercial engine owns the calculation. Accounting receives immutable, typed commission charge/invoice/credit/settlement facts through contracts. Accounting Core should not reimplement rate tables or silently recalculate historical commissions.

### 32.33.7 Collection, clearing, and wholesaler payout

Recommended distinct lifecycle facts:

1. Buyer payment intent/instruction.
2. Payment-provider authorization/capture or other confirmed collection event.
3. Platform receipt/clearing confirmation and funds availability.
4. Delivery evidence for all or part of the order.
5. Commission calculation/charge confirmation.
6. Settlement statement generation and reconciliation.
7. Payout instruction to wholesaler.
8. Provider/bank payout confirmation, failure, reversal, or return.

Do not treat a payment instruction as collected money, a provider capture as a bank payout, or a payout instruction as completed settlement.

The platform settlement statement should reconcile, at minimum, gross collected amounts, delivered basis, commission, refunds/returns, chargebacks, reserves/holds, taxes/withholding where applicable, other contractually permitted adjustments, prior balances, payout amount, and payout references. Each adjustment must have a typed reason, source reference, effective date, and audit trail.

Commission should be represented separately from gross wholesale sales. The platform must not silently net commission into the wholesaler's gross sales figure. If the contract permits deduction from collected proceeds, the settlement statement must show the gross amount and each deduction separately.

### 32.33.8 Accounting and reconciliation boundaries

Potential accounting relationships (not final journal instructions):
- the wholesaler records its sale and the appropriate claim/receivable under the validated collection contract;
- the wholesaler records PinMarket commission as a separate expense/obligation when earned and documented under the agreed policy;
- the buyer records its purchase and corresponding supplier obligation under its own recognition policy;
- PinMarket records collected funds as the appropriate liability/clearing balance, commission as platform income/claim when earned, and wholesaler settlement obligation and payout;
- each party records refunds, returns, and chargebacks with links to original transaction and settlement references.

Do not prescribe exact debit/credit entries until recognition triggers, legal debtor, invoice issuer, payment-provider flow, tax treatment, and statutory requirements have been validated.

Required reconciliation layers:
- marketplace order/line ↔ dispatch/delivery evidence;
- delivery evidence ↔ supplier invoice and buyer purchase document;
- provider collection ↔ platform Treasury receipt/clearing;
- delivered base ↔ commission calculation and agreement version;
- gross collection ↔ deductions ↔ wholesaler settlement statement;
- payout instruction ↔ provider/bank confirmation;
- wholesaler and buyer AR/AP open items ↔ their own GL control accounts;
- platform Treasury and commission subledgers ↔ platform GL.

### 32.33.9 Privacy, offline, and idempotency

- Each party's general ledger, unrelated customer/supplier balances, and private accounting records remain private.
- Buyer accounting receives only the supplier invoice and transaction/delivery/payment facts it is authorized and needs to account for its purchase.
- Wholesaler accounting receives its own order, delivery, commission, collection, and settlement facts.
- PinMarket does not receive either party's complete ledger by default.
- All integration events require stable source IDs, tenant/party scope, event type/version, order and line references, currency/amount semantics, timestamps, correlation IDs, idempotency keys, and correction lineage.
- Duplicate, replayed, delayed, and out-of-order delivery/payment/return events must not duplicate documents, commission, movements, or postings.
- Offline accounting records may be created locally where permitted; external marketplace facts must retain their source identity and sync state. Final commission and settlement depend on authoritative platform evidence and must not be invented offline.

### 32.33.10 Invariants

- PinMarket remains intermediary in the ordinary wholesale marketplace model; principal/reseller exceptions require separate explicit approval.
- Wholesaler is the approved payer of transaction commission.
- Delivered goods, not merely ordered goods, are the approved commission basis.
- Buyer funds are collected through PinMarket under the approved commercial flow.
- Sales, purchases, inventory movements, money movements, commission charges, and payouts are distinct facts with distinct owners.
- No transaction is posted twice because it appears in both buyer and seller workflows.
- Gross wholesale sales, commission, refunds/adjustments, and net payout remain separately traceable.
- Each organization owns its private books and open-item subledger.
- Delivery, collection, commission earning, and payout are not collapsed into one event.
- All corrections preserve original evidence and audit history.

### 32.33.11 Design status

**Approved:** the three commercial rules recorded in PRODUCT_DECISIONS.md §15.

**Recommended, not yet approved:** the Purchasing boundary and workflow; platform commission capability; contract-versioned calculation; delivery evidence model; settlement statement structure; event and reconciliation contracts; modular deployment arrangement.

**Open:** detailed definitions, legal/tax treatment, debtor/creditor transitions, accounting recognition, exact journals, document requirements, commission formula, return/chargeback policy, settlement timing, and implementation scope. See OPEN_DECISIONS.md §33.


---

## 32.34. PinMarket Platform Accounting Scope: In-Platform Transactions Only (2026-11-25)

**Status:** The platform-scope rule in this section is an explicitly confirmed product requirement. The detailed ledger, subledger, document, tax, and data-retention design is provisional and requires further validation.

### 32.34.1 Confirmed product rule

PinMarket's own accounting system must record the financial/documentary facts of transactions conducted through PinMarket. This includes:
- store-to-end-customer sales mediated by the marketplace;
- wholesaler-to-store wholesale transactions mediated by PinMarket;
- wholesaler-to-wholesaler transactions mediated by PinMarket;
- other transaction types only when they are actually conducted through the platform and fall within its approved marketplace scope.

A sale or purchase conducted entirely outside PinMarket is not part of PinMarket's accounting transaction population, even if one or both parties are registered PinMarket users. Such transactions remain in the businesses' own accounting systems.

### 32.34.2 What "record in PinMarket accounting" means

The platform needs an auditable record of its own financial position and obligations arising from each platform-mediated transaction. Depending on the transaction and contractual flow, that may include:
- marketplace transaction/order/line references and party roles;
- seller-issued invoice or commercial document reference and authorized document snapshot/data;
- buyer-side document reference where available/authorized;
- ordered, dispatched, delivered, accepted, returned, and cancelled quantities/values;
- payment instruction, provider confirmation, collection, clearing, and payout evidence;
- platform commission, referral or service fees where contractually applicable;
- refunds, chargebacks, discounts, promotions, reserves, withholding, and other typed adjustments;
- seller settlement statements, payout obligations, and reconciliation outcomes;
- tax and statutory reporting data where legally required.

This does **not** mean indiscriminately copying the full sales or purchase document archive of each seller/buyer, nor importing their entire AR/AP or general ledger. The platform should retain only the transaction-level facts and document evidence necessary for its own accounting, contractual duties, compliance, customer support, dispute resolution, and reconciliation, with explicit access and retention controls.

### 32.34.3 Platform books versus participant books

For a platform-mediated transaction, three distinct accounting views may coexist:
1. **Seller's books:** seller's own sales document, revenue/receivable treatment, commission expense/payable, and settlement reconciliation.
2. **Buyer's books:** buyer's own purchase document, purchase/inventory/expense and payable treatment, and payment evidence.
3. **PinMarket's books:** platform commission/service income where earned, platform expenses, collection/clearing balances, funds held or payable to sellers where legally appropriate, claims/receivables, refunds/chargebacks, settlement and payout movements, and platform-specific taxes/obligations.

The same gross sale must not be recognized as PinMarket revenue merely because the platform records the transaction. Platform records must distinguish third-party funds and settlement liabilities from the platform's own income. Exact account classification and recognition triggers depend on contracts and law.

The seller remains the issuer/owner of its own commercial sales document in the ordinary intermediary model. PinMarket may store an authorized reference or evidence copy for its own accounting and operational obligations; this does not by itself make PinMarket the invoice issuer. Statutory invoice issuance and electronic invoicing must be validated against current Iranian requirements.

### 32.34.4 Boundary and exclusion rule

- Platform-mediated transaction: included in PinMarket's transaction-level accounting population and the platform's own relevant financial records.
- Entirely off-platform transaction: excluded from PinMarket accounting; recorded by the relevant businesses in their own systems.
- Party is a PinMarket member: membership alone does not bring off-platform trade into PinMarket's accounting scope.
- Seller or buyer may be a store or wholesaler: role is transaction-specific; the platform accounting scope follows the transaction's actual platform provenance.
- Platform fee may be due even where the transaction flow or payment path differs only if the applicable contract says so; no fee is inferred from an off-platform transaction.

### 32.34.5 Integration and controls

Every in-platform transaction should have a stable platform transaction identity and traceable links to its order/line, seller and buyer identities, seller document, delivery evidence, collection provider references, commission calculation, settlement statement, and payout where applicable.

Recommended controls:
- platform transaction records are append-only or corrected through explicit adjustments and versioned evidence;
- transaction ingestion and financial posting are idempotent;
- platform ledger/subledger totals reconcile to marketplace transaction facts and Treasury movements;
- participant ledgers remain private and are not synchronized wholesale to the platform;
- access to document snapshots and personal/business data is limited by purpose, contract, and authorization;
- off-platform records are not silently inferred from the parties' membership or imported from their private books.

### 32.34.6 Remaining design and compliance work

See OPEN_DECISIONS.md §34. In particular: minimum platform record set; whether the platform maintains a dedicated marketplace transaction subledger; which seller/buyer documents are stored versus referenced; legal invoice issuer and electronic invoice requirements; revenue/commission recognition; third-party funds and custody classification; retention and privacy; and platform-to-provider/bank reconciliation.

**Design principle:** PinMarket records the transactions it intermediates and the financial consequences it owns or administers. It does not become the accounting host for every transaction of every business using PinMarket.

---

## 32.35. Multi-Business-Profile Accounting: One Product for Retailers and Wholesalers (2026-11-25)

**Status:** The requirement that the same accounting product serve both retail stores and wholesalers is confirmed in PRODUCT_DECISIONS.md §17. The profile model and capability decomposition below are architectural recommendations, not approved implementation details.

### 32.35.1 Core architectural principle

PinMarket Accounting should be one multi-purpose accounting product with a shared accounting foundation. Retail stores and wholesalers must not be forced into separate accounting products, separate codebases, or incompatible ledger engines merely because their commercial workflows differ.

The shared foundation is expected to cover, subject to detailed design:
- accounting entities, fiscal periods, chart of accounts, journals, posting controls, and general ledger;
- parties and business relationships;
- sales and purchasing documents;
- receivables, payables, advances, and allocations;
- cash, bank, receipts, payments, and treasury reconciliation;
- audit, permissions, attachments, reporting, export, and Offline-First synchronization.

Commercial differences should be expressed through capabilities, policies, configuration, and workflow extensions around that foundation.

### 32.35.2 Keep three concepts separate

**A. Business profile / activity:** describes what the organization does. Candidate activity profiles include retail store, wholesaler, manufacturer, distributor, and hybrid/multi-activity business. These are candidate classifications, not a finalized exhaustive taxonomy.

**B. Transaction role:** describes the organization's role in a particular transaction, such as seller, buyer, supplier, customer, consignor, or service provider. Role is contextual and must not be inferred solely from the organization's profile. A wholesaler may buy in one transaction and sell in another; a retail store may also resell to another business.

**C. Accounting entity:** identifies the entity or separately accountable unit whose books, accounting periods, and financial statements are maintained. It is not synonymous with a business profile, marketplace account, branch, or user. Separate legal/accounting entities must not be collapsed into one ledger merely because they share an owner or business brand. Conversely, one accounting entity may conduct multiple commercial activities where the applicable accounting and legal structure permits it.

### 32.35.3 Recommended capability model

Treat the profile as a way to suggest or enable relevant workflows, not as a rigid mutually exclusive software edition. Candidate capability groups:

- **Retail sales:** point-of-sale/in-store sales, consumer-facing prices, quick receipts, returns, and retail reporting.
- **Wholesale sales:** customer-specific price lists, quantity breaks, volume discounts, quotation/order-to-invoice workflow, credit terms, partial fulfillment references, and B2B customer balances.
- **Purchasing:** supplier quotations/orders, supplier invoices, landed-cost inputs where supported, purchase returns, and supplier balances.
- **Manufacturing (future candidate):** production orders, bills of materials, consumption/output integration with the independently owned inventory/production domain, and production-cost accounting contracts.
- **Distribution (future candidate):** route/customer pricing, multi-location sales, delivery evidence, and distributor settlement workflows.

These capability groups are examples for decomposition. Their exact scope, availability, and release sequence remain open. Inventory and production execution must retain their separately defined ownership; Accounting may consume their financial facts through contracts without absorbing those systems.

### 32.35.4 Shared ledger and document rules

1. Business profile must not create a separate general ledger automatically.
2. Direct retail sales, wholesale sales, and marketplace-originated sales of the same accounting entity must be recorded in its appropriate books with structured source/channel/document attributes and without duplicate recognition.
3. Sales channel, purchase source, transaction role, fulfillment method, payment method, and settlement route are separate dimensions; one must not be overloaded to represent another.
4. Retail and wholesale documents may have different workflow fields and validation rules while using shared document identity, numbering-policy controls, immutable issued snapshots, audit, and posting contracts where appropriate.
5. Price lists, customer-specific terms, units/packaging, minimum quantities, volume discounts, and credit policies belong to commercial workflow design. They must not silently alter historical issued documents or posted journals.
6. A business may enable more than one capability group. Capability activation must not duplicate the same transaction or create parallel financial truth.
7. Each accounting entity retains its own ledger, access boundary, fiscal periods, and export rights. Consolidation across entities, if later required, is a separate controlled reporting/consolidation capability, not shared ledger ownership.

### 32.35.5 Organization, branches, and users

The organization/accounting-entity model must distinguish the business organization, its branches/locations, and the accounting entities that own books. A branch may be an operational dimension or a separately accountable unit depending on the approved legal/accounting model; do not assume that every branch needs a separate ledger or that all branches must share one.

Users and staff memberships are authorization relationships, not accounting entities. A user may be authorized in multiple organizations, and a single organization may assign different specialized responsibilities (sales, purchasing, cashier, accountant, approver) without creating a new user identity for each role. Tenant isolation and least privilege apply across all profiles and capabilities.

### 32.35.6 Configuration and extensibility safeguards

- Prefer explicit capability flags/entitlements and versioned configuration over hard-coded profile checks scattered through the accounting core.
- Capability configuration must be validated server-side and audited; hiding a screen is not authorization.
- A capability may add its own documents and policies but must use shared posting, idempotency, audit, and period-control mechanisms.
- Reports must support both capability-specific views and entity-wide consolidated views, with clear filters and no double counting.
- Profile changes must not rewrite historical transactions, accounting policies, or issued document snapshots. Historical records retain the profile/policy context needed to explain their original treatment.
- Offline clients must receive only authorized capability configuration and must preserve local identity, idempotency, and conflict controls when reconnecting.

### 32.35.7 Illustrative scenarios

1. A wholesaler sells goods to a PinMarket store: wholesaler Sales owns its sales document; buyer Purchasing owns its purchase record; PinMarket Orders owns marketplace order lifecycle; platform Treasury/Accounting records only the platform's own transaction facts and balances as defined in §32.34.
2. The same wholesaler buys raw materials or finished goods from another supplier: it acts as buyer in that transaction and records its purchase in its own accounting entity. If the trade is outside PinMarket, it is not imported into PinMarket platform accounting.
3. A store sells to consumers in person and also sells wholesale to nearby businesses: both activities can use the same accounting foundation and the same entity ledger, with distinct document/workflow attributes and reporting dimensions where appropriate.
4. A business group contains two separately accountable legal entities: each entity retains its own books even if users, brand, profile capabilities, or operational systems are shared.

### 32.35.8 Design boundaries and non-goals

This design does not decide the legal meaning of branch/entity separation, Iranian statutory books, tax registration, invoice series, consolidation, or organizational form. It does not make Accounting the owner of inventory, manufacturing execution, marketplace orders, delivery operations, or payment-provider execution. It does not imply that every candidate profile or capability is included in the first release.

**Design recommendation:** build one shared accounting product and core, model activity profiles as extensible capability composition, treat transaction roles as contextual, and keep accounting-entity boundaries explicit. Do not finalize profile taxonomy or branch/entity policy until the open decisions below are resolved.

---

## 32.36. Organization, Legal Entity, Accounting Entity, and Branch Boundaries (2026-11-25)

**Status:** Provisional architecture recommendation. No new product-level decision about legal structure, branch accounting, or first-release multi-entity support is implied. The shared-product requirement remains confirmed in PRODUCT_DECISIONS.md §17.

### 32.36.1 The four concepts must not be conflated

**Organization:** the product-level administrative and access container. It groups members, organization settings, capability configuration, and access to one or more business/accounting scopes. It is not automatically a legal person or a general ledger.

**Legal person / business owner:** the natural or legal person that owns or operates the business and bears applicable legal, tax, contractual, and statutory obligations. The model must support business forms where the operator is a natural person as well as registered legal entities. Legal identity and registration data require jurisdiction-specific validation.

**Accounting entity:** the explicit owner/scope of a set of accounting books. It owns its chart-of-accounts configuration, fiscal periods, journals, ledger, accounting policies, financial reports, and posting controls. Its identity must be stable and must not be inferred from a user, branch, marketplace account, or business profile. It will commonly correspond to a legal person or separately accountable business, but the exact legal/accounting mapping must be validated.

**Branch / operating location:** a physical or operational site (for example, a shop, sales office, warehouse, or distribution location). It is normally an analytical and operational dimension for documents and transactions, not an independent ledger. A branch may require separate accounting/statutory treatment only when the approved legal and accounting model requires it.

These concepts may have relationships other than one-to-one. The conceptual model must not hard-code Organization = Legal Entity = Accounting Entity = Branch.

### 32.36.2 Recommended relationship model

- An Organization may administer one or more Accounting Entities, subject to membership and authorization rules.
- An Accounting Entity is associated with the legal person/business owner or accountable business scope whose books it represents.
- An Accounting Entity may operate through multiple Branches/Locations.
- A Branch belongs to an explicitly defined operational/accounting scope; it must not silently span unrelated accounting entities.
- Users join Organizations through memberships. Their access to Accounting Entities and Branches is separately scoped and permission-checked.
- Business profiles/capabilities (retail, wholesale, and future activities) attach to the relevant organization or operating/accounting scope as designed; they do not create a ledger automatically.
- A Party may have several roles (customer, supplier, buyer, seller) relative to a particular accounting entity; party identity is not duplicated merely because its role changes.

This is a logical relationship proposal, not a finalized physical schema or mandatory database cardinality.

### 32.36.3 Ledger ownership and branch accounting

**Recommended default:** one Accounting Entity owns one authoritative set of books; multiple branches of that entity use the same ledger and identify the originating branch on eligible documents and operational records.

This provides:
- entity-wide trial balance and financial statements;
- branch-level sales, purchases, expenses, margin, and operational reports where dimensions are captured;
- shared chart-of-accounts and posting controls;
- avoidance of artificial inter-branch receivables/payables and duplicate revenue/expense when goods, cash, or responsibilities move within the same accounting entity.

A branch-level report is an analytical view of the entity's books, not a separate ledger. Branch attribution must be captured at the appropriate document/line/journal-dimension level and retained through posting and corrections.

**Exception path:** if a branch is legally or operationally required to maintain separate books, statutory reporting, tax identity, or independently accountable records, model it as a separate Accounting Entity or another explicitly approved accounting scope. Do not simulate legal separation merely by adding a branch flag.

### 32.36.4 Inter-branch versus inter-entity activity

- Movement of inventory or cash between branches within one Accounting Entity is not automatically a sale, purchase, revenue, or expense. Inventory/Treasury own the operational movement evidence; Accounting consumes the appropriate facts and dimensions.
- A transaction between two distinct Accounting Entities is an inter-entity transaction. Each entity records its own side using its own source documents and books.
- Inter-entity balances, settlement, elimination, and consolidation must be explicit. Never post both sides into one entity's ledger merely because both entities are administered by one Organization.
- A group-level consolidated report, if supported, is a controlled reporting/consolidation layer with defined periods, currency, mapping, eliminations, and audit trail; it does not merge or replace the underlying books.

### 32.36.5 Document numbering, periods, and reporting

- Fiscal periods, posting permissions, closing/reopening controls, chart-of-accounts settings, and ledger sequence constraints belong to the Accounting Entity.
- Document numbering scope must be separately configured and validated: candidate scopes include entity, branch, document type, fiscal year, and statutory series. No numbering policy is finalized here.
- Operational documents should carry the originating Accounting Entity and, where relevant, Branch/Location identifiers. Those identifiers must be immutable or historically traceable after issue/posting.
- Reports should distinguish entity-wide financial statements from branch/capability/channel analytical reports. Branch filters must reconcile to the entity totals and must not imply that branch-only views are independently complete statutory books unless approved.
- Offline numbering and concurrent multi-device issuance require a dedicated collision-safe policy; a branch code alone is not sufficient proof of uniqueness.

### 32.36.6 Authorization and data isolation

- Organization membership does not automatically grant access to every Accounting Entity or Branch.
- Permissions should be scoped by organization, accounting entity, branch/location, capability, and specialist action as needed.
- A user may work for multiple organizations and multiple entities under explicit grants; identity remains owned by the identity/access domain, not duplicated per accounting entity.
- Cross-entity accountants/shared-service users require explicit, auditable grants and must not gain access to private books by virtue of a shared owner or brand.
- Offline devices cache only the scopes and permissions required for assigned work; revocation, expiry, local protection, and later synchronization must be designed explicitly.

### 32.36.7 Recommended staged product support

**Conceptual architecture:** allow an Organization to administer multiple Accounting Entities even if the first release does not expose every multi-entity workflow.

**Candidate MVP:** support a simple single-accounting-entity organization with one or more branches/locations and branch attribution/reporting where useful. Keep identifiers and ownership boundaries extensible so later multi-entity support does not require redefining the core ledger owner.

**Later capability candidates:** multiple accounting entities per organization, inter-entity transactions, consolidated reporting, entity-specific statutory configuration, and advanced branch-level controls. This is a staging recommendation, not a release commitment.

### 32.36.8 Illustrative examples

1. **Single shop:** one Organization, one business owner/legal scope, one Accounting Entity, one Branch.
2. **Retail chain under one accountable entity:** one Organization, one Accounting Entity, several Branches; one ledger with branch-level analytics.
3. **Two separately registered companies under one owner:** potentially one administrative Organization, two legal persons, and two Accounting Entities; separate ledgers and explicit inter-entity accounting.
4. **Wholesaler with a warehouse and sales offices:** one Accounting Entity may have multiple operating locations; warehouse execution remains owned by Inventory/Operations and accounting receives relevant facts through contracts.
5. **One person with separate businesses:** whether they share one Accounting Entity or require separate entities depends on the actual legal/accounting structure, not simply common ownership or a shared login.

### 32.36.9 Boundaries and unresolved matters

This proposal does not determine Iranian legal entity definitions, tax registration, statutory branch books, invoice series, fiscal reporting obligations, or consolidation requirements. These must be validated against current authoritative law and professional accounting requirements before implementation. It also does not make Branch the owner of stock, payment execution, or sales lifecycle; domain ownership remains with the relevant bounded contexts.

**Design recommendation:** make Accounting Entity the explicit ledger owner; make Organization the administrative/access container; treat Branch as an operational/reporting dimension by default; and support multiple entities as an extensible organizational capability without forcing it into the first release.


## 32.37. Shared Commercial Document Model for Sales and Purchasing

**Status:** Architecture proposal. This section defines a common conceptual document backbone and bounded-context ownership. It does not finalize statutory invoice rules, recognition timing, document numbering, or MVP scope.

### 32.37.1. Core separation

The product should distinguish three related but non-identical records:

1. **Commercial document:** evidence of a commercial commitment or transaction, such as quotation, sales order, purchase order, delivery document, sales invoice, supplier invoice, sales credit note, or purchase return.
2. **Operational event/document:** evidence of execution, such as picking, dispatch, delivery confirmation, goods receipt, stock return, payment capture, or payout.
3. **Accounting entry:** a journal entry posted by Accounting Core when the applicable recognition and posting conditions are satisfied.

A commercial document must not automatically be treated as a posted journal. An order alone is not necessarily a sale or purchase recognition event; delivery, acceptance, invoice issuance, legal requirements, contractual terms, and accounting policy may affect recognition. Likewise, collection/payment is a separate Treasury event and must not recognize revenue or expense a second time.

### 32.37.2. Bounded-context ownership

- **Sales** owns the seller's commercial sales documents and their lifecycle: quotations, seller-side orders where required, sales invoices, sales credit notes, and sales-document correction history.
- **Purchasing** owns the buyer's procurement documents and supplier-document records: purchase requests/orders, supplier invoices received/imported, purchase debit/credit adjustments, and purchase returns as commercial records.
- **Orders (PinMarket marketplace)** owns marketplace order lifecycle and marketplace operational status. It does not own a seller's statutory sales invoice or a buyer's supplier invoice.
- **Inventory** owns stock quantities and physical stock movements, including fulfillment and goods receipt. Sales/Purchasing may reference those events but must not mutate Inventory-owned records directly.
- **Treasury** owns receipt/payment instruments, collection execution, confirmed movements, allocations, clearing, and payout evidence.
- **Accounting Core** owns recognition policy, journal generation/posting, general ledger, and financial-period controls. It consumes authorized source facts through explicit contracts.
- **Marketplace platform finance** owns platform-side commission calculation/charge facts and marketplace collection/settlement orchestration. Participant accounting consumes immutable, versioned financial facts rather than independently recalculating platform commission.

These are logical ownership boundaries. They do not mandate separate databases, deployables, or Django applications.

### 32.37.3. Shared document backbone

Sales and Purchasing may share a common document envelope and reusable value objects, while retaining context-specific document types and rules. The conceptual header includes:

- immutable document identity and document type;
- owning Accounting Entity and, where applicable, Branch/Location;
- document number/series and fiscal-period reference, subject to numbering policy;
- lifecycle status and issue/effective/due timestamps as distinct fields;
- counterparty reference plus a historical party snapshot appropriate to the document;
- currency and explicit exchange-rate snapshot where applicable;
- source provenance: channel or purchase source, originating system, external source ID, and source-document reference;
- references to related quotation/order, delivery/receipt, invoice, correction, return, and settlement records;
- totals and currency precision/rounding policy;
- creator/issuer, authorization evidence, audit timestamps, and immutable version/history metadata.

The conceptual line includes:

- stable line identity and sequence;
- product/service identity when available, plus immutable description/SKU/variant snapshot;
- unit-of-measure identity and display snapshot;
- quantity, unit price, discount, tax treatment/rate/amount snapshots, and line totals;
- optional warehouse/fulfillment and branch attribution references;
- optional line-level provenance/dimensions when a document legitimately contains mixed sources or destinations.

Header and line fields must be typed and validated by the owning context. A shared schema must not force Sales and Purchasing to have identical business rules.

### 32.37.4. Historical snapshots and corrections

Once a document reaches its legally or operationally issued/finalized state, its material commercial facts must not silently change because a product, party, price list, tax rule, or configuration record changes later. The record must preserve the values and rule versions used at issuance.

Corrections should be represented through explicit, linked records or controlled void/replacement workflows, according to document type and applicable law. A credit note, purchase adjustment, return, or reversal must retain a reference to the original document and explain its scope. Physical return, commercial credit, cash refund, and accounting reversal remain separate facts that may be linked but are not interchangeable.

Drafts may be editable under controlled permissions and audit rules. The exact transition to immutable/issued status is context- and law-dependent and remains open.

### 32.37.5. Document lifecycle is not one universal state machine

Do not impose one status enum across all document types. Model type-specific state transitions and distinguish at least:

- **Quotation:** preparation, sent, accepted/rejected, expired/cancelled.
- **Order:** draft/submitted/accepted/rejected/cancelled and fulfillment progress; order status does not itself prove revenue recognition.
- **Delivery / goods receipt:** planned, partially executed, completed, disputed/reversed, with quantity-level evidence where needed.
- **Sales invoice / supplier invoice:** draft, issued/received, validated or disputed, corrected/voided as legally permitted, and linked to accounting posting status.
- **Credit note / purchase adjustment:** issued/received, validated, applied or unapplied, corrected/reversed as permitted.
- **Payment and settlement:** separate Treasury/platform lifecycle; never collapse into invoice status.

Posting status should be represented as a linked accounting outcome (for example, not eligible, pending, posted, reversed, or rejected) rather than overloading the commercial document's lifecycle state.

### 32.37.6. Dimensions that must remain distinct

The model must not conflate:

- **Sales channel:** where/how the seller made the sale (for example, direct/in-store, PinMarket, website, telephone).
- **Purchase source:** where/how the buyer sourced the purchase (for example, direct supplier relationship or PinMarket).
- **Transaction role:** seller, buyer, supplier, customer, payer, or beneficiary in a particular transaction.
- **Fulfillment location/branch/warehouse:** where execution or stock custody occurred.
- **Tender/payment method:** cash, bank transfer, card, cheque, PSP, or other payment instrument.
- **Collection/settlement route:** who collected, held, cleared, deducted, and paid out the funds.
- **Accounting Entity:** which books own the document and journal.

The channel/source dimension is analytical provenance, not a separate ledger and not a reason to duplicate revenue or purchase recognition. A business may be a seller in one transaction and a buyer in another.

### 32.37.7. Cross-system references and marketplace cases

For a PinMarket transaction, retain distinct identifiers for the marketplace order, seller's sales document, buyer's purchase record, fulfillment/delivery evidence, platform commission/fee facts, collection, settlement statement, and payout. Each participant's accounting document belongs to that participant's Accounting Entity. The platform may retain authorized documentary evidence or a reference/snapshot for its own accounting, compliance, dispute, and reconciliation purposes, without becoming the statutory issuer of the seller's invoice or copying the participant's complete ledger.

The integration contract should carry stable source-system and external-record IDs, event/document type, source version, event time, idempotency key or fingerprint, correction/reversal relationship, and authorization/provenance evidence. Duplicate delivery must not create duplicate documents or postings. Late, out-of-order, corrected, and replayed events must be handled explicitly.

For a wholesaler-to-store marketplace transaction, the wholesaler's Sales document and store's Purchasing record are separate records linked to the marketplace transaction. For an off-platform transaction, neither participant's document should be copied into PinMarket central accounting merely because both parties are platform members.

### 32.37.8. Shared product behavior across retail, wholesale, and hybrid businesses

Retail and wholesale use the same Sales/Purchasing foundations. Differences are expressed through capabilities and policies such as customer-specific price lists, quantity breaks, quotations, credit terms, partial fulfillment, consumer receipts, and procurement workflows. Business profile or capability changes must not rewrite historical documents or create a separate ledger.

A hybrid business can issue sales documents and receive supplier invoices within the same Accounting Entity when they belong to the same books. If the business operates multiple Accounting Entities, each document must identify exactly one owner; cross-entity activity requires explicit linked records and cannot be represented as one shared ledger document.

### 32.37.9. Accounting and operational invariants

1. Every finalized commercial document belongs to exactly one owning Accounting Entity.
2. Every posted journal is traceable to its source document/event and posting rule/version.
3. Replaying the same source event cannot duplicate a document or journal.
4. Issued historical snapshots remain stable.
5. A commercial order, delivery, invoice, payment, and settlement are distinguishable records.
6. A receipt against an already-recognized receivable settles that receivable; it must not credit sales revenue again.
7. A payment against an already-recognized payable settles that payable; it must not recognize the purchase/expense again.
8. Returns distinguish commercial adjustment, physical stock movement, refund/payment movement, and accounting reversal.
9. Sales channel and purchase source do not create separate ledgers.
10. Cross-context writes occur only through explicit contracts/events, never direct mutation of another context's owned tables.

### 32.37.10. Recommended implementation direction

Use a shared document envelope, shared party/product/unit/currency snapshot value objects where appropriate, and reusable validation/audit primitives. Keep Sales and Purchasing as separate bounded contexts with context-specific document types, permissions, lifecycle rules, and APIs. Avoid a single generic "all documents" model whose status and nullable fields attempt to encode every workflow. Start with the smallest document types needed for the first release, but preserve stable IDs, source provenance, immutable snapshots, and correction links from the beginning.

No final decision is made here about statutory invoice issuance/numbering, tax treatment, recognition gates, POS receipt rules, mixed-channel invoices, branch-level numbering, or MVP document scope.


## 32.38. Branch Attribution, Document Identity, Numbering, and Offline Allocation

**Status:** Architecture proposal. No statutory numbering scheme, branch-specific series, or offline legal-issuance permission is approved by this section.

### 32.38.1. Three identities that must not be conflated

Every document should distinguish:

1. **Internal document identity:** an immutable, globally unique technical identifier (for example, UUID/ULID or an equivalent collision-resistant identifier). It is created independently of any human-readable number and is used for relationships, synchronization, audit, and idempotency.
2. **Business display number:** a human-readable number assigned under the Accounting Entity's configured numbering policy. It may be sequential within a defined scope and is used on ordinary screens and internal printouts.
3. **Statutory/external identifier:** a legally regulated invoice series/serial, tax-system identifier, submission identifier, or another identifier assigned/recognized by an authority or external provider. It has its own issuer, format, lifecycle, and validation rules.

A marketplace order ID, PSP transaction ID, bank reference, delivery reference, and supplier's invoice number are additional external references, not substitutes for any of the three identities above. A supplier invoice retains the supplier's number and issuer identity; buyer-side intake may assign its own internal record ID without rewriting the supplier's number.

### 32.38.2. Ownership and scope of numbering

- The owning **Accounting Entity** is the default policy owner for internal document numbering.
- **Branch** is a document attribution dimension and may participate in a numbering series only when the business policy or applicable law requires it.
- A document belongs to exactly one Accounting Entity. A branch must belong to, or be validly associated with, that entity at the document's effective/issue time.
- A branch does not acquire an independent ledger merely because it has a separate display-number series.
- Separate Accounting Entities must not share one sequential counter unless an explicit, lawful external numbering regime requires coordinated allocation.
- Sales, Purchasing, Treasury, and other contexts may have distinct document-type namespaces and series. The series configuration must not blur ownership of the underlying document.

Candidate numbering dimensions, selectable by document type and constrained by law, include Accounting Entity, document family/type, fiscal year, Branch, statutory series, and possibly an approved location/issuer code. Do not assume all dimensions belong in every number.

### 32.38.3. Numbering policy and series configuration

Represent numbering as an explicit, versioned policy/series configuration rather than scattered formatting logic. A candidate series definition includes:

- owning Accounting Entity;
- document context and document type/family;
- identifier class: internal display number or statutory/external number;
- scope dimensions (entity, branch, fiscal year, issuer/series) and their effective dates;
- prefix/suffix and formatting rules, if permitted;
- sequence allocation strategy and next/reserved ranges;
- activation, suspension, closure, and supersession status;
- policy version, approver, effective time, and audit history;
- legal/source reference for statutory rules, where applicable.

A change to formatting or scope must not retroactively renumber issued documents. New policy versions apply prospectively. Series retirement and replacement preserve the old series and its history. A numbering policy must state whether drafts consume numbers, whether cancelled issued numbers remain recorded, and how gaps are explained; these are not cosmetic formatting choices.

### 32.38.4. Safe online sequence allocation

For sequential series, allocation must be atomic and concurrency-safe. Do not compute the next number using an unprotected `MAX(number) + 1` query.

The implementation should use a durable sequence/counter record keyed by the complete numbering scope, with transactional locking or a database-native sequence strategy whose gap semantics are explicitly accepted. The document issuance transaction should atomically:
1. validate the Accounting Entity, branch attribution, document type, and active series;
2. allocate the number under the series concurrency rule;
3. persist the immutable issued document and number-to-document association;
4. record audit and outbox/event evidence;
5. commit, or roll back the allocation and issuance together where the selected allocator supports transactional rollback.

A uniqueness constraint must enforce uniqueness over the actual scope, not merely rely on application checks. Concurrent issuance from multiple users/devices must be tested. Number allocation must be idempotent for a retried issuance command so a retry returns the same issued document/number rather than allocating another one.

If a database-native sequence consumes a value despite transaction rollback, gaps are acceptable only if policy and law permit them and the audit trail can explain them. Never reuse a number that was externally exposed or legally issued.

### 32.38.5. Drafts, issuance, cancellation, and correction

A draft may use only an internal identity and an explicitly temporary label; it should not be represented as a legally issued invoice merely because a preview number is displayed.

At the controlled issuance boundary, the system validates required facts and allocates the applicable business and, where integrated, statutory identifiers. The exact point at which a number becomes legally consumed must be established per document type and jurisdiction.

After issuance:
- the original number and document snapshot remain immutable;
- cancellation/voiding must preserve the number and a traceable status/reason;
- corrections normally create linked correction, credit, replacement, or reversal records rather than editing/reusing the original number;
- a failed external submission or rejection must be represented separately from internal document issuance unless law explicitly requires a different sequence;
- external authority-assigned identifiers and responses are stored as separate evidence with timestamps, versions, and retry history.

A legal rule may require pre-reserved numbers, special gap handling, or a specific void process; the generic model must be configurable without inventing legal behavior.

### 32.38.6. Branch attribution

A document should capture:
- the owning Accounting Entity;
- the branch responsible for issuing/owning the commercial activity, where applicable;
- optional fulfillment/dispatch/receiving branch or warehouse;
- optional delivery destination;
- the effective attribution time and the identity/configuration version used.

These are not necessarily the same location. A sale may be issued by Branch A, fulfilled from Warehouse B, and delivered to Customer C. A purchase may be booked by a central office but received at Branch D. Preserve the distinctions instead of overwriting one generic `branch_id`.

Branch attribution on an issued document is a historical snapshot/reference. Later branch renaming, reassignment, closure, or organization restructuring must not rewrite the historical document. Corrections should retain the original attribution and record any corrected attribution through an authorized linked adjustment.

For an internal transfer between branches within one Accounting Entity, branch/warehouse movement is not by itself a sale, purchase, or new revenue/expense event. Inventory owns the physical movement; accounting consumes the appropriate valuation/financial facts.

### 32.38.7. Offline and multi-device numbering

Offline-first operation requires a hard distinction between a local document identity and a final sequential/legal number.

Recommended default:
- Create the immutable internal ID locally at draft creation.
- Assign a device/local sequence or temporary human-readable reference that is explicitly marked non-statutory and non-final.
- Synchronize the draft and its idempotency/source metadata.
- Allocate the authoritative sequential business number centrally (or through an explicitly designed authoritative allocator) when the document reaches the permitted issuance boundary.
- Return and persist the authoritative number on all synchronized devices without changing the document's internal identity.

This avoids two offline devices independently issuing the same sequential number. It may mean that an offline-created draft cannot be represented as a legally issued invoice until connectivity returns. The UI and workflow must make this limitation clear.

If the product must support legally valid offline issuance, evaluate only controlled alternatives after legal validation, such as preallocated non-overlapping number blocks per device/branch, a legally accepted device-specific series, or an authority-approved offline procedure. Such reservations require expiry/revocation policy, device identity binding, secure storage, tamper detection, unused-number reconciliation, and handling of lost/stolen devices. They must never be improvised by generating random-looking sequential numbers.

Offline synchronization must preserve the original local ID, source device, local creation time, authoritative server receipt time, numbering policy version, and eventual final number. Retries and replay must be idempotent. Conflicting drafts can be reconciled; two already-issued statutory documents cannot be silently merged or renumbered.

### 32.38.8. Multi-entity and cross-branch invariants

1. Every document has exactly one Accounting Entity owner.
2. Every branch reference is validated against the owning entity and effective date.
3. Branch series do not imply separate ledgers.
4. Internal IDs remain stable across devices, imports, and number-policy changes.
5. Display numbers are unique within their configured series scope.
6. Statutory identifiers are unique and validated according to their issuer's rules.
7. Number allocation and issuance are atomic and retry-safe.
8. Issued numbers are never silently reused or erased.
9. A correction retains a link to the original document and its original identifiers.
10. Cross-entity documents are separate records linked by an inter-entity transaction reference; they do not share one owner or one journal.
11. Branch, fulfillment location, warehouse, and delivery destination remain distinct.
12. Branch closure or reassignment does not rewrite historical attribution.

### 32.38.9. Recommended staged approach

For an initial release, implement stable internal IDs, entity-owned document records, configurable per-document-type display series, branch attribution independent of ledger ownership, atomic server-side sequence allocation, immutable issued numbers, and temporary offline references. Keep statutory invoice numbering behind a jurisdiction-specific adapter/policy and do not claim legal compliance until researched and tested.

Defer legally valid offline statutory issuance, multi-device preallocated legal number blocks, complex multi-entity coordinated series, and specialized branch statutory series until business need and authoritative legal requirements are established.


## 32.39. Capability-Scoped Authorization for Accounting Documents and Issuance (Proposed)

**Status:** Cross-cutting architecture proposal. It elaborates the agreed principle that organizational roles and specialist responsibilities are distinct; it does not approve a final permission matrix, separation-of-duties policy, offline authorization policy, or statutory issuance rule.

### 32.39.1. Authorization is an action decision, not a job title

Authorization should evaluate a specific subject, action, resource, and scope. A useful conceptual decision tuple is:

- **Subject:** authenticated person or explicitly registered service identity, together with active Organization membership and any specialist assignments;
- **Action:** a narrowly defined operation such as view, create draft, edit draft, submit for approval, approve, reject, issue, void, create correction, post, reverse, export, or administer policy;
- **Resource:** the target document, document type, workflow instance, numbering policy, Accounting Entity, or other protected object;
- **Scope/context:** Organization, Accounting Entity, Branch, document type, amount/value band where policy requires it, business capability, current state, effective time, device/session trust, and relevant transaction provenance.

A decision must be evaluated against current resource ownership and state, not merely against a user-supplied identifier or a role name. A grant to act in one Accounting Entity or Branch must not implicitly authorize the same action in another. Organization membership is not blanket access to every book or branch.

### 32.39.2. Separate access, action, approval, and posting permissions

Keep at least these permission families distinct:

1. **Record access:** discover, view, search, download, and export records. Read access may itself be field- or data-class restricted for sensitive financial, payroll, banking, or personal information.
2. **Preparation:** create drafts, edit permitted draft fields, attach evidence, and submit for review.
3. **Workflow decision:** approve, reject, return for correction, or delegate an approval within a defined authority limit.
4. **Legal/business issuance:** issue or finalize a commercial document and cross the configured issuance boundary.
5. **Accounting execution:** post, reverse, or reopen/reprocess a journal under the relevant accounting controls. Commercial document issuance must not automatically imply journal-posting authority.
6. **Administration:** manage memberships, role assignments, permission policies, approval limits, numbering policies, and entity/branch configuration. These are privileged actions and should not be bundled into ordinary document permissions.

A user may hold one family without the others. In particular, viewing a document does not imply editing; editing does not imply approval; approval does not necessarily imply issuance; issuance does not imply journal posting; and document access does not imply authority to execute a receipt, payment, or bank movement in Treasury.

### 32.39.3. Role bundles and explicit capability grants

Organizational roles (for example owner, manager, employee) describe the person's relationship to the Organization. Specialist assignments (for example accountant, cashier, sales officer, purchasing officer, auditor) describe work responsibilities. Neither should directly hard-code unrestricted access.

Use role bundles as convenient collections of granular permissions, with effective grants scoped to the relevant Organization, Accounting Entity, Branch, capability, and action. Allow explicit exceptional grants where needed, but require a reason, grantor, effective period, and audit history. Avoid an unbounded global administrator role for routine work. A role change must not silently expand access across all entities or branches.

A permission-policy version should be identifiable so that a workflow decision can record which policy was evaluated. Policy changes should apply prospectively unless a controlled re-evaluation is explicitly required; they must not rewrite the audit meaning of completed actions.

### 32.39.4. Document-action lifecycle and state guards

The document's state machine and authorization policy are complementary controls. A permitted actor cannot perform an action that is invalid for the document's current state, and a valid state transition must still be denied when the actor lacks authority.

Candidate action boundaries include:

- create draft;
- edit draft or attach evidence;
- submit for approval;
- approve/reject/return;
- issue/finalize;
- void/cancel under permitted conditions;
- create linked credit/correction/replacement document;
- post or reverse accounting entries;
- export or disclose records.

Enforce state transition, entity ownership, scope, required evidence, approval outcome, numbering-policy validity, and permission checks within the same authoritative server-side command/transaction where practical. Do not rely on hiding UI buttons or client-side checks. Every command must be re-authorized at execution time.

### 32.39.5. Approval limits and separation of duties

Approval policy may depend on document type, value, risk, entity, branch, and action. Candidate controls include amount bands, dual approval, designated approver groups, and restrictions on self-approval.

For higher-risk actions (for example high-value adjustments, voiding issued documents, changing numbering policy, changing approval limits, or privileged access grants), recommend separation between initiator and approver where the business policy requires it. The system should support configurable separation-of-duties rules and record any permitted exception with reason and authority.

Do not impose an impractical universal two-person rule on every small-business action. A sole proprietor or very small shop may need an explicitly configured owner-operated mode. Such a mode should be transparent, auditable, and subject to any applicable legal or statutory requirements; it must not silently weaken controls for larger organizations. Whether the same person may create, approve, issue, and post a given document class remains a policy decision, not a universal assumption.

### 32.39.6. Numbering and issuance are one protected boundary

Final number allocation is not a free-standing permission that allows a user or client to consume numbers. The issuance command should:

1. authenticate the actor and resolve the current entity/branch scope;
2. re-evaluate issue authority and any required approval/separation-of-duties conditions;
3. validate document state, required fields/evidence, active numbering-policy version, and statutory adapter prerequisites where applicable;
4. allocate the authoritative number atomically under the numbering-series concurrency rule;
5. persist the immutable issued snapshot, number association, actor, policy version, approval evidence, and audit/outbox records in one transaction boundary;
6. return the same result on idempotent retry rather than consuming another number.

A denied or invalid issuance attempt must not consume a number unless a documented legal or allocator rule explicitly requires reservation/consumption. No user-facing client or offline device may bypass the authoritative issuance command by writing directly to a sequence/counter.

Changing numbering policies, opening/closing series, or granting issuance authority should be separate privileged actions with their own authorization and audit evidence.

### 32.39.7. Offline authorization and synchronization

Offline-first clients need a local authorization snapshot to continue permitted work, but cached permissions are not equivalent to current server authority. The proposal is to:

- cache only the minimum scoped grants and policy version needed for explicitly allowed offline operations;
- bind the cache to user, device, Organization, Accounting Entity, Branch, and expiry/lease metadata;
- permit low-risk reversible preparation (such as local draft creation and draft edits) only within the configured lease and capability scope;
- record the authorization snapshot/version, device identity, local time, and eventual server receipt time with each queued command;
- re-authorize every synchronized command on the server and distinguish accepted, rejected, conflicted, and needs-review outcomes;
- prevent stale cached grants from authorizing privileged administration, policy changes, high-risk approvals, money movement, or statutory issuance unless a separate legally and technically validated offline authority mechanism exists;
- support revocation, device loss, lease expiry, clock anomalies, and replay without silently accepting an action that was unauthorized at its authoritative execution point.

The product must define user-visible behavior when an offline action is later rejected: preserve the local evidence and draft, explain the rejection, and provide a controlled resolution path; never silently discard or silently promote the action to an issued/posted state.

### 32.39.8. Audit and authorization evidence

For each sensitive command, preserve sufficient evidence to reconstruct both the business action and the authorization decision. Candidate audit attributes include actor/service identity, action, target and immutable document ID, Organization/Accounting Entity/Branch, before/after state or linked event, grant/role assignment and policy version, approval chain, decision result, reason/exception, device/session identity, local and authoritative timestamps, correlation/idempotency key, and related numbering-series version.

Audit records should be append-only to ordinary application roles and protected against unauthorized alteration. A rejected attempt may also be recorded where security policy requires it, without leaking sensitive record details to an unauthorized user. Avoid storing credentials, access tokens, or unnecessary personal data in audit payloads.

### 32.39.9. Integration identities and external commands

Marketplace, bank/PSP, tax, and synchronization adapters should use narrowly scoped service identities rather than impersonating a human user or receiving broad interactive-user permissions. Service grants should be limited by integration, event/command type, Accounting Entity or platform scope, source provenance, and permitted lifecycle transition. Validate signatures/credentials, replay protection, idempotency, schema/version, and source ownership independently from human authorization.

An external event that is valid evidence is not automatically an instruction to issue a statutory invoice or post a journal. The receiving domain must validate the contract and apply its own state and accounting rules. Human approval requirements, where applicable, must remain explicit.

### 32.39.10. Acceptance and security invariants

At minimum, tests should prove:

1. Organization membership alone grants no access to every Accounting Entity or Branch.
2. Read, create, edit, approve, issue, post, reverse, export, and administer are independently enforceable.
3. A user authorized in one entity/branch cannot act in another by changing a request identifier.
4. Invalid document state blocks an action even when the user has the nominal permission; missing permission blocks a valid transition.
5. Approval thresholds and separation-of-duties rules are enforced server-side, including concurrent approval/issuance attempts.
6. A user without issuance authority cannot consume a final number through UI, API, retry, direct client call, or offline replay.
7. Issuance, number allocation, immutable snapshot, audit, and outbox evidence are atomic and idempotent.
8. Revoked/expired offline grants cannot authorize privileged actions after synchronization; permitted drafts remain recoverable and auditable.
9. Service identities cannot impersonate users or exceed their source-specific scopes.
10. Permission changes, delegated grants, exceptions, and administrator actions are themselves authorized and audited.
11. Small-business owner-operated policy and larger-organization separation-of-duties policy can both be represented without changing ledger ownership.
12. Historical authorization evidence remains interpretable after role or policy changes.

### 32.39.11. Recommended staged design

Design the authorization model now around granular action permissions and explicit entity/branch scope, even if the first release exposes only a small number of role templates. Start with server-side authorization, a versioned policy/grant model, auditable role assignments, separate issue/post permissions, and safe offline draft permissions. Add configurable approval matrices, amount limits, delegated authority, advanced field-level restrictions, and legally validated offline issuance as later capabilities according to validated needs.

No final role catalogue, default approval threshold, universal self-approval rule, offline lease duration, or statutory issuance policy is fixed by this proposal.


## 32.40. Approved Logical Boundaries for Party Management and AR/AP (2026-11-25)

**Decision status:** Approved at logical bounded-context level under the product owner's explicit delegation of high-sensitivity approvals. Physical deployment and detailed policies remain open. See PRODUCT_DECISIONS.md §18 and OPEN_DECISIONS.md §40.

### 32.40.1. Party Management — canonical counterparty identity

Party Management is a distinct business capability responsible for canonical identity and shared master data for people and organizations that participate in business transactions. It must work for counterparties who are not users, customers, stores, or members of PinMarket.

It is not the authentication/accounts capability. Authentication answers who can sign in; Party Management answers which person or organization is the business counterparty. A person may have a login identity and one or more business-party relationships, but neither identity should be inferred from the other or forced to share a lifecycle.

Party Management owns canonical party identity and the identity-resolution lifecycle. It may own or expose shared, non-financial profile attributes and explicit party-role relationships. The exact schema, attribute stewardship, deduplication, merge/split workflow, external identifiers, privacy/retention rules, and whether it is a separate Django app remain to be designed.

### 32.40.2. Party role versus organization-scoped financial account

A Party can act in multiple roles (customer, supplier, employee, owner, platform, PSP, or another configured role). Role is contextual and must not create a duplicate canonical identity.

AR/AP owns the financial relationship between an organization/accounting entity and a referenced Party: customer/supplier account settings, terms, approved credit-related attributes if enabled, open items, advances, unapplied balances, allocations, due dates, and aging. Financial relationships must be tenant/entity scoped and must not be treated as global Party attributes.

### 32.40.3. AR/AP — authoritative open-item lifecycle

AR/AP is the sole logical owner of:

- customer/debtor receivable open items;
- supplier/creditor payable open items;
- advances, deposits, and unapplied/on-account balances;
- allocation, unallocation, reallocation, and settlement status;
- due dates, aging, statements, and open-item operational reconciliation;
- provenance links from each open item to its commercial/accounting source and any later settlement relationships.

An open item may exist before any money movement. A confirmed Treasury movement may exist before identification or allocation. Neither fact should be fabricated from the other.

### 32.40.4. Domain ownership and contracts

| Domain/capability | Owns | Must not own |
|---|---|---|
| Party Management | Canonical counterparty identity, shared master profile, identity resolution, contextual party-role references | Login credentials; customer/supplier balances; receipts/payments; GL |
| Sales | Sales quotations/orders/invoices/credit notes and commercial lifecycle | AR/AP allocation ledger; confirmed bank/cash movement; GL |
| Purchasing | Purchase orders/supplier invoices/debit notes/returns and commercial lifecycle | AP allocation ledger; confirmed bank/cash movement; GL |
| Treasury | Receipt/payment documents, tender components, execution attempts, instruments/custody, confirmed money movements, cash/bank/provider reconciliation | Commercial invoice ownership; open-item allocation; customer/supplier balance authority; GL |
| AR/AP | Organization-scoped open items, advances, unapplied amounts, allocations/unallocations, aging and subledger reconciliation | Canonical Party identity; commercial source documents; money custody/execution; GL policy/journals |
| Accounting Core | Recognition policy, posting eligibility, account-role mapping, periods, journal entries, general ledger and control-account reconciliation | Operational receipt/payment execution; commercial document lifecycle; day-to-day open-item allocation |
| PinMarket integration | Authorized marketplace source facts and stable external references under versioned contracts | Private Party master ownership, store-wide AR/AP, private ledgers, or accounting document lifecycle |

Cross-context interaction uses versioned APIs/events/commands and stable identifiers. No context directly writes another context's private tables. Each receiving context validates source provenance, authorization, tenant/entity scope, schema version, idempotency, and lifecycle eligibility.

### 32.40.5. Accounting and Treasury interaction

AR/AP allocation changes the settlement relationship and remaining open balance; it does not create another receipt/payment movement. Treasury confirms what money moved and where; AR/AP decides which eligible open items that movement settles. Accounting Core decides whether and how source recognition, movement, allocation, or reclassification affects the GL under approved policy.

The subledger-to-GL contract must support traceability and reconciliation without making AR/AP the journal owner or making the GL the operational allocation engine. Any control-account reclassification caused by advances, unidentified balances, cross-currency differences, or other exceptions requires an explicit accounting event/policy rather than an implicit side effect of allocation.

### 32.40.6. PinMarket independence and privacy

The standalone accounting product must create and manage counterparties without PinMarket accounts or membership. Marketplace-originated transactions may reference a known Party or use a controlled identity-resolution workflow, but marketplace integration must not silently create duplicate parties or grant PinMarket access to private customer/supplier relationships.

PinMarket accounts, stores, and orders retain their previously approved ownership. A PinMarket order event may supply the minimum authorized commercial facts required for accounting; it does not transfer order lifecycle, Party master, AR/AP, or GL ownership to PinMarket.

### 32.40.7. Initial implementation topology — deliberately constrained decision

The approved architecture is a modular monolith with distinct bounded contexts, domain models, application commands, repository/table ownership, and contract tests. This supports local/offline transactional integrity and avoids premature distributed-transaction complexity.

This does **not** approve:
- a separate AR/AP or Party Management microservice;
- a separate database or independent deployment;
- a specific Django app name or package structure;
- unrestricted shared-table access across contexts.

Revisit deployment separation only when demonstrated security, scaling, availability, data-residency, team-ownership, or release-cadence requirements justify its cost and the Offline-First synchronization consequences are understood.

### 32.40.8. Invariants and acceptance criteria

1. A counterparty can exist without a login, PinMarket membership, customer account, or supplier account.
2. One canonical Party may hold multiple roles without duplicated identity records.
3. Organization/entity-specific financial settings and balances are not stored as global Party facts.
4. Every open item has one authoritative AR/AP owner, a stable Party reference, an owning organization/entity, currency, source lineage, and a controlled lifecycle.
5. Sales and Purchasing remain authoritative for their commercial documents; AR/AP receives eligible source facts through explicit contracts.
6. Treasury remains authoritative for confirmed money movements; a pending instruction or screenshot is not a confirmed movement.
7. One confirmed movement can be allocated across multiple open items and one open item can receive multiple allocations, subject to atomic limits and currency/party policy.
8. Allocation/unallocation never duplicates the underlying money movement or revenue/expense recognition.
9. Accounting Core remains the only owner of journal posting and GL history; subledger balances reconcile to mapped control accounts.
10. Cross-domain commands are tenant/entity scoped, authorized, versioned, idempotent, auditable, and safe under concurrent retries.
11. Local standalone operation remains possible without PinMarket connectivity; private Party and AR/AP data are not exported by default.
12. The same logical contracts can serve retail, wholesale, and hybrid businesses without separate accounting cores.

### 32.40.9. Decisions deliberately left open

- Exact Party schema, shared-profile attributes, identifiers, deduplication, merge/split, and data-quality stewardship.
- Relationship between login identity, staff membership, and Party identity; no automatic one-to-one mapping is assumed.
- Party role taxonomy and organization-scoped relationship lifecycle.
- AR/AP account dimensions by organization, Accounting Entity, branch, currency, role, or control-account class.
- Exact events and recognition gates that create receivable/payable open items, including invoice issue, delivery, acceptance, tax point, and accrual scenarios.
- Customer/supplier opening balances, migration, verification, and cutover.
- Allocation eligibility, third-party payer/beneficiary authority, cross-currency rules, discounts, withholding, write-offs, and approval policy.
- Exact subledger-to-GL event contract, control-account mapping, and reconciliation timing.
- Iranian legal, tax, e-invoice, cheque/Sayad, privacy, and retention requirements.
- First-release scope and any later physical deployment split.

**Next design step:** specify the AR/AP open-item lifecycle and source contract: who may propose an item, which source events make it eligible, how it is validated and versioned, how corrections/credit notes/returns affect it, and how it is posted/reconciled without prematurely deciding the final journal accounts. Then resume Treasury posting patterns in §§32.25–32.26.


## 32.41. AR/AP Open-Item Lifecycle and Source Contract (Proposed; 2026-11-25)

**Status:** Proposed domain contract for review and further refinement. The AR/AP bounded-context ownership itself is approved in §32.40. This section does not approve revenue/expense recognition timing, tax-point rules, account mapping, final journal entries, or statutory treatment.

### 32.41.1. Purpose and governing separation

An **Open Item** is an organization-scoped, party-linked financial claim or obligation that remains to be settled, credited, adjusted, or otherwise resolved. It is not the commercial invoice itself, a Treasury movement, an allocation, or a journal entry.

Keep five facts separate:

1. **Commercial source fact:** Sales or Purchasing owns the invoice, credit note, return, debit note, or other commercial document and its lifecycle.
2. **Recognition/eligibility decision:** the source domain and applicable accounting policy determine whether the commercial fact is eligible to create a receivable/payable open item. A document's existence, draft, print, order, or dispatch alone must not be assumed to satisfy this gate.
3. **Open Item:** AR/AP owns the financial claim/obligation and its remaining settlement state.
4. **Money movement:** Treasury owns confirmed receipts/payments and their evidence.
5. **Accounting recognition and GL:** Accounting Core independently determines posting eligibility and owns the resulting journals.

An event may therefore create an eligible Open Item without any receipt/payment. A confirmed receipt/payment may exist without an identified or allocated Open Item. Neither event should fabricate the other.

### 32.41.2. Proposed aggregate and identity

The AR/AP aggregate should have a stable immutable internal ID and, at minimum, these dimensions:

- Organization ID and owning Accounting Entity ID; branch attribution only where the approved policy requires it;
- Party ID and the relevant contextual role/relationship (for example customer/debtor or supplier/creditor);
- open-item kind/direction and source document type;
- immutable source document ID, source line/reference where applicable, source revision/version, and source event ID;
- original amount, currency, currency precision, and sign/direction represented consistently;
- effective/due dates and payment terms as supplied/validated under policy;
- creation provenance, source system, source contract version, and recognition/eligibility evidence reference;
- current aggregate version and lifecycle/control flags;
- correlation ID and idempotency identity.

Do not copy the entire source document or its private attachments into AR/AP by default. Store stable references and the minimum immutable source snapshot needed for financial traceability and offline operation, subject to privacy and retention policy.

### 32.41.3. Source command/event contract

Sales and Purchasing remain authoritative producers. A candidate versioned event/command, such as **EligibleOpenItemProposed**, should carry:

- event ID, schema/contract version, producer domain, producer document ID and immutable revision;
- source event type and source lifecycle state;
- Organization and Accounting Entity identifiers, plus branch attribution when applicable;
- Party ID, contextual role, and any validated third-party debtor/creditor reference;
- item direction/kind, source amount, currency, line or document allocation basis, and permitted rounding metadata;
- effective date, proposed due date, terms reference, and relevant delivery/acceptance evidence references where applicable;
- recognition/eligibility policy reference and decision provenance, without asking AR/AP to invent the recognition rule;
- correlation ID, causation ID, producer sequence/revision, and idempotency key;
- actor/service identity and authorization/audit evidence appropriate to the originating command.

AR/AP validates producer identity and contract version, source ownership, tenant/entity scope, Party reference, supported source type, amount/currency validity, required evidence, source revision, and duplicate/replay status. It may accept, reject, or route to review. Acceptance creates the AR/AP record and an auditable outcome; it does not itself authorize a GL posting.

### 32.41.4. Source-to-open-item cardinality

Do not assume one document always equals one open item. Support the following as explicit, policy-governed shapes:

- one eligible source document creating one open item;
- one document creating multiple items when legally/commercially distinct parties, currencies, installments, or independently settleable obligations require it;
- multiple source lines aggregated into one item only when debtor/creditor, currency, due basis, and settlement semantics are compatible;
- partial fulfillment or staged recognition creating separate eligible items/events when the approved recognition policy requires it.

Each item must retain source-lineage links sufficient to explain its amount. Never aggregate across different Parties, currencies, Accounting Entities, or incompatible settlement conditions merely to simplify screens.

### 32.41.5. Corrections, credit notes, returns, and source revisions

The source domain owns commercial correction and return documents. AR/AP must not silently overwrite the original source amount or erase its history.

Preferred candidate model:

- retain the original Open Item and its source lineage;
- represent a credit note, debit note, return, approved adjustment, or reversal as a separate linked open-item/adjustment fact with its own source ID and provenance;
- apply that credit/debit against eligible open items through an explicit allocation/adjustment relationship;
- if a source item was never accepted, a corrected source revision may supersede the rejected proposal under a deterministic revision rule;
- if an accepted item has already been allocated, posted, or otherwise acted upon, a source amendment must not mutate it in place; require linked compensating records and the relevant Treasury/Accounting Core consequences.

A source cancellation is not automatically an AR/AP deletion. The receiving context evaluates whether the item is still untouched and whether a permitted void is possible; otherwise preserve the original and create a controlled compensating record. The legal and accounting treatment of each correction remains policy-dependent.

### 32.41.6. Open balance and lifecycle representation

Do not store a freely editable remaining balance as an independent truth. Derive the remaining eligible amount from the original accepted amount plus/minus accepted adjustments and allocations/unallocations, using exact currency precision and an auditable ledger of relationships.

Keep lifecycle/control state separate from settlement balance. Candidate operational states include:

- pending review (where evidence or identity needs human resolution);
- open;
- partially settled;
- settled;
- on hold/disputed;
- under correction/reversal review;
- voided only when permitted by source state and downstream history.

The precise state machine and whether some labels are derived read-model statuses remain to be finalized. A settled item can later become open again only through a new evidenced reversal/unallocation/return workflow, not by editing its status field.

### 32.41.7. Allocation boundary

AR/AP owns allocation between eligible open items and confirmed eligible Treasury movement amounts or other authorized credit items. Allocation must reference both sides and record amount, currency, effective date, actor/authorization, reason, evidence, expected versions, and idempotency key.

Allocation invariants:

- never allocate beyond the eligible unallocated source amount or remaining target balance;
- enforce Party/debtor/creditor and Accounting Entity compatibility, unless explicit third-party authority or cross-entity policy permits an exception;
- do not silently mix currencies; cross-currency allocation requires a separately approved FX contract;
- make multi-item allocation atomic or explicitly record partial acceptance as separate outcomes;
- unallocation reverses the allocation relationship, not the original receipt/payment movement;
- allocation does not create a second cash/bank movement or repeat revenue/expense recognition;
- overpayments, advances, unidentified funds, discounts, withholding, fees, and write-offs remain typed facts rather than silently altering the payment or open-item amount.

### 32.41.8. Idempotency, ordering, and concurrency

The producer idempotency key must be stable across retries and scoped to producer + source document + source revision/event purpose. Repeated delivery of the same event returns the same accepted/rejected outcome and must not create a second Open Item.

Track source revisions and event sequence. An older event arriving after a newer revision must not overwrite newer state. An unknown outcome is queried by idempotency/correlation identity before retry. Conflicting revisions are quarantined for review rather than guessed.

Allocation and adjustment commands must lock affected Open Items and eligible movement/credit sources in a deterministic order, re-read balances and versions under lock, then validate and commit atomically. Return explicit outcomes such as accepted, duplicate, stale/conflict, insufficient remaining amount, rejected, or needs review. Persist the command outcome, allocation ledger, audit evidence, and outbox event in one local transaction boundary where possible.

### 32.41.9. Offline-first behavior

Offline clients may prepare local draft/open-item proposals and capture evidence within a scoped authorization lease. A locally created item is **provisional and device-local** until the authoritative AR/AP acceptance command succeeds during synchronization. It must not be represented as a server-confirmed balance, final statement amount, issued statutory document, or posted journal.

Synchronization must preserve original device command ID, actor/device identity, local timestamp, policy/grant version, source revision, and server receipt/decision time. The server revalidates source ownership, permissions, current item version, idempotency, and eligibility. Rejection or conflict preserves the local draft/evidence and provides a resolution workflow; it must not silently discard or silently accept the proposal.

Offline allocation against a locally known balance may be represented as a provisional intent only. Final allocation authority requires a server-side concurrency check unless a separately validated offline authority/lease model is approved. This is especially important when multiple devices can act on the same Party balance.

### 32.41.10. Security, audit, and privacy

Every create/propose, accept/reject, adjust, hold/release, allocate/unallocate, void, and export action is scoped to Organization and Accounting Entity and checked against capability-level authorization. Party visibility does not imply access to every financial relationship or open item.

Audit evidence should preserve actor/service identity, source and target IDs, before/after versions, action/result, reason, policy/contract version, device, timestamps, correlation/idempotency identity, and approval evidence where applicable. Ordinary application roles must not be able to rewrite historical allocation or source lineage.

Do not expose one store's private customer/supplier relationships to PinMarket or another store by default. Marketplace integration receives only the minimum authorized transaction facts and references needed for the platform's own purpose.

### 32.41.11. Subledger-to-GL reconciliation contract

AR/AP owns operational open-item balances; Accounting Core owns GL control-account balances. A versioned accounting-relevant event/read contract must allow reconciliation by Accounting Entity, control-account role, currency, period, and source lineage.

Reconciliation must identify:
- accepted AR/AP movements not yet posted when posting is required;
- posted journals with missing or mismatched AR/AP source references;
- subledger totals versus mapped GL control-account totals;
- timing differences, late events, rejected postings, reversals, and period-close exceptions.

A mismatch is an exception to investigate, not permission to force-adjust either ledger. Any correction must be an authorized, traceable event in the owning context. Allocation alone may be subledger-only, or may trigger a reclassification in specific cases; the exact accounting effect is deliberately left to Accounting Core policy.

### 32.41.12. Acceptance scenarios

At minimum, later contract tests should prove:

1. Duplicate source delivery creates one Open Item and returns the original outcome.
2. An older source revision cannot overwrite a newer accepted revision.
3. Draft, unissued, or otherwise ineligible source documents cannot create an authoritative Open Item merely by being present.
4. A valid invoice/obligation may create an Open Item without a payment movement.
5. A confirmed receipt/payment may remain unidentified or unapplied without inventing an Open Item.
6. A credit note/return creates a linked compensating fact and does not mutate the original accepted item.
7. Partial allocation leaves the exact residual; over-allocation is rejected under concurrency.
8. One receipt can be allocated across multiple eligible items and multiple receipts can settle one item without duplicating money movements.
9. Cross-Party, cross-entity, and cross-currency allocation is denied unless an explicit policy and authority permit it.
10. Unallocation restores the open balance without reversing the original Treasury movement.
11. Offline proposals remain provisional until server acceptance; rejected drafts and evidence remain recoverable.
12. Subledger-to-GL mismatches are surfaced with source lineage and cannot be hidden by editing balances.

**Next step:** refine the producer-specific contracts for Sales and Purchasing, then define allocation command semantics and the AR/AP-to-Accounting Core posting/reconciliation event boundary. Keep recognition timing, account mapping, tax treatment, and statutory requirements open pending separate policy review and authoritative research.


## 32.42. Producer Contracts and Allocation Command Semantics (Proposed; 2026-11-25)

**Status:** Proposed contract design. It builds on approved domain ownership (§32.40) and the proposed Open Item lifecycle (§32.41). It does not approve recognition timing, tax treatment, account mapping, journal entries, or cross-currency settlement policy.

### 32.42.1. Producer-specific responsibilities

**Sales → AR/AP (customer/debtor items)**

Sales remains authoritative for customer-facing sales documents, credit notes, and returns. It may propose a receivable only through a versioned eligibility event after its own document-state and evidence gates are satisfied. The event should identify seller/accounting entity, debtor Party, sales document and revision, sales channel, eligible amount basis, currency, due-date/terms snapshot, source lines, and relevant fulfillment/acceptance evidence where required by the approved recognition policy.

A PinMarket order is not automatically a Sales invoice or an AR/AP receivable. The accounting product's marketplace adapter supplies authorized order/fulfillment/settlement facts to the store's Sales workflow; Sales determines the store-owned commercial document and eligibility event. The adapter must preserve marketplace order/line/fulfillment references and deduplicate repeated platform events.

**Purchasing → AR/AP (supplier/creditor items)**

Purchasing remains authoritative for purchase documents, supplier invoices, debit notes, and purchase returns. It may propose a payable only after the applicable source/document/evidence gates have been met. The event identifies buying Accounting Entity, supplier Party, supplier document and revision, source lines, eligible amount basis, currency, due terms, and relevant receipt/acceptance evidence where policy requires it.

A purchase order, goods receipt, supplier invoice, and payment instruction are distinct facts. None should automatically be substituted for another as the payable-recognition trigger. GRNI/accrual and invoice matching may require separate typed open-item kinds and must be designed with accounting policy.

**Treasury → AR/AP (settlement-source facts)**

Treasury publishes a confirmed, immutable movement fact only after its method-specific confirmation gate is satisfied. The contract includes movement ID, owning entity, movement direction, confirmed amount/currency, effective/value/booking dates, cash/bank/provider account reference, source instrument/provider/bank reference, counterparty identity if known, evidence references, reversal/return links, and stable event/idempotency identity.

An instruction, payment request, screenshot, provider authorization, or pending callback is not a confirmed movement. Unknown outcomes must be reconciled before retry. Treasury does not decide which open item the movement settles.

**PinMarket → accounting integration**

PinMarket remains owner of marketplace order lifecycle and platform-side settlement statement source. It sends versioned, minimum-necessary source facts to the accounting integration boundary. The adapter validates provenance and maps those facts into the accounting product's Sales/Treasury workflows; AR/AP does not read PinMarket private tables or treat an order event as an automatically recognized receivable.

For a marketplace-mediated sale, the store's books and PinMarket's own books are distinct accounting scopes. The seller's receivable/settlement claim, platform commission, platform-held funds, and payout obligation must not be collapsed into one Party balance or one ledger. Their exact legal/accounting classification remains open.

### 32.42.2. Common source envelope and producer extensions

Use a shared envelope for correlation and delivery guarantees, with producer-specific payloads rather than a universal document schema. The envelope should include contract name/version, event ID, producer identity, source aggregate ID/revision, event sequence, occurred/recorded timestamps, Organization/Accounting Entity scope, correlation/causation IDs, idempotency key, and provenance/authentication metadata.

Sales, Purchasing, and Treasury extensions must define their own required evidence and lifecycle semantics. Unknown optional fields may be ignored only where the contract's compatibility rules permit; unknown event types or unsupported major versions must be rejected or quarantined, never guessed.

### 32.42.3. Proposed allocation source model

AR/AP should model an **Allocatable Source** as an explicit reference to a confirmed Treasury movement amount or an eligible credit/open-item amount that can settle one or more target open items. It is not a second money movement and does not transfer Treasury ownership of the underlying movement.

For a Treasury movement, AR/AP records the source reference, eligible amount/currency, counterparty/Party linkage where established, and the amount already allocated. The underlying evidence, account, movement status, and reversal/return lifecycle remain Treasury-owned.

Unidentified or disputed movements remain unavailable for ordinary allocation until a controlled identification/review workflow supplies the necessary Party/debtor/creditor authority. A customer advance or supplier advance may be represented as an explicit credit open item; applying it to a later invoice is an allocation/reclassification workflow, not a new receipt/payment.

### 32.42.4. AllocateOpenItems command

Prefer a single conceptual command with typed source variants rather than separate, subtly inconsistent allocation engines:

- source kind and immutable source reference (confirmed Treasury movement or eligible credit/open item);
- Organization and Accounting Entity;
- Party identity and contextual debtor/creditor role;
- one or more target Open Item IDs and allocation amounts;
- currency and effective date;
- actor/service identity, capability authorization, approval evidence where required, reason, and supporting evidence;
- expected source and target versions;
- command ID/idempotency key, correlation ID, and client/device identity for offline-originated commands.

A command may request several allocations. The default candidate behavior is all-or-nothing atomic acceptance for the requested set. If partial success is desired, the caller must submit separate commands or explicitly use a contract-defined partial mode; silent partial allocation makes retry and user interpretation unsafe.

### 32.42.5. Validation and outcomes

Before committing, AR/AP validates:

1. source exists, is confirmed/eligible, belongs to the same authorized entity scope, and has sufficient unallocated amount;
2. every target exists, is eligible and not voided/blocked, belongs to the permitted Party and entity relationship, and has sufficient remaining amount;
3. currency matches exactly under the initial conservative policy; no implicit FX conversion or rounding tolerance is allowed;
4. third-party payer/beneficiary allocation has explicit authority and evidence;
5. actor has allocation permission and any required approval is valid for the current policy version;
6. expected versions are current and source/target balances remain sufficient under lock;
7. command identity is not a replay with a different payload.

Return a durable outcome such as accepted, duplicate (with original result), rejected, stale/conflict, insufficient source amount, target no longer eligible, or needs review. Do not silently rewrite requested amounts to fit available balances.

### 32.42.6. Atomicity, concurrency, and audit

Lock the allocatable source and all target open items in a deterministic global order, re-read versions and derived balances, validate the complete command, and commit allocation rows, source/target version updates, audit evidence, command outcome, and outbox event in one transaction boundary.

Enforce database-level uniqueness for the idempotency scope and stable allocation IDs. Concurrent attempts against the same source or target must not over-allocate. Deadlock/serialization failures may be retried only with the same command identity and deterministic lock order.

Unallocation is a separate authorized command referencing the original allocation ID, reason, actor, expected versions, and idempotency identity. It appends a reversal relationship and restores available/open amounts; it never deletes the original allocation or reverses the Treasury movement. Reallocation is a new command and new allocation lineage.

### 32.42.7. Accounting Core interaction

After allocation, AR/AP publishes an allocation fact with source and target references, amounts/currency, versions, effective date, and correlation identity. Accounting Core evaluates whether the allocation is GL-neutral under the approved account/control policy or requires a reclassification event (for example, applying an advance or resolving a suspense classification).

AR/AP must not directly create or edit journals. Accounting Core must not infer a cash/bank movement from an allocation event. Reversal/unallocation emits a linked compensating fact for Accounting Core to evaluate; it does not erase the prior accounting history.

### 32.42.8. Offline and multi-device allocation

Offline clients may create a provisional allocation intent with source/target snapshots and expected versions. It must be visibly provisional and must not change the authoritative server balance or final statement until accepted. On sync, the server repeats all validation and locking; stale balances produce a conflict requiring user resolution.

A device must never assume that a locally cached balance is exclusively available. Offline final allocation, offline movement confirmation, and offline authority over shared funds remain excluded from the initial contract unless a later, explicit, risk-reviewed mechanism proves safe under multi-device concurrency and revocation.

### 32.42.9. Acceptance scenarios

1. Sales and Purchasing can each submit eligible open-item facts without direct writes to AR/AP storage.
2. A marketplace order alone cannot create a store receivable without the accounting product's Sales eligibility decision.
3. Treasury pending instructions and unknown outcomes cannot be allocated as confirmed funds.
4. A confirmed movement can remain unidentified/unapplied and later be linked without a second movement.
5. One source can settle multiple targets; multiple sources can settle one target; residuals remain exact.
6. Two concurrent commands cannot allocate more than source availability or target remaining amount.
7. Same idempotency key and payload returns the original result; same key with different payload is rejected.
8. A stale source/target version returns conflict without partial mutation.
9. Unallocation appends reversal history and never deletes the original allocation or movement.
10. Offline intent remains provisional and is rejected safely when another device consumes the available balance first.
11. Allocation facts reach Accounting Core once and are evaluated under its policy; no duplicate journal or money movement is created.
12. Cross-Party, cross-entity, and cross-currency requests are denied absent explicit future policy and authority.

**Next design step:** formalize the allocation ledger's data invariants and the exact event boundary with Accounting Core; then continue the supplier payment, transfer, refund/chargeback, and marketplace settlement posting patterns.


## 32.43. Allocation Ledger Invariants and AR/AP–Accounting Core Reconciliation Boundary (Proposed; 2026-11-25)

**Status:** Proposed design. It defines data-integrity and event-boundary candidates, not final journal policy, account mapping, or recognition rules.

### 32.43.1. Append-only allocation ledger

Each accepted allocation is an immutable relationship between one eligible Allocatable Source and one eligible Open Item target. A multi-target command creates multiple allocation rows under one command/batch identity, but each row remains independently traceable.

Each row records immutable Allocation ID and command/batch ID; Organization and Accounting Entity; source kind/ID/version; target Open Item ID/version; amount/currency; effective and recorded timestamps; actor/service, authorization, approval evidence, reason, device, correlation/idempotency identities; contract version; and audit/outbox references.

Never update or delete a committed allocation to represent a correction. Use an append-only Allocation Reversal referencing the original allocation, with full or partial reversal amount, reason, actor/authorization, effective date, and idempotency identity. A later allocation is a new relationship, not reuse of the old row.

### 32.43.2. Balance equations and invariants

For each allocatable source:

available source = eligible source amount − net allocated source amount.

For each Open Item target:

remaining target = eligible target amount − net allocated target amount.

Net allocated amount is accepted allocations less accepted reversals, in the same currency and under applicable effective-date/period rules. Use exact decimal or currency-minor-unit arithmetic at defined currency precision; binary floating point is prohibited.

At every committed transaction boundary: available source and remaining target must be non-negative; reversals cannot exceed the original allocation; a reversal references an accepted allocation; source and target currencies match under the initial conservative proposal; source and target belong to a permitted Organization/Accounting Entity and compatible Party relationship; and every amount is traceable to a source event and durable command outcome.

Displayed balances may be materialized projections, but the append-only allocation/reversal ledger is the audit source of truth. Rebuild jobs must recompute projections and detect drift.

### 32.43.3. Source and target compatibility

Candidate source kinds include confirmed customer receipts, confirmed supplier payments, approved customer/supplier advance credits, credit/debit adjustment items, and other explicitly authorized settlement credits. Each kind defines direction, counterparty role, eligible amount, confirmation gate, reversal behavior, and whether it may be allocated, refunded, or both.

A source is not eligible merely because a similarly named document exists. A customer receipt requires a confirmed Treasury movement; a credit note requires its own accepted commercial/AR/AP lifecycle; an advance requires a valid originating fact.

Do not assume payer equals debtor or beneficiary equals creditor. Third-party settlement requires explicit authority and evidence. Cross-entity netting, intercompany settlement, cross-currency allocation, and platform-wide netting are excluded unless separately designed and approved.

### 32.43.4. Concurrency and database enforcement

Lock source availability and all target Open Items in one deterministic global order, re-read authoritative versions and balances, validate the whole batch, and commit allocation rows, version updates, audit evidence, command outcome, and outbox event atomically.

Enforce uniqueness for command idempotency and allocation identity. Database constraints protect positive amounts, valid currency references, and unique reversal identities; cross-row balance inequalities require transactional locking/validation and, where feasible, deferred or trigger-level safeguards. Client-side balance checks are never authoritative.

A failed or stale all-or-nothing command creates no allocation rows. Persist a durable rejected/conflict outcome. A serialization/deadlock retry reuses the exact same command ID and payload hash.

### 32.43.5. Operational open items versus GL-recognized balances

AR/AP may need to track an operational claim/obligation before or independently of the point at which Accounting Core recognizes it in the GL. Do not assume every operational Open Item is automatically a posted receivable/payable control balance.

Keep operational status (proposed, accepted/open, partially settled, settled, on hold, reversed/voided) separate from accounting correlation status (not evaluated, pending evidence/policy, eligible for posting, posted, rejected/needs correction, reversed/adjusted). Accounting Core alone determines recognition, posting date/period, account mapping, and journal. AR/AP must not mark an item GL-posted based only on source acceptance or allocation.

### 32.43.6. Candidate cross-domain event boundary

1. Sales/Purchasing publish source lifecycle and obligation evidence to the accounting product.
2. AR/AP validates and accepts an operational Open Item and publishes OpenItemAccepted with stable Open Item ID, source lineage, amount/currency, Party/entity scope, source revision, and correlation identity.
3. Accounting Core independently evaluates authoritative source facts and accounting policy. When it posts a receivable/payable control balance, it links the journal to stable source and Open Item references and emits JournalPosted/posting outcome.
4. AR/AP records the posting correlation/status reference for inquiry and reconciliation; it does not edit the journal or decide debit/credit.
5. Allocation, unallocation, advance application, suspense resolution, and other AR/AP changes publish separate facts. Accounting Core evaluates each for GL neutrality or required reclassification.
6. Accounting Core publishes reversal/adjustment outcomes linked to the original journal/source; AR/AP updates only its own correlation/read model through an authorized contract.

The source of the recognition gate, and whether Accounting Core or a shared policy capability emits the final eligibility decision, remain open. Event ordering must not cause duplicate journals.

### 32.43.7. Three separate reconciliation layers

- **Operational subledger:** AR/AP open-item and allocatable-source balances versus source documents and Treasury movement amounts.
- **Accounting control:** the subset of AR/AP balances policy says should be represented in GL versus mapped control-account balances by entity, currency, period, and source lineage.
- **Settlement evidence:** Treasury movements versus bank/provider/cash evidence and amounts made available to AR/AP.

A mismatch is an owned, aged exception with evidence and resolution status. Never force a match by editing an open balance, inventing a movement, or posting an unsupported journal. Timing differences and not-yet-recognized operational items must be classified separately.

### 32.43.8. Corrections and temporal facts

Keep effective date, source occurrence time, local device time, authoritative receipt time, allocation recorded time, and GL posting date distinct. Late source events must not silently rewrite closed-period balances. Accounting Core decides posting-period and adjustment treatment; AR/AP preserves operational chronology and correction lineage.

A Treasury return or cheque dishonour is a new evidenced event, not an edit of the original movement. It may trigger allocation reversal/reinstatement, but original movement and allocation remain visible.

### 32.43.9. Acceptance scenarios

1. Concurrent allocations cannot make source or target balances negative.
2. Partial reversal restores exactly the reversed amount and preserves original allocation.
3. Duplicate reversal cannot be applied twice; reversal total cannot exceed original allocation.
4. Rebuilt projections equal append-only ledger calculations.
5. Failed multi-target allocation leaves no partial rows under all-or-nothing semantics.
6. Operational items not yet GL-recognized are distinguishable from posted control balances.
7. Accounting Core posts once despite source and AR/AP events arriving in different orders.
8. AR/AP cannot write or reverse journals; Accounting Core cannot mutate AR/AP allocation tables.
9. Subledger, control-account, and settlement-evidence reconciliations report separate exception classes.
10. Late corrections and closed-period outcomes preserve source, allocation, and journal lineage.

**Next step:** resolve OPEN_DECISIONS.md §43, then apply the contracts to supplier payment, internal transfer, refund/chargeback, POS/PSP, and marketplace settlement patterns.


## 32.44. Recognition Authority and Event Choreography Across Sales/Purchasing, AR/AP, and Accounting Core (Proposed; 2026-11-25)

**Status:** Proposed ownership and event-flow recommendation. It is not an approved accounting recognition policy or legal conclusion.

### 32.44.1. Three different decisions

Do not compress the following into one "invoice posted" event:

1. **Commercial source truth — Sales/Purchasing:** owns the source document, its lifecycle, counterparty, quantities/amounts, delivery/receipt/acceptance evidence, revisions, cancellation, and correction documents. It publishes facts and evidence; it does not unilaterally declare the GL treatment.
2. **Operational open-item acceptance — AR/AP:** decides whether the received source facts satisfy the AR/AP contract for an operational claim/obligation record, with correct Party, entity, currency, due terms, and source lineage. This creates or updates an AR/AP-owned operational item; it does not assert that the item is already recognized in the GL.
3. **Accounting recognition and posting — Accounting Core:** owns accounting policy, recognition criteria, posting date/period, account-role mapping, and journal creation. It independently evaluates source facts and evidence and records a policy-versioned recognition/posting outcome.

This split allows an operational balance or settlement obligation to be tracked separately from the timing and classification of its GL recognition, where the approved commercial/legal and accounting rules permit that distinction. Whether and when a particular item may be operationally opened remains a separate AR/AP policy question; it must not be inferred solely from the existence of a draft or invoice number.

### 32.44.2. Recommended event choreography

Candidate flow:

1. Sales/Purchasing commits a source-document lifecycle change and its outbox event atomically. The event describes facts, source revision, party/entity scope, amounts/currency, relevant fulfillment/acceptance evidence references, and lifecycle state. It does not prescribe debit/credit accounts.
2. AR/AP consumes the source fact through an idempotent inbox, validates its own operational acceptance rules, and either rejects/routes it for review or creates/updates an Open Item. It emits OpenItemAccepted or an explicit rejection/review outcome with stable IDs and source lineage.
3. Accounting Core consumes the authoritative source facts and required evidence independently. It evaluates recognition policy and period rules; it may defer, reject, request evidence, or create a balanced journal. It emits a durable RecognitionDecision and, when successful, JournalPosted outcome linked to source identity and (when available) the AR/AP Open Item ID.
4. AR/AP consumes Accounting Core outcomes only to maintain a correlation/status reference and reconciliation read model. It cannot modify the journal. Accounting Core does not write AR/AP balances.
5. Treasury movement and AR/AP allocation events remain separate inputs. Accounting Core evaluates their GL effects under policy; an allocation is not itself proof of cash movement or automatic proof of a new revenue/expense event.

The producer may publish to both AR/AP and Accounting Core through its transactional outbox. Consumers may receive events in different orders; stable source identity, revision, correlation, and idempotency rules must make the result deterministic.

### 32.44.3. Recognition authority recommendation

**Recommendation:** Accounting Core is the final authority for whether a source fact creates, adjusts, or reverses a GL-recognized balance. Sales/Purchasing remain authoritative for commercial facts and evidence; AR/AP remains authoritative for operational open items and settlement allocation.

A shared policy service may later supply reusable policy evaluation, but the decision and journal authority must remain within Accounting Core's bounded context. Do not let Sales/Purchasing hard-code GL recognition rules or let AR/AP infer recognition from operational acceptance.

This recommendation does not determine *when* revenue, expense, inventory, receivable, payable, tax, or accrual recognition occurs. Those criteria require separate accounting-policy design and, where relevant, authoritative Iranian legal/tax research.

### 32.44.4. Idempotency and event-order safety

Use a stable source identity tuple (producer domain, source aggregate ID, source revision, source event purpose/type) and stable event ID. Each consumer maintains an inbox/deduplication record and a per-source revision cursor or equivalent ordering guard.

Accounting Core must enforce a unique recognition obligation identity for the applicable source and recognition purpose, so duplicate delivery or a second route from the same source cannot create a second journal. Policy version changes do not automatically replay or repost historical source facts. Re-evaluation requires an explicit, audited command and a defined prospective/retroactive policy.

If a correction arrives before its referenced original, quarantine it as out-of-order and retry after the missing revision is available; do not create a free-standing journal. If a newer source revision supersedes an older unprocessed event, consumers must apply the contract's supersession rules without silently skipping required historical evidence.

### 32.44.5. Corrections and reversals

A source correction is a new source revision or linked commercial correction document. Accounting Core decides whether the effect is a reversal, adjustment, replacement, or no journal effect under policy and period status. The original journal remains immutable and linked to its compensating journal/outcome.

AR/AP separately updates operational open items using linked adjustment/credit/debit items and allocation reversals where needed. A Treasury return/dishonour is a new movement fact. No domain may "repair" another domain by directly editing its record.

### 32.44.6. Read models and reporting

Expose at least two clearly distinguished views:

- **Operational open-item view:** AR/AP's accepted operational claims/obligations, balances, due dates, allocations, holds, and disputes.
- **GL-recognized/control view:** Accounting Core's posted balances and mapped control-account totals.

If the product presents a combined view, it must label unrecognized, pending, rejected, or timing-difference amounts and preserve drill-down to source and journal. Do not describe an operational open balance as a posted GL receivable/payable unless the Accounting Core outcome confirms it.

### 32.44.7. Transactional delivery and recovery

Each producer writes its business change and outbox record in the same local transaction. Consumers persist inbox identity, processing outcome, and their own domain change atomically. Delivery is at-least-once with idempotent processing; do not promise transport-level exactly-once delivery.

Support retry, poison-event quarantine, replay with original identity, schema compatibility checks, consumer lag monitoring, and operator-visible recovery. Replaying an event must not bypass current authorization, source ownership, or correction policy. Preserve original event payload/hash and schema version subject to data minimization and retention policy.

### 32.44.8. Acceptance scenarios

1. Sales/Purchasing source facts can create an AR/AP operational item without automatically creating a journal.
2. Accounting Core can recognize/post according to its policy without AR/AP directly writing the journal.
3. AR/AP acceptance does not force GL recognition; Accounting Core rejection/defer outcome remains visible without deleting the operational source.
4. Duplicate source events delivered through retries or multiple routes create at most one operational item and one recognition outcome per defined source purpose.
5. Out-of-order revisions/corrections are quarantined or resolved deterministically without orphan journals.
6. A policy-version change does not silently repost historical transactions.
7. Journal reversal/adjustment and AR/AP correction remain linked but are performed by their respective owners.
8. Reports distinguish operational open items from GL-recognized balances and expose timing differences.
9. Outbox/inbox recovery and event replay preserve idempotency and audit lineage.

**Next step:** review this ownership recommendation against the Accounting Core posting lifecycle, then apply it to concrete supplier payment and marketplace settlement flows. Keep recognition criteria, tax points, and account mappings open.


## 32.45. Operational Open-Item Acceptance Gate and Source Evidence Matrix (Proposed; 2026-11-25)

**Status:** Proposed operational contract. It does not define statutory invoice validity, revenue/expense recognition, tax points, journal entries, or legal debtor conclusions.

### 32.45.1. Purpose and non-equivalence

The AR/AP acceptance gate answers only: **"Is there a sufficiently evidenced, attributable, organization-scoped claim or obligation that this AR/AP context is authorized to track operationally?"**

It does not answer:
- whether a legally valid tax invoice exists;
- whether revenue, expense, inventory, tax, receivable, or payable must be recognized now;
- whether the source is collectible/payable without dispute;
- whether money has moved or settled;
- which ledger accounts or debit/credit entries apply.

A document's existence, number, approval flag, delivery event, marketplace order, payment instruction, or bank screenshot alone is not a universal acceptance trigger. Each source kind has its own evidence policy.

### 32.45.2. Common acceptance envelope

Every source submission must identify:

- producer domain and contract name/major version;
- stable source aggregate ID, source revision, event ID, and source purpose;
- issuing/owning Organization and Accounting Entity; branch/location only where policy requires;
- counterparty Party ID or an explicit unresolved-party state;
- source document kind, lifecycle state, issue/effective/due dates where applicable;
- transaction currency, gross/net/tax components as source facts (not accounting conclusions), and exact source amount basis;
- line-level references and quantity/amount basis where partial items are supported;
- channel and external reference where applicable (direct, marketplace, wholesale, POS/PSP);
- evidence references, evidence provenance, verification state, and content hash where appropriate;
- correction/cancellation/supersession links;
- correlation, causation, idempotency identity, producer authorization, and recorded timestamps.

The receiver validates that the producer is authorized for the source kind and entity scope. Party resolution must not silently create a new Party from an untrusted name string. Unresolved identity may enter a controlled review queue only if the product policy permits a provisional item; it must not be treated as an ordinary customer/supplier balance.

### 32.45.3. Candidate source-specific evidence gates

| Source kind | Minimum candidate evidence for operational review/acceptance | Explicitly insufficient by itself |
|---|---|---|
| Direct customer sale | Finalized Sales source revision; seller/entity; debtor Party or controlled unresolved state; agreed amount/currency; source lines; delivery/acceptance evidence when required by sale terms; correction/return lineage | Draft quote, cart, unconfirmed order, payment intent |
| PinMarket-originated sale | Authenticated versioned marketplace facts; store and marketplace order/line references; seller identity; fulfillment/delivery/acceptance facts required by store policy; platform collection/commission/settlement facts separately identified | Marketplace order alone; platform payment authorization; estimated payout |
| Wholesale sale | Wholesaler's finalized Sales source; buyer/debtor Party; delivered quantities/acceptance evidence where required; agreed credit/terms; PinMarket commission and buyer-funds collection recorded as separate platform facts | Wholesale order alone; delivery plan; commission calculation alone |
| Supplier purchase | Finalized Purchasing source; supplier Party; buying entity; accepted invoice/claim or other approved obligation basis; line/amount/currency; receipt/acceptance evidence where required by the selected purchase policy | Purchase requisition/order alone; unaccepted goods receipt; payment request |
| Supplier return/credit | Linked original purchase/open-item lineage; accepted return/credit evidence; quantities and amount basis; supplier confirmation where required | Physical dispatch alone; draft debit note |
| Customer credit/return | Linked original sale/open-item lineage; accepted return/refund/credit evidence; quantities and amount basis; return-condition/acceptance evidence where required | Customer return request alone; uninspected returned goods |
| Advance/deposit | Explicit advance agreement/request basis, identified payer/payee and intended Party relationship, amount/currency, authorization, and separately confirmed Treasury movement before the advance is treated as funded | Pro-forma invoice, advance request, payment instruction, pending provider callback |
| Unidentified receipt/debit | Confirmed Treasury movement and immutable bank/provider/cash evidence; unknown counterparty remains explicitly unresolved | Bank statement line without verified source context if authenticity is not established; screenshot alone |

This matrix is a minimum candidate gate, not a declaration that every listed source is legally or commercially sufficient in every industry. Sector, contract, delivery terms, and Iranian statutory requirements may strengthen the gate.

### 32.45.4. Partial fulfillment, installments, and split obligations

Do not assume one source document always creates one indivisible Open Item.

Where the commercial source contract supports partial fulfillment or installments, the producer must supply stable line/fulfillment/installment identities and cumulative quantities/amounts. AR/AP may accept separately identifiable operational portions only under an explicit source-kind policy that prevents overlap and double counting.

Required invariants:
- accepted portions cannot exceed the source's eligible cumulative amount/quantity;
- the same fulfillment or installment identity cannot be accepted twice;
- a later revision must identify whether it adds a new portion, corrects an earlier portion, or supersedes an unaccepted submission;
- source-level totals and accepted portion totals remain reconcilable;
- no automatic pro-rata tax, revenue, expense, or inventory recognition is inferred by AR/AP.

If the source cannot provide stable portion identities and cumulative limits, require whole-document acceptance or route the case to review; do not guess a split.

### 32.45.5. Candidate operational decision outcomes

AR/AP returns a durable, idempotent result:
- **Accepted:** creates/updates the operational Open Item under its own stable identity and source lineage.
- **Accepted with hold:** operational record exists but ordinary allocation/collection action is restricted pending a defined review.
- **Needs review:** evidence, Party, amount basis, authority, or source state is incomplete/ambiguous; no ordinary allocatable balance is created.
- **Rejected:** source violates contract or policy; reason is durable and actionable.
- **Duplicate:** returns the original outcome for the same idempotency identity and payload.
- **Stale/conflict:** source revision or expected version is behind/current state conflicts; no silent overwrite.
- **Superseded/voided:** only through a linked, authorized source correction/cancellation flow; never delete the historical acceptance record.

The policy must specify whether "accepted with hold" contributes to displayed gross operational exposure, available allocation, aging, and statements. It must never be represented as freely collectible/payable without its hold label.

### 32.45.6. Independent Accounting Core evaluation

Accounting Core consumes authoritative source facts and evidence independently of AR/AP's acceptance result. It may produce a separate policy-versioned outcome: pending evidence, eligible for recognition, deferred, rejected, posted, or corrected/reversed.

A JournalPosted outcome references the source identity and, when available, the AR/AP Open Item ID. If Accounting Core receives the source before AR/AP creates its item, it may record the source-level recognition obligation and later correlate the Open Item; it must not wait for or fabricate an AR/AP item unless a specific posting policy requires it.

If AR/AP accepts but Accounting Core defers/rejects, both outcomes remain visible and separately owned. If Accounting Core posts while AR/AP is still reviewing, its source-level journal remains linked to the source and is correlated later; no duplicate journal is created when the Open Item arrives.

### 32.45.7. Corrections and source revisions

A revision is not automatically a new receivable/payable. The producer must classify it as:
- informational change with no financial amount effect;
- additive new portion/installment;
- correction to an unaccepted submission;
- linked commercial credit/debit/return document;
- cancellation/void request;
- replacement/supersession under a defined source contract.

AR/AP preserves accepted operational history and applies linked adjustment/void actions. Accounting Core independently determines whether the source revision changes a journal, requires a compensating journal, or has no GL effect. A closed-period consequence is not decided by AR/AP.

### 32.45.8. Acceptance and failure tests

1. A draft quote, cart, purchase order, or marketplace order alone cannot create an accepted ordinary Open Item.
2. A valid finalized direct-sale source can be accepted without requiring PinMarket membership or connectivity.
3. A marketplace event is authenticated, scoped to the seller/entity, deduplicated, and does not substitute platform collection for a confirmed Treasury movement.
4. A wholesale sale keeps buyer obligation, wholesaler sale, platform commission, and platform-held buyer funds as distinct source facts.
5. Missing/ambiguous Party, conflicting source revision, or inadequate evidence routes to review/rejection without creating an ordinary allocatable balance.
6. Partial fulfillment/installments cannot be accepted twice or exceed cumulative source quantity/amount.
7. Accepted-with-hold is visibly distinct from freely allocatable.
8. AR/AP acceptance alone never creates or implies a GL journal.
9. Accounting Core can defer/reject/post independently; later correlation with AR/AP does not duplicate the journal.
10. Source corrections, returns, and cancellations preserve original operational and GL lineage.
11. Duplicate delivery returns the original result; same idempotency key with a different payload is rejected.
12. Offline-originated source facts remain provisional until authoritative synchronization and evidence validation.

**Next step:** define the recognition-obligation key and revision/portion semantics that allow Accounting Core to consume source facts independently without duplicate or skipped recognition; then validate supplier payment and marketplace settlement sequences.


## 32.46. Recognition Obligation Identity, Recognition Units, and Revision Ordering (Proposed; 2026-11-25)

**Status:** Proposed technical/accounting-domain contract. It prevents duplicate or skipped processing; it does not prescribe recognition timing, journal composition, or statutory treatment.

### 32.46.1. Why source ID or event ID alone is insufficient

A source document may emit many events and may legitimately produce more than one accounting effect over time (for example, separate fulfillment portions, installments, accrual/settlement stages, corrections, or reversals). Conversely, one event may be delivered repeatedly or reach Accounting Core through multiple routes. Therefore:
- event ID identifies a delivery fact, not the economic recognition obligation;
- source aggregate ID identifies a document, not a unique accounting effect;
- source revision identifies a version, not necessarily a new amount to recognize;
- AR/AP Open Item ID identifies an operational claim/obligation, not a journal identity.

None is sufficient alone as the unique posting key.

### 32.46.2. Three identity layers

Use three distinct identities:

1. **Source Identity:** (producer domain, source aggregate type, source aggregate ID) identifies the authoritative commercial/operational source.
2. **Recognition Obligation ID:** a stable identity assigned to one defined accounting-purpose obligation arising from that source, scoped by Accounting Entity and a controlled purpose code.
3. **Recognition Unit ID:** identifies the smallest independently eligible unit under that obligation, such as a source line portion, fulfillment portion, installment, or other policy-defined unit. It must be stable across retries and revisions when it represents the same underlying unit.

Candidate uniqueness:
- Obligation: (accounting entity ID, source identity, recognition purpose code, obligation sequence or explicit business key).
- Unit: (recognition obligation ID, stable source unit key).

The business key must come from an authoritative producer contract or a controlled Accounting Core assignment. Do not derive it from mutable descriptions, timestamps, amounts, array position, or client-generated random IDs without a durable registration protocol.

### 32.46.3. Recognition purpose and separation of effects

A single sale/purchase source may have distinct recognition purposes only where accounting policy defines genuinely separate obligations/effects and source evidence supports them. Do not create multiple purposes merely to bypass a uniqueness conflict.

Marketplace commission, seller proceeds, PSP fees, withholding/deductions, customer consideration, supplier obligation, and cash settlement are separate facts/obligations when their respective owners and contracts establish them. They must not be collapsed into one source-purpose key or inferred solely from a net payout.

The purpose-code registry is versioned and governed by Accounting Core. A purpose-code or policy version change must not silently create a second obligation for the same economic effect.

### 32.46.4. Revisions and unit-level processing

Maintain a per-source revision stream with producer-defined monotonic revision/sequence semantics. Consumers store:
- last contiguous applied revision (or equivalent cursor);
- received-but-not-yet-applicable revisions;
- source event IDs and payload hashes;
- supersession/correction links;
- processing outcome and retry/quarantine state.

Rules:
- same event ID and same payload hash: return the original outcome;
- same event ID with different payload hash: reject and raise an integrity/security exception;
- older revision: do not overwrite newer state; retain as duplicate/late evidence according to contract;
- missing predecessor: quarantine or defer; do not guess the missing state;
- a revision that adds a new stable unit may create a new Recognition Unit;
- a revision that changes an existing unit must be classified as correction, cancellation, or supersession, never silently treated as a new unit;
- a revision with no accounting-relevant effect updates source history but creates no new recognition obligation.

Do not assume every producer revision must be posted. Accounting Core evaluates the current authoritative source state and required evidence under policy.

### 32.46.5. Posting and correction lineage

For each Recognition Unit, persist a durable state history such as not evaluated, pending evidence, eligible, deferred, rejected, posted, partially reversed, reversed, or superseded. Exact states and transitions require policy design.

A posted journal references the Recognition Obligation ID, Recognition Unit ID(s), source identity/revision, policy version, and posting command identity. Enforce a database uniqueness/serialization rule preventing more than one active posting effect for the same unit and posting purpose, while permitting explicitly authorized linked adjustment/reversal journals.

A correction does not reuse a posted command key or mutate the original journal. It creates a linked correction/reversal obligation or a policy-authorized adjustment against the original Recognition Unit, with its own stable command identity and explicit relation to the original posting. Closed-period handling remains an Accounting Core policy decision.

### 32.46.6. Multiple routes and asynchronous consumers

All routes that can request the same accounting effect must converge on the same Recognition Obligation/Unit identity before journal creation. A marketplace adapter, Sales producer, AR/AP correlation event, and manual operator action must not each independently invent a posting key.

AR/AP OpenItemAccepted may enrich the recognition record with an operational Open Item reference but must not create a second recognition obligation. If the source is first seen by Accounting Core, the recognition record may exist before the AR/AP item; if AR/AP is first, its acceptance does not force posting. Later correlation is an idempotent relationship update under controlled ownership.

### 32.46.7. Transaction and failure behavior

Within Accounting Core, persist recognition command identity, source/unit identity, decision outcome, journal (if posted), audit record, and outbox event atomically. If journal creation fails, no successful posted outcome is emitted. If event delivery fails after commit, outbox retry republishes the same event identity.

A retry with the same command ID and same payload returns the original outcome. A command ID reused with different content is rejected. Manual replay or re-evaluation requires explicit authorization, reason, policy version, and a durable audit record; it cannot bypass uniqueness constraints.

### 32.46.8. Acceptance scenarios

1. Repeated delivery of the same source event creates one source processing outcome and no duplicate journal.
2. Same source event delivered via marketplace and direct producer routes converges on the same obligation/unit identity.
3. A new legitimate installment/fulfillment portion creates a new unit only when its stable business key and eligibility are valid.
4. A correction to an existing unit does not create a second original recognition; it creates a linked adjustment/reversal workflow.
5. Out-of-order revisions are deferred/quarantined and cannot silently skip a required predecessor.
6. A no-financial-effect revision does not create a journal.
7. Accounting Core can register a source before AR/AP and later correlate the Open Item without duplicate posting.
8. AR/AP can accept an operational item before Accounting Core evaluates it without marking it posted.
9. Policy version changes do not silently create new obligation keys or repost historical units.
10. Journal, decision, audit, and outbox outcomes remain atomic and replay-safe.

**Next step:** validate these identity rules against supplier invoice with partial payments, supplier advance followed by invoice, issued cheque and bank clearing, customer refund/chargeback, and marketplace gross-to-net settlement.


## 32.47. Supplier Purchase-to-Pay: Source, Payable, Payment, Allocation, and Reconciliation (Proposed; 2026-11-25)

**Status:** End-to-end scenario design. This section does not approve statutory invoice validity, inventory/expense recognition timing, tax treatment, payment-discharge law, account mapping, or a mandatory journal template.

### 32.47.1. Scope and actors

- **Purchasing:** purchase order, supplier invoice/claim, debit/credit adjustments, returns, line/quantity/price terms, and commercial evidence.
- **Party Management:** canonical supplier identity and identity resolution.
- **AR/AP:** accepted supplier payable Open Item, due terms, outstanding amount, holds/disputes, payment allocation, unapplied supplier credit/advance, and operational reconciliation.
- **Treasury:** payment document, approval, payment components, execution attempts, confirmed cash/bank/provider movement, statement matching, return/recall evidence.
- **Accounting Core:** recognition eligibility, posting policy, journal, period controls, control-account reconciliation, and immutable GL history.
- **Inventory:** independent ownership of stock receipt, quality/quantity status, stock movement, valuation inputs, and inventory ledger.

### 32.47.2. End-to-end state sequence

Do not model this as one linear status field. Each domain has its own lifecycle, correlated by stable source and obligation identities.

1. **Purchase intent:** requisition/order is created and approved under Purchasing policy. It is a commercial commitment, not automatically an accepted payable or posted expense/asset.
2. **Receipt/performance:** Inventory records physical receipt, inspection, accepted/rejected/short quantity, and stock movement where applicable. For services, the responsible business process records performance/acceptance. A receipt event is evidence, not by itself a universal payable or GL trigger.
3. **Supplier claim:** supplier invoice or other approved claim is recorded by Purchasing with supplier, buying entity, source lines, currency, amount components, references, dates, and evidence provenance.
4. **Commercial validation:** Purchasing resolves quantity, price, terms, receipt/performance, returns, discounts, and discrepancy status. Three-way matching (order, receipt, supplier claim) is a candidate control for applicable goods purchases, not a universal legal/accounting rule. Exceptions are held for authorized review.
5. **AR/AP acceptance:** Purchasing publishes a versioned, authenticated source fact. AR/AP validates supplier Party, Accounting Entity, amount/currency, source lineage, due terms, evidence gate, and idempotency. It returns Accepted, Accepted-with-hold, Needs-review, Rejected, Duplicate, or Stale/conflict. Only an accepted operational payable creates an ordinary allocatable AP balance.
6. **Independent GL evaluation:** Accounting Core consumes source facts/evidence independently, applies approved policy and effective date/period rules, and returns pending/deferred/rejected/posted/corrected outcome. It may post before or after AR/AP acceptance where policy allows; later correlation must not duplicate the journal.
7. **Payment request:** a payment request references accepted payable items or an explicitly authorized advance. It captures payer/entity, creditor Party, beneficiary/payee if different, amount/currency, method, due date, allocation proposal, and authorization evidence. A request is not a payment.
8. **Approval and execution:** Treasury applies approval/separation-of-duties rules, creates execution attempts, and records provider/bank references. Unknown outcomes are queried/reconciled before retry; blind retry risks duplicate payment.
9. **Confirmed movement:** Treasury records a movement only on method-appropriate evidence (for example, cash custody evidence or authoritative bank/provider statement/confirmation). An instruction, screenshot, submitted transfer request, or authorization alone does not establish a confirmed bank debit.
10. **AP allocation:** AR/AP allocates eligible confirmed funds to eligible supplier Open Items atomically. Payment movement and allocation are separate records. Allocation cannot exceed available confirmed funds or the target's remaining eligible balance; excess remains unapplied or enters an explicitly approved advance/credit workflow.
11. **Accounting settlement effect:** Accounting Core applies the configured settlement policy to confirmed movement and payable allocation. If the payment journal already reduces the AP control balance, allocation is a subledger relationship and must not post a second AP reduction. If policy uses a clearing/transit stage, the clearing and final settlement stages are separately linked and reconciled.
12. **Reconciliation and closure:** reconcile Treasury movement to bank/cash evidence, payment funds to AP allocation/unapplied amount, AP subledger to GL control totals, and Purchasing claim/receipt/return facts to the resulting obligation. AP closes operationally only when eligible balance is zero or an authorized close/write-off/credit action exists; GL and AP closure remain separately visible.

### 32.47.3. Worked example — invoice 1,000, two confirmed payments

Assume a supplier claim for 1,000 currency units has passed the applicable Purchasing evidence gate and AR/AP has accepted it. This example is illustrative; it does not assert tax or inventory recognition policy.

**Operational AP:**
- Open Item AP-1: accepted amount 1,000; allocated 0; remaining 1,000.
- Treasury payment PAY-1: confirmed eligible movement 400.
- Allocation ALLOC-1: 400 from PAY-1 to AP-1; remaining AP 600; unapplied payment 0.
- Treasury payment PAY-2: confirmed eligible movement 600.
- Allocation ALLOC-2: 600 from PAY-2 to AP-1; remaining AP 0; unapplied payment 0.

The two movements are recorded once. The allocations apply those movements to the payable; they do not create another cash movement or purchase cost.

**Candidate GL settlement illustration when the payable has already been posted and policy recognizes settlement on confirmed bank debit:**
- First confirmed payment: Dr Trade Payables control 400 / Cr Bank 400.
- Second confirmed payment: Dr Trade Payables control 600 / Cr Bank 600.

The original purchase recognition is not repeated. The AP allocation links payment and Open Item; if these GL settlement entries already reduce AP control, do not create another journal merely because the allocation event arrived.

**Alternative when an approved method policy requires payment-in-transit/clearing:**
- Confirmed source-bank debit: Dr Payment-in-transit / Cr Source bank.
- Separately evidenced completion/discharge: Dr Trade Payables control / Cr Payment-in-transit.

The trigger for the second entry is not assumed identical for cash, domestic transfer, cheque, provider payment, or third-party beneficiary. It requires method-specific policy and evidence. Never post both direct-settlement and transit patterns for the same movement.

### 32.47.4. Purchase recognition is not one universal event

Accounting Core evaluates source evidence and policy. Depending on purchase type and applicable accounting/legal requirements, relevant facts may include goods ordered versus received/accepted, title/risk/contractual control and delivery terms, supplier invoice/claim validity, service performance/acceptance, goods in transit, consignment, rejected/short goods, returns, Inventory valuation inputs, and tax evidence.

A purchase order alone is not an automatic expense or inventory posting. A supplier invoice alone is not a universal trigger for every purchase category. No fixed Dr Inventory/Expense and Cr AP rule is approved here.

### 32.47.5. Matching, tolerance, and dispute controls

For applicable goods purchases, a candidate matching model compares purchase order terms, Inventory receipt/accepted quantity and quality disposition, and supplier claim line/unit/price/currency/discounts/charges/source amount basis.

Mismatch outcomes include accepted within approved tolerance, held for review, partially accepted where stable line/portion identity exists, or rejected. Tolerances, tax/rounding treatment, and override authority remain open. Do not silently change supplier claim facts to force a match. A disputed portion must not be paid as undisputed unless a separately authorized partial obligation is created.

### 32.47.6. Exceptions and recovery

- **Duplicate supplier invoice:** same source identity/event/payload returns original result; same idempotency key with changed payload is rejected. A distinct invoice number alone does not prove a distinct economic claim.
- **Invoice before receipt:** route by purchase-type policy; it may be a pending claim or advance/prepayment scenario, not automatically an accepted ordinary payable.
- **Receipt without invoice:** Inventory receipt remains valid. Whether an accrual/receipt-not-invoiced obligation is required is an Accounting Core policy question; do not fabricate a supplier invoice or ordinary AP item.
- **Partial/short/rejected receipt:** preserve accepted and rejected quantities separately. Any split payable requires stable source portion identities and explicit acceptance policy.
- **Payment exceeds payable:** do not force-close payable or alter payment amount; preserve residual as unapplied supplier credit or separately accepted advance.
- **Payment less than payable:** leave residual open with due/aging and dispute state.
- **Unknown bank/provider outcome:** freeze blind retry; query and reconcile by external reference and statement evidence.
- **Returned/recalled payment:** Treasury records a new return/recall movement. AR/AP reverses/adjusts allocation through linked history; Accounting Core evaluates compensating journal. Never erase original payment or journal.
- **Third-party beneficiary:** retain supplier creditor and beneficiary as distinct identities; settle supplier item only if authority and evidence establish discharge.
- **Supplier refund:** create a new incoming Treasury movement linked to original advance/claim; do not rewrite outgoing payment.
- **Offline:** drafts/proposed allocations may be prepared; external bank debit/clearing cannot be declared confirmed offline without authoritative evidence. Final allocation revalidates authorization, available funds, payable balance, and concurrency after sync.

### 32.47.7. Core invariants

1. Purchasing owns supplier commercial claims; Inventory owns stock receipt/movement; Treasury owns money movement; AR/AP owns operational payable/allocation; Accounting Core owns GL.
2. Purchase order, receipt, supplier claim, payment instruction, payment attempt, confirmed movement, allocation, and journal have distinct identities/lifecycles.
3. No ordinary payable is created from an unapproved source state or without its source-specific acceptance gate.
4. AR/AP acceptance does not force GL recognition; GL posting does not depend on an invented AP item.
5. Payment against an already recognized payable does not recognize purchase cost again.
6. Confirmed movement is recorded once; AP allocation does not record it again.
7. If a GL settlement journal reduces AP control, later allocation must not reduce it again.
8. Partial payments, residual balances, unapplied funds, disputes, returns, and unknown outcomes remain explicit.
9. No retry occurs while previous execution outcome is unknown unless method-specific controls prove retry safe.
10. AP subledger, Treasury evidence, Purchasing source, Inventory evidence, and GL control totals remain independently reconcilable.
11. Corrections and returns append linked history; no financial record is silently overwritten or deleted.
12. Every consumer is idempotent and revision-aware; retries and out-of-order delivery cannot duplicate payment, allocation, or journal effects.

### 32.47.8. Acceptance scenarios

1. Purchase order alone creates neither ordinary AP nor purchase journal.
2. Receipt without supplier claim remains an Inventory event; any accrual is separately policy-controlled.
3. Supplier claim with missing Party, entity, evidence, or unresolved discrepancy is held/rejected rather than silently accepted.
4. Accepted payable is visible operationally while GL recognition may be pending/deferred.
5. Two partial payments of 400 and 600 settle a 1,000 payable without duplicate purchase recognition or cash movement.
6. One payment can be allocated across multiple payables and multiple payments to one payable under atomic concurrency controls.
7. Overpayment remains unapplied/advance; underpayment leaves an open residual.
8. Confirmed movement and allocation may arrive in different orders without duplicate posting or false closure.
9. A payment-in-transit method cannot also post direct AP settlement for the same movement.
10. Unknown payment outcome blocks unsafe retry.
11. Return/recall reopens or adjusts AP through linked history and creates a new Treasury fact.
12. Supplier creditor and third-party beneficiary remain separately represented.
13. AP subledger and GL control reconcile with explainable timing differences.
14. Offline draft cannot fabricate external execution confirmation.

**Next step:** apply the same model to supplier advance paid before invoice, including partial application, invoice matching, refund, and prevention of duplicate recognition of both the advance and later payable.
---
## 32.48. Supplier Advance Paid Before Invoice: Identity, Application, Refund, and Reconciliation

**Status:** Proposed architecture design (2026-11-25). This section extends §32.47. It does not approve recognition timing, journal templates, account mapping, tax treatment, or statutory sufficiency.

### 32.48.1. Governing distinction and scope

A business may pay a supplier before receiving an invoice, before delivery, or before the final purchase claim is known. The system must represent the payment and resulting supplier-advance position without fabricating an ordinary payable, purchase expense, inventory acquisition, or invoice.

Keep these facts distinct but linkable: (1) commercial commitment/advance terms; (2) advance authorization and approval; (3) Treasury payment instruction and execution attempts; (4) confirmed Treasury movement with method-specific evidence; (5) AR/AP operational supplier advance; (6) later Purchasing claim/invoice and receipt/service evidence; (7) AR/AP application/allocation; and (8) Accounting Core recognition, journal, and reconciliation. A request is not a movement; an unknown result is not confirmation; an operational advance is not an ordinary payable; application is not another payment.

### 32.48.2. Domain ownership

- **Purchasing** owns purchase intent/order, contractual advance terms, supplier invoice/claim, receipt matching, returns, price/quantity disputes, and commercial corrections.
- **Party Management** owns canonical supplier identity and party relationships.
- **Authorization/workflow** owns approval evidence, delegated limits, separation of duties, and beneficiary-change review.
- **Treasury** owns payment instructions, execution attempts, confirmed movements, bank/provider evidence, returns/recalls, and bank reconciliation.
- **AR/AP** owns the operational supplier-advance open item, available balance, application/unapplication history, residual, supplier-level balance, and operational reconciliation. It distinguishes advance/deposit credit from ordinary payable.
- **Accounting Core** owns accounting policy, recognition eligibility, journal posting, period controls, correction lineage, and GL reconciliation.
- **Inventory** owns receipt, custody, quality, quantity, and movement facts where relevant. An advance creates no stock movement.
- **Offline/synchronization** transports durable intents and evidence; it cannot manufacture bank confirmation or bypass central authorization.

### 32.48.3. Identity, lineage, and scope

Create a stable SupplierAdvanceId when the advance aggregate is created. Do not use an invoice number, mutable display number, bank statement row, or payment reference as its sole identity. Keep distinct identifiers for AdvanceAuthorization, TreasuryPaymentInstruction, confirmed TreasuryMovement, Purchasing SupplierClaim, AR/AP PayableOpenItem, each AdvanceApplication, and Accounting Core RecognitionObligation/RecognitionUnit as defined by §32.46.

Maintain producer + source type + immutable source ID + source revision/event ID as SourceIdentity. A confirmed movement may fund an advance only once unless a separately modeled split is explicitly supported. Duplicate delivery through API, bank import, or replay must converge idempotently. Same idempotency key and same payload returns the original result; same key with different payload is rejected and audited.

Scope each advance to Organization, Accounting Entity, supplier Party, currency, and contractual/purchase reference where available. Never silently net across suppliers, entities, currencies, or legal capacities. Third-party payer/beneficiary requires explicit authority and evidence; it does not replace supplier creditor identity.

### 32.48.4. End-to-end lifecycle

1. **Commercial intent:** Purchasing records the purchase reference and contractual advance terms, including refundable, milestone, conditional, or other terms. A purchase order alone creates no payable or journal.
2. **Request:** An authorized user creates an advance request with supplier, entity, currency, amount, purpose, contractual reference, beneficiary instructions, expected method, and evidence.
3. **Approval:** Apply capability-scoped authorization, approval limits, separation of duties, immutable approval snapshot, and beneficiary-change controls. Material changes require revalidation/reauthorization under policy.
4. **Treasury instruction:** Treasury receives the approved instruction and records each execution attempt separately.
5. **Unknown result:** A timeout or ambiguous provider response enters outcome_unknown. It creates no confirmed movement or available advance and blocks blind retry.
6. **Confirmed movement:** Treasury records a movement only after method-specific evidence satisfies the confirmation rule. Preserve external reference, amount/currency, source account, beneficiary, relevant dates, evidence reference/hash, and reconciliation state.
7. **Operational advance:** AR/AP creates/activates the advance only from trusted, idempotent Treasury confirmation or another explicitly approved source. A locally approved but unexecuted request is not available credit.
8. **Later supplier claim:** Purchasing validates Party, entity, currency, invoice uniqueness, contractual relation, receipt/service evidence, price/quantity, and discrepancies. Accounting Core independently evaluates GL eligibility.
9. **Payable acceptance:** AR/AP creates an ordinary payable only after its operational evidence gate. The advance remains a separate source; invoice creation does not silently replace or net it.
10. **Application:** An authorized command applies available advance to eligible payable target(s). Validate supplier/party, entity, currency, direction, source availability, target residual, holds/disputes, contractual restrictions, and concurrency.
11. **Accounting evaluation:** Accounting Core decides whether the application is GL-neutral, requires control-account reclassification, or has another permitted effect. Application must not re-recognize purchase cost or duplicate settlement.
12. **Reconciliation/closure:** Reconcile Treasury movement to advance, advance application ledger to AP, and relevant control/clearing balances to GL. Close only after full application, evidenced refund, valid cancellation before execution, or other approved disposition.

### 32.48.5. Partial and many-to-many application

Use an append-only allocation ledger; a mutable remaining_amount may be a rebuildable projection, never the sole financial truth. One advance may fund multiple payables; one payable may be funded by multiple advances and other permitted sources.

Illustration in one currency: advance 1,000; payable A 700; apply 600, leaving advance 400 and A residual 100. Payable B is 250; apply 100 to A and 150 to B, leaving advance 150 and B residual 100. This is an operational balance example, not a journal prescription.

Each application stores source, target, amount/currency, effective and recorded timestamps, actor/authorization, reason, policy/version, idempotency key, and reversal lineage. Default multi-target command semantics should be all-or-nothing. Lock affected sources and targets in a deterministic order; re-read balances and enforce no over-application at commit. Concurrent losers receive durable rejection/conflict without partial writes.

### 32.48.6. Residuals, refunds, returns, and cancellation

- Under-application leaves the payable residual open and unused advance available.
- If invoice is lower than advance, apply only the accepted amount; retain the residual for eligible future invoice, refund, or approved disposition.
- If invoice exceeds advance, apply the eligible advance and leave the remaining payable due.
- Over-application is rejected atomically; never create negative advance or payable balances as a shortcut.
- Supplier refund is a new incoming Treasury movement with its own identity/evidence. AR/AP creates a linked reduction/closure event; original payment and advance history remain immutable. Partial refund preserves residual.
- Supplier credit note/price reduction is a Purchasing commercial adjustment, not a cash refund unless Treasury confirms money returned.
- Cancellation before execution cancels authorization/instruction with reason and audit; it creates no movement or active advance.
- After execution, cancellation cannot erase payment. Resolve via refund, recall/return, reallocation, or approved evidenced disposition.
- A return/recall after application is a new linked Treasury event. Hold affected balances/targets and initiate authorized recovery/reversal; never silently unapply or rewrite history.

### 32.48.7. Unknown outcomes and duplicate prevention

For unknown provider/bank outcomes, retain the unresolved instruction and query/reconcile using the same external reference/idempotency key before any retry. A second instruction is prohibited until an authorized operator resolves the first under a method-specific procedure.

Duplicate controls cover repeated authorization, Treasury confirmation delivered through multiple routes, bank statement re-import, supplier invoice re-import/collision, repeated application commands, replayed/out-of-order refunds/returns/corrections, and multiple event routes for the same Recognition Obligation/Unit. A return/recall does not erase the historical fact that the earlier movement was confirmed.

### 32.48.8. Conditional accounting alternatives — not policy

No account mapping, journal template, recognition trigger, or statutory treatment is approved here.

- **Alternative A — supplier advance/prepayment:** If policy classifies the confirmed payment as a recoverable advance, a candidate illustration may debit a supplier-advance/prepayment role and credit source cash/bank. Later eligible purchase recognition creates the appropriate inventory/expense/tax and payable effects; application may reclassify the advance against payable. Exact entries and timing require policy review.
- **Alternative B — clearing/transit:** If payment confirmation and beneficiary discharge are separate, a confirmed source debit may first use a transit/clearing role; later evidence transfers it to advance or settlement. This replaces direct treatment; it is not an additional journal for the same movement.
- **Application neutrality:** Where advance and payable are already represented in GL, application may be operational matching only. Another policy may require control-account reclassification. Never reduce AP control both at payment and again at application for the same amount. Application never creates a second purchase expense, inventory cost, cash movement, or liability.
- Payment before invoice does not by itself prove goods/services receipt, title/risk transfer, expense, or inventory acquisition. Purchasing/Inventory evidence and policy determine recognition. A later invoice must not duplicate a prior valid accrual/recognition; source revision and Recognition Obligation/Unit lineage must converge.

### 32.48.9. Currency and FX

Reject cross-currency application by default. If later enabled, preserve source and target amounts/currencies, rate and source/time/policy, precision and rounding, functional-currency values, FX treatment, and reversal behavior. Advance measurement, realized/unrealized FX, rate source/date, and tax rules remain open for authoritative review.

### 32.48.10. Offline-First constraints

Offline clients may draft an advance request, attach local evidence, and queue an idempotent intent under a valid authorization grant. They cannot assert bank execution, provider acceptance, confirmed movement, or available advance without trusted evidence. Offline application remains provisional until server-side revalidation of supplier/entity/currency, source availability, target residual, holds, authorization, revisions, and concurrency. Competing devices converge to one valid result; rejected intents create no partial allocations. Stable local IDs survive retries. Offline operation cannot weaken approval separation or beneficiary-change controls.

### 32.48.11. Reconciliation

1. **Treasury ↔ bank/provider:** instructions, attempts, confirmed movements, statement/provider evidence, fees, returns/recalls, unmatched and unknown outcomes.
2. **Treasury ↔ AR/AP advance:** every eligible confirmed outgoing movement maps exactly once to an advance or controlled unresolved-payment queue; every refund/return links to original movement and advance lineage.
3. **AR/AP ↔ Purchasing ↔ Accounting Core:** advance source, accepted payable, application/reversal ledger, residuals, recognition obligations/units, journals, control balances, and timing differences. Inventory evidence remains Inventory-owned.

Classify differences (missing/duplicate event, amount/currency mismatch, timing, wrong supplier/entity, unallocated refund, FX, hold, unknown outcome), assign and age them, and resolve through new auditable events—not overwritten balances.

### 32.48.12. Core invariants

1. Purchase order/request alone is not confirmed payment, payable, inventory receipt, or journal.
2. Only trusted Treasury evidence confirms external movement.
3. One confirmed movement funds an advance once; duplicate imports converge idempotently.
4. Supplier advance and ordinary payable are distinct AR/AP types with source lineage.
5. Advance identity survives invoice arrival, application, refund, and correction.
6. Application cannot exceed source availability or target residual; concurrency is enforced at commit.
7. Application creates no new cash movement or duplicate purchase recognition.
8. A payable is reduced operationally only by accepted application or another authorized settlement event.
9. Refund/return/recall is a new linked event, not mutation of original movement.
10. Unknown outcome blocks unsafe retry and available advance.
11. Supplier, entity, currency, and beneficiary authority remain explicit.
12. Offline state is provisional when remote confirmation/current balance/concurrency is required.
13. Accounting Core owns final journal policy; AR/AP never writes GL directly.
14. Recognition Obligation/Unit identity and source revision prevent duplicate posting.
15. Material transitions are authorized, auditable, and evidence-linked.

### 32.48.13. Acceptance scenarios

1. Approved but unexecuted request creates no movement or available advance.
2. Confirmed payment before invoice creates one operational advance and no fabricated payable.
3. Duplicate Treasury confirmation via API and bank import creates one movement/source.
4. Later invoice acceptance creates a payable linked to Purchasing claim; it does not replace advance.
5. Partial application reduces advance availability and payable residual by the same accepted amount once.
6. Multiple advances fund one payable and one advance funds multiple payables atomically.
7. Over-application/concurrent competing application is rejected without partial writes.
8. Invoice lower than advance leaves residual; invoice higher leaves payable residual.
9. Supplier refund creates new incoming movement and linked adjustment; original payment remains immutable.
10. Return/recall after application creates an exception/recovery workflow.
11. Unknown provider outcome blocks blind retry and advance availability.
12. Beneficiary change after approval triggers revalidation/reauthorization.
13. Currency mismatch is rejected unless explicit FX capability/policy is enabled.
14. Offline request/application remains provisional until authorized synchronization.
15. Treasury, advance, AP, Purchasing, and GL reconciliation differences remain visible and attributable.

**Next step:** validate the advance design against issued cheques and bank-transfer/transit semantics, then continue POS/PSP and marketplace settlement. Statutory and journal policy remains open.
---
## 32.49. Issued Cheques and Bank Transfers: Instrument Lifecycle, Movement Evidence, Discharge, and Reconciliation

**Status:** Proposed architecture design (2026-11-25). This section applies the supplier payment and advance patterns in §§32.47–32.48 to two payment methods. It does not determine Iranian cheque law, Sayad obligations, statutory discharge, bank finality, journal templates, or account mapping.

### 32.49.1. Fundamental model: instruction, instrument, movement, and discharge are different facts

The system must not collapse the following into one generic "paid" flag:

1. **Payment obligation/source:** accepted payable, supplier advance request, refund, or another authorized purpose.
2. **Payment authorization:** approved amount, currency, creditor, beneficiary, method, and terms.
3. **Payment instruction:** request sent to bank/provider or internal cash/bank operator.
4. **Payment instrument:** where applicable, a cheque with its own identity, issue/delivery/expiry/presentation/return lifecycle. A bank transfer normally has no negotiable instrument lifecycle but has instruction and bank processing evidence.
5. **Treasury movement:** a confirmed debit/credit or other movement evidenced by bank/provider/cash records.
6. **Beneficiary receipt/discharge evidence:** evidence that the creditor or authorized beneficiary received value, to the extent required by contract, payment method, and applicable policy/law.
7. **AR/AP allocation and settlement state:** operational application to one or more open items, distinct from movement and instrument status.
8. **Accounting Core journal effect:** policy-controlled recognition/settlement posting, distinct from all operational states above.

A cheque may be issued and delivered without being presented or paid by the bank. A transfer instruction may be accepted by a bank without final debit, credit, or beneficiary availability. Conversely, bank debit may occur while beneficiary credit or final discharge remains unresolved. These states must remain separately observable.

### 32.49.2. Ownership and identities

- **Treasury** owns payment instructions, cheque instrument register, bank-transfer execution attempts, confirmed movements, bank/provider evidence, returned items, stop/cancel requests, bank reconciliation, and method-specific status.
- **AR/AP** owns the payable/advance balance and allocation to payment sources; it determines operational residual only from accepted settlement/allocation events, not from a cheque printout or submitted transfer request alone.
- **Purchasing** owns supplier terms, commercial disputes, accepted claims, and creditor identity.
- **Party Management** owns canonical creditor/beneficiary Party identity and relationships.
- **Accounting Core** owns recognition, journal effects, period control, and GL reconciliation.
- **Authorization/workflow** owns payment limits, maker-checker separation, signing authority, beneficiary verification, and stop/reissue approvals.

Keep stable IDs for PaymentInstruction, PaymentAttempt, ChequeInstrument, BankTransferReference, TreasuryMovement, BankStatementLine, PayableOpenItem, AdvanceSource, PaymentAllocation, and RecognitionObligation/Unit. External cheque serials, bank tracking numbers, IBAN/account identifiers, and statement references are scoped identifiers, not substitutes for internal immutable IDs. Store sensitive bank data under restricted access and expose masked representations to ordinary users.

### 32.49.3. Issued-cheque lifecycle

Model a cheque as an instrument aggregate linked to one approved payment instruction and one or more explicitly supported payment allocations. Minimum conceptual states/events:

1. **Draft/prepared:** cheque details entered but not authorized or issued; no payment effect.
2. **Approved for issue:** amount, currency, drawer/account, payee, date, maturity/post-date if applicable, purpose, and linked payable/advance are approved under signing policy.
3. **Issued:** the instrument is created/numbered and signed or otherwise validly executed under the organization's process. Issuance is not bank settlement.
4. **Delivered/handed over:** record recipient, time, delivery evidence, and whether recipient is the creditor or an authorized agent. Issuance and delivery are distinct.
5. **Outstanding/presentable:** instrument has been delivered and is awaiting presentation or maturity. An issued/delivered cheque remains a payment instrument in circulation, not proof of bank debit.
6. **Presented:** bank/clearing evidence shows presentation. Presentation is not necessarily payment.
7. **Paid/cleared:** bank evidence confirms the cheque was honored and the relevant account debit is confirmed. Store bank value/booking date, amount, fees, statement/clearing reference, and evidence.
8. **Returned/unpaid:** bank evidence identifies return/rejection and reason/code where available. Preserve the original instrument and return event; do not delete or mark it as never issued.
9. **Stopped/cancelled before payment:** stop-payment/cancellation request and bank confirmation are separate facts. A user request alone does not prove the bank has stopped payment.
10. **Lost/stolen/disputed:** freeze further actions, record incident/evidence, and require controlled stop/reissue workflow.
11. **Replaced/reissued:** create a new instrument identity linked to the original; do not recycle the cheque number or mutate the original lifecycle.
12. **Voided before issue:** retain audit evidence of unused/ spoiled stationery or numbering; it must never appear as a paid instrument.

A post-dated cheque's maturity/date condition must be modeled separately from issue and delivery. The system must not assume that maturity means presentation, payment, or discharge. Expiry/staleness rules are jurisdiction- and instrument-specific and remain subject to authoritative research.

A returned cheque may be re-presented only under a controlled method-specific rule, or replaced with a new instrument/payment instruction. Each presentation attempt and bank outcome must be recorded. A replacement cheque must not duplicate the economic payment or create a second payable settlement.

### 32.49.4. Bank-transfer lifecycle

Represent transfer instruction and attempts separately from bank movement:

1. **Prepared:** source account, beneficiary, amount/currency, purpose, reference, execution date, and linked obligation selected.
2. **Authorized:** approval and beneficiary validation completed; any material change invalidates or reopens approval as policy requires.
3. **Submitted:** instruction sent to bank/provider; submission receipt is evidence of submission, not necessarily execution.
4. **Accepted/queued/processing:** bank/provider acknowledges or queues the instruction. This is not automatically a confirmed debit or beneficiary receipt.
5. **Outcome unknown:** timeout, lost response, or contradictory evidence. Freeze blind retry; query the same bank reference/idempotency key and reconcile statements before a new instruction.
6. **Debited:** source bank account debit is confirmed from sufficiently reliable evidence. Record exact amount, currency, booking/value date, bank reference, charges, and statement lineage.
7. **Credited/beneficiary received:** where available, record bank/provider confirmation of destination credit or beneficiary receipt, including finality/recall status if exposed.
8. **Failed/rejected:** preserve bank/provider rejection and reason; distinguish rejection before debit from rejection after debit/automatic refund.
9. **Returned/reversed/recall:** record each new movement/event and link to original transfer. A recall request is not proof of returned funds; a return credit is not proof the original transfer never happened.
10. **Reconciled/closed:** close only when the relevant instruction, movement, bank evidence, beneficiary/discharge requirements, allocations, and GL effects reconcile or an authorized exception remains explicitly open.

For batch transfers, preserve batch identity and per-item identity/status. A partial batch success must not be represented as one all-or-nothing success. Each beneficiary payment has its own amount, reference, confirmation, return, and allocation lineage.

### 32.49.5. Payment allocation and AP discharge

A cheque or transfer may fund a supplier advance, settle an accepted payable, pay multiple open items, or be partially allocated where policy permits. The payment source and AR/AP allocation remain distinct.

- **Cheque issuance/delivery:** by itself does not create confirmed bank movement. Whether it reduces operational payable, moves it to a "payment instrument outstanding" state, or remains merely a committed payment depends on an explicitly selected AP policy and contractual/legal discharge rule.
- **Cheque cleared:** confirmed bank debit is stronger settlement evidence, but creditor discharge may still depend on applicable rules and beneficiary identity.
- **Transfer submitted/accepted:** does not by itself settle AP.
- **Transfer debited:** may support direct settlement or a transit/clearing path, depending on whether beneficiary credit/discharge is confirmed and the approved policy.
- **Transfer credited to beneficiary:** may satisfy a stronger discharge gate where reliable evidence exists, subject to creditor/beneficiary authority and policy.
- **Third-party beneficiary:** require documented authority connecting the payee to the creditor and the underlying obligation. A bank debit to an unrelated party must not silently settle the supplier payable.
- **Partial payment:** allocate only the amount supported by evidence and policy; preserve residual payable. Fees must be separately classified and must not reduce the supplier's settled amount unless contract/policy permits.
- **Unallocated payment:** retain as advance, unapplied source, or controlled unidentified-payment exception according to source purpose and evidence; never force allocation merely to clear a bank line.

If cheque issuance is operationally treated as a committed settlement before bank clearance, that state must remain distinct from cash/bank movement and from final accounting recognition. Reports must show both outstanding instruments and actual bank-cleared payments.

### 32.49.6. Conditional accounting alternatives — not policy

No journal template or account mapping is approved.

**Cheque alternative A — no GL settlement until honored:** Keep cheque issue/delivery in Treasury's instrument register; recognize settlement only when bank evidence confirms payment, subject to accounting policy. This avoids treating an unpresented cheque as a bank debit, but may not reflect every applicable contractual/statutory obligation.

**Cheque alternative B — instrument-outstanding reclassification:** If an approved accounting framework/policy requires reclassification at valid issuance/delivery, represent the obligation as a distinct outstanding-cheque/control state and clear it when bank honors the cheque. The reclassification must not credit the bank before actual debit, and the subsequent clearance must not settle the same payable a second time.

**Transfer alternative A — direct settlement on confirmed debit:** If policy treats reliable source-bank debit as the settlement event, apply the movement to the payable and credit the source bank role once. Do not also post a transit release for that same amount.

**Transfer alternative B — transit/clearing:** If source debit and beneficiary receipt/discharge are distinct, a confirmed debit may enter a payment-in-transit/clearing role; later beneficiary-credit/discharge evidence releases that balance to the appropriate settlement role. This is an alternative to direct settlement, not an extra journal layered on top of it.

**Non-negotiable control:** one economic movement and one Recognition Obligation/Unit must not produce duplicate bank, AP, advance, expense, or clearing effects across Treasury, AR/AP, bank import, and manual confirmation routes. A returned/recall event is a new linked event and may require a reversal/recovery under policy; it does not rewrite the original confirmed movement.

### 32.49.7. Reconciliation and exception queues

Maintain separate but linked reconciliation views:

1. **Cheque register ↔ bank statement:** issued/delivered outstanding instruments, presentations, cleared items, returns, stops, voids, replacements, amount/date/serial mismatches.
2. **Transfer instructions ↔ bank/provider:** submitted/accepted/unknown/failed instructions, debit/credit evidence, bank references, batch item statuses, fees, returns, duplicate instructions.
3. **Treasury movements ↔ AR/AP:** confirmed movement amount/currency/beneficiary and allocation to payable/advance/unapplied exception; no movement is allocated twice.
4. **AR/AP ↔ Accounting Core:** operational payable residual, instrument outstanding status, payment allocations, transit/clearing balance, journal and control-account balances.
5. **Supplier/beneficiary evidence:** confirm that creditor and payee relationship is supported and disputes/holds remain visible.

Classify unmatched items as missing movement, unmatched debit/credit, duplicate statement line, cheque outstanding, stale/returned cheque, transfer outcome unknown, beneficiary mismatch, fee variance, partial batch, timing, or GL mismatch. Assign owner, age, evidence, and next action. Do not auto-close material differences by editing balances.

### 32.49.8. Offline-First and security constraints

Offline users may prepare a cheque draft or transfer instruction and queue an approval/execution intent if a valid authorization grant permits. They cannot claim bank submission, cheque delivery, bank clearance, confirmed transfer debit, beneficiary credit, or final discharge without appropriate evidence. Offline cheque numbering must follow the approved controlled stationery/series process; never allocate a duplicate external serial. Offline transfer retries use stable idempotency and require server-side resolution of unknown outcomes.

Enforce maker-checker separation, signing authority, per-entity/source-account limits, beneficiary verification, dual approval for sensitive changes, restricted bank-detail visibility, tamper-evident audit, and immutable evidence references. Stop-payment, replacement, reissue, and manual bank confirmation require explicit capabilities and reason codes. Do not let a service identity fabricate external bank evidence.

### 32.49.9. Core invariants

1. Payment authorization, submission, instrument issuance, delivery, presentation, bank debit, beneficiary credit, AP allocation, and GL posting are separate facts.
2. A cheque is not a bank movement merely because it is printed, signed, or delivered.
3. A transfer submission/acceptance is not necessarily debit, beneficiary credit, or final discharge.
4. Unknown outcome blocks blind duplicate execution.
5. A stop request is not confirmed stop; a recall request is not returned funds.
6. Returned/reversed instruments and transfers remain historically visible and linked.
7. Replacement/reissue has a new identity and cannot duplicate economic settlement.
8. One confirmed movement is imported and allocated once across all ingestion routes.
9. Payee must be the creditor or an evidenced authorized beneficiary before AP discharge.
10. Fees, FX, partial batch outcomes, and residuals remain separately represented.
11. Transit and direct-settlement alternatives are mutually exclusive for one movement.
12. Instrument outstanding, operational AP status, Treasury movement, and GL status are separately reportable.
13. Offline intents remain provisional until required central validation and external evidence arrive.
14. Every material transition is authorized, evidenced, idempotent, and auditable.

### 32.49.10. Acceptance scenarios

1. Cheque prepared but not issued creates no settlement.
2. Issued and delivered cheque remains outstanding until bank/policy evidence changes its status.
3. Presentation followed by return does not mark payable finally settled.
4. Stop request without bank confirmation leaves stop status unresolved.
5. Reissued cheque links to original and cannot create duplicate settlement.
6. Transfer submitted/accepted but not debited does not create confirmed movement.
7. Source debit with beneficiary credit unknown enters the configured transit/exception path or remains unresolved; no invented beneficiary receipt.
8. Unknown transfer result blocks blind retry and duplicate payment.
9. Partial batch transfer reconciles successful, failed, and unknown items individually.
10. Third-party beneficiary without authority does not discharge supplier payable.
11. Partial cheque/transfer allocation leaves the correct payable residual.
12. Bank fee is separately recorded and does not silently reduce supplier settlement.
13. Returned transfer/cheque creates a new linked event and recovery workflow.
14. Duplicate bank statement/API/manual evidence converges to one movement.
15. Treasury, AP, instrument register, bank statement, and GL differences remain visible until resolved.

**Next step:** design POS/PSP collection, settlement batches, fees, reserves, chargebacks/refunds, and marketplace gross-to-net flows using the same distinction between authorization, capture, movement, beneficiary settlement, allocation, and recognition. Iranian cheque/Sayad and banking rules require current authoritative research before implementation.


## 32.50. POS/PSP Collection, Settlement, Refunds, Chargebacks, and Marketplace Gross-to-Net

**Status:** Provisional architecture proposal. This section defines domain boundaries, identities, evidence, lifecycle, reconciliation, and invariants. It does not approve statutory revenue timing, tax treatment, account mapping, journal templates, provider finality, merchant-of-record status, or mandatory settlement/discharge rules.

### 32.50.1. Purpose and scope

Model card-present POS and online/provider-mediated collections without treating checkout success, authorization, capture, provider balance, settlement batch, and net bank payout as interchangeable. Preserve traceability from commercial obligation through payment attempt, provider/acquirer evidence, Treasury movement, AR/AP allocation, seller/platform settlement, and Accounting Core recognition.

The model covers direct merchant acquiring, online PSPs, payment aggregators/facilitators, wallets acting as intermediaries, and marketplace payment orchestration. Provider-specific behavior belongs in versioned capability/adapter contracts, not universal assumptions.

### 32.50.2. Distinct concepts and identities

1. **Commercial order/sale:** Sales owns direct commerce facts; PinMarket owns marketplace order facts, fulfilment, cancellation, returns, pricing, and contractual seller/platform attribution. An order is not automatically a posted sale, receivable, or payment.
2. **Payment intent:** instruction to collect an amount/currency for a purpose, merchant context, and intended beneficiary. It may expire or be superseded; it is not movement evidence.
3. **Payment attempt:** one external request with its own immutable internal ID, provider reference, idempotency key, request fingerprint, timestamps, and outcome. A retry must not silently create a second charge.
4. **Authorization:** issuer/acquirer approval or hold, where supported. It is not capture, bank debit, settlement, or seller payout.
5. **Capture:** request and provider-confirmed capture are distinct events. Capture is collection evidence but does not prove bank payout or commercial revenue recognition.
6. **Payment transaction:** canonical externally identified collection/refund/void/chargeback transaction linked to one or more attempts and immutable evidence.
7. **Settlement item/batch:** provider/acquirer statement of captured transactions, fees, refunds, reserves, adjustments, and net payable for a cycle. It is not necessarily a bank transfer.
8. **Payout instruction/payout:** instruction to remit provider funds to a merchant account and the separately evidenced bank movement/credit. One payout may cover many batches; one batch may be paid in installments or split across beneficiaries.
9. **Treasury movement:** confirmed cash/bank/wallet movement supported by authoritative evidence. A settlement report alone does not prove bank credit unless the specific provider contract makes it authoritative for that stage.
10. **AR/AP open item/allocation:** organization-scoped receivable/payable and append-only application to receipts, refunds, fees, seller settlement obligations, or recoveries.
11. **Recognition obligation/journal:** Accounting Core evaluates commercial and financial facts under versioned policy. A capture callback is not a universal revenue-recognition trigger.

Identifiers are scoped by provider/acquirer, merchant account, legal/operating entity, environment (test/live), currency, and provider namespace. Preserve provider IDs and internal immutable IDs; never assume external references are globally unique.

### 32.50.3. Channel distinctions

- **Physical POS:** terminal approval, receipt, offline/store-and-forward acceptance, batch close, acquirer clearing, and bank credit may be separate. Offline terminal acceptance remains provisional until the acquirer confirms it under the contracted protocol.
- **Online PSP:** checkout/session, redirect/SDK, authorization/capture, asynchronous webhook, provider ledger, settlement report, and bank payout are separate stages. Browser return pages are untrusted navigation, never settlement evidence.
- **Aggregator/payment facilitator:** a master merchant account may allocate submerchant balances. Master-account payout is not automatically each seller's bank receipt or discharge.
- **Wallet:** internal wallet liability/balance movement is not necessarily external cash movement; funding and redemption require separate evidence.
- **Marketplace orchestration:** platform may coordinate collection and split instructions, but seller private books remain seller-owned. Seller gross entitlement and platform commission are distinct economic components.

### 32.50.4. Lifecycles

**Intent:** created → awaiting customer → submitted → partially/fully authorized (if supported) → capture requested → partially/fully captured → expired/cancelled. Declined, abandoned, and expired intents remain auditable.

**Attempt:** created → sent → provider accepted/processing → confirmed success / confirmed decline / confirmed failure / outcome unknown. Later webhook or lookup can resolve unknown. Event arrival order is not transition order.

**Transaction:** authorized → captured (possibly partial/multiple) → clearing/settlement → payout, with independent void, reversal, refund, dispute, chargeback, representment, and recovery events. Provider-specific transitions are versioned; no destructive status overwrite.

**Settlement batch:** assembling/open → provider closed/finalized → imported/validated → reconciled/partially reconciled → disputed/exception → closed. Corrections reopen through explicit linked adjustment/reconciliation events; source evidence remains immutable.

**Payout:** expected → instructed/submitted → accepted/processing → outcome unknown → provider debit confirmed → beneficiary credit confirmed (where evidence exists) → reconciled. Failed, returned, recalled, split, partial, and duplicate payout reports are linked events. Provider payout state and bank statement state remain separate.

### 32.50.5. Webhook, callback, polling, and security

1. Verify provider signatures against exact raw request bytes and documented key-rotation rules before trusting payload fields. Timestamp tolerance helps but is not replay protection alone.
2. Persist authenticated event envelope (provider, merchant account, environment, event ID/type/version, provider object ID, event/received timestamps, payload hash, key version, protected evidence reference) before acknowledgement according to provider retry semantics.
3. Enforce uniqueness on provider + merchant account + environment + event ID where available. If no stable event ID exists, use a documented versioned fingerprint, not a claimed universal guarantee.
4. Treat delivery as at-least-once and possibly delayed, duplicated, missing, or out of order. Use provider sequence/version/cursor where available; otherwise retrieve canonical provider object state and quarantine ambiguous conflicts.
5. Validate amount, currency, merchant, environment, transaction reference, intent/order association, and beneficiary against locally created requests. Never trust redirect parameters or arbitrary callback account IDs.
6. Use outbound idempotency keys for create/authorize/capture/refund/void where supported. Persist key and request hash before transmission; never reuse one key for a different economic request.
7. Timeout after transmission means **outcome unknown**, not failure. Lookup by key/reference and reconcile before retry. No blind retry that can double-charge.
8. Webhook, polling, provider reports, terminal files, manual import, and bank statements converge on canonical transaction/movement identities; every ingestion route is independently idempotent.
9. Protect and rotate secrets, scope credentials per merchant/environment, redact logs, restrict raw payment data, and never store prohibited authentication data (e.g. CVV, PIN, full track data). Prefer tokenization/provider-hosted collection; PCI scope requires specialist assessment.
10. Separate durable webhook inbox from business processing using retryable workers/outbox. Failed downstream processing remains observable and recoverable.

### 32.50.6. Amount decomposition

Represent money with currency and exact minor-unit/precision rules; never use floating point. Preserve gross, fee, fee tax, refund, chargeback, reserve, release, adjustment, and net as separate typed amounts and source evidence.

A normalized provider settlement equation may be:

Net payable = captured gross − refunds − chargebacks − provider/acquirer fees − fee taxes − authorized deductions − reserve withheld + reserve released ± evidenced adjustments.

This is a reconciliation equation, not a universal journal or statutory formula. Normalize provider sign conventions without discarding originals. Never subtract a fee twice if reported net already includes it.

Illustrative arithmetic only: sale capture 1,000,000 units less provider fee 20,000 yields expected payout 980,000 if no other items exist. The fee does not, by definition, reduce the commercial sale amount; who bears it and its tax treatment depend on contract and policy. No journal is prescribed.

### 32.50.7. Refunds, voids, chargebacks, reserves, negative balances

- **Void/authorization reversal** releases/cancels an authorization before capture where supported; it is not a refund of settled funds.
- **Refund** is a new linked transaction referencing original capture. Support full/partial and multiple partial refunds, pending/failed/unknown, and provider settlement deduction. Successful cumulative refunds cannot exceed refundable captured amount unless a separately authorized adjustment is classified.
- **Chargeback/dispute** is a separate lifecycle with reason, amount, deadlines, evidence, provisional debit, representment, win/loss, fee, and final adjustment. It never rewrites original sale/capture.
- **Reserve/rolling reserve** distinguishes withheld amount, held balance, release eligibility, actual release, and forfeiture. Reserve is not automatically fee or bank payment.
- **Negative provider/merchant balance** is a distinct liability/recoupment obligation or future payout offset. Do not net against unrelated seller funds without contractual authority and traceable allocation.
- **Refund funding source** (current provider balance, future deduction, merchant bank debit, platform-funded, etc.) is explicit. Original receipt and refund funding movement are different events.
- **Return after payout** creates a linked recovery/receivable/chargeback obligation; completed payout remains immutable.

### 32.50.8. Marketplace gross-to-net

Maintain per-order/per-seller/per-currency decomposition, at least:

1. Customer commercial gross and separately identified delivery/tax/other components.
2. Seller gross entitlement and adjustments under seller terms.
3. Platform commission/service fee and any tax on that fee.
4. PSP/acquirer fee and contractually responsible party (seller, platform, shared).
5. Refunds, discounts, chargebacks, penalties, reserve withholding/release, delivery deductions, and authorized adjustments.
6. Seller payable/receivable and platform payable/receivable as separate open items where applicable.
7. Actual provider payout and bank receipt, potentially net, split, delayed, combined, or paid to a master account.

Illustrative only: customer gross 1,000,000; seller contractual entitlement 900,000; platform commission 100,000; PSP fee 20,000. If platform bears PSP fee, platform net before other items is 80,000 and seller entitlement remains 900,000. If seller bears the fee, seller net may be 880,000 while platform commission remains 100,000. Actual payout topology may combine or split these amounts. This example does not decide merchant-of-record, principal/agent, VAT, gross/net presentation, or journal entries.

PinMarket owns marketplace order facts, seller/platform contractual split instructions, and operational coordination. It publishes versioned auditable facts through integration contracts. Accounting owns each entity's private ledger and policy. Do not copy seller chart of accounts, journals, bank data, customer balances, or unrelated transactions into platform systems. Marketplace order ID alone cannot establish seller revenue or platform commission recognition.

### 32.50.9. Ownership and integration

- **Sales/commerce:** commercial sale, fulfilment, cancellation, returns, discounts, and source revisions.
- **PinMarket marketplace:** marketplace order lifecycle and seller/platform contractual allocation facts, not seller private books.
- **Treasury:** payment intent/attempt orchestration, provider/terminal evidence, confirmed receipts/refunds/payout movements, settlement batches, provider balances, and bank/provider reconciliation.
- **AR/AP:** organization-scoped operational receivables/payables, seller payable, customer balance, refund/chargeback obligations, advances, and append-only allocation/unallocation.
- **Party Management:** canonical counterparty identity and authorized relationships; merchant/provider accounts are separately modeled and linked.
- **Accounting Core:** recognition eligibility/policy, journal, period controls, GL, and subledger-to-GL reconciliation.
- **Inventory:** remains independent; fulfilment/return/stock facts may be source evidence, but capture alone does not create inventory movement or cost recognition.

Use versioned source events, source identity/revision, recognition obligation/unit IDs, event hashes, and producer cursors. Outbox/inbox, replay protection, idempotency, and quarantine of conflicting/out-of-order revisions are required. One payment event may feed Treasury and AR/AP independently; Accounting Core evaluates its own recognition obligation without duplicating economic facts.

### 32.50.10. Reconciliation layers

Assign owner, frequency, tolerance, exception queue, and closure gate for each:

1. Intent/attempt ↔ provider transaction: amount, currency, merchant, references, authorization/capture/refund, duplicates, unknowns.
2. Captured transactions ↔ settlement batch: included/excluded, late, duplicated, partial, refunded, disputed, adjusted.
3. Settlement batch ↔ provider balance/payout instruction: gross, fees/taxes, reserves/releases, adjustments, net payable, residual.
4. Payout instruction ↔ bank statement: bank debit/credit, value date, beneficiary/account, split/combined payouts, returned/unknown outcomes, bank charges.
5. Treasury movements ↔ AR/AP: receipts, refunds, chargebacks, seller payables, platform receivables, fee responsibility, allocations.
6. AR/AP ↔ Accounting Core: operational versus recognized GL balances, timing differences, held items, policy exceptions.
7. Marketplace seller/platform ↔ provider/PinMarket: seller entitlement, commission, PSP fee allocation, reserves, refunds/chargebacks, payout, residual.

Every match stores method, evidence IDs, confidence/status, actor or rule version, timestamp, and reversal/unmatch history. Automatic matching may propose; policy-controlled confirmation closes. Never force a net payout to match a single gross sale without decomposing items.

### 32.50.11. Offline-First and POS continuity

- Local order, payment intent, terminal request, and receipt may be provisional facts with device ID, monotonic local sequence, local/server timestamps, and idempotency identity.
- Terminal offline approval/store-and-forward is labelled according to actual terminal/acquirer evidence. Local approval display cannot claim settlement, irrevocability, or bank credit.
- Offline devices cannot mint authoritative provider capture, settlement, payout, bank credit, chargeback resolution, or seller discharge evidence.
- Sync must handle late terminal batches, duplicate sync, clock drift, sequence gaps, revoked/stale leases, and conflicting revisions.
- Refund, payout destination change, manual settlement confirmation, chargeback acceptance, and reserve release require online authorization or narrow signed leases with expiry, limits, maker-checker, and replay prevention; some actions may be online-only.
- Never cache PAN/CVV/PIN or unnecessary raw provider payloads offline. Encrypt local data and support revocation where appropriate.

### 32.50.12. Recognition boundary

Authorization, capture, settlement inclusion, provider balance credit, payout instruction, bank credit, and AR/AP allocation are not universal proxies for sale revenue recognition. Recognition depends on sale/fulfilment/acceptance/return terms and applicable policy. PSP fees, fee taxes, reserves, chargebacks, refunds, and platform commissions may create separate recognition obligations and timing.

Possible treatments (alternatives only) include direct settlement on authoritative bank receipt, provider receivable/clearing while PSP holds funds, separate fee expense/receivable treatment, reserve asset/receivable classification, and seller payable/platform commission separation. Legal entity, contract, provider custody/finality, statutory rules, and approved policy determine use. No chart, debit/credit template, VAT treatment, gross/net presentation, or recognition trigger is frozen.

### 32.50.13. Invariants

1. One economic payment/refund/chargeback event is recognized once across webhook, polling, report import, manual entry, and bank statement routes.
2. Authorization ≠ capture; capture ≠ payout; payout instruction ≠ bank credit; bank credit ≠ automatic seller discharge.
3. Browser redirect/client success is never authoritative settlement evidence.
4. Unknown outcome blocks blind retry and duplicate execution.
5. Original sale, capture, refund, chargeback, and payout evidence is immutable; corrections are linked events.
6. Amount, currency, merchant, environment, and beneficiary are validated at every boundary.
7. Partial capture/refund/payout and partial batch success remain itemized.
8. Fees, fee taxes, reserves/releases, chargebacks, and adjustments are explicit and cannot be silently netted twice.
9. Seller entitlement, platform commission, PSP fee responsibility, and payout remain distinct.
10. Platform order identity never substitutes for seller accounting source identity or entity authority.
11. Reconciliation differences remain visible; no forced balancing entry hides them.
12. Offline evidence remains provisional until validated by relevant external authority and policy.
13. Transitions are authorized, auditable, versioned, and idempotent; no destructive overwrite of finalized facts.
14. Recognition policy is independent from provider status and evaluated by Accounting Core.
15. Payment security and data minimization prohibit storing sensitive authentication data outside permitted specialist-controlled systems.

### 32.50.14. Acceptance scenarios

1. Browser success redirect without verified provider evidence does not mark captured.
2. Valid signed webhook delivered twice produces one canonical transaction effect.
3. Duplicate event ID with altered payload is quarantined and alerted.
4. Out-of-order callbacks converge through provider sequence/canonical lookup without state regression.
5. Timeout after capture request becomes unknown; no second charge before lookup.
6. Legitimate separate attempts remain distinguishable; provider idempotency prevents duplicate capture for one intent.
7. POS offline approval stays provisional until acquirer evidence; late decline/reversal remains linked.
8. Partial capture followed by multiple partial refunds preserves totals and refundable remainder.
9. Void before capture is not represented as refund after settlement.
10. Chargeback after payout creates new linked obligation; original sale/payout remain unchanged.
11. Settlement batch reconciles fees, fee tax, reserve withheld/released, refunds, chargebacks, and net exactly once.
12. One batch paid in multiple payouts and multiple batches combined in one payout reconcile without forced one-to-one matching.
13. Partial payout or failed beneficiary item leaves explicit residual/exception.
14. Duplicate settlement and bank statement imports do not duplicate movement/allocation.
15. Marketplace decomposition preserves seller entitlement and platform commission when PSP fee payer changes by contract.
16. Master-account payout does not discharge every submerchant payable without allocation evidence.
17. Negative provider balance is not silently offset against unrelated seller.
18. Currency, merchant, environment, or beneficiary mismatch is rejected/quarantined.
19. Reconciliation adjustment creates linked audit event; imported evidence is unchanged.
20. Sale recognition is not triggered solely by capture where fulfilment/acceptance policy is unmet.
21. Treasury receipt, AR/AP allocation, and GL recognition can be reconciled independently with timing differences.
22. Expired/revoked offline lease cannot execute high-risk refund or payout-destination change.

**Next step:** define provider-neutral data contracts and a provider capability matrix, then a POS/PSP reconciliation MVP (manual import plus idempotent webhook inbox) before direct bank/PSP API integration. Iranian payment, tax, e-invoice, merchant-of-record, and evidence-retention requirements need current authoritative research.


## 32.51. Provider-Neutral Payment Contracts and Reconciliation MVP Boundary

**Status:** Provisional architecture proposal. Provider selection, bank APIs, legal/tax/accounting policy, and seller discharge are not frozen.

### 32.51.1. Contracts
The integration boundary is split into six versioned contracts: Payment Intent, Payment Attempt, Provider Event, Settlement Batch, Payout, and Reconciliation. Each carries immutable internal identity, organization/legal entity, provider/merchant scope, amount/currency where applicable, source identity/revision, evidence references, timestamps, and version. Provider-specific SDK types and status names remain inside adapters.

### 32.51.2. Identity and idempotency
Every external event receives an immutable ingestion ID. Deduplication precedence is provider+merchant+environment+stable event ID, then provider object ID+sequence/version, then a documented fingerprint of authenticated immutable evidence. The fallback is only a deduplication aid. Outbound operations use a domain operation ID plus provider idempotency key where supported. Timeout means UNKNOWN until lookup/reconciliation resolves it.

### 32.51.3. Durable inbox
Processing is durable and asynchronous: receive, authenticate, persist inbox, acknowledge, normalize, validate, correlate, project idempotently, reconcile. Duplicate events are no-ops after identity validation; altered payloads under an existing identity are integrity exceptions. Missing/out-of-order events are resolved from provider lookup/report evidence or quarantined.

### 32.51.4. Settlement-file MVP
Before direct provider APIs, support controlled settlement-file import with immutable source file/checksum, provider/account scope, import time, parser version, operator, schema detection, deterministic row identity, duplicate idempotency, amount/currency/account validation, malformed-row quarantine, correction-file lineage, and authorized immutable manual adjustments. Import alone creates no journal entry.

### 32.51.5. Layered reconciliation
Use exact provider identity; deterministic financial key only where provider fields are reliable; controlled candidate matching with approved tolerance; and an exception queue for duplicates, missing items, amount/currency mismatch, unknown outcome, partial settlement, fee mismatch, reserve/chargeback adjustment, and unrecognized payout. Automatic matches retain rule version and evidence; ambiguous matches remain unresolved.

### 32.51.6. Release gates
Net equal to bank payout is insufficient. Closure requires authenticated/classified evidence, duplicate detection, deterministic identity or explicit exception, decomposition of fees/taxes/refunds/chargebacks/reserves/adjustments, batch-to-payout linkage including partial/combined topology, required bank evidence, visible owned exceptions, authorized immutable adjustments, entity/currency boundaries, and versioned reversible close status.

### 32.51.7. Capability registry and adapters
Record explicit provider support/limits for authorization/capture, partial/multiple capture, void/reversal, refund, idempotency, event signature/sequence, canonical lookup, settlement reports/cycles, fees/taxes, reserves, chargebacks, split payout, payout status, bank evidence, FX, webhook retry semantics, and API limits. Adapters own protocol/schema/authentication details; domain services own economic invariants, lifecycle legality, idempotency, reconciliation, and authorization.

### 32.51.8. Reconciliation MVP boundary
First slice: authenticated/idempotent event inbox, normalized transaction/refund/chargeback events, immutable idempotent settlement import, exact/deterministic reconciliation, exception queue, payout-to-batch linkage without one-to-one assumptions, and audit trail. It excludes direct money-movement execution, automatic journal posting from settlement import, and automatic seller discharge.

### 32.51.9. Acceptance scenarios
Duplicate file/webhook produces one effect; altered payload under an existing event identity is quarantined; timeout remains unknown until resolution; fees/reserves/refunds/chargebacks reconcile by component; many-to-one and one-to-many batch/payout relationships reconcile; ambiguous matches remain exceptions; unauthorized manual adjustments are rejected; wrong merchant/environment/currency imports are quarantined; parser upgrades preserve evidence; settlement import alone produces no journal; unrecognized payout remains an exception; unmatch creates a linked correction without changing source evidence.

**Next step:** define the capability registry and provider-neutral persistence model, then select a real PSP/POS adapter only after capability, security, legal, and custody assessment.


## 32.52. Provider Capability Registry and Provider-Neutral Persistence Model

**Status:** Provisional architecture proposal. This section defines persistence boundaries and invariants for the provider-neutral payment contracts; it does not select a provider, freeze legal/tax/accounting policy, or authorize direct money movement.

### 32.52.1. Persistence boundary and ownership
The payment integration persistence model is organized around durable evidence, normalized operational records, and rebuildable projections. The authoritative source for an external payment fact is authenticated provider evidence or controlled settlement/bank evidence; a mutable status projection is never the sole historical record.

Minimum persistence areas:
1. **Provider Account:** organization, Accounting Entity/legal-entity scope, provider, merchant account, environment, external merchant identifier, adapter/version compatibility, capability-profile reference, scoped credential reference, status, and audit metadata.
2. **Payment Intent:** the internal request to obtain or collect a specified amount for a business purpose. One intent may have multiple attempts.
3. **Payment Attempt:** one operational attempt against a provider/payment route. It records request identity, provider operation identity where available, idempotency key, timestamps, outcome, and evidence links. One attempt may have many provider events.
4. **Payment Transaction:** normalized provider/economic transaction identity used to correlate authorization/capture/result evidence. It is not synonymous with an attempt. Multiple attempts may link to one transaction only when authoritative evidence proves that relationship.
5. **Provider Event Inbox:** immutable authenticated inbound evidence plus processing metadata; raw evidence is retained separately from normalized projection.
6. **Settlement Batch:** provider-reported aggregation of transaction components for a merchant account and settlement cycle.
7. **Payout:** provider-to-merchant/bank disbursement or reported payout obligation, linked to batches through explicit allocation records.
8. **Reconciliation:** durable record of a reconciliation run, rule/version, match decisions, exceptions, and authorized corrections.
9. **Evidence Artifact:** immutable webhook payload, settlement file, provider report, bank statement, or equivalent source evidence with provenance, checksum/content identity, source scope, timestamps, parser/normalizer version where applicable, and retention/audit metadata.
10. **Audit/Outbox/Sync metadata:** cross-cutting records for actor/action/evidence, durable outbound events, and offline synchronization state.

### 32.52.2. Organization, legal entity, merchant account, and environment isolation
Every provider-scoped record carries an explicit organization and Accounting Entity/legal-entity boundary where applicable. Provider merchant account and environment (\`test\`/\`live\` or provider equivalent) are part of identity.

Records from different organizations, legal entities, merchant accounts, or environments must never be silently correlated. Cross-entity settlement or payout requires an explicit supported relationship and evidence; equal amount, timestamp, or provider object ID is insufficient.

Credentials are referenced by scoped secret identifiers and are not copied into ordinary payment records, logs, exports, offline caches, or evidence payloads except where explicitly required and permitted after prohibited-data filtering.

### 32.52.3. Capability registry model
The capability registry is versioned and provider/account/environment scoped. Each capability entry records:
- provider and merchant-account scope;
- capability code and semantic version;
- status: supported, unsupported, conditional, or unknown;
- limits/parameters;
- required evidence/authentication mode;
- adapter version and provider-neutral contract version tested;
- effective-from/effective-to;
- source/evidence and verification date;
- compatibility/deprecation metadata.

Capabilities are semantic, not merely endpoint names. For example, \`refund\` must distinguish partial, multiple, late, and post-settlement refund support and its conditions.

Historical operations retain the capability/adapter snapshot relevant to the decision made at execution time. Registry changes affect future eligibility, not historical outcomes.

Unknown capability is not equivalent to unsupported capability. A required unknown capability must block the operation or route it to an explicitly approved manual path.

### 32.52.4. Canonical identities and uniqueness
The model uses stable internal IDs plus provider/source identities. Conceptual uniqueness rules:
1. Provider Account: organization + legal entity + provider + merchant account + environment.
2. Payment Intent: internal intent ID and source identity/revision where externally sourced; retries reuse the same intent.
3. Payment Attempt: internal attempt ID; outbound operation ID is unique within its scope; provider idempotency key is unique within provider merchant-account/environment for its retention window.
4. Provider Event: provider + merchant account + environment + stable event ID; next identity level is provider object ID + documented sequence/version.
5. Settlement Batch: provider + merchant account + environment + authoritative batch ID/version.
6. Payout: provider + merchant account + environment + authoritative payout ID/version.
7. Settlement component/row: immutable source-artifact identity + deterministic row/component identity.
8. Reconciliation: run ID plus deterministic rule/version and source scope.

Uniqueness should be enforced at the persistence boundary where practical, not only in application code. An idempotency key must not be reused for a different economic operation within its provider scope.

### 32.52.5. Source evidence versus state projection
External events and imported evidence are append-only inputs. Current operational state is a projection derived from validated inputs and may be recomputed or repaired without rewriting source evidence.

The model therefore separates immutable evidence, normalized event/transaction records, current-state projections, reconciliation decisions/exceptions, and authorized corrections/reversals with lineage.

A late, duplicate, or out-of-order event may change a projection after validation, but cannot alter the original payload, source file, checksum, or prior audit record. Reprocessing creates a new projection/version lineage.

### 32.52.6. Relationship cardinalities
Baseline relationships:
- one Payment Intent -> zero/many Payment Attempts;
- one Payment Attempt -> zero/many Provider Events;
- one Payment Transaction -> one/many authoritative provider objects, with explicit object role/type;
- one Settlement Batch -> many settlement components;
- one transaction may appear in multiple settlement contexts only when the provider explicitly reports split/partial/multi-cycle settlement;
- one Payout <-> many Settlement Batches and one Settlement Batch <-> many Payouts are both allowed through explicit allocation/link records;
- one Reconciliation Run -> many match decisions and exceptions;
- one Evidence Artifact -> many normalized records may reference it, while the artifact is stored once.

The model must not assume one attempt equals one transaction, one batch equals one payout, or one payout equals one batch.

### 32.52.7. Settlement components and payout allocation
Settlement arithmetic is persisted at component level. It can represent gross transaction amount, fees, evidenced fee taxes, reserves/holds, refunds, chargebacks, adjustments, net settlement amount, currency, and authoritative provider references.

Payout-to-batch relationships use allocation/link records carrying amount, currency, source/target IDs, provider reference, and reconciliation evidence. Allocation totals are checked against authoritative payout amounts under an explicitly versioned tolerance policy; unresolved differences remain exceptions.

Partial batch settlement, combined payouts, payout deductions, and corrections must be representable without changing original settlement evidence.

### 32.52.8. Adapter compatibility and capability snapshots
An adapter is versioned independently from provider-neutral domain contracts. Persisted operations record the adapter version and contract version that interpreted or produced them, plus the capability snapshot used for eligibility where relevant.

Adapter upgrades must remain backward-readable for historical evidence. Reprocessing with a new parser/normalizer creates a new projection/version lineage rather than silently rewriting historical interpretation.

### 32.52.9. Offline-first persistence and synchronization metadata
Offline clients may persist local intents, attempts, reconciliation work items, and evidence only within their authorized offline scope. Each locally created record has a stable local identity, origin device/session identity, creation time, sync status, and server correlation once synchronized.

Synchronization is idempotent and monotonic at source-revision level. Retries converge on the same server identity. Conflicting edits to mutable projections are resolved by domain rules; immutable payment evidence is never destructively merged.

Offline clients must not fabricate provider confirmation, settlement, bank debit/credit, or final discharge. Provider-dependent actions remain pending/unknown until authoritative evidence arrives. Sensitive provider credentials and prohibited payment data are not copied into offline stores merely to enable synchronization.

### 32.52.10. Reconciliation and correction persistence
A reconciliation decision records source identities, rule/version, match type, evidence, actor/system identity, timestamp, and resulting status. Automatic matches are reproducible from stored rule version and evidence references.

Manual correction is append-only: it creates a correction/reversal linked to the original decision or projection and requires policy-defined authorization. It does not mutate or delete the original provider event, settlement file, bank evidence, or prior reconciliation decision.

### 32.52.11. Persistence invariants and acceptance scenarios
Core invariants:
1. One authenticated provider event cannot create two business effects.
2. One settlement source row cannot create two financial effects.
3. One provider idempotency key cannot be reused for a different operation within its scope.
4. Different merchant accounts/environments/entities cannot cross-correlate implicitly.
5. Current state is traceable to source evidence and projection/version lineage.
6. Historical evidence is immutable and corrections preserve lineage.
7. Capability changes affect future eligibility, not historical facts.
8. Payout/batch reconciliation supports many-to-many topology.
9. Currency mismatches cannot be silently normalized into a match.
10. Offline retries converge idempotently.

Acceptance scenarios include duplicate webhook/file, same payout spanning several batches, one batch paid across several payouts, partial settlement, corrected provider file, adapter upgrade/replay, capability downgrade, wrong merchant/environment import, offline retry after reconnect, and manual correction preserving original evidence.

**Next step:** define implementation-level schema/aggregate contracts and the capability-registry verification lifecycle, while keeping provider selection and legal/tax/accounting policy open.

## 32.53. Implementation-Level Payment Persistence and Capability Lifecycle Contracts

**Status:** Provisional implementation architecture. This section narrows §32.52 into aggregate boundaries, lifecycle contracts, and database-enforceable invariants without freezing a specific ORM, database schema, provider, legal/tax policy, or production deployment topology.

### 32.53.1. Aggregate boundaries
The persistence model is divided into these logical aggregates:

1. **ProviderAccount aggregate:** provider account identity, merchant account/environment scope, capability-profile reference, adapter compatibility, credential references, activation state, and audit lineage.
2. **PaymentIntent aggregate:** intent identity, source identity/revision, business purpose, amount/currency, current projection, and attempt references.
3. **PaymentAttempt aggregate:** attempt identity, intent reference, operation identity/idempotency metadata, provider transaction correlation, current outcome projection, and event references.
4. **ProviderEvent aggregate:** immutable authenticated event/evidence identity, raw/evidence reference, normalized event projection, processing state, and correlation references.
5. **SettlementBatch aggregate:** authoritative batch identity/version, merchant/environment scope, settlement period, component references, and import/reprocessing lineage.
6. **Payout aggregate:** authoritative payout identity/version, merchant/environment scope, payout amount/currency, and payout-to-batch allocation references.
7. **Reconciliation aggregate:** run identity, source scope, rule/version, match decisions, exception records, and correction lineage.
8. **EvidenceArtifact aggregate:** immutable source artifact, checksum/content identity, provenance, source scope, parser/normalizer version, retention metadata, and integrity state.

Aggregates may reference another aggregate by stable identity, but one aggregate must not silently mutate another aggregate's historical facts.

### 32.53.2. Lifecycle contract
Every externally influenced lifecycle follows the conceptual sequence:

**received/created -> authenticated/validated -> persisted -> normalized -> correlated -> projected -> reconciled -> closed or exceptioned**

The sequence is not a universal business-state machine. Provider-specific statuses remain adapter data until mapped into provider-neutral semantics.

For each transition, the system records actor/system identity, timestamp, source revision or evidence identity, contract/adapter version, and resulting projection version where applicable.

### 32.53.3. Capability registry lifecycle
A capability record moves through:

**observed -> verified -> effective -> superseded/expired -> deprecated**

with unknown remaining a valid state when evidence is insufficient.

Verification must identify:
- authority/source of the claim;
- evidence artifact or test result;
- provider/account/environment scope;
- capability semantics and conditions;
- adapter and contract versions;
- verifier and verification time;
- expiry/review date;
- confidence/quality classification.

A capability cannot become verified solely because an endpoint exists. Semantic behavior must be evidenced, including limits and failure modes relevant to the operation.

### 32.53.4. Capability downgrade and in-flight operations
A capability downgrade affects **future eligibility** by default. Existing historical facts are never rewritten.

For an in-flight operation:
- if authoritative provider evidence proves the operation was accepted, continue according to that evidence;
- if capability becomes unsupported/unknown before submission, block or route to approved manual handling;
- if outcome is unknown after submission, do not infer failure from a later capability downgrade; use provider lookup/reconciliation;
- any override requires explicit authorization and audit evidence.

### 32.53.5. Database-enforceable invariants
At persistence level, the implementation should enforce where supported:
- unique ProviderAccount identity tuple;
- unique provider event deduplication identity;
- unique authoritative batch/payout identity within provider scope;
- unique source-artifact checksum/content identity where appropriate;
- unique settlement row/component identity under an immutable artifact;
- unique idempotency key within provider merchant-account/environment and its defined retention scope;
- non-null organization/legal-entity/environment scope on provider records;
- currency consistency on a single monetary component/allocation;
- non-negative or sign-constrained fields where domain semantics require them;
- immutable evidence records after acceptance;
- append-only correction/reversal lineage.

Cross-aggregate financial invariants such as allocation totals or reconciliation closure remain domain-service checks backed by transactional/locking or equivalent concurrency controls.

### 32.53.6. Concurrency and idempotency contract
Every externally retryable operation has a stable domain operation ID and, when supported, a provider idempotency key.

Processing order is:
1. establish operation identity;
2. acquire deterministic idempotency/concurrency protection;
3. check prior outcome/evidence;
4. perform or accept the operation only if safe;
5. persist result/evidence;
6. publish durable outbox effects.

A timeout produces UNKNOWN unless authoritative lookup resolves it. Retrying an unknown operation must first reuse the original operation identity/idempotency key or perform the defined lookup path; a new provider operation must not be created merely because the client timed out.

### 32.53.7. Rebuild and replay contract
Normalized projections are rebuildable from retained immutable evidence plus versioned normalization rules.

Rebuild/replay must:
- identify source artifact/event identity;
- identify parser/normalizer/adapter version;
- produce a new projection/version lineage;
- preserve the previous interpretation for audit;
- prevent replay from creating duplicate business effects;
- expose incompatible historical data as a controlled exception rather than silently reinterpret it.

### 32.53.8. Offline synchronization contract
Local persistence uses stable local IDs plus a server correlation identity after synchronization.

Sync envelopes carry:
- local identity and origin;
- entity/aggregate type;
- source revision;
- dependency references;
- creation timestamp;
- authentication/session context;
- sync attempt metadata;
- server acceptance/rejection/conflict result.

Server acceptance is idempotent. Rejected or conflicted immutable evidence is not destructively merged; it is retained with a resolution record. Offline state cannot assert provider confirmation or settlement finality without authoritative evidence.

### 32.53.9. Provider adapter compatibility contract
Adapters translate provider-specific protocol/status/schema into provider-neutral contracts.

The persisted compatibility tuple is conceptually:

**provider + provider-account + environment + adapter-version + contract-version + capability-profile-version**

Historical processing retains the tuple that produced each projection. Adapter upgrades require compatibility tests before activation and must support explicit replay/re-normalization rather than silent reinterpretation.

### 32.53.10. Reconciliation closure contract
A reconciliation run may be closed only when:
- all required source scopes are present;
- all authoritative inputs have passed integrity/authentication checks;
- every unmatched item is either resolved or explicitly exceptioned;
- tolerance/rounding rules used are versioned;
- manual adjustments are authorized and lineage-preserving;
- closure actor/system and timestamp are recorded.

Closing reconciliation does not delete or rewrite source evidence and does not automatically create a journal entry unless a separately approved accounting policy explicitly permits that behavior.

### 32.53.11. Acceptance scenarios
The implementation contract must pass scenarios for:
1. duplicate authenticated event;
2. duplicate settlement import;
3. same idempotency key with retry;
4. same idempotency key reused for a different operation -> reject;
5. timeout -> UNKNOWN -> authoritative lookup;
6. capability downgrade during in-flight operation;
7. adapter upgrade followed by replay;
8. corrected settlement file preserving original artifact;
9. many-to-many payout/batch reconciliation;
10. offline retry convergence;
11. wrong merchant account/environment evidence -> quarantine;
12. unauthorized manual reconciliation correction -> reject;
13. reconciliation closure with unresolved exception -> allowed only under explicit exception policy;
14. replay must not create duplicate business effects.

**Next step:** define the capability-registry verification evidence model and provider-neutral persistence contract test matrix before selecting a concrete provider or writing provider-specific integration code.


## 32.54. Capability Verification Evidence Model (Proposed; 2026-11-25)

**Status:** Proposed implementation architecture. This section defines how capability claims are evidenced and governed. It does not select a provider, establish legal/payment compliance, or freeze a database schema.

### 32.54.1. Assertion identity and scope
A capability assertion is scoped by provider, Provider Account, Organization, Accounting Entity/legal entity, environment, capability code and semantic version, operation context, adapter version, provider-neutral contract version, and capability-profile version. A provider-wide claim must never be assumed valid for every merchant account or environment.

### 32.54.2. Assertion versus evidence
A capability assertion is the current, versioned conclusion used for operation eligibility. Evidence is the immutable material supporting or contradicting that conclusion. Assertions may be superseded; evidence is never overwritten. A new conclusion references the prior assertion and the evidence/test runs that justify the change.

### 32.54.3. Evidence classes
Use a provenance class independent from quality:
- **E0 — Unverified claim:** internal assumption or uncorroborated statement; may be recorded but cannot activate a capability.
- **E1 — Official provider documentation:** published API specifications, integration guides, constraints, and official notices; establishes a candidate, not necessarily verified behavior.
- **E2 — Authenticated behavior:** controlled authenticated request/response or canonical lookup with captured correlation and scope.
- **E3 — Sandbox contract execution:** reproducible provider-neutral tests against the provider sandbox. It verifies sandbox scope only.
- **E4 — Controlled production observation:** authorized, low-risk production operation with correlated authoritative evidence. Production scope only.
- **E5 — External financial evidence:** settlement report, payout report, bank statement, or other authoritative evidence required to establish settlement/payout semantics.
Evidence class alone does not automatically determine verification status.

### 32.54.4. Evidence quality and provenance
Quality is independently classified as HIGH, MEDIUM, LOW, INVALID, or EXPIRED. Every artifact records source/authority, captured time, provider/account/environment scope, capability and conditions, source identity, checksum/content identity, collector/verifier, test-run or operation reference, adapter/contract version, retention classification, and integrity result. Screenshots or copied claims without verifiable provenance are insufficient for high-risk activation.

### 32.54.5. Capability result
The assertion lifecycle supports UNVERIFIED, CANDIDATE, VERIFIED, CONDITIONALLY_VERIFIED, EXPIRED, SUPERSEDED, and REJECTED. UNKNOWN remains distinct from UNSUPPORTED. Conditional assertions retain machine-readable limits/conditions (for example amount, currency, refund window, partial/multiple operation support, merchant eligibility, and environment). Positive and negative evidence are both retained.

### 32.54.6. Verification and review
Verification identifies the evidence set, semantic behavior tested, capability limits, verifier, timestamp, scope, applicable adapter/contract/profile versions, review-after date, and expiry where appropriate. Endpoint existence alone is never sufficient. Review cadence and confidence scoring remain open and must be capability-risk-sensitive rather than assigned a universal arbitrary duration.

### 32.54.7. Downgrade and historical behavior
A new assertion can narrow, expire, reject, or supersede a capability. Downgrade affects future operation eligibility; it does not rewrite prior transactions or accepted provider evidence. In-flight operations follow §32.53.4: authoritative accepted evidence remains authoritative, while UNKNOWN outcomes require lookup/reconciliation and must not be retried blindly.

### 32.54.8. Adapter activation gate
An adapter is not active merely because code exists. Activation requires compatible contract/adapter/profile versions, all relevant blocker tests passing, valid capability evidence for the exact account/environment scope, security verification, a safe UNKNOWN-outcome path, and a functioning reconciliation/exception path. Any override is time-bounded, scoped, authorized, reasoned, and audited. A capability downgrade can suspend only affected operations or the adapter where policy requires; history remains readable.

### 32.54.9. Open boundary
Evidence authority hierarchy details, confidence scoring, review cadence, exact assertion/evidence tables, retention, and provider-specific production observation rules remain open in OPEN_DECISIONS.md §54. No provider pilot is selected here.

## 32.55. Executable Provider-Neutral Contract-Test Specification (Proposed; 2026-11-25)

**Status:** Proposed test architecture. Test definitions are provider-neutral and must precede a provider pilot. This section does not claim that tests or adapters have been implemented.

### 32.55.1. Test case identity and versioning
Each test has a stable test_case_id, immutable test_version, contract_version, capability code/semantic version, aggregate, operation, severity (BLOCKER or NON_BLOCKER), required scope, and evidence requirements. A semantic change creates a new test version; previous runs remain addressable.

### 32.55.2. Standard test outcome
Canonical outcomes are PASS, FAIL, BLOCKED, NOT_APPLICABLE, and INCONCLUSIVE.
- PASS: all assertions and required evidence satisfied.
- FAIL: a testable contract or invariant was violated.
- BLOCKED: preconditions, credentials, capability verification, or test infrastructure are unavailable.
- NOT_APPLICABLE: the scenario is outside the declared capability/scope and is explicitly justified.
- INCONCLUSIVE: evidence cannot determine the outcome, including unresolved timeout/UNKNOWN.
An inconclusive payment outcome must remain UNKNOWN in the domain; it must not be converted to success or failure for convenience.

### 32.55.3. Test fixture contract
Fixtures use canonical concepts (Organization, Accounting Entity, Provider, Provider Account, Environment, Currency, Source Identity, Operation Identity, Intent, Attempt, Transaction, Event, Batch, Payout, Evidence Artifact). They must not expose provider-specific SDK classes or provider object names to the neutral suite. Provider-specific values are confined to adapter test data.

### 32.55.4. Preconditions and capability gating
Every test declares preconditions and required capability assertions. If a required capability is not verified for the exact provider-account/environment/version scope, the test is BLOCKED or NOT_APPLICABLE according to the test definition; it is not reported as a provider failure. Conditional capability limits are checked before test execution.

### 32.55.5. Required assertions
Every test defines:
1. command/input and canonical identity;
2. expected provider interaction or simulator behavior;
3. required evidence and provenance;
4. expected aggregate state/projection;
5. financial and tenant/entity/currency invariants;
6. idempotency/retry behavior;
7. expected audit/outbox effects;
8. expected exception/quarantine behavior;
9. severity and result classification.

### 32.55.6. Mandatory test families
The neutral suite covers: identity and tenant isolation; idempotency and altered-payload key reuse; timeout/UNKNOWN and lookup; authenticated event signature/replay/dedupe/order; intent/attempt/transaction lifecycle; full/partial/multiple capture; full/partial/multiple refund and over-refund rejection; settlement import/checksum/row identity/correction; fee/tax/reserve/refund/chargeback components; one-to-many and many-to-many batch/payout topology; exact/deterministic/candidate reconciliation and exceptions; currency precision/rounding; security and secret/data redaction; offline sync/retry/conflict; adapter compatibility and replay.

### 32.55.7. Financial and safety assertions
Examples of mandatory invariants include total refunds not exceeding captured refundable value; no duplicate economic effect from retry/replay; no cross-merchant/entity/environment correlation; no silent currency conversion; no journal created merely by settlement import; no final settlement/discharge claim without required evidence; and no blind new operation after timeout. Currency-specific arithmetic and tolerance are versioned inputs, not hard-coded floating-point approximations.

### 32.55.8. Test run evidence
A test run records run identity, case/version, provider/account/environment scope, capability assertion/profile version, contract/adapter version, fixture-set version, runner/build identity, start/end times, result, failure/block reason, and immutable evidence references/checksums. A new run never overwrites an earlier result. Replay records the original run and the new runner/adapter/normalizer versions.

### 32.55.9. Blocker classification and activation
BLOCKER failures prevent activation of the affected operation/adapter scope. Examples: duplicate financial effect, identity collision, idempotency breach, invalid signature accepted, cross-merchant leakage, incorrect UNKNOWN handling, duplicate settlement effect, over-refund, payout/batch amount corruption, or currency corruption. NON_BLOCKER results may be accepted only where the capability is explicitly optional and the limitation is recorded. All applicable blockers must PASS before activation.

### 32.55.10. Provider-neutrality rule
Provider adapters consume the Accounting contract and neutral test suite. Provider-specific APIs may add adapter tests but cannot redefine canonical financial semantics. Provider selection is deferred until the neutral contract, evidence model, security baseline, and reconciliation acceptance criteria are ready.

### 32.55.11. Open boundary
Exact test-run storage, fixture framework, simulator fidelity, test-data governance, production test authorization, blocker catalogue, and release approval roles remain open in OPEN_DECISIONS.md §55.

## 32.56. Provider-Neutral Schema, Aggregate, and Persistence Test Fixtures (Proposed; 2026-11-25)

**Status:** Proposed test/persistence architecture. The purpose is to validate persistence contracts before provider selection without freezing PostgreSQL/SQLite/ORM/deployment decisions or pretending a lightweight fake database proves transactional correctness.

### 32.56.1. Test layers
The test strategy has four complementary layers:
1. **Pure contract tests:** canonical value objects, identity construction, status mapping, amount/currency validation, and deterministic normalization; no database required.
2. **Aggregate persistence tests:** aggregate creation, legal transitions, immutable evidence, references, and projection lineage using the production-intended persistence adapter.
3. **Real-database constraint tests:** uniqueness, foreign keys, check constraints, transaction rollback, isolation, row locking, and concurrent idempotency against the actual supported database engine.
4. **End-to-end persistence choreography tests:** inbox/outbox, provider event → normalized projection, settlement import → components, payout/batch allocation, reconciliation, correction, and offline sync.
A fake/in-memory repository may support pure tests but cannot substitute for real-database concurrency, locking, or constraint tests.

### 32.56.2. Canonical fixture pack
Maintain versioned, deterministic fixture packs, not mutable shared seed data:
- **F-ORG:** Organization, Accounting Entity, and scoped actor/service identity.
- **F-PROVIDER:** Provider, Provider Account, legal-entity scope, environment, capability profile/assertion, and adapter compatibility tuple.
- **F-PAYMENT:** Payment Intent, one or more Attempts, Transaction correlation, operation IDs, and idempotency metadata.
- **F-EVENT:** authenticated/invalid/duplicate/replayed/out-of-order Provider Events with raw evidence references and deterministic event identities.
- **F-SETTLEMENT:** immutable source artifact, checksum, rows/components, fee/tax/reserve/refund/chargeback/adjustment variants, and corrected artifact lineage.
- **F-PAYOUT:** one-to-one, one-to-many, many-to-one, many-to-many, partial, failed, returned, and corrected payout/batch relationships.
- **F-RECON:** exact/deterministic/candidate matches, unmatched items, explicit exceptions, authorized adjustments, and closure states.
- **F-OFFLINE:** local IDs, origin device/session, dependency ordering, retry, duplicate sync, conflict, and server correlation.
Each pack has fixture_set_id/version, schema/contract version, deterministic seed or generated IDs, declared scope, and expected outcome. Tests may create isolated copies; no test mutates a shared canonical fixture.

### 32.56.3. Fixture validity classes
Fixtures are explicitly classified:
- VALID: satisfies all declared invariants.
- INVALID: intentionally violates one named invariant to test rejection.
- EDGE: valid but exercises a boundary (zero/maximum/partial/late/unknown).
- CONFLICT: individually valid records whose combination conflicts (for example same scoped event identity with altered payload).
Invalid fixtures must state the exact expected rejection point and must not accidentally violate unrelated constraints, otherwise the test is ambiguous.

### 32.56.4. Determinism and isolation
Tests use controlled clocks, deterministic identifiers where safe, explicit timezone, fixed currency/precision metadata, stable source revisions, and isolated Organization/Accounting Entity/Provider Account scopes. No test depends on wall-clock timing, network availability, execution order, shared database state, or provider production credentials. Test credentials and signing keys are synthetic and environment-scoped.

### 32.56.5. Database schema contract assertions
Against the real supported database engine, tests inspect or exercise:
- required columns and non-null scope fields;
- unique constraints for provider-account, event, operation/idempotency, batch, payout, artifact, and settlement-row identities;
- foreign-key ownership and deletion behavior;
- check constraints for amount signs, currency/scope consistency where expressible, and valid state combinations;
- immutable/append-only behavior for accepted evidence and correction lineage;
- tenant/entity/environment isolation;
- migration upgrade path from the previous schema and migration consistency.
Schema tests must assert observable behavior, not brittle internal constraint names unless names are themselves a documented contract.

### 32.56.6. Aggregate contract assertions
For each aggregate, fixtures verify:
- valid creation and required scope;
- permitted state transitions and rejected transitions;
- optimistic revision/version checks where used;
- stable identity and duplicate command behavior;
- relationship cardinality and cross-aggregate reference integrity;
- append-only evidence/correction lineage;
- rebuildable projections and no duplicate side effects on replay;
- authorization and audit requirements for manual correction/closure.
Aggregate tests must distinguish database-enforced invariants from domain-service invariants.

### 32.56.7. Concurrency and transaction tests
Use independent database connections/processes and controlled synchronization barriers to test simultaneous duplicate events, same idempotency key, competing settlement imports, competing payout allocations, and reconciliation closure. Assert one deterministic winner or an explicit conflict; never rely on single-connection tests to prove concurrency. Verify atomic rollback when any part of an all-or-nothing command fails. Lock ordering and deadlock/retry behavior must be deterministic and observable.

### 32.56.8. Migration and compatibility tests
Every schema change must run migration-from-supported-baseline tests, forward migration, constraint validation, and (where supported) rollback/recovery assessment. Adapter/contract/profile compatibility is tested independently from schema migration. Historical evidence must remain readable under the supported compatibility policy; data backfills must be resumable, idempotent, and auditable.

### 32.56.9. Test runner output and release gate
Each run publishes a machine-readable manifest linking fixture pack/version, database engine/version, schema/migration version, test case/version, contract/adapter/profile versions, execution environment, result, and evidence. A release gate requires all relevant schema/aggregate blockers to PASS on the production-intended database engine. Skips and NOT_APPLICABLE results require explicit reason and cannot conceal missing blocker coverage.

### 32.56.10. Scope exclusions
This stage does not select the database engine, ORM, migration tool, CI provider, fixture library, or production topology; does not implement provider-specific adapters; does not define legal/tax/accounting journal policy; and does not claim actual test execution. Those are separate decisions or implementation tasks.

### 32.56.11. Acceptance criteria
The schema/aggregate fixture design is ready for implementation when every aggregate has a fixture contract; identity/scope constraints have positive and negative cases; immutable evidence/correction tests are defined; real-database concurrency cases are specified; migration compatibility is covered; test manifests are reproducible; and blocker coverage is explicit.

**Next step:** turn §32.54–§32.56 into an executable, database-backed test harness on the selected persistence baseline only after the database decision and schema contract are approved. Provider pilot selection remains later and separate.


## 32.57. Persistence Baseline Decision Framework (Proposed; 2026-11-25)

**Status:** Architecture decision framework; no database engine, ORM, local storage engine, or deployment topology is approved by this section. The purpose is to make the remaining persistence decision explicit and testable before schema implementation.

### 32.57.1. Separate the persistence questions
Do not collapse these distinct decisions into a single "database choice":
1. **Authoritative server persistence:** durable shared records, organization/entity isolation, transactional financial commands, audit/evidence, integration inbox/outbox, and recovery.
2. **Local/offline persistence:** private working data, local commands, pending sync, cached reference data, and locally captured evidence.
3. **Synchronization protocol:** identity, ordering, dependency, conflict, acknowledgement, retry, and reconciliation between local and authoritative records.
4. **Deployment topology:** one logical modular-monolith persistence boundary versus independently deployed/database-owned contexts.
5. **ORM/migration/tooling:** implementation choices made only after database capabilities and application stack are validated.

A choice for one layer does not automatically decide the others.

### 32.57.2. Required architectural invariants
Any candidate must support:
- ACID transactions for each authoritative financial command and its required audit/outbox effects.
- Enforceable uniqueness and referential integrity for source identities, idempotency keys, event identities, settlement rows, and correction lineage.
- Deterministic concurrent command handling, including row/key locking or an equivalently proven serialization mechanism.
- Tenant, Organization, Accounting Entity, Provider Account, and environment isolation, with server-side authorization and defense in depth.
- Append-only financial evidence and controlled, traceable corrections.
- Durable inbox/outbox and idempotent processing across system boundaries; no claim of distributed/global atomicity.
- Backup, restore, point-in-time recovery where required, integrity verification, and tested recovery procedures.
- Schema migration and resumable/idempotent data backfills.
- Offline-first operation without inventing server/provider confirmations.
- Reproducible real-database contract tests on the same engine/version family intended for production.

A candidate that cannot meet a financial-safety invariant is disqualified regardless of cost or developer convenience.

### 32.57.3. Authoritative server candidate evaluation
Evaluate relational engines first because the domain requires transactions, constraints, joins, referential integrity, and concurrent financial workflows. PostgreSQL is a leading candidate for evaluation, not an approved decision. Any alternative must demonstrate equivalent behavior for required constraints, transaction isolation, locking/serialization, JSON/evidence metadata where needed, operational backup/restore, and supported deployment.

The evaluation must test actual semantics, not rely on feature checklists. In particular:
- unique idempotency/event keys under concurrent insertion;
- two competing allocations/refunds/payout links against the same financial capacity;
- deterministic lock ordering and deadlock/serialization retry;
- atomic rollback of business state + audit + outbox;
- tenant/entity isolation under ordinary and privileged application paths;
- append-only evidence protection against accidental and unauthorized mutation;
- migration and restore behavior at representative data volume.

### 32.57.4. Local/offline storage candidate evaluation
The local store is a separate security and reliability decision. An embedded relational store (SQLite is a candidate, not yet selected) may be evaluated for single-device offline transactions and deterministic local command queues. It must not be treated as proof of server concurrency correctness.

Local storage evaluation must include:
- encryption at rest or a documented platform-backed protection design for sensitive financial data;
- device/user binding, local key lifecycle, lock-screen/session expiry, and lost/stolen-device response;
- atomic local command + pending-sync record;
- durable local IDs and origin-device identity;
- schema upgrades while offline, crash recovery, and disk-full behavior;
- backup/export protection and secure deletion limitations;
- multi-process access and concurrent UI/background sync behavior;
- explicit policy for shared devices and multiple users;
- bounded cache and retention rules for provider/payment evidence;
- safe behavior when local storage is corrupted or unavailable.

If the selected embedded engine cannot provide the required at-rest protection by itself, the architecture must explicitly identify the encryption layer and key-management boundary. "The device is password protected" alone is not a sufficient data-protection design.

### 32.57.5. Local versus authoritative ownership
The server is authoritative for globally coordinated identities, cross-device conflict resolution, accepted sync sequence, organization-wide financial finality, and provider-confirmed states. A device may create provisional local commands and drafts while offline. The local database may retain a locally committed record, but it must label it as local/provisional until server acceptance or external authoritative evidence is obtained.

Never use last-write-wins for posted journals, finalized documents, payment outcomes, allocations, or immutable evidence. Conflicts require domain-specific resolution, append-only correction, or explicit rejection.

### 32.57.6. Modular-monolith persistence boundary
The initial default remains one deployable modular monolith unless measured requirements justify otherwise. Logical bounded contexts do not imply one database per context. Cross-context writes must occur through explicit application/domain contracts and documented transaction boundaries; direct writes into another context's owned tables are prohibited.

Within one authoritative database, a command may be atomic only for records in its documented transaction boundary. Across remote services, devices, PSPs, banks, or independent databases, use inbox/outbox, idempotency, retries, and reconciliation. Never promise cross-system ACID.

### 32.57.7. Decision scorecard and hard gates
Candidates are evaluated against weighted dimensions: financial correctness/transaction semantics; concurrency/locking; isolation/security; offline fit; recovery/backup; migration/operability; testability; performance at expected scale; portability/deployment options; licensing and total operating cost; ecosystem and maintenance.

Weights and benchmark workload remain open. Hard gates override any weighted score: a candidate failing a mandatory invariant is rejected even if its aggregate score is high. Record evidence, tested version, environment, limitations, operational burden, and decision owner for every score.

### 32.57.8. Required proof-of-capability spike
Before approval, build a small disposable spike (not production schema) that proves:
1. atomic financial command + audit + outbox;
2. concurrent idempotent command and over-allocation prevention using independent connections;
3. uniqueness and altered-payload collision detection;
4. append-only evidence/correction behavior;
5. tenant/entity isolation negative tests;
6. backup/restore and integrity verification;
7. forward migration and resumable backfill;
8. offline local command durability and safe sync retry on the local candidate;
9. crash/timeout recovery with no duplicate economic effect.

Publish test manifests and results under the §32.55/§32.56 contract. No benchmark or successful spike is claimed until executed.

### 32.57.9. Deferred choices and explicit non-decisions
This section does not approve PostgreSQL, SQLite, another engine, ORM, migration framework, encryption library, cloud vendor, deployment topology, per-context databases, or production sizing. It does not define accounting/legal/tax rules or authorize provider integration. These remain open until evidence from the proof spike and operational requirements is reviewed.

### 32.57.10. Acceptance criteria
The persistence baseline may be approved only when authoritative and local storage requirements are separately documented; candidate versions are tested against hard gates; concurrency and recovery evidence exists; local encryption/key ownership is understood; the modular-monolith transaction boundary is mapped; operational cost and backup/restore ownership are accepted; and the resulting decision is explicitly recorded in PRODUCT_DECISIONS.md or the appropriate approved-decision record.

**Next step:** complete the persistence requirements inventory and proof-spike test plan, then compare candidate engines using real-database evidence. Do not create production schema or select a provider before this gate.


## 32.58. Persistence Proof-of-Capability Plan (Proposed; 2026-11-25)

**Status:** Test plan and decision evidence framework only. No database engine, local storage engine, ORM, encryption product, deployment topology, or production schema is approved here. No proof spike is claimed as executed.

### 32.58.1. Objective and decision discipline
The proof spike must establish whether a candidate can satisfy the hard invariants in §32.57 using reproducible evidence. It is not a feature prototype, benchmark contest, or provider integration. Candidate evaluation is split into (A) authoritative server persistence and (B) local/offline persistence. Results are not transferable between these layers: success of an embedded local engine does not prove server concurrency, and server ACID behavior does not prove safe device storage or offline recovery.

### 32.58.2. Candidate matrix and test controls
For each candidate, record exact engine/version, driver/runtime version, operating system, configuration, durability settings, transaction/isolation settings, filesystem/storage assumptions, encryption/key boundary, deployment mode, and test harness commit. Keep workload, fixture version, test order, concurrency, hardware class, and failure injection equivalent where comparison is meaningful. Document unavoidable differences rather than normalizing away real operational costs.

Each run has a unique run ID and immutable manifest containing candidate identity, environment, schema/migration version, fixture-set version, workload parameters, seed, test-case versions, start/end, outcome, raw evidence references/checksums, deviations, and reviewer. Never overwrite a prior run; reruns create new records linked to the original.

### 32.58.3. Server-side proof scenarios
**S-P01 — Atomic command, audit, and outbox:** execute a representative financial command that writes aggregate state, audit record, and outbox event in one documented transaction. Inject failure after each write boundary. Acceptance: either all required records commit exactly once or none commit; no orphan audit/outbox or committed financial state without its required companions.

**S-P02 — Concurrent idempotency:** from independent connections/processes submit the same command identity and idempotency key concurrently. Repeat with identical payload and with altered payload. Acceptance: identical retry yields one economic effect and a stable retrievable outcome; altered payload under the same key is rejected as an integrity conflict; no race creates duplicate effects.

**S-P03 — Competing capacity allocation:** two or more independent transactions attempt to allocate/refund/consume the same finite amount where their combined requests exceed available capacity. Acceptance: committed total never exceeds the allowed amount; losers receive deterministic conflict/retry outcomes; no negative residual or double allocation is observable.

**S-P04 — Locking and deadlock behavior:** exercise overlapping aggregates in deliberately reversed request order. Acceptance: documented deterministic lock order or equivalent serialization; deadlock/serialization failures are detected and safely retried only when command idempotency makes retry safe; no partial financial effect.

**S-P05 — Tenant/entity/provider scope isolation:** attempt reads, writes, event correlation, and foreign-key references across unauthorized Organization, Accounting Entity, Provider Account, and environment boundaries. Acceptance: all forbidden paths fail closed; no data or identifiers leak through errors, logs, or projections.

**S-P06 — Evidence immutability and correction lineage:** attempt ordinary and privileged-path mutation/deletion of accepted provider evidence and settlement source artifacts; append a correction. Acceptance: evidence remains immutable under the declared threat model; correction is append-only, authorized, linked to original evidence, and replayable.

**S-P07 — Transaction rollback and crash recovery:** terminate the process or connection at controlled points before commit, during commit acknowledgement, and after commit but before response. Acceptance: after recovery, durable state is either absent or fully committed; ambiguous acknowledgement is resolved by querying the same operation identity; retry creates no duplicate economic effect.

**S-P08 — Migration and backfill:** migrate from a supported baseline with representative data, interrupt/resume a backfill, and validate constraints. Acceptance: forward migration is deterministic; backfill is resumable/idempotent/audited; no row is silently lost or duplicated; migration status and integrity checks are observable. Rollback is evaluated separately and must not destroy committed financial facts.

**S-P09 — Backup/restore:** create a backup under documented consistency conditions, restore into an isolated environment, and run integrity/reconciliation checks. Acceptance: restore completes within measured recovery objectives; record counts/checksums and financial control totals reconcile; restored service can safely resume idempotent processing.

**S-P10 — Inbox/outbox delivery:** deliver events at least once, duplicate them, reorder them, and interrupt delivery/acknowledgement. Acceptance: durable inbox/outbox state survives restart; duplicate delivery has no repeated business effect; retry and reconciliation recover missing acknowledgement without assuming distributed atomicity.

### 32.58.4. Local/offline proof scenarios
**L-P01 — Atomic local command queue:** create a local provisional financial command and its pending-sync envelope, then inject failure between writes. Acceptance: both commit or neither commits; local identity and dependency metadata remain durable.

**L-P02 — Device protection and key lifecycle:** inspect data at rest, backups, temporary files, logs, exports, and crash artifacts; test lock, logout, key rotation, key loss, and lost/stolen-device response. Acceptance: sensitive records are protected under the documented threat model; key material is not embedded in application data or logs; inability to unlock/decrypt fails closed. Platform-backed encryption must be evidenced, not assumed.

**L-P03 — Offline duration and schema upgrade:** keep a client offline across multiple supported app/schema versions, then upgrade and reconnect. Acceptance: upgrade is recoverable, local records remain readable, sync envelopes remain versioned, and unsupported old clients are safely gated rather than destructively migrated.

**L-P04 — Crash, disk-full, and corruption:** inject abrupt process/device termination, storage exhaustion, and controlled corruption. Acceptance: database integrity is detected; committed local commands are not silently lost; pending sync is recoverable or explicitly quarantined; user receives a safe actionable error; no partial record is treated as accepted server state.

**L-P05 — Concurrent UI/background sync:** perform local edits and background synchronization through independent connections/processes. Acceptance: no lost update or duplicate command; local locking/retry behavior is bounded; sync never promotes a provisional operation to confirmed without server/evidence acceptance.

**L-P06 — Duplicate and out-of-order sync:** replay the same envelope, reorder dependent commands, and submit conflicting revisions from two devices. Acceptance: duplicate envelope is idempotent; dependency gaps are deferred/rejected explicitly; domain-specific conflicts are surfaced; posted/finalized financial facts never use last-write-wins.

**L-P07 — Local backup/export/restore:** export or backup encrypted local data, restore on an authorized device/account, and test revoked/lost credentials. Acceptance: export is protected; restore verifies integrity and identity; revoked or unavailable keys do not silently expose data; recovery limitations are documented.

### 32.58.5. Performance and workload characterization
Performance is measured only after correctness gates pass. Use representative command mixes and dataset sizes derived from product assumptions, including concurrent users/devices, event bursts, settlement-file sizes, historical retention, and offline sync backlog. Measure p50/p95/p99 latency, throughput, lock wait, deadlocks/retries, storage growth, backup/restore duration, migration duration, and resource use. Report warm/cold behavior and variance. No universal numeric target is invented here; product SLOs, hardware profiles, and expected scale must be agreed before interpreting benchmark results.

### 32.58.6. Failure injection and test validity
Failure injection covers process kill, connection loss, delayed/duplicated/reordered messages, provider timeout simulation, disk full, partial file, corrupt artifact, expired key, permission denial, and interrupted migration/restore. Each injection has a deterministic trigger and expected recovery state. Tests must run against the actual candidate engine/version and relevant driver. Mocks may validate application behavior but cannot satisfy database proof gates.

### 32.58.7. Hard-gate evaluation
A candidate is **REJECTED** if any mandatory financial correctness, isolation, durability, idempotency, evidence integrity, or recoverability invariant fails without an acceptable architecture-level mitigation. A candidate is **CONDITIONALLY_ACCEPTABLE** only when every hard gate passes and remaining limitations have explicit bounded mitigations, owners, and review dates. A candidate is **NOT_EVALUATED** when required evidence is missing. Weighted scoring is applied only after hard gates; high performance or low cost cannot compensate for a failed safety invariant.

### 32.58.8. Evidence and review package
The decision package includes: requirements-to-test traceability; candidate/version matrix; immutable run manifests; test output and failure logs with secrets/redacted sensitive data; schema/migration artifacts; concurrency traces; backup/restore validation; local threat model and key lifecycle; benchmark methodology; known limitations; cost/operational model; and independent reviewer sign-off. Each conclusion cites the exact run/evidence IDs and cannot rely on undocumented verbal assurances.

### 32.58.9. Decision outcomes
The proof spike may conclude: (1) accept a candidate for server use; (2) accept a candidate for local use; (3) accept different candidates for those distinct roles; (4) conditionally accept with explicit mitigations; or (5) reject all candidates and revise requirements. Approval of server persistence does not automatically approve local storage, and neither approval selects an ORM or provider.

### 32.58.10. Exit criteria and next step
§32.58 is complete as a plan when every hard invariant maps to at least one test, server and local test evidence are separate, candidate versions and workload controls are reproducible, failure injection and recovery are covered, and decision thresholds/review authority are defined. Execution requires an approved candidate matrix and a disposable isolated environment. Next: resolve the test ownership, candidate shortlist, workload/SLO assumptions, and local security threat model; then run the proof spike and publish evidence before approving a persistence baseline.



## 32.59. Workload Profiles, Capacity Model, and Performance Objectives (Proposed; 2026-11-25)

**Status:** Capacity-planning framework. No numeric production SLO, tenant limit, hardware size, or database choice is approved here. Values must be derived from representative merchant research, privacy-safe measurements, and reproducible load tests.

### 32.59.1. Purpose and workload boundaries
Define measurable workloads for the independent Accounting product across small retail, wholesale, and multi-branch organizations. Capacity must be evaluated by business operations and concurrency, not merely by registered users or raw row counts.

Accounting workload includes accounting-owned documents, ledger postings, open-item creation/allocation, treasury records, payment evidence, reconciliation, audit, sync envelopes, and reports. Inventory owns stock quantities/movements and valuation facts; Sales/Purchasing own their commercial documents. Only versioned, accepted contracts crossing those boundaries count as Accounting workload. A stock scan or marketplace event must not be counted as an accounting posting unless the domain contract actually produces one.

### 32.59.2. Workload profile dimensions
Each merchant profile is described by a versioned parameter set, not a fixed stereotype:
- Organization and Accounting Entity count; branch count; users per branch; concurrent active users; roles and approval separation.
- Daily/weekly business days and operating hours; transaction arrival distribution; peak-to-average ratio; end-of-day/month/year bursts.
- Sales/purchase document count, lines per document, returns/credit notes, adjustments, and posting frequency.
- Customers/suppliers/parties, open-item count, allocations per item, payment instruments, and treasury movements.
- POS/PSP event rate, webhook burst size, settlement rows per import, payout topology, reconciliation frequency, and exception volume.
- Journal entries/lines per posting, period-close batch size, report dimensions, and historical query window.
- Devices per user, offline duration, local command backlog, sync batch size, conflict rate, and attachment/evidence volume.
- Retention, audit/evidence growth, backup window, restore scope, and expected concurrent background jobs.

Every parameter must identify its unit, source, observation period, percentile or range, confidence, and whether it is a measured fact, customer-reported estimate, or test assumption.

### 32.59.3. Initial workload archetypes
Use three archetypes to ensure coverage; they are test shapes, not claims about market averages or contractual limits.

**W1 — Single-site small retailer:** one operating location; limited staff; frequent short sales documents; cash/bank/POS activity; routine purchase invoices; a modest but growing customer/supplier list; one or a few devices; intermittent offline use.

**W2 — Wholesale / high-document merchant:** larger documents and more lines; higher purchase and sales volume; credit terms and many open items; frequent partial allocations and supplier advances; cheque/bank transfer workflows; larger imports and reconciliation batches; multiple concurrent staff.

**W3 — Multi-branch growing organization:** multiple branches and potentially multiple Accounting Entities; centralized finance with branch operators; concurrent posting and approvals; consolidated and entity-scoped reports; inter-branch workflows only where explicitly modeled; many devices and longer offline synchronization backlogs.

For each archetype create baseline, busy-day, close-period, and growth variants. A test fixture must state parameter values and provenance; do not label a synthetic workload as production telemetry.

### 32.59.4. Workload classes
Measure separate classes because they stress different subsystems:
1. **Interactive writes:** create/edit drafts, finalize/post, approve, allocate, record treasury activity.
2. **Read paths:** document lookup, party balances, open items, dashboards, drill-down reports.
3. **Bulk ingestion:** POS/PSP events, settlement imports, bank statements, bulk opening balances and approved migration loads.
4. **Background processing:** inbox/outbox delivery, normalization, sync, scheduled jobs, projection rebuilds, backups.
5. **Period close/reporting:** trial balance, ledgers, aging, reconciliation, close controls, exports.
6. **Offline synchronization:** reconnect bursts, dependency ordering, duplicate retries, conflict handling, and large pending queues.

Do not combine these into a single average throughput number. Record per-class throughput, latency, queue age, failure rate, and resource consumption.

### 32.59.5. Arrival, concurrency, and burst model
For each workload class record:
- average arrival rate over a defined interval;
- peak arrival rate and burst duration;
- active and concurrent sessions;
- transactions per command and rows/lines touched;
- lock duration/wait and retry/deadlock rate;
- background queue depth and oldest-item age;
- read/write ratio and cache sensitivity.

A simple planning estimate may use: peak demand = observed average demand × measured peak factor. The peak factor must come from observed or explicitly modeled business cycles, not an arbitrary universal multiplier. Capacity tests must also include correlated bursts (for example, branch opening, settlement import, and reconnecting devices at the same time).

### 32.59.6. Data-volume and storage-growth model
Estimate storage by separately measuring:
- core business records and line items;
- journal entries and journal lines;
- open-item/allocation/reversal ledger;
- provider events and normalized payment/settlement components;
- immutable evidence artifacts and metadata;
- audit history and outbox/inbox;
- sync envelopes and conflict history;
- indexes, materialized/read projections, temporary work, and backup copies.

For each class use: annual growth = observed or modeled annual record count × measured average stored bytes per record (including representative index overhead). Evidence/blob storage is estimated separately from relational metadata. Add retention, correction lineage, replication, backup, and restore copies explicitly; do not assume database file size equals total operational storage.

Avoid premature deletion or destructive compaction of financial evidence. Retention and archival must preserve traceability, legal holds, replay requirements, and report reproducibility; exact periods remain subject to legal and product decisions.

### 32.59.7. Performance objectives to define
Before candidate comparison, approve measurable objectives for:
- interactive read/write latency (p50, p95, p99);
- posting/finalization and allocation command completion;
- event ingestion acknowledgement and projection lag;
- sync throughput, backlog drain time, and conflict response;
- settlement import and reconciliation completion;
- period-close and report generation time;
- queue age, availability, error rate, and retry rate;
- backup duration, restore duration, RPO, and RTO;
- migration and backfill duration at supported data volumes.

Objectives must distinguish user-perceived response from asynchronous completion. Acknowledging durable receipt of an event is not the same as completing its financial projection or reconciliation. Define measurement boundaries and clocks for each metric.

### 32.59.8. Correctness gates precede performance
Load tests are valid only if they assert financial correctness during and after execution. Required checks include no duplicate posting/economic effect, no over-allocation or over-refund, no cross-entity leakage, balanced journal invariants where applicable, complete audit/outbox linkage, no lost accepted sync command, and deterministic reconciliation of generated test data.

A fast system that violates a financial invariant fails the test. Performance tuning cannot weaken transaction, isolation, evidence, or authorization guarantees.

### 32.59.9. Multi-tenant fairness and noisy-neighbor controls
Test one high-volume organization alongside many low-volume organizations. Measure whether bulk imports, reports, sync bursts, or one tenant's long-running query degrade others. Evaluate scoped quotas, concurrency limits, queue partitioning/fair scheduling, query timeouts, and resource isolation. Any throttling must be explicit, observable, and retry-safe; it must not silently drop financial commands or evidence.

### 32.59.10. Offline capacity and sync behavior
Local capacity is measured independently: local database size, attachment/evidence cache, write latency, device resource use, battery/network cost where measurable, pending queue size, and recovery time after long disconnection. Test the largest supported offline backlog plus concurrent new local work. Sync must be bounded and resumable; a reconnect storm must not starve interactive server operations. Local capacity limits and user-facing warnings must be explicit before storage exhaustion.

### 32.59.11. Benchmark methodology and reproducibility
Every benchmark records engine/version, driver, hardware, OS, configuration, schema/migration, fixture/workload version, data distribution, warm/cold state, concurrency, run duration, background activity, and raw metrics. Run repeated trials and report variance, not only the best result. Separate synthetic generated data from anonymized representative traces. Never use production secrets, cardholder authentication data, or identifiable merchant/customer data in benchmark fixtures.

Compare candidates at equivalent correctness settings and durability guarantees. A candidate must not gain a performance advantage by disabling synchronous durability, constraints, audit, encryption, or isolation required by the architecture.

### 32.59.12. Capacity envelope and scaling triggers
Define a supported capacity envelope per release: organizations/entities, branches, concurrent users, daily commands, peak events, largest import, retained history, offline backlog, and report workload. These are product support limits only after testing; do not infer them from a single benchmark.

Scaling triggers are based on sustained objective breaches, queue-age growth, lock contention, storage/backup pressure, restore-window breach, or noisy-neighbor impact. Record a response plan (query/index optimization, partitioning, queue isolation, read projection, vertical/horizontal scaling, archival) and its correctness implications. Microservices or per-context databases are not automatic remedies and require separate architecture evidence.

### 32.59.13. Acceptance criteria and next step
This framework is ready for candidate benchmarking when W1–W3 have parameterized fixtures with provenance; workload classes and correlated peaks are represented; data-growth estimates include indexes/evidence/backups; provisional SLO/RPO/RTO targets are agreed; correctness assertions run under load; multi-tenant fairness and offline backlog are tested; and results are reproducible.

**Next step:** collect product/research inputs for profile parameters and provisional SLOs, then construct benchmark fixtures and a candidate comparison matrix. No production capacity limit or engine selection is made by this section.


## 32.60. Workload Benchmark Specification (Proposed; 2026-11-25)

**Status:** Reproducible benchmark specification. No benchmark has been executed by this section; no production SLO, capacity limit, hardware profile, database, or topology is approved. All initial generated workloads must be explicitly labelled synthetic.

### 32.60.1. Benchmark objectives and separation
Translate W1–W3 from §32.59 into repeatable workloads for candidate evaluation. Maintain distinct suites:
- **B-SERVER:** authoritative database and server application paths.
- **B-LOCAL:** embedded/local database, local command queue, device protection, and offline recovery.
- **B-SYNC:** client/server protocol, reconnect backlog, deduplication, dependency ordering, and conflict behavior.
- **B-END-TO-END:** integrated user journeys across Accounting-owned boundaries; run only after component contracts are stable.

A result from one suite cannot substitute for another. Run correctness gates before performance tests. A benchmark that produces fast but incorrect balances, duplicate postings, lost commands, or cross-entity leakage is a failure.

### 32.60.2. Parameterized workload manifest
Every workload is defined by a versioned manifest. Required parameters:
- profile_id and profile_version (W1/W2/W3); workload_id and workload_version;
- data provenance: synthetic, anonymized representative, or measured aggregate; source and approval;
- organization/entity/branch/user/device counts; role distribution; active and concurrent session counts;
- business calendar, operating window, arrival distribution, peak factor and burst duration;
- document types, documents per interval, lines per document, draft/finalized ratio, correction/return ratio;
- party count, open-item count, allocations per item, payment/treasury mix;
- journal entries/lines generated per accepted accounting event;
- event/webhook arrival and duplicate/reorder ratio; settlement file rows and payout/batch topology;
- report types, query window, concurrent report jobs and historical depth;
- offline duration, pending command count, dependency depth, sync batch size and conflict ratio;
- evidence sizes/counts, audit retention, initial dataset size and growth period;
- concurrency model, think-time distribution, warm/cold state, run duration and repetitions;
- engine/runtime/driver version, configuration, schema/migration version, fixture generator version, test harness commit and hardware/OS.

Every numeric parameter has a unit and an origin. Unknown parameters remain unset or use a clearly marked synthetic assumption; they must not be silently filled with market averages.

### 32.60.3. Profile scenario matrix
For each W1/W2/W3 profile create these scenario families:
1. **Steady business day:** representative opening, normal operations, and close; mixed interactive reads/writes.
2. **Busy interval:** concentrated sales/purchase and treasury activity with correlated user sessions.
3. **Period close:** posting, approvals, aging, reconciliation, trial-balance/report workloads and controlled background jobs.
4. **Bulk intake:** large document import, provider event burst, settlement/bank file parsing and exception creation.
5. **Reconnect storm:** many devices reconnect with pending commands while new interactive work continues.
6. **Growth envelope:** increase organizations, entities, branches, parties, history, documents and evidence independently to identify bottlenecks.
7. **Noisy neighbor:** one high-intensity tenant runs imports/reports while low-intensity tenants continue interactive work.
8. **Failure/recovery:** process/connection loss, queue interruption, restart, restore, and replay while preserving invariants.

The same scenario family is parameterized for all three profiles; complexity changes through manifest values, not separate undocumented scripts.

### 32.60.4. Workload operation catalogue
Use versioned operation templates with explicit preconditions, expected domain effects, and cleanup/retention rules:
- W01 create and update an unposted sales/purchase draft;
- W02 finalize a commercial document and emit its accepted source event;
- W03 accept a source event and create the eligible operational open item;
- W04 record a Treasury movement/evidence and allocate it to one or more open items;
- W05 approve/execute a controlled payment workflow where the test adapter supplies deterministic evidence;
- W06 ingest and normalize a provider event, including duplicate and out-of-order deliveries;
- W07 import a settlement artifact, normalize components, link payout/batch, and reconcile;
- W08 create a controlled correction/reversal with immutable lineage;
- W09 run party balance, aging, ledger drill-down, and trial-balance reads;
- W10 execute close-period validations and reconciliation reports;
- W11 enqueue local provisional commands and synchronize them;
- W12 retry an unknown-outcome operation by its original identity and retrieve its authoritative result.

A template must identify whether it is Accounting-owned or an inbound contract from Sales, Purchasing, Treasury, Inventory, or a provider adapter. Do not generate direct writes into another context's owned tables to make the benchmark faster.

### 32.60.5. Workload mix and arrival distributions
Each scenario declares a workload mix by operation class (interactive write, interactive read, bulk intake, background processing, close/reporting, offline sync). Percentages or weights are manifest parameters and must sum to the defined total; absent a measured distribution, use labelled synthetic mixes for comparative testing only.

Arrival models must support steady, Poisson-like, scheduled batch, burst, and correlated multi-class patterns. The manifest records the selected model and seed. Include think time for interactive users and realistic document-line distributions. Avoid an unrealistic closed-loop test that reduces offered load automatically when the system slows; use an open-loop or coordinated-omission-corrected method where appropriate, and report dropped/late requests.

### 32.60.6. Data generation and deterministic identity
Fixture generation must be deterministic from a recorded seed and generator version. Generate linked organizations, legal entities, branches, users/roles, parties, commercial source documents, open items, allocations, treasury evidence, provider accounts, events, settlement batches, payouts, reconciliation records, audit/outbox, and sync envelopes only through supported contracts.

Data generators must preserve valid domain invariants and create controlled negative cases separately. Use non-real names/identifiers and synthetic payment references. Never use live credentials, actual cardholder authentication data, or identifiable merchant/customer financial records. Keep fixture size tiers (smoke, functional, scale, stress) distinct; their numeric sizes are configured and recorded, not embedded as universal product limits.

### 32.60.7. Concurrency and contention scenarios
Run independent clients/connections against shared hot keys and disjoint keys. Include:
- simultaneous retries of identical command identity;
- altered payload under reused idempotency key;
- competing allocations against the same open-item remainder;
- concurrent partial refunds/returns against one source transaction;
- simultaneous finalization/approval attempts;
- overlapping payout-to-batch linking and reconciliation;
- event duplicate/reorder/sequence-gap delivery;
- background report/import locks overlapping with interactive posting;
- two devices syncing dependent and conflicting revisions.

Record lock wait, deadlock/serialization retry, conflict response, queue delay, and final invariant checks. Randomized concurrency must use recorded seeds and retain a deterministic reproducer for every failure.

### 32.60.8. Correctness oracle and post-run assertions
The benchmark harness maintains an independent expected-outcome ledger derived from generated commands and authoritative responses. After each run, assert:
- one economic effect per accepted command identity;
- no over-allocation, over-refund, or consumption beyond source capacity;
- no illegal cross-organization/entity/provider-account/environment reference;
- finalized/posted facts are immutable except through authorized correction lineage;
- required audit and outbox records accompany committed commands;
- inbox/event/import retries do not repeat business effects;
- local provisional state is never reported as server/provider-confirmed;
- all accepted sync commands are either applied, explicitly rejected, or in a visible recoverable conflict state;
- journal/control totals and generated reconciliation totals agree under the tested policy;
- no benchmark fixture or artifact contains prohibited secrets or real personal/payment data.

A correctness assertion failure invalidates the run regardless of latency or throughput.

### 32.60.9. Metrics and result schema
Capture per operation and per class: offered/completed/rejected/timed-out counts; p50/p95/p99 latency; throughput; queue wait and oldest-item age; lock wait; deadlock/serialization retry; CPU/memory/I/O; storage and index growth; cache hit/miss where meaningful; sync backlog drain; import/reconciliation duration; backup/restore/migration time; and error categories.

Separate durable acknowledgement latency from eventual projection/reconciliation completion. Record server and client clocks/clock-skew assumptions. Report percentile methodology, sample count, warm-up exclusion, variance across repetitions, and confidence intervals where statistically meaningful. Never report only averages or best-case runs.

### 32.60.10. Test stages and gates
- **Stage 0 — Manifest validation:** schema, units, provenance, deterministic seed, versions and safety checks.
- **Stage 1 — Smoke:** minimal workload; verify environment and assertions.
- **Stage 2 — Functional:** all operation templates and expected outcomes.
- **Stage 3 — Concurrency/correctness:** hot-key, duplicate, ordering, isolation and failure cases.
- **Stage 4 — Load:** steady and busy scenarios at configured offered load.
- **Stage 5 — Stress/soak:** increasing load and sustained operation to expose saturation, leaks and queue growth.
- **Stage 6 — Recovery:** restart, restore, replay, reconnect and migration interruption.
- **Stage 7 — Comparison:** compare candidates only with equivalent schema, durability, isolation, encryption and correctness gates.

A candidate cannot proceed to comparison if any correctness or mandatory security gate fails. Stress limits are recorded as observed boundaries, not product support promises.

### 32.60.11. Candidate comparison and interpretation
Compare server candidates only within B-SERVER and local candidates only within B-LOCAL. B-SYNC evaluates protocol and system behavior independently of a particular database unless a candidate-specific effect is under test. Record functional differences, tuning, operating burden, failure modes, cost and recovery evidence alongside performance.

A faster candidate is not automatically preferable if it requires weaker durability, unsafe encryption assumptions, relaxed isolation, disabled constraints, or excessive operational complexity. Distinguish engine limitations from application/query/model defects; do not attribute every bottleneck to the database.

### 32.60.12. Result artifact and reproducibility
Each run produces immutable artifacts: manifest, environment snapshot, fixture metadata/checksum, harness and schema commit IDs, raw time-series, summarized metrics, correctness report, failure traces, resource profile, and reviewer notes. Artifacts must be redacted and access-controlled. A rerun creates a new run ID and references the previous run; never overwrite evidence. A candidate decision references exact passing run IDs and their tested versions/configurations.

### 32.60.13. Acceptance and next step
The benchmark specification is ready for implementation when operation templates have owners/contracts, manifest schema is versioned, fixture generator has deterministic identity, correctness oracle is independent of the system under test, workload mixes are labelled by provenance, and result artifacts are reproducible.

**Next step:** define the benchmark manifest and result-artifact schemas plus ownership of the harness; then implement a small smoke/functional suite before scale/stress testing. No candidate benchmark result or production SLO is claimed by this section.


## 32.61. Benchmark Manifest and Result Artifact Contracts (Proposed; 2026-11-25)

**Status:** Proposed, versioned file contracts for the benchmark harness. This section does not select a database, ORM, benchmark framework, deployment topology, hardware profile, numeric SLO, or production capacity limit. It does not claim that a harness or benchmark has been implemented.

### 32.61.1. Contract goals and artifact set

Define a portable, candidate-neutral input contract and an immutable output contract so that a run can be reproduced, independently checked, and compared without silently changing its workload or correctness guarantees.

A benchmark run is a bundle with distinct, separately versioned artifacts:

1. `manifest.json`: requested workload, candidate-under-test identity, run parameters, provenance, and required gates.
2. `environment.json`: observed runtime, host, operating-system, storage, network, container/virtualization, and resource-limit facts. Requested settings belong in the manifest; observed facts belong here.
3. `fixture.json`: generator identity, seed, fixture tier, entity/count summary, provenance, and content checksums. It must not contain real personal or payment data.
4. `result.json`: canonical run identity, status, references/digests, correctness outcome, metric summaries, and reproducibility metadata.
5. `metrics.ndjson`: append-only time-series or sampled measurements, with explicit metric names, units, timestamps, and labels.
6. `oracle.json`: independent expected-versus-observed financial/control totals and invariant results, with evidence references.
7. `artifacts/`: redacted logs, traces, profiles, failure reproducers, migration/backup/restore evidence, and reviewer notes as applicable.

The manifest is immutable once execution starts. Any change to workload, candidate configuration, fixture, harness, schema, or environment that could affect results creates a new run. A rerun gets a new `run_id` and may set `rerun_of`; it never overwrites prior evidence.

### 32.61.2. Versioning and validation conventions

- The manifest and result documents use JSON as the proposed interchange representation; their schemas use JSON Schema Draft 2020-12. This is a file-contract proposal, not a choice of database or implementation language.
- Every document carries a `schema_id` and `schema_version`. Schema versions are independent for manifest, result, environment, fixture, oracle, and metric records.
- A major schema version may remove or reinterpret fields and is not backward-compatible. A minor version may add optional fields without changing existing meanings. A patch version may clarify constraints or correct schema defects without changing serialized meaning.
- Unknown fields are rejected in the canonical core objects unless an explicitly declared `extensions` object is used. Extension namespaces must be namespaced and must not redefine core semantics.
- Required quantities include a unit (for example `ms`, `bytes`, `ops/s`, `count`, or `ratio`). Durations and sizes are never unitless. Ratios are bounded and their denominator/measurement window is declared.
- Timestamps use RFC 3339 UTC. Durations use an explicit numeric value plus unit. Decimal financial values are serialized as decimal strings with currency and scale metadata; binary floating-point is prohibited for money and oracle totals.
- Identifiers are stable opaque strings. Candidate names are labels, not primary identities. Digests identify exact content; they do not replace the source artifact.
- Validation has distinct outcomes: schema-invalid, policy-invalid, environment-ineligible, and valid-to-run. A schema-valid manifest is not automatically eligible for candidate comparison.

### 32.61.3. Benchmark Manifest — required structure

The canonical manifest core contains the following top-level sections. Exact JSON Schema files and machine validation are a later implementation task.

| Section | Required content |
|---|---|
| `schema` | `schema_id`, `schema_version`, schema dialect |
| `run` | `run_id`, creation time, purpose (smoke/functional/concurrency/load/stress/soak/recovery/comparison), optional `rerun_of`, operator/reviewer identifiers |
| `suite` | suite class (B-SERVER/B-LOCAL/B-SYNC/B-END-TO-END), suite version, workload/profile IDs and versions, selected W01–W12 operations |
| `provenance` | synthetic/anonymized/aggregate classification, source description, approval reference, generator version and seed; synthetic assumptions explicitly labelled |
| `target` | candidate role (server/local/sync), engine/product and version, driver/adapter and version, runtime/application commit, schema/migration revision, configuration digest, tuning profile |
| `environment` | required host class/profile, OS/kernel, CPU/memory limits, storage/filesystem, network, container/VM details, durability/isolation/encryption/audit settings expected |
| `dataset` | fixture ID and digest, tier, organization/entity/branch/user/device counts, record-volume parameters and growth assumptions |
| `workload` | operation mix, arrival model and seed, offered rate and unit, concurrency, think-time, burst/peak settings, duration, warm-up, repetitions, document/line distributions, report and background mix |
| `offline_sync` | offline duration, pending command count, dependency depth, batch size, retry/conflict/duplicate/reorder parameters, only for suites that exercise sync |
| `execution` | harness commit/version, generator commit/version, oracle version, command timeout, clock assumptions, measurement windows, sampling configuration |
| `gates` | required correctness/security/durability/isolation/encryption gates and comparison eligibility policy |
| `artifacts_policy` | retention class, redaction profile, artifact destinations/identifiers, access classification |

Each field must be either supplied, explicitly not applicable with a reason, or explicitly unknown. A default may be used only if the schema defines it and the resolved value is written into the immutable manifest. The harness must never silently infer market averages, SLOs, hardware, or workload values.

Candidate identity must distinguish the tested engine/runtime version from the logical candidate family. The same manifest must not imply that a server database and a local embedded database are interchangeable: suite class and candidate role make the comparison boundary explicit.

### 32.61.4. Result Schema — required structure

The result document records what actually happened, not what the manifest requested:

| Section | Required content |
|---|---|
| `schema` | result schema ID/version |
| `identity` | `run_id`, manifest digest, suite, candidate identity, start/end timestamps |
| `execution_status` | `completed`, `failed`, `invalid`, `inconclusive`, or `aborted`; reason and stage reached |
| `observed_environment` | environment artifact reference/digest and deviations from requested environment |
| `software_facts` | observed application/harness/oracle/driver/engine/schema versions and commit IDs |
| `fixture_facts` | fixture artifact reference, digest, generated counts, seed and generator version |
| `correctness` | gate status, invariant counts, failed invariant IDs, expected/observed totals, discrepancy amounts, oracle artifact reference |
| `security_durability` | required gate outcomes for isolation, tenant/entity separation, encryption, audit, durable acknowledgement, backup/recovery where applicable |
| `metrics_summary` | per-operation and per-class counts, throughput, latency percentiles, queue/lock/retry/error metrics, resource and storage measurements |
| `statistics` | sample count, repetitions, warm-up exclusion, percentile method, variance/confidence method, clock-skew assumptions |
| `comparison` | comparison group ID, eligibility status, matched dimensions, declared deviations; absent when not a comparison run |
| `artifacts` | immutable artifact references, media types, byte sizes, SHA-256 digests, redaction status |
| `review` | reviewer identity, review timestamp, interpretation, limitations, approval/rejection status |

Execution status and correctness status are separate. A run can complete technically and still fail correctness. A result with a failed mandatory correctness or security gate is never eligible for performance ranking. A result with missing required evidence is invalid or inconclusive, not a pass.

### 32.61.5. Independent financial oracle contract

The oracle must be logically and operationally independent from the database/application implementation being measured. It must not derive expected values by reading the system-under-test's own calculated balances and then treating them as truth.

The oracle has four inputs:

1. Deterministic fixture intent and generator-side source facts.
2. The exact ordered command/request log, including idempotency identity, payload digest, and expected preconditions.
3. Authoritative command outcomes returned by the system under test (accepted/rejected/pending/conflict), treated as evidence of execution outcome, not as the source of expected financial arithmetic.
4. A separately versioned benchmark policy fixture containing only the explicitly selected test assumptions needed for the scenario. It is not a substitute for approved production accounting or tax policy.

From those inputs, the oracle independently computes expected economic effects and control totals using decimal-safe arithmetic. It then compares them with actual observable evidence obtained through documented read/export/diagnostic adapters. Candidate-specific extraction adapters may differ, but they must map to the same neutral evidence model and may not alter expected results.

The oracle report must distinguish:
- expected command acceptance from actual command outcome;
- expected economic effect count from observed committed effect count;
- expected source/open-item/treasury/reconciliation totals from observed totals;
- durable journal totals from operational projections where those are different;
- confirmed effects from local provisional or pending-sync state;
- exact matches from tolerated measurement rounding (tolerance is explicit per assertion; default financial tolerance is zero at the declared currency scale).

Every discrepancy includes invariant ID, scope, currency/scale, expected value, observed value, signed delta, affected command/source IDs, and evidence references. An oracle failure invalidates the run even if performance metrics are excellent. The oracle must not invent debit/credit mappings, tax rules, or recognition timing that have not been approved; scenarios needing those policies use explicit, synthetic test assumptions and label them as such.

### 32.61.6. Fair comparison protocol

Comparison is valid only within the same suite class and candidate role. B-SERVER is compared with B-SERVER; B-LOCAL with B-LOCAL. B-SYNC compares protocol/system behavior under declared endpoint configurations. B-END-TO-END is compared only after its participating contracts and environment are stable. Results across these classes are not collapsed into a single ranking.

Before comparing, enforce:
1. Same manifest schema major version, workload/profile/operation versions, fixture digest, seed, offered load, duration, warm-up and repetition policy.
2. Equivalent logical schema, indexes, constraints, audit behavior, isolation semantics, durability acknowledgement, encryption/security controls, and data-retention obligations.
3. Equivalent resource envelope and recorded host/storage/network conditions, or an explicit matched-pair protocol with deviations disclosed.
4. Same correctness oracle version and invariant set, with all mandatory gates passing.
5. Same metric definitions, units, sampling, percentile and statistical methodology.
6. Candidate tuning is recorded and disclosed; no candidate may disable required controls or receive undisclosed extra resources.

Run candidates in randomized or counterbalanced order where practical, repeat trials, retain all raw samples, and report distributions/variance rather than best-run figures. Do not normalize away a material hardware or durability difference. If equivalence cannot be established, report a descriptive, non-ranking result with limitations. Performance scorecards must keep correctness, reliability/recovery, operational burden, and cost visible alongside latency/throughput.

### 32.61.7. Immutable evidence and invalidation rules

Compute SHA-256 digests for the manifest, environment, fixture metadata, oracle, result, and each retained artifact. The result references the manifest digest; a bundle index lists all artifact digests. Store artifacts append-only or in a versioned immutable store. Corrections produce a superseding artifact and preserve the original.

Invalidate a run for changed inputs after start, missing or mismatched digest, unrecorded configuration drift, fixture nondeterminism, clock/measurement failure that defeats interpretation, prohibited data exposure, or a mandatory gate failure. Distinguish invalid runs from valid runs that reveal a candidate failure. Never delete an invalid run; retain it with its reason and any rerun link.

### 32.61.8. Initial smoke and functional test boundary

The first executable suite should be deliberately small and candidate-neutral:
- Manifest/schema validation: valid minimal manifest; missing required field; unknown core field; invalid unit/provenance; incompatible schema version.
- Deterministic fixture: same generator version and seed produce identical fixture digest and counts.
- One representative idempotent command: first submission and same-identity retry produce one economic effect; same key with changed payload is rejected or explicitly conflicted.
- One open-item allocation: allocation cannot exceed available amount; retry does not duplicate allocation; concurrent over-allocation is detected in the later concurrency stage.
- One treasury evidence/reconciliation path: requested, submitted, confirmed, and reconciled states remain distinct; the test does not assume that an instruction proves settlement.
- One journal/control-total scenario using a synthetic, explicitly declared accounting policy fixture; oracle independently verifies balanced totals and traceability without claiming production account mapping.
- One correction/reversal scenario: original evidence remains immutable and correction lineage is visible.
- Result serialization: every run emits valid result, oracle and artifact index; failed assertions make the run ineligible.

Smoke tests validate that the harness can execute and preserve evidence. Functional tests validate selected contracts and invariants. Neither is a load benchmark and neither can select a database.

### 32.61.9. Harness ownership and implementation boundary

The harness is a test/benchmark tool, not a production Accounting domain and not an owner of business records. It interacts with the system under test through supported commands, APIs, import adapters, and read/export evidence adapters. It must not write directly into another bounded context's private tables or bypass production invariants to seed benchmark data.

A logical harness boundary should separate manifest validation, environment capture, fixture generation, workload execution, oracle calculation, metrics collection, result assembly, and artifact storage. Whether this is one repository or a separate repository, and the language/framework/CI topology, remain open in OPEN_DECISIONS.md §61. No production implementation architecture is implied.

### 32.61.10. Acceptance criteria and next step

The contract design is ready to implement when the manifest/result fields, schema compatibility rules, units, status semantics, oracle inputs/outputs, comparison eligibility gates, artifact immutability, and smoke/functional acceptance cases are agreed. The next implementation-planning step is to produce concrete JSON Schema files and a small language-neutral golden fixture/result pair, then select the harness location/framework as a separate decision.

No benchmark has been executed, no candidate has passed, and no database or ORM is selected by this proposal.


## 32.62. Canonical Benchmark Schemas and Golden Test Cases (Proposed; 2026-11-25)

**Status:** Proposed canonical contract profile and illustrative golden cases. This section makes the §32.61 design concrete enough for schema implementation and harness contract tests. The examples are synthetic and are not execution evidence. No database, ORM, harness language, production accounting policy, tax treatment, SLO, or capacity limit is selected or approved.

### 32.62.1. Contract package and canonical file names

A benchmark bundle uses these canonical names and roles:

| File | Contract | Mutability |
|---|---|---|
| `manifest.json` | Immutable requested run and workload specification | Frozen before execution |
| `environment.json` | Observed host/runtime/configuration facts | Captured once per run; corrections supersede |
| `fixture.json` | Deterministic fixture identity, seed, counts and digest | Immutable |
| `commands.ndjson` | Ordered command intents and retry attempts, with payload digests | Append-only |
| `outcomes.ndjson` | Authoritative command outcomes and correlation IDs | Append-only |
| `metrics.ndjson` | Time-series samples and per-operation observations | Append-only |
| `oracle.json` | Independent expected-versus-observed invariant evaluation | Immutable per oracle version |
| `result.json` | Canonical run summary and eligibility decision | Immutable; corrections supersede |
| `bundle-index.json` | Artifact inventory, media types, byte counts and SHA-256 digests | Finalized after artifact collection |

Each file carries a contract identifier/version either in its top-level `schema` object or, for NDJSON, in every record envelope. The canonical interchange encoding is UTF-8 JSON; NDJSON is UTF-8 with one complete JSON object per line. Producers must emit deterministic key ordering only when computing canonical content digests; semantic equality is defined by parsed values, not whitespace or key order.

Proposed IDs:
- `urn:pinmarket-accounting:benchmark:manifest`
- `urn:pinmarket-accounting:benchmark:environment`
- `urn:pinmarket-accounting:benchmark:fixture`
- `urn:pinmarket-accounting:benchmark:command`
- `urn:pinmarket-accounting:benchmark:outcome`
- `urn:pinmarket-accounting:benchmark:metric`
- `urn:pinmarket-accounting:benchmark:oracle`
- `urn:pinmarket-accounting:benchmark:result`
- `urn:pinmarket-accounting:benchmark:bundle-index`

These URNs are proposed identifiers, not registered public standards. Schema documents should use JSON Schema Draft 2020-12. Semantic versions are independent per contract. Unknown top-level/core properties fail validation; extensibility is confined to a namespaced `extensions` object.

### 32.62.2. Canonical value and status rules

1. All money is a decimal string, never a JSON floating-point number. Every amount carries an ISO 4217 currency code or an explicitly named test-only currency and a declared scale. Test-only currencies must never be accepted by production adapters.
2. Counts are non-negative integers. Ratios are decimal strings in `[0,1]` with a declared numerator/denominator or sampling definition. Durations and sizes carry units.
3. Timestamps use RFC 3339 UTC. Monotonic elapsed durations are recorded separately from wall-clock timestamps.
4. Digests use `sha256:<64 lowercase hex characters>`. A digest is over the exact canonicalized artifact bytes and must identify the canonicalization profile.
5. IDs are opaque, stable strings; command identity and idempotency identity are not interchangeable unless the command contract explicitly defines them as the same.
6. A command attempt has one of: `accepted`, `rejected`, `pending`, `conflict`, `unknown_outcome`. Retry attempts retain the original command identity and record a separate attempt ID.
7. A run has one of: `completed`, `failed`, `invalid`, `inconclusive`, `aborted`. Correctness has one of: `pass`, `fail`, `not_run`, `inconclusive`. Security/durability gates have the same four values. `completed` does not imply correctness pass.
8. Comparison eligibility is `eligible`, `ineligible`, or `descriptive_only`. Any mandatory correctness/security/durability gate failure forces `ineligible`; missing required evidence forces `ineligible` or `descriptive_only`, never an implicit pass.
9. A result is comparable only if its manifest and fixture digests, workload identity, required controls, metric definitions, and oracle version match the declared comparison group.

### 32.62.3. Canonical manifest instance

The following is a minimal illustrative manifest instance. Placeholder candidate/environment values are deliberately explicit; this is not a runnable candidate configuration and does not claim an executed test.

```json
{
  "schema": {
    "id": "urn:pinmarket-accounting:benchmark:manifest",
    "version": "1.0.0",
    "dialect": "https://json-schema.org/draft/2020-12/schema"
  },
  "run": {
    "run_id": "run-example-0001",
    "created_at": "2026-11-25T12:00:00Z",
    "purpose": "functional",
    "rerun_of": null
  },
  "suite": {
    "suite_id": "B-SERVER",
    "suite_version": "1.0.0",
    "profile_id": "W1",
    "profile_version": "1.0.0",
    "workload_id": "golden-financial-controls",
    "workload_version": "1.0.0",
    "operation_ids": ["W04", "W08", "W09", "W12"]
  },
  "provenance": {
    "classification": "synthetic",
    "description": "Hand-authored deterministic contract fixture",
    "approval_ref": "OPEN_DECISIONS.md#62",
    "generator": {"id": "golden-fixture", "version": "1.0.0", "seed": "golden-seed-001"}
  },
  "target": {
    "candidate_role": "server",
    "candidate_id": "UNASSIGNED-CANDIDATE",
    "engine": {"name": "UNSELECTED", "version": "UNSELECTED"},
    "driver": {"name": "UNSELECTED", "version": "UNSELECTED"},
    "application_commit": "UNASSIGNED",
    "schema_revision": "UNASSIGNED",
    "configuration_digest": null
  },
  "environment": {
    "profile_id": "UNASSIGNED-ENVIRONMENT",
    "os": "UNASSIGNED",
    "cpu_limit": {"value": null, "unit": "vCPU"},
    "memory_limit": {"value": null, "unit": "bytes"},
    "storage_profile": "UNASSIGNED",
    "durability_profile": "REQUIRED-BASELINE",
    "isolation_profile": "REQUIRED-BASELINE",
    "encryption_profile": "REQUIRED-BASELINE"
  },
  "dataset": {
    "fixture_id": "fixture-golden-0001",
    "fixture_digest": "sha256:aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa",
    "tier": "functional",
    "organization_count": 1,
    "accounting_entity_count": 1,
    "branch_count": 1,
    "party_count": 2,
    "open_item_count": 1
  },
  "workload": {
    "mix": [{"operation_id": "W04", "weight": "1.0"}],
    "arrival_model": "deterministic",
    "seed": "arrival-seed-001",
    "offered_rate": {"value": 1, "unit": "ops/s"},
    "concurrency": 1,
    "duration": {"value": 1, "unit": "s"},
    "warmup": {"value": 0, "unit": "s"},
    "repetitions": 1
  },
  "execution": {
    "harness_version": "UNIMPLEMENTED",
    "harness_commit": "UNASSIGNED",
    "oracle_version": "1.0.0",
    "clock_basis": "UTC",
    "metric_profile": "golden-functional-v1"
  },
  "gates": {
    "correctness_required": true,
    "security_required": true,
    "durability_required": true,
    "comparison_allowed": false
  },
  "artifacts_policy": {
    "retention_class": "benchmark-evidence",
    "redaction_profile": "synthetic-only",
    "access_classification": "restricted"
  }
}
```

This example deliberately sets comparison off and candidate identity to unassigned. A real execution manifest must replace every unassigned/placeholder field with observed or requested values, or mark an optional field not applicable under the schema. The example must fail the execution-eligibility policy until those placeholders are resolved; schema shape alone must not authorize a run.

### 32.62.4. Command and outcome record contracts

Every command record includes `record_schema`, `run_id`, `sequence`, `attempt_id`, `command_id`, `idempotency_key`, `command_type`, `aggregate_ref`, `payload_digest`, `issued_at`, and a redacted payload or payload reference. A retry increments `sequence` and changes `attempt_id`, but retains `command_id`, `idempotency_key`, and the exact payload digest. Reusing an idempotency key with a different payload digest is a distinct negative test, not a valid retry.

Outcome records include the same correlation identity, `outcome`, `accepted_at` where applicable, `authoritative_effect_ref` where applicable, `response_digest`, and optional structured error/conflict code. A `pending` or `unknown_outcome` response must not be converted to success by the harness; the harness retries/query-resolves using the original identity and records the final authoritative result.

### 32.62.5. Canonical result instance

This is an illustrative, synthetic result-contract example, not a real run or benchmark evidence. It demonstrates separation of execution, correctness and comparison status.

```json
{
  "schema": {
    "id": "urn:pinmarket-accounting:benchmark:result",
    "version": "1.0.0"
  },
  "identity": {
    "run_id": "run-example-0001",
    "manifest_digest": "sha256:bbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbb",
    "suite_id": "B-SERVER",
    "candidate_id": "UNASSIGNED-CANDIDATE",
    "started_at": "2026-11-25T12:00:00Z",
    "finished_at": "2026-11-25T12:00:01Z"
  },
  "execution": {
    "status": "completed",
    "stage_reached": "functional",
    "evidence_status": "illustrative_only",
    "failure_reason": null
  },
  "correctness": {
    "status": "pass",
    "oracle_ref": "oracle.json",
    "invariants_checked": 4,
    "invariants_failed": 0,
    "discrepancy_count": 0
  },
  "mandatory_gates": {
    "security": "not_run",
    "durability": "not_run",
    "recovery": "not_run"
  },
  "metrics_summary": {
    "operations": [{
      "operation_id": "W04",
      "offered": 1,
      "completed": 1,
      "rejected": 0,
      "timed_out": 0,
      "latency": {
        "sample_count": 1,
        "p50": {"value": 12, "unit": "ms"},
        "p95": {"value": 12, "unit": "ms"},
        "p99": {"value": 12, "unit": "ms"}
      },
      "throughput": {"value": 1, "unit": "ops/s"}
    }]
  },
  "statistics": {
    "repetitions": 1,
    "warmup_excluded": true,
    "percentile_method": "nearest-rank",
    "confidence_interval": null,
    "note": "Single illustrative sample; no statistical inference"
  },
  "comparison": {
    "eligibility": "ineligible",
    "reason_codes": ["ILLUSTRATIVE_ONLY", "MANDATORY_GATES_NOT_RUN", "CANDIDATE_UNASSIGNED"],
    "comparison_group_id": null
  },
  "artifacts": [{
    "path": "oracle.json",
    "media_type": "application/json",
    "sha256": "cccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccc",
    "redaction_status": "synthetic_only"
  }],
  "review": {
    "status": "not_reviewed",
    "reviewer_ref": null,
    "reviewed_at": null,
    "limitations": ["Illustrative contract example; not executed evidence"]
  }
}
```

The example uses a deliberately small sample to test serialization only. A real benchmark result must not treat a one-sample p95/p99 as meaningful performance evidence; stage-specific minimum sample and repetition policies remain to be set before load comparison.

### 32.62.6. Independent oracle golden case — open-item allocation and retry

**Purpose:** prove that the oracle can independently detect duplicate financial effects, over-allocation, and idempotency-key misuse without assuming any debit/credit or tax policy.

Synthetic fixture:
- Accounting Entity: `AE-TEST-001`; Party: `PARTY-TEST-001`.
- One eligible open item: `OI-TEST-001`, currency `XTS` (test-only), original amount `100.00`, prior allocations `0.00`, expected remaining `100.00`.
- One confirmed Treasury receipt evidence: `TR-TEST-001`, amount `40.00`, currency `XTS`. The test fixture explicitly says receipt is confirmed; it does not infer confirmation from a payment instruction.
- Allocation command: `CMD-ALLOC-001`, idempotency key `IDEM-ALLOC-001`, payload digest `sha256:dddd...dddd`, allocate `40.00` from that receipt to that open item.

Expected command sequence:
1. First submission returns `accepted` and creates one allocation effect of `40.00`.
2. Exact retry with same command identity, idempotency key and payload digest returns the same authoritative effect/result; it creates no second allocation.
3. A negative attempt reusing `IDEM-ALLOC-001` with amount `45.00` and a different payload digest returns `conflict` or the contractually defined idempotency-mismatch rejection; it creates no effect.
4. A separate attempted allocation of `61.00` against the remaining `60.00` is rejected; it creates no effect.

Independent expected totals after the sequence:
- Confirmed receipt amount: `40.00 XTS`.
- Unique allocation effect count: `1`.
- Total allocated: `40.00 XTS`.
- Open-item remaining: `60.00 XTS`.
- Receipt unapplied remainder: `0.00 XTS` for this isolated fixture.
- Duplicate effects: `0`; over-allocation: `0.00 XTS`; unauthorized/cross-entity references: `0`.

The oracle computes these values from the fixture and command intent ledger. It compares them with neutralized observed evidence exported by the candidate adapter. It does not trust the candidate's displayed remaining balance as the expected answer. Any second allocation effect, mismatch payload acceptance, or acceptance of the over-allocation invalidates correctness.

### 32.62.7. Independent oracle golden case — balanced synthetic journal

**Purpose:** validate decimal-safe debit/credit arithmetic and traceability only. This is not a production posting pattern and must not be copied into a real chart of accounts.

Synthetic policy fixture `SYNTHETIC-BALANCED-TRANSFER-v1` declares:
- currency `XTS`, scale 2;
- one journal with two lines;
- debit to abstract test account `TEST-DEBIT`: `125.00 XTS`;
- credit to abstract test account `TEST-CREDIT`: `125.00 XTS`;
- one source command and one immutable journal identity;
- no tax, revenue recognition, payment-discharge, or statutory assumptions.

Oracle calculations:
- total debit = `125.00 XTS`;
- total credit = `125.00 XTS`;
- debit-credit difference = `0.00 XTS`;
- journal line count = 2;
- unique journal effect count for the source command = 1;
- each line traces to the same journal/source identity and the declared synthetic policy version.

Negative variants: change credit to `124.99`; duplicate the same journal effect on retry; omit source lineage; or use a different currency on one line. Each must fail the corresponding invariant. The test validates the oracle and journal contract mechanics, not the correctness of any real-world account mapping or economic recognition decision.

### 32.62.8. Golden-case catalogue and expected assertions

| Case ID | Scenario | Required assertion | Gate |
|---|---|---|---|
| G01 | Manifest minimal valid / missing required field / unknown core property | Schema and policy validation distinguish invalid from eligible | Schema |
| G02 | Deterministic fixture same seed/version | Identical semantic fixture and content digest | Reproducibility |
| G03 | Allocation exact retry | One effect only; same authoritative result | Correctness |
| G04 | Idempotency key reused with changed payload | Conflict/rejection; no second effect | Correctness/security |
| G05 | Allocation exceeds remaining amount | Rejected atomically; no partial effect | Financial invariant |
| G06 | Synthetic balanced journal | Decimal totals balance and lineage exists | Financial invariant |
| G07 | Journal retry and correction | No duplicate; original immutable; correction linked | Immutability |
| G08 | Pending/unknown outcome then retry/query | No false success; eventual authoritative status recorded | Reliability |
| G09 | Candidate evidence adapter mismatch | Oracle detects missing/extra effects and fails closed | Oracle integrity |
| G10 | Artifact tamper/digest mismatch | Bundle invalid; original evidence retained | Evidence integrity |
| G11 | Same suite with unequal durability/security configuration | Comparison ineligible | Fair comparison |
| G12 | One-sample result | Serialization valid but statistical comparison prohibited | Statistics |

Each golden case has a stable ID, version, fixture digest, command sequence, expected outcome ledger, invariant IDs, and expected oracle status. Golden fixtures are contract tests, not performance workloads.

### 32.62.9. Minimal canonical JSON Schema constraints

The implementation schema files must enforce at minimum:
- `$schema` is Draft 2020-12 and each root object has `type: object`, explicit `required`, and `additionalProperties: false` for core structures.
- `schema.id` is one of the contract URNs and `schema.version` is valid semantic version syntax.
- run IDs, command IDs, idempotency keys, fixture IDs and artifact paths have bounded non-empty string lengths and documented character rules.
- amounts match a decimal-string pattern and are validated with currency/scale by semantic validation; JSON Schema alone is not treated as sufficient for arithmetic.
- timestamps use `format: date-time`; units use enumerated vocabularies or namespaced extensions.
- digest strings match the SHA-256 representation and include a canonicalization profile at bundle level.
- enum statuses match §32.62.2; conditional rules enforce that comparison eligibility cannot be `eligible` if correctness or a mandatory gate is not `pass`.
- conditional rules require suite-specific sections only where applicable (for example, offline/sync parameters for B-SYNC and B-END-TO-END).
- cross-file references, digest verification, arithmetic, uniqueness, ordering, and eligibility are semantic validation responsibilities in addition to JSON Schema.

JSON Schema validation and semantic validation are separate gates. Passing JSON Schema does not prove that amounts reconcile, references exist, digests match, commands are idempotent, or a candidate is safe to compare.

### 32.62.10. Smoke and functional acceptance boundary

The first harness increment is accepted only when it can:
1. Validate a valid manifest and reject the G01 invalid variants with stable error codes.
2. Generate G02 fixture twice and reproduce the same digest.
3. Execute or simulate G03–G08 through supported command/evidence adapters, preserving command and attempt identity.
4. Produce an independent `oracle.json` that reports expected/observed values and invariant outcomes.
5. Produce a schema-valid `result.json` and bundle index with verifiable digests.
6. Mark illustrative, incomplete, failed-gate, or statistically insufficient runs as comparison-ineligible.
7. Retain all failed/invalid artifacts and link any rerun without overwriting evidence.
8. Run without direct writes to private tables of another bounded context and without disabling constraints, audit, durability, isolation, or encryption requirements.

At this stage, candidate-specific adapters may be test doubles where real application contracts do not yet exist. Such tests validate the harness contract only and must be labelled `simulated`; they cannot be presented as proof of database behavior.

### 32.62.11. Deliberately unresolved decisions

The following remain open and are not decided by these examples:
- final JSON Schema files and whether all example fields are mandatory in v1;
- currency handling for test-only fixtures and the production currency registry;
- exact neutral evidence export/read adapters and the degree of observability each candidate exposes;
- test harness repository, language, framework, CI runner and artifact storage;
- statistical minimum sample sizes and comparison repetition policy;
- security gate implementation, key management and artifact signing;
- accounting journal production policy, account mapping, tax and statutory rules;
- actual candidate shortlist, server/local technology and deployment topology.

### 32.62.12. Acceptance and next step

The canonical contract design is ready for schema implementation when the schema IDs/versions, required fields, status vocabularies, decimal/unit rules, golden cases G01–G12, oracle calculation rules, and fail-closed comparison gates are reviewed. Next: resolve the schema/contract questions in OPEN_DECISIONS.md §62, then add machine-readable JSON Schema documents and golden fixture/result files as test artifacts. Only after those artifacts validate should the harness technology and repository placement be selected.

No harness has been implemented, no benchmark has been executed, and no database, ORM, accounting policy, SLO, or capacity limit is selected by this proposal.


## 32.63. Schema Decomposition, Semantic Validation, and Evidence-Bundle Integrity (Proposed; 2026-11-25)

**Status:** Contract-level design refinement derived from §32.62. It specifies validation boundaries without selecting a harness language, runtime, repository, database, or ORM. No schemas, validators, fixtures, or tests are claimed to be implemented.

### 32.63.1. Separate structural validation from semantic validation

Validation is a layered pipeline; a pass at one layer is not evidence that a later layer passed.

| Layer | Responsibility | Representative failures |
|---|---|---|
| L0 — package intake | Safe paths, expected artifact set, size/encoding limits, duplicate paths | Path traversal, duplicate artifact name, invalid UTF-8 |
| L1 — structural schema | Per-artifact JSON Schema Draft 2020-12 validation | Missing required property, wrong type, unknown core property |
| L2 — cross-artifact references | Referential integrity across manifest, fixture, commands, outcomes, metrics, oracle, result and index | Unknown fixture ID, orphan outcome, mismatched run ID |
| L3 — canonicalization and integrity | Canonical bytes, digest verification, artifact inventory and root integrity | Digest mismatch, omitted artifact, duplicate path |
| L4 — domain semantics | Identity, state transition, arithmetic, ordering, uniqueness and invariants | Duplicate financial effect, over-allocation, unbalanced journal |
| L5 — evidence gates | Correctness, security, durability, completeness and provenance | Missing mandatory evidence, simulated adapter presented as real |
| L6 — comparison policy | Equivalence of comparison group and statistical sufficiency | Different durability controls, one-sample ranking |

The validator returns a structured report containing validator version, contract versions, run ID when safely readable, per-layer status, stable error codes, artifact path, JSON Pointer or NDJSON line number, and a non-sensitive explanation. It must not echo secrets or full financial/customer payloads in errors.

Malformed or untrusted packages must not influence later validators through executable content, path names, embedded instructions, or unbounded resource consumption. Every artifact is data, never an instruction source.

### 32.63.2. Proposed artifact-to-schema decomposition

The nine §32.62 artifacts are independently versioned contracts.

| Contract | Structural schema responsibility | Semantic validator responsibility |
|---|---|---|
| manifest.json | Run identity, suite/profile, requested workload, candidate declaration, control requirements, schema references | Placeholder resolution, supported suite/profile, comparison-group declaration |
| environment.json | Observed OS/runtime/resource/control facts and capture provenance | Requested-versus-observed drift, required-control verification |
| fixture.json | Generator identity/version, seed, fixture counts, entity references and digest | Deterministic regeneration, uniqueness, fixture bounds and synthetic-data policy |
| commands.ndjson | Command envelope, command ID, attempt ID, idempotency key, payload digest, sequence and timestamp | Stable identity across retries, legal command sequence, no payload mutation under reused idempotency key |
| outcomes.ndjson | Outcome envelope, authoritative status, correlation and observed-effect references | One authoritative terminal outcome per command identity, valid transition and retry resolution |
| metrics.ndjson | Metric name, unit, scope, sample timestamp, value representation and source | Monotonicity where required, sample completeness, aggregation and percentile methodology |
| oracle.json | Oracle version, input digests, expected/observed totals, invariant results and evidence references | Independent recomputation, arithmetic, no reliance on candidate-provided balances as expected truth |
| result.json | Run status, gate statuses, summary metrics, oracle reference and comparison decision | Fail-closed eligibility, consistency with all underlying artifacts and evidence |
| bundle-index.json | Artifact path, media type, byte length, digest, contract ID/version and canonicalization profile | Exact inventory closure, digest verification, no unindexed or duplicate artifact |

Common schema definitions may be reused for identifiers, digests, timestamps, decimal strings, units, artifact references and status enums. Reuse must not obscure each artifact's own required fields or permit an extension to override a core property.

For NDJSON, validate every line independently against its record schema and then run stream-level checks over ordered records. An empty stream is valid only where the owning manifest explicitly permits it.

### 32.63.3. Canonicalization and bundle-index self-reference

The bundle index cannot straightforwardly contain its own final digest: hashing a file that embeds its own digest creates a self-reference. The contract must distinguish:

1. **Artifact digests:** each payload artifact is canonicalized and hashed independently; the index lists these digests and exact byte lengths.
2. **Index digest:** calculated over the canonicalized index payload with its own digest field excluded or held outside that payload.
3. **Bundle root digest:** calculated from a deterministic ordered representation of the index digest plus the listed artifact digests and contract identifiers. It is recorded in detached run metadata or a future signature/envelope, not recursively inside the bytes it hashes.
4. **Signature:** optional signing is a separate future security decision; a digest proves byte identity, not authorship, authorization, or trusted time.

A candidate canonicalization profile is RFC 8785 JSON Canonicalization Scheme for JSON objects, with a separately specified NDJSON rule that canonicalizes each record and appends exactly one LF delimiter. This remains a proposal pending interoperability tests. Money remains decimal strings; producers must not use binary floating-point values for monetary amounts. The canonicalization profile and version must be explicit in every bundle.

### 32.63.4. Cross-artifact identity and referential invariants

Semantic validation must enforce at minimum:

- All artifacts in a bundle refer to the same immutable run ID and compatible contract-version set.
- The manifest identifies the exact fixture digest, suite version, workload profile and requested controls used by the run.
- Every command and outcome has a stable command identity; each attempt has a distinct attempt identity; retries preserve the idempotency key and original payload digest.
- Reuse of an idempotency key with a changed payload digest is a conflict, never a new successful effect.
- Every outcome references an existing command; every observed effect references an authoritative outcome; no orphan or duplicate reference is silently ignored.
- Sequence numbers are unique within their declared stream scope. Ordering comparisons use explicit sequence/causation metadata, not wall-clock timestamps alone.
- Oracle expected values are derived from fixture intent and command semantics. Candidate-observed evidence is a separate input and cannot overwrite expected values.
- Result gate values and comparison eligibility agree with the oracle, evidence completeness, environment controls and sample sufficiency.
- The bundle index accounts for every required artifact exactly once; unknown extra files are rejected or explicitly classified under a versioned extension policy.
- A corrected artifact creates a superseding bundle/run linked to the prior artifact; it never mutates an already published evidence bundle in place.

### 32.63.5. Financial semantic validation boundaries

The benchmark oracle validates generic financial invariants, not a production chart of accounts or statutory policy.

For the allocation golden case:
- Recompute the open-item remaining amount from the fixture and accepted allocation effects.
- A retry with the same command/idempotency identity and payload digest resolves to the original authoritative effect.
- A reused idempotency key with a different payload digest must not create an effect.
- An allocation greater than the remaining amount must be rejected atomically.
- Expected and observed allocated/remaining totals are compared using the declared currency and scale; no implicit rounding tolerance is allowed unless a specific test contract defines one.

For the synthetic journal case:
- Verify debit/credit arithmetic using exact decimal arithmetic and declared currency/scale.
- Verify required source lineage and immutable correction linkage.
- Do not infer account meaning, revenue recognition, tax treatment, or production posting policy from synthetic account labels.

The oracle implementation should be independently testable against hand-calculated golden outputs and mutation cases. Candidate adapters may export observed facts, but must not supply the oracle's expected ledger or decide their own correctness status.

### 32.63.6. Fail-closed result and comparison decision table

| Condition | Run classification | Comparison |
|---|---|---|
| Structural schema invalid | invalid | ineligible |
| Required artifact missing or digest mismatch | invalid | ineligible |
| Financial correctness invariant fails | failed | ineligible |
| Mandatory security/durability gate fails | failed | ineligible |
| Required evidence unavailable or outcome unresolved | inconclusive | ineligible |
| Contract and correctness pass but statistical evidence is insufficient | completed or inconclusive as defined by run policy | descriptive_only |
| All mandatory gates pass, evidence is complete, and comparison-group equivalence holds | completed | eligible, subject to approved statistical policy |

completed describes execution lifecycle only. It is never synonymous with correctness, safety, or benchmark comparability. No result may be upgraded to eligible by a caller-provided flag without recomputing all required gates.

### 32.63.7. Versioning and compatibility proposal

- Version each artifact contract independently using semantic versioning.
- A patch release may clarify descriptions or fix schema defects without changing accepted instance semantics.
- A minor release may add optional, namespaced extension capabilities only when older validators can safely ignore them; unknown core properties remain rejected.
- A major release is required for incompatible required-field, type, enum, identity, arithmetic, digest or eligibility changes.
- A bundle declares the exact version of every contract it contains; no implicit latest-version resolution is allowed for archived evidence.
- Validators retain support for a documented compatibility window and report unsupported versions as invalid or inconclusive, never silently coerce.
- Golden fixtures are pinned to contract and oracle versions. Updating an expected output requires a reviewed, linked fixture revision with an explicit reason; it must not rewrite prior evidence.

These rules are a proposed compatibility policy and require contract-owner review before implementation.

### 32.63.8. Negative and mutation-test expansion

In addition to G01–G12, the validator design should include:

| ID | Mutation | Required result |
|---|---|---|
| V01 | Bundle index omits a required artifact | Invalid bundle |
| V02 | Artifact bytes change after digest calculation | Integrity failure |
| V03 | Index attempts to include a recursively defined self-digest | Schema/policy rejection |
| V04 | Command retry changes payload under same idempotency key | Conflict; no second effect |
| V05 | Outcome references unknown command or duplicate terminal effect | Semantic failure |
| V06 | Result claims eligible while oracle is failed/not-run | Eligibility forced to ineligible |
| V07 | Candidate environment does not satisfy required durability/security controls | Comparison ineligible |
| V08 | Unknown core property or unsupported contract version | Structural/version failure |
| V09 | NDJSON contains malformed line, duplicate sequence or invalid ordering | Stream validation failure |
| V10 | Oracle expected totals are copied from candidate observed totals | Oracle-independence failure |
| V11 | Monetary value is JSON number or currency/scale is inconsistent | Structural/semantic failure |
| V12 | A corrected bundle overwrites or loses the original evidence link | Immutability/provenance failure |

### 32.63.9. Repository and implementation boundary

The documentation repository can define and review language-neutral contracts without becoming the benchmark runtime repository. The repository-location question in OPEN_DECISIONS.md §62 remains open.

Before creating committed schema/fixture files, decide whether this repository owns only product/architecture contracts and publishes versioned contract references; also owns canonical schema and golden-artifact source files; or whether a separate benchmark-contract repository owns those artifacts with this repository retaining the normative architecture specification.

Do not duplicate normative schemas across repositories. If schemas are mirrored for release packaging, one location must be authoritative and the mirror must be mechanically verified. No harness language, CI runner, database candidate or ORM is selected here.

### 32.63.10. Acceptance criteria and next step

This design increment is ready for review when:
1. Structural versus semantic validation responsibilities are unambiguous.
2. All nine artifacts have a defined schema/validator boundary.
3. Bundle-index and root-digest construction avoid self-reference.
4. Command, attempt, idempotency and outcome identities are checked across streams.
5. The oracle independently recomputes financial expected effects.
6. Result eligibility is derived from mandatory gates and cannot be asserted by the candidate.
7. Contract compatibility and golden-fixture revision rules preserve historical evidence.
8. Negative mutations V01–V12 have deterministic expected outcomes.

Next: resolve the §62/§63 contract-owner and repository-authority questions, then create actual Draft 2020-12 schema files and a language-neutral golden bundle in the approved authoritative location. Harness language/framework and database candidates remain later, separate decisions.

No schema files, validator, harness, test suite, benchmark run, database, ORM, production journal policy, tax treatment, SLO, hardware profile or capacity limit is implemented or selected by this section.

## 32.64. Canonical Artifact Field Contracts and Cross-File Identity Model (Proposed; 2026-11-25)

**Status:** Location-neutral field-level contract proposal following §32.62–§32.63. It makes the nine benchmark artifacts sufficiently explicit for subsequent JSON Schema drafting. It does not select a repository, harness, runtime, database, ORM, production accounting policy, or statutory treatment. No executable schema or validator is implemented.

### 32.64.1. Shared envelope and identity vocabulary

All JSON artifacts use an explicit contract identifier and semantic version. The common envelope is:

| Field | Requirement | Contract |
|---|---|---|
| schema_id | Required; stable URN identifying this artifact contract | Exact known URN; no implicit alias |
| schema_version | Required; semantic version string | Exact version pinned by the bundle |
| run_id | Required for run-scoped artifacts | Opaque immutable ID shared by the bundle |
| created_at | Required where artifact creation time is meaningful | RFC 3339 UTC wall-clock timestamp |
| producer | Required provenance object | Component name and version; no secrets |
| extensions | Optional namespaced object | Cannot redefine or override core fields |

Identity meanings are deliberately distinct:
- run_id identifies one benchmark execution and its immutable evidence lineage.
- command_id identifies one logical requested operation and remains stable across retries.
- attempt_id identifies one transport/execution attempt and is unique per attempt.
- idempotency_key identifies the logical effect-deduplication scope and is scoped by tenant/account plus operation namespace where applicable.
- effect_id identifies one authoritative state-changing effect, not an attempted request.
- correlation_id links distributed observations and is not a substitute for any identity above.
- artifact_id identifies one immutable artifact payload; path is a storage locator, not identity.

An idempotency key must be bound to a canonical request/payload digest and the documented scope. Same key plus same digest resolves to the same logical result; same key plus different digest is a conflict. Key retention must cover the declared retry/recovery horizon. The precise retention duration remains workload and policy dependent.

### 32.64.2. manifest.json — requested run contract

| Field | Requirement | Validation |
|---|---|---|
| schema_id, schema_version, run_id | Required | Exact contract and immutable identity |
| suite_id, suite_version | Required | Known, pinned suite version |
| workload_profile_id, workload_profile_version | Required | W1/W2/W3 or later approved profile; version pinned |
| candidate | Required | Candidate name/version and adapter identity; no unsupported capability claims |
| comparison_group_id | Conditional | Required only when comparison is requested |
| fixture_ref | Required | Artifact ID/path plus expected digest and fixture contract version |
| requested_controls | Required | Explicit durability, isolation, encryption, audit and recovery controls; unsupported is not silently false |
| requested_metrics | Required | Metric IDs, units, scopes, aggregation definitions and sampling policy |
| execution_limits | Required | Time, resource, record and concurrency bounds with units |
| seed | Required for deterministic generated fixtures | Integer or opaque deterministic seed representation |
| placeholders | Required object, may be empty | Any unresolved placeholder blocks execution eligibility |
| comparison_requested | Required boolean | Does not itself establish eligibility |

Candidate database/ORM identifiers may be recorded only as observed/requested experiment dimensions. Their presence does not mean selection or approval. The manifest is frozen before execution; any change creates a new run manifest and run_id.

### 32.64.3. environment.json — observed execution environment

Required groups: host/runtime identity; CPU and memory facts; storage/device facts; OS/kernel; runtime and dependency versions; process/container limits; database and driver identity when applicable; configuration fingerprints; durability/isolation/encryption/audit control observations; clock source and synchronization quality; capture provenance.

Every control observation uses an explicit tri-state or richer evidence status: verified, failed, unsupported, not_configured, not_observed, or not_applicable. A missing observation is not equivalent to verified. Secret values, credentials, private host identifiers and raw environment dumps must not be included; use approved redacted values or keyed fingerprints where comparison requires stable equality.

### 32.64.4. fixture.json — deterministic synthetic data contract

Required fields: fixture_id, fixture_version, generator_id/version, seed, created_at, dataset_profile, entity_counts, logical_size, referenced_currency_scales, fixture_digest and synthetic_data_declaration. Each count/size has a unit and deterministic definition.

Fixture regeneration must produce the same logical dataset digest for the same generator version, seed, profile and declared canonicalization version. A changed generator or fixture profile creates a new fixture version. Fixtures must contain synthetic identities and test-only data; production personal or financial data is prohibited. Currency identifiers and scales used by a fixture are declared explicitly; test-only currency codes such as XTS cannot enter production adapters.

### 32.64.5. commands.ndjson — logical command and attempt stream

Every record includes schema envelope, run_id, stream_sequence, command_id, attempt_id, idempotency_scope, idempotency_key, payload_digest, operation_type, requested_at, attempt_number and causation/correlation references where applicable.

Rules:
1. command_id is stable across retries; attempt_id is new for each attempt.
2. attempt_number is positive and monotonically increasing for a command; stream_sequence is unique and strictly ordered within the stream.
3. Retry payload digest and idempotency key must match the original logical command. A deliberate changed request is a new command, not a retry.
4. A timeout or lost response is not an accepted/rejected outcome; it creates an unresolved attempt that must be reconciled.
5. Sensitive payloads are represented by redacted/minimal test data plus digest; a digest alone is not a substitute for retaining the safe fixture and reproducible command definition.

### 32.64.6. outcomes.ndjson — authoritative outcome and effect stream

Every record includes schema envelope, run_id, outcome_id, command_id, attempt_id, outcome_status, observed_at, authoritative_source, correlation_id, and zero or more effect references.

outcome_status uses the §32.62 vocabulary: accepted, rejected, pending, conflict, unknown_outcome. Terminality is determined by the operation contract, not inferred from the status string alone. An accepted command may produce one or more explicitly enumerated effects; retries may report the same effect_id but must not create a duplicate effect. A rejected or conflict outcome must not report a committed financial effect unless the operation contract explicitly describes a separate compensating/diagnostic effect.

Where an outcome is unknown, the result remains unresolved until an authoritative query/retry protocol determines whether the original effect occurred. The benchmark must never convert absence of a response into evidence of failure or success.

### 32.64.7. metrics.ndjson — typed observation contract

Every metric record includes schema envelope, run_id, metric_id, metric_definition_version, observation_scope, value, unit, observed_at, monotonic_elapsed_ns where applicable, sample_sequence, source_component and optional operation/correlation reference.

Metric values use a declared representation: integer, decimal string, boolean or bounded categorical value. Monetary metrics additionally require currency and scale. Latency distributions must retain enough sample or histogram evidence to reproduce the declared percentile calculation; a lone p95/p99 label without its method and sample population is invalid. Counters, gauges, rates and histograms must not be mixed under one metric definition. Missing samples are explicit and cannot be silently treated as zero.

### 32.64.8. oracle.json — independent correctness evaluation

Required fields: oracle_id/version, run_id, fixture_ref/digest, command_stream_ref/digest, outcome_stream_ref/digest, oracle_input_digest, calculation_method/version, invariant_results, expected_totals, observed_totals, discrepancy_summary and evaluated_at.

Expected values are computed solely from fixture facts and the specified logical command semantics. Observed values are extracted independently from candidate evidence through a neutral adapter. The oracle records both, their provenance, and the comparison result. Candidate-produced expected balances, candidate-provided pass flags, or a result file's own eligibility declaration are not trusted inputs.

Financial totals are keyed by currency, scale and invariant; amounts are exact decimal strings. Mixed currencies cannot be summed without an explicitly specified conversion test. Rounding rules are explicit per invariant; no global epsilon or floating-point tolerance is allowed.

### 32.64.9. result.json — derived run conclusion

Required fields: schema envelope, run_id, manifest_ref/digest, bundle_index_ref where finalized, execution_status, correctness_status, security_status, durability_status, evidence_status, comparison_status, oracle_ref/digest, validator_versions, started_at, completed_at where known, and failure/inconclusive reasons.

execution_status, correctness, security, durability and comparison retain the separate vocabularies defined in §32.62. result.json is a derived conclusion, not an authority that can override source artifacts. The validator recomputes all gates and rejects contradictions. A run may be completed while correctness fails; it may be correct yet descriptive_only because statistical evidence is insufficient.

### 32.64.10. bundle-index.json — closed artifact inventory

Each artifact entry includes artifact_id, relative_path, media_type, schema_id/version, byte_length, digest_algorithm, digest, canonicalization_profile/version and required/optional classification. Paths are relative, normalized, unique and must not escape the bundle root. Duplicate artifact IDs or paths are invalid.

The index declares the required artifact set for its bundle profile and lists all included artifacts exactly once. Detached index/root digest construction follows §32.63.3. The index itself is not included as a recursively hashed payload entry. Optional signatures and trusted timestamping remain separate, undecided security controls.

### 32.64.11. Cross-file consistency matrix

| Check | Authoritative inputs | Required invariant |
|---|---|---|
| Run identity | All run-scoped artifacts | One run_id throughout |
| Contract versions | Manifest and artifact envelopes | Exact versions declared; no implicit latest |
| Fixture identity | Manifest, fixture, oracle | Fixture ID/version/digest agree |
| Command lineage | Commands, outcomes | Every outcome references an existing command and attempt |
| Retry identity | Commands, outcomes | Stable command/idempotency identity; distinct attempts |
| Effect uniqueness | Outcomes and observed state | No duplicate authoritative effect for one idempotent operation |
| Oracle provenance | Fixture, commands, outcomes, oracle | Expected values independent of candidate observed values |
| Metric definition | Manifest, metrics | Every measured metric was requested or explicitly declared as diagnostic |
| Environment controls | Manifest, environment, result | Requested controls compared with verified observed evidence |
| Result gates | Oracle, environment, bundle index, result | Derived statuses consistent; fail closed |
| Inventory integrity | Bundle index and actual files | Exact path/length/digest closure |

### 32.64.12. Contract freeze gate and next step

Before machine-readable schemas are authored, contract owners must approve: field names and requiredness; ID scope and retention; operation/outcome terminality; metric representation and percentile evidence; canonicalization profile; environment redaction; oracle evidence extraction; result derivation; and bundle profile required-artifact sets.

The next step is a reviewable schema crosswalk: every field above mapped to JSON type, required/conditional status, enum/range/pattern, cross-field rule, semantic validator and golden mutation. Only after that crosswalk and repository authority are approved should schema files and golden bundles be committed. This is still contract design; no executable artifact or benchmark result is claimed.


## 32.65. Schema Crosswalk and Contract Freeze Review (Proposed; 2026-11-25)

**Status:** Field-level crosswalk proposal derived from §32.64. It maps all nine artifacts to language-neutral structural and semantic constraints and identifies golden-test coverage. It does not approve JSON Schema files, a validator, a harness, a repository location, a database/ORM, production accounting policy, tax treatment, SLO, or capacity limits.

### 32.65.1. Crosswalk conventions and shared primitives

The following are proposed canonical primitives. They are deliberately stricter than generic JSON types; a future Draft 2020-12 schema may enforce the structural subset, while stream, reference, arithmetic, digest and lifecycle rules remain semantic validation.

| Primitive | JSON representation and proposed constraint | Required semantic checks | Coverage |
|---|---|---|---|
| Contract envelope | `schema_id`: string matching an exact registered URN; `schema_version`: string matching SemVer; `run_id`: non-empty opaque string, 1–128 chars; `producer`: object with `component` and `version`; `created_at`: RFC 3339 UTC timestamp where applicable; `extensions`: optional object keyed by reverse-DNS or registered namespace | Exact contract registry lookup; version pinning; no extension may shadow core keys; producer provenance is non-secret | G01, V08 |
| IDs and references | IDs are strings, 1–128 chars, restricted to documented ASCII identifier alphabet; references are objects containing `artifact_id`, `relative_path`, `schema_id`, `schema_version`, and `digest` as applicable | Scope-specific uniqueness; target existence; exact identity/version/digest match; path is not identity | V01, V05, V08 |
| Digest | Lowercase 64-hex-character SHA-256 string plus explicit algorithm and canonicalization profile/version | Recompute over canonical bytes; reject unsupported profiles; never treat digest as signature or trusted timestamp | G10, V02, V03 |
| Timestamp | String, RFC 3339 date-time; UTC `Z` form for canonical interchange | Parse strictly; distinguish wall-clock from monotonic elapsed time; timestamps do not establish total causal ordering | V09 |
| Decimal amount | String matching `^-?(0|[1-9][0-9]*)(\\.[0-9]+)?$`; no exponent, separators, NaN or JSON number | Currency/scale compatibility; exact decimal arithmetic; declared rounding only; no implicit epsilon | G05–G07, V11 |
| Enumerated vocabulary | String from a versioned closed enum; extension values require a namespaced extension field, not an unknown core enum | Vocabulary version pinned; unknown core values fail closed | G01, V08 |
| Unit and scope | Explicit string IDs from versioned unit/scope registries | Dimensional compatibility; do not aggregate unlike units/scopes | G12 |

Common envelope presence is artifact-specific: every artifact/NDJSON record requires `schema_id`, `schema_version`, and `run_id`; `producer` is required for generated evidence; `created_at` is required for JSON artifacts where creation time is meaningful; record-level timestamps remain separately named. `extensions` is optional. No generic envelope may force a timestamp that has no semantic meaning.

### 32.65.2. Artifact field crosswalk

The tables below define the proposed v1 shape. “R” means required; “C” means conditionally required; “O” means optional. Conditionality must be expressed with schema conditionals where practical and repeated in semantic validation so that schema limitations cannot weaken the contract.

#### A. `manifest.json`

| Field | Type / cardinality | Requiredness and constraint | Semantic rule / coverage |
|---|---|---|---|
| Envelope | Object | R; shared envelope | One immutable run; exact suite contract; G01, V08 |
| `suite_id`, `suite_version` | String, SemVer | R; registered suite and pinned version | Suite/profile compatibility; G01 |
| `workload_profile_id`, `workload_profile_version` | String, SemVer | R; W1/W2/W3 or later registered profile | Profile-specific required parameters; G01 |
| `candidate` | Object: `candidate_id`, `candidate_version`, `adapter_id`, `adapter_version` | R; all non-empty, pinned | Describes experiment target only; no capability inferred from labels; G11 |
| `comparison_requested` | Boolean | R | Request flag only; never eligibility; G11–G12 |
| `comparison_group_id` | String | C iff comparison_requested=true | Same group must satisfy §32.63 equivalence rules; G11 |
| `fixture_ref` | Reference object | R; fixture artifact ID/path/schema version/digest | Must resolve to exactly one fixture; V01 |
| `requested_controls` | Non-empty array of control objects | R; each has control_id, required=true/false and expected configuration/value | Every requested control reconciled to environment evidence; unsupported or missing is not verified; V07 |
| `requested_metrics` | Non-empty array of metric-definition refs | R; metric ID/version, unit, scope, aggregation and sampling policy | Every non-diagnostic metric record must be declared; no unit/scope drift |
| `execution_limits` | Object | R; positive bounded duration, resource, record and concurrency limits with units | Reject missing units, zero/negative limits and observed overrun; G01 |
| `seed` | Integer or bounded string | C when fixture generation is deterministic/generated | Same generator/profile/seed/canonicalization must reproduce fixture digest; G02 |
| `placeholders` | Object, may be empty | R | Any unresolved placeholder blocks execution and comparison eligibility; G01 |

#### B. `environment.json`

| Field | Type / cardinality | Requiredness and constraint | Semantic rule / coverage |
|---|---|---|---|
| Envelope | Object | R | Run ID and producer provenance agree with bundle |
| `host`, `os`, `runtime`, `dependencies` | Objects with stable names and versions | R; unknown values explicit, not omitted | Distinguish requested from observed; compatibility/equivalence checks |
| `resources` | Object: CPU, memory, process/container limits | R; numeric values with units and observation method | Positive values; compare like-for-like resource envelopes; G11 |
| `storage` | Object: device/media facts, capacity and relevant mount/volume characteristics | R when persistence benchmark; otherwise explicit not_applicable | Evidence supports the actual candidate storage path, not host-only assumptions |
| `database` | Object or explicit not_applicable status | C when candidate uses a database | Engine/server/driver/version and connection topology are observations, not approvals |
| `configuration_fingerprints` | Array of named algorithm/value pairs | R; values redacted or keyed fingerprints | Stable comparison only; never expose raw secrets |
| `control_observations` | Array of control_id/status/evidence_ref/observed_value | R; status enum: verified, failed, unsupported, not_configured, not_observed, not_applicable | Required control must be verified; missing evidence cannot pass; V07 |
| `clock` | Object: source, sync status/quality, capture time | R | Wall-clock quality is not monotonic timing evidence |
| `capture_provenance` | Object: collector/version/time | R | Collector identity and completeness; secrets/private host identifiers excluded |

#### C. `fixture.json`

| Field | Type / cardinality | Requiredness and constraint | Semantic rule / coverage |
|---|---|---|---|
| Envelope | Object | R | Fixture belongs to the declared run/fixture contract |
| `fixture_id`, `fixture_version` | String, SemVer | R | Immutable identity; changed content requires new version or explicit revision policy |
| `generator_id`, `generator_version` | String, SemVer | R | Generator version pinned; G02 |
| `seed` | Integer or bounded string | R for generated fixture | Must equal manifest seed where declared; G02 |
| `dataset_profile` | Object with profile ID/version and parameters | R | Profile recognized and within approved bounds |
| `entity_counts` | Array of entity_type/count/unit | R; count integer >=0 | Counts reconcile to actual fixture inventory |
| `logical_size` | Object with value/unit/measurement method | R | Same definition across candidates; no byte/count ambiguity |
| `referenced_currency_scales` | Array of currency/scale pairs | R; scale integer >=0 | All monetary fixture facts use declared scale; XTS test-only; V11 |
| `fixture_digest` | Digest object | R | Recompute from canonical logical fixture, not mutable file metadata; G02, V02 |
| `synthetic_data_declaration` | Object with synthetic_only=true and provenance | R | Reject production personal/financial data and unapproved identifiers |

#### D. `commands.ndjson`

Each line is one command-attempt record; the stream itself has no separate JSON root. A record is UTF-8 JSON followed by exactly one LF under the proposed canonical NDJSON profile.

| Field | Type / cardinality | Requiredness and constraint | Semantic rule / coverage |
|---|---|---|---|
| Envelope | Object | R per line | Same run ID; command contract version pinned |
| `stream_sequence` | Positive integer | R | Unique and strictly increasing within stream; V09 |
| `command_id` | String ID | R | Stable across retries of one logical command |
| `attempt_id` | String ID | R | Globally unique within run; new for each attempt |
| `idempotency_scope` | Object: tenant/account scope + operation namespace | R | Exact scope stable across retry; no cross-tenant collision |
| `idempotency_key` | String, bounded | R | Stable across retry and retained through recovery horizon |
| `payload_digest` | Digest object | R | Same key/scope requires same digest; changed digest is conflict; G04, V04 |
| `operation_type` | Registered string | R | Operation-specific required payload semantics and terminality |
| `requested_at` | Timestamp | R | Wall-clock event timestamp; not ordering authority |
| `attempt_number` | Positive integer | R | Starts at 1 and increases by 1 per command; unique attempt mapping |
| `causation_ref`, `correlation_id` | Reference/string | O/C | Required when command is causally derived or cross-component correlation is asserted |
| `safe_payload_ref` | Reference object | C when payload reconstruction is needed | Must resolve to synthetic, redacted replay-safe input; digest alone is insufficient |

#### E. `outcomes.ndjson`

| Field | Type / cardinality | Requiredness and constraint | Semantic rule / coverage |
|---|---|---|---|
| Envelope | Object | R per line | Same run ID |
| `outcome_id` | String ID | R | Unique outcome record identity |
| `command_id`, `attempt_id` | String IDs | R | Must resolve to known command and attempt; V05 |
| `outcome_status` | Enum string | R: accepted, rejected, pending, conflict, unknown_outcome | Terminality is operation-specific; G08 |
| `observed_at` | Timestamp | R | Record observation time, not causal order |
| `authoritative_source` | Object: component, version, authority class | R | Must be an allowed authoritative evidence source; simulated sources labelled simulated |
| `correlation_id` | String | R per §32.64; non-empty | Cross-record correlation only; not command/effect identity |
| `effects` | Array of effect refs, may be empty | R; zero or more | Effect ID unique per authoritative effect; retry may reference same effect, not duplicate it; G03, V05 |
| `resolution_ref` | Reference object | C for unknown/pending outcomes after resolution | Must point to authoritative query/recovery evidence; unresolved blocks correctness/eligibility; G08 |

#### F. `metrics.ndjson`

| Field | Type / cardinality | Requiredness and constraint | Semantic rule / coverage |
|---|---|---|---|
| Envelope | Object | R per line | Same run ID |
| `metric_id`, `metric_definition_version` | String, SemVer | R | Must resolve to requested or explicitly diagnostic definition |
| `observation_scope` | Object: candidate/run/operation/resource scope | R | Scope stable and explicit; do not aggregate incompatible scopes |
| `value` | Typed tagged union | R: integer, decimal-string, boolean or bounded category | JSON numbers only for exact bounded integers; no float monetary values; V11 |
| `unit` | Registered string | R | Unit dimension must match metric definition |
| `observed_at` | Timestamp | R | Wall-clock observation timestamp |
| `monotonic_elapsed_ns` | Non-negative integer | C for elapsed/latency measurements | Monotonic source; no negative duration |
| `sample_sequence` | Non-negative integer | R for sampled series | Unique/ordered within metric+scope; V09 |
| `source_component` | Object: name/version | R | Provenance of measurement |
| `operation_ref`, `correlation_ref` | Reference/string | O | Must resolve when present |
| `currency`, `scale` | String + integer | C for monetary metrics | Both required together; exact decimal scale; V11 |
| `distribution_evidence` | Raw sample ref or histogram object | C for percentile/distribution claims | Method, population, buckets/counts and quantile algorithm reproducible; G12 |
| `missing_reason` | Enum/string | C when a sample is absent | Missing is not zero; report denominator/sample completeness |

#### G. `oracle.json`

| Field | Type / cardinality | Requiredness and constraint | Semantic rule / coverage |
|---|---|---|---|
| `oracle_id`, `oracle_version` | String, SemVer | R | Independent oracle implementation/version pinned |
| `run_id` | String ID | R | Matches all run artifacts |
| `fixture_ref`, `command_stream_ref`, `outcome_stream_ref` | Reference objects | R | Exact IDs/digests of inputs; V01/V02 |
| `oracle_input_digest` | Digest object | R | Recomputed from declared logical inputs |
| `calculation_method`, `calculation_version` | String + SemVer | R | Deterministic and independently testable |
| `invariant_results` | Non-empty array | R; each has invariant_id, status, expected, observed and evidence refs | Oracle recomputes; candidate pass flags ignored; G03–G07, V10 |
| `expected_totals`, `observed_totals` | Arrays of currency/scale/invariant/decimal amount | R; may be empty only when suite declares no financial assertions | Expected values from fixture+command semantics only; observed from neutral evidence adapter |
| `discrepancy_summary` | Object with counts and bounded descriptions | R | Reconcile counts to invariant_results; redact payloads |
| `evaluated_at` | Timestamp | R | Oracle evaluation time |
| `observed_evidence_provenance` | Object with adapter/version/source refs | R when observed totals exist | Neutral adapter evidence is independently attributable |

#### H. `result.json`

| Field | Type / cardinality | Requiredness and constraint | Semantic rule / coverage |
|---|---|---|---|
| Envelope | Object | R | Same run ID; derived artifact only |
| `manifest_ref`, `manifest_digest` | Reference + digest | R | Exact frozen manifest; V02 |
| `bundle_index_ref` | Reference | C until bundle finalization; R in finalized bundle | No self-referential digest; V03 |
| `execution_status` | Enum | R; §32.62 execution vocabulary | Execution lifecycle only |
| `correctness_status` | Enum | R; pass/failed/not_run/inconclusive vocabulary pinned to schema version | Recomputed from oracle; G03–G08 |
| `security_status`, `durability_status`, `evidence_status` | Enum | R each | Mandatory gate failure/unavailability cannot pass; V06/V07 |
| `comparison_status` | Enum | R; eligible/ineligible/descriptive_only plus declared reason | Recomputed; caller cannot self-assert eligible; G11/G12, V06 |
| `oracle_ref`, `oracle_digest` | Reference + digest | R when correctness evaluated; otherwise explicit not_run reason | Must match actual oracle artifact |
| `validator_versions` | Non-empty array of component/version | R | Reproducible validator provenance |
| `started_at`, `completed_at` | Timestamps | started R; completed C until known | completed >= started; no fabricated completion time |
| `failure_reasons`, `inconclusive_reasons` | Arrays of stable code + safe message | R; may be empty | Must agree with gate statuses; no secret/payload echo |

#### I. `bundle-index.json`

| Field | Type / cardinality | Requiredness and constraint | Semantic rule / coverage |
|---|---|---|---|
| Envelope / bundle profile | Object + profile ID/version | R | Profile declares required artifact set |
| `artifacts` | Non-empty array | R | Each included artifact listed exactly once |
| `artifact_id` | String ID | R per entry | Unique within bundle; immutable artifact identity |
| `relative_path` | Relative normalized path string | R | No absolute path, traversal, symlink escape or duplicate normalized path; L0/V01 |
| `media_type` | Registered media type | R | Must match actual bytes/format |
| `schema_id`, `schema_version` | String + SemVer | R | Exact schema contract; no implicit latest |
| `byte_length` | Non-negative integer | R | Equals actual payload byte length |
| `digest_algorithm`, `digest` | Enum + digest string | R | Supported algorithm and exact recomputed digest; G10/V02 |
| `canonicalization_profile`, `canonicalization_version` | String + SemVer | R for canonicalized JSON/NDJSON | Exact profile applied before hashing; V03 |
| `classification` | Enum required/optional | R | Required set exactly satisfied; no unclassified extras |
| `index_digest`, `bundle_root_digest` | Detached digest metadata | C in detached metadata/signature envelope | No recursive self-hash; §32.63.3/V03 |

### 32.65.3. Cross-field and stream-level rules

1. Every run-scoped artifact and NDJSON record has the same `run_id`; each contract version is explicitly pinned by the manifest or bundle profile.
2. The manifest is immutable before execution. Any change to workload, controls, fixture reference, seed, candidate declaration or limits creates a new run ID.
3. The fixture reference, fixture digest, manifest seed/profile and regenerated logical fixture must agree.
4. Command identity is logical-operation identity; attempt identity is transport/execution identity. Retry preserves command ID, scope, idempotency key and payload digest while allocating a new attempt ID and increasing attempt_number.
5. Each outcome resolves to a command+attempt. Multiple attempts may lead to one authoritative effect. Pending/unknown is not terminal unless the operation contract says so and authoritative evidence resolves it.
6. A reused idempotency scope/key with a different payload digest is a conflict. A conflict/rejection cannot silently claim the original requested financial effect committed.
7. Metric definitions, units, scopes and sampling policy must match manifest declarations. Distribution claims require reproducible population and quantile method.
8. Monetary values are decimal strings plus currency and scale. Mixed currencies are partitioned unless a named conversion test explicitly supplies rate, source, timestamp and rounding semantics.
9. Oracle expected values are derived only from fixture and logical command semantics. Observed values come from candidate-neutral evidence extraction. No candidate-derived expected balance or pass flag is accepted.
10. Result statuses are recomputed from source artifacts. Execution completion is not correctness; correctness is not security/durability; passing gates is not statistical comparability.
11. Bundle inventory closure is exact. Required artifacts appear once; duplicate IDs/paths, unsafe paths, unindexed files and digest/length mismatches fail intake.
12. A correction produces a new immutable bundle/run linked to the prior one; published evidence is never overwritten.

### 32.65.4. Golden-case and mutation coverage crosswalk

| Cases | Primary fields/rules | Expected gate |
|---|---|---|
| G01 | Manifest envelope, required fields, unknown core property, limits/placeholders | Structural invalidity or execution-ineligible |
| G02 | Fixture generator/version/seed/profile/counts/digest | Same logical digest on deterministic regeneration |
| G03–G05 | Command/outcome identities, allocation effects, idempotency, exact amounts | One effect; changed payload conflict; over-allocation atomically rejected |
| G06–G07 | Oracle decimal totals, synthetic journal lineage, correction linkage | Exact balance and immutable lineage; no production policy inference |
| G08 | Pending/unknown outcome and resolution references | Remains unresolved/inconclusive until authoritative resolution |
| G09 | Neutral adapter and observed-evidence provenance | Candidate evidence cannot dictate expected values/status |
| G10 | Bundle artifact digest, byte length and index closure | Tamper rejected; evidence retained |
| G11 | Environment controls and comparison group | Unequal security/durability configuration is comparison-ineligible |
| G12 | Metric samples/distribution evidence | Single sample descriptive only; no statistical ranking |
| V01–V03 | Inventory closure, digest integrity, detached root digest | Invalid/integrity failure |
| V04–V06 | Retry payload, outcome lineage, derived result status | Conflict or fail-closed eligibility |
| V07–V09 | Environment controls, contract version, NDJSON ordering | Comparison ineligible or structural/stream failure |
| V10–V12 | Oracle independence, decimal/currency scale, immutable supersession | Oracle/semantic/integrity failure |

### 32.65.5. Versioning and compatibility crosswalk

1. Each artifact schema has an independent immutable `schema_id` and SemVer version. A bundle pins the exact version for every artifact; archived evidence is never interpreted through an implicit “latest” schema.
2. Patch versions may correct schema metadata/descriptions or implementation defects only when accepted instance semantics remain unchanged.
3. Minor versions may add optional fields only when the extension/compatibility policy guarantees older readers can safely ignore them. Unknown core fields remain rejected under the pinned contract.
4. Major versions are required for changed requiredness, type, enum, identity scope, decimal semantics, digest/canonicalization, lifecycle terminality or eligibility behavior.
5. A validator must report the exact supported/unsupported contract versions. It must not silently coerce, drop or reinterpret unknown core data.
6. Golden fixtures and expected outputs are pinned to schema, generator and oracle versions. A revised expected result requires a new reviewed fixture revision with a reason and supersession link; prior evidence remains immutable.
7. Compatibility windows and validator support duration are not numerically fixed here; they require contract-owner approval based on retention and reproducibility needs.

### 32.65.6. Draft 2020-12 readiness and freeze blockers

**Assessment:** the field inventory is now sufficiently explicit to begin a machine-readable Draft 2020-12 schema draft as a non-authoritative review artifact, but it is **not ready for contract freeze or authoritative schema implementation**. The blockers are:

- Exact status vocabularies referenced from §32.62 must be consolidated into one versioned registry, including execution, correctness, security, durability, evidence and comparison states.
- Several object shapes need final closure: candidate, controls, metric definitions, resource facts, authoritative source, effect reference, typed metric union, invariant result, failure reason and detached bundle digest envelope.
- Identifier alphabet/URN namespace, maximum lengths, timestamp canonicalization and decimal scale/maximum precision need owner approval.
- The conditional rule for `bundle_index_ref` and the exact finalized bundle profile need resolution to avoid circular artifact dependencies.
- `correlation_id` requiredness in outcomes must be reconciled with §32.64's “required” statement and optional cross-reference semantics; recommend required field with explicit nullable/not_applicable representation only if the stream contract needs it, otherwise make it optional consistently.
- The environment evidence catalogue must distinguish facts that are mandatory for every persistence candidate from facts that are conditional on database, container or local/offline mode.
- Percentile evidence representation and sample retention must be fixed before any p95/p99 metric can be compared.
- Canonicalization profile and NDJSON byte rules remain proposals pending cross-language interoperability tests.

Accordingly, Draft 2020-12 can represent most structural requirements using `$defs`, `$ref`, `oneOf`, `if/then/else`, `pattern`, `format`, `minItems`, `uniqueItems` and closed core objects. It cannot by itself prove stream ordering, referential integrity, digest correctness, exact decimal arithmetic, idempotency, oracle independence or comparison fairness; those remain semantic gates L0/L2–L6 from §32.63.

### 32.65.7. Repository authority options and recommendation (not decided)

| Option | Advantages | Risks / cost |
|---|---|---|
| A. Keep normative schemas and golden fixtures in `accounting` | One owner with the product architecture; simpler review and version alignment; appropriate while benchmark contracts are accounting-specific | Repository may accumulate test-contract artifacts; future reuse by other products needs extraction discipline |
| B. Create a dedicated benchmark-contract repository | Clear reusable contract package; independent release/version lifecycle; cleaner separation from product code | Premature extra repository and governance; cross-repo change coordination; risk of duplicating normative definitions |
| C. Keep architecture here and place schemas/fixtures in a separate implementation/harness repository | Documentation stays focused; implementation repo owns executable validation | Authority can become ambiguous; architecture/schema drift unless one repository is explicitly canonical |

**Recommendation for discussion:** defer a new repository. Treat `accounting` as the normative documentation authority during contract review, but do not yet designate it as the permanent owner of executable schemas or golden fixtures. If reuse by inventory or other products becomes a concrete requirement, extract a versioned contract package with a one-way canonical ownership rule rather than copying schemas. This recommendation is reversible and is not a repository decision.

### 32.65.8. Contract-freeze exit criteria and next step

Contract freeze requires: (a) every field and conditional rule reviewed; (b) status/ID/unit/digest vocabularies registered; (c) cross-file and stream semantics agreed; (d) canonicalization interoperability proven; (e) oracle and neutral evidence adapter reviewed independently; (f) golden/mutation mapping accepted; (g) contract, finance-oracle, security/evidence and statistics reviewers assigned; and (h) repository authority explicitly decided.

Until all criteria pass, schemas and fixtures remain non-authoritative drafts. Next: resolve the blockers above and perform a focused review of status vocabularies, ID formats, timestamp/decimal limits, correlation semantics and bundle-finalization topology. No executable schema, validator, harness, database or benchmark is claimed by this section.


## 32.66. Status Registries, Identity Semantics, Numeric/Time Rules and Bundle Finalization (Proposed; 2026-11-25)

**Status:** Reconciliation proposal resolving the highest-impact cross-artifact ambiguities identified in §32.65. This section is deliberately explicit about proposed semantics but does not claim owner approval, interoperability proof, contract freeze, executable schemas, cryptographic signing, trusted timestamping or benchmark execution.

### 32.66.1. Canonical status registry

Statuses are separated by dimension. A value in one dimension must never be used as a shortcut for another. The following closed v1 vocabularies are proposed; they consolidate the terms already used in §§32.61–32.65 and do not introduce a composite “success” state.

| Dimension | Proposed values | Meaning and constraints |
|---|---|---|
| Execution lifecycle | `completed`, `failed`, `invalid`, `inconclusive`, `aborted` | Describes whether the run was executed and how it ended. `completed` says only that the planned execution reached its defined end. |
| Correctness | `pass`, `failed`, `not_run`, `inconclusive` | Derived from the independent oracle. `not_run` is allowed only when correctness evaluation was not started; unresolved outcomes/evidence yield `inconclusive`, not `pass`. |
| Security gate | `pass`, `failed`, `not_run`, `inconclusive`, `not_applicable` | `not_applicable` requires a documented suite/control applicability rule; it cannot waive a manifest-required control. |
| Durability gate | `pass`, `failed`, `not_run`, `inconclusive`, `not_applicable` | Same applicability discipline as security. Acknowledgement without the required persistence proof is not pass. |
| Evidence completeness | `complete`, `incomplete`, `invalid`, `not_applicable` | `complete` means all required evidence is present, attributable and integrity-checked; it does not mean evidence proves correctness. |
| Comparison eligibility | `eligible`, `ineligible`, `descriptive_only` | `eligible` requires every mandatory gate and comparison-equivalence/statistical rule to pass; `descriptive_only` is valid evidence insufficient for ranking; `ineligible` covers invalidity, failed mandatory gates or unresolved required evidence. |
| Control observation | `verified`, `failed`, `unsupported`, `not_configured`, `not_observed`, `not_applicable` | Environment evidence state for an individual requested control; only `verified` satisfies a required control. |
| Command outcome | `accepted`, `rejected`, `pending`, `conflict`, `unknown_outcome` | Observation of a logical command attempt; terminality is operation-specific and is not encoded by status alone. |
| Invariant result | `pass`, `failed`, `inconclusive`, `not_run` | Oracle-level assertion result with evidence reference and expected/observed facts where available. |

**Derived decision rules:**

1. A structural schema or package-integrity failure yields execution `invalid` and comparison `ineligible`; later correctness may be `not_run`.
2. A financial invariant failure yields correctness `failed`, execution `failed` when the run policy treats it as a run failure, and comparison `ineligible`.
3. A mandatory security or durability failure yields that gate `failed` and comparison `ineligible`; successful execution cannot override it.
4. Required evidence absent, unattributable or unresolved yields evidence `incomplete` or `invalid`, and comparison `ineligible`; if the remaining evidence is valid but statistically insufficient, comparison is `descriptive_only`.
5. `not_run` and `not_applicable` are never silently promoted to `pass`. `not_applicable` is acceptable only where the suite contract explicitly marks the gate non-required.
6. The result artifact is a derived projection. Validators recompute it from source artifacts and the pinned policy; a producer-supplied status cannot override evidence.

### 32.66.2. State transitions and terminality

Execution lifecycle uses the following transition model: `created → validated → running → (completed | failed | inconclusive | aborted)`. `invalid` is an intake/validation terminal state before execution. Terminal states are immutable. A retry of a failed/aborted/inconclusive run creates a new run with `rerun_of`/supersession linkage; it does not reopen or mutate the prior run.

Command outcomes are not assigned a universal transition graph. Each registered operation type must define: whether `accepted` is terminal; whether `pending` can resolve to accepted/rejected/conflict; the authoritative resolution query; the maximum reconciliation horizon; and which effect types may be emitted. `unknown_outcome` means the caller cannot yet establish whether the effect occurred. It must remain unresolved until the operation's authoritative reconciliation procedure proves the outcome. A later resolution is a new evidence record linked to the original command/attempt, not an overwrite.

### 32.66.3. Identity classes, uniqueness and retention

| Identity | Scope and uniqueness | Stability / retention rule |
|---|---|---|
| `run_id` | Globally unique within the evidence authority; opaque ID | Immutable for one execution and all its artifacts; rerun gets a new ID |
| `artifact_id` | Unique within the evidence authority; independent of path | Immutable for one payload revision; corrected bytes get a new ID |
| `command_id` | Unique within run and command producer namespace | Stable across every retry of one logical operation |
| `attempt_id` | Unique within run and producer namespace | New for every actual transport/execution attempt; never reused |
| `idempotency_key` | Unique within `idempotency_scope` and operation namespace | Same logical request retains key and payload digest for the declared retry/recovery horizon |
| `effect_id` | Unique within authoritative effect producer and effect namespace | Identifies one committed effect; retries may reference it repeatedly but cannot create a duplicate effect |
| `outcome_id` | Unique within run and outcome producer | Each observation/resolution is a new immutable record |
| `correlation_id` | Unique only within its declared tracing system/tenant scope, if uniqueness is guaranteed by that system | Optional propagation metadata; never a substitute for command, attempt or effect identity |
| `stream_sequence` | Unique and strictly increasing within one named stream and run | Defines stream order; sequence resets only for a new stream identity/run |

**Proposed lexical profile:** all opaque IDs are UTF-8 strings constrained to ASCII `[A-Za-z0-9][A-Za-z0-9._:-]{0,127}`; no whitespace, path separators or control characters. This is a proposed interchange-safe profile, not a requirement that runtime database keys use the same format. Idempotency keys may use a separate bounded opaque token profile (1–256 ASCII visible characters excluding whitespace/control characters) and must not be logged in clear text outside synthetic test evidence. Schema URNs use an explicit registry namespace and exact matching; aliases and “latest” are prohibited.

Retention is policy-bound, not a fixed number in this section. The idempotency record, key-to-payload-digest binding and authoritative effect reference must survive at least the maximum declared retry, offline replay and recovery horizon plus an approved safety margin. If that retention cannot be demonstrated, the workload cannot claim safe retry/idempotency behavior. Exact retention durations and any privacy-driven expiry policy remain open for owner approval.

### 32.66.4. Correlation semantics reconciliation

The earlier §32.64 table called `correlation_id` required on every outcome, while §32.65 treated cross-reference use as conditional. This is inconsistent. **Proposed correction:** make `correlation_id` optional on command and outcome records. When present it must be non-empty, match the declared tracing-system format and be propagated consistently across related observations. When absent, causal linkage must still be represented by explicit command/attempt/effect/causation references. Do not encode absence as an invented sentinel such as `N/A`, empty string or all-zero ID. This avoids fabricating distributed tracing for a single-process operation and preserves the rule that correlation is not identity.

### 32.66.5. Time representation and ordering

1. Event timestamps use RFC 3339 UTC with literal `Z`; producers normalize offsets to UTC. Fractional seconds are allowed up to nanosecond precision in the textual profile, but producers must not claim precision finer than their clock source supports.
2. Timestamp fields represent wall-clock observation/event time. They are not globally monotonic and cannot alone establish causation or order across processes/hosts.
3. Stream order is established by `stream_sequence`; causal order is established by explicit causation/parent references. Monotonic elapsed duration is a non-negative integer nanosecond count measured from one declared monotonic clock source and must never be computed by subtracting wall-clock timestamps.
4. If clock synchronization is unavailable or exceeds the declared bound, environment evidence records that fact; cross-host latency attribution becomes inconclusive where the measurement depends on synchronized clocks.
5. A record's timestamp is immutable once published. Corrections append a new observation linked to the superseded record.

### 32.66.6. Exact decimal and currency/scale semantics

Financial quantities are JSON strings, never JSON numeric literals. The proposed lexical grammar is `^-?(0|[1-9][0-9]*)(\\.[0-9]+)?$`; exponent notation, leading plus, separators, whitespace, NaN, infinity and negative zero are rejected. Each amount is accompanied by a currency identifier and non-negative integer scale. The lexical fractional digit count must equal the declared scale; scale zero has no decimal point. Therefore `"12.30"` with scale 2 is valid, while `"12.3"` with scale 2 is not canonical.

Arithmetic uses exact base-10 integer/coefficient operations. Values with different currency or scale cannot be added or compared without an explicit conversion/normalization rule defined by that test. No implicit rounding, epsilon or binary float is permitted. Rounding is an explicit named operation with input scale, output scale, mode and test-specific reason. Negative zero is normalized to zero before serialization and is not a valid canonical representation.

No universal maximum precision or scale is frozen here: those bounds must be compatible with the selected synthetic fixture profile and later verified implementation limits. Each manifest/fixture declares the maximum precision and scale exercised; a validator must reject values exceeding that declared bound. Currency codes are registry-backed; XTS remains test-only and is forbidden in production adapters. These benchmark rules do not define production currency, tax, accounting or statutory policy.

### 32.66.7. Bundle finalization protocol — proposed two-phase immutable publication

The cross-reference between `result.json` and `bundle-index.json` must not create a digest cycle. Adopt the following proposed order:

1. **Freeze inputs:** finalize immutable manifest, environment, fixture, command/outcome streams, metrics and oracle artifacts. Each artifact receives an artifact ID, exact byte length and digest under a pinned canonicalization profile.
2. **Prepare result:** compute gate statuses from the frozen evidence. The result contains a bundle-index locator (`artifact_id`/relative path/schema version) but no digest of the final index or root; it may carry a lifecycle marker `bundle_finalization=pending` in the detached publication metadata, not as a mutable result field.
3. **Build index:** create `bundle-index.json` listing all payload artifacts, including the prepared result, exactly once. The index does not list/hash itself as an ordinary artifact entry. Compute `index_digest` over the canonical index payload with detached digest metadata excluded.
4. **Compute root:** create a deterministic root-manifest object containing the index schema ID/version, index digest, canonicalization profile/version, and the sorted list of each artifact's ID, relative path, media type, schema ID/version, byte length and digest. Hash its canonical bytes to obtain `bundle_root_digest`.
5. **Publish detached envelope:** write a separate immutable publication envelope containing run ID, index locator, index digest, root digest, finalization timestamp, and optional signature metadata. The envelope is not recursively included in the root input; if included in a later archival package, it is explicitly classified as detached attestation metadata and excluded from the hashed payload inventory.
6. **Verify and seal:** independently re-read every artifact and index, recompute byte lengths/digests/root, validate exact inventory closure and references, then mark publication complete in the external repository/storage publication record. Published bytes are immutable.

**Cycle resolution:** `result.json` may reference the index by stable locator and schema version, but must not embed the final index/root digest. The detached publication envelope binds result, index and all artifact digests together. This is a deliberate refinement to §32.65's provisional `bundle_index_ref/digest` wording. If future consumers require a digest directly inside result, that must be a new major contract or a separate post-publication attestation artifact—not an in-place mutation.

**Canonicalization proposal:** retain RFC 8785 JCS for JSON object payloads, with strict preconditions: monetary values are strings; integer JSON numbers must remain within the interoperable exact-integer range; no NaN/infinity; UTF-8; duplicate object keys rejected before canonicalization. NDJSON is UTF-8, one canonical JSON object per line, LF delimiter, no blank lines, no CRLF, no trailing whitespace; stream digest is over exact concatenated canonical records including each LF. This profile still requires cross-language test vectors before approval.

### 32.66.8. Consolidated golden and mutation additions

| ID | Case | Required assertion |
|---|---|---|
| G13 | Independent gate dimensions | Execution completed cannot promote correctness/security/durability to pass |
| G14 | Unknown command outcome | Unknown remains unresolved until authoritative reconciliation evidence |
| G15 | Exact-scale decimal values | Lexical scale, currency and arithmetic are exact; no float/implicit rounding |
| G16 | Two-phase bundle publication | Result/index/root references verify without recursive digest |
| V13 | correlation_id omitted on a single-process record | Valid when explicit causal identities are present |
| V14 | Correlation ID used as command/effect identity | Semantic validation rejects identity substitution |
| V15 | Wall-clock order contradicts stream sequence | Stream/causal order wins; wall-clock alone is not accepted |
| V16 | Timestamp precision exceeds declared clock capability | Evidence precision claim rejected or downgraded to inconclusive |
| V17 | Decimal scale differs from lexical fractional digits | Structural/semantic failure |
| V18 | JSON float/exponent/negative-zero monetary representation | Rejected |
| V19 | Result embeds final index digest while index hashes result | Circular-reference contract violation |
| V20 | Detached envelope root digest or one artifact digest altered | Integrity verification fails |
| V21 | Idempotency binding expires before declared recovery horizon | Idempotency/recovery claim ineligible |

### 32.66.9. Contract freeze impact and unresolved approvals

This proposal resolves the conceptual shape of status dimensions, operation-specific terminality, correlation optionality, stream/time ordering, decimal lexical behavior and non-circular bundle publication. It does **not** freeze exact status transition tables for each operation, registry governance, schema URN namespace, numeric precision ceiling, idempotency retention duration, timestamp interoperability profile, canonicalization test results, signature/trusted timestamp controls or repository authority.

Before Draft 2020-12 schemas become authoritative, contract owners must approve the proposed registries and bounds; finance review must confirm decimal semantics remain policy-neutral; security/evidence review must approve redaction, idempotency retention and detached attestation; and independent cross-language test vectors must validate canonical JSON/NDJSON digests. Repository authority remains undecided as recorded in §65.

**Next step:** §32.67 should define a concrete, reviewable registry catalogue and test-vector matrix (status registry, ID/URN registry, decimal/time canonical vectors, bundle root construction vectors), then run a consistency audit against §§32.61–32.66. No executable schema, validator, harness, cryptographic signing service, database/ORM, production accounting policy, tax treatment, SLO or benchmark is claimed.


## 32.67. Registry Catalogue and Canonical Test-Vector Matrix (Proposed; 2026-11-25)

**Status:** Concrete review catalogue and deterministic candidate vectors. These are proposed contract fixtures, not an approved registry release or proof of cross-language interoperability. Hashes are SHA-256 over the exact UTF-8 bytes stated. No executable schema, validator, benchmark harness or signing system is implemented.

### 32.67.1. Registry catalogue and governance

A registry entry is immutable once released. Each registry has a stable URN, semantic version, owner, lifecycle state, definition and compatibility policy. Meanings are never silently reused. Deprecation does not invalidate historical evidence. Unknown values in a pinned core registry fail closed; namespaced extensions cannot redefine core semantics. Exact registry versions must be pinned in the manifest/bundle.

| Registry | Proposed identifier | Initial responsibility | Approval still required |
|---|---|---|---|
| Artifact schema | urn:pinmarket:accounting:benchmark:artifact:<name> | manifest, environment, fixture, command, outcome, metric, oracle, result, bundle-index | Namespace ownership and release policy |
| Status | urn:pinmarket:accounting:benchmark:status:1 | All status dimensions in §32.66 | Exact enums and transitions |
| Operation | urn:pinmarket:accounting:benchmark:operation:1 | Logical command types, idempotency, terminality and effects | Initial catalogue and operation owners |
| Identifier | urn:pinmarket:accounting:benchmark:identifier:1 | Opaque IDs, idempotency keys, stream IDs and uniqueness scopes | Producer namespaces, exceptions and retention |
| Currency/scale | urn:pinmarket:accounting:benchmark:currency-scale:1 | Test currency identifiers, scales and test-only markers | Source, bounds and XTS enforcement |
| Metric | urn:pinmarket:accounting:benchmark:metric:<id> | Metric version, unit, scope, aggregation and sampling | Metric owner and statistical review |
| Unit | urn:pinmarket:accounting:benchmark:unit:1 | Dimensioned units and conversions | Catalogue and allowed conversions |
| Canonicalization | urn:pinmarket:accounting:benchmark:canonicalization:1 | JSON and NDJSON byte profiles | Independent conformance results |
| Bundle profile | urn:pinmarket:accounting:benchmark:bundle-profile:1 | Required artifacts, path policy, root and detached envelope | Publication authority and retention |
| Failure reason | urn:pinmarket:accounting:benchmark:failure:1 | Stable machine-readable failure codes | Taxonomy owner and compatibility |

These URNs are namespace proposals, not registered public identifiers. They must not be treated as registered until a registry authority is assigned and the namespace controlled.

### 32.67.2. Consolidated v1 status catalogue

All tokens are case-sensitive lowercase ASCII. Status dimensions remain independent.

| Dimension | Proposed values | Rule |
|---|---|---|
| Execution | created, validated, running, completed, failed, invalid, inconclusive, aborted | First three are intermediate; last five terminal. invalid is intake-only. |
| Correctness | pass, failed, not_run, inconclusive | Derived by independent oracle. |
| Security | pass, failed, not_run, inconclusive, not_applicable | not_applicable only where suite policy explicitly excludes the control. |
| Durability | pass, failed, not_run, inconclusive, not_applicable | Acknowledgement alone is not proof. |
| Evidence | complete, incomplete, invalid, not_applicable | Completeness is independent of correctness. |
| Comparison | eligible, ineligible, descriptive_only | Derived after mandatory gates and statistical checks. |
| Control | verified, failed, unsupported, not_configured, not_observed, not_applicable | Only verified satisfies a required control. |
| Command outcome | accepted, rejected, pending, conflict, unknown_outcome | Terminality belongs to each operation definition. |
| Invariant | pass, failed, inconclusive, not_run | Requires invariant ID, oracle version and evidence lineage. |

**Consistency correction:** §32.66.1 summarized only terminal execution outcomes, while §32.66.2 defined intermediate lifecycle states. This section combines them. result.json exposes terminal execution status only; lifecycle events, if recorded, belong in a separate append-only event stream. This distinguishes current state from transition history.

### 32.67.3. Identifier and URN candidate vectors

| Value class | Proposed validation | Example |
|---|---|---|
| Opaque ID | ASCII regex ^[A-Za-z0-9][A-Za-z0-9._:-]{0,127}$ | run-01; cmd:invoice.create:01 |
| Idempotency key | 1–256 visible ASCII characters excluding whitespace/control; scope separate | idem-8f1a |
| SemVer | Strict MAJOR.MINOR.PATCH; prerelease/build only if registry permits | 1.0.0 |
| Registry URN | Exact registered namespace/name; no aliases or latest | urn:pinmarket:accounting:benchmark:status:1 |
| Relative path | Normalized slash-separated relative path; reject absolute, traversal, empty segments, backslash, controls and symlink escape | artifacts/fixture.json |

Candidate outcomes: run-01 and A.b_9:-x are valid opaque IDs. Empty, ../run, a/b, leading whitespace and control characters are invalid. idem-8f1a is valid; idem key, empty and CR/LF are invalid. 1.2.3 is valid SemVer; 1.2, v1.2.3 and latest are invalid. A syntactically valid URN is still rejected if not registered. Lexical validity does not prove uniqueness; uniqueness is checked semantically in the declared scope. IDs are opaque and consumers must not infer order or meaning from their characters.

### 32.67.4. Decimal and currency canonical vectors

| Amount | Currency | Scale | Expected |
|---|---|---:|---|
| "0" | IRR | 0 | valid |
| "12.30" | IRR | 2 | valid |
| "-0.01" | IRR | 2 | valid |
| "999999999999999999.999" | XTS | 3 | Lexically valid; precision-bound dependent |
| "12.3" | IRR | 2 | invalid: fractional digits differ from scale |
| "12.300" | IRR | 2 | invalid: excess fractional digit |
| JSON number 12.30 | IRR | 2 | invalid: amount must be a string |
| "1e3", "+1.00", "01.00", "-0.00", "NaN" | any | any | invalid |

The amount grammar is ^-?(0|[1-9][0-9]*)(\.[0-9]+)?$. Currency and scale are a pair. Fractional digit count equals scale; scale zero has no decimal point. XTS is synthetic-test-only and must be rejected by production-facing adapters. Cross-currency arithmetic requires a named conversion test with rate, source, timestamp, scales and rounding mode. No universal maximum precision/scale is approved.

### 32.67.5. Time and stream vectors

| Input | Expected |
|---|---|
| 2026-11-25T12:00:00Z | valid canonical UTC timestamp |
| 2026-11-25T12:00:00.123456789Z | valid only if declared clock precision supports it |
| 2026-11-25T15:30:00+03:30 | intake may normalize to 2026-11-25T12:00:00Z |
| 2026-11-25 12:00:00Z, missing offset, invalid calendar date | invalid |
| monotonic elapsed 0 | valid |
| monotonic elapsed -1 or 1.5 | invalid |

Stream order is determined by unique increasing sequence within (run_id, stream_id). Stream identity must be explicit. Sequences from different streams are not comparable. Timestamps may disagree with stream order without changing it; disagreement is retained as clock-quality evidence. Wall-clock subtraction must never be used to compute monotonic elapsed duration.

### 32.67.6. Canonical JSON and NDJSON candidate vectors

Candidate profile: RFC 8785 JCS, UTF-8, duplicate object keys rejected before canonicalization, no NaN/infinity, no monetary JSON numbers, and exact integer JSON values restricted to the interoperable safe-integer range. These small vectors avoid floating-point edge cases. Implementations compare exact bytes, not merely parsed objects.

| Vector | Logical input | Expected canonical UTF-8 bytes | SHA-256 |
|---|---|---|---|
| J01 | {"b":"x","a":1} | {"a":1,"b":"x"} | ecf9e98ec0641e23113ff3ce8bdc78d0ddd249886517fd4a7f68cc83d4e65667 |
| J02 | {"z":[true,null,3],"a":{"y":"2","x":"1"}} | {"a":{"x":"1","y":"2"},"z":[true,null,3]} | bf03e07546b8cecc6447ebd98fcf20aa21fd7a8b5f19aa8f21a6aba09ce4838d |
| J03 | {"scale":2,"amount":"12.30","currency":"IRR"} | {"amount":"12.30","currency":"IRR","scale":2} | 10c65d919f13a134e8e565b92f9b99702c3d94adc106721a46ede01ac13bc464 |
| J04 | {"é":"سلام","a":"x"} | {"a":"x","é":"سلام"} | d3aaf113c4f493ad3c20fdd69d3337d85ccc90e0ad2eb0299ef5b53416650141 |

Each J digest is SHA-256 over the exact canonical UTF-8 bytes shown, with no trailing LF. J04 checks direct UTF-8 Unicode preservation. These are candidate vectors and require verification by at least two independent JCS implementations.

**NDJSON N01:** two records, each canonicalized independently and followed by exactly one LF byte; no blank lines, CRLF or trailing whitespace. Exact stream text (one LF after each record):

    {"command_id":"cmd-01","run_id":"run-01","stream_sequence":1}
    {"command_id":"cmd-02","run_id":"run-01","stream_sequence":2}

SHA-256 over concatenated canonical record bytes including both LF delimiters:
432476099d3eb4a27166cee3fbe3eff7d4503b19e9483a7c1e4188dc2d76d58f

A second implementation must reproduce exact bytes and digest. Changing LF to CRLF, record order, key order or trailing spaces must fail canonical-byte validation.

### 32.67.7. Bundle root construction vector B01

B01 is a synthetic construction fixture. Its digest placeholders are fixed strings to test root serialization; they are not digests of actual payloads and cannot constitute a valid evidence bundle.

- Bundle profile: urn:example:bundle-profile, version 1.0.0.
- Index schema: urn:example:bundle-index, version 1.0.0.
- Root artifacts sorted by (artifact_id, relative_path).
- Root canonical UTF-8 length: 818 bytes.
- Root SHA-256: 3d74c9d894b121e2c730878e883d1a0cd67099ba157dc8aac0b1143091ecb355.
- Exact canonical root bytes (no trailing LF):

    {"artifacts":[{"artifact_id":"art-fixture","byte_length":17,"digest":"0000000000000000000000000000000000000000000000000000000000000000","media_type":"application/json","relative_path":"fixture.json","schema_id":"urn:example:fixture","schema_version":"1.0.0"},{"artifact_id":"art-result","byte_length":16,"digest":"1111111111111111111111111111111111111111111111111111111111111111","media_type":"application/json","relative_path":"result.json","schema_id":"urn:example:result","schema_version":"1.0.0"}],"bundle_profile_id":"urn:example:bundle-profile","bundle_profile_version":"1.0.0","canonicalization_profile":"RFC8785-JCS","canonicalization_version":"1.0.0","index_digest":"2222222222222222222222222222222222222222222222222222222222222222","index_schema_id":"urn:example:bundle-index","index_schema_version":"1.0.0"}

The root digest covers those 818 bytes. Production verification must recompute actual artifact lengths/digests and actual index digest. The detached publication envelope is excluded from root input to avoid recursion. Hashes prove integrity relative to a trusted digest; they do not prove authorship or trusted time.

### 32.67.8. Registry and vector validation matrix

| Group | Required checks | Failure class |
|---|---|---|
| R01–R09 | Registry uniqueness, immutable versions, no aliases/latest, unknown-core rejection, extension isolation | Structural/semantic |
| S01–S09 | Exact status token, dimension isolation, lifecycle, no promotion of not_run/not_applicable | Semantic/evidence |
| I01–I08 | ID grammar, uniqueness scope, retry identity, effect uniqueness, retention horizon | Structural/semantic/idempotency |
| D01–D10 | Decimal string, exact scale, negative zero, exponent, currency pair, precision, conversion provenance | Structural/financial oracle |
| T01–T08 | UTC normalization, invalid dates, clock precision, monotonic integer, stream order | Structural/measurement |
| J01–J04 | Exact JCS bytes and SHA-256 across independent implementations | Canonicalization/integrity |
| N01–N05 | LF, no blank/CRLF/trailing whitespace, order and digest | Stream/canonicalization |
| B01–B08 | Artifact sorting, root bytes/digest, altered artifact/index, detached envelope, no recursive digest | Bundle integrity |

### 32.67.9. Consistency reconciliation with §§32.61–32.66

1. §§32.61–32.62 remain the source of workload, result and golden-case semantics; this section specifies registry and serialization details.
2. §32.63 validation layers remain: lexical/schema checks primarily L1; references and uniqueness L2; canonical bytes/digests L3; operation, decimal, lifecycle and oracle semantics L4; evidence/comparison L5/L6.
3. §32.64 remains the artifact field inventory; this section does not silently rename or remove fields.
4. The correlation_id ambiguity in §32.65 resolves to optional tracing metadata, consistent with §32.66.4.
5. The bundle digest cycle resolves to stable locator/version in result and detached final index/root attestation, consistent with §32.66.7.
6. Execution lifecycle includes intermediate states in the registry; result.json contains terminal execution status only.
7. The approved product architecture in PRODUCT_DECISIONS.md is not changed. Benchmark artifacts do not redefine Party, accounting entity, inventory or PinMarket ownership.

### 32.67.10. Readiness and next step

The catalogue and vectors are concrete enough for independent review and cross-language test implementation. They do not prove that JCS/NDJSON vectors passed independent implementations or that B01 was independently reproduced. Registry owners, precision ceiling, idempotency retention, clock thresholds, signature/trusted timestamp policy and repository authority remain open. No authoritative schema, validator, harness, production database/ORM, accounting policy, tax treatment, SLO or capacity limit is selected or implemented.

**Next:** §32.68 line-by-line contract consistency audit and independent vector verification plan, including correction of any byte/digest discrepancy found by a second implementation. Only after that review should non-authoritative Draft 2020-12 schema files be proposed.


## 32.68. Cross-File Contract Consistency Audit and Independent Vector Verification Plan (Proposed; 2026-11-26)

**Status:** Focused audit of §§32.61–32.67. The audit verifies internal consistency and deterministic candidate vectors where possible. It does not freeze schemas, registry ownership, repository authority, cryptographic signatures, production accounting policy or benchmark implementation.

### 32.68.1. Audit scope and result

The audit covered the artifact set, field/identity semantics, status dimensions, correlation rules, decimal/time profiles, canonicalization, NDJSON, bundle finalization and repository-authority statements in §§32.61–32.67.

| Area | Result | Disposition |
|---|---|---|
| Artifact set and immutability | Consistent | Keep immutable/superseding model |
| Status dimensions | Consistent after §32.67 reconciliation | Keep independent dimensions; terminal result remains distinct from lifecycle events |
| Identity classes | Consistent | Keep scoped uniqueness and retry identity separation |
| correlation_id | Reconciled | Optional tracing metadata; causal identity uses explicit references |
| Decimal lexical/scale rules | Consistent | Exact decimal strings; no implicit rounding |
| Time/order rules | Consistent | UTC wall clock, stream sequence and monotonic duration remain separate |
| Two-phase bundle publication | Consistent | Result uses locator/version; detached envelope binds final index/root |
| JCS/NDJSON candidate vectors | Verified for stated bytes | Independent implementation verification still required |
| B01 bundle-root vector | Verified for stated 818 bytes | Synthetic placeholders only; not an evidence bundle |
| Schema URN namespace | **Conflict found** | §32.62 uses `urn:pinmarket-accounting:benchmark:...`; §32.67 proposes `urn:pinmarket:accounting:benchmark:...`. Namespace remains open and must be normalized before schemas are authoritative |
| Repository authority | Intentionally open | No change |
| Signature/trusted timestamp | Intentionally open | No change |

### 32.68.2. Deterministic vector verification

The following candidate digests were independently recomputed over the exact byte strings documented in §32.67:

- J01: `ecf9e98ec0641e23113ff3ce8bdc78d0ddd249886517fd4a7f68cc83d4e65667`
- J02: `bf03e07546b8cecc6447ebd98fcf20aa21fd7a8b5f19aa8f21a6aba09ce4838d`
- J03: `10c65d919f13a134e8e565b92f9b99702c3d94adc106721a46ede01ac13bc464`
- J04: `d3aaf113c4f493ad3c20fdd69d3337d85ccc90e0ad2eb0299ef5b53416650141`
- N01: `432476099d3eb4a27166cee3fbe3eff7d4503b19e9483a7c1e4188dc2d76d58f`
- B01: `3d74c9d894b121e2c730878e883d1a0cd67099ba157dc8aac0b1143091ecb355`

B01 was also independently checked for the stated 818-byte canonical root length. These checks establish deterministic reproduction of the documented byte strings, not RFC 8785 cross-implementation conformance or production evidence integrity.

### 32.68.3. Critical consistency finding: schema URN namespace

There is one concrete cross-section contradiction that must not be silently ignored:

- §32.62 proposed identifiers use the prefix `urn:pinmarket-accounting:benchmark:`.
- §32.67 proposed registry identifiers use `urn:pinmarket:accounting:benchmark:`.

Both are labelled proposed, so neither is authoritative. The correct action is **not** to pick one by implementation convenience. The registry owner must select one canonical namespace before Draft 2020-12 schemas become authoritative. Until then, examples using either prefix are non-authoritative placeholders.

A future freeze review must also search all sections for the selected namespace and reject mixed prefixes.

### 32.68.4. Cross-file field and identity audit rules

Before schema generation, perform machine-checkable crosswalk validation for:

1. Every artifact named in §32.61 appears exactly once in the canonical bundle inventory or is explicitly classified as conditional.
2. Every ID field has one identity class and one uniqueness scope; command_id, attempt_id, effect_id, outcome_id and correlation_id cannot be aliases.
3. Every digest field declares the bytes/profile it covers; no field may create a circular digest dependency.
4. Every status field names its dimension; a generic `status` must not replace dimension-specific statuses.
5. Every timestamp field declares wall-clock versus monotonic semantics.
6. Every monetary field declares amount string, currency and scale together.
7. Every NDJSON stream declares record schema/version and stream identity.
8. Every cross-artifact reference resolves to an artifact ID plus sufficient version/path information under the selected bundle profile.
9. Every required field has one of: concrete value, explicit not-applicable reason, or explicit unknown state where the contract permits unknown.
10. Every derived result has an authoritative source/evidence lineage and can be recomputed.

### 32.68.5. Independent verification plan

Before any schema is authoritative:

**V-A — Byte-level reproduction:** implement J01–J04, N01 and B01 in two independent language/runtime stacks. Compare exact UTF-8 bytes, lengths and SHA-256 digests.

**V-B — Mutation checks:** mutate one byte/key order/record delimiter/whitespace, alter one artifact digest, alter index order, change scale, introduce exponent/negative zero, and remove a required ID. Every mutation must be rejected or produce a different digest where applicable.

**V-C — Semantic crosswalk:** derive a field matrix from §§32.61–32.67 and check each field's owner, type/profile, identity class, nullability, applicability and source artifact.

**V-D — Reference closure:** build a synthetic bundle and verify every artifact reference, digest, byte length, index entry and detached root binding. Deliberately omit, duplicate and rename artifacts to prove fail-closed behavior.

**V-E — Negative evidence:** verify that invalid, incomplete, not_run, not_applicable and unknown states cannot be promoted to pass/eligible without the required evidence.

**V-F — Independent review:** contract, finance-oracle, security/evidence and statistics reviewers each sign off on their own scope. Their approval is evidence, not a replacement for executable validation.

### 32.68.6. Freeze blockers

The following remain blockers for authoritative schemas:

1. Registry owner and namespace.
2. Exact operation transition tables and terminality.
3. Identifier producer namespaces and idempotency retention.
4. Precision/scale ceiling and currency registry authority.
5. Timestamp interoperability/clock-quality thresholds.
6. Cross-language JCS/NDJSON verification.
7. Bundle profile publication authority and detached signature/trusted-time policy.
8. Repository authority.
9. Independent reviewer assignment and acceptance.

No blocker is silently converted into a default.

### 32.68.7. Next step

**§32.69 should produce the non-authoritative cross-file field matrix and a contract-freeze checklist**, including the selected candidate namespace options, artifact/ID/status crosswalk, conditional applicability rules and explicit list of unresolved owner approvals. Schema files should still not be declared authoritative until the blockers above are resolved.


## 32.69. Non-Authoritative Cross-File Contract Matrix and Freeze Checklist (Proposed; 2026-11-26)

**Status:** Detailed contract-to-contract crosswalk following §§32.61–32.68. This section reconciles field ownership, identity, status, time, numeric representation, references, conditionality, validation responsibility and freeze evidence across the nine benchmark artifacts. It is a review specification only. It does not select a schema namespace, approve registry values, freeze any contract, create schemas, or authorize implementation.

### 32.69.1. Crosswalk scope and governing interpretation

The crosswalk covers the nine artifacts already defined in §§32.61–32.65:

1. `manifest.json` — requested run and workload contract.
2. `environment.json` — observed execution environment and control evidence.
3. `fixture.json` — deterministic synthetic input facts.
4. `commands.ndjson` — requested logical operations and individual attempts.
5. `outcomes.ndjson` — observed command outcomes and authoritative effects.
6. `metrics.ndjson` — measured observations.
7. `oracle.json` — independently recomputed expected/observed invariants.
8. `result.json` — derived run and gate outcome.
9. `bundle-index.json` — immutable artifact inventory and integrity metadata.

The following interpretation rules apply throughout this section:

- A field is not authoritative merely because it appears in a schema proposal. Authority comes from an approved, version-pinned contract and its named owner.
- The source artifact owns the original fact; downstream artifacts may reference, summarize or derive from it, but must not silently redefine it.
- Structural validation checks representation. Semantic validation checks cross-file identity, scope, arithmetic, lifecycle, evidence and policy. Neither layer substitutes for the other.
- A value that is unknown, missing, not observed, not applicable, pending or unresolved must not be coerced to zero, false, pass, completed or eligible.
- No candidate, adapter or caller may self-assert a derived correctness, security, durability or comparison result.
- All examples and URNs in §§32.61–32.69 remain candidate material until the applicable freeze approvals are recorded.

### 32.69.2. Artifact ownership and cross-file authority matrix

“Owner” below means the logical contract responsibility for the fact, not an approved organizational assignment or separate service.

| Artifact | Primary fact owned | Upstream inputs | Downstream consumers | Required cross-file proof |
|---|---|---|---|---|
| manifest | What was requested: suite, profile, candidate declaration, fixture reference, controls, metrics and limits | Approved registries and operator-supplied run intent | fixture generator, runner, environment collector, oracle, result | Immutable run identity; all requested values pinned; no unresolved placeholders; all references resolve |
| environment | What was actually observed about host, runtime, storage, database and controls | Collector observations and permitted configuration fingerprints | runner, validator, oracle interpretation, result, comparison gate | Observed facts are distinct from requested facts; required controls have evidence; redaction and provenance are valid |
| fixture | Exact synthetic logical input and generator provenance | manifest profile/seed, generator and synthetic-data policy | command generator, oracle, result, bundle index | Regeneration and logical digest match; counts, sizes, currencies and seed reconcile to manifest |
| commands | What logical operation was requested and which attempts were made | manifest, fixture, operation registry | outcomes, oracle, metrics, result | Stable command identity across retries; unique attempt identity; idempotency scope/key/payload binding; legal sequence |
| outcomes | What the authoritative execution boundary reported and which effects it identifies | commands and authoritative observation/query evidence | oracle, result, metrics, bundle index | Every outcome resolves to command+attempt; terminality follows operation definition; effect identity is unique and retry-safe |
| metrics | What was measured, at which scope, using which definition and source | manifest metric declarations, environment, command/outcome observations | oracle context, result, comparison analysis | Metric definition/version, unit, scope, sample population and provenance match; no unsupported aggregation |
| oracle | Independently calculated expected/observed invariants | fixture intent, command semantics, outcomes, neutral evidence exports, explicit test policy | result and reviewers | Expected values are independently derived; observed values have evidence lineage; every invariant is reproducible |
| result | Derived execution/correctness/security/durability/evidence/comparison disposition | manifest, environment, fixture, streams, metrics, oracle, validators | bundle index, reviewers, comparison consumers | Every status is recomputed; reasons reconcile; completion is not correctness; finalization references do not create cycles |
| bundle-index | Exact inventory, paths, media types, lengths, digests and contract versions | Frozen payload artifacts and bundle profile | intake validator, archival store, detached publication envelope | Inventory closure; unique IDs/paths; exact bytes/length/digest; no unindexed or substituted artifact |

No artifact becomes a second owner of a fact merely by copying it. In particular, the result is a derived report, the index is an inventory/integrity structure, and neither replaces the source records.

### 32.69.3. Shared-field and identity crosswalk

| Field / concept | Authoritative origin | Permitted appearances | Identity or validation rule | Freeze dependency |
|---|---|---|---|---|
| `schema_id`, `schema_version` | Contract registry | Every JSON artifact and every NDJSON record, as required by the selected envelope profile | Exact registered identifier and pinned SemVer; no alias or implicit latest | Namespace, registry owner, version policy |
| `run_id` | Run/manifest creation | All run-scoped artifacts and records | One immutable run identity; new run for changed manifest inputs | ID grammar, producer namespace, uniqueness/retention |
| `artifact_id` | Artifact producer | References and bundle index | Identifies immutable payload, not path; unique within declared scope | ID grammar and scope |
| `relative_path` | Bundle assembly | References and bundle index | Locator only; normalized relative path; no traversal, absolute path, duplicate normalized path or symlink escape | Bundle profile and path policy |
| `command_id` | Command producer | Commands, outcomes, oracle lineage, metrics where relevant | One logical operation; stable over retries | Producer namespace and retention |
| `attempt_id` | Attempt producer | Commands, outcomes, evidence references | One execution/transport attempt; distinct for every retry | ID grammar and uniqueness scope |
| `idempotency_scope` + `idempotency_key` | Command producer and operation contract | Commands; authoritative outcome/effect lookup evidence | Scope and key together identify deduplication namespace; same key+same payload digest resolves to same logical effect; changed digest is conflict | Operation catalogue, scope definition, retention horizon |
| `payload_digest` | Command canonicalization boundary | Commands and replay/recovery evidence | Binds exact logical request payload under a pinned canonicalization profile | Canonicalization interoperability |
| `outcome_id` | Outcome producer | Outcomes and references | Identifies one outcome record; does not identify the business effect | ID registry |
| `effect_id` | Authoritative effect source | Outcomes, oracle and evidence lineage | Identifies one committed authoritative effect; retries may reference the same effect, not create a duplicate | Effect catalogue and authority classes |
| `correlation_id` | Tracing/correlation producer | Optional across records where useful | Observability metadata only; never substitutes for command, attempt, causation or effect identity | Confirm optionality and syntax |
| `causation_ref` | Command/event producer | Commands and derived evidence | Explicit causal predecessor reference; required when the contract asserts causation | Reference vocabulary and closure rules |
| `fixture_id`, `fixture_version` | Fixture generator | Fixture and references | Immutable logical fixture identity; changed logical content is a new revision | Fixture versioning policy |
| `suite_id`, `workload_profile_id`, `candidate_id` | Their respective registries/declarations | Manifest, result and relevant evidence | Stable names with pinned versions; labels do not prove capability or equivalence | Registry ownership and compatibility |
| `metric_id`, `metric_definition_version` | Metric registry | Manifest, metrics and result | Metric observation must match pinned definition, unit, scope and aggregation | Metric registry and statistical review |
| `oracle_id`, `oracle_version` | Independent oracle release | Oracle and result provenance | Expected values must be calculated by the declared oracle version, not copied from candidate output | Oracle ownership and independent review |
| `producer` / source component | Actual producer/collector | Artifacts and records as applicable | Provenance, not authorization by itself; version and authority class must be explicit where relevant | Producer and authority registry |

**Identity separation invariant:** `run_id`, `artifact_id`, `command_id`, `attempt_id`, `idempotency_key`, `outcome_id`, `effect_id` and `correlation_id` are different concepts. No field may be used as an alias for another. Their uniqueness scopes are independently declared; lexical validity alone does not prove uniqueness.

### 32.69.4. Status, time, decimal and digest crosswalk

| Dimension | Source / owning contract | Cross-file rule | Prohibited inference |
|---|---|---|---|
| Execution lifecycle | Runner lifecycle evidence; summarized by result | Intermediate lifecycle events, if retained, are append-only; finalized result exposes the permitted terminal execution disposition | `completed` does not mean correct, safe, durable or comparable |
| Correctness | Independent oracle | Result correctness is derived from invariant results and oracle evidence | Candidate-provided pass flag is not evidence |
| Security / durability | Environment control observations plus required gate evidence | Result status is derived from all mandatory controls applicable to the suite | Missing/unsupported/not-observed is not pass |
| Evidence completeness | Bundle/evidence validator | Completeness is evaluated independently of correctness | Complete evidence does not prove correct behavior |
| Comparison eligibility | Comparison policy over all mandatory gates and statistical evidence | Result status is derived; descriptive-only and ineligible reasons are retained | A caller flag or high throughput cannot create eligibility |
| Command outcome | Outcome stream and operation registry | accepted/rejected/pending/conflict/unknown_outcome semantics and terminality are operation-specific | A transport acknowledgement or pending response is not automatically a committed effect |
| Control observation | Environment collector and control registry | Each requested control reconciles to observed status and evidence reference | not_configured, unsupported or not_observed cannot satisfy a required control |
| Wall-clock time | Producer/collector timestamp | UTC RFC 3339 canonical interchange; timestamps support chronology but not causal ordering alone | Wall-clock ordering is not a substitute for stream sequence or causation |
| Stream order | Owning NDJSON stream | Positive/declared sequence uniqueness and ordering within its stream scope | Sequence numbers from different streams are not globally comparable |
| Elapsed duration | Monotonic clock source | Monotonic elapsed values are non-negative and tied to one declared clock/source | Wall-clock subtraction is not silently substituted for monotonic duration |
| Monetary decimal | Fixture, command payload or oracle assertion as applicable | Exact decimal string plus currency and scale; currency and scale travel together; scale must match the approved lexical policy | No binary float, exponent, implicit rounding, implicit currency conversion or epsilon |
| Non-monetary metric | Metric record | Tagged value type must match metric definition and unit | A numeric-looking string is not automatically a monetary amount |
| Artifact digest | Artifact bytes plus canonicalization profile | Algorithm, profile/version, exact byte scope and byte length are explicit; verifier recomputes | Digest is not signature, identity, authorization or trusted time |
| Bundle root / publication seal | Detached finalization envelope | Root binds the finalized index and listed artifact digests without self-reference | No recursively embedded final digest or mutation of published evidence |

The exact status enums, transition tables, timestamp precision/clock thresholds, decimal precision ceiling, currency authority, canonicalization profile and digest publication policy remain open.

### 32.69.5. Conditional applicability matrix

Conditionality must be explicit in both the structural schema (where expressible) and semantic validation. “Not applicable” must include a reason where the field is represented; it must not be used to hide missing evidence.

| Field / group | Required when | Otherwise | Semantic gate |
|---|---|---|---|
| `comparison_group_id` | A comparison is requested | Omitted, not empty placeholder | Comparison request and group declaration agree |
| `seed` | Fixture generation is deterministic or generated | Explicitly absent only for a genuinely fixed externally versioned synthetic fixture, with policy reason | Generator/profile/seed reproduce fixture digest |
| Environment `storage` evidence | Suite measures persistence or durability | Explicit not_applicable with suite-policy reason | Actual candidate storage path is observed |
| Environment `database` facts | Candidate uses a database | Explicit not_applicable for non-database candidate | Engine/driver/topology are observations, not approvals |
| `offline_sync` parameters | B-SYNC or B-END-TO-END suite exercises offline/sync behavior | Absent for unrelated suites | No hidden sync workload or implied pass |
| `safe_payload_ref` | Replay/reconstruction requires payload material | Omitted when digest and command semantics suffice | Referenced payload is synthetic/redacted and digest-bound |
| `causation_ref` | A causal predecessor is asserted or required by operation | Omitted for independent command | If present, resolves to the declared predecessor |
| `resolution_ref` | Pending/unknown outcome requires authoritative resolution | Omitted only for outcomes that need no further resolution | Unresolved outcome blocks relevant correctness/eligibility |
| `monotonic_elapsed_ns` | Metric measures elapsed duration/latency | Omitted for non-duration observations | Monotonic source and non-negative value |
| `sample_sequence` | Metric is a sampled series | May be omitted for a single non-series observation if definition permits | Unique/order checked within metric+scope |
| `currency` and `scale` | Metric value is monetary | Both absent for non-monetary values | Both present together; currency/scale registered |
| `distribution_evidence` | Percentile/quantile/distribution claim is made | Omitted for scalar-only metrics | Population, sample count, buckets/raw samples and algorithm reproducible |
| `missing_reason` | Expected sample is absent or intentionally unavailable | Omitted for present sample | Missing is not zero; denominator and completeness are updated |
| Oracle observed totals/provenance | Observed candidate evidence is available | Explicit not_run/inconclusive state with reason | Expected and observed sources remain distinct |
| `bundle_index_ref` in result | Finalized bundle publication has completed | Pre-finalization result uses the explicitly defined provisional locator/version state | No circular dependency; finalized reference resolves exactly |
| Detached signature/trusted timestamp | Only if future publication policy requires it | Explicitly absent under an unsigned profile | Hash integrity must not be described as authorship or trusted time |

### 32.69.6. Cross-file conflict register discovered or retained

The following issues must be resolved or explicitly accepted as compatible before freeze. None is silently corrected here.

| ID | Conflict / ambiguity | Evidence in prior sections | Required disposition | Status |
|---|---|---|---|---|
| CF-01 | Competing schema URN prefixes | §32.62: `urn:pinmarket-accounting:benchmark:`; §32.67: `urn:pinmarket:accounting:benchmark:` | Registry owner selects one; exhaustive repository search proves no mixed authoritative namespace | Open — owner decision |
| CF-02 | `correlation_id` mandatory versus optional | §32.65 outcome row says required; §§32.64/32.66 and §32.68 treat it as optional tracing metadata | Normalize all artifact tables and examples to optional unless a specific operation/profile requires it; causal identity remains explicit | Open — contract-owner confirmation |
| CF-03 | Common envelope timestamp applicability | §32.65 common-envelope prose requires `created_at` only where meaningful, while the artifact/NDJSON envelope descriptions must be checked for consistent per-record timestamp requirements | Define artifact-specific envelope profiles; do not force generic `created_at` onto a stream record whose timestamp is already `requested_at`/`observed_at` | Open — contract review |
| CF-04 | Result execution vocabulary and lifecycle events | §32.65 points to §32.62 vocabulary; §32.67 distinguishes intermediate lifecycle from terminal result | Final result contains only permitted terminal execution status; lifecycle history, if included, is a separate append-only stream | Proposed reconciliation; approval open |
| CF-05 | Final index reference timing | §32.65 makes `bundle_index_ref` conditional before finalization and required afterward; §32.66 proposes locator/version reference and detached envelope | Specify exact provisional/final reference representation and two-phase publication order; no final digest inside result if it creates a cycle | Open — bundle-profile decision |
| CF-06 | Index/root digest placement | §32.65 mentions detached digest metadata; §32.66/§32.68 require detached envelope binding | Keep index payload free of recursive self-digest; define exact detached envelope fields and canonical bytes | Open — publication authority |
| CF-07 | Monetary precision ceiling and currency source | §§32.65–32.67 give lexical examples but no approved maximum precision/scale or registry owner | Decide bounds and registry authority; test-only XTS must not leak into production currency semantics | Open — owner/research |
| CF-08 | ID syntax versus producer-specific requirements | §§32.64–32.67 propose generic opaque ID grammar and scoped uniqueness | Verify producer compatibility; any exception must be explicit, versioned and non-semantic | Open — registry owner |
| CF-09 | Artifact required set versus suite-conditional artifacts | §§32.62–32.65 define nine artifacts and conditional suite fields; exact bundle profile can vary | Pin one bundle profile per suite/version; conditional absence must be explicit and validated | Open — bundle owner |
| CF-10 | Result and oracle status precedence | §§32.63, 32.65–32.68 separate execution, correctness, evidence and eligibility | Publish a deterministic precedence/derivation table; no status may be manually promoted | Open — contract and oracle owners |

### 32.69.7. Contract-freeze checklist

A contract family is not frozen until every applicable item below has a named approver, recorded decision, version and reproducible evidence.

**A. Governance and naming**
- [ ] Assign registry owner and publication authority.
- [ ] Select the canonical schema/registry URN namespace; search and reconcile every occurrence.
- [ ] Approve artifact names, contract IDs, SemVer compatibility and deprecation rules.
- [ ] Assign named owners/reviewers for contract structure, finance oracle, security/evidence and statistics.

**B. Identity and references**
- [ ] Approve lexical ID profiles, producer namespaces and uniqueness scopes.
- [ ] Approve idempotency scope, payload binding, operation semantics, retention and recovery horizon.
- [ ] Approve artifact-reference shape and normalized path policy.
- [ ] Approve causation/correlation semantics and optionality.
- [ ] Demonstrate complete reference closure for a synthetic bundle.

**C. Status and lifecycle**
- [ ] Approve every closed status vocabulary and its dimension.
- [ ] Approve operation-specific command terminality and pending/unknown resolution.
- [ ] Approve lifecycle event representation and terminal result status.
- [ ] Approve deterministic result derivation and fail-closed precedence.

**D. Time, money and measurement**
- [ ] Approve UTC timestamp precision, accepted lexical form and clock-quality thresholds.
- [ ] Approve monotonic clock representation and measurement-source requirements.
- [ ] Approve decimal grammar, negative-zero policy, precision/scale ceilings and currency authority.
- [ ] Approve metric/unit registry, sample population, missing-data semantics and percentile algorithms.

**E. Evidence and publication**
- [ ] Approve JCS and NDJSON profiles after two independent implementation reports.
- [ ] Approve digest byte scope, index/root construction and detached envelope.
- [ ] Decide whether signature/trusted timestamp is required for each evidence classification.
- [ ] Approve bundle profiles, required/conditional artifact sets, retention, redaction and access.
- [ ] Demonstrate immutable supersession and preservation of failed/invalid evidence.

**F. Validation and acceptance**
- [ ] Map G01–G16 and V01–V21 to structural, semantic, integrity, security, durability and comparison checks.
- [ ] Verify all nine artifact schemas and all stream-level rules against golden and mutation cases.
- [ ] Verify that no candidate can supply its own expected oracle values or promote its own gate status.
- [ ] Verify exact inventory closure, byte lengths, digests and detached root binding.
- [ ] Record independent reviewer outcomes and limitations.

**G. Repository and implementation gate**
- [ ] Decide authoritative location for schemas, registries and golden fixtures.
- [ ] Define how this documentation repository references the authoritative version without duplicating normative content.
- [ ] Only after all preceding approvals, authorize machine-readable schema drafting as authoritative.
- [ ] Separately approve validator, harness, CI, artifact storage and implementation plan; contract freeze does not automatically approve these.

### 32.69.8. Proposed next sequence

1. Resolve CF-01 and CF-02 first because they affect every schema/stream and can be normalized without choosing implementation technology.
2. Resolve CF-03 through CF-06 as one envelope/finalization review.
3. Obtain owner decisions for CF-07 and CF-08; do not invent numeric limits or producer exceptions.
4. Define versioned suite bundle profiles for CF-09 and deterministic result precedence for CF-10.
5. Complete the checklist with named approvals and independent evidence.
6. Only then decide authoritative schema location and whether non-authoritative Draft 2020-12 review files are useful as an intermediate artifact.

**Explicit non-implementation boundary:** §32.69 creates no JSON Schema, registry release, validator, fixture, harness, database/ORM, benchmark, production journal policy, tax rule, SLO or capacity limit. It does not select either competing URN namespace. All rows and checklist items remain proposals/open until approved in the proper governance record. Accounting remains the current documentation repository; that fact does not by itself decide that it must permanently own executable schemas. Inventory remains an independent active design workstream.


## 32.70. Contract Conflict Resolution and Registry Governance (Review Proposal; 2026-11-26)

**Status:** Analysis and governance proposal following §32.69. This section does not approve a canonical identifier namespace, assign named people or teams, freeze correlation semantics, release a registry, or authorize schema/validator implementation.

### 32.70.1. CF-01 — URN namespace conflict: standards finding and disposition

The two proposals in earlier sections are:
- §32.62: `urn:pinmarket-accounting:benchmark:<artifact>`
- §32.67: `urn:pinmarket:accounting:benchmark:artifact:<name>` and related registry identifiers.

The conflict is not safely resolved by choosing the shorter or more attractive string. RFC 8141 distinguishes syntactic resemblance from a valid URN: a URN namespace identifier (NID) must be registered under the applicable process, and the namespace must have consistent assignment and governance. Therefore, neither candidate may be described as a registered/authoritative URN based only on its syntax or appearance in this repository.

JSON Schema Draft 2020-12 identifies a schema resource with a canonical URI in `$id`; the URI is an identifier and is not necessarily a network locator or downloadable URL. This permits a stable HTTPS URI under a domain controlled by the responsible organization, if such a domain and long-term control are confirmed. It does not require inventing a new URN NID solely to identify schemas.

**Recommendation (not approved):**
1. Prefer a stable HTTPS-based canonical URI under an organization-controlled domain for schema `$id` values, provided domain ownership/control and long-term stewardship are verified.
2. Do not use either current `urn:pinmarket...` candidate as an authoritative URN unless the NID registration and namespace governance are completed.
3. Do not silently rewrite historical examples or identifiers. Retain old proposals as superseded design history and, if a canonical identifier is later selected, define an explicit migration/alias policy that never causes two distinct schema resources to share one canonical identifier.
4. Keep retrieval location, canonical schema identity, registry entry identity and release version as distinct concepts.

**Decision required from product owner / responsible organization:** confirm whether a controlled organizational domain exists and may be used as a durable identifier authority, or whether formal URN namespace registration is an intentional requirement. Until that answer and ownership evidence exist, CF-01 remains open and no canonical prefix is selected.

### 32.70.2. CF-02 — Correlation semantics

**Recommendation (not approved):** `correlation_id` is optional metadata across the nine-artifact contract family. It is a tracing/grouping aid, not a business identity, execution identity, idempotency token, causal proof, effect identifier, authorization credential or integrity proof.

The identity roles remain distinct:
- `command_id`: one logical requested operation, stable across retries.
- `attempt_id`: one individual execution/transport attempt.
- `idempotency_scope` + `idempotency_key`: deduplication namespace and key, bound to canonical payload digest and retention policy.
- `outcome_id`: one outcome record.
- `effect_id`: one authoritative committed effect, where an effect exists.
- `causation_ref`: explicit causal predecessor/reference where causation is asserted or required.
- `correlation_id`: optional grouping of related observations or records for tracing.

Rules proposed for review:
1. Absence of `correlation_id` alone must not invalidate an otherwise valid command, outcome, artifact or run.
2. If present, it must conform to the pinned identifier profile and its declared uniqueness scope; lexical validity alone does not prove uniqueness.
3. A correlation group does not imply ordering, causation, transaction atomicity, shared ownership or common financial effect.
4. Causal and identity requirements must be met by explicit references, never inferred from equal correlation values.
5. The §32.65 outcomes-table wording that labels `correlation_id` required must be reconciled to optional, unless a specific suite/operation profile independently requires it with a stated reason.
6. Correlation values must not contain personal, financial or other sensitive payload data; access and retention follow the evidence/telemetry classification.

### 32.70.3. Registry governance model

A registry is a controlled, versioned catalogue of meanings and identifiers. A registry entry is not authoritative merely because a document or producer emits it. The following are proposed logical responsibilities; no individual, team or legal entity is assigned here.

| Logical role | Accountability | Separation / control |
|---|---|---|
| Registry Steward | Maintains registry catalogue, identifiers, lifecycle metadata and release history | Cannot unilaterally approve semantic changes |
| Contract Owner | Owns intended meaning, required fields, lifecycle and compatibility of a contract | Must approve semantic changes |
| Schema Maintainer | Maintains machine-readable structural representation and conformance examples | Cannot broaden semantics beyond approved contract |
| Semantic Reviewer | Reviews cross-field, cross-artifact, lifecycle and reference rules | Independent review for material changes |
| Security/Evidence Reviewer | Reviews trust boundaries, provenance, integrity, redaction and evidence claims | Must not accept self-asserted candidate gate results |
| Release Authority | Authorizes immutable publication of a registry/contract release | Requires recorded approvals and reproducible release evidence |

A single person may temporarily perform more than one operational role in an early project, but material semantic approval and release should have an explicit review trail; where practical, the proposer and approver should be distinct. This is a governance recommendation, not an approved staffing model.

### 32.70.4. Registry entry lifecycle and immutability

Proposed lifecycle:
- **draft:** under discussion; not valid for authoritative production evidence.
- **review:** complete proposal awaiting required independent review.
- **approved:** governance approval recorded, but not yet necessarily published.
- **active:** immutable version published and eligible for new conforming artifacts.
- **deprecated:** not recommended for new artifacts; remains interpretable for historical records.
- **retired:** prohibited for new use after a stated effective date; historical interpretation and verification remain available.

Rules:
1. Published registry versions and entries are immutable. Corrections or semantic changes create a new version or new identifier according to compatibility policy.
2. A deprecation/retirement record includes reason, effective date, successor (if any), migration guidance and historical verification policy.
3. A successor identifier never causes the prior identifier to be reassigned.
4. Registry releases pin dependencies by exact identifier and version; no `latest`, floating aliases or implicit fallback in reproducible evidence.
5. Unknown core identifiers fail closed. Extension identifiers are namespaced and cannot override core meanings.
6. Registry publication records include content digest, release identity, approval evidence and publication timestamp source; a digest alone is not a signature or proof of publisher identity.
7. A registry release must be reproducible from its immutable source and golden conformance vectors.

### 32.70.5. Contract change and compatibility policy

Proposed SemVer interpretation for review:
- **MAJOR:** breaking structural or semantic change, changed meaning, changed requiredness, incompatible lifecycle/identity rule, or incompatible canonicalization/evidence interpretation.
- **MINOR:** backward-compatible addition that does not change the meaning of existing fields or make previously valid records invalid.
- **PATCH:** editorial or clarifying correction that does not change machine interpretation or normative behavior.

A version bump alone does not make a breaking semantic change safe. Compatibility must be evaluated across producers, consumers, historical evidence, registry dependencies, golden vectors and archived bundles. A schema may be structurally backward-compatible while semantically incompatible; both layers require review.

### 32.70.6. Required governance evidence before freeze

Before any canonical namespace or registry is frozen, the record must contain:
- confirmed legal/organizational control of the identifier authority (domain or registered NID);
- named accountable registry steward, contract owners and release authority;
- exact registry identifier/version and immutable content digest;
- approved lifecycle and compatibility/deprecation rules;
- approved identity, uniqueness, correlation and reference semantics;
- golden vectors and independent verification results;
- explicit handling of historical proposed identifiers and any aliases;
- security, privacy, retention and publication-access policy;
- approval record and effective date.

### 32.70.7. §32.70 disposition and next work

| Issue | Current recommendation | Status |
|---|---|---|
| CF-01 namespace | Prefer controlled-domain HTTPS identifiers for `$id` if ownership is confirmed; otherwise assess formal URN registration. Neither existing URN proposal is authoritative. | Open — owner decision and control evidence |
| CF-02 correlation | Optional tracing metadata; never substitutes for identity, idempotency or causation. | Proposed — contract-owner confirmation |
| Registry ownership | Define logical roles and approval separation before release. | Proposed — governance approval |
| Registry lifecycle | Immutable published releases with explicit deprecation/retirement and historical interpretation. | Proposed — governance approval |
| Compatibility | Review structural and semantic compatibility independently; use exact pinned versions. | Proposed — contract-owner approval |

Next sequence:
1. Obtain the identifier-authority decision and evidence for CF-01.
2. Confirm CF-02 optionality and reconcile every required/optional occurrence across §§32.61–32.69.
3. Review registry lifecycle and approval separation with the responsible owner.
4. Continue CF-03–CF-06 as one envelope, lifecycle and finalization review.
5. Update the freeze checklist only when the corresponding owner decisions and evidence exist.

**Non-implementation boundary:** §32.70 creates no machine-readable schema, registry release, validator, harness, database/ORM, benchmark, production journal rule, tax policy, SLO or capacity limit. It does not register a URN, assert ownership of a domain, assign named governance personnel or approve any pending decision.


## 32.71. Envelope, Lifecycle and Finalization Contract Reconciliation (Review Proposal; 2026-11-26)

**Status:** Cross-artifact reconciliation proposal for CF-03 through CF-06, building on §§32.61–32.70. It clarifies a candidate contract topology but does not approve field schemas, lifecycle enums, canonicalization bytes, publication authority, a registry release, or implementation.

### 32.71.1. Design invariants

1. Artifact creation time, business/event time, observation time, stream order and monotonic elapsed time are different facts and must not be conflated.
2. A terminal benchmark execution result is not proof that the evidence bundle has been finalized, verified or published.
3. Once an artifact enters the frozen payload set, its bytes and digest input are immutable. Corrections create a superseding artifact/bundle; they do not rewrite the frozen artifact.
4. A result may identify the intended bundle index by a stable locator and pinned version, but must not embed an index digest if that index includes the result's digest.
5. The index, root statement and detached publication envelope must have non-recursive digest scopes. No object may contain the digest of bytes that themselves include that same digest.
6. Producer claims are inputs to validation, not independent proof. A verifier recomputes lengths, digests, references, lifecycle constraints and root binding from received bytes.

### 32.71.2. CF-03 — Artifact-specific envelopes and timestamp semantics

**Recommendation (not approved):** Define envelope requirements by artifact class, rather than imposing one generic timestamp rule on every JSON object and every NDJSON record.

| Time concept | Meaning | Candidate representation / rule |
|---|---|---|
| Artifact creation time | When a particular immutable artifact representation was created | created_at at the JSON artifact/envelope level where meaningful |
| Requested/event time | When an operation was requested or the domain event is asserted to have occurred | Explicit semantic field such as requested_at or an operation-specific event time |
| Observation time | When a producer or observer actually observed a state/measurement | Explicit observed_at or metric sample time |
| Record/ingestion time | When a record was serialized, appended or accepted by a collector, if distinct and needed | Separate field only where that distinction is material; do not relabel it as event time |
| Stream order | Authoritative order within one stream | Unique stream_sequence scoped to (run_id, stream_id); timestamps do not replace it |
| Monotonic elapsed time | Duration measured from a monotonic clock origin | Non-negative integer elapsed units plus a declared unit/source/profile; never derive from wall-clock subtraction |

Candidate applicability:
- JSON artifacts (manifest, environment, fixture, oracle, result, and bundle-index) may carry artifact-level creation metadata when their creation event is meaningful. Each artifact profile must state whether it is required, optional or not applicable.
- NDJSON command, outcome and metric records should carry their semantic operation/observation/sample times. A generic per-record created_at should not be mandatory merely to make envelopes look uniform.
- If a stream record's append/serialization time is needed for forensic purposes and differs from the event time, represent that distinction explicitly; do not overload requested_at or observed_at.
- Producer identity/version and schema identity/version remain pinned as proposed in §32.65, subject to the eventual artifact-specific profile.
- UTC wall-clock values are for interoperable instants and audit context. They do not establish causality or total order. Stream sequence establishes only the order in its declared stream. Monotonic elapsed values support duration measurement, not cross-process calendar time.
- Clock source, precision, synchronization quality and uncertainty remain evidence metadata to be defined by the relevant profile. A producer must not claim precision unsupported by its clock source.

**CF-03 disposition:** Open for contract-owner approval. Before schema drafting, produce a per-artifact/per-record matrix naming timestamp fields, semantic meaning, requiredness, precision and clock provenance. Do not add a universal created_at requirement by inference.

### 32.71.3. CF-04 — Lifecycle event stream versus terminal result

**Recommendation (not approved):** Keep execution lifecycle history distinct from the terminal execution disposition summarized by result.json.

1. result.json.execution_status represents the final execution disposition only, using the terminal values in the pinned execution vocabulary. Intermediate values such as created, validated or running must not be presented as the final result.
2. If intermediate transitions are required for audit/recovery, record them as an append-only lifecycle event stream. Each event should have its own event identity, stream identity/sequence, transition (from/to), event time and producer provenance according to a versioned profile. Corrections are additional events, not edits to historical events.
3. The lifecycle stream is not automatically a tenth mandatory artifact. Its inclusion, storage form and bundle-profile applicability remain open; the existing nine-artifact family must not silently expand.
4. Command outcome status remains a separate dimension from run execution lifecycle. Operation-specific terminality and unknown-outcome reconciliation remain governed by the operation registry, not inferred from the run's terminal status.
5. Correctness, security, durability, evidence completeness and comparison eligibility remain independent dimensions. A completed execution may have failed correctness or incomplete evidence; no dimension may be promoted merely because another is successful.
6. Bundle publication/finalization status is a separate publication/evidence state. execution_status=completed does not imply that the bundle is sealed, independently verified or eligible for comparison.

**CF-04 disposition:** Proposed reconciliation; contract-owner approval remains open. The exact transition table, event stream profile, event retention and bundle inclusion rules are not frozen.

### 32.71.4. CF-05 — Stable bundle_index_ref and two-phase publication

**Recommendation (not approved):** Treat bundle_index_ref as a stable locator/version reference, not as a digest-bearing reference that must be rewritten after finalization.

Candidate two-phase sequence:

**Phase A — Freeze payload**
1. Allocate the bundle identity, profile/version and a stable index locator/version before payload freeze.
2. Produce all required payload artifacts under the selected bundle profile, including the terminal result.json.
3. In result.json, if bundle_index_ref is present, store only the stable locator and pinned index schema/profile version (plus non-recursive identity metadata as approved). Do not store the final index digest or root digest there.
4. Freeze the payload bytes. Compute and independently verify each payload artifact's byte length and digest over its declared canonical/raw byte scope.

**Phase B — Finalize index and detached binding**
5. Construct bundle-index.json from the frozen inventory: artifact identity, relative path, schema/version, media type, byte length and payload digest, plus the pinned bundle profile and canonicalization profile.
6. Validate exact inventory closure, normalized paths, uniqueness, required/conditional artifact sets and all cross-artifact references.
7. Canonicalize and digest the index payload according to the pinned profile. The index payload must not contain its own final digest.
8. Construct a non-recursive root statement over a precisely specified canonical projection, including the finalized index digest and any required profile/inventory binding. Compute the root digest over those exact bytes.
9. Create the detached publication envelope binding the bundle identity, index locator/version, index digest, root digest, algorithm/canonicalization identifiers, publication identity/time evidence and optional signature/trusted timestamp fields if later approved.
10. Publish the frozen payload, finalized index and detached envelope as one logically sealed bundle. A consumer must reject partial publication as finalized; transport may stage files, but publication state is not final until all required components are present and verified.

The locator may resolve before finalization only as a not-yet-finalized target; successful resolution and digest verification are required for a finalized bundle. The locator/version in the result does not change between phases. If finalization fails, preserve the frozen payload and failure evidence; do not mutate the result to claim success or silently replace bytes.

**CF-05 disposition:** The two-phase topology is a proposed reconciliation. Exact locator syntax, whether the reference is mandatory for each profile, publication atomicity semantics, storage layout and recovery behavior remain open.

### 32.71.5. CF-06 — Detached integrity envelope and non-recursive digest graph

Candidate digest dependency graph:

payload artifact bytes (including result.json) → payload digests → bundle-index.json bytes → index digest → canonical root statement bytes → root digest → detached publication envelope.

Rules:
1. Payload digests cover only the declared immutable payload bytes. The index is not included in its own artifact inventory unless a separately specified non-recursive construction explicitly supports it; the recommended baseline is that the index describes payload artifacts and is digested separately.
2. The index digest covers the exact canonical index bytes under its pinned canonicalization profile. The index does not contain its own digest.
3. The root statement is a separately defined canonical object/projection that binds the index digest and required bundle/profile identity. Its exact fields, ordering, byte representation and digest algorithm must be pinned. It must not contain its own root digest.
4. The detached envelope contains the index digest and root digest, plus the agreed identity/profile/publication metadata. It is excluded from both the index digest and root-digest preimage. It must not be included in a digest that it then embeds.
5. The detached envelope's own integrity/authenticity treatment is a separate question: a digest can detect changes only when the expected digest is obtained from a trusted channel; it does not by itself prove publisher identity or trusted time. Signature and trusted timestamp requirements remain open by evidence classification.
6. A verifier must reconstruct every digest from received bytes, validate the graph and compare the detached binding. It must not trust a producer-supplied verified flag, digest, byte length or finalized flag without recomputation.
7. Any change to a frozen payload artifact, index, root statement or detached envelope invalidates the affected downstream bindings. The correction path is a new/superseding immutable publication, retaining the previous failed or superseded evidence according to retention policy.

The B01 construction in §32.67 is compatible as a candidate shape only insofar as the exact root preimage includes the index digest and excludes the detached envelope and root digest. Its synthetic digest placeholders do not prove a real bundle. The final profile must reconcile this graph with the precise root bytes and inventory rules; no additional digest layer may be assumed.

**CF-06 disposition:** Open. The non-recursive dependency graph is recommended, but detached envelope fields, exact root projection, canonical byte scope, algorithm agility, signing/trusted-time policy and publication authority require approval.

### 32.71.6. Consolidated CF-03–CF-06 decision matrix

| Conflict | Recommended resolution | Status / approval needed |
|---|---|---|
| CF-03 timestamp envelope | Artifact-specific timestamp profiles; distinguish event, observation, record creation, stream order and monotonic duration | Open — contract owner and evidence reviewer |
| CF-04 lifecycle/result | Append-only lifecycle history if required; terminal execution status in result; publication state separate | Proposed — contract owner |
| CF-05 index reference | Stable locator/version in result; freeze payload before index; never back-patch result with final digest | Proposed — bundle/contract owner |
| CF-06 integrity envelope | Payload → index → root statement → detached envelope; no self-reference; independent recomputation | Open — security/evidence and publication authority |

### 32.71.7. Freeze-gate consequences and next work

Before any authoritative schema or implementation:
- approve the timestamp matrix and clock evidence/precision profile;
- decide whether lifecycle events are needed and, if so, their versioned stream and bundle inclusion;
- approve the stable index locator/version contract and failure/recovery semantics;
- publish exact canonical root preimage and detached envelope field/byte definitions;
- verify positive and mutation vectors for missing index, changed payload, altered index, wrong locator/version, root mismatch, envelope tampering, partial publication and attempted self-reference;
- independently reproduce canonical bytes/digests in at least two implementations where the selected profile requires cross-language interoperability;
- assign contract, bundle, security/evidence and release authority roles before freezing.

**Non-implementation boundary:** §32.71 creates no schema, registry release, lifecycle stream, validator, harness, fixture, benchmark, cryptographic signing service, database/ORM, production journal rule, tax policy, SLO or capacity limit. CF-03–CF-06 remain proposals/open owner decisions. CF-01, CF-02 and CF-07–CF-10 remain governed by §§32.69–32.70 and are not resolved here.

**Next:** §32.72 should build a concrete adversarial finalization and timestamp/lifecycle mutation matrix, cross-checking every case against G01–G16 and V01–V21 without drafting authoritative schemas or assuming unapproved field names.


## 32.72. Adversarial Finalization and Timestamp/Lifecycle Mutation Matrix (Review Proposal; 2026-11-26)

**Status:** Adversarial test-design increment cross-checking §§32.63, 32.66 and 32.71. It reuses G01–G16 and V01–V21; local A72-* labels organize additional combinations and are not registry IDs. No schema, validator, harness, fixture, test execution or implementation is created or claimed.

### 32.72.1. Reconciliation constraints

- Preserve the L0–L6 validation separation in §32.63: safe intake; structural schema; cross-artifact references; canonicalization/integrity; domain semantics; evidence gates; comparison policy. A later-layer pass cannot repair an earlier-layer failure.
- Preserve the detailed §32.66 root preimage: index schema ID/version, index digest, canonicalization profile/version and sorted artifact descriptors (ID, relative path, media type, schema ID/version, byte length and digest).
- The detached publication envelope remains outside the root preimage and binds the resulting index/root digests.
- The nine-artifact baseline remains unchanged. Lifecycle history is not a tenth mandatory artifact unless an approved bundle profile explicitly adds it.
- result.json may reference the index by stable locator and pinned schema/profile version; it must not contain the final index/root digest when the index includes result.json.
- Execution completion, command terminality, correctness, security, durability, evidence completeness, comparison eligibility and bundle publication are independent dimensions.
- Existing G/V identifiers retain their meanings. A72-* labels are local groupings only.

### 32.72.2. Adversarial finalization matrix

| Local scenario | Attack / mutation | Expected verifier behavior | Existing coverage |
|---|---|---|---|
| A72-01 | Required artifact omitted from index/package | Reject inventory closure; bundle not finalized | V01, G10, G16 |
| A72-02 | Unclassified extra file, duplicate normalized path or unsafe path | Reject unexpected/duplicate inventory entry; never silently ignore | V01, G10, G16; L0/L3 |
| A72-03 | Artifact bytes changed after digest/length calculation | Recompute exact bytes and reject mismatch; retain received evidence | V02, G10, G16 |
| A72-04 | Index path, ID, schema version, length or digest altered | Reject index digest or inventory/reference verification | V02, V20, G10, G16 |
| A72-05 | Index embeds its own final digest in bytes covered by that digest | Reject recursive/self-referential construction | V03, G16 |
| A72-06 | Result embeds final index/root digest while index includes result digest | Reject circular binding; stable locator/version remains allowed | V03, V19, G16 |
| A72-07 | Root preimage's index digest, sorted inventory, length, schema identity or canonicalization profile altered | Recompute canonical root bytes and reject mismatch | V20, V02, G10, G16 |
| A72-08 | Detached envelope's index/root digest, bundle identity or bound metadata altered | Reject detached binding; report signature/authenticity separately if later approved | V20, G10, G16 |
| A72-09 | Envelope is included in root preimage while embedding that root digest | Reject recursive graph; envelope remains outside scopes it binds | V03, V20, G16 |
| A72-10 | Stable locator resolves to a different index, bundle, version or path | Reject cross-reference/version mismatch; resolution alone is not finalization | V01, V03, V20, G16 |
| A72-11 | Crash/interruption after payload freeze, index, root or envelope but before complete publication | Treat as staged/incomplete, never finalized; retry cannot rewrite frozen bytes | V01, V02, V20, G10, G13, G16 |
| A72-12 | Producer asserts finalized/verified while a required object is missing or invalid | Independently recompute and fail closed; producer assertion has no authority | G10, G13, G16; V01–V03, V20 |
| A72-13 | Corrected artifact overwrites prior published bytes or loses predecessor link | Reject in-place mutation; require a new immutable superseding publication | V12, G07, G10, G16 |
| A72-14 | Execution completed while oracle failed or mandatory security/durability/evidence is missing | Preserve execution terminality; correctness/evidence gates fail or become inconclusive and comparison is ineligible | G10, G13, V01, V06, V07, V20 |
| A72-15 | Lifecycle event duplicated, missing, out of sequence or transition-invalid | Apply only an approved stream profile; reject invalid sequence/transition; missing required history is incomplete | V09, G13, G14; transition rules open |
| A72-16 | Wall-clock timestamps contradict authoritative stream sequence/causation | Preserve sequence/causation order; never infer order from wall-clock alone | V15, G13, G14 |
| A72-17 | Timestamp precision exceeds declared clock capability | Reject unsupported precision claim or downgrade timing conclusion to inconclusive | V16 |
| A72-18 | Event time, observation time and artifact/record creation time are substituted for one another | Reject when approved profile requires distinction; otherwise record a contract blocker, not a guessed mapping | V15, V16; CF-03 |
| A72-19 | Negative elapsed duration, monotonic clock reset, unit mismatch or invalid origin | Reject duration evidence; never derive monotonic duration from wall-clock subtraction | V09, V16; CF-03 |
| A72-20 | Lifecycle history terminal state contradicts result, or required terminal result is absent | Reject/inconclusive under approved profile; never rewrite history to match result | G13, G14, V09; CF-04 |
| A72-21 | Unknown core lifecycle status/transition or unpinned profile version | Structural/version failure; extension requires explicit policy | G01, V08 |
| A72-22 | Run is complete but an operation remains pending/unknown without authoritative resolution | Run may be terminal; operation remains unresolved and affected correctness/eligibility cannot pass | G08, G14, V21 |
| A72-23 | Duplicate JSON keys, invalid UTF-8, noncanonical bytes, malformed NDJSON delimiters or inconsistent canonicalization version | Reject before digest comparison or mark unsupported profile | V02, V03, V08, V09, G10, G16 |
| A72-24 | Structural validation passes but reference, digest, oracle or evidence gate fails while producer reports aggregate pass | Preserve layer-specific failures; recompute aggregate status; later layer cannot override earlier failure | G09, G10, G13, V06, V10, V20 |

"Reject" means invalid for the claimed purpose, not delete. Retain received bytes and verifier report under the applicable retention policy. Where a profile is not approved (for example lifecycle continuity or timestamp requiredness), record a freeze blocker rather than inventing a validation rule.

### 32.72.3. G01–G16 coverage crosswalk

| Golden case | Relevance |
|---|---|
| G01 | Contract/envelope preconditions and unknown core vocabulary (A72-21) |
| G02 | Deterministic fixture identity/digest is an upstream precondition; regeneration cannot mask later mutation |
| G03 | Retry identity/effect uniqueness remains independent of finalization |
| G04 | Changed payload under reused idempotency key cannot be disguised by repackaging |
| G05 | Atomic financial invariant remains independent from publication |
| G06 | Synthetic journal arithmetic/lineage remains in frozen oracle evidence |
| G07 | Correction lineage and original immutability (A72-13) |
| G08 | Pending/unknown operation resolution (A72-22) |
| G09 | Independent oracle/evidence adapter; candidate cannot certify its own evidence |
| G10 | Payload/index/root integrity and retention (A72-01–A72-14, A72-23) |
| G11 | Valid bundle may still be comparison-ineligible due to unequal environment controls |
| G12 | Bundle validity cannot cure statistically insufficient evidence |
| G13 | Independent execution/evidence/security/correctness gates (A72-11, 12, 14–16, 20) |
| G14 | Unknown operation outcome remains unresolved (A72-15, 16, 20, 22) |
| G15 | Exact decimal lexical/scale semantics are unaffected by packaging |
| G16 | Two-phase publication, stable references and non-recursive digest graph (A72-01–14, 23) |

G01–G16 are complementary golden cases, not a substitute for adversarial mutation tests. G02–G09 and G11–G12 primarily protect upstream semantic evidence.

### 32.72.4. V01–V21 coverage crosswalk

| Mutation | §32.72 application |
|---|---|
| V01 | A72-01, 02, 10, 11, 12 |
| V02 | A72-03, 04, 07, 11, 13, 23 |
| V03 | A72-05, 06, 09, 10, 23 |
| V04 | Retain upstream idempotency mutation; repackaging must not erase conflict |
| V05 | Retain outcome-lineage mutation; outcome references remain valid before publication |
| V06 | A72-14, 24 |
| V07 | A72-14; comparison gate remains independent of sealing |
| V08 | A72-10, 21, 23 |
| V09 | A72-15, 19, 20, 23 |
| V10 | A72-24; oracle expected facts remain independent |
| V11 | Retain exact monetary representation mutation; packaging cannot normalize invalid facts |
| V12 | A72-13 |
| V13 | Retain optional correlation omission when explicit causal identities exist |
| V14 | Retain prohibition on correlation substituting for command/effect identity |
| V15 | A72-16, 18 |
| V16 | A72-17, 19 |
| V17 | Retain exact lexical decimal scale |
| V18 | Retain rejection of float/exponent/negative-zero monetary representations |
| V19 | A72-06 |
| V20 | A72-07, 08, 09, 10, 11, 12 |
| V21 | A72-22; recovery horizon/idempotency binding remains upstream |

No V identifier is redefined. A72-* labels are local scenario groupings, not global registry identifiers.

### 32.72.5. Conceptual finalization states (not frozen enums)

1. Payload preparation: artifacts are produced; no finalized claim is possible.
2. Payload frozen: membership/bytes fixed; payload digests and lengths reproducible.
3. Index prepared: index describes frozen inventory and has no self-reference.
4. Root bound: canonical root preimage binds exact index digest and sorted descriptors from §32.66.
5. Detached attestation prepared: envelope binds index/root identity and approved publication metadata while remaining outside the scopes it binds.
6. Published/sealed: all required objects are visible as one logically complete publication and an independent verifier confirms inventory, references, digests and root.
7. Rejected/abandoned/superseded: failed attempt remains preserved; correction creates a new publication identity/version linked to predecessor.

Crash/retry must be safe at every boundary. Identical frozen inputs may reproduce deterministic outputs; changed inputs require a new immutable publication. Persistence/atomicity mechanism remains outside this architecture-only section.

### 32.72.6. Timestamp and lifecycle freeze questions

Before schema drafting, owners must decide:
- For each of the nine artifacts and any approved optional lifecycle stream, which semantic timestamps are required, optional or not applicable.
- Whether created_at denotes artifact representation creation, record serialization or another explicitly named event; meanings cannot be overloaded.
- RFC 3339 UTC Z lexical profile, fractional precision, clock source, synchronization/uncertainty evidence and permitted precision claims.
- Stream identity/sequence scope, whether continuity or only uniqueness/strict increase is required, and how gaps are represented.
- Monotonic clock origin, unit, reset behavior and cross-process comparability.
- Whether lifecycle history is required for any named suite; if optional, which profiles may omit it without claiming audit completeness.
- Authoritative transition graph and reconciliation with terminal result.
- Retention/privacy rules for lifecycle and failed-publication evidence.

Until approved, tests may identify these as freeze blockers but must not invent universal requiredness or transition vocabularies.

### 32.72.7. Acceptance and next step

Owner review requires: explicit attack/expected behavior/mapping for each A72 scenario; consistency with §32.66 root preimage and §32.71 detached-envelope boundary; no partial publication represented as finalized; independent status dimensions; separation of wall-clock, stream sequence and monotonic duration; preservation and explicit supersession of failed/changed packages; and unresolved profile rules recorded as owner decisions.

**Next:** §32.73 should review publication/recovery trust boundaries and evidence retention: producer versus storage/repository versus independent verifier authority; partial uploads, retries, concurrent publication and supersession; retention and privacy-preserving redaction. Reuse G/V identifiers unless a genuinely new normative test family is approved.

**Non-implementation boundary:** §32.72 creates no schema, registry release, validator, harness, fixture, benchmark run, publication/signing service, database/ORM, production journal policy, tax treatment, SLO or capacity limit.


## 32.73. Publication/Recovery Trust Boundary and Evidence Retention Model (Architecture Proposal; 2026-11-26)

**Status:** Architecture-only proposal extending §§32.66–32.72. It separates producer, storage/repository and independent-verifier authority; defines technology-neutral publication, retry, concurrency, supersession and retention invariants. It does not select a storage product, deployment topology, cryptographic profile, retention duration or legal policy. No implementation or contract freeze is authorized.

### 32.73.1. Trust domains and authority separation

| Actor | Owns / may assert | Must not be trusted to assert alone | Required evidence / boundary |
|---|---|---|---|
| Producer | Source execution, artifact generation, declared inputs/environment, proposed bundle identity and upload intent | Independent correctness, final inventory closure, storage durability, publisher authenticity, final verification or comparison eligibility | Producer identity/version, pinned profile/schema references, declared artifact inventory, exact bytes/lengths/digests, execution provenance and upload-session identity |
| Storage / Repository | Receipt of bytes, assigned immutable object/version locator, storage-side checksum/length, staging/commit operations and storage event records | Financial/domain correctness, oracle independence, semantic validity, producer authorization beyond its own access-control decision, or truth of a producer's finalized flag | Receipt records, immutable version identifiers, object metadata, conditional-write/CAS result, access-control decision, retention/hold state and storage audit trail |
| Independent Verifier | Its own validation report, recomputed digests, supported-profile decision, evidence-gate findings and verification time/context | Producer claims, repository labels, unverified signatures, unpinned schemas/keys, or unsupported algorithms | Read-only retrieval, independently obtained trust roots/profile versions, exact received bytes, verifier identity/version, validation-layer results and report digest |

**Separation rules:**
1. Producer output is an assertion plus evidence, not a verdict. A producer-supplied `verified`, `sealed`, `durable` or `eligible` field never substitutes for independent verification.
2. Storage is a byte-preservation and publication substrate. A successful upload/receipt proves only what the storage receipt explicitly attests; it does not prove semantic correctness or authorship.
3. Independent verification must be read-only with respect to the publication under review. A verifier may emit a separate report, but must not repair or rewrite the candidate bundle.
4. A single operator or deployment may perform multiple roles only if authorization, credentials, logs and evidence make the role transitions explicit. Where the evidence classification requires independence, the same principal/credential cannot self-approve its own producer output.
5. Role separation is logical and technology-neutral; it does not mandate three services, databases, companies or physical operators.

### 32.73.2. Trust chain and evidence classes

Candidate trust chain:
- **Producer provenance:** who/what generated the artifacts, under which pinned software/profile and declared environment.
- **Transport/receipt evidence:** which bytes the repository accepted, under which upload/session and object versions.
- **Repository preservation evidence:** whether the referenced immutable versions remain retrievable and whether retention/hold controls apply.
- **Integrity evidence:** independently recomputed byte lengths, artifact digests, index digest and root binding.
- **Authenticity evidence:** publisher/verifier identity bound by an approved trust mechanism, if required for the claimed evidence class.
- **Semantic evidence:** schema/reference/domain/oracle checks performed independently of the candidate producer.
- **Disposition evidence:** separate results for execution, correctness, security, durability, evidence completeness, comparison eligibility and publication state.

A SHA-256 digest detects a mismatch only when compared with a trusted expected value; it does not establish who produced the bytes, when they existed, whether storage retained them, or whether their contents are correct. A storage receipt similarly does not prove that the producer was authorized to make the underlying domain assertion. Signatures, trusted timestamps, transparency logs, independent witnesses and key-distribution mechanisms are candidate controls only; selection and required assurance level remain open under CF-06/§72.

Trust bootstrap must not depend solely on metadata contained in the bundle being verified. The verifier needs an independently provisioned or authenticated source for supported schema/profile versions, algorithm policy, trust anchors, revocation state and verifier software. Unknown or revoked core profiles/keys fail closed for the claimed assurance level; unsupported but structurally readable evidence may be retained and classified as unsupported/inconclusive rather than silently accepted.

### 32.73.3. Candidate publication protocol and visibility boundary

**Recommendation (not approved):** use an immutable staged-publication protocol with a single explicit logical commit/visibility point.

1. **Allocate:** create a publication identity and upload session bound to producer identity, bundle identity, pinned profile/version, expected inventory and idempotency scope. Allocation is not publication.
2. **Stage:** upload each declared artifact to a non-public staging namespace. Each accepted object receives an immutable object/version locator and storage receipt. Repeated identical chunk/object uploads may be acknowledged idempotently; a conflicting byte sequence under the same immutable object identity must be rejected.
3. **Close inventory:** compare the complete staged inventory against the declared bundle profile and index: required objects present, conditional objects justified, no unclassified extras, duplicate normalized paths or substituted object versions.
4. **Finalize evidence:** construct/freeze the index, root statement and detached envelope according to the approved non-recursive digest graph. All referenced object versions must be fixed before the finalization decision.
5. **Verify before visibility:** run the required independent checks against the exact staged versions. The producer's own checks may be included as provenance but cannot satisfy a required independent-verifier gate.
6. **Commit:** publish one immutable commit/seal record (or an equivalent atomic conditional publication operation) that binds publication identity, exact inventory/object versions, index/root digests and required verifier disposition. This record is the logical visibility point.
7. **Read:** consumers resolve a publication only through its committed identity and pinned object versions. A staged session, upload-complete flag, locator resolution or producer assertion is not a committed publication.

The underlying store may require multiple writes and may not offer a multi-object transaction. The architecture therefore requires **logical atomic visibility**, not necessarily a physical multi-object transaction: consumers must see either no committed publication or the complete committed inventory. If the selected storage cannot provide an atomic marker/conditional create or equivalent, an append-only commit record with independently verifiable completeness may be evaluated. The concrete primitive and its consistency guarantees must be proven before implementation.

### 32.73.4. Retry, idempotency and crash recovery

- Distinguish `upload_session_id`, `publication_id`, object/version identity and the idempotency key. They have separate scopes and must not be replaced by `correlation_id`.
- Retrying the same operation with the same idempotency scope/key and identical immutable input must return or recover the same logical result; it must not create duplicate committed effects.
- Reusing the same key with a different declared inventory, digest, profile or publication intent is a conflict, not a new version and not permission to overwrite.
- A retry after lost acknowledgement must query the authoritative session/commit state before issuing a new publication. Absence of an acknowledgement is not proof that commit failed.
- Interrupted sessions remain staged/incomplete. Recovery re-reads accepted object versions and recomputes lengths/digests; it must not trust local progress counters or producer memory.
- Finalization can resume only when all frozen inputs are byte-identical and the pinned profile/algorithm/trust policy remains supported. Changed inputs require a new publication identity and explicit predecessor/supersession relation.
- Orphan staging cleanup is a retention-controlled process. It must not delete committed objects, evidence under legal hold, or objects still referenced by a valid publication. Cleanup itself requires an auditable disposition.

**Crash boundaries to prove:** after allocation; during/after each object upload; after inventory closure; after index/root/envelope creation; after independent verification; immediately before commit; after commit but before acknowledgement; and during consumer resolution. For every boundary, recovery must distinguish incomplete, committed, rejected, expired and superseded states without guessing.

### 32.73.5. Concurrent publication and race handling

1. Commit creation must be conditional on publication identity and expected immutable inputs. Two concurrent finalizers for the same publication and same root may converge idempotently on one commit record.
2. Two finalizers for the same publication identity but different roots/inventories must produce a conflict; neither may overwrite the other or win by last-write-wins.
3. A publication identity must be unique within its approved producer/tenant/authority scope. The exact uniqueness scope remains a registry decision.
4. A stable human-friendly alias such as `latest` may be a convenience pointer only. It is mutable, non-authoritative and must never replace a pinned publication/version reference in evidence or lineage.
5. Supersession is a new immutable publication with an explicit predecessor reference and reason. It does not mutate, erase or silently revoke the predecessor. Whether a predecessor remains usable for a particular purpose is a separate policy disposition.
6. A race between verification and commit must not permit different bytes to be committed after verification. The commit must bind the exact immutable object versions and root that the verifier read; otherwise verification must be repeated against the committed versions.
7. Concurrent retention/deletion, legal-hold placement and publication commit require a defined serialization/precedence rule before implementation. A hold that becomes effective before deletion must prevent deletion; exact ordering and authority remain open.

### 32.73.6. Supersession, correction and immutable lineage

- A failed, abandoned, expired or rejected attempt remains distinguishable from a successful publication; it is not relabeled as successful after mutation.
- A corrected package receives a new publication identity/version, fresh digests and a new independent verification report.
- The new publication may reference a predecessor publication and a controlled reason code (correction, re-run, profile migration, key/algorithm rotation, privacy-redacted derivative or other approved class).
- The predecessor link is an assertion that must be checked for existence, authority and allowed relation; it does not prove the new package is correct.
- No mutable pointer is the sole record of which publication supersedes another. Lineage is append-only or otherwise independently reconstructible from immutable records.
- Revocation/withdrawal of a publication, if required, is a separate signed/audited disposition event. It must not rewrite historical bytes or erase the original verification report.
- A superseding publication does not automatically inherit the predecessor's approval, verifier report, signature validity, retention class or comparison eligibility.

### 32.73.7. Evidence retention, deletion, legal hold and privacy

Retention must be defined by evidence class and purpose rather than by one assumed universal duration. Candidate classes include raw producer artifacts, staged incomplete uploads, committed bundles, verifier reports, storage receipts/audit records, trust/key metadata, supersession lineage and redacted derivatives. Required duration, jurisdiction, data-controller role and legal basis remain open.

**Candidate controls:**
1. Collect the minimum personal, commercial and operational data required for the declared benchmark/evidence purpose. Synthetic evidence should be preferred where real records are not necessary.
2. Separate access to payload contents from access to publication metadata, verifier reports and operational logs. Apply least privilege and record access to sensitive evidence.
3. Define retention start events, retention periods, review/expiry, deletion authority, backup/replica propagation and evidence of deletion per class. Do not infer a period from technical convenience.
4. Legal hold must be an explicit, scoped and auditable state with an identified authority, reason/reference, effective time and release event. Hold blocks applicable deletion/cryptographic-erasure operations; the exact precedence and jurisdictional requirements require legal review.
5. Deletion must not be represented as successful until the policy-defined stores/replicas/backups and derived copies have been addressed. Where complete erasure cannot be immediately proven, report the residual scope and status honestly.
6. Privacy redaction must never edit a previously published immutable artifact in place. Create a new redacted derivative publication with its own identity, digests, verifier report and explicit lineage to the source, while restricting access to the original under the applicable policy.
7. A redaction manifest may describe removed fields/categories and the transformation profile, but must not disclose the sensitive values it removes. Whether the manifest may retain source digests, identifiers or field-level proofs depends on re-identification risk and legal requirements.
8. Hashes, signatures, stable identifiers and lineage metadata can themselves be personal or commercially sensitive when linkable. They are not automatically anonymous; apply the same classification and access/retention review.
9. Cryptographic erasure/key destruction is only a candidate mechanism. It can make encrypted evidence unavailable but does not by itself prove all plaintext copies, caches, exports or backups were erased, and may destroy reproducibility. It requires key hierarchy, backup and legal-hold analysis.
10. If law or policy requires deletion of source evidence, preserve only the minimum permitted deletion/hold disposition record. Do not claim full reproducibility or verifiability after required source bytes have been destroyed.

Retention and privacy policy must preserve the distinction between integrity and availability: a digest may remain mathematically verifiable only if the bytes and required trust material remain available. A retained digest without its source bytes is not a reproducible evidence bundle.

### 32.73.8. Threat and failure review

| Threat / failure | Required response |
|---|---|
| Producer claims success with missing or altered objects | Independent inventory/digest recomputation; no commit |
| Storage acknowledges upload but later serves substituted bytes | Pin immutable object versions; re-hash on retrieval; storage receipt is not semantic proof |
| Storage loses an object after commit | Durability incident/disposition; do not silently reconstruct or mark healthy; recovery from verified replica creates an auditable restoration event |
| Verifier uses attacker-controlled schema/key/profile from bundle | Bootstrap trust independently; reject unsupported/untrusted profile for claimed assurance |
| Two finalizers race with different roots | Conditional commit conflict; preserve both attempt evidence; no last-write-wins |
| Acknowledgement is lost after commit | Query commit identity and exact root; idempotently return existing committed state |
| Retention worker deletes held or referenced evidence | Hold/reference-aware serialization and auditable denial; deletion cannot outrun commit/hold ordering |
| Redaction mutates original evidence or leaks removed values through metadata | New derivative publication; privacy review of manifest and lineage metadata |
| Key is revoked or algorithm becomes unsupported | Re-evaluate evidence under pinned policy; preserve historical report and issue a new disposition, not silent reinterpretation |
| Repository and verifier collude or share compromised credentials | Independent trust anchor, separate credentials/logging and evidence-class-specific external review; residual risk documented |

### 32.73.9. Owner decisions and implementation gates

Before implementation, owners must approve: (a) evidence assurance classes and required role independence; (b) producer/storage/verifier identity and authorization model; (c) trust bootstrap, key/signature/timestamp and revocation policy; (d) storage immutability/versioning and logical commit primitive; (e) idempotency scopes and retry/recovery horizons; (f) concurrency/CAS and supersession semantics; (g) retention classes, durations, deletion and legal-hold authority; (h) redaction and derivative-lineage policy; (i) audit access, privacy and incident response; and (j) independent verification support/version policy.

**Non-implementation boundary:** §32.73 creates no schema, registry release, upload API, storage adapter, publication service, verifier, signature/key service, retention worker, database/ORM, test harness or executable test. It does not select cloud/on-premises storage, object-store semantics, database, cryptographic algorithm beyond previously discussed candidate digest references, legal retention duration, Iranian legal interpretation, production accounting policy, SLO or capacity limit.

**Next:** §32.74 should consolidate the publication trust/recovery model into an evidence assurance and control-ownership matrix, including role-collision analysis, trust-bootstrap failure cases, commit primitive proof obligations and retention/redaction decision dependencies. Keep all choices provisional until the relevant owner decisions are explicit.


## 32.74. Evidence Assurance & Control-Ownership Matrix (Architecture Proposal; 2026-11-26)

**Status:** Architecture-only consolidation of §§32.63, 32.66–32.73. This section converts the prior publication/recovery and evidence-retention proposals into explicit assurance classes, control owners, failure dependencies and proof obligations. It does not approve a storage technology, signature profile, retention duration, legal interpretation, implementation or production contract.

### 32.74.1. Assurance classes

The following classes are proposed as a vocabulary for deciding what a published evidence package is actually allowed to claim. They are intentionally separate; passing one class never implies passing the others.

| Class | Claim boundary | Minimum evidence | Independent dependency |
|---|---|---|---|
| E0 — Received | A repository accepted a particular byte/object submission | receipt/session ID, object version, byte length and repository event | repository evidence |
| E1 — Integrity-preserved | Retrieved bytes match the pinned artifact/index/root digests | independently recomputed digests, canonicalization/profile version and pinned object versions | independent verifier |
| E2 — Authenticated origin | The claimed producer/publisher identity is bound to the evidence under an approved trust mechanism | identity binding, approved signature/attestation or equivalent, trust-anchor/version and revocation state | independent trust bootstrap |
| E3 — Structurally valid | Required structures, schemas, references and canonicalization rules pass | version-pinned schema/profile, structural/reference report and exact inputs | independent verifier |
| E4 — Semantically valid | Domain-level assertions and oracle/evidence gates pass | independent semantic/oracle evaluation and disposition | independent verifier/oracle |
| E5 — Reproducible | Another supported verifier can reproduce the required evidence result from retained inputs and pinned rules | retained bytes, schemas/profiles, vectors/oracles, software/support metadata and deterministic reproduction report | independent reproduction |
| E6 — Published/sealed | The package is committed as an immutable, complete publication under the approved publication protocol | commit record, complete inventory, exact root/index/object versions and required verification dispositions | repository + required verifier |
| E7 — Comparable/eligible | The evidence is fit for a specific comparison or decision purpose | all applicable lower-level gates plus approved comparison policy/profile and absence of disqualifying conditions | independent comparison gate |

**Important:** E0–E7 are candidate assurance labels, not frozen registry values. A profile may require only a subset. A failed higher class does not erase lower-level facts: for example, a byte-preserving receipt can remain E0 even when semantic validation fails.

### 32.74.2. Control ownership matrix

| Control | Primary owner | Independent challenge | Producer contribution | Repository contribution | Verifier contribution |
|---|---|---|---|---|---|
| Artifact generation | Producer | Verifier may inspect provenance | exact bytes + provenance | receive only | recompute/read |
| Declared inventory | Producer | Verifier | declaration | receipt | closure check |
| Object/version immutability | Repository | Verifier | consume locator | enforce/publish evidence | re-read and compare |
| Canonicalization | Contract/Registry owner | Verifier | apply pinned profile | preserve bytes | independently reproduce |
| Digest/root computation | Verifier for assurance claim | second verifier/profile review where required | provide candidate values | preserve referenced bytes | recompute |
| Publisher identity | Security/Trust owner | Verifier | authenticated credential | access-control evidence | validate trust chain |
| Schema/profile trust bootstrap | Registry/Trust owner | independent security review | reference pinned version | serve only approved metadata where authorized | obtain independently |
| Semantic oracle | Oracle/Domain owner | Independent reviewer | candidate facts | preserve evidence | execute independent oracle |
| Publication commit | Repository | Independent verifier/audit | request commit | enforce conditional commit | verify bound versions |
| Recovery/idempotency | Repository/Protocol owner | Adversarial verifier | retry with same scope/key | resolve authoritative state | test/reconcile |
| Supersession lineage | Publication owner | Verifier | predecessor assertion | preserve immutable relation | validate relation |
| Retention/legal hold | Evidence/Legal owner | Audit/Privacy review | classify/declare sensitivity | enforce lifecycle | report availability/limitations |
| Redaction | Privacy/Evidence owner | Independent privacy review | request derivative | preserve source and derivative boundaries | verify derivative lineage |
| Final assurance disposition | Independent Verifier | second-line/independent review where required | cannot self-award | cannot self-award | issue scoped report |

No single row grants an actor authority to manufacture the evidence required to prove its own contested claim.

### 32.74.3. Role-collision analysis

Logical role separation is insufficient if the same credential can silently perform conflicting actions. The minimum collision analysis is:

- **Producer + Verifier:** highest self-certification risk. If permitted operationally, the resulting report cannot be treated as independent assurance for any class requiring independence.
- **Producer + Repository administrator:** risk of altering accepted bytes, metadata or visibility state. Repository audit must distinguish producer intent from administrative mutation.
- **Repository + Verifier:** risk that storage labels become the verifier's trust source. Verification must recompute against retrieved immutable versions and bootstrap critical trust data independently.
- **Verifier + Registry/Trust administrator:** risk of changing the rules immediately before verification. Profile/key/version changes must be versioned, auditable and subject to release/approval controls.
- **Evidence/Legal administrator + Repository deletion operator:** risk of deleting held evidence. Hold state and deletion authorization require separate, auditable authority.
- **One human operator performing all roles:** not automatically prohibited, but any claimed independence must be downgraded unless the relevant controls provide genuine credential, authorization, evidence and review separation.

Role collision is therefore a **claim-scope issue**, not merely a deployment-topology issue.

### 32.74.4. Trust-bootstrap failure matrix

| Failure | Safe classification |
|---|---|
| Bundle references an unknown schema/profile | Not E3–E7; retain as unsupported/inconclusive evidence if policy permits |
| Bundle contains its own untrusted trust anchor | Do not use it as sole trust bootstrap |
| Required key is revoked/expired under the applicable policy | Authentication claim must be re-evaluated; historical bytes/report are not silently rewritten |
| Algorithm is no longer approved | Re-evaluate against the pinned historical policy and current policy; do not silently upgrade the historical claim |
| Verifier software is unsupported or materially changed | Do not claim E5 until the supported implementation/profile is established |
| Repository locator resolves to different bytes/version | Integrity failure; no E1/E6 claim for the substituted content |
| Verifier cannot access required retained source bytes | Reproducibility may be unavailable even if a digest remains recorded |
| Oracle is supplied only by the producer for a claim requiring independence | Semantic assurance is incomplete |

### 32.74.5. Commit primitive proof obligations

Before any implementation chooses a storage primitive, the following must be demonstrated with adversarial tests:

1. **Atomic visibility:** no reader can resolve a committed publication to a partial inventory.
2. **Conditional uniqueness:** two commits for the same publication identity cannot both succeed with different roots.
3. **Idempotent retry:** replay after lost acknowledgement converges to the same commit result.
4. **Changed-input rejection:** same idempotency key with changed digest/inventory/profile is a conflict.
5. **Version pinning:** a committed object reference cannot silently resolve to substituted bytes.
6. **Crash recovery:** every §32.73 crash boundary yields an explicit recoverable state.
7. **Commit/retention ordering:** deletion cannot invalidate a publication that has already crossed the policy-defined commit/hold boundary.
8. **Supersession safety:** a correction cannot mutate the predecessor or inherit its assurance automatically.
9. **Read consistency:** stale replicas/caches cannot be mistaken for authoritative committed state.
10. **Audit completeness:** every state transition needed to reconstruct publication lineage has a durable, access-controlled record.

These are proof obligations, not test results. No primitive has yet been selected.

### 32.74.6. Retention/redaction dependency matrix

| Decision | Depends on | Must preserve |
|---|---|---|
| Retention duration | evidence class, purpose, jurisdiction, legal basis | required reproducibility and audit scope |
| Legal hold | authority, scope, effective/release events | held source and necessary lineage |
| Deletion | expiry/authorization + hold/reference checks | truthful deletion disposition |
| Redaction | privacy risk + permitted disclosure | derivative integrity and source lineage |
| Cryptographic erasure | encryption architecture + legal policy + backups | only the assurance that remains supportable |
| Backup deletion | backup topology + retention policy | no false claim of complete erasure |
| Hash/identifier retention | re-identification and commercial sensitivity review | minimum necessary linkage |
| Historical verification report | evidence availability + policy | distinction between past report and current assurance |

A digest alone does not preserve reproducibility after the underlying evidence is lawfully destroyed. Conversely, retaining sensitive source bytes indefinitely merely to preserve reproducibility is not automatically justified.

### 32.74.7. Control dependency graph

The architecture should be treated as a dependency chain rather than a single "pass/fail" switch:

**identity/trust bootstrap → profile/schema support → exact bytes → inventory closure → canonicalization → digest/root → independent semantic/oracle gates → publication commit → retention/hold → reproducibility/comparison eligibility**

A failure at an upstream dependency blocks only the claims that require it. The system must preserve the distinction between:
- received,
- structurally understood,
- integrity-verified,
- authenticated,
- semantically verified,
- reproducible,
- published/sealed,
- and comparison-eligible.

This prevents cross-layer failure laundering identified in A72-24.

### 32.74.8. Freeze gates

Before moving from architecture to executable contract design, owners must explicitly resolve:

**G1 — Assurance:** E0–E7 terminology and required claims per benchmark/evidence profile.

**G2 — Ownership:** control owners, independent challenge authority and role-collision policy.

**G3 — Trust:** trust-anchor/profile/key bootstrap, revocation and algorithm lifecycle.

**G4 — Publication:** authoritative commit primitive, reader consistency and concurrency semantics.

**G5 — Recovery:** idempotency scopes, crash-state vocabulary and recovery horizon.

**G6 — Lineage:** publication identity, predecessor/supersession and withdrawal semantics.

**G7 — Retention:** evidence classes, retention starts/durations, legal hold and deletion authority.

**G8 — Privacy:** redaction/derivative rules and classification of hashes, signatures and identifiers.

**G9 — Verification:** independent verifier support matrix and oracle ownership.

**G10 — Proof:** adversarial test obligations and evidence required before implementation is declared conformant.

Until these gates are approved, §32.74 remains a control model. It does not authorize schema, API, storage adapter, verifier, signing service, retention worker or production accounting implementation.

**Next:** §32.75 should perform a final cross-section reconciliation of §§32.61–32.74, identifying duplicated/conflicting terminology, unresolved freeze gates, and the smallest decision set required before drafting authoritative contract artifacts. Inventory remains an independent active design workstream.


## 32.75. Final Cross-Section Reconciliation and Minimal Freeze Set (Proposed; 2026-11-26)

**Status:** Architecture-only reconciliation of §§32.61–32.74. This section does not approve a schema, registry, implementation, benchmark harness, storage technology, cryptographic profile, retention duration, production accounting rule, tax treatment, SLO, or capacity limit.

### 32.75.1. Reconciliation objective

Sections §§32.61–32.74 are now treated as one dependency chain rather than fourteen independent design topics:

`artifact contracts → shared identity/status/time/value semantics → canonicalization/integrity → bundle finalization → publication/recovery → trust/assurance → retention/lineage/privacy → independent verification/comparison`

The reconciliation rule is that a later section may refine a proposal but may not silently redefine an earlier global identifier, G/V meaning, or approved product decision. Local labels A72-* remain scenario labels only. E0–E7 remain candidate assurance labels only.

### 32.75.2. Cross-section matrix

| Layer | Primary sections | Existing identifiers | Current outcome | Owner decision needed before authoritative contract |
|---|---|---|---|---|
| Artifact inventory | §32.61–§32.65, §32.72 | G/V, A72 | Nine-artifact baseline is coherent; lifecycle stream remains profile-controlled | Exact closure rules for paths, duplicates, links and applicability |
| Identity | §32.64–§32.70 | run/command/attempt/idempotency/outcome/effect/correlation, CF-01/02 | Identity classes are separated; correlation is proposed optional | Identifier authority, producer namespaces and correlation wording |
| Status/lifecycle | §32.62, §32.66–§32.72 | G01–G16, V01–V21, CF-04, A72 | Terminal execution, command outcome, correctness, evidence and publication are separate dimensions | Operation transition/terminality and lifecycle-profile policy |
| Time | §32.61, §32.66–§32.72 | CF-03, A72 | Wall-clock, event/observation, sequence and monotonic duration are distinct | Requiredness, precision, clock evidence and monotonic source |
| Decimal/currency | §32.61, §32.64, §32.67, §32.69 | CF-07 | Exact decimal representation is proposed; no ceiling selected | Currency authority, scale/precision ceiling and negative-zero policy |
| Canonicalization | §32.63, §32.66–§32.72 | V01–V21, J/N/B vectors | Canonical byte/digest model exists; independent reproduction still required | Canonicalization profile, cross-platform rules and vector approval |
| Bundle finalization | §32.66, §32.71–§32.72 | B01, CF-05/06, A72 | Non-recursive two-phase topology is coherent | Exact root preimage, index/ref semantics and detached envelope |
| Publication/recovery | §32.72–§32.73 | A72, E6 candidate | Logical atomic visibility/idempotent recovery proposed | Commit primitive, reader consistency, crash/retry semantics |
| Trust/assurance | §32.70, §32.73–§32.74 | E0–E7 candidate | Producer/storage/verifier roles and assurance claims separated | Trust bootstrap, role independence and assurance profile claims |
| Lineage | §32.72–§32.74 | supersession/predecessor/withdrawal | Immutable supersession/redaction-derivative model proposed | Vocabulary, non-inheritance and withdrawal semantics |
| Retention/privacy | §32.73–§32.74 | evidence/retention classes | Dependencies identified; no durations selected | Retention classes/start events, legal hold, deletion and redaction |
| Verification/comparison | §32.61–§32.74 | G01–G16, V01–V21, E7 candidate | Independent oracle and fail-closed comparison model coherent | Verifier support, proof minimums and profile eligibility |

### 32.75.3. Resolved-by-proposal versus owner decision

The following are sufficiently reconciled at architecture level and do not need another conceptual redesign unless an owner rejects them:

- execution completion is not correctness;
- correctness is not evidence completeness;
- terminal result is not lifecycle history;
- terminal execution is not bundle publication;
- a stable locator is not proof of integrity or existence;
- a digest is not proof of authorship or trusted time;
- producer assertion is not independent verification;
- invalid/rejected evidence is retained rather than silently deleted;
- correction/redaction creates a new derivative publication rather than mutating historical evidence;
- same idempotency scope/key with changed material input is a conflict, not last-write-wins;
- correlation_id cannot substitute for causal, command, attempt, idempotency or effect identity;
- E0–E7, G01–G16, V01–V21 and A72-* are different classification layers and must not be collapsed into one status registry.

The following remain genuine owner decisions and must not be inferred from the proposals:

1. identifier authority and namespace;
2. registry ownership/publication authority;
3. exact status/operation transition and lifecycle-profile rules;
4. time/clock/precision policy;
5. currency/scale ceiling;
6. canonicalization and exact root preimage;
7. bundle index/reference and detached-envelope contract;
8. publication commit/visibility and recovery semantics;
9. trust bootstrap and role independence;
10. retention/legal-hold/deletion/redaction policy;
11. verifier support and minimum proof per assurance profile.

### 32.75.4. Minimal dependency-ordered freeze set

To avoid reopening the entire architecture, the owner backlog is collapsed into eight gates:

**F1 — Contract Authority & Identity**
- identifier authority;
- registry owner/publication authority;
- producer namespaces/uniqueness;
- correlation semantics;
- contract/reviewer roles.

**F2 — Shared Semantic Vocabulary**
- status dimensions and operation terminality;
- lifecycle profile;
- timestamp matrix and clock evidence;
- decimal/currency/scale policy;
- ID grammar and idempotency vocabulary.

**F3 — Canonical Evidence Encoding**
- canonical JSON/NDJSON/path rules;
- J01–J04/N01/B01 independent verification;
- exact root preimage and inventory ordering;
- bundle profile applicability and not-applicable semantics.

**F4 — Finalization & Integrity**
- two-phase payload/index finalization;
- stable bundle_index_ref;
- detached root/envelope dependency graph;
- algorithm/byte-scope rules.

**F5 — Trust & Assurance**
- initial E0–E7 profile claims;
- verifier trust bootstrap;
- role independence;
- unknown/unsupported/revoked behavior;
- minimum evidence/proof per claimed assurance class.

**F6 — Publication & Recovery**
- authoritative logical commit/visibility primitive;
- reader consistency;
- idempotency/retry/crash vocabulary;
- concurrent finalizer behavior;
- supersession publication identity.

**F7 — Retention, Lineage & Privacy**
- evidence classes and retention start events;
- legal hold;
- deletion completeness;
- supersession/withdrawal/redaction lineage;
- privacy classification and cryptographic-erasure boundaries.

**F8 — Conformance & Comparison**
- reconciliation of G01–G16/V01–V21/A72-* with the approved profiles;
- independent verifier support matrix;
- minimum adversarial proof obligations;
- comparison eligibility and fail-closed disposition.

Dependency rule: F1 precedes F2; F2 precedes F3; F3 precedes F4; F4 and F5 precede F6; F7 depends on publication/lineage vocabulary from F4–F6; F8 consumes all preceding frozen semantics. A later gate must not invent a missing prerequisite.

### 32.75.5. What can be deferred without blocking the first contract freeze

The following may remain explicitly deferred if the initial authoritative profile does not claim the corresponding assurance or operational capability:

- benchmark harness language/framework/repository implementation;
- database/ORM and deployment topology;
- storage vendor/product and physical storage layout;
- numeric production SLO/RPO/RTO and capacity envelope;
- external signature/trusted-timestamp/transparency-log technology, provided the initial profile does not claim those stronger attestations and the contract reserves explicit extension points;
- lifecycle-stream artifact, where no selected suite requires it;
- cryptographic erasure mechanism, until a retention/legal profile requires it;
- legal retention durations and jurisdiction-specific deletion rules, pending legal review;
- performance comparison execution and candidate selection.

These are **deferred**, not rejected. They must not be represented as solved by the contract freeze.

### 32.75.6. Freeze boundary

The first authoritative contract freeze should therefore freeze only the smallest semantic substrate required for interoperable artifacts and independent verification. It should not freeze implementation technology.

A profile that claims only the lower assurance levels must not imply E2/E6/E7 capabilities that have not been independently specified and evidenced. Higher assurance profiles may be added later as versioned, backward-compatible or explicitly breaking profiles according to the registry compatibility policy.

**Next stage:** resolve F1–F3 first, then F4–F6, then F7–F8. After the applicable owner approvals, draft non-production authoritative review artifacts (schemas/vectors/registries) against the frozen contract. Do not begin production implementation merely because the documentation freeze is complete.

Inventory remains an independent active design workstream.


## 32.76. F1 Contract Authority & Identity Decision Packet (Proposed; 2026-11-26)

**Status:** Architecture decision packet only. No F1 item is approved by this section, and PRODUCT_DECISIONS.md remains unchanged.

### 32.76.1. Purpose

§32.76 converts F1 from a broad backlog into a finite set of reviewable choices. F1 is intentionally limited to authority, identity ownership, namespace scope, uniqueness and correlation semantics. It does not freeze status vocabulary, timestamps, canonicalization, cryptographic algorithms, publication mechanics or production accounting rules.

### 32.76.2. Proposed authority model

The PinMarket organization is the approved **ecosystem-level contract/identifier governance authority**, not the Marketplace application. Accounting remains an independent product and retains its own contract semantics and bounded-context ownership; it does not establish a competing namespace authority. The shared governance authority is independent of marketplace membership, database identity, deployment topology and implementation language.

The authority model should distinguish:

- Contract Authority: owns the meaning and compatibility policy of authoritative contracts.
- Registry Authority: publishes immutable versions of schemas/profiles/identifier registries under an approved namespace.
- Producer Identity Authority: assigns or recognizes producer namespaces and uniqueness scopes.
- Release Authority: approves publication of a contract/profile release after required review.
- Verifier Trust Authority: defines which registry/profile releases an independent verifier is allowed to trust.

These may be operated by the same organization, but their responsibilities must remain explicit. A role combination is not itself invalid; the assurance consequence must be recorded.

### 32.76.3. Namespace recommendation

**Recommendation, not decision:** use a canonical, organization-controlled URI namespace for authoritative accounting contracts, rather than embedding a database name, Git repository path, deployment hostname, or PinMarket runtime identifier into the contract identity.

The concrete namespace authority must be selected only after confirming that the organization controls and can maintain the chosen identifier authority. Until then, the two previously observed URN-like strings remain unresolved candidates and must not be treated as official URNs.

The namespace should support stable identifiers for at least:

- contract/schema;
- profile;
- registry/release;
- producer namespace;
- artifact;
- execution/run;
- command/attempt;
- outcome/effect;
- publication/lineage.

Identifier meaning must be stable; a namespace rename is not an editorial change if it changes identity resolution.

### 32.76.4. Identity-class separation

| Identity | Purpose | Must not substitute for |
|---|---|---|
| contract_id / schema_id | semantic contract identity | artifact identity |
| profile_id | applicability/behavior profile | schema version |
| registry_release_id | immutable registry publication | current/latest alias |
| producer_namespace | producer-side uniqueness authority | verifier identity |
| artifact_id | individual evidence object | path/filename |
| run_id | execution instance | publication identity |
| command_id | logical command | attempt identity |
| attempt_id | one execution attempt | command identity |
| idempotency_scope + idempotency_key | retry equivalence | correlation |
| outcome_id | terminal outcome record | command identity |
| effect_id | durable externally relevant effect | outcome identity |
| publication_id | immutable published bundle | storage locator |
| lineage_ref | predecessor/derivative relationship | causal event identity |
| correlation_id | optional tracing/grouping | causal proof or ordering |

No identifier may acquire another identifier's semantics merely because implementations find it convenient.

### 32.76.5. Uniqueness and producer namespace

**Recommendation, not decision:**

1. Local identifiers may be generated by a producer, but their authoritative uniqueness scope must be explicit.
2. Cross-producer identity must never rely on accidental database uniqueness.
3. A producer namespace should be stable across retries and deployment replicas.
4. Reuse of a producer namespace for a materially different producer should require explicit versioning/retirement semantics.
5. A verifier must be able to distinguish an unknown producer namespace from a known namespace whose identity has changed.
6. Filename/path uniqueness must never substitute for artifact identity.

### 32.76.6. Correlation semantics

Retain the §32.70 proposal:

- correlation_id is optional unless an operation profile explicitly requires it.
- It groups related records for tracing or analysis.
- It does not prove causality, ordering, atomicity, shared effect, authorization, or idempotency.
- Missing correlation_id must not invalidate an artifact unless the selected profile explicitly makes it required.
- A correlation identifier must not be overloaded to serve as command_id, attempt_id, idempotency_key, causation_ref or effect_id.

### 32.76.7. Registry ownership and release lifecycle

**Recommendation, not decision:**

draft → review → approved → active → deprecated → retired

Published registry releases should be immutable. Historical consumers must resolve an exact release/version rather than a floating latest identity. Deprecation must not silently reinterpret historical artifacts.

A breaking semantic or structural change requires a new major contract/profile identity according to the eventual compatibility policy. Editorial clarification that changes machine behavior is not a patch-level change.

### 32.76.8. F1 acceptance criteria

F1 should not be considered frozen until the owner explicitly resolves:

1. identifier authority/namespace;
2. registry ownership and release authority;
3. producer namespace assignment and uniqueness scope;
4. exact identifier classes and cross-substitution prohibitions;
5. correlation requiredness and semantics;
6. role-collision/independence policy;
7. registry lifecycle and immutable-release rule;
8. historical resolution rule (no floating authoritative latest);
9. compatibility/versioning authority.

**Exit condition:** these decisions are recorded as approved product/architecture decisions, after which F2 may freeze the shared semantic vocabulary.

### 32.76.9. Non-goals

F1 does not decide:

- exact JSON Schema $id values;
- canonical JSON/NDJSON byte serialization;
- digest/signature algorithms;
- database primary keys;
- API URLs;
- Django app/module boundaries;
- accounting journal posting rules;
- tax treatment;
- PinMarket integration endpoints.

Those remain downstream concerns.

**Next stage:** owner review of F1 items 1–9. If no owner choice is made, continue architecture work by preparing the F2 packet without treating any F1 recommendation as approved.


## 32.77. F2 Shared Semantic Vocabulary Decision Packet (Proposed; 2026-11-26)

**Status:** Architecture proposal and owner-decision packet. F2 is not frozen. No universal enum, wire schema, numeric precision ceiling, currency policy, journal-posting rule, tax treatment, or production implementation is approved here. F1 remains open; identifiers below are semantic names, not final namespace-qualified identifiers.

### 32.77.1. Objective and governing rule

F2 defines the shared meanings that future contracts must use consistently. It must prevent a generic field such as `status`, `timestamp`, `amount`, or `success` from silently carrying several incompatible meanings.

**Governing rule:** every state/value must identify (a) the subject whose state/value it describes, (b) the authority that owns it, (c) the transition or interpretation rule, and (d) whether it is terminal, reversible, derived, or merely observed. No single universal status enum is proposed.

### 32.77.2. Status is a set of orthogonal dimensions

The following dimensions must remain separate. The labels are illustrative vocabulary, not approved enum values.

| Dimension | Subject / owner | What it answers | Must not imply |
|---|---|---|---|
| Command execution | one command attempt / execution coordinator | Was this attempt accepted, started, completed or interrupted? | business success or durable effect |
| Logical command disposition | logical command / command owner | Is the requested command fulfilled, rejected, failed, cancelled or awaiting resolution? | that an external effect definitely occurred |
| Business outcome | domain operation / owning bounded context | What business result was established? | that accounting has posted it |
| Durable effect disposition | externally relevant effect / effect owner | Was the effect committed, not committed, or left uncertain? | that a caller received acknowledgement |
| Evidence validation | verifier / validation profile | Which validation layers passed, failed, were unsupported or not evaluated? | publication or semantic correctness beyond the checked layer |
| Publication disposition | publication authority | Is a bundle staged, committed, rejected, superseded or otherwise unavailable? | semantic correctness or assurance class |
| Comparison eligibility | comparison policy / verifier | May this result participate in a defined comparison? | general product correctness |
| Applicability | suite/profile | Is a requirement applicable, not applicable, or conditionally applicable? | pass/fail of an applicable requirement |

An aggregate may expose a derived summary for user experience, but the underlying dimensions and their evidence must remain independently available. A summary must not erase uncertainty or convert an unknown effect into a failure/success guess.

### 32.77.3. Terminality, retries and uncertainty

**Recommendation, not decision:**

1. Terminality is scoped to a specific subject and operation. A command attempt can be terminal while its logical command remains unresolved because an external effect is uncertain.
2. A terminal state is not automatically successful; success/failure is a separate disposition.
3. A retry is a new attempt under the same logical command/idempotency identity only when the operation contract permits it.
4. A timeout, lost response or process crash is an observation about communication/execution, not proof that the underlying effect did not occur.
5. Where effect outcome cannot be established, preserve an explicit unknown/indeterminate disposition and require reconciliation; do not silently retry a potentially non-idempotent effect.
6. Cancellation is a request/action, not proof that already-started external work was rolled back.
7. State transitions must be defined per aggregate/operation profile; no global transition graph is assumed.

### 32.77.4. Lifecycle event versus current-state snapshot

A current-state snapshot answers what is believed to be true now. A lifecycle event records a transition/observation and its provenance. They are not interchangeable.

**Recommendation:** if lifecycle history is emitted, it is append-only within its declared stream identity and sequence scope; corrections are represented by new events or explicit supersession, not silent mutation. A snapshot may be rebuilt from events only where the profile defines deterministic reduction and gap/reordering behavior. The first contract profile may omit a lifecycle artifact if it does not claim that history capability.

### 32.77.5. Time vocabulary

The following semantic distinctions are required even if a selected artifact/profile carries only a subset:

| Time concept | Meaning | Prohibited interpretation |
|---|---|---|
| `occurred_at` | claimed time the domain event occurred | record creation time |
| `recorded_at` | time the authoritative recorder persisted/accepted the record | event occurrence time |
| `observed_at` | time an observer measured or learned a fact | time the fact necessarily happened |
| `effective_at` | business-effective time assigned under the domain rule | journal posting time by default |
| `requested_at` | time a request was made/received | execution start |
| `started_at` / `completed_at` | wall-clock execution boundaries | reliable elapsed duration across clock changes |
| monotonic elapsed duration | elapsed measurement from a monotonic clock within its declared process/clock domain | UTC timestamp or cross-process ordering |
| stream sequence | ordering within a declared stream/producer scope | global order across unrelated streams |

**Recommendation, not decision:**

- Machine timestamps should use an explicitly declared UTC representation and precision; offset preservation or normalization must be specified by the profile.
- The contract must distinguish absent, unknown, not applicable and intentionally withheld timestamps; null must not silently represent all four.
- Wall-clock timestamps are not a causal-order proof. Sequence numbers are meaningful only with a defined scope, uniqueness and gap policy.
- Clock source, synchronization assumptions, precision and uncertainty should be recorded when the claimed assurance depends on them.
- `effective_at` is not synonymous with `posted_at`, `settled_at`, `received_at` or `occurred_at`.

### 32.77.6. Decimal, amount and currency vocabulary

**Recommendation, not decision:**

1. Financial quantities must not pass through binary floating-point representations as authoritative values.
2. A wire representation should preserve exact decimal value and sign; a decimal string is a candidate representation, not yet a frozen lexical grammar.
3. Currency identity must be explicit wherever a value is monetary. A bare number must not be interpreted as a currency amount.
4. Distinguish at least: quantity, unit price, gross amount, discount, tax amount, net amount, fee, balance, and non-monetary measurement. These are semantic categories, not interchangeable numeric fields.
5. Distinguish currency minor-unit rules from calculation precision and storage/transport precision. They are not necessarily the same.
6. Every rounding operation must have an identified policy/authority, precision, mode, stage and reason. No implicit rounding at serialization or aggregation boundaries.
7. Sign convention and debit/credit direction must be explicit in the accounting/journal domain; a negative amount alone must not encode both reversal and accounting side.
8. Currency conversion requires explicit source/target currencies, rate, rate source, rate time/effective context and rounding policy; a converted amount must not overwrite the source amount.
9. No universal maximum scale, precision ceiling, currency list or rounding mode is selected in this packet.

### 32.77.7. Idempotency and retry vocabulary

The following terms must remain distinct:

- **idempotency scope:** the authority/operation/tenant or other explicitly defined boundary within which a key is unique;
- **idempotency key:** caller- or protocol-supplied identity for one intended logical request;
- **request fingerprint:** deterministic identity of the material request semantics under a pinned canonicalization/profile;
- **attempt identity:** one execution attempt;
- **effect identity:** one durable externally relevant effect;
- **reconciliation identity:** reference used to resolve an uncertain outcome.

**Recommendation, not decision:**

- Same scope + same key + same material fingerprint should converge on one logical request/result according to the operation contract.
- Same scope + same key + different material fingerprint must produce a conflict; never silently reinterpret the prior request or apply last-write-wins.
- A key without a defined scope, retention window and replay behavior is incomplete.
- A timeout/lost acknowledgement must trigger authoritative outcome lookup or reconciliation, not an assumption of failure.
- Idempotency does not guarantee exactly-once delivery or exactly-once execution; it constrains duplicate logical effects within the specified boundary.
- Key expiry/reuse policy, fingerprint construction and treatment of semantically equivalent payloads remain open.

### 32.77.8. Error, rejection and not-applicable semantics

Errors should be classified by the layer and subject that produced them (transport, authentication/authorization, contract parsing, semantic validation, domain rejection, conflict, execution failure, effect uncertainty, publication, verifier support). A single generic `failed` value loses necessary recovery information.

**Recommendation:** distinguish at least:
- invalid input/contract;
- unsupported profile/algorithm/schema;
- unauthorized/forbidden;
- domain rejection;
- conflict (including idempotency-key reuse with changed material input);
- transient execution/transport failure;
- terminal execution failure;
- effect outcome unknown;
- evidence invalid or incomplete;
- not evaluated;
- not applicable under the selected profile.

A verifier's unsupported result must not be reported as a successful validation. Not applicable must be profile-justified, not producer-selected merely to avoid a failing requirement.

### 32.77.9. F2 owner decision set and exit criteria

F2 remains open until the owner resolves and records:

1. status dimensions and which aggregate owns each;
2. operation-scoped terminality, cancellation and uncertain-effect behavior;
3. lifecycle event/snapshot requirements and sequence semantics;
4. timestamp vocabulary, requiredness, UTC representation, precision and clock evidence;
5. absent/unknown/not-applicable/withheld value semantics;
6. decimal lexical representation, precision/scale ceilings and arithmetic constraints;
7. currency authority, minor-unit versus calculation precision and rounding governance;
8. amount/sign/debit-credit semantics and currency-conversion provenance;
9. idempotency scope/key/fingerprint/replay/expiry/reconciliation rules;
10. error taxonomy and fail-closed handling of unsupported/not-evaluated/not-applicable states.

**Exit condition:** these meanings are approved as shared semantic rules and mapped to the relevant contract/profile owners. Only then may F3 freeze canonical evidence encoding against stable semantic values.

### 32.77.10. Explicit non-goals

F2 does not approve:
- journal posting patterns, chart of accounts or debit/credit accounting policy;
- recognition, settlement, tax, VAT or electronic-invoice treatment;
- a specific currency catalog or legal precision table;
- final JSON/NDJSON schema, enum registry or canonical byte encoding;
- a database numeric column type or ORM;
- a message broker, API, retry library or exactly-once claim;
- PinMarket integration behavior.

**Next stage:** F3 may be prepared as a separate packet, but F2 semantic dependencies must remain marked open until owner approval. F1 also remains open; the order in §32.75 is a dependency rule, not permission to infer F1 decisions.


## 32.78. F2 Semantic Collision & Adversarial Reconciliation (2026-11-26)

**Status:** Architecture analysis and adversarial test catalogue. This section challenges §32.77 proposals; it does not approve F2 vocabulary, state enums, numeric rules, schemas, or implementation. F1 and F2 remain open.

### 32.78.1. Method and pass condition

Each scenario identifies a triggering condition, the semantic collision to prevent, and the minimum required interpretation. A design passes only when it preserves the distinct facts and authorities involved, remains deterministic under retry/concurrency, and does not claim more certainty than its evidence supports.

The labels below (C78-01…C78-24) are local scenario identifiers, not global registry IDs or frozen test identifiers. “Reject” means reject the invalid claim/transition for that purpose; it does not authorize deleting the received evidence.

### 32.78.2. Adversarial scenario catalogue

| ID | Adversarial condition | Collision / false inference | Required semantic behavior |
|---|---|---|---|
| C78-01 | Command worker times out after an external payment request; provider may have executed it | execution timeout is interpreted as payment failure | command attempt may be interrupted/terminal while durable effect remains unknown; reconcile by provider/effect identity before unsafe retry |
| C78-02 | Provider executes payment but acknowledgement is lost | no acknowledgement is interpreted as no effect | preserve acknowledgement state separately from effect disposition; query/reconcile authoritative provider evidence |
| C78-03 | Same idempotency scope/key is submitted concurrently with identical material input | two workers create two logical effects | serialize/coordinate by the idempotency authority; converge on one logical request/effect under the operation's stated guarantees |
| C78-04 | Same scope/key is submitted with different material input | key reuse is treated as a harmless retry or last-write-wins | conflict; do not mutate the first request's meaning or silently execute the second |
| C78-05 | Retry occurs after the idempotency retention window expires | expired key is assumed either permanently valid or safely reusable without policy | expiry/reuse behavior must be explicit and operation-specific; absent policy, do not claim duplicate protection beyond known retention |
| C78-06 | One logical command has attempt A fail before effect and attempt B succeed | attempt status is mistaken for logical command status | retain distinct attempt identities and derive logical disposition only under an explicit aggregation/reconciliation rule |
| C78-07 | Cancellation arrives after external execution began | cancellation request is treated as rollback proof | record cancellation request and its outcome separately; already executed effects require compensating/reconciliation semantics, not assumed rollback |
| C78-08 | A domain event occurs at T1 but is persisted at T2 | recorded_at replaces occurred_at | preserve both event-time claim and recorder time with source/provenance; do not silently rewrite either |
| C78-09 | Two producers have skewed wall clocks and timestamps appear in reverse order | wall-clock order is treated as causal order | no causal ordering claim from timestamps alone; use declared stream/causation evidence where available |
| C78-10 | Events arrive out of order or a stream sequence has a gap | arrival order is treated as event order, or a gap is silently ignored | apply the profile's sequence scope/gap/reordering policy; otherwise mark history incomplete/uncertain |
| C78-11 | A monotonic timer value from one process is compared with another process | monotonic duration is treated as globally comparable time | monotonic measurements remain scoped to their clock/process origin and declared unit; no cross-origin comparison |
| C78-12 | Snapshot says completed while a later-arriving event indicates effect uncertainty or reversal | snapshot and event history are treated as interchangeable truth | snapshot carries as-of/version/watermark semantics; conflict triggers recomputation or reconciliation, not silent preference |
| C78-13 | A field is null because value is unknown, withheld, absent or not applicable | null collapses four distinct meanings | profile defines presence/null semantics; preserve reason/status explicitly where distinction affects interpretation |
| C78-14 | Monetary value is serialized through binary floating point | decimal value changes during transport/round trip | authoritative financial value must retain exact decimal semantics; binary float conversion is not an acceptable authoritative path |
| C78-15 | Decimal has more fractional digits than the receiving profile permits | implicit truncation/rounding occurs at ingestion | reject or apply an explicitly authorized rounding step with recorded policy; never silently alter value |
| C78-16 | Two line items are rounded individually versus after aggregation | mathematically different rounding paths are treated as equivalent | rounding stage and aggregation order are policy inputs; preserve source precision and disclose the chosen rule |
| C78-17 | Negative zero, explicit plus sign, exponent notation or leading zeros appear in decimal input | lexical variants are mistaken for distinct values or normalized without declared rule | F3 must define canonical lexical normalization; F2 must first decide semantic equivalence and sign meaning |
| C78-18 | Amount lacks currency or currency is inferred from user/store locale | bare number becomes an assumed monetary amount | monetary amount requires explicit currency identity or an explicitly scoped profile default; locale alone is not authority |
| C78-19 | Currency minor-unit precision differs from intermediate calculation precision | minor-unit scale is imposed on every calculation | distinguish currency settlement/display scale from calculation/storage/transport precision |
| C78-20 | FX rate is updated after conversion or source amount is overwritten | converted value is presented as the original amount | preserve source amount/currency and conversion rate, source, effective time and rounding provenance as distinct facts |
| C78-21 | Negative amount is used to mean both refund and credit-side posting | amount sign is overloaded as business event and accounting direction | refund/reversal semantics, amount sign and debit/credit side remain separate domain facts |
| C78-22 | Verifier does not support a schema/profile/algorithm | unsupported is reported as pass or ordinary fail | report unsupported/not evaluated distinctly; no assurance level requiring that check may be claimed |
| C78-23 | Producer marks a requirement not applicable although profile makes it mandatory | producer controls its own acceptance criteria | applicability is determined by pinned profile/policy and independently checked; producer assertion alone is insufficient |
| C78-24 | Business outcome is successful but journal posting/evidence publication has not occurred | business success is presented as accounting completion or sealed evidence | business outcome, accounting effect/posting, evidence validation and publication remain separate dispositions |

### 32.78.3. Cross-collision findings

The catalogue reveals several dependencies that must be resolved together rather than as isolated field choices:

1. **Command ↔ effect ↔ idempotency:** C78-01…C78-07 show that retry safety cannot be defined only by a command status. It depends on stable logical request identity, effect identity, uncertainty handling, retention and reconciliation authority.
2. **Event time ↔ stream order ↔ snapshot:** C78-08…C78-12 show that timestamp precision alone cannot establish causal order or complete history. Sequence scope, watermarks, gaps and snapshot as-of semantics are separate requirements.
3. **Decimal semantics ↔ canonical encoding:** C78-14…C78-17 show that exact numeric value, lexical representation, normalization and rounding are different layers. F2 must decide semantic equivalence and permitted arithmetic; F3 must define deterministic bytes without changing the value.
4. **Currency ↔ conversion ↔ accounting direction:** C78-18…C78-21 show that currency identity, calculation precision, conversion provenance, refund/reversal meaning and debit/credit side cannot be collapsed into one signed number.
5. **Validation ↔ applicability ↔ assurance:** C78-22…C78-24 show that unsupported, not evaluated, not applicable, successful business outcome and published evidence are different claims with different authorities.

### 32.78.4. Minimum invariants proposed for F2

These are candidate invariants to take to the owner, not approved product decisions:

- **I78-01 — No uncertainty laundering:** timeout, missing acknowledgement or process interruption never alone proves absence of a durable effect.
- **I78-02 — Retry identity stability:** retries of one logical request retain the same declared idempotency scope/key; each execution attempt has a distinct attempt identity.
- **I78-03 — Changed-input conflict:** same scope/key with materially different request semantics is a conflict, not an update.
- **I78-04 — No implicit causal time:** wall-clock timestamps do not prove causal order across actors or clock domains.
- **I78-05 — Explicit stream scope:** sequence numbers have a declared stream/producer scope and gap policy; no global ordering is inferred.
- **I78-06 — Snapshot qualification:** a snapshot is qualified by its as-of point/version/watermark when event completeness matters.
- **I78-07 — Exact monetary value:** serialization, transport and persistence must not silently change an authoritative decimal amount.
- **I78-08 — Explicit rounding:** every value-changing rounding step has an authorized policy and declared stage.
- **I78-09 — Currency identity:** a monetary value cannot be interpreted from a bare number or locale assumption alone.
- **I78-10 — Separate accounting direction:** sign, business reversal/refund and debit/credit side are not interchangeable.
- **I78-11 — Fail-closed assurance:** unsupported or unevaluated required checks cannot satisfy a pass/assurance claim.
- **I78-12 — Profile-owned applicability:** not-applicable status must be justified by the pinned profile, not self-selected by the producer.

### 32.78.5. F2 exit blockers exposed by adversarial review

The following choices need explicit resolution before F2 freeze:

- whether an indeterminate effect blocks automatic retry, and which authority can resolve it;
- idempotency retention/expiry and same-key reuse behavior;
- exact logical-command aggregation across multiple attempts;
- cancellation and compensation vocabulary;
- stream sequence scope, gap handling, watermark and snapshot freshness semantics;
- timestamp requiredness, precision, clock provenance and uncertainty;
- semantic equivalence of decimal lexical forms, negative zero and exponent notation;
- permitted calculation precision, overflow behavior, rounding authority/stage/mode;
- currency authority/defaulting and conversion-rate provenance;
- explicit relationship among business reversal, signed amount and journal direction;
- verifier unsupported/not-evaluated behavior and who determines applicability.

### 32.78.6. Test and proof obligations (technology-neutral)

Before F2 can be frozen, each relevant profile should have executable or independently reviewable proof cases for:

1. concurrent identical-key requests converge without duplicate logical effect;
2. changed-input key reuse is rejected;
3. lost acknowledgement and crash recovery do not produce unsafe duplicate effects;
4. expiry/reuse behavior is deterministic at boundary times;
5. attempt history cannot be confused with logical command disposition;
6. out-of-order events, duplicate sequence values and gaps are detected according to policy;
7. clock skew cannot create a false causal-order claim;
8. snapshot/event divergence is detectable against a declared watermark;
9. decimal parse/serialize round trips preserve exact value;
10. precision overflow and rounding are explicit and reproducible;
11. currency conversion retains source and rate provenance;
12. unsupported and not-evaluated verifier checks cannot be promoted to pass;
13. producer-selected not-applicable cannot bypass profile requirements.

These are proof obligations, not a mandate to build a test harness now. Implementation and harness technology remain deferred.

### 32.78.7. Scope boundary and next step

§32.78 does not select a database, decimal column type, broker, queue, payment provider, retry library, timestamp library, currency package, JSON canonicalization algorithm, journal posting pattern or legal/tax policy. It does not freeze F2 and does not modify PRODUCT_DECISIONS.md.

**Next stage:** §32.79 should consolidate the F2 owner decision packet using the collision findings, identify decisions that can be safely grouped, and separate owner choices from downstream F3 encoding choices. F1 remains open; no F1 recommendation is inferred as approved.


## 32.79. F2 Consolidated Owner Decision Packet and F2/F3 Boundary (2026-11-26)

**Status:** Consolidated decision packet. This section organizes the open F2 questions into eight decision groups and provides recommended defaults and alternatives. Recommendations are not approvals. F1 and F2 remain open; PRODUCT_DECISIONS.md is intentionally unchanged.

### 32.79.1. Decision discipline

Each group separates:
- **Semantic/owner choice:** what the fact means, who owns it, and what guarantees may be claimed.
- **Operational policy:** how retries, reconciliation, history and uncertainty are handled.
- **Encoding choice:** how an already-approved meaning is represented as deterministic bytes; this belongs to F3.

No F2 choice may be inferred from a proposed JSON field, enum spelling, database type, provider API or implementation convenience. If a profile has narrower needs, it may specialize a shared rule but must not silently contradict it.

### 32.79.2. Eight consolidated F2 decision groups

#### F2-G1 — State dimensions, ownership and terminality
**Consolidates:** F2-01, F2-02, F2-10 (state/error boundary).

**Owner must decide:** whether the distinct dimensions in §32.77 are mandatory shared concepts; the owner of each; operation-scoped terminality; and how logical command disposition is derived across attempts.

**Recommended default:** preserve separate command-attempt execution, logical-command disposition, business outcome, durable-effect disposition, evidence validation, publication disposition and comparison eligibility. Define terminality per operation/aggregate. Unknown effect remains explicit until reconciled. Do not use one aggregate success flag as proof of all dimensions.

**Alternatives and consequences:**
- One universal status: simpler surface, but loses ownership and permits false inference; not recommended.
- A small set of orthogonal status dimensions: more explicit and auditable; recommended.
- Arbitrary per-producer status vocabularies: flexible but prevents reliable cross-producer interpretation; reject for shared core semantics.

**Exit evidence:** owner map, operation transition tables for in-scope profiles, terminality definition, attempt aggregation rule, and explicit unknown/unsupported/error dispositions.

#### F2-G2 — Retry identity, idempotency and uncertain effects
**Consolidates:** F2-09 plus relevant parts of F2-02/F2-10.

**Owner must decide:** scope authority, key lifetime, fingerprint semantics, same-key reuse, replay response, uncertain-effect reconciliation and which operations permit automatic retry.

**Recommended default:** one logical request identity is stable across retries; every attempt has its own identity; same scope/key and same material request converge; changed material input conflicts; lost acknowledgement triggers authoritative lookup/reconciliation; no automatic retry of a non-idempotent or indeterminate external effect without an operation-specific safety proof.

**Alternatives and consequences:**
- Client key only, with no server scope/fingerprint: easy to implement but collision and changed-input risks; reject.
- Scope + key + material fingerprint + explicit retention/reconciliation: strongest bounded semantics; recommended.
- Claim global exactly-once execution: not supportable as a general guarantee across independent systems; do not claim.

**Exit evidence:** scope definition, key authority, fingerprint rules, retention/expiry/reuse policy, replay behavior, reconciliation owner and operation retry matrix.

#### F2-G3 — Cancellation, compensation and reversal semantics
**Consolidates:** cancellation/compensation findings from C78-07 and sign/reversal findings from C78-21.

**Owner must decide:** distinction among cancellation request, cancellation outcome, compensation, refund/reversal business event and accounting direction.

**Recommended default:** cancellation is an intent/action with its own outcome; it does not erase completed effects. Compensation is a new event/effect with explicit linkage to the original. Refund/reversal semantics remain distinct from amount sign and debit/credit side.

**Alternatives and consequences:**
- Mutate prior success to cancelled: destroys history and misstates external effects; reject.
- Append compensating event/effect with lineage: preserves history and supports reconciliation; recommended.
- Encode all reversals as negative amounts: ambiguous across business and journal semantics; reject.

**Exit evidence:** definitions and ownership for cancellation, compensation, refund/reversal and their links to original command/effect/business event. Journal direction itself remains outside this packet.

#### F2-G4 — Time, event history and snapshot consistency
**Consolidates:** F2-03, F2-04 and F2-05 (time-related missingness).

**Owner must decide:** time vocabulary, requiredness by artifact/profile, UTC representation/precision, clock evidence, sequence scope/gaps, event history requirements and snapshot as-of/watermark semantics.

**Recommended default:** distinguish occurred, recorded, observed, effective, requested, execution-boundary and monotonic elapsed time. Wall-clock timestamps do not establish causality. Sequence is scoped, not global. Lifecycle stream is optional unless a profile claims history or needs it for proof. Snapshots state their as-of/version/watermark when completeness matters.

**Alternatives and consequences:**
- One timestamp for all purposes: compact but semantically unsafe; reject.
- Full event history mandatory for every artifact: high cost and unnecessary where no history claim exists; not recommended as universal rule.
- Profile-specific time requirements over a shared vocabulary: bounded and extensible; recommended.

**Exit evidence:** time dictionary, per-profile requiredness, precision/clock assumptions, sequence scope/gap policy, event/snapshot relationship and missing-time semantics.

#### F2-G5 — Decimal value, precision and rounding
**Consolidates:** F2-06 and rounding portions of F2-07.

**Owner must decide:** exact decimal semantic model, accepted precision/scale bounds, overflow behavior, permitted rounding modes/stages and authorities.

**Recommended default:** exact decimal semantics; no authoritative binary floating-point conversion; preserve source precision; rounding only at explicit policy-governed boundaries; reject overflow rather than silently truncate. Calculation precision is distinct from display or settlement precision.

**Alternatives and consequences:**
- Floating point: unsuitable for authoritative financial values; reject.
- Arbitrary unbounded decimal: semantically attractive but requires resource and interoperability limits; cannot be adopted without operational bounds.
- Explicit bounded precision with overflow and rounding policy: interoperable and testable; recommended, with actual bounds still requiring owner/technical evidence.

**Exit evidence:** numeric domain, maximum integer/fractional digits, intermediate precision, overflow behavior, rounding authority/mode/stage and proof vectors. No numeric ceiling is selected here.

#### F2-G6 — Currency, monetary categories and conversion provenance
**Consolidates:** F2-07 and currency/sign aspects of F2-08.

**Owner must decide:** currency identity authority/catalog, whether defaults are ever allowed, minor-unit versus calculation precision, monetary category vocabulary and FX provenance requirements.

**Recommended default:** explicit currency identity for every monetary amount; no inference from locale; distinguish quantity, unit price, gross, discount, tax, net, fee, balance and non-monetary measurement; preserve source and converted amounts separately with rate/source/effective time/rounding provenance.

**Alternatives and consequences:**
- Implicit default currency from store/user locale: convenient but unsafe for imported/offline/multi-currency data; reject as general rule.
- Currency-specific precision used for every intermediate calculation: simple but can cause premature rounding; reject as universal rule.
- Explicit currency identity plus separate calculation/settlement precision: recommended.

**Exit evidence:** currency authority and versioning, allowed defaulting scope (if any), amount category definitions, conversion provenance and precision responsibilities. Legal currency catalogs and jurisdictional tax rules require separate current research.

#### F2-G7 — Presence, null, unknown and applicability
**Consolidates:** F2-05 and F2-10.

**Owner must decide:** semantic distinctions among absent, explicit null, unknown, withheld, not applicable, unsupported and not evaluated; who determines applicability.

**Recommended default:** these meanings remain distinct where they affect validation, recovery, audit or assurance. Applicability is derived from the pinned profile/policy and independently verified; a producer cannot waive a required check by declaring it not applicable. Unsupported/not evaluated never satisfies a required pass.

**Alternatives and consequences:**
- Treat all as null: concise but irrecoverably ambiguous; reject.
- Producer-declared applicability: easy but permits self-exemption; reject.
- Profile-owned applicability plus explicit value-state semantics: recommended.

**Exit evidence:** missing-value vocabulary, per-field null rules, profile applicability authority and verifier behavior for unsupported/not-evaluated states.

#### F2-G8 — Error taxonomy and cross-domain disposition boundaries
**Consolidates:** remaining F2-10 and status-boundary aspects of F2-01.

**Owner must decide:** stable error categories and how transport/auth/contract/domain/execution/effect/evidence/publication failures are surfaced without conflation.

**Recommended default:** classify by layer and owner; preserve retryability and uncertainty separately from severity; domain rejection is not execution failure; business success is not accounting posting, evidence validation or publication.

**Alternatives and consequences:**
- Generic success/failed: small surface but poor recovery and misleading reports; reject.
- Detailed layer-specific taxonomy with profile-defined extension points: recommended.
- Producer-specific opaque codes only: preserve raw detail but not interoperable; allow only as extensions alongside stable core classification.

**Exit evidence:** core error categories, ownership, retry/reconciliation guidance, extension rules and mapping from provider-specific errors without losing original evidence.

### 32.79.3. F2-to-F3 boundary

F2 must settle **meaning**; F3 settles **deterministic representation**.

| Concern | F2 owns | F3 owns |
|---|---|---|
| Status | dimensions, owners, transition/terminal semantics | exact field names, enum tokens and schema constraints |
| Identity/idempotency | scope, key meaning, fingerprint semantic inputs, replay/conflict rules | lexical grammar, canonical serialization of identity fields |
| Time | time concepts, requiredness, precision/clock policy, ordering meaning | timestamp lexical grammar, normalization and canonical bytes |
| Decimal | value semantics, bounds, overflow and rounding policy | canonical decimal string grammar, normalization of equivalent lexical forms |
| Currency | identity authority, amount category, conversion semantics | currency code syntax/schema constraints and canonical encoding |
| Missing values | absent/null/unknown/withheld/not-applicable meanings | exact representation and schema presence/null rules |
| Errors | taxonomy and recovery meaning | machine-readable codes, envelope structure and schema |
| Applicability/assurance | who determines it and what claims are permitted | encoding of profile references and validation findings |

**Boundary rule:** F3 may not choose a semantic default merely because it is easy to encode. Any encoding ambiguity that changes meaning must return to F2.

### 32.79.4. Proposed owner review order and dependencies

Recommended review sequence:
1. G1 state dimensions/ownership;
2. G2 idempotency and uncertain effects;
3. G3 cancellation/compensation/reversal;
4. G4 time/history/snapshot;
5. G5 decimal/rounding;
6. G6 currency/conversion;
7. G7 missingness/applicability;
8. G8 error taxonomy and cross-domain boundaries.

Dependencies: G2 depends on G1 identity/status distinctions; G3 depends on G1/G2 effect semantics; G4 supports audit/reconciliation; G5/G6 must be jointly checked for amount/currency/rounding; G7 constrains all profile fields; G8 consumes the other groups' failure distinctions.

F1 authority/identity decisions remain a prerequisite for assigning authoritative registry, namespace and producer ownership. This packet does not assume F1 is resolved.

### 32.79.5. What may proceed before F2 approval

Permitted:
- prepare F3 research and candidate encoding alternatives clearly marked as provisional;
- build traceability matrices from C78-* and I78-* to the eight groups;
- research current official currency/legal requirements in a separate jurisdiction-specific workstream;
- identify operation profiles that need narrower semantics, without approving them.

Not permitted:
- freeze shared enums, JSON Schema, canonical bytes or registry values;
- claim exactly-once behavior;
- choose universal precision/scale/rounding or currency defaults;
- implement journal posting, tax, refund or settlement policy from these proposals;
- claim evidence assurance based on unsupported or unevaluated checks.

### 32.79.6. Consolidated exit checklist

F2 is eligible for freeze only when:
- all eight groups have explicit owner decisions or documented deferrals with owner, rationale and revisit trigger;
- F1 ownership dependencies are resolved or explicitly scoped out without false authority claims;
- each accepted semantic rule maps to affected profiles and proof obligations;
- adversarial cases C78-01…C78-24 are mapped to accepted rules or documented exceptions;
- candidate invariants I78-01…I78-12 are accepted, modified or rejected explicitly;
- unresolved legal/tax/currency rules are excluded from the frozen generic contract and assigned to a jurisdiction-specific owner;
- no F3 encoding choice silently changes F2 meaning.

**Next stage:** §32.80 should create the F2 traceability and decision-coverage matrix (G1–G8 ↔ F2-01…F2-10 ↔ C78-* ↔ I78-* ↔ proof obligations), identify orphan scenarios and uncovered invariants, and prepare a concise owner approval sheet. No owner approval is presumed by this packet.


## 32.80. F2 Traceability, Adversarial Coverage and Owner Approval Readiness (2026-11-26)

**Status:** Traceability and gap analysis only. F1/F2 remain open; G1–G8 are not approved. This section maps the consolidated groups to original decisions, C78 adversarial cases, I78 candidate invariants and proof obligations. A mapping is not proof that a rule is settled or a test has passed.

### 32.80.1. Traceability rules

- Preserve original identifiers F2-01…F2-10, C78-01…C78-24 and I78-01…I78-12.
- G1–G8 are grouping labels only, not new registry identifiers.
- **Direct** means the scenario materially exercises the proposed group; **supporting** means it contributes evidence but is not sufficient alone; **gap** means the group lacks a dedicated adversarial case or explicit proof obligation.
- A scenario may map to multiple groups because semantic collisions cross boundaries.
- Coverage here is design traceability, not test execution, implementation readiness or assurance certification.

### 32.80.2. Group-to-original-decision map

| Consolidated group | Original F2 decisions retained | Main semantic responsibility |
|---|---|---|
| G1 State dimensions/ownership/terminality | F2-01, F2-02, part F2-10 | State subjects, ownership, terminality and attempt aggregation |
| G2 Idempotency/uncertain effects | F2-09, parts F2-02/F2-10 | Logical request identity, replay, conflict, retries and reconciliation |
| G3 Cancellation/compensation/reversal | Cross-cutting F2-01/F2-02/F2-08/F2-10 | Cancellation intent/outcome, compensating effects and reversal lineage |
| G4 Time/history/snapshots | F2-03, F2-04, time-related F2-05 | Time meaning, ordering, event history and snapshot freshness |
| G5 Decimal/precision/rounding | F2-06, rounding portion F2-07 | Exact values, precision bounds, overflow and rounding |
| G6 Currency/amount/conversion | F2-07, currency and amount portions F2-08 | Currency identity, amount categories, FX and precision roles |
| G7 Presence/null/applicability | F2-05, applicability portion F2-10 | Missingness distinctions and authority to declare applicability |
| G8 Error taxonomy/cross-domain disposition | F2-10, boundaries in F2-01/F2-02 | Layer-specific errors, retryability, uncertainty and non-equivalent success claims |

### 32.80.3. C78 adversarial scenario coverage matrix

| Scenario | Adversarial condition | Primary group(s) | Candidate invariant(s) | Coverage / remaining proof |
|---|---|---|---|---|
| C78-01 | Worker times out after external payment request; effect unknown | G1, G2, G8 | I78-01, I78-02 | Direct; prove timeout cannot be mapped to no-effect or terminal failure without reconciliation |
| C78-02 | Provider executes payment but acknowledgement is lost | G1, G2 | I78-01, I78-02 | Direct; prove authoritative lookup/reconciliation recovers the durable effect |
| C78-03 | Concurrent same scope/key and same material input | G2 | I78-02 | Direct; concurrency proof must converge to one logical disposition/effect under operation contract |
| C78-04 | Same scope/key reused with changed material input | G2 | I78-03 | Direct; prove deterministic conflict and no second effect |
| C78-05 | Key reused after retention expiry | G2, G8 | I78-02, I78-03 | Partial; expiry boundary, tombstone/forgetting behavior and delayed replay need explicit policy |
| C78-06 | Multiple attempts; one fails before effect, another succeeds | G1, G2, G8 | I78-01, I78-02 | Direct; prove attempt outcomes do not overwrite logical command/effect disposition |
| C78-07 | Cancellation after external execution starts | G1, G2, G3, G8 | I78-01 | Partial; cancellation/compensation/reconciliation require dedicated transition and lineage proof |
| C78-08 | Event occurs at T1 but is recorded at T2 | G4 | I78-04 | Direct; prove occurred_at and recorded_at remain distinct |
| C78-09 | Producer clocks skew and timestamps appear reversed | G4 | I78-04 | Direct; prove wall-clock values are not used as causal order |
| C78-10 | Out-of-order events or stream sequence gap | G4 | I78-05 | Direct; prove stream scope, gap detection and declared recovery policy |
| C78-11 | Monotonic timer values from different processes/clocks are compared | G4 | I78-04, I78-05 | Direct; prove monotonic origins/scopes cannot be mixed |
| C78-12 | Snapshot says completed but later event shows uncertainty/reversal | G1, G3, G4 | I78-01, I78-06, I78-10 | Direct; prove snapshot as-of/watermark and later-event reconciliation |
| C78-13 | Null conflates unknown, withheld, absent and not applicable | G7, G8 | I78-12 | Direct; prove each state retains its distinct validation/assurance meaning |
| C78-14 | Decimal passes through binary floating point | G5 | I78-07 | Direct; exact round-trip and no silent value drift |
| C78-15 | Precision exceeds receiving profile | G5, G7, G8 | I78-07, I78-11 | Direct; prove reject/unsupported behavior, never silent truncation or pass |
| C78-16 | Line-by-line rounding differs from aggregate rounding | G5, G6 | I78-08 | Direct; prove rounding stage/authority is explicit and reproducible |
| C78-17 | Negative zero, plus sign, exponent or leading zeros | G5 | I78-07 | Partial; semantic equivalence belongs to F2, exact lexical acceptance/canonicalization belongs to F3 |
| C78-18 | Amount has no currency and verifier infers it from locale | G6, G7 | I78-09, I78-12 | Direct; prove no unauthorized currency inference |
| C78-19 | Currency minor unit confused with calculation precision | G5, G6 | I78-08, I78-09 | Direct; prove calculation and settlement/display precision are separate |
| C78-20 | FX rate/source amount overwritten by updated rate | G6 | I78-09 | Direct; prove source amount, target amount, rate/source/time and rounding provenance remain linked |
| C78-21 | Negative amount overloaded for refund and credit side | G3, G5, G6 | I78-10 | Direct; prove amount sign, business reversal and debit/credit direction are separate |
| C78-22 | Verifier does not support schema/profile/algorithm | G7, G8 | I78-11, I78-12 | Direct; unsupported cannot become pass or eligible |
| C78-23 | Producer marks not-applicable though profile requires check | G7, G8 | I78-12 | Direct; verifier independently enforces pinned profile requirements |
| C78-24 | Business outcome succeeds but journal posting/evidence publication did not occur | G1, G8 | I78-01, I78-11 | Direct; prove business success does not imply posting, evidence or publication success |

### 32.80.4. Candidate invariant coverage

| Invariant | Meaning retained from §32.78 | Primary groups | Scenario coverage | Proof obligation |
|---|---|---|---|---|
| I78-01 | No uncertainty laundering | G1, G2, G3, G8 | C78-01,02,06,07,12,24 | Unknown effect remains indeterminate until authoritative reconciliation |
| I78-02 | Retry identity stable; attempt identity distinct | G1, G2 | C78-01,02,03,05,06 | Concurrent/replayed attempts converge according to one logical request contract |
| I78-03 | Changed material input conflicts | G2 | C78-04,05 | Same scope/key with changed fingerprint cannot silently execute as a new request |
| I78-04 | Wall-clock time does not prove causality | G4 | C78-08,09,11 | Skewed clocks and mixed monotonic origins cannot establish causal order |
| I78-05 | Stream scope and gap policy explicit | G4 | C78-10,11 | Sequence uniqueness/scope, gap detection and recovery are deterministic |
| I78-06 | Snapshot qualified by as-of/version/watermark | G1, G4 | C78-12 | Snapshot cannot claim completeness beyond its declared boundary |
| I78-07 | Monetary values exact | G5 | C78-14,15,17 | Exact decimal round-trip, range/overflow and semantic equivalence are specified |
| I78-08 | Rounding explicitly authorized | G5, G6 | C78-16,19 | Stage, authority, mode and precision are explicit and testable |
| I78-09 | Currency identity explicit | G6 | C78-18,19,20 | No locale inference; FX provenance and source-value preservation |
| I78-10 | Sign, reversal and debit/credit separate | G3, G5, G6 | C78-12,21 | Refund/reversal and journal direction cannot be inferred from sign alone |
| I78-11 | Assurance fails closed | G5, G7, G8 | C78-15,22,24 | Unsupported, unevaluated or incomplete required evidence cannot pass |
| I78-12 | Applicability owned by pinned profile | G7, G8 | C78-13,18,22,23 | Producer cannot waive required validation; missingness semantics remain distinct |

**Coverage finding:** all 24 C78 scenarios map to at least one group and all 12 candidate invariants have at least one scenario. This is identifier coverage only. It does not mean all invariants are fully tested or that all groups have adequate edge-case depth.

### 32.80.5. Proof-obligation register and gaps

| Proof ID | Required demonstration | Groups | Current coverage |
|---|---|---|---|
| P80-01 | Concurrent same-key/same-input convergence | G2 | C78-03; direct |
| P80-02 | Same-key/changed-input conflict | G2 | C78-04; direct |
| P80-03 | Lost acknowledgement and crash recovery | G1, G2, G8 | C78-01/02; direct, but provider-specific reconciliation remains open |
| P80-04 | Key expiry and delayed replay boundary | G2, G8 | C78-05; partial; retention/tombstone policy absent |
| P80-05 | Attempt aggregation without status laundering | G1, G2 | C78-06; direct |
| P80-06 | Cancellation/compensation after effect initiation | G1, G2, G3 | C78-07; partial; explicit transition/lineage cases need expansion |
| P80-07 | Event order, sequence gaps and recovery | G4 | C78-08/09/10; direct |
| P80-08 | Clock skew and monotonic-origin separation | G4 | C78-09/11; direct |
| P80-09 | Snapshot/event divergence and watermark correctness | G1, G4 | C78-12; direct |
| P80-10 | Exact decimal round-trip and range/overflow | G5 | C78-14/15; partial; explicit overflow boundary absent |
| P80-11 | Rounding stage/mode reproducibility | G5, G6 | C78-16/19; direct for stage collision, mode/authority matrix still needed |
| P80-12 | FX provenance and immutable source amount | G6 | C78-20; direct |
| P80-13 | Sign/refund/reversal/direction separation | G3, G5, G6 | C78-21; direct but journal direction remains out of scope |
| P80-14 | Unsupported/not-evaluated fail-closed | G7, G8 | C78-22/24; direct |
| P80-15 | Profile-owned applicability and missing-value distinctions | G7, G8 | C78-13/23; direct |
| P80-16 | Error taxonomy and provider-code mapping preserves original detail | G8 | No dedicated C78 case; **gap** |
| P80-17 | Cross-domain business success vs posting/publication disposition | G1, G8 | C78-24; direct |
| P80-18 | Cross-process/replica idempotency scope and key authority | G2 | C78-03/04; partial; namespace/authority depends on F1 |
| P80-19 | Decimal lexical equivalence vs semantic equality | G5/F3 | C78-17; partial; F2 semantic equivalence and F3 grammar must be separately decided |
| P80-20 | Legal/currency catalog version changes and historical interpretation | G6 | No direct C78 case; **deferred jurisdiction/catalog gap** |
| P80-21 | Explicit null/absence/withheld behavior for each profile field | G7 | C78-13; partial; field-level policy not yet assigned |
| P80-22 | Retry safety matrix by operation and external side-effect type | G2, G3 | C78-01/02/07; partial; operation profiles not yet enumerated |

### 32.80.6. Gap classification and disposition

**Must close before F2 freeze:**
1. P80-04: define key expiry/reuse semantics and what remains queryable after retention expiry.
2. P80-06: specify cancellation versus compensation, effect lineage and reconciliation after cancellation races.
3. P80-10: define overflow/range behavior alongside precision limits; no silent truncation.
4. P80-16: add adversarial error-taxonomy/provider-code mapping cases and owner-preserving normalization rules.
5. P80-18: resolve F1 producer namespace/key-scope authority or explicitly constrain first-profile scope.
6. P80-21: define profile-level presence/null rules for required fields.
7. P80-22: enumerate operation classes and retry safety constraints.

**May be deferred only with explicit scope/owner:**
- P80-20 jurisdiction-specific currency catalog/versioning and legal rules. It must not be guessed or frozen into generic semantics; assign jurisdictional owner and revisit trigger.
- P80-19 exact lexical grammar belongs to F3, but F2 must first decide which decimal strings denote the same exact value.
- Detailed journal direction and posting rules remain outside F2 and require the accounting policy workstream.

### 32.80.7. Owner approval sheet (no approval implied)

| Group | Owner role required | Decision to approve | Required evidence |
|---|---|---|---|
| G1 | Semantic/Domain Contract Owner | State dimensions, ownership, terminality and aggregate disposition | Transition tables and state collision examples |
| G2 | Command/Effect Protocol Owner + Security reviewer | Scope/key/fingerprint, expiry, replay, reconciliation and retry safety | Concurrency, conflict, lost-ack and expiry proofs |
| G3 | Domain Event/Accounting Policy Owner | Cancellation, compensation, refund/reversal and lineage semantics | Race matrix and immutable effect lineage |
| G4 | Evidence/Time Contract Owner | Time vocabulary, clock/sequence and snapshot rules | Skew, gap, reordering and snapshot proofs |
| G5 | Monetary Semantics Owner | Decimal domain, precision, overflow and rounding authority | Exactness, overflow and rounding vectors |
| G6 | Currency/FX Data Owner | Currency identity, amount categories and FX provenance | Versioned currency source and conversion vectors |
| G7 | Contract/Profile Owner + Independent Verifier Owner | Missingness and applicability authority | Required-field and unsupported/not-applicable tests |
| G8 | Error Taxonomy Owner + Domain Owners | Layered error categories, mapping and recovery disposition | Provider mapping and cross-domain failure matrix |

Where a role is not yet assigned, the role remains a required responsibility, not an invented person or presumed authority. F1 must establish registry and producer authority before authoritative namespaces or cross-producer uniqueness are frozen.

### 32.80.8. F2 readiness assessment

- **Traceability:** complete at identifier level for G1–G8, F2-01…F2-10, C78-01…C78-24 and I78-01…I78-12.
- **Adversarial depth:** incomplete; P80-04, P80-06, P80-10, P80-16, P80-18, P80-21 and P80-22 need explicit closure.
- **Authority:** incomplete; F1 remains open.
- **Legal/jurisdictional semantics:** deliberately excluded pending authoritative research and ownership.
- **Implementation readiness:** not assessed; no schema, registry, validator, test harness or runtime behavior is authorized by this section.

**Conclusion:** F2 is not ready to freeze. The next work should close the mandatory gaps with focused adversarial supplements and owner decisions, rather than expanding generic vocabulary or beginning implementation.

**Next stage:** §32.81 should produce the missing adversarial supplements for P80-04/P80-06/P80-10/P80-16/P80-18/P80-21/P80-22, then update the coverage matrix. F1 remains an explicit dependency; PRODUCT_DECISIONS.md remains unchanged.


## 32.81. Adversarial Supplements for the Seven Mandatory F2 Gaps (2026-11-26)

**Status:** Architecture analysis and proof-design only. This section deepens P80-04, P80-06, P80-10, P80-16, P80-18, P80-21 and P80-22. It does not approve F2, resolve F1, define production retry behavior, or authorize implementation.

### 32.81.1. Method and interpretation

Each supplement defines a hostile setup, the unsafe shortcut to prevent, the required semantic outcome and the evidence needed to demonstrate it. A scenario is not considered closed merely because a proposed response is written down. Closure requires an owner-approved rule, profile scope, and an executable or independently reviewable proof appropriate to the eventual implementation.

Local scenario IDs S81-* are analysis labels only. They do not create registry identifiers. “Reject” means reject the requested interpretation or operation; it does not authorize deletion of received evidence.

### 32.81.2. P80-04 — Idempotency expiry, delayed replay and key reuse

**Unresolved owner choices:** key-retention duration; whether expired keys leave tombstones or compact fingerprints; when a key may be reused; how long effect lookup remains possible; and whether expiry is measured from first acceptance, terminal disposition or another declared event.

| Scenario | Hostile setup | Unsafe shortcut | Required outcome / proof |
|---|---|---|---|
| S81-01 | A client retries the same request immediately before and after the declared expiry boundary; clocks at client and server disagree | Client clock decides whether key is live | Server-side authoritative boundary; test exact-before, exact-at and exact-after semantics |
| S81-02 | Original request caused a durable external effect, but its acknowledgement was lost; the idempotency record expires before a delayed retry arrives | Treat expired key as proof that no prior effect exists | Expiry must not erase unresolved effect uncertainty; reconcile through durable effect/provider reference or retain a safe tombstone |
| S81-03 | A key is reused after expiry with materially different input while an old delayed message is still in flight | Reuse key and execute both payloads | Explicit key-generation/epoch or retention policy prevents ambiguous cross-generation replay; prove delayed old message cannot bind to new request |
| S81-04 | Two replicas observe the same key near expiry and race: one accepts replay while the other accepts new generation | Local cache or replica clock makes independent decisions | One authoritative serialization/consistency rule; concurrent boundary test yields one deterministic disposition |
| S81-05 | Cleanup removes detailed request data but leaves an audit/effect reference | Assume deletion of full record means key is reusable safely | Define minimum retained non-sensitive tombstone/effect index, purpose and privacy boundary; prove no secret payload retention is required |
| S81-06 | A replay arrives after expiry but the original request is still indeterminate | Treat expiry as terminality | Unknown effect remains unknown; expiry governs deduplication retention, not business outcome |

**Recommended default (proposal):** expiry is not an assertion that the prior operation did not occur. While an effect is unresolved, retain sufficient non-sensitive reconciliation identity or prohibit unsafe key reuse. Key reuse must be an explicit generation/namespace policy, not an accidental consequence of cache eviction.

**Required proof package:** boundary tests; concurrent multi-replica race; delayed-message test; lost-acknowledgement recovery; cleanup/tombstone privacy review; and evidence that a key's expiry cannot turn an indeterminate effect into a fresh safe-to-execute request.

### 32.81.3. P80-06 — Cancellation/compensation races and effect lineage

**Unresolved owner choices:** cancellation cutoff semantics; authority to cancel after dispatch; whether cancellation is best-effort or guaranteed for each operation; compensation owner; effect finality; and lineage requirements.

| Scenario | Hostile setup | Unsafe shortcut | Required outcome / proof |
|---|---|---|---|
| S81-07 | Cancellation request races with worker dispatch; both acquire different locks or process messages in opposite order | “Cancel accepted” is treated as “effect prevented” | Distinguish cancellation requested, dispatch prevented, provider cancellation confirmed and effect indeterminate; prove a single declared ordering/serialization rule |
| S81-08 | Provider executes payment while local cancellation request is in flight | Rewrite payment outcome as cancelled | Preserve executed effect; cancellation may fail or require a separate compensating/refund operation |
| S81-09 | Provider confirms cancellation but a delayed success callback arrives later | Last callback wins | Reconcile against authoritative provider operation identity/version; retain both observations and resolve conflict by declared provider semantics |
| S81-10 | Compensation is initiated twice by duplicate events or concurrent workers | Create duplicate refund/reversal | Compensation has its own idempotency identity and explicit link to original effect; prove at-most-one logical compensation per declared scope |
| S81-11 | Partial effect occurs (for example, one component succeeds and another fails) and cancellation is requested | Treat aggregate operation as wholly cancelled | Preserve per-effect/component dispositions; compensation scope must identify exactly which durable effects it offsets |
| S81-12 | Original effect is compensated, then a late reversal/refund event arrives | Delete or overwrite prior compensation | Append a new linked fact and reconcile net disposition; no history rewrite or unlinked negative amount |
| S81-13 | Cancellation request times out and no provider query is available | Infer cancellation or non-execution from timeout | Explicit indeterminate cancellation/effect state; block unsafe automatic retry and surface reconciliation requirement |

**Recommended default (proposal):** cancellation is a command/intent, not a reversal of history. The system records separate cancellation and original-effect dispositions. Compensation is a new effect with its own identity, idempotency and lineage to the exact original effect(s). Partial execution must remain representable.

**Required proof package:** dispatch/cancel race matrix; callback reordering; duplicate compensation; partial-effect test; provider reconciliation proof; lineage integrity check. Journal debit/credit treatment is explicitly outside this F2 supplement.

### 32.81.4. P80-10 — Decimal bounds, overflow and exact-value preservation

**Unresolved owner choices:** maximum integer/fractional digits by profile and field; intermediate calculation precision; overflow/underflow policy; accepted exponent notation; and which boundaries may round.

| Scenario | Hostile setup | Unsafe shortcut | Required outcome / proof |
|---|---|---|---|
| S81-14 | Value has one more integer digit than the profile permits | Silent truncation, wraparound or conversion to float | Explicit range/overflow rejection; preserve original input evidence and report the violated bound |
| S81-15 | Fractional digits exceed declared scale but the value is exactly representable after trailing-zero normalization | Reject all excess lexical digits or round silently | Separate semantic value from lexical form; accept/reject according to explicit value and representation rules, never implicit rounding |
| S81-16 | Intermediate multiplication/addition exceeds storage precision although final rounded result appears in range | Round each intermediate operation invisibly | Declared intermediate precision and overflow policy; prove deterministic result or explicit failure |
| S81-17 | Very small nonzero value underflows a receiving representation | Convert to zero | Reject or preserve exact value according to profile; never silently collapse nonzero to zero |
| S81-18 | Negative zero, leading plus, exponent notation and trailing zeros represent potentially equivalent lexical forms | Treat lexical spelling as a different amount or normalize before semantic policy exists | F2 defines numeric equivalence; F3 later defines accepted lexical grammar and canonical form |
| S81-19 | One line amount is rounded before aggregation while another path aggregates exact values first | Both paths claim same policy | Explicit rounding stage and reproducible vectors; no implicit line-vs-total policy |
| S81-20 | A value is valid in producer profile but exceeds receiver profile | Receiver truncates to fit | Reject/unsupported with preserved source value; profile incompatibility cannot silently alter amount |

**Recommended default (proposal):** monetary values are exact decimal values. Bounds are explicit per profile/field. Overflow and underflow fail visibly; rounding is allowed only at an authorized, named stage. Binary floating point is never an authoritative conversion path.

**Required proof package:** max/min boundaries; integer/fractional overflow; intermediate precision; underflow; exact round-trip; line/aggregate rounding vectors; producer/receiver profile mismatch. No precision ceiling or rounding mode is selected by this section.

### 32.81.5. P80-16 — Error taxonomy and provider-code mapping

**Unresolved owner choices:** core error categories and ownership; retryability authority; mapping/versioning policy for provider codes; preservation of raw provider response; and treatment of unknown codes.

| Scenario | Hostile setup | Unsafe shortcut | Required outcome / proof |
|---|---|---|---|
| S81-21 | Provider returns an unknown code with HTTP success but no reliable effect disposition | Map unknown code to success | Preserve raw response; classify as unknown/unsupported effect disposition; require reconciliation where effect may have occurred |
| S81-22 | Same provider code means transient in one operation and terminal in another | Global code map marks all occurrences retryable | Mapping is operation/profile scoped and versioned; retryability is not inferred from transport status alone |
| S81-23 | Authentication failure occurs before command acceptance | Classify as business rejection | Keep transport/auth/acceptance/domain layers distinct; prove no business effect claim is made without evidence |
| S81-24 | Provider says “duplicate” but the duplicate references a different request payload | Treat duplicate as successful idempotent replay | Compare authoritative request identity/fingerprint; changed-input conflict remains conflict |
| S81-25 | Provider response body is malformed or truncated after request dispatch | Map parse failure to no effect | Separate response parsing failure from effect uncertainty; preserve available bytes and reconcile |
| S81-26 | Provider code mapping changes in a later adapter release | Reinterpret old evidence using latest mapping | Pin mapping/profile version to evidence; historical interpretation remains reproducible |
| S81-27 | A provider code is unknown to verifier but producer declares it harmless | Trust producer classification | Fail closed for assurance; allow extension mapping only under trusted/versioned owner policy |

**Recommended default (proposal):** classify errors by layer and operation, preserve original provider evidence, and separate retryability from severity and effect certainty. Unknown provider codes never default to success or safe-to-retry. Mapping rules are versioned and pinned for historical interpretation.

**Required proof package:** provider code mapping table with version; unknown-code tests; malformed/truncated response after dispatch; operation-specific retry classification; historical replay under old mapping; raw-evidence retention/privacy review.

### 32.81.6. P80-18 — Cross-process/replica idempotency scope and F1 authority

**Unresolved owner choices:** authoritative producer namespace, key-scope authority, stable identity across devices/replicas, namespace lifecycle and uniqueness proof. These depend on F1-01/F1-03/F1-06 and registry/trust ownership.

| Scenario | Hostile setup | Unsafe shortcut | Required outcome / proof |
|---|---|---|---|
| S81-28 | Two devices create same local key independently | Assume UUID collision probability is the full uniqueness contract | Explicit producer namespace + scope; local random IDs alone do not define authority |
| S81-29 | Two replicas receive same logical request but generate different local scope values | Treat each replica as a separate command | Stable logical request identity is propagated or resolved through an authoritative coordination boundary |
| S81-30 | Same key appears under two producer namespaces | Global key-only uniqueness rejects unrelated requests or merges them | Uniqueness is scoped by authoritative namespace/scope; cross-producer identity remains distinct |
| S81-31 | Producer namespace is renamed/rotated during offline period; delayed request arrives with old namespace | Reassign old key to new namespace | Namespace lifecycle and alias/retirement semantics preserve historical identity; no silent identity substitution |
| S81-32 | A cloned device/database replays an old outbox entry | Assume device-local sequence proves freshness | Server/coordination boundary detects duplicate logical request and reconciles effect; clone identity and replay are auditable |
| S81-33 | Same logical command is retried after app reinstall or local database restore | Generate a new logical identity and execute again | Recovery identity must survive supported backup/restore workflows or be reconciled by stable business/provider reference |
| S81-34 | Namespace authority or registry release is unknown/revoked | Trust self-declared producer identity | No authoritative cross-producer uniqueness/authenticity claim; fail closed or constrain operation to explicitly local scope |

**Recommended default (proposal):** distinguish local uniqueness from cross-producer authority. Stable namespace and logical request scope must survive retries/replicas for the declared operation. F1 must assign the authority and lifecycle before global uniqueness claims can be made.

**Required proof package:** multi-replica concurrency; offline replay; cloned database/outbox; reinstall/restore; namespace rotation; unknown/revoked authority. Until F1 is resolved, any first profile must explicitly limit its uniqueness guarantee to a named local scope.

### 32.81.7. P80-21 — Field presence, null semantics and profile requirements

**Unresolved owner choices:** per-field requiredness; whether explicit null is permitted; distinction between absent, unknown, withheld and not applicable; and authority for profile-specific exceptions.

| Scenario | Hostile setup | Unsafe shortcut | Required outcome / proof |
|---|---|---|---|
| S81-35 | Required field is absent | Treat absent as null/default | Reject incomplete artifact/command under that profile; no inferred default unless expressly authorized |
| S81-36 | Field is present with null where null is forbidden | Treat present-null as equivalent to absent or unknown | Apply explicit field rule; report the precise violation |
| S81-37 | Value is withheld for privacy but producer sends null | Verifier interprets as unknown or not applicable | Distinguish withheld from unknown/absent where assurance or workflow differs; privacy policy controls disclosure |
| S81-38 | Producer declares not-applicable for a field required by pinned profile | Trust producer assertion | Independent verifier applies pinned profile; reject applicability override |
| S81-39 | Optional field is omitted in one version and explicit null in another | Treat both as equivalent without contract rule | Versioned field semantics define equivalence; no cross-version inference |
| S81-40 | Empty string, empty array, zero and false are used to represent missing data | Treat falsy values as absent | Type/value semantics remain distinct; only explicit profile rules may define sentinel values |
| S81-41 | Redacted derivative removes a field but claims same completeness as source | Inherit source assurance | Derivative has its own identity, lineage and assurance; removed/withheld content changes applicable claims |

**Recommended default (proposal):** requiredness and nullability are profile-owned. Absent, null, unknown, withheld, not-applicable, unsupported and not-evaluated are not universal synonyms. Producer declarations cannot waive required checks. Redaction creates a derivative with a reduced or separately qualified assurance claim.

**Required proof package:** field-by-field presence/null matrix; required-field omission; explicit-null rejection/acceptance; falsy-value tests; profile version transition; producer applicability override; redaction lineage and assurance downgrade/re-evaluation.

### 32.81.8. P80-22 — Operation-specific retry safety matrix

**Unresolved owner choices:** operation classes; whether the operation is read-only, idempotent write, non-idempotent write or compensatable effect; which layer may retry; and the evidence required before retry after an uncertain response.

| Operation class | Example shape (illustrative only) | Default retry posture (proposal) | Required proof |
|---|---|---|---|
| Read-only query | Fetch provider status by stable reference | Retry may be allowed with bounded policy | Query has no business side effect; stale/replica consistency is understood |
| Idempotent command | Submit same logical request under stable scope/key | Retry only with same key and same material fingerprint | Concurrent duplicate and lost-ack convergence |
| Non-idempotent command | Create a new external transfer without provider idempotency support | Do not automatically retry after dispatch uncertainty | Reconciliation or human/controlled decision before reissue |
| Conditionally idempotent command | Provider guarantees deduplication only within a time window | Retry only within proven window; after it, reconcile | Boundary/clock/retention proof and provider contract evidence |
| Compensatable effect | Execute payment then issue refund/compensation | Compensation is a new command, not retry/rollback | Separate identity, idempotency and lineage |
| Local transactional write | Commit local state within one transaction boundary | Retry only according to transaction outcome and idempotency contract | Crash-before/after-commit and lost-ack tests |
| Outbox/inbox delivery | Deliver an event with stable message identity | At-least-once delivery may be acceptable if consumer deduplicates effects | Duplicate delivery, ordering and inbox retention proof |
| Unknown/unsupported operation | Provider/adapter semantics not established | No automatic side-effect retry | Fail-closed classification and explicit owner review |

**Recommended default (proposal):** retry permission is operation- and phase-specific, not a global boolean. A transport timeout before dispatch is different from timeout after dispatch. An operation without proven idempotency or authoritative reconciliation must not be automatically reissued after an uncertain effect.

**Required proof package:** operation inventory; side-effect classification; dispatch boundary; provider idempotency guarantees and expiry; retry owner; bounded backoff/attempt policy (implementation later); reconciliation path; duplicate-effect tests; and explicit manual/exception path.

### 32.81.9. Cross-gap interaction matrix

| Interaction | Combined failure | Required invariant |
|---|---|---|
| Expiry × unknown effect | Dedup record expires while external effect may exist | Expiry cannot imply no effect or safe reuse |
| Expiry × replica race | Replicas disagree on key generation | One authoritative scope/generation rule |
| Cancellation × retry | Cancellation response lost; worker retries original command | Cancellation and original command identities/dispositions remain separate |
| Compensation × duplicate delivery | Duplicate event triggers duplicate refund | Compensation has its own idempotency and original-effect lineage |
| Decimal overflow × retry | Receiver rejects value; sender retries altered/rounded amount under same key | Changed material input conflicts; no silent rounding |
| Error mapping × uncertain effect | Unknown provider error classified retryable | Unknown code cannot authorize side-effect retry |
| Namespace rotation × offline outbox | Old command delivered after producer identity change | Stable historical namespace and explicit lifecycle |
| Null × redaction | Redacted required field treated as ordinary absence | Derivative assurance and disclosure semantics are explicit |
| Retry matrix × retention expiry | Provider dedupe window expires before local retry | Reconcile before retry; local key retention cannot extend provider guarantee |
| Business success × posting failure | External operation succeeds but local accounting posting fails | Business effect and accounting posting remain separate dispositions |

### 32.81.10. Updated gap disposition

| Gap | Supplement coverage | Remaining owner decision | Freeze status |
|---|---|---|---|
| P80-04 | S81-01…06 | expiry origin/duration, tombstone, reuse and unresolved-effect retention | Open |
| P80-06 | S81-07…13 | cancellation cutoff, compensation authority, partial-effect semantics | Open |
| P80-10 | S81-14…20 | numeric bounds, intermediate precision, overflow/underflow, rounding | Open |
| P80-16 | S81-21…27 | error owners, mapping lifecycle, retryability and unknown-code policy | Open |
| P80-18 | S81-28…34 | F1 namespace/producer authority, local-vs-global scope | Open |
| P80-21 | S81-35…41 | field-level requiredness/nullability and profile exception authority | Open |
| P80-22 | operation matrix + cross-gap cases | operation inventory, provider evidence and retry authorization | Open |

**Coverage result:** 35 new local adversarial supplements (S81-01…S81-41) now deepen the seven previously identified gaps. These are proposed proof cases, not executed tests. All seven gaps remain open pending owner decisions and implementation-independent evidence.

### 32.81.11. Conditions for closing each gap

A gap may be marked closed only when all applicable conditions hold:
1. A named owner role is accepted; where no person is assigned, the role and escalation path are explicit.
2. The semantic rule and profile scope are approved, including alternatives rejected and rationale.
3. The rule is mapped to affected F2 groups, C78 cases, I78 invariants and S81 supplements.
4. The proof method and expected outcomes are defined; later implementation tests must exercise relevant concurrency/crash boundaries.
5. Privacy, retention and audit consequences are reviewed where identities, provider payloads or tombstones are retained.
6. No F3 representation choice or implementation default silently substitutes for the owner decision.

### 32.81.12. What remains deliberately undecided

This section does not set key-retention durations, tombstone schema, provider-specific cancellation semantics, decimal precision/scale ceilings, rounding mode, provider error-code enums, producer namespace format, field-level JSON nullability, retry counts/backoff, journal posting rules, tax treatment or legal retention periods. It does not choose a database, queue, provider, schema language or runtime implementation.

**Conclusion:** the seven gaps now have adversarial proof designs, but they are not closed. F1 authority remains a blocker to global producer/key-scope claims. F2 is still not ready to freeze.

**Next stage:** §32.82 should perform a cross-gap consistency review: verify that the proposed owner decisions do not contradict each other, identify minimum first-profile scope boundaries that can be stated without pretending F1 is resolved, and prepare a consolidated owner decision sheet with explicit approve/defer/reject choices. PRODUCT_DECISIONS.md remains unchanged.


---

## 32.82. Cross-Gap Consistency Review and First-Profile Owner Decision Sheet (2026-11-26)

**Status:** Cross-gap architecture review and owner decision packet. Recommendations below are proposals only. No F1/F2 decision is approved, no first profile is frozen, and no schema, validator, harness, runtime retry policy, accounting posting rule, or production behavior is authorized.

### 32.82.1. Review scope and evidence correction

This review reconciles the seven mandatory gaps in §§32.80–32.81 against the F1 authority dependencies, F2 groups G1–G8, the C78 scenarios, I78 invariants, and the S81 proof designs. The review distinguishes semantic consistency from owner approval and executable proof.

**Scenario-count correction:** the detailed tables in §32.81 contain **41** uniquely numbered adversarial scenarios, not 35: P80-04 has S81-01…06 (6); P80-06 has S81-07…13 (7); P80-10 has S81-14…20 (7); P80-16 has S81-21…27 (7); P80-18 has S81-28…34 (7); and P80-21 has S81-35…41 (7). Total: 6 + 5×7 = 41. P80-22 adds an operation-class retry matrix and cross-gap interactions, not another numbered S81 range. Any previous “35 scenarios” summary is superseded by this verified count. The IDs remain local analysis labels, not registry identifiers.

### 32.82.2. Cross-gap consistency findings

| Review ID | Interacting areas | Consistent rule required | Remaining dependency |
|---|---|---|---|
| CG82-01 | F1 identity; idempotency scope; expiry; offline outbox | A logical command identity, producer identity, attempt identity, and effect identity remain distinct. Expiry cannot prove non-execution or authorize key reuse. | F1-01…F1-04; F2-G2 |
| CG82-02 | Local idempotency; provider deduplication window; retry | Local retention and provider deduplication are separate guarantees. A local key cannot extend a provider's deduplication promise. Reconcile before retry after the provider window or when effect state is unknown. | F2-G2/G8; provider contract evidence |
| CG82-03 | Error taxonomy; effect uncertainty; retry class | An error label alone never authorizes a side-effect retry. Retry requires operation class, execution phase, effect disposition, idempotency proof, and applicable provider semantics. Unknown/unsupported errors fail closed. | F2-G1/G2/G8 |
| CG82-04 | Cancellation; compensation; duplicate delivery | Cancellation is an intent/request, not proof that an effect was prevented. Compensation is a new effect with its own identity/idempotency and explicit lineage to the exact original effect(s). | F2-G1/G2/G3 |
| CG82-05 | Decimal value; request fingerprint; changed-input replay | Semantic amount equality, lexical representation, canonical bytes, and request fingerprint are separate layers. No rounding or float conversion may silently change a material input under an existing key. | F2-G2/G5; F3 encoding |
| CG82-06 | Missingness; applicability; redaction; assurance | Absent, explicit null, unknown, not applicable, and withheld/redacted remain distinguishable. A producer cannot unilaterally declare a required check not applicable. A redacted derivative has its own identity/lineage and cannot inherit unsupported completeness claims. | F2-G7/G8; F5/F7 |
| CG82-07 | Expiry; clocks; event history; retention | Client wall-clock time cannot decide key expiry or causal order. The authoritative boundary, time source, retention start event, and unresolved-effect exception must be explicit; event time is not stream order. | F2-G2/G4; F7 |
| CG82-08 | External business success; local posting failure | A successful external effect and a failed/unavailable accounting posting are separate dispositions. Repairing the local posting must not re-execute the external effect; posting retry has its own identity and reconciliation evidence. | F2-G1/G2/G8; later Accounting Core posting contract |
| CG82-09 | Cancellation; retry matrix; compensation | Retrying the original command, retrying a cancellation request, and issuing compensation are three different operations. Each needs its own phase-specific retry rule and identity. | F2-G2/G3/G8 |
| CG82-10 | Provider error mapping; version changes; audit | Provider-code mappings are versioned adapter knowledge. Unknown codes remain unknown; remapping historical observations must preserve the mapping version and original provider evidence. | F2-G8; F1 registry/compatibility authority |
| CG82-11 | Multi-device identity; namespace rotation; restore/reinstall | A restored or cloned producer must not silently create a second authority for the same identity space. No global uniqueness or cross-replica convergence claim is valid until producer namespace authority and lifecycle are approved. | F1-01…F1-04; F2-G2 |
| CG82-12 | Overflow; compensation amount; currency/rounding | Compensation must reference the exact original effect and preserve its source amount/currency evidence. Overflow is rejection, not wraparound, truncation, float fallback, or implicit zero; rounding requires a separately approved authority and stage. | F2-G3/G5/G6 |

**Consistency result:** the proposals can be made mutually consistent if these separations are preserved. The review found no justification for collapsing the listed dimensions into a universal status, retryable flag, signed amount, nullable field, or shared identity. The dependencies above remain open; this is not a finding that F1/F2 are resolved.

### 32.82.3. Minimum first-profile boundary — candidate only

The following is a proposed boundary for a first **conformance/evidence profile**, not a production payment profile and not a decision to implement. It is intentionally narrow enough to avoid silently resolving F1/F2:

**Candidate inclusions**
1. Pin an exact profile and contract version for every evaluated run; no authoritative floating “latest” reference.
2. Keep command, attempt, producer, idempotency, business outcome, durable effect, accounting posting, evidence-validation, and publication identities/statuses distinct.
3. Exercise same-identity/same-input convergence, changed-input conflict, lost acknowledgement, expiry-boundary, delayed replay, and concurrent duplicate cases.
4. Include synthetic provider behavior only where the provider's deduplication and lookup guarantees are explicitly declared by the test fixture; do not infer real-provider guarantees.
5. Exercise cancellation intent, confirmed prevention, indeterminate cancellation, partial effects, and separate compensating effects with lineage.
6. Use exact decimal input representation in fixtures and test overflow rejection. Keep numeric ceilings, calculation precision, rounding, currency catalog, FX and tax policy outside the profile until approved.
7. Make field requiredness and applicability profile-owned. Preserve absent, null, unknown, not-applicable, and withheld/redacted distinctions wherever the profile uses them.
8. Distinguish event/request time, observation time, record time, stream sequence, and monotonic duration where present; do not infer causality from wall-clock timestamps.
9. Treat external business success and local accounting-posting failure as separately observable outcomes. Any journal fixture must use an explicitly synthetic policy and must not be represented as production account mapping.
10. Preserve raw evidence, mapping/profile versions, corrections, and redaction lineage under the eventual approved retention policy.

**Explicit exclusions until owner decisions and separate evidence exist**
- No global producer namespace or cross-device uniqueness claim.
- No claim of exactly-once external execution.
- No automatic retry after an indeterminate side effect or unknown provider error.
- No provider-specific cancellation, refund, settlement, or deduplication guarantee without an authoritative provider contract.
- No frozen status tokens, error enums, JSON nullability, canonical byte grammar, schema, or registry identifier.
- No universal decimal limits, rounding mode, currency/FX defaults, journal debit/credit mapping, tax treatment, or legal retention period.
- No production payment execution, production posting behavior, or claim of statutory/accounting compliance.

**Profile gate:** even this candidate cannot be frozen until F1 authority prerequisites and the applicable F2 semantic decisions are approved or explicitly deferred with an owner, trigger, and stated capability exclusion. A deferred global identity decision must not be disguised as local identity that later changes meaning.

### 32.82.4. Consolidated owner decision sheet

For each row the owner must choose exactly one disposition: **Approve**, **Defer**, or **Reject**. “Defer” requires a responsible owner role and a trigger/review condition. “Reject” requires the replacement rule and rationale. Silence or continued discussion is not approval.

| Decision | Scope to decide | Recommended direction (proposal) | Dependency / consequence |
|---|---|---|---|
| F1-01 | Identifier authority and namespace | PinMarket organization-level ecosystem authority (not the Marketplace application); concrete URI/domain and control evidence deferred | Partially approved; blocks authoritative identifiers until URI/control evidence is resolved |
| F1-02 | Registry/release authority | PinMarket organization owns Registry; maintenance separated from release approval; recorded authorized approval after independent review; immutable releases | Approved at governance-model level; detailed role collision/lifecycle/compatibility and operational controls remain open |
| F1-03 | Producer namespace | Stable, non-recycled identity per independent writer; no ambiguous concurrent clone/restore reuse; fork with predecessor lineage when exclusivity is unproven | Partially approved at identity-boundary level; format, global uniqueness assurance, offline detection, trust and full lifecycle open |
| F1-04 | Identity classes | Separate definition/governance, producer/execution, command/attempt, outcome/effect, idempotency, evidence/publication identities; model lineage primarily as relationships | Approved at semantic/non-collision level; technical construction remains open |
| F1-05 | Correlation | Distinguish correlation, trace, span/activity and typed causation; optional grouping metadata with no identity/causation/order/dedup/auth authority | Approved at semantic/non-authority level; technical representation remains open |
| F1-06 | Role collision | Define permitted Contract/Registry/Producer/Release/Verifier combinations and assurance downgrade | Blocks assurance claims |
| F1-07 | Registry lifecycle | Immutable draft/review/approved/active/deprecated/retired lifecycle, or an explicitly specified alternative | Blocks lifecycle authority |
| F1-08 | Historical resolution | Resolve exact immutable releases; no floating latest for authoritative evaluation | Required for reproducibility |
| F1-09 | Compatibility authority | Assign the authority/process for breaking, compatible and editorial changes | Required for safe evolution |
| F2-G1 | State dimensions and terminality | Orthogonal state dimensions with an owner per dimension; unknown effect remains explicit | Required before status vocabulary |
| F2-G2 | Idempotency, expiry, uncertain effects and retry | Stable scoped identity/fingerprint; changed-input conflict; expiry does not prove non-execution; reconcile uncertain effects before retry | Depends on F1-03/04 |
| F2-G3 | Cancellation, compensation and reversal | Preserve original effects; cancellation is not reversal; compensation is a separate linked effect | Required before lifecycle freeze |
| F2-G4 | Time, history and snapshots | Distinct time concepts; scoped sequence/gap rules; no causal order from wall clock | Required for replay/reconciliation |
| F2-G5 | Decimal, precision and rounding | Exact decimal semantics; explicit bounds and overflow behavior; rounding only under declared authority/stage | Must precede numeric schema constraints |
| F2-G6 | Currency and conversion | Explicit currency identity; preserve source and converted values with provenance; no implicit default | Legal/catalog research remains separate |
| F2-G7 | Missingness and applicability | Distinguish absent/null/unknown/not-applicable/withheld; pinned profile owns applicability | Required for validation and redaction |
| F2-G8 | Errors and cross-domain disposition | Layered errors; unknown provider codes fail closed; business success is not posting/validation/publication | Requires mapping ownership/versioning |

**Recommended review order:** F1-01…F1-04 first; then F1-05…F1-09; then F2-G1…G4; then F2-G5/G6; then F2-G7/G8. F2 research may proceed in parallel, but no F1-dependent global guarantee is to be frozen early.

### 32.82.5. Owner response and recording protocol

For each decision, record:
- disposition: approve / defer / reject;
- exact accepted rule or replacement text;
- accountable owner role;
- rationale and rejected alternatives;
- profile(s) and capability limits affected;
- mapped C78/I78/S81 proof obligations;
- implementation-independent acceptance evidence;
- privacy, retention, legal, and accounting-policy dependencies, where applicable.

Only explicit owner approvals that are added to PRODUCT_DECISIONS.md become product decisions. Deferrals and rejected proposals remain in OPEN_DECISIONS.md with their owner and trigger. This section itself does not update PRODUCT_DECISIONS.md.

### 32.82.6. Freeze readiness and next step

- Cross-gap semantic consistency: **reviewed at proposal level**.
- S81 scenario inventory: **41 unique numbered cases verified**; scenarios are not executed tests.
- F1: **open**; authority and producer identity are unresolved.
- F2: **open**; G1–G8 require owner dispositions.
- First conformance/evidence profile: **candidate only; not frozen**.
- F3 canonical encoding and authoritative schemas: **not authorized**.
- Production retry/provider behavior, journal posting, tax and legal policy: **not approved**.

**Next step:** obtain the owner's approve/defer/reject dispositions for F1 and F2. After those are recorded, reconcile the selected rules against C78/I78/S81, then proceed to F3 only for semantics that are actually frozen. Do not start schema implementation or claim conformance before the applicable freeze gates pass.

**Accounting Core boundary:** this benchmark/evidence-contract work does not complete or replace Journal Posting Patterns. Sales, receipts/payments, prepayments, cheques, POS/PSP, transfers, bank reconciliation, returns and marketplace settlement still require their own approved accounting recognition and posting policies. Synthetic benchmark fixtures must not be mistaken for those production policies.

### 32.83. F1-01 Owner Decision — PinMarket Organization Namespace Governance (2026-11-26)

#### 32.83.1. Decision and scope

The product owner approved **PinMarket organization-level governance ownership** for the ecosystem-wide identifier namespace and official contract/registry authority.

The authority is the accountable organization/project authority governing the PinMarket ecosystem. It is **not** the Marketplace application, Marketplace runtime, Marketplace database, or a specific repository. Accounting will not create a competing independent namespace authority.

This establishes one governance root for official ecosystem identifiers and contracts while preserving separate product ownership and bounded contexts for Accounting, Inventory, Marketplace, Logistics, and future products.

#### 32.83.2. Required independence properties

1. Namespace governance is a control-plane responsibility; it does not imply a shared runtime, database, deployment, repository, or release train.
2. Accounting remains independently usable, Offline-First, and available to businesses with no Marketplace membership or connectivity.
3. Namespace governance does not transfer ownership of private accounting, inventory, marketplace, or logistics business data.
4. Accounting's private ledger and unrelated financial activity are not copied to the PinMarket platform merely because the organization governs identifiers.
5. Product contracts remain product/domain-owned; central governance controls authority, registration, lifecycle, and publication rules without taking over each product's business semantics.
6. Issued identifiers must remain stable and resolvable despite repository, hosting, infrastructure, domain, or organizational changes. A governance transfer must be explicit, authenticated, auditable, and preserve historical resolution.

#### 32.83.3. Deferred details and proof obligations

The decision does **not** select a concrete URI/domain or namespace syntax. Before any authoritative identifier or registry release is published, the following must be established:

- verified organizational control and sustainable maintenance of the chosen URI/domain or other namespace authority;
- long-term custody, renewal, recovery, and transfer arrangements;
- legal-entity and accountable-owner mapping;
- named registry/release/review responsibilities, coordinated with F1-02 and F1-06;
- whether formal URN registration is required. URN-like strings already observed remain non-authoritative unless registration is independently established.

**Deferral owner:** PinMarket organization owner / project owner, supported by the technical architecture owner.

**Review trigger:** Before publication of any authoritative namespace identifier, schema, profile, or registry release, or earlier if the organization's legal/control structure changes.

#### 32.83.4. F1 status and non-implications

F1-01 is **partially approved**: the organizational authority direction is approved; concrete URI/domain and proof of durable control are deferred.

This decision does not approve F1-02…F1-09, global producer uniqueness, producer restore/clone/rotation behavior, identity-class details beyond the already proposed separation, role-collision policy, registry lifecycle/release workflow, compatibility authority, F2 semantics, schemas, canonical encoding, or implementation.

F1 remains open. No authoritative namespace value may be minted or claimed on the strength of this decision alone.

### 32.84. F1-02 Owner Decision — Registry Ownership and Official Release Governance (2026-11-26)

#### 32.84.1. Approved governance owner

The owner approved the **PinMarket organization** as the accountable owner of the ecosystem-wide official contract/identifier Registry. The organization retains ultimate responsibility for Registry integrity, continuity, and authoritative publication. This is consistent with F1-01 and does not assign ownership to the Marketplace application or its runtime.

#### 32.84.2. Separation of maintenance and release approval

The following responsibilities are distinct:

- **Registry Maintainer:** curates Registry records, prepares proposed changes, preserves historical releases, and operates approved maintenance tooling.
- **Release Approver:** evaluates the required approval evidence and authorizes an official release.
- **Independent Reviewer:** reviews the proposed release and its evidence before official publication.

A Registry Maintainer's access or ability to prepare/publish a candidate artifact is not, by itself, authority to make that artifact an official release. Official status requires a recorded approval by an authorized Release Approver after required independent review. The approval record must be attributable, auditable, and bound to the exact immutable release artifact.

This decision requires distinct responsibilities and independent review, but does not require three or four different people or separate organizations. Permitted role combinations, exceptions, and assurance consequences are governed by F1-06 and the relevant release-risk policy.

#### 32.84.3. Immutability and continuity

Once officially released, a Registry release is immutable. A correction, withdrawal notice, or semantic change must be represented through a subsequent governed release or lifecycle event; historical artifacts must remain preserved and resolvable.

Operational responsibilities attach to accountable roles or mandates, not named individuals. Personnel changes must not silently transfer, erase, or invalidate Registry authority or historical approvals.

#### 32.84.4. Explicitly unresolved details

F1-02 approval does not yet define:

1. Permitted role combinations, separation-of-duty exceptions, and assurance downgrades (F1-06).
2. Registry lifecycle states and transition rules (F1-07).
3. Compatibility authority and breaking/compatible/editorial classification (F1-09).
4. Named people, staffing, succession, emergency release procedures, or legal mandates.
5. Authentication, cryptographic signatures, key custody, approval-evidence format, publication tooling, and technical enforcement.
6. Risk-tiered review depth and detailed operational runbooks.

**Owner:** PinMarket organization / project owner.

**Review trigger:** Before the first authoritative Registry release, and whenever organizational authority, role assignments, or release-risk policy changes.

#### 32.84.5. F1 status and non-implications

F1-02 is **approved at governance-model level**. F1-01 remains partially approved because the concrete namespace URI/domain and durable-control evidence are deferred. F1-03…F1-09 remain open.

No production Registry, schema, canonical encoding, signing implementation, release automation, or authoritative publication is authorized by this decision alone.

### 32.85. F1-03 Owner Decision — Producer Identity Boundary (2026-11-26)

#### 32.85.1. Approved invariant

The owner approved the foundational producer-identity rule:

- Every independently writable Accounting installation/replica has its own stable, non-recycled producer identity.
- A producer identity cannot be concurrently reused by independently writable clones or restores.
- A copied/restored instance may resume with the prior identity only after exclusive continuity/ownership is established.
- If exclusivity cannot be established, the instance must fork to a new producer identity and preserve an explicit lineage link to the predecessor.
- Producer identity denotes an independent writer. It is not a person, store, legal entity, physical device fingerprint, process, or database-file identity. Multiple coordinated processes using one coordinated local database may share its producer identity; independently writable replicas may not.

#### 32.85.2. Identity generation and uniqueness claims

A locally generated random identifier is a plausible candidate for offline producer creation, but no particular algorithm, entropy size, bit width, encoding, or registry protocol is approved here. Random collision probability can be made negligibly small; it is not a mathematical proof of global uniqueness. Any stronger uniqueness claim requires an explicit authority/coordination and recovery model, which must remain compatible with offline operation and F1-01/F1-02 governance.

The producer namespace is a logical identity boundary, not a requirement for every process or every machine to contact a central service before local work.

#### 32.85.3. Clone/restore split-brain boundary

A critical impossibility must be respected: two bit-for-bit identical copies that are both offline cannot infer from their copied local state alone that the other copy exists. Consequently:

1. Automatic detection of every offline clone cannot be promised without an additional trusted coordination, attestation, or operational assumption.
2. A backup restore that is proven to be an exclusive continuation may retain the producer identity.
3. A restore/clone that may coexist with the original must not silently continue writing under the same producer identity.
4. Where exclusive continuity is unproven, safe recovery requires stopping producer writes until ownership is resolved or creating a new producer identity with predecessor lineage. The exact recovery workflow remains open.
5. Hardware fingerprints alone must not be treated as a durable or privacy-neutral identity authority.

#### 32.85.4. Explicitly unresolved

The following remain open and must not be inferred from this partial approval:

- Identifier construction, entropy/bit length, generation algorithm, collision handling, and authoritative namespace binding.
- Central registration/recognition, global uniqueness assurance, and how to operate it without defeating offline-first use.
- Offline clone detection, restore exclusivity proof, split-brain reconciliation, identity fork and lineage data model.
- Producer authentication, attestation, device binding, key custody, trust levels, revocation, retirement, rotation, transfer, and recovery.
- Per-producer sequence semantics, causal ordering, idempotency scope, and exactly-once behavior; these are separate decisions, including F2-G2.
- Exact runtime enforcement, schema, canonical encoding, and conformance tests.

**Owner:** PinMarket organization for ecosystem governance; Accounting architecture owner for the product's producer semantics.

**Review trigger:** Before making cross-device/global uniqueness claims, enabling clone/restore production workflows, or freezing the first producer-aware conformance profile.

#### 32.85.5. F1 status and non-implications

F1-03 is **partially approved at the identity-boundary/invariant level**. The identifier construction, global uniqueness assurance, offline clone detection, trust model, and complete lifecycle remain open. No producer registry, global sequence service, schema, canonical encoding, or runtime implementation is authorized by this decision alone.

### 32.86. F1-04 Proposal — Identity-Class Separation and Non-Collision Rules (2026-11-26)

**Status:** Owner-approved (2026-11-26) at semantic identity-class and non-collision-invariant level. No schema or identifier format is frozen.

#### 32.86.1. Design objective

The system must distinguish the identity of a definition, a producer, a logical request, an execution attempt, a durable outcome, an actual effect, a deduplication key, an evidence artifact, and a publication. These are different semantic objects even when they share a common technical representation such as UUIDs.

Identity semantics are determined by the owning namespace, object class, scope, and lifecycle—not by the textual shape of an identifier. Two identifiers may have the same syntax while belonging to different classes; equality of their character strings across classes does not imply that the represented objects are the same.

#### 32.86.2. Proposed identity classes

| Class | What it identifies | Required distinction |
|---|---|---|
| Contract ID | A normative semantic contract | Separate from its concrete schema and release |
| Schema ID | A structural data definition | A schema revision is immutable and separately resolvable |
| Profile ID | A declared set of applicability/operating rules | A profile revision must resolve exactly; not a mutable alias |
| Registry Release ID | An immutable governed publication of registry entries/versions | Binds exact definitions; never means floating latest |
| Producer ID | An independent writer/replica | Governed by F1-03; not a person, store, process, or machine fingerprint |
| Run ID | One bounded execution of a workflow, verifier, or job | Multiple runs may process the same artifact or command |
| Command ID | One logical requested operation | Stable across its attempts and transport redelivery |
| Attempt ID | One concrete execution attempt | New per attempt; never substitutes for Command ID |
| Idempotency Key | A deduplication token within an explicitly declared scope and retention policy | Not inherently globally unique; expiry does not prove absence of a prior effect |
| Outcome ID | One durable recorded disposition/result of a logical operation or workflow | Must not be inferred solely from a transport response or attempt result |
| Effect ID | One distinct actual or authoritatively recorded side effect | Each partial, repeated, or compensating effect is separately identifiable and linked to its cause |
| Artifact ID | One immutable evidence/data artifact instance | Content equality, byte equality, and artifact identity are separate questions |
| Publication ID | One publication event or immutable publication package | A publication may reference many artifacts; an artifact may be referenced by multiple publications |
| Lineage relation | A typed relationship between predecessor/successor or source/derived objects | Treat as an edge/relationship, not an entity identity by default; assign a relation-record ID only if the relation itself needs durable independent identity |

Correlation ID is deliberately not a core identity class in this decision. It remains optional tracing/grouping metadata under F1-05 and must never replace command, producer, attempt, outcome, effect, or lineage semantics.

#### 32.86.3. Proposed non-collision invariants

1. **Class separation:** An identifier in one class cannot be used as a substitute for an identifier in another class, even if both happen to use the same UUID syntax.
2. **Explicit scope:** Every uniqueness claim states its scope (for example, per producer, per tenant/store, per operation type, per registry, or global) and the authority that enforces it. No bare claim of global uniqueness is permitted.
3. **Stable logical command:** Retries and redeliveries preserve the logical Command ID; each separately executed attempt receives a distinct Attempt ID.
4. **Effect independence:** An Attempt ID, successful transport acknowledgement, or Outcome ID does not prove that an external effect exists or does not exist. Actual/indeterminate effects retain their own identity/evidence.
5. **Multiple effects:** A single command may produce zero, one, or multiple effects. Partial effects and compensations have distinct Effect IDs and explicit causal/compensation links to the exact original effect(s).
6. **Idempotency scope:** An idempotency key is interpreted only with its declared scope, operation semantics, fingerprint, and retention policy. It is not a replacement for Command ID or Effect ID.
7. **Evidence immutability:** Artifact identity, content digest, and publication identity are separate. Reusing identical bytes does not silently make two publication events the same event.
8. **Definition resolution:** Contract, Schema, Profile, and Registry Release identities resolve to exact immutable revisions for historical verification; mutable labels such as latest are not authoritative identities.
9. **Producer boundary:** Producer identity follows F1-03. A producer may create many runs, commands, attempts, artifacts, and effects; none of those identities may be derived by treating Producer ID as the entire identity.
10. **Lineage typing:** Lineage edges identify relation type and exact endpoints. Causal, derived-from, supersedes, retries-of, compensates, republishes, and forked-from are not interchangeable generic links.
11. **No clock identity:** Timestamps, wall-clock values, local counters, and ordering numbers are not identity substitutes unless a separately approved scoped allocation contract explicitly makes them so.
12. **No correlation authority:** Correlation metadata cannot establish causation, deduplication, ownership, ordering, or effect existence.

#### 32.86.4. Required adversarial checks

The following are design-level proof cases, not executed tests:

- Lost acknowledgement after external execution: same Command ID, new Attempt ID on retry, and preserved/unknown Effect ID state; no second effect without retry-safety proof.
- Two attempts overlap across devices: attempts remain distinct; idempotency enforcement uses the declared scope and concurrency authority.
- One command creates partial effects and later compensation: every effect has a distinct Effect ID and typed links to the exact originals.
- Provider callback is duplicated or arrives late: callback delivery identity/attempt is not confused with the business Effect ID.
- Same artifact is published twice: Artifact ID may be reused by reference, but Publication IDs differ.
- Same bytes are independently ingested: content digest equality does not automatically prove object identity or provenance equality.
- Profile or schema changes between runs: each Run resolves the exact immutable Schema/Profile/Registry Release used.
- Producer is forked after ambiguous restore: new Producer ID and explicit predecessor lineage; prior commands/effects retain their historical producer identity.
- Idempotency record expires while an effect is uncertain: expiration does not permit a new command/effect identity to be treated as proof of non-execution.
- Two correlated operations are not causally related: shared Correlation ID cannot authorize ordering or compensation linkage.

#### 32.86.5. Owner decision boundaries

F1-04 approval covers only these semantic identity classes and non-collision rules. It does not approve:
- identifier syntax, UUID/ULID choice, bit length, encoding, or generation algorithm;
- global uniqueness, producer trust, or clone/restore protocol (F1-03);
- concrete idempotency scope, expiry duration, or retry policy (F2-G2);
- exact state/outcome/effect vocabularies (F2-G1/G3/G8);
- causal ordering, timestamps, sequence allocation, or retention periods (F2-G4);
- canonical serialization, hashing, signatures, or wire schema (F3);
- journal posting, accounting recognition, tax, or statutory semantics.

**Dependencies:** F1-03, F1-05, F1-08; F2-G1 through G4 and G8; F3 canonical evidence encoding.

#### 32.86.6. Owner disposition

On 2026-11-26, the owner approved this proposal at the semantic identity-class and non-collision-invariant level. The approved scope includes the listed classes, explicit uniqueness scope/authority, stable logical Command across retries, distinct Attempt per execution, independent Effect identity, scoped Idempotency Key semantics, exact immutable definition resolution, artifact/content/publication separation, typed Lineage relationships, and the prohibition on treating Correlation or clocks as identity/causality/ordering proof.

All exclusions in §32.86.5 remain exclusions. In particular, no identifier syntax/generator, global uniqueness mechanism, concrete retry/expiry policy, state vocabulary, canonical encoding, signature, schema, journal policy, or implementation is approved.

### 32.87. F1-05 Proposal — Correlation, Trace, and Causation Boundaries (2026-11-26)

**Status:** Owner-approved (2026-11-26) at semantic boundary and non-authority level. No schema, identifier format, or trace protocol is frozen.

#### 32.87.1. Purpose and distinct concepts

Correlation is optional metadata used to group records that are relevant to a common business context, investigation, user journey, or operational episode. It does not identify the records themselves.

The following concepts must remain distinct:

| Concept | Meaning | What it does not prove |
|---|---|---|
| Correlation ID | Groups related records for search, support, or analysis | Identity, causation, ordering, authorization, or effect |
| Trace ID | Groups spans/activities within one observability trace | Business causation or durable command/effect identity |
| Span/Activity ID | Identifies one tracing activity/span | Durable business operation identity |
| Causation reference | Explicitly identifies the direct cause object/event/command/effect | Mere grouping; it must reference a typed, resolvable object |
| Command ID | Identifies one logical requested operation | A trace or arbitrary group |
| Effect ID | Identifies one actual/recorded side effect | A correlation group or transport attempt |

A single business correlation may cross multiple traces, and one trace may contain activities associated with more than one business correlation. Trace identifiers are observability constructs and may be sampled, truncated, or unavailable; they must not be mandatory for financial audit identity.

#### 32.87.2. Proposed rules

1. **Optional by default:** Correlation metadata is optional unless a versioned operation/profile explicitly requires it. Absence is not a semantic failure by itself.
2. **No identity substitution:** Correlation ID never substitutes for Producer, Run, Command, Attempt, Outcome, Effect, Artifact, Publication, or Idempotency Key.
3. **No causal inference:** Shared correlation does not prove that one record caused another. Causation requires an explicit typed reference to the exact cause object and a declared relation.
4. **No ordering inference:** Correlation IDs, trace IDs, timestamps, lexical sorting, and arrival order do not independently establish event order. Ordering requires a separately defined sequence/causal contract.
5. **No deduplication authority:** Correlation metadata is never an idempotency key and must not be used to suppress duplicate commands, callbacks, or effects.
6. **No authorization authority:** Knowledge of a correlation or trace value grants no access, ownership, trust, or permission.
7. **Scope is explicit:** Where correlation values are generated or compared, their issuer and scope must be understood. No global uniqueness claim is implied. Reuse/collision may degrade grouping quality but must never merge authoritative business identities.
8. **Propagation is controlled:** A correlation value may be propagated across service boundaries where useful, but receivers treat it as untrusted metadata, preserve provenance where needed, and do not overwrite stronger local identity/causation facts.
9. **Privacy minimization:** Correlation/trace values should be opaque and must not encode customer names, phone numbers, account numbers, tokens, payment details, or other sensitive business data. Logs and support tools must apply access and retention controls independently.
10. **Evidence resilience:** Missing, malformed, or conflicting correlation metadata must not invalidate otherwise complete financial evidence unless the exact applicable profile explicitly makes it required; any profile requirement must state the failure disposition.
11. **Multiple contexts:** If one record legitimately participates in multiple business contexts, represent explicit multiple typed links or a relationship set; do not overload one scalar correlation field with ambiguous semantics.
12. **Historical interpretation:** Evidence should preserve the correlation value and, where relevant, its issuer/scope/provenance, but correlation alone is never sufficient for reconstructing authoritative lineage.

#### 32.87.3. Adversarial proof cases

These are design proof obligations, not executed tests:

- Same Correlation ID on unrelated operations: no deduplication, causation, or permission is inferred.
- Different Correlation IDs on causally linked operations: explicit causation remains valid; correlation mismatch does not erase it.
- One business workflow crosses several traces: trace changes do not create new business commands or effects.
- Trace sampling omits spans: financial identity and audit reconstruction remain possible from durable command/effect/causation records.
- Attacker supplies a known correlation value: no access or ownership is granted.
- Correlation value contains PII or a bearer token: validation/redaction policy rejects or masks it without treating it as identity.
- Two independent producers generate the same correlation token: collision may reduce observability precision but cannot merge producer/command/effect identities.
- One record belongs to two business contexts: explicit multiple relationships are required rather than silently selecting one arbitrary correlation.
- Wall-clock order conflicts with explicit causal reference: correlation and wall-clock values do not override the causal contract.
- Correlation is absent on a profile that does not require it: operation remains semantically valid.

#### 32.87.4. Owner decision boundaries

F1-05 approval would cover semantic separation, optionality-by-default, and the non-authoritative nature of correlation/trace metadata. It would not approve:
- concrete field names, wire/schema shape, identifier syntax, generation algorithm, or uniqueness guarantees;
- trace vendor/protocol, sampling policy, propagation headers, or observability backend;
- exact causation relation vocabulary, causal ordering, sequence allocation, or event-time policy;
- log retention, access-control implementation, redaction rules, or legal retention;
- idempotency, retry, command/effect state vocabularies, canonical encoding, or cryptographic signing.

**Dependencies:** F1-04; F2-G1…G4 and G8; F3 evidence profile and canonicalization.

#### 32.87.5. Owner disposition

On 2026-11-26, the owner approved this proposal at the semantic boundary and non-authority level. Correlation remains optional by default, distinct from trace/span and typed causation references, and cannot establish identity, causation, ordering, deduplication, authorization, ownership, trust, or effect existence. The privacy, controlled-propagation, explicit-scope, and evidence-resilience rules in §32.87.2 are approved.

All exclusions in §32.87.4 remain exclusions. No schema field, identifier format/generator, trace protocol/vendor/sampling, causal vocabulary, sequence/event-time policy, retention/access/redaction implementation, canonical encoding, signature, or runtime implementation is approved.

### 32.88. F1-06 Proposal — Role Collisions, Independence, and Assurance Consequences (2026-11-26)

**Status:** Owner-approved governance policy (2026-11-26; Option A with four Tier C constraints). This section records the approved semantic role-collision and assurance boundaries; it is not an implementation specification. No operational Registry or release workflow is authorized.

#### 32.88.1. Roles and accountable acts

| Role | Accountable act | Does not independently authorize |
|---|---|---|
| Contract Author | Proposes semantic/structural changes and supplies rationale/evidence | Independent review or official release |
| Registry Maintainer | Curates records, checks completeness, prepares immutable candidate, preserves history and operates publication tooling | Official release approval merely by having write/publish access |
| Independent Reviewer | Challenges the candidate, evidence, compatibility and declared impact; records findings | Authoring the same change they review; official approval merely by review |
| Release Approver | Decides whether required evidence and review are sufficient; records approval bound to exact candidate digest | Approval of an artifact they authored or independently reviewed |
| Registry Owner / accountable organization | Retains ultimate accountability, appoints mandates, handles governance and exceptional accountability | Routine bypass of the recorded release controls |

A role is an accountable mandate, not necessarily a unique person or organization. A person may hold multiple mandates only where the applicable release-risk tier permits it and the collision is disclosed in the approval record.

#### 32.88.2. Approved default collision rules

| Combination | Approved disposition (F1-06) | Rationale / assurance effect |
|---|---|---|
| Author + Registry Maintainer | Permitted with disclosure | Operational preparation may be combined with authorship; neither act is independent review or approval |
| Author + Independent Reviewer | Prohibited for the same candidate/change | Direct self-review destroys reviewer independence |
| Author + Release Approver | Prohibited for the same candidate/change | A person cannot authorize their own proposed change |
| Independent Reviewer + Release Approver | Prohibited for high-risk/standard releases; conditionally permitted only in a declared constrained-assurance tier | Combining challenge and approval removes a separate approval checkpoint |
| Maintainer + Independent Reviewer | Permitted only if the reviewer did not materially author, edit, curate, or control the candidate/evidence under review; otherwise prohibited | Independence is based on actual contribution/control, not job title |
| Maintainer + Release Approver | Conditionally permitted only if the maintainer did not author the candidate and the release-risk tier permits it; disclose and downgrade where applicable | Prevents a preparer from silently self-authorizing |
| Registry Owner + any operational role | Not automatically prohibited, but the same-person collision rules above still apply | Organizational ownership does not erase act-level conflicts |

The decisive unit is the specific candidate and its evidence, not a person's nominal title. Material edits after review invalidate the affected review/approval and require re-review of the new immutable candidate.

#### 32.88.3. Proposed assurance tiers

These governance tiers and their semantic boundaries were approved by the owner under F1-06 on 2026-11-26; detailed operational risk-classification mechanics remain open:

- **Tier R — Routine / standard assurance:** Author and Maintainer may be the same person. Independent Reviewer and Release Approver are different people from the author and from each other. This is the default for ordinary official releases.
- **Tier C — Constrained assurance:** For low-risk, non-breaking, editorial-only changes where staffing is genuinely limited, one person may act as both Independent Reviewer and Release Approver, but must be independent of the author and any material candidate/evidence controller. The collision is explicit in the record; assurance is downgraded; the change cannot alter security, trust, identity, canonicalization, financial meaning, compatibility guarantees, or release authority.
- **Tier H — High assurance:** Author, Independent Reviewer, and Release Approver are three distinct accountable persons. The reviewer and approver must be independent of material authorship/control; independent challenge evidence and any required second approval are retained. Applies to changes affecting trust, identity, cryptographic/evidence rules, financial semantics, compatibility guarantees, security boundaries, or governance authority.
- **No qualifying independence:** If no person can satisfy the required independent review, the candidate may remain draft or be deferred; it must not be represented as an official approved release. A constrained tier is not a universal escape hatch.

**Owner disposition (2026-11-26): Approved — Option A, with four binding Tier C constraints:**

1. Tier C is restricted to editorial-only, non-normative, non-breaking changes. It must not change the meaning or behavior of a contract, schema, profile, policy, or release.
2. Tier C is prohibited for changes affecting security, identity, trust, cryptography/evidence assurance, financial meaning, canonicalization, compatibility guarantees, or governance/release authority.
3. The combined Reviewer/Approver must be independent of the Author and every person who materially authored, edited, curated, controlled, or supplied the candidate or its material evidence. The collision and assurance downgrade must be recorded.
4. Any reasonable ambiguity about semantic, normative, compatibility, security, identity, trust, financial, or governance impact disqualifies Tier C; the change must use the applicable higher-assurance path with separate Reviewer and Approver.

Consequently, Tier C is an exceptional, constrained path—not a general staffing workaround. Tier R and Tier H retain separate Reviewer and Approver; Tier H requires three distinct persons for Author, Reviewer, and Approver. If independence cannot be established, the candidate remains draft/deferred and is not an official approved release.

The owner has approved these semantic governance boundaries. Detailed operational risk-classification procedures, named mandates, any second-approval triggers, and technical enforcement remain open.

#### 32.88.4. Emergency and corrective actions

An emergency role collision must not silently convert a candidate into a normally approved official release. Proposed safe path:
- Permit a narrowly scoped protective action such as suspending, warning on, or marking an existing release as potentially compromised, if separately authorized.
- Preserve the exact actor, reason, evidence, scope, time, and affected release.
- Do not use emergency status to introduce a new trusted schema/contract or to approve a breaking semantic change.
- Require retrospective independent review and a subsequent governed lifecycle/release event.
- If the required reviewer/approver independence cannot be met, retain the artifact as provisional/non-authoritative.

Whether emergency actions and retrospective deadlines are needed remains open under F1-07 and operational governance.

#### 32.88.5. Minimum approval evidence proposed

For each official release, preserve:
1. Exact immutable candidate/artifact digest and release scope.
2. Named accountable mandates and attributable actors for author, maintainer, reviewer, and approver; role combinations and any collision.
3. Reviewer findings, unresolved objections, and disposition.
4. Release risk tier and rationale for any constrained assurance.
5. Approval decision, time/evidence provenance, and exact candidate binding.
6. Proof that any post-review material change created a new candidate and invalidated prior approval as appropriate.

This section does not choose signature technology, identity proofing, key custody, timestamps, storage format, or audit-log implementation.

#### 32.88.6. Adversarial proof cases

- Author edits candidate after review but before publication: prior review/approval cannot authorize changed bytes.
- Maintainer claims reviewer role after materially curating the candidate: independence is evaluated from actual contribution, not title.
- Release Approver is also the author: self-approval is rejected.
- Reviewer and approver are one person on a Tier H change: Tier H requirements fail.
- Two-person team combines reviewer and approver on an editorial Tier C change: collision is disclosed and assurance is explicitly downgraded; prohibited change classes cannot use this path.
- Registry Owner orders publication without recorded approval: ownership alone does not satisfy release authorization.
- Emergency suspension is followed by a new trusted schema release without review: the emergency action cannot authorize the new release.
- Approval is copied from a prior candidate with similar version label but different digest: candidate binding fails.
- Person changes roles after the review: the actual role/act history is evaluated; title changes do not retroactively create independence.
- Independent reviewer has unresolved material objection: approval must record resolution or remain blocked according to the eventual policy.

#### 32.88.7. Owner decision boundaries

The F1-06 owner disposition (2026-11-26) approved the role-collision principles, independence criteria, Tier R/C/H boundaries, and consequences of missing independence. It does not appoint named people, establish legal mandates, define identity proofing, signatures or key custody, freeze Registry lifecycle (F1-07), define compatibility authority (F1-09), establish detailed emergency runbooks, or implement publication tooling.

**Dependencies:** F1-02 approved governance model; F1-07 lifecycle; F1-09 compatibility authority; F5 trust/assurance; F6 publication/recovery; F7 audit/retention.

**Approval boundary:** This owner disposition does not appoint people, establish legal mandates, define identity proofing/signatures/key custody, finalize Registry lifecycle (F1-07) or compatibility authority (F1-09), establish detailed emergency runbooks, or authorize production Registry/publication implementation.

### 32.89. F1-07 Proposal — Official Registry Release Lifecycle (2026-11-26)

**Status:** Owner-approved lifecycle semantics (2026-11-26; eight principles). This section records governance-level lifecycle decisions only; it does not authorize a Registry, schema, API, publication service, or implementation. F1-08 historical-resolution mechanics and F1-09 compatibility authority remain separate decisions.

#### 32.89.1. Separate the lifecycle objects

The lifecycle must distinguish at least three things:

1. **Candidate revision:** a proposed change under preparation/review. It may be edited while draft. Once submitted for review, the exact candidate and evidence set are frozen for that review. A material edit creates a new candidate revision and invalidates affected review/approval.
2. **Official Registry Release:** an approved, immutable release artifact bound to an exact digest and exact contract/schema/profile references. Its content and identity are never edited in place.
3. **Lifecycle/disposition history:** append-only, attributable events recording approval, activation, deprecation, retirement, suspension/compromise, and any permitted correction. A mutable current-state projection may be derived, but it is not the historical authority.

A release identity must never be reused for a changed artifact. A new release or candidate revision receives a distinct identity and explicit typed lineage to its predecessor where applicable.

#### 32.89.2. Proposed lifecycle — two linked state machines

The candidate and the official release are different lifecycle objects. They must not be represented as one status column or one linear state machine.

**A. Candidate revision lifecycle**

`Draft → InReview → Approved`

Alternative terminal/rework dispositions:
- `InReview → ChangesRequested`: review is not complete; any material edit creates a new candidate revision in Draft, linked to the reviewed revision. The reviewed digest and findings remain preserved.
- `InReview → Rejected`: this exact candidate revision is rejected and can never become an official release. A materially revised proposal is a new candidate revision linked to the rejected one.
- `Approved → Deferred/Held`: approval remains bound to the exact digest, but no release is activated. Deferral does not imply publication or grant permission to alter the approved candidate.
- A material change to an Approved candidate invalidates that approval for the changed content and requires a new candidate revision and review.

**B. Official Registry Release lifecycle**

An immutable release artifact is created only from an Approved candidate and exact approved digest. Its normal lifecycle is:

`Active → Deprecated → Retired`

- Publication/activation is a separate governed event after approval; approval alone does not create an Active release.
- The release content, identity and digest are immutable from creation.
- Multiple releases of the same contract family may be Active concurrently where compatibility and consumer policy allow.
- A release may be created/published in a staged but not yet Active state only if the publication protocol explicitly models that state; it must not be resolvable as an active authoritative choice before activation.
- Deprecation and retirement are forward-looking restrictions on new adoption/selection, not deletion or mutation of the release.

The normal lifecycle is not a single global "one active version" slot. The exact set of Active releases is determined by explicit immutable release records and applicable compatibility policy, not by a floating `latest` pointer.

#### 32.89.3. Proposed state meanings and transition authority

| Object | State | Meaning | Minimum transition evidence / authority |
|---|---|---|---|
| Candidate | Draft | Mutable candidate preparation; not authoritative | Attributable creator; candidate revision identity |
| Candidate | InReview | Frozen candidate revision undergoing independent challenge | Exact candidate digest, declared scope/risk, reviewer assignment; F1-06 independence |
| Candidate | ChangesRequested | Review returned with required changes; not approved | Attributable reviewer findings and requested changes; new revision required for material edits |
| Candidate | Approved | Exact candidate digest passed required review and recorded release approval | Authorized Release Approver, approval bound to exact digest, findings/dispositions, tier and rationale |
| Candidate | Rejected | Exact candidate revision was not accepted; terminal and never an official release | Recorded authorized disposition and reason |
| Candidate | Deferred/Held | Approved candidate is intentionally not proceeding to publication/activation | Explicit attributable hold/defer decision and reason; approval remains digest-bound |
| Release | Active | Immutable approved release is published and eligible for new authoritative references under policy | Authorized activation/publication event; complete artifact and verification/visibility evidence |
| Release | Deprecated | Still exactly resolvable for historical use, but discouraged/restricted for new adoption | Authorized, reasoned, effective-dated deprecation event; replacement/migration reference where known |
| Release | Retired | Not eligible for new adoption or selection; remains resolvable for audit and historical interpretation | Authorized retirement event, reason/effective date, impact and retention disposition |

The Registry Owner's accountability does not replace the authorized Release Approver or F1-06 independence requirements. Approval, release creation/publication, and activation are distinct authority-bearing events. Exact historical resolution is governed separately by F1-08.

#### 32.89.4. Immutability, history, and supersession

- Candidate content/evidence is frozen at review submission. Material changes require a new revision and re-review.
- An official release's content, digest, identity, and historical approval evidence are immutable.
- State changes are append-only lifecycle events. A mutable status field, if used as a projection, must be reconstructible from the authoritative event/history records.
- Deprecation and retirement are prospective lifecycle decisions; they do not rewrite historical transactions, evidence, decisions, or the meaning of an exact previously referenced release.
- A replacement/successor is an explicit typed relation to the exact predecessor release. Supersession does not delete, mutate, or automatically invalidate the predecessor.
- Corrections to an already approved/published release require a new release identity and preserved lineage. They do not patch the old artifact.
- No authoritative consumer may resolve a historical reference through a floating `latest` alias; it resolves the exact immutable release (F1-08).

#### 32.89.5. Emergency protection and compromise disposition

**Recommendation:** Do not model emergency suspension/compromise as an ordinary forward lifecycle state that erases whether a release was approved, active, deprecated, or retired. Treat it as a separate, append-only protective disposition orthogonal to the normal lifecycle.

A separately authorized protective action may temporarily block new use, mark a release as suspected/confirmed compromised, or warn consumers, while preserving its normal lifecycle history and exact artifact. Such an action:
- must identify exact release(s), scope, actor, reason, evidence, time, and affected operations;
- must not approve a new release or silently rewrite the old one;
- must define immediate consumer behavior and a review/recovery path;
- requires retrospective independent review and a subsequent governed disposition;
- must preserve historical resolution and evidence.

**Recommended restoration rule:** distinguish a precautionary restriction from a confirmed compromise. A precautionary restriction raised on suspicion may be cleared only after documented independent review concludes that the suspicion was unfounded or adequately contained, with an attributable clearance decision. Once compromise of the release's integrity, authenticity, or trustworthiness is confirmed, the compromised disposition must be permanent for that exact release; it cannot be cleared back to trusted/Active. A corrected or replacement artifact must receive a new release identity and full applicable review/approval/publication path, linked to the compromised release.

Emergency action must receive retrospective independent review within a deadline set by the eventual operational governance (the deadline itself is not fixed by this proposal). Review must assess whether the action was justified, appropriately scoped, promptly communicated, and followed by required remediation. A protective flag must not be confused with ordinary deprecation or retirement.

#### 32.89.6. Transition and adversarial proof obligations

The eventual lifecycle contract must prove at least:
1. A draft or rejected candidate cannot be resolved as an official release.
2. Review/approval of digest A cannot authorize materially changed digest B.
3. An unauthorized actor cannot approve, activate, deprecate, retire, or apply a protective disposition.
4. Activation cannot precede required approval and publication evidence.
5. Two concurrent activation attempts cannot create conflicting authoritative state for the same release identity.
6. Multiple compatible active versions do not collapse into one mutable latest pointer.
7. Deprecation/retirement does not break exact historical resolution or silently rewrite prior consumer decisions.
8. A successor cannot erase or mutate its predecessor; supersession links exact immutable identities.
9. Emergency suspension/compromise does not create a new trusted release or destroy historical provenance.
10. Replay, duplicate, out-of-order, and lost-ack lifecycle commands converge without duplicate or contradictory state.
11. Missing independence or unresolved material reviewer objections fail closed.
12. A release can be retired from new adoption while remaining resolvable for audit, reproducibility, and historical interpretation.

These are design proof obligations, not executed tests.

#### 32.89.7. Owner disposition and remaining boundaries

**Owner disposition (2026-11-26): Approved — eight lifecycle principles.** The owner approved the following semantic decisions:

1. Candidate revisions and Official Registry Releases are distinct objects with separate state machines: Candidate (Draft, InReview, ChangesRequested, Approved, Rejected, Deferred/Held) and Official Release (Active, Deprecated, Retired).
2. Approval is bound to the exact candidate digest. Approval, immutable release creation/publication, and activation are distinct events.
3. Multiple immutable releases of one contract family may be Active concurrently where compatibility and consumer policy permits; no floating `latest` pointer is authoritative.
4. Rejection is terminal for the exact candidate revision; material revision requires a new linked candidate and invalidates review/approval for changed content.
5. Deprecation and retirement restrict future adoption/selection without deleting or mutating the release or destroying exact historical resolution.
6. Emergency suspension/compromise is an orthogonal protective disposition, not a normal lifecycle state, and cannot authorize a new release.
7. Precautionary restrictions may be cleared only after documented independent review finds the suspicion unfounded or adequately contained. Confirmed compromise is permanent for that exact release; replacement requires a new release identity and typed lineage.
8. Every emergency action receives retrospective independent review; deadline and operational runbook are deferred.

**Remaining boundaries:** The detailed transition evidence/authority proposal in former owner choice 9 was not included in the eight-principle approval and remains to be specified. F1-08 exact historical-resolution mechanics and F1-09 compatibility classification/authority remain separate owner decisions. F1-03 producer lifecycle; F5 detailed trust levels; F6 publication/recovery implementation; F7 retention/deletion/privacy; staffing, mandates, identity proofing, signatures/key custody, storage/ORM/API, schema format, technical enforcement and production Registry implementation remain out of scope.

**Dependencies:** F1-02 approved Registry ownership/release authority; F1-06 approved role-independence policy; F1-08 historical resolution; F1-09 compatibility authority; F5 trust/assurance; F6 publication/recovery; F7 retention/lineage/privacy.
