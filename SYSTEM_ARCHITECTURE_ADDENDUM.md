# SYSTEM_ARCHITECTURE_ADDENDUM.md

This addendum continues SYSTEM_ARCHITECTURE.md. It is maintained separately because SYSTEM_ARCHITECTURE.md exceeds the repository connector's safe in-place read/write size. Existing content in SYSTEM_ARCHITECTURE.md is preserved unchanged. Sections in this addendum are part of the same architecture record and use the continuing §32 numbering.

## 32.96. Sales, Customer Receipt, and Return Recognition-Unit Mapping (2026-11-26)

**Status:** Approved semantic workflow boundary; event-specific recognition triggers, journal templates, tax, and legal treatment remain open.

### 32.96.1. Canonical source and ledger ownership

- The store's Sales domain is the canonical source owner for the store's sale document and its commercial revisions, including a sale originating from PinMarket. PinMarket order/fulfillment events are upstream evidence and provenance for the store's sale; they do not create a second store-side sale obligation.
- PinMarket remains owner of its marketplace order lifecycle. The store's Accounting Core owns the store's GL recognition and posting. The marketplace does not own or receive the store's private GL.
- Treasury is canonical source owner for receipt/payment components, confirmed money movements, provider/PSP settlement evidence, and bank movements.
- Inventory is canonical source owner for stock movements and valuation facts. Sales does not create COGS or inventory reduction directly.
- A distinct platform commission, PSP fee, withholding, reserve, chargeback, or seller settlement claim may create its own recognition obligation only from the domain that owns the relevant contractual/economic fact and only under an explicit policy. It must not be inferred from a net payout alone.

### 32.96.2. Sales recognition obligation and units

A store-side sale may create one or more recognition purposes, but only where policy identifies genuinely distinct economic effects. The canonical source is the store Sales document/source aggregate; external order, fulfillment, delivery, and customer references are linked provenance.

Recognition Unit candidates:
- whole finalized sale/document when the approved policy recognizes the sale as one indivisible unit;
- stable line-level unit when accounting policy and source evidence permit line-level separation;
- stable fulfillment/performance portion when partial recognition is explicitly supported;
- installment unit only where the underlying contract and recognition policy create separately identifiable recognition obligations.

A line, fulfillment, or installment must not become a separate unit merely because the UI or integration emits a separate event. The producer supplies stable source-unit keys; Accounting Core binds them to Recognition Unit IDs. Cumulative recognized quantity/amount must not exceed the eligible source basis. The final recognition trigger and measurement basis remain policy-specific.

### 32.96.3. Customer receipt and tender units

A Receipt document may group several tender components, but each component is separately identified and evaluated:
- each cash, bank, cheque, card/POS, wallet, or other tender component has its own source identity, amount, currency, method, evidence, confirmation state, and movement identity;
- only confirmed movement/evidence may create the relevant Treasury movement fact;
- a pending instruction, authorization, terminal display, unverified screenshot, or unknown provider outcome is not a confirmed receipt;
- a receipt may be unapplied or allocated; allocation is a separate AR/AP relationship and never a second receipt or cash/bank movement;
- partial tender confirmation must not make the entire Receipt or Sale appear fully paid.

A confirmed receipt before a recognized sale/open item may represent an advance, deposit, or unapplied customer credit according to policy. It is not automatically revenue.

### 32.96.4. POS/PSP and bank settlement units

Preserve distinct identities for authorization, capture, provider clearing/receivable, settlement batch/line, payout instruction, confirmed bank credit, provider fee, withholding, reserve, refund, and chargeback. A later statement or bank line confirms/links an existing fact unless it proves a genuinely new economic component. It must not create a duplicate receipt or sale.

A provider capture may establish a claim against a provider/clearing account under the applicable contract and evidence policy; it does not prove final settlement or bank credit. Provider settlement and bank deposit are separate recognition candidates with their own source units and policy gates.

### 32.96.5. Returns, credit notes, refunds, and chargebacks

Keep separate:
- commercial return/credit entitlement and issued credit document (Sales);
- physical returned-goods receipt, inspection, restock, quarantine, or scrap (Inventory);
- actual refund instruction, attempt, confirmed outflow, and provider/bank return (Treasury);
- chargeback/dispute/representment and resulting provider or counterparty claim (the relevant marketplace/payment domain);
- GL reversal, adjustment, liability, expense, fee, or receivable treatment (Accounting Core under policy).

A credit note does not prove that money was refunded. A refund does not by itself prove that goods were physically returned. A chargeback is not automatically identical to a customer return. Original sale and settlement history remain immutable and linked.

### 32.96.6. Inventory cost and tax boundaries

Inventory valuation/issue events are independently owned and provide the source basis for any COGS/inventory journal. A Sales invoice or revenue-recognition event cannot invent a cost amount or directly mutate inventory.

Tax amount components may be carried as source facts with provenance, but tax point, recoverability, account mapping, invoice/e-invoice validity, and statutory reporting are determined by approved jurisdiction-specific policy. This section does not assert Iranian VAT or e-invoice rules.

### 32.96.7. Composite and linked posting application

A composite sale/tender journal is permitted only if the sale recognition unit and every included tender/movement unit independently satisfy their evidence and policy gates at commit time. The journal must retain separate source/unit references and traceable line allocation. If any tender is unconfirmed or any recognition gate is unresolved, do not include it as cash/bank; use the applicable deferred/receivable/unapplied path.

Later receipt, provider settlement, bank credit, fee, refund, return, chargeback, or inventory valuation must be represented as its own linked effect. The same source unit cannot be posted once through a composite path and again through a later linked path.

### 32.96.8. Still open

- revenue recognition triggers and effective dates by goods, services, delivery, acceptance, partial fulfillment, and channel;
- tax point, tax amount basis, VAT/e-invoice and statutory document rules;
- customer advance/deposit classification and recognition;
- account mapping and whether AR/AP allocation is GL-neutral or requires control-account reclassification;
- provider capture/settlement evidence hierarchy and contractual debtor/claim holder;
- refund, chargeback, reserve, withholding, commission, fee, FX, and cross-period treatment;
- COGS trigger, valuation method, negative stock, returns, and period-end adjustments;
- composite-versus-linked defaults by supported workflow;
- manual-first MVP scope and authoritative Iran-specific research.



## 32.97. Purchasing, Goods Receipt, GRNI, Supplier Advance, and Payment Recognition Units (2026-11-26)

**Status:** Approved semantic workflow boundaries; purchase/expense/inventory recognition timing, GRNI accounting, tax, FX, cheque, and legal discharge policies remain open.

### 32.97.1. Canonical source ownership

- **Purchasing** owns purchase orders/contracts, supplier invoices/claims, debit/credit notes, purchase returns as commercial claims, commercial matching decisions, and supplier-facing terms.
- **Inventory** owns physical goods receipt, quantity/condition/quality acceptance, storage/custody, stock movements, and inventory valuation facts. A goods receipt is not a supplier invoice and does not itself determine a liability or journal.
- **Service/expense receiving owner** (the relevant operational domain) owns evidence that a service or non-inventory deliverable was performed/accepted. Purchasing retains the commercial source and links the acceptance evidence.
- **AR/AP** owns the supplier/payee open item, payable, advance, deposit, unapplied balance, and allocation lifecycle after its operational acceptance gate.
- **Treasury** owns payment instructions, approval/execution attempts, confirmed cash/bank/provider/instrument movements, cheque custody, transfer legs, and reconciliation evidence.
- **Accounting Core** independently determines GL recognition eligibility, classification, mapping, period, journal, reversal, and adjustment.
- No Purchasing, Inventory, AR/AP, or Treasury record directly writes journal tables.

### 32.97.2. Purchase source and recognition units

A supplier invoice, purchase order, goods receipt, service acceptance, supplier credit, and payment are different source facts. A source document does not automatically create one payable or one journal merely because it exists.

Recognition Unit candidates, subject to approved policy:
- whole supplier invoice/claim when the obligation is indivisible;
- stable invoice line or accepted quantity portion where partial recognition is explicitly supported;
- goods-receipt/acceptance portion for a policy-authorized accrual or receipt-not-invoiced obligation;
- service milestone or accepted service portion where contract and policy define a distinct unit;
- deposit/advance unit tied to an authorized advance agreement and confirmed payment.

The canonical recognition source for an accrued goods-receipt obligation may be the authoritative Inventory receipt/acceptance fact, linked to the Purchasing order/contract; for an invoice-based payable it may be the canonical Purchasing supplier claim. The policy must specify which source is canonical for each purpose so the later invoice cannot create a second original recognition of the same economic effect.

### 32.97.3. Goods received before supplier invoice (GRNI)

Where a policy requires an accrual for goods received/accepted before supplier invoice:
- Inventory supplies the accepted receipt/quantity/condition and valuation-basis evidence.
- Accounting Core creates a purpose-specific recognition obligation/unit from the canonical accepted receipt fact, only when the approved policy and measurement evidence permit.
- The later supplier invoice is matched to the receipt/obligation and treated as settlement, measurement refinement, reclassification, variance, or a new difference according to policy; it must not create a duplicate original inventory/expense/liability effect.
- Quantity/price/quality differences, freight/landed cost, tax, and late invoices remain explicit variances with their own evidence and correction lineage.
- If policy does not support accrual or valuation evidence is insufficient, preserve the receipt and supplier claim as operational facts without inventing a journal.

This section does not decide whether GRNI is mandatory, the recognition date, valuation basis, accrual account, reversal method, or Iranian statutory treatment.

