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

