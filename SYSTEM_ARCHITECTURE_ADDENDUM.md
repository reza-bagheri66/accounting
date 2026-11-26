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