### 32.97.4. Supplier invoice before receipt or acceptance

An invoice received before goods/services are received must not be forced into an ordinary payable/expense/inventory journal without evaluating contract and policy. Possible operational dispositions include held supplier claim, advance/prepayment, deposit, disputed claim, or accepted obligation. The invoice's legal validity, tax point, and accounting recognition are separate questions.

Purchasing owns invoice/claim provenance and matching; Inventory or the relevant service owner supplies receipt/acceptance facts; AR/AP owns the operational payable/hold; Accounting Core decides GL treatment.

### 32.97.5. Supplier advances and deposits

- An advance agreement/request, authorization, payment instruction, execution attempt, confirmed movement, AR/AP advance item, and GL recognition are separate facts.
- A supplier advance becomes funded operationally only after the relevant Treasury movement is confirmed under the method-specific evidence policy.
- A confirmed payment before receipt/invoice may create an AR/AP advance/deposit/unapplied item; it is not automatically a purchase expense or inventory asset.
- Applying an advance to a later payable is an AR/AP allocation/reclassification relationship. It does not create a second cash movement.
- Whether application is GL-neutral or requires movement between control accounts depends on the approved account/subledger design.
- Refund, recovery, impairment, expiry, and write-off are separately authorized outcomes, not destructive edits to the advance.

### 32.97.6. Supplier payments, cheques, and transfers

Keep distinct identities and gates for:
- payment request and beneficiary;
- authorization/maker-checker approval;
- execution attempt and external reference;
- cheque creation, registration, delivery, custody, presentation, clearing, dishonour, stop, expiry, and replacement;
- transfer instruction, bank acceptance, source debit, in-transit leg if applicable, destination credit, and creditor discharge;
- confirmed Treasury movement;
- AR/AP allocation to payable/advance;
- Accounting Core journal and correction.

A payment instruction, signed cheque, bank acceptance, screenshot, or timeout is not automatically proof that the supplier liability has been discharged. The discharge trigger and evidence hierarchy are method- and contract-specific and require authoritative Iranian legal/banking research. Unknown external outcomes remain unknown until reconciled; unsafe retries are prohibited.

### 32.97.7. Returns, supplier credits, and payment recovery

Keep separate:
- commercial return/claim and supplier credit/debit note (Purchasing);
- physical goods dispatch/return, receipt, inspection, and inventory disposition (Inventory);
- supplier credit/payable adjustment and allocation (AR/AP);
- incoming supplier refund, bank recall, returned transfer, cheque dishonour, or other confirmed money movement (Treasury);
- GL reversal, adjustment, inventory valuation effect, fee, FX, or write-off (Accounting Core under policy).

A purchase return does not prove that the supplier refunded money; a supplier credit note does not prove that physical goods were returned; a bank return does not itself reverse the commercial source document.

### 32.97.8. Partial/many-to-many and currency constraints

Partial goods receipts, supplier invoices, installments, advances, and payments require stable unit keys, cumulative quantity/amount bounds, and explicit matching tolerances. One payment may settle several payables and one payable may be settled by multiple payments, but allocation never duplicates the movement.

Cross-currency settlement requires explicit source currency, settlement currency, rate source, rate timestamp/effective date, direction, precision, rounding, fee, and realized/unrealized FX policy. No same-currency or FX behavior is assumed until first-release policy is approved.

### 32.97.9. Still open

- source-specific recognition trigger and measurement for goods, services, freight, deposits, goods in transit, consignment, and supplier invoices;
- whether and when GRNI/accrual is required, valuation, reversal, matching, and variance treatment;
- invoice-before-receipt and receipt-before-invoice operational/GL sequence;
- AP acceptance gate, source cardinality, partial receipts/installments, and matching tolerances;
- advance/deposit eligibility, classification, application, refund, impairment, and write-off;
- cheque/Sayad registration, endorsement, presentation, dishonour, discharge, and evidence rules;
- transfer finality, in-transit account, third-party beneficiary, batch/partial success, and safe retry;
- fee, withholding, discount, FX, tax, VAT/e-invoice, closed-period, and legal retention treatment;
- first-release scope and manual reconciliation requirements.



## 32.98. POS/PSP, Marketplace Settlement, and Provider-Neutral Recognition Units (2026-11-26)

**Status:** Approved semantic integration and accounting-boundary baseline; provider capability, legal role, settlement, tax, fee, and implementation policies remain open.

### 32.98.1. Provider-neutral integration boundary

A provider adapter translates provider-specific messages and evidence into a versioned provider-neutral contract while preserving:
- original provider identity, account/merchant scope, event/reference IDs, sequence/version, raw evidence reference and integrity hash;
- the exact provider capability profile and version relied upon;
- source/effective, provider event, received, settlement, value, and bank posting dates as distinct fields;
- signature/authentication and verification result, deduplication identity, correlation/causation, and replay status;
- explicit unknown, pending, rejected, reversed, and confirmed outcomes.

The adapter must not infer provider capabilities from product names, UI labels, or one successful transaction. Capabilities such as authorization, partial/multiple capture, void, refund, idempotency, event sequencing, signed webhooks, lookup, settlement reports, reserves, chargebacks, split payout, and payout tracking are provider/account/contract-specific and require explicit verified evidence.

A provider capability declaration does not prove legal authority, funds custody, seller discharge, trustworthiness of every event, or accounting treatment.

### 32.98.2. Payment and settlement identity layers

Preserve distinct source identities for:
1. payment intent/authorization;
2. capture/confirmed provider transaction;
3. provider clearing/receivable or payable claim;
4. provider settlement batch and each settlement line;
5. fee, withholding, reserve, refund, chargeback, dispute, or other adjustment component;
6. payout instruction/attempt and payout reference;
7. confirmed bank credit/debit and bank statement line;
8. seller-level allocation/settlement claim;
9. Accounting Core recognition obligation, journal, and correction lineage.

A provider transaction, settlement line, payout, and bank statement line are not interchangeable and must not be counted as multiple receipts for one underlying movement. A statement match may confirm an existing movement; only a genuinely new economic component creates a new recognition candidate.

### 32.98.3. Marketplace seller and platform accounting separation

- Store Sales is canonical for the seller's commercial sale; marketplace order and fulfillment events are provenance and operational evidence.
- PinMarket owns marketplace order lifecycle and its own platform-side commercial/fee/settlement records.
- The seller's Accounting Core owns the seller's GL. PinMarket does not receive the seller's private GL or unrelated accounting data.
- A seller's claim against PinMarket, a PSP clearing claim, the buyer's debt to the seller, a platform commission receivable, a seller payable, and the seller's bank balance are distinct typed relationships.
- Gross sales must not be silently replaced by net payout. Commission, PSP/acquirer fees, refunds, chargebacks, reserves, withholding, delivery/other deductions, FX, and prior-period adjustments remain separately identified and reconciled.
- A master merchant account or single platform payout does not prove that PinMarket is principal, agent, merchant of record, owner/custodian of funds, or debtor to each seller. Those roles require contract and jurisdiction-specific legal analysis.
- Multi-seller basket allocation must retain per-order/line/seller source identity and deterministic rules for shared discounts, delivery, tax, rounding residuals, cancellation, partial fulfillment, and revisions. A net aggregate must not erase seller-level attribution.

### 32.98.4. Refunds, chargebacks, reserves, and negative balances

A commercial credit/return, refund authorization, refund execution, provider debit, chargeback/dispute, representment outcome, reserve hold/release, seller recovery, and bank movement are separate facts and potentially separate recognition units.

The system must preserve:
- original sale/settlement lineage;
- which party is contractually responsible for the amount;
- whether the amount is provisional, disputed, confirmed, recoverable, or finally lost;
- whether the seller has been paid already and whether recourse/negative balance is contractually permitted;
- evidence deadlines, fees, reserve release conditions, and recovery outcomes.

A chargeback or reserve deduction must not automatically become seller expense or platform revenue. The legal and accounting classification remains policy-dependent.

### 32.98.5. Reconciliation and close

At minimum, preserve distinct reconciliation layers:
- source sales/orders/fulfillment versus seller commercial documents;
- seller sales/credit documents versus AR/AP open items and Accounting Core recognition;
- provider authorization/capture versus provider transaction records;
- provider transactions versus settlement batches/lines;
- settlement gross-to-net arithmetic versus seller/platform claims and deductions;
- payout instructions/references versus confirmed bank statement movements;
- seller settlement subledger versus seller GL control accounts and PinMarket platform-side records.

Each exception requires an owning domain, exact source references, amount/currency basis, age, evidence, disposition, and audit trail. No domain may silently force another domain's balance to match.

### 32.98.6. Security, privacy, and offline

- Verify signed webhooks against the raw request body and provider-specific signature/timestamp/key-rotation policy before treating them as authenticated.
- Apply replay protection, rate limits, secret isolation, merchant-account scoping, least privilege, and incident response.
- Never store prohibited card authentication data such as CVV2/PIN or full PAN where prohibited; use provider tokens and qualified PCI scope review.
- Preserve minimum-necessary seller-scoped data. PinMarket may receive contractual order/settlement status needed for its own operation, not the seller's private GL.
- Offline/manual import may preserve signed or otherwise verifiable provider evidence, but local cache or a CSV row alone does not establish current provider status, finality, trust, or legal discharge.
- Unknown external outcomes must be reconciled through authoritative provider/bank inquiry or controlled evidence review before unsafe retry.

### 32.98.7. Still open

- merchant/seller of record, principal/agent, collection agency, custody/segregation, debtor/creditor, and seller-discharge legal analysis;
- provider capability registry semantics, per-merchant profile verification, evidence and refresh/revocation;
- capture/void/refund/chargeback/reserve/payout state machines and provider-specific finality;
- settlement arithmetic, signs, precision, timezone, cut-off, business days, value dates, fees, withholding, FX, and rounding;
- commission basis, seller allocation, shared discount/delivery/tax allocation, rounding residuals, cross-period adjustments;
- seller/platform/PSP open-item taxonomy and allocation rules;
- bank finality, reconciliation owner/frequency/tolerance, exception aging, close and write-off authority;
- Iran tax/e-invoice/commission invoice/withholding/retention and payment regulation research;
- webhook algorithms/key rotation, PCI scope, data residency, retention, incident response, and MVP channel scope.



## 32.99. Standalone Accounting V1 — Practical First-Release Capability Boundary (2026-11-26)

**Status:** Approved product/architecture target for a standalone first usable release. This is a capability and acceptance boundary, not a technical implementation specification or a claim of statutory compliance.

### 32.99.1. Product promise

A small or medium retail/wholesale business must be able to use the Accounting product independently, without PinMarket membership, marketplace connectivity, a live bank API, or a PSP integration. The standalone product is intended to be free for the core independent accounting capability. Marketplace connectivity is optional and must not be a prerequisite for installation, operation, backup, or access to the store's private books.

The initial release should be useful for real daily bookkeeping and period reporting, not merely a demo ledger. Advanced capabilities may be staged, but core workflows cannot be represented as complete if users must maintain essential balances in external spreadsheets.

### 32.99.2. V1 required capabilities

1. **Organization and access:** standalone workspace, business/accounting profile, basic branch attribution, users, roles, least-privilege permissions, and auditable sensitive actions. Final Accounting Entity/legal-entity topology remains subject to §36 and its decision packet.
2. **Accounting foundation:** configurable chart-of-accounts template/extension, accounting periods, opening balances, manual journals, controlled validation/approval, immutable posting, linked reversal/adjustment, and a complete journal audit trail.
3. **Sales and purchase records:** manual-first sales/purchase documents, issued/accepted source snapshots, credit/debit notes and returns, customer/supplier references, and source lineage. Document numbering and legal issue workflows remain jurisdiction-dependent.
4. **AR/AP:** customer/supplier open items, advances, deposits, unapplied balances, due dates, partial/many-to-many allocation, unallocation/reallocation, basic aging, statements, and reconciliation to GL control accounts.
5. **Treasury:** cashboxes and bank accounts, receipts/payments, tender components, cash/bank transfers, instrument references where supported, confirmation evidence, unknown-outcome handling, and manual-first reconciliation/import. Live bank/PSP connectivity is not a V1 prerequisite.
6. **Core reports:** journal, general ledger, trial balance, account/party statements, AR/AP aging, income statement, balance sheet, cash/bank movement views, and reconciliation exceptions. Report definitions and statutory presentation require separate validation.
7. **Inventory handoff:** Accounting must accept traceable valuation/stock-cost facts from the independent Inventory domain or a controlled manual opening/adjustment path. Accounting must not become the physical stock system or invent COGS. A fully featured warehouse/inventory module is a separate product/domain.
8. **Offline-first operation:** core local workflows remain usable without network access; sync is an optional replication/integration capability with explicit conflicts, stable identities, idempotent replay, and no silent overwrite of financial postings.
9. **Data protection and recovery:** tenant isolation, least privilege, audit, protected local data, export, backup, and tested restore are release requirements, not post-launch enhancements.
10. **Integration boundary:** versioned APIs/events and an optional PinMarket adapter may be added without making marketplace identity, connectivity, or central storage mandatory for the standalone books.

### 32.99.3. V1 operating principles

- Manual-first is acceptable for external evidence acquisition where no verified bank/PSP connector exists, but manual entries still require evidence, authorization, and audit.
- A bank statement import or provider report must be deduplicated and reconciled; it cannot create a second movement for an already recorded transaction.
- The system must show the difference between source documents, operational open items, confirmed movements, and GL-recognized balances.
- Opening balances and migration must retain source, date, amount/currency, mapping, evidence, and approval provenance. A balancing plug must not hide unexplained differences.
- A store may use Sales, Purchasing, AR/AP, and Treasury without PinMarket. It may also use Accounting Core with external/manual source documents if it does not use the product's Sales/Purchasing UI.
- Inventory can be independently deployed/used; the accounting product consumes only authorized valuation/stock-cost facts or controlled manual inputs.
- A future PinMarket connection must use seller-scoped, minimum-necessary facts and must never upload the seller's private GL as a condition of marketplace participation.

### 32.99.4. Explicitly deferred from the first usable release unless later promoted

- live bank, PSP, acquirer, wallet, and provider API integrations;
- automated merchant settlement, chargeback representment, reserve management, and advanced seller payout orchestration;
- payroll, fixed-asset lifecycle/depreciation, manufacturing/WIP, advanced budgeting, consolidation, and enterprise group accounting;
- complex multi-currency/FX workflows until rate-source, valuation, rounding, realized/unrealized FX, and statutory rules are approved;
- advanced credit scoring, automated dunning, collection automation, and complex dispute/workflow engines;
- automated statutory tax/e-invoice filing until current Iranian legal and technical requirements are verified and tested.

Deferral does not mean the architecture should block later support. It means V1 must not expose incomplete or legally ambiguous automation as production-ready.

### 32.99.5. Release acceptance gates

V1 is not considered usable until:
1. A business can install/configure the product and complete core accounting workflows without PinMarket membership or connectivity.
2. Opening balances, sales, purchases, receipts, payments, AR/AP, journals, and reports reconcile end-to-end for representative retail and wholesale scenarios.
3. Duplicate delivery, concurrent posting, retries, unknown payment outcomes, correction, reversal, and period-close cases pass automated tests.
4. Offline workflows and sync conflicts preserve financial history and cannot silently duplicate or overwrite a posting.
5. Backup and restore are demonstrated from a clean environment with integrity verification.
6. Tenant isolation, role enforcement, audit, data export, and sensitive-data controls pass security tests.
7. Applicable Iranian tax/e-invoice/retention requirements are either implemented and validated from current authoritative sources or explicitly excluded from the product's compliance claims and user-facing workflows.
8. A pilot business can complete a defined operating period and reconcile cash/bank, AR/AP, inventory handoff, and GL without hidden spreadsheet dependencies.

### 32.99.6. Remaining scope decisions

- exact V1 legal/accounting entity and branch model;
- chart-of-accounts templates and organization extension policy;
- opening-balance/import and migration tooling;
- document numbering, invoice issuance, tax and e-invoice compliance;
- cash/cheque/bank evidence and offline authorization boundaries;
- inventory integration minimum contract and manual valuation fallback;
- base/foreign currency support and first-release FX limits;
- exact V1 workflows by retail and wholesale segment;
- installation, update, support, backup destination, and free-product operating model.



## 32.100. Standalone V1 Pilot Acceptance Scenarios — Retail and Wholesale (2026-11-26)

**Status:** Approved acceptance-scenario baseline. Scenario coverage is a product-quality gate, not a substitute for approved accounting/legal policy or executed tests.

### 32.100.1. Retail store — daily operating cycle

The pilot must demonstrate the following without PinMarket, live bank APIs, or PSP APIs:

1. Create a standalone business workspace, configure accounting profile/period, users/roles, and basic branch attribution.
2. Import/open opening balances for cashboxes, bank accounts, customer/supplier open items, and inventory valuation handoff. Every opening balance has source/evidence, effective date, mapping, approval, and reconciliation; no unexplained balancing plug is accepted.
3. Record a supplier purchase and the corresponding supplier claim/accepted invoice facts. Where goods are received, Inventory supplies the physical/valuation facts; Accounting must not infer inventory cost from the invoice alone.
4. Record a sale with a mix of cash/card/credit components. Each tender component has its own identity and confirmation; the customer receivable residual remains open if not paid.
5. Record a later customer receipt, allocate part of it to one or more open invoices, and preserve any unapplied residual. Allocation must not create a second cash movement or revenue.
6. Record a supplier payment, partial allocation to payable(s), and any unapplied/advance residual. Payment instruction and confirmed movement remain separate.
7. Record a sale return/credit, physical return disposition if applicable, and a separate refund movement if actually paid. No credit note is treated as a refund.
8. Import a bank statement/manual evidence file, deduplicate known movements, match confirmed items, and expose unmatched fees/returns/unknowns as reconciliation exceptions.
9. Produce journal, GL, trial balance, AR/AP aging, party statements, income statement, balance sheet, cash/bank and exception reports that reconcile to the underlying source and journal references.
10. Close a test period, reject unauthorized backdating, and process a permitted subsequent-period correction without mutating the original posted journal.

### 32.100.2. Wholesale business — credit, partial fulfillment, and settlement

The pilot must demonstrate:

1. Configure wholesale customer/supplier parties, credit terms, branch attribution, and authorized users.
2. Create a wholesale sale with multiple lines and agreed payment terms; preserve contract-time price/discount/quantity snapshots.
3. Fulfil only part of the order. Sales and Inventory publish stable line/fulfillment units; the remaining quantity is not treated as delivered or recognized merely because the order/invoice header exists.
4. Create operational open items and GL recognition only according to their independently approved gates. AR/AP acceptance does not force posting; Accounting Core can defer independently.
5. Accept multiple customer receipts against one open item and allocate one receipt across several open items, with explicit residuals and concurrency-safe bounds.
6. Record supplier receipts/invoices, a receipt-before-invoice case, and a supplier advance-before-receipt case. GRNI and advance journals remain governed by the approved policies, not by the test fixture.
7. Process a customer return/credit after partial fulfillment; preserve the original sale, returned quantity, inventory disposition, credit document, refund, and GL correction as separate linked facts.
8. If PinMarket is enabled, import marketplace order/fulfillment and seller settlement facts as optional provenance/integration; verify seller books remain private and the same seller-side sale is not duplicated.
9. Reconcile gross sales, credits/returns, commission/fees, reserves/withholding, provider settlement, seller claim, payout, and bank credit as separate layers where the contract actually supports them.
10. Produce customer/supplier statements, aging, branch/channel analysis, sales and margin reports (subject to valuation policy), GL statements, and unresolved settlement/reconciliation reports.

### 32.100.3. Cross-scenario resilience and security

Both pilots must also pass:
- duplicate source delivery and webhook replay;
- same idempotency key with changed payload;
- two concurrent attempts to post the same recognition unit;
- out-of-order correction and missing source revision;
- AR/AP-first and Accounting-Core-first event delivery;
- offline creation followed by sync conflict/fork;
- process crash after journal commit but before acknowledgement;
- backup, restore, integrity verification, tenant isolation, role denial, audit completeness, and data export;
- user-visible handling of deferred, rejected, unknown, held, and reconciliation-exception states.

### 32.100.4. Acceptance evidence

A pilot passes only with a reproducible evidence pack containing:
- scenario inputs and source revisions;
- expected versus actual business, AR/AP, Treasury, Inventory handoff, and GL outcomes;
- exact journal and line references with recognition obligation/unit lineage;
- reconciliation totals and exception disposition;
- test logs, database/concurrency proof, offline/replay proof, backup/restore evidence, and security results;
- explicit list of unsupported statutory/legal workflows and product claims.

A demonstration using hand-entered balanced journals alone is not sufficient to prove a working accounting product.



## 32.101. Organization, Accounting Entity, and Branch — V1 Boundary (2026-11-26)

**Status:** Approved logical ownership and V1 boundary; Iranian legal identity, statutory books, branch registration, and tax treatment remain subject to authoritative research.

### 32.101.1. Distinct concepts

1. **Organization:** administrative/workspace container for product access, membership, subscriptions/entitlements if any, and administration. It is not automatically a legal person, taxpayer, or owner of a single set of statutory books.
2. **Legal Person / Business Owner:** the natural person, registered legal entity, partnership, or other legally recognized business owner. Exact supported Iranian legal forms and verification remain legal-research matters.
3. **Accounting Entity:** the explicit owner/scope of one accounting book/ledger, accounting periods, chart-of-accounts configuration, journals, and financial statements. Every journal belongs to exactly one Accounting Entity.
4. **Branch:** operational/analytical location or business unit attributed to documents and journal dimensions. A Branch shares its Accounting Entity's ledger by default; it is not a separate ledger merely because it has a separate address, warehouse, POS, or manager.
5. **Warehouse, location, channel, and cost center:** separate dimensions/capabilities. They must not be collapsed into Branch or Accounting Entity without a documented legal/business reason.

### 32.101.2. V1 scope

- One active Accounting Entity per standalone V1 workspace.
- A workspace may have multiple optional Branches sharing the same Accounting Entity and ledger, with branch-level attribution/reporting where the source and policy support it.
- Multi-entity administration, consolidation, inter-entity balances, eliminations, and shared-service accounting are deferred from V1.
- A business owner with multiple independently accountable legal entities may use separate workspaces in V1; no combined ledger or consolidated report is implied.
- The logical model must retain explicit Organization, Legal Person/Business Owner, Accounting Entity, and Branch identities so future multi-entity administration can be added without reinterpreting historical journals.
- If authoritative legal/tax research establishes that a branch requires separate books or tax identity, it must be represented as a separate Accounting Entity/workspace under the applicable legal mapping, not forced into a branch dimension.

### 32.101.3. Scope and access invariants

- Every posted journal, recognition obligation, accounting period, and GL report is scoped to exactly one Accounting Entity.
- Organization membership alone does not grant access to every Accounting Entity's books; access requires explicit entity/branch grants and least privilege.
- Branch attribution is a dimension on source documents and journal lines where relevant. Missing branch data must not be invented from current user location or UI defaults after posting.
- Branch totals must reconcile to the Accounting Entity totals. A branch transfer is not automatically revenue/expense or an inter-entity transaction.
- A source correction cannot move a historical journal from one Accounting Entity to another. Cross-entity activity requires linked source obligations and reciprocal entries in the respective entities when policy requires.
- Legal identity, tax identity, and Accounting Entity mappings are versioned/evidenced. A name change, ownership change, merger, split, or transfer does not mutate historical book ownership or journal attribution.

### 32.101.4. Deferred legal and product decisions

The approval does not determine which Iranian legal forms may register, when a branch requires separate statutory books, tax registration, e-invoice issuer identity, branch numbering, mandatory branch reporting, or legal consolidation. These require current authoritative legal/tax research.



## 32.102. Shared Sales/Purchasing Document Backbone, Identity, and Offline Numbering (2026-11-26)

**Status:** Approved logical document architecture; statutory document taxonomy, issuer rules, numbering series, and legally valid offline issuance remain open pending current Iranian research.

### 32.102.1. Shared envelope, typed aggregates

Use a shared document envelope and common lifecycle/evidence capabilities, but retain type-specific aggregates and invariants. Do not force every sales, purchasing, inventory, treasury, and statutory document into one generic mutable document model.

The shared envelope should be able to reference:
- immutable Document ID and typed Document Kind;
- owning bounded context and producer identity;
- Accounting Entity and optional Branch scope;
- Party/counterparty roles and source relationships;
- header and line identities, quantities, units, amounts, currency and source basis;
- issue/effective/due/recorded dates as distinct facts;
- document revision and supersession/correction lineage;
- lifecycle state and authorized transition evidence;
- channel/source provenance, external references, and linked operational records;
- attachments/evidence references, hashes/verification status, actor and authorization;
- exact contract/policy references where required.

The shared envelope is not a single universal lifecycle. Sales invoice, supplier invoice intake, purchase order, delivery note, goods receipt, credit note, receipt, payment, and statutory submission have different owners, state transitions, and legal effects.

### 32.102.2. Identity and number separation

- Document ID is the stable internal identity and is never derived from a display or statutory number.
- Internal display number, temporary offline reference, statutory invoice number, tax-authority submission/reference, and external marketplace/provider ID are separate identity classes.
- A display number may be changed only through a governed correction/renumbering rule; the immutable Document ID and history remain stable.
- A statutory number is authoritative only when issued under a verified legal/technical procedure. An internal number or local draft reference must never be represented as a statutory number.
- Numbering uniqueness scope and series are policy-controlled and must not be guessed from Branch or Accounting Entity identity.

### 32.102.3. Ownership and document semantics

- Sales owns seller-side sales orders where used, invoices/receipts as commercial documents, credit notes, sales returns/claims, price/discount snapshots, and commercial correction lineage.
- Purchasing owns purchase orders/contracts, supplier invoice intake/claims, supplier credit/debit notes, purchase returns/claims, and matching decisions. It must not fabricate a supplier-issued statutory invoice.
- Inventory owns delivery/receipt/inspection/stock movement evidence where the physical operation belongs to Inventory.
- Treasury owns receipt/payment/instrument/movement documents and execution evidence.
- Accounting Core consumes authorized source facts and owns journals; it does not own or rewrite commercial documents.
- A commercial invoice, statutory tax representation, POS receipt, delivery note, supplier invoice attachment, and journal are linked records, not automatically the same document or event.

### 32.102.4. Revision, issue, and correction

- Draft documents may be edited under authorization and version checks.
- Once a document is issued/finalized under its applicable policy, its material snapshot and identity are immutable.
- A correction, return, credit/debit note, cancellation, replacement, or statutory amendment is a new linked record/transition with reason, actor, evidence, and original-document reference.
- Issuance, delivery to customer, tax-system submission/acceptance, operational fulfillment, AR/AP acceptance, and GL posting are separate facts unless a specific legal/business workflow explicitly couples them.
- A failed or rejected statutory submission does not silently erase the underlying internal commercial document; the legal consequence and replacement procedure are type-specific and require research.

### 32.102.5. Header and line attribution

- Accounting Entity is mandatory at document scope.
- Branch is an optional/required-by-policy dimension at header and may be overridden at line only when a genuine mixed-branch document is supported.
- Channel/source is recorded at header by default; line-level source override is allowed only for a genuinely mixed-source document with explicit validation and provenance.
- Warehouse/location, cost center, project, salesperson, delivery destination, and responsible user remain separate dimensions with type-specific applicability.
- Shipping, packaging, service, discount, withholding, and other charges require explicit line/component taxonomy; do not force every amount into product quantity lines or a generic total adjustment.

### 32.102.6. Offline V1 behavior

- Offline drafts and local internal Document IDs are permitted and must be collision-safe.
- Temporary references are visibly distinguished from final internal display numbers and statutory numbers.
- Final statutory issuance or use of authority-controlled numbering while offline is not enabled until current law/authority requirements and technical controls are verified.
- On synchronization, duplicate drafts, stale numbering-policy versions, revoked permissions, and already-issued documents are resolved through explicit conflict outcomes; no last-write-wins rewrite of issued history.
- A buyer-side supplier invoice intake preserves the received source/evidence; it never manufactures or assigns the supplier's issuer identity/number.

### 32.102.7. Still open

- statutory versus internal document taxonomy by retail/wholesale transaction;
- issuer/legal-person/branch identity and required invoice fields;
- document type list and MVP workflow coverage;
- internal and statutory number scopes, gaps, reservations, cancellation and rollover;
- legally valid offline issuance and preallocated series;
- POS receipt versus tax invoice relationship;
- mixed-channel/branch line attribution and charge/discount/withholding representation;
- supplier invoice authenticity/duplicate validation;
- correction, cancellation, replacement and tax-authority rejection procedures.

## 32.103. Capability-Scoped Authorization, Approval, and Offline Privilege Baseline (2026-11-26)

**Status:** Approved authorization architecture baseline; detailed role templates, thresholds, legal issuer credentials, and offline lease mechanics remain open.

### 32.103.1. Authorization decision scope

Every sensitive command is authorized against the combination of:
- actor/service identity and authentication assurance;
- Organization, Accounting Entity, and Branch scope;
- bounded context/capability and resource/document type;
- action and current resource state;
- relevant amount/currency/risk threshold and data classification;
- device/session and offline authorization context where applicable;
- current policy version and recorded authorization evidence.

Organization membership alone does not imply access to every Accounting Entity or all sensitive records. A broad role name such as Owner, Admin, Accountant, or Cashier is not sufficient without explicit scoped permissions.

### 32.103.2. Separate actions and authorities

At minimum, distinguish permissions for view, create, edit, submit, approve, reject, issue/finalize, void/correct, allocate/unallocate, execute/confirm payment, post/reverse journal, configure chart/policy/numbering, export, grant/revoke access, and administer integrations.

In particular:
- document issuance is not journal posting;
- payment authorization is not payment execution or confirmation;
- AR/AP allocation is not Treasury movement confirmation;
- external webhook acceptance is not internal approval;
- privileged configuration/grant changes are not ordinary document edits.

Service identities and human users have distinct credentials, scopes, provenance, and revocation. External services may create an authorized inbound source record or draft only within explicit scope; they cannot implicitly approve, issue, post, or execute payments.

### 32.103.3. Risk-based approvals and small-business usability

- Approval requirements are risk/policy-driven by action, document kind, amount/currency, entity, branch, and adjustment type.
- Do not impose enterprise dual-control on every low-risk action in a sole-proprietor workflow; permit an explicitly configured single-person operating mode with visible audit and policy limits where law and risk permit.
- High-risk actions (for example privileged access changes, numbering/policy changes, high-value or unusual payments, issued-document void/replacement, large write-offs, and sensitive exports) require stronger authorization and independent approval where practicable.
- Creator/submitter self-approval is not universally allowed or universally prohibited; the policy must specify each action class and any sole-proprietor exception. The exception cannot silently bypass legally required independent authorization.
- Approval binds to the exact document revision and material amount/content. Material change after approval invalidates the approval and requires resubmission/reapproval.

### 32.103.4. Offline authorization baseline

- Offline permissions must be explicit, scoped, time-bounded where remote revocation matters, and tied to a device/workspace authority context.
- The local audit record captures actor, permission/policy version, device, action, time source/clock confidence, resource revision, and whether the action was provisional or authoritative locally.
- A standalone single-workspace local authority may perform permitted local accounting operations offline under its local policy. Multi-device replicas cannot assume that two offline approvals or postings are globally serialized; sync conflict handling must preserve both histories and prevent duplicate authoritative effects.
- Privileged changes, final statutory issuance, high-risk payment execution, and actions requiring live external authority remain online-only unless specific legal/security/provider validation authorizes an offline mode.
- Revocation after an offline action must produce an explicit review outcome; it must not erase the historical action or silently accept a command outside its authorized lease.
- Exact lease duration, cryptographic device binding, offline posting authority, and conflict resolution are technical/security decisions still open.

### 32.103.5. Audit and emergency access

Record successful and denied sensitive authorization decisions with actor/service, scope, action, resource revision, policy version, decision, reason, approval references, and relevant device/session evidence. Audit history is not a mutable substitute for business or journal history.

Emergency/break-glass access, if supported, must be time-bounded, reasoned, narrowly scoped, alerted, and retrospectively reviewed. It must not create permanent privilege or bypass journal/document immutability.

### 32.103.6. Still open

- minimum role bundles for sole proprietor, small shop, multi-branch retailer, and wholesaler;
- exact action catalogue and scope inheritance/deny precedence;
- approval thresholds and self-approval/dual-control matrix;
- sensitive field masking and audit access;
- service-account and integration credential lifecycle;
- offline permission lease, device binding, revocation and sync conflict;
- legal issuer credentials, electronic signature and statutory approval;
- break-glass roles, escalation, deadlines and retrospective review;
- user experience and acceptance tests for permission administration.



## 32.104. V1 End-to-End Source Event and Recognition Unit Matrix (2026-11-26)

**Status:** Approved cross-domain event-boundary matrix. Each accounting trigger, measurement basis, journal template, and statutory rule remains workflow-specific and open until separately decided.

| Workflow fact | Canonical source owner | Recognition/source unit | AR/AP effect | Treasury effect | Accounting Core gate |
|---|---|---|---|---|---|
| Sales order/quotation | Sales or PinMarket for marketplace order | Source document identity only; not automatically a recognition unit | None by default | None | No GL solely from order creation |
| Store sales document finalized | Store Sales | Canonical sale document and policy-defined sale unit(s) | May create operational receivable only under AR/AP source gate | None unless tender is separately confirmed | Independently evaluate recognition policy/evidence |
| Goods/service fulfillment | Inventory or service owner; PinMarket supplies upstream marketplace facts | Stable fulfillment/performance unit | May support operational claim under source policy | None | May be recognition evidence; not universal trigger |
| Customer tender instruction/authorization | Treasury | Instruction/attempt identity | None | No confirmed movement | No cash/bank posting from instruction alone |
| Customer cash/card/bank receipt confirmed | Treasury/provider adapter | Each confirmed tender/movement component | Becomes eligible for allocation/unapplied treatment | Confirmed movement | Evaluate movement/advance/settlement effect; not duplicate revenue |
| Customer allocation/unallocation | AR/AP | Allocation relationship and linked reversal | Changes open-item settlement | No new movement | GL-neutral unless policy requires control-account reclassification |
| Purchase order | Purchasing | Commercial commitment identity | No ordinary payable by itself | None | No journal solely from PO |
| Goods/services received/accepted | Inventory or service owner | Stable accepted receipt/milestone unit | May create held/operational claim under policy | None | GRNI/accrual only if policy and evidence permit |
| Supplier invoice/claim received | Purchasing | Canonical supplier claim/invoice and line/portion units | Operational payable/hold under AR/AP gate | None | Independently evaluate liability/expense/asset/tax recognition |
| Supplier payment instructed | Treasury | Payment command and attempt | No settlement until eligible movement/allocation | No confirmed movement yet | No discharge from instruction alone |
| Supplier payment confirmed | Treasury | Each confirmed payment movement/component | Eligible for payable/advance allocation | Confirmed outgoing movement | Evaluate payment/transit/advance/discharge effect |
| Supplier advance applied | AR/AP | Allocation from advance to payable | Changes open-item relationships | No new movement | Reclassification only if approved control-account policy requires |
| Supplier/customer return or credit | Purchasing/Sales | Linked credit/return document and policy-defined units | Adjusts operational claim | None by itself | Separate recognition/correction decision |
| Physical goods return/disposition | Inventory | Returned quantity/lot/serial/valuation unit | No automatic cash/refund | None | Inventory valuation effect under policy |
| Refund/chargeback confirmed | Treasury/provider/marketplace domain | Each confirmed refund/chargeback movement or claim | Adjusts relevant counterparty open item | Confirmed movement or disputed claim as appropriate | Separate linked correction/fee/claim treatment |
| Provider settlement | Provider adapter/Treasury | Settlement batch and individual line/component | Updates provider/platform claims | Settlement/clearing movement; not necessarily bank credit | Reconcile gross-to-net and recognize only evidenced components |
| Bank statement line | Treasury/bank import | Immutable statement line | May inform allocation/matching | Confirms existing movement or identifies new component | No duplicate posting; new fee/interest/FX only as distinct event |
| Opening balance/migration | Authorized migration process under Accounting Entity | Migration batch + account/party/unit detail | Opening AR/AP items as applicable | Opening cash/bank/instrument facts | Controlled opening journal and reconciliation; no unexplained plug |

### 32.104.1. Cross-workflow invariants

- One canonical source per Recognition Obligation; upstream/alternate routes are linked provenance.
- Source facts, operational open items, confirmed money movements, allocations, and GL effects are separate records.
- Accounting Core evaluates each GL effect independently and pins the source, unit, policy, mapping, evidence, and Accounting Entity.
- A later invoice, receipt, statement, settlement, allocation, or return cannot re-recognize an already posted economic effect merely because it arrives through a new route.
- A source can exist without an AR/AP item; an AR/AP item can exist without a GL posting; a confirmed movement can exist without allocation; a journal can exist before a later operational correlation. These states must be visible and reconcilable.
- No status from PinMarket, a provider, a bank, Sales, Purchasing, Inventory, or AR/AP is accepted as a substitute for another domain's authoritative fact.
- Every exception has an owner, reason, evidence, age, and resolution history.

### 32.104.2. Implementation freeze dependencies

Before freezing source-event contracts:
1. resolve the exact Accounting Entity identity and producer/source authority per workflow;
2. define stable unit keys/cardinality for partial fulfillment, installments, GRNI, advances, returns, and settlement components;
3. close relevant F2 amount/currency/presence/time/error semantics;
4. specify per-workflow recognition policy, account-role mapping, evidence, and period behavior;
5. map each event path to R94 and INV-REC proof obligations;
6. define manual-first fallback and exception handling for missing external integrations.



## 32.105. F2 Shared Semantic Vocabulary — Delegated Approval and Deferrals (2026-11-26)

**Status:** F2-01…F2-10 approved at semantic level under delegated high-sensitivity architecture review. This does not freeze F3 encoding, schemas, enum tokens, database types, APIs, provider behavior, or accounting/tax policy.

### 32.105.1. F2-01 — Orthogonal state dimensions and ownership

Approved: there is no universal status field or universal lifecycle enum. Keep distinct dimensions for command, attempt, external effect, business outcome, operational open item, accounting recognition/posting, evidence verification, publication, comparison eligibility, and profile applicability. Each dimension has one authoritative owner. Terminality is scoped to the relevant operation/aggregate/dimension; a terminal attempt does not prove that an external effect did not occur.

### 32.105.2. F2-02 — Terminality, cancellation, and uncertainty

Approved: distinguish cancellation intent, cancellation attempt/result, and the disposition of any external or durable effect. Unknown effect is a first-class state and cannot be normalized to success or failure. Cancellation does not roll back an already completed effect. Compensation is a new linked effect with its own identity, authorization, evidence, and idempotency. Retry/reconciliation depends on effect certainty and operation class, not merely command or attempt status.

### 32.105.3. F2-03 — Lifecycle history, sequence, and snapshots

Approved: preserve append-only lifecycle history for state transitions whose audit, causality, replay, or legal meaning requires it. Current-state snapshots are projections, not substitutes for required history. Sequence scope is explicit per stream/aggregate; gaps, duplicates, reordering, and supersession remain observable. A snapshot is authoritative only with a verifiable scope, sequence/watermark, source authority, and integrity binding. Exact event-store/retention implementation remains open.

### 32.105.4. F2-04 — Time semantics

Approved: distinguish occurred/effective, requested, observed, executed/confirmed, recorded/received, and posted times where applicable. Wall-clock timestamps do not prove causal order or duration. Monotonic clocks are used for elapsed duration only within a defined clock/process/boot scope; they are not cross-device or historical timestamps. Preserve timezone/offset and clock-confidence context where required. Exact precision, serialization, and timestamp requiredness are profile/contract-specific and remain F3 or profile decisions.

### 32.105.5. F2-05 — Missingness and presence

Approved: absent, explicit null, unknown, not applicable, withheld/redacted, and not yet observed are distinct semantic conditions. Requiredness and applicability are owned by the pinned contract/profile, not invented by the producer. A producer cannot self-declare a required field not applicable. Redaction/withholding does not imply the original value was absent or inapplicable.

### 32.105.6. F2-06 — Exact decimal semantics

Approved: authoritative monetary/quantity calculations use exact decimal or another explicitly proven exact representation; binary floating-point is prohibited for authoritative values, comparison, fingerprinting, and posting. Overflow, underflow, unsupported precision, and invalid scale fail explicitly; no silent truncation or implicit rounding. Semantic precision and rounding authority are explicit and separate from lexical encoding/canonical bytes, which belong to F3.

**Deferred:** universal precision/scale limits, maximum magnitudes, and operation-specific calculation precision require per-profile/product constraints and currency/legal research. No universal numeric limits are approved here.

### 32.105.7. F2-07 — Currency and rounding

Approved: every monetary amount has an explicit currency identity; no default currency may be inferred from user locale, Organization, provider, or account without an explicit versioned policy. Distinguish transaction, functional/book, settlement, and reporting currencies where used. Preserve original amount/currency and converted amount/currency separately with rate source, direction, effective/observed time, conversion purpose, and rounding provenance. Currency minor-unit precision is not automatically the same as internal calculation precision. Rounding authority, mode, and stage must be explicit; no silent or repeated rounding.

**Deferred:** canonical currency catalogue/authority/version, legal currency support, currency-specific minor units, and FX policy require separate data governance and jurisdiction-specific research. No universal currency defaults or FX rates are approved.

### 32.105.8. F2-08 — Amount categories, sign, and direction

Approved: amount meaning is typed independently of numeric sign. Gross/net, principal, fee, tax/withholding, discount, reserve, refund, chargeback, interest, FX difference, and other components are distinct semantic categories where applicable. Numeric sign does not by itself mean debit/credit, inflow/outflow, reversal, refund, or compensation. Direction, economic role, accounting side, and correction relationship are explicit fields/relationships in the owning domain contract.

**Deferred:** final controlled amount-category catalogue and per-workflow accounting classifications remain domain-specific.

### 32.105.9. F2-09 — Idempotency and uncertain-effect retry

Approved:
- Idempotency scope is explicit and owned by the authority that guarantees convergence for the effect; key identity is distinct from command, attempt, event, and effect identities.
- The request fingerprint binds all material input that could change the requested effect.
- Same scope/key and same verified material input returns the same durable logical outcome/effect reference.
- Same scope/key with changed material input is a conflict; it cannot silently create a new effect.
- Retries preserve the stable logical key; each attempt has a distinct attempt identity.
- Expiry/retention expiry does not prove non-execution, absence of effect, or safe key reuse.
- An unknown external effect must be reconciled through authoritative lookup/evidence or controlled review before an unsafe retry or replacement command.
- No transport-level or distributed exactly-once guarantee is claimed.

**Deferred:** exact TTLs, tombstone retention, key-reuse windows, fingerprint field sets, and per-provider retry matrices require operation/provider-specific policy and retention review.

### 32.105.10. F2-10 — Error taxonomy and cross-domain disposition

Approved: errors are layer-specific (authentication/authorization, contract/schema, validation, domain conflict, provider/transport, uncertain effect, accounting recognition/posting, evidence assurance, publication/replication, and recovery). An error code does not itself grant retry permission. Unknown provider/error codes fail closed for side-effecting retry and remain explicitly unsupported/unknown until mapped by a versioned authority. Business success is not equivalent to payment finality, accounting posting, evidence validation, or publication. Not evaluated, unsupported, invalid, conflict, and not applicable remain distinct.

### 32.105.11. F1 dependencies and explicit deferrals

F2 semantic approval does not assert unresolved global identity guarantees:
- **F1-01 concrete namespace URI/domain and durable-control evidence:** deferred to PinMarket organization/project owner; trigger is before minting/publishing authoritative ecosystem identifiers or releases.
- **F1-03 global producer uniqueness assurance, clone/restore detection, and full identity lifecycle:** deferred to the producer/architecture authority; trigger is before claiming globally unique independent writers, multi-replica authoritative ordering, or production cross-replica idempotency.
- F1-04…F1-09 semantic baselines are approved at their recorded levels; technical construction, operational mandates, and implementation remain scoped separately.

### 32.105.12. Approval boundary and F2 exit

F2 semantics are approved, but F2 is not a schema or implementation freeze. Before F3 or production contracts:
- map C78-01…C78-24, I78-01…I78-12, S81-01…S81-41 and P80 proof gaps to the approved rules or explicit exceptions;
- define profile-specific bounds/requiredness and operation-specific retry behavior;
- identify the authority for currency catalog and provider mappings;
- prove namespace/producer deferrals are not being overclaimed;
- keep journal posting, tax, FX accounting, legal discharge, and statutory behavior in their separate domain decisions.



## 32.106. F2 Proof-Gap Disposition, Ownership, and Freeze Boundary (2026-11-26)

**Status:** F2 semantic baseline closed; proof-gap execution and F3 encoding remain open.

### 32.106.1. Explicit proof-gap dispositions

| Gap | Owner role | Disposition | Revisit trigger |
|---|---|---|---|
| P80-04 idempotency expiry/reuse | Integration/idempotency architecture + security/retention | Deferred; no universal TTL or automatic key reuse. Unknown prior effect blocks unsafe reuse until reconciled; retention must preserve required tombstone/effect identity | Before any side-effecting provider or cross-replica command with expiry |
| P80-06 cancellation/compensation races | Owning business domain + command/effect architecture | Deferred per operation class. Cancellation is intent; confirmed effects require separate compensation; unknown effect is reconciled first | Before implementing cancellation, void, refund, reversal, or compensation |
| P80-10 decimal bounds/overflow | Monetary semantics owner with Accounting Core | Deferred numeric bounds; overflow/underflow/unsupported precision reject, never truncate or float-convert | Before amount schema, calculation engine, journal or settlement arithmetic freeze |
| P80-16 error taxonomy/provider mapping | Provider adapter owner + security/integration | Deferred provider-code mapping; unknown side-effect error is unsupported/unknown and does not authorize retry | Before enabling any provider side-effect operation |
| P80-18 namespace/replica scope | PinMarket producer/namespace authority under F1-01/F1-03 | Deferred global uniqueness; local scope may be explicit, but no cross-replica uniqueness/order claim until producer continuity and namespace authority are established | Before multi-replica authoritative writes or global idempotency guarantees |
| P80-21 profile presence/null rules | Contract/profile owner + independent verifier | Deferred to each pinned profile; absent/null/unknown/not-applicable/withheld remain distinct | Before any schema, validator, or profile is frozen |
| P80-22 operation-specific retry safety | Owner of each command/effect operation + security | Deferred per operation. Retry classes must state phase, effect certainty, idempotency guarantee, and reconciliation requirement | Before enabling automated retry for a side-effecting operation |
| P80-20 currency catalogue/version | Currency data governance + jurisdictional accounting/tax research | Deferred; no default currency/catalogue/minor-unit assumptions | Before multi-currency production behavior or statutory claims |

### 32.106.2. Updated F1 dependency disposition

F1-02 and F1-04…F1-09 have approved semantic baselines at their recorded scopes. F1-01 remains partially approved with concrete namespace URI/domain and durable-control evidence deferred. F1-03 remains partially approved with global uniqueness assurance, clone/restore detection, trust, and full lifecycle deferred. These deferrals block global identity/replica guarantees, not local single-workspace accounting design.

### 32.106.3. F2 closure statement

F2-01…F2-10 are approved at semantic level and all known mandatory proof gaps have explicit owner roles and revisit triggers. Therefore the shared F2 semantic decision phase is closed. This does **not** mean:
- all P80/S81 proofs have been executed or passed;
- a conformance profile is frozen;
- F3 field names, enums, schema, lexical grammar, canonical bytes or validators are approved;
- any provider retry, money movement, journal, tax, FX or statutory behavior is production-authorized.

F3 may prepare alternatives and traceability against approved semantics. A production profile or implementation must not pass its freeze gate until its applicable deferrals are resolved or explicitly excluded from that profile's capability claims and proof evidence is available.



## 32.107. V1 Persistence and Deployment — Proof-of-Capability Target (2026-11-26)

**Status:** Approved prototype target, not production persistence freeze. The repository currently contains architecture/decision documentation only; no application source, database migrations, test harness, or CI proof exists yet.

### 32.107.1. Recommended V1 topology

For the first usable standalone release, test a **store-local authoritative application**:
- one local application service and one authoritative database per workspace/Accounting Entity;
- Django modular monolith as the application candidate, with bounded-context/module ownership and explicit application contracts;
- PostgreSQL as the authoritative database candidate;
- browser clients connect to the store-local service over the local network; a single-device installation runs the same service locally;
- core accounting workflows do not require internet connectivity, cloud account, PinMarket membership, or external bank/PSP APIs;
- all authoritative writes for a workspace pass through the local service/database, so multi-user concurrency is serialized/controlled at one authority;
- cloud backup, remote access, PinMarket integration, and external provider integrations are optional adapters, not prerequisites or owners of the local books.

This is a prototype direction because the existing PinMarket engineering experience uses Django/PostgreSQL. Accounting remains a separate product/repository/domain; no code, database, credentials, deployment, or runtime dependency is shared with PinMarket.

### 32.107.2. Explicit V1 limitations

- V1 does not use independent writable SQLite databases on each device that later merge financial journals.
- A client disconnected from the store-local service may preserve a local draft/evidence queue only if that behavior is explicitly implemented and protected; it cannot claim an authoritative posted journal while disconnected from the workspace authority.
- Multi-master replication, disconnected multi-device authoritative posting, automatic conflict merge, cloud-hosted-only operation, and branch-to-branch distributed write topology are deferred.
- Internet outage does not stop core operation while the local service and LAN are available. Local server/LAN outage requires recovery/restore; it is not disguised as seamless multi-master availability.
- The exact installer, host OS support, hardware profile, backup destination, remote access, and support model remain unselected.

### 32.107.3. Why this is the first PoC candidate

A single local PostgreSQL authority avoids prematurely introducing distributed conflict resolution into the financial write path. It supports transactional journal posting, unique constraints, row-level locking, audit/outbox atomicity, multi-user access over LAN, and an internet-independent standalone product. The trade-off is that the local host becomes a critical dependency and therefore backup/restore, disk-full, corruption, and host-loss recovery are release gates.

### 32.107.4. Required proof-of-capability

Before approving production persistence/deployment:
1. Create a minimal Django modular-monolith skeleton with one Accounting Entity and one open Accounting Period.
2. Prove balanced journal validation and atomic commit; no partially posted journal.
3. Prove immutable posted journal and linked reversal/adjustment.
4. Prove idempotent command outcome under same-key/same-input and changed-input conflict.
5. Run two-connection PostgreSQL races for duplicate recognition/posting and deterministic lock behavior.
6. Prove journal, audit, and outbox commit atomically under process crash/lost acknowledgement.
7. Prove database backup, clean restore, integrity checks, and recovery from interrupted migration.
8. Verify tenant/entity isolation and role denial at the application and database boundary.
9. Measure representative retail/wholesale workloads only after workload profiles and thresholds are defined; do not invent SLOs.
10. Test local operation with internet disconnected and multiple LAN clients, plus explicit behavior when the local host/LAN is unavailable.

The PoC uses synthetic fixtures and provisional test-only account/currency profiles. It must not claim Iranian accounting/tax compliance or freeze production currency/rounding policy.

### 32.107.5. Approval boundary

Approved for prototype evaluation: Django modular monolith + local authoritative PostgreSQL + LAN/browser clients + internet-independent core. Not approved for production: exact engine/version, ORM/migration versions, host OS, installer/container packaging, encryption/key custody, hardware/SLO, backup RPO/RTO, cloud topology, disconnected device writes, or final production schema.



## 32.108. Journal Core First Technical Proof Slice — Design Plan (2026-11-26)

**Status:** Proposed proof plan, not implementation approval. Depends on the prototype persistence direction in §32.107.

### 32.108.1. Slice boundary

Build one isolated technical slice that proves the integrity of journal posting without pretending to implement production sales, purchase, tax, FX, or statutory policy:

- one test workspace and one Accounting Entity;
- one open test Accounting Period;
- a minimal test-only account set (for example, one debit-role and one credit-role account; no production chart hierarchy);
- one manually submitted Journal Draft with at least two lines;
- one posting command with stable command/idempotency identity and a test-only source/recognition reference;
- one immutable Posted Journal with audit and outbox result;
- one linked reversal/adjustment path;
- one derived trial-balance query over posted lines.

Use synthetic fixtures and one explicit test-only currency/precision profile. Do not publish the test currency, scale, account roles, or journal example as production accounting policy.

### 32.108.2. Preconditions for posting

The PoC posting command must reject unless:
- Accounting Entity and period are explicit and active;
- period is open for the requested posting date;
- all accounts belong to the same Accounting Entity and are valid for the posting date;
- all lines have exact decimal values and explicit currency under the test profile;
- debit and credit totals balance exactly under that profile;
- the journal has at least two valid lines and no zero/invalid line under the test contract;
- actor/service authorization is valid for the entity and action;
- source/recognition reference and command identity are present;
- no original posting already exists for the same test obligation/unit/purpose.

The exact production account, currency, precision, rounding, journal-numbering, and recognition policies remain open.

### 32.108.3. Atomicity and immutability proof

One database transaction must commit:
1. command identity and verified request fingerprint;
2. recognition/source-unit binding and durable decision;
3. journal header and all journal lines;
4. immutable audit evidence;
5. outbox event with stable identity.

Any failure before commit leaves no posted journal and no successful outcome. A lost acknowledgement after commit returns the original journal/outcome on retry and republishes the same outbox event identity. A posted journal cannot be edited/deleted; correction creates a linked new journal/effect.

### 32.108.4. Required PostgreSQL adversarial tests

- balanced journal commits; unbalanced journal rejects;
- concurrent same command/key/input produces one original journal and one durable duplicate/prior result;
- same command/key with changed material input conflicts;
- two independent connections race to post the same recognition unit/purpose; at most one original posting commits;
- two journals cannot mix Accounting Entities or invalid periods;
- period close racing with posting has deterministic serialization and no post into a closed period;
- process/transaction failure between journal, audit, and outbox writes rolls back all;
- acknowledgement loss after commit returns the original outcome;
- reversal preserves the original and links the compensating journal;
- trial balance derived from posted lines equals the journal control totals after reversal;
- backup/restore reproduces journal, audit, idempotency, and outbox integrity.

### 32.108.5. Explicit non-goals

The first slice does not prove:
- revenue/expense recognition timing or sales/purchase posting patterns;
- tax, VAT, e-invoice, withholding, FX, cheque, PSP, or marketplace settlement behavior;
- production chart-of-accounts design, multi-currency, branch reporting, or statutory statements;
- disconnected multi-device posting or multi-master synchronization;
- full authentication, UI, installation, or production backup service.

### 32.108.6. Exit gate

The PoC is accepted only when tests run against PostgreSQL using independent connections, failure injection, and a reproducible test manifest. SQLite or in-memory tests alone cannot satisfy the database/concurrency gate. Passing the PoC authorizes a separate production design review; it does not automatically authorize production implementation or release.



## 32.109. Journal Core PoC — Deterministic Test Fixture and Command Contract (2026-11-27)

**Status:** Approved under delegated architecture authority for the isolated proof-of-capability only. This section fixes reproducible synthetic test inputs and proof semantics; it does not freeze production schemas, accounting policy, currency support, chart of accounts, or deployment.

### 32.109.1. Isolation and fixture identity

The PoC runs in a dedicated test workspace with exactly one test Accounting Entity and one explicitly identified test Accounting Period. All fixture identities are visibly test-scoped and must never be accepted as production master data or ecosystem identifiers. The Accounting Entity, period, posting date, actor, command, source, recognition purpose, unit, accounts, and currency profile are explicit inputs; no value is inferred from locale, tenant defaults, current time, or UI state.

The posting date must be supplied and fall within the explicitly selected open test period. Period boundaries and timezone are fixture data, not implicit server-local time. Every journal, recognition obligation, account, and period is scoped to the same test Accounting Entity. Cross-entity lines are rejected.

### 32.109.2. Test-only monetary profile

Use one opaque fixture currency identity, `TEST-CURRENCY-001`, and one versioned test profile, `JOURNAL-POC-MONEY-001`. The profile declares two fractional digits solely to make the PoC deterministic. Every journal line carries the currency identity explicitly. The test slice supports one currency per journal and performs no FX conversion, currency inference, implicit rounding, or currency catalogue lookup.

Amounts are exact decimal values. The canonical positive line amount is `125.50`; debit/credit side is a separate typed field and is not inferred from numeric sign. Zero, negative, malformed, inexact, overflowed, or unsupported-scale line amounts are rejected under this test profile. No binary floating-point value may enter validation, comparison, fingerprinting, or persistence. The two-decimal fixture is not a production precision decision and does not establish any legal currency or minor-unit rule.

### 32.109.3. Test-only accounts and journal

Create two distinct accounts within the test Accounting Entity: `TEST-ACCOUNT-A` and `TEST-ACCOUNT-B`. These are identifiers only; their names must not imply production account classes or normal-balance policy. A valid baseline journal contains:

- line `TEST-LINE-001`: account A, Debit, `125.50`, `TEST-CURRENCY-001`;
- line `TEST-LINE-002`: account B, Credit, `125.50`, `TEST-CURRENCY-001`.

The test contract requires at least two non-zero lines, explicit stable line identities, one Accounting Entity, one currency per journal, and exact equality of total debit and total credit. Line side and amount are independent; a negative number is never used to encode credit. The example is a balancing fixture, not a recommended real-world journal.

### 32.109.4. Canonical source and recognition fixture

Use one synthetic manual-adjustment source aggregate, `TEST-SOURCE-001`, revision `1`, stable source-unit key `TEST-UNIT-001`, and purpose `TEST-MANUAL-JOURNAL-POSTING`. Accounting Core binds this source identity and unit key to one Recognition Obligation and one Recognition Unit scoped to the test Accounting Entity. The source revision and material content are immutable for this fixture.

The command identity, idempotency key, Recognition Obligation, Recognition Unit, and Journal ID are distinct identifiers. The source-unit/purpose uniqueness gate is independent of the command idempotency gate: a second command key cannot create a second original posting for the same obligation/unit/purpose. A genuinely corrective posting must use a separately identified linked correction effect; it cannot reuse the original unit as a new original effect.

This synthetic source is deliberately a test harness source. It does not define how Sales, Purchasing, Inventory, Treasury, AR/AP, POS/PSP, or PinMarket produce production recognition obligations.

### 32.109.5. Command fingerprint and retry contract

Within the PoC only, a versioned test canonicalizer produces a deterministic fingerprint from all material command inputs: test entity, period, posting date, actor/authorization reference, source and revision, recognition purpose/unit, currency profile, and the complete set of stable journal-line identities, account identities, sides, exact amounts, and currencies. The test canonicalizer is local to this harness and is not a production canonical-byte or F3 encoding decision.

For a given test idempotency scope:
- same key and same verified material input returns the original durable outcome and Journal ID;
- same key with changed material input returns an integrity conflict and creates no second journal;
- a different key targeting the same original Recognition Obligation/Unit/Purpose is rejected or returns the existing original outcome, but never creates a second original journal;
- a retry after an unknown acknowledgement outcome first resolves the durable command/obligation result and never assumes that a timeout means rollback.

The PoC does not establish a universal idempotency TTL, key-reuse window, cross-replica namespace, or production fingerprint field set.

### 32.109.6. Reversal fixture

The baseline reversal is a new journal and new linked correction effect. It references the original Journal ID and original recognition effect, preserves the original journal unchanged, and exactly reverses the original test lines (same accounts/currency/absolute amounts with Debit/Credit sides exchanged). The reversal must pass the same entity, period, authorization, balance, audit, and atomicity gates. If its posting date is in a closed period, it is rejected by the test period gate; reopening/backdating policy is not part of this PoC. Partial adjustments and workflow-specific correction semantics remain outside the slice.

### 32.109.7. Required deterministic evidence pack

A passing run must retain a reproducible manifest containing repository commit, migration revision, PostgreSQL server version, test profile/version, fixture IDs, test command and exact inputs, independent connection identities, transaction/interleaving trace for race tests, failure-injection point, expected and actual durable outcomes, Journal/line IDs, audit/outbox IDs, trial-balance query result, and backup/restore integrity result. Test logs must prove PostgreSQL execution; SQLite or in-memory substitutes cannot satisfy the concurrency gate.

### 32.109.8. Non-goals and production boundary

This fixture does not approve production account codes or account classes, production currency catalogue or precision, tax/VAT, revenue/expense recognition, cash/POS/PSP, AR/AP allocation, GRNI, inventory valuation/COGS, cheque, FX, marketplace settlement, statutory reporting, journal numbering, production schema/API, multi-entity, offline multi-writer posting, or a production deployment topology. Passing the PoC only permits a separate production architecture review.


## 32.110. Journal Core PoC — Executable Harness Bootstrap and Toolchain (2026-11-27)

**Status:** PoC-only implementation bootstrap committed; execution/CI verification pending. This is not production stack approval or a production schema freeze.

### 32.110.1. Reversible PoC toolchain

The isolated harness pins Python 3.13, Django 5.2.19, Psycopg 3.3.9, and PostgreSQL 18.7. Django 5.2.19 is selected as the maintained LTS line for this proof window; PostgreSQL 18.7 is the current supported 18.x minor and is within Psycopg 3's published PostgreSQL compatibility range. PostgreSQL 19.0 was released on 2026-11-19; it is intentionally not the baseline because it is newly released and Psycopg's published compatibility list currently ends at PostgreSQL 18. Reassess this choice before any longer-lived product implementation. This toolchain selection is reversible and does not bind the production product.

### 32.110.2. Repository bootstrap contents

The repository now contains an isolated `poc/` project with:
- pinned PoC-only dependencies and an explicit Python/Django settings module;
- PostgreSQL-only database configuration with required environment variables and no SQLite fallback;
- a disposable PostgreSQL 18.7 Compose service and test-only environment example;
- a pure domain validator for the two-decimal synthetic fixture, explicit debit/credit side, positive exact Decimal amounts, one currency, unique line identities, minimum line count, and exact balance;
- unit tests for balanced/unbalanced, float rejection, zero/negative, excess scale, currency mixing, duplicate identity, and minimum line count;
- a PostgreSQL runtime test requiring server major 18;
- a GitHub Actions workflow that runs Django system checks and tests against PostgreSQL 18.7.

### 32.110.3. Explicit bootstrap limitations

This commit is an executable harness foundation, not Journal persistence or a posting implementation. It contains no Accounting Entity, Period, Account, Recognition Unit, Posting Command, Journal, Journal Line, Audit, or Outbox models; no migrations; no immutable-table triggers; no transaction/posting service; no idempotency/reversal implementation; no two-connection race tests; and no backup/restore proof. The CI workflow has been added but its run must be inspected before any passing claim. No local test execution is claimed by the architecture record.

### 32.110.4. Next implementation gate

First verify the GitHub Actions run and correct any harness defects. Then design the minimal test-only persistence schema and lock order, implement the atomic posting service with independent command-idempotency and recognition-unit uniqueness, and add PostgreSQL migrations/triggers plus two-connection adversarial tests. Do not infer that the test validator alone proves journal integrity.


## 32.111. Journal Core PoC — First CI Attempt and Runner Blocker (2026-11-27)

**Status:** CI execution blocked before any workflow step ran; no source/test pass or failure has been established.

The workflow run for harness commit `63854bcd0c3aeab940e88790739721571f12f168` is recorded at GitHub Actions run `45896132847`. The run failed twice. The job records show `runner_id=0`, empty runner name, no step list, and no downloadable job logs. The first attempt completed in approximately three seconds; the retry also completed in approximately two seconds without starting a step. This is evidence of a runner-allocation/pre-execution failure, not evidence of a Django, dependency, domain-test, or PostgreSQL failure.

**Consequences:**
- No dependency installation is confirmed.
- `manage.py check` did not run.
- Django domain tests did not run.
- PostgreSQL connectivity/version test did not run.
- No code defect can be inferred from this workflow conclusion.
- No passing test or CI status may be claimed.

**Next gate:** Restore/confirm an available GitHub Actions runner for this private repository, or execute the exact documented commands in a controlled local environment with PostgreSQL 18.7. Capture interpreter/package versions, full test output, PostgreSQL version, and exit codes. Only after the harness passes should persistence models and posting transactions be expanded.


## 32.112. PostgreSQL 18 Compose Volume Correction (2026-11-27)

A review against the official PostgreSQL Docker image documentation found that PostgreSQL 18 changed its default `PGDATA` to a version-specific directory and its declared persistent volume target to `/var/lib/postgresql`. The PoC Compose file initially mounted its named volume at the pre-18 path `/var/lib/postgresql/data`, which could leave the intended named volume unused and data in an automatically created anonymous volume. The Compose mount was corrected to `journal-poc-data:/var/lib/postgresql`. This correction affects the local disposable Compose environment; the GitHub Actions service has no explicit data volume and is unaffected. The corrected Compose file has been read back from GitHub. Container startup/persistence has not yet been executed locally and remains unverified.
