# PinMarket Accounting — Product Decisions

This document records the major product and high-level architectural decisions agreed for the PinMarket Accounting project.

## 1. Project Identity and Independence

1. The PinMarket accounting software will be developed as an independent project.
2. Its code will be developed in a separate GitHub repository.
3. The repository name is `accounting`.
4. The repository owner is `reza-bagheri66`.
5. The repository is currently private.
6. Accounting development will initially remain independent from the main PinMarket codebase.
7. After the design is complete and the required integration foundations are ready, the accounting system will be connected to PinMarket.

**Status:** Agreed

## 2. Product Goal and Strategy

1. The goal is to build a real and comprehensive accounting system, not merely a supporting tool for the marketplace.
2. The software must be usable by stores and wholesalers that are not members of the PinMarket marketplace.
3. Using the accounting software must not require marketplace membership.
4. A strategic goal is to attract and retain stores by providing useful free accounting and inventory-management tools.
5. Connection to the PinMarket marketplace will be optional.
6. Once connected, a store should be able to synchronize inventory and receive online marketplace orders.
7. The architecture must support future evolution into professional and enterprise editions.

**Status:** Agreed

## 3. Free Edition and Product Model

1. The initial edition will be free.
2. The free edition must be genuinely useful for the real needs of small and medium-sized businesses.
3. The free edition must not be merely a trial or intentionally crippled version of the product.
4. The product must be designed so professional and enterprise capabilities can be added later.
5. A store's financial and operational data must not be held hostage by a subscription model.
6. Stores should be able to access their own data and export it.

**Status:** Agreed at the product-principle level

## 4. Offline-First Architecture

1. Offline operation is a core project requirement.
2. The architecture must be Offline-First and designed from the beginning for possible loss of internet connectivity.
3. Loss of internet connectivity must not stop essential store operations.
4. Required information and operations must remain available locally while offline.
5. Local data must synchronize with the central system after connectivity is restored.
6. Synchronization must prevent duplicate records, data loss, and inconsistent state.
7. Potential conflicts between offline and online operations must be addressed by the architecture.
8. Financial and inventory integrity must be preserved during offline operation and synchronization.

**Status:** Agreed requirement; technical implementation details are not yet finalized

## 5. Accounting Capability Scope

The software is intended to eventually cover the store's internal day-to-day financial operations, not only sales made through PinMarket.

Target capabilities include:

1. Sales and invoice issuance
2. Purchasing and purchase invoices
3. Customer and supplier management
4. Receipts and payments
5. Cash and bank account management
6. Check management
7. Income and operating-expense recording
8. Payables and receivables
9. Double-entry accounting and general ledger
10. Accounting journal entries
11. Financial reporting
12. Payroll
13. Fixed-asset management
14. Tax-related capabilities
15. Integration with online sales and the PinMarket marketplace

### 5.1 Sales Channel Separation and Reporting

1. The accounting application must allow a store to distinguish physical/in-store sales from sales received through the PinMarket marketplace.
2. Sales channel must be represented as a structured attribute of the sales transaction/invoice, not merely as a report-time label.
3. The initial channel concepts include physical/in-store sales, PinMarket marketplace sales, and other online or external sales channels.
4. The design should allow additional channels to be configured or introduced in the future.
5. The store must be able to view sales totals and reports separately by channel, as well as consolidated totals across channels.
6. Channel-based reporting should be extensible to relevant measures such as returns, discounts, and profitability, subject to the underlying data available for each channel.
7. PinMarket-originated sales should enter accounting through a controlled, traceable integration flow, with duplicate prevention; the store should not need to manually re-enter the same marketplace sale as a separate sale.

**Status:** Agreed product requirement; detailed channel model, reporting definitions, and integration contract remain to be designed

**Status:** Intended capability scope; exact initial-release priorities and boundaries are not yet finalized

## 6. Accounting and Inventory Independence

1. Accounting and inventory management will be two independent systems.
2. Inventory management will not be an internal subsystem that is structurally dependent on accounting.
3. Each system will own and be responsible for its own data.
4. The systems will exchange information through defined interfaces and contracts.
5. Direct modification of tables owned by another system will not be the intended integration mechanism.
6. Both systems must be capable of integrating with the PinMarket marketplace.

**Status:** Agreed at the architectural-principle level

### Product Scope Boundary: Accounting and Inventory

1. The product being designed in this project is an independent accounting product. Its primary scope, architecture sessions, and delivery priorities must remain focused on accounting capabilities.
2. Inventory management is a separate, independently owned system/product. It must not be treated as an internal accounting subsystem or merged into the accounting domain.
3. The accounting product may integrate with an inventory system through explicit, versioned contracts and controlled events/APIs. Integration does not transfer ownership of inventory data or operational workflows to Accounting.
4. Designing an integration boundary, accounting treatment, or event contract for inventory does not mean that the inventory-management product is being absorbed into the accounting product.
5. Detailed inventory architecture and implementation are a separate workstream. Unless explicitly reprioritized, accounting architecture work must not drift into designing the full inventory product; inventory topics should be limited to the interfaces and accounting consequences necessary for the accounting product.
6. The accounting product must remain useful without an inventory integration, including for organizations that do not use this separate inventory system.

**Status:** Explicitly agreed product-scope and architectural boundary

## 7. Roles and Permissions

1. Organizational roles will be separated from specialized permissions.
2. Existing organizational roles such as owner, manager, and employee will be preserved.
3. Specialized roles such as accountant, cashier, purchasing officer, and sales officer may be assigned to existing people.
4. Permissions should be defined at an operational level, such as view, create, edit, approve, and cancel.
5. Using accounting capabilities does not inherently require creating a new organizational membership structure.

**Status:** Agreed at the architectural-principle level; detailed authorization design remains to be defined

## 8. PinMarket Marketplace Integration

1. Accounting and inventory must work independently even without marketplace integration.
2. Marketplace integration will be optional.
3. A store should be able to connect to the marketplace when it chooses.
4. Inventory and marketplace-order data must be exchanged through controlled integration mechanisms.
5. Marketplace sellable inventory should be based on valid inventory information from the store.
6. A store's internal accounting must remain separate from PinMarket's own financial accounting.

**Status:** Agreed at the architectural-principle level

---

## 9. Topics Not Yet Decided

The following topics are intentionally **not** treated as final decisions. They require further architecture and design work.

| Topic | Status |
|---|---|
| Local and central database technology | To be designed |
| Synchronization technology and protocol | To be designed |
| Internal module/service architecture | To be designed |
| Chart of accounts and accounting-code structure | To be designed |
| Accounting–inventory integration mechanism | To be designed |
| Offline inventory conflict handling | To be designed |
| Inventory reservation policy for online orders | To be designed |
| Iranian accounting and tax requirements | Requires investigation |
| Exact scope of the initial free edition | To be defined |
| Professional and enterprise capabilities | To be defined |
| Client/application technology | To be evaluated |
| Detailed sales-channel data model and channel configuration | To be designed |
| Sales-channel reporting calculations and profitability attribution | To be designed |

---

## Document Status

This document records the major decisions agreed so far. It is a living architectural/product document and should be updated when a significant decision is formally agreed.

Decisions that have not been explicitly agreed must not be presented as finalized architecture.

## 10. Architecture Session Status and Decision Governance

Architecture sessions have explored the accounting core, subsidiary ledgers, treasury, sales, purchasing, tax, organization and access management, notifications and workflows, document management, reporting, and integrations.

These explorations do not, by themselves, constitute approval of the detailed designs. No technology choice, detailed data model, accounting policy, Iranian legal interpretation, or module implementation boundary should be inferred as finalized unless explicitly recorded as an agreed decision in this document.

The following product-level principles remain agreed:

1. The accounting product is independent and may be used without PinMarket.
2. Offline-First is a core requirement.
3. Accounting and inventory are independent systems with separately owned data and controlled integration.
4. A business must be able to distinguish in-store sales from PinMarket and other online/external sales.
5. Sales channel is structured transaction data, and channel-separated as well as consolidated reporting is required.
6. PinMarket-originated sales must enter through a traceable integration flow with duplicate prevention.
7. Organizational roles and specialist responsibilities are distinct concepts; detailed authorization rules remain open.

Detailed proposals are maintained in SYSTEM_ARCHITECTURE.md and unresolved questions in OPEN_DECISIONS.md.

**Status:** This section records the status and interpretation of existing agreements; it does not approve the detailed architecture proposals.


---

## 10. Decision Governance and Architecture Documentation

1. Explicitly agreed product requirements and architectural principles belong in this document.
2. Proposals, candidate designs, unresolved alternatives, and research questions must remain in `OPEN_DECISIONS.md` and/or the detailed `SYSTEM_ARCHITECTURE.md` with their provisional status clearly identified.
3. A design discussed in an architecture session is not automatically an approved decision.
4. Detailed implementation architecture may evolve without changing an agreed product requirement, provided the agreed requirement remains satisfied.
5. The product decision record, open-decision backlog, and detailed architecture document serve different purposes and must not be treated as interchangeable.

**Status:** Agreed documentation and governance principle

## 11. Scope Clarification

The capability list in Section 5 is a long-term product scope, not a commitment that every listed module will be included in the first release. Release sequencing, module boundaries, and detailed behavior remain subject to the open-decision and architecture process.

**Status:** Clarification of the existing agreed product scope

---

## 12. PinMarket marketplace boundary and accounting-product separation

1. PinMarket remains the marketplace platform and the primary commercial business. The free, independently useful accounting product is also a strategic way to attract and retain stores in the PinMarket ecosystem.
2. Within PinMarket, the `orders` app owns registration, viewing, management, and tracking of marketplace orders. The `stores` app owns store profiles and information, store settings, and store staff/employee management and their association with the store. These responsibilities must remain distinct: `stores` does not own or manage order lifecycles, and `orders` does not become the owner of store profiles or staff administration. The accounting application is separate from both and must not become a second seller portal or provide marketplace order-management workflows.
3. The accounting application remains a separate accounting workspace. It must remain useful without PinMarket and must not require marketplace membership.
4. PinMarket owns marketplace orders and their operational lifecycle. Accounting owns the store's accounting records and ledger. A marketplace order may produce accounting effects in the store's accounting system, but that does not transfer ownership of the order or its operational workflow to Accounting.
5. Integration between the seller portal/marketplace platform and the accounting product must occur behind the scenes through explicit, versioned contracts and controlled synchronization. Users should not need to manage marketplace orders from the accounting application to obtain the accounting effects of those orders.
6. The accounting product may receive the marketplace-originated order and financial facts required to record and explain the store's PinMarket activity, including relevant commissions, fees, refunds, adjustments, and settlements. The precise event set and accounting treatment remain subject to detailed design.
7. The store's private accounting data—including its general ledger and financial activity unrelated to PinMarket—must not be copied to PinMarket's central platform database by default. PinMarket must not require access to the store's complete accounting ledger to operate the marketplace.
8. Data exchange must respect ownership and least privilege: PinMarket sends marketplace-owned facts needed by the store's accounting system; the accounting product does not expose the store's private books to the marketplace. Any separately justified data sharing must be explicit, scoped, and authorized.
9. The integration service/gateway is a logical boundary and does not imply a mandatory third database, separate deployable service, or specific technology. Deployment and synchronization topology remain open.
10. This decision separates product experience and operational responsibility; it does not finalize local/central database technology, synchronization protocol, event schemas, or exact offline conflict policies.
11. The `accounts` app owns global user identity, user accounts, authentication, and the general sign-in mechanism. The `stores` app owns store-specific staff administration and staff-to-store associations, while relying on `accounts` for the identity and authentication of those people. Store membership does not transfer ownership of global identity or authentication to `stores`.

**Status:** Explicitly agreed product and architectural boundary; detailed integration contracts and technical implementation remain open


## 13. PinMarket's Marketplace Role in Store Sales

1. PinMarket operates as an intermediary marketplace for sales made by participating stores; it is not intended to be the principal/reseller that purchases and resells the store's goods in the ordinary marketplace flow.
2. The store remains the seller for its marketplace-originated goods sales. The sale must therefore be reflected in that store's own accounting records, subject to the applicable recognition conditions and evidence.
3. PinMarket-originated sales and direct sales belong in the same store-owned accounting ledger. Their sales channel/source must remain distinguishable for reporting, reconciliation, and traceability.
4. Marketplace commission and other contractually chargeable marketplace fees must be represented separately from the store's gross sale; they must not silently reduce or replace the store's sales amount.
5. If PinMarket collects customer funds on behalf of a store, the collection must not automatically be treated as PinMarket's revenue. The amount attributable to the store must be tracked as a payable/settlement obligation until properly settled or otherwise adjusted.
6. The accounting product receives marketplace facts through the controlled integration boundary. It does not become the owner of marketplace orders, and PinMarket does not become the owner of the store's private general ledger.
7. This product-level operating model does not by itself settle statutory seller identity, tax invoice issuer, tax recognition, agency wording, custody/escrow characterization, or payment-services obligations under Iranian law and the actual contracts. Those matters require authoritative legal, tax, and contractual validation before implementation.

**Status:** The intermediary marketplace business model and store-as-seller operating principle are explicitly confirmed by the product owner. Detailed accounting policies, contract terms, and statutory/legal characterization remain subject to validation

## 14. One Store Ledger Across Sales Channels

1. A store's direct/in-store sales and sales originating through PinMarket must be recorded in the same store-owned accounting ledger and general ledger.
2. Sales channel is a structured attribute of the relevant sales transaction/accounting source record. At minimum, direct/in-store and PinMarket marketplace channels must be distinguishable.
3. The accounting product must support channel-separated sales reports and consolidated reports across channels.
4. Channel separation is an analytical/reporting dimension; it must not create separate general ledgers, duplicate revenue recognition, or fragment the store's accounting books.
5. Additional sales channels may be supported through an extensible channel model.

**Status:** Explicitly agreed product requirement. Detailed channel taxonomy, report formulas, profitability attribution, and implementation remain to be designed


## 15. B2B Wholesale Marketplace Commercial Rules

For PinMarket-mediated wholesale transactions between a wholesaler and a store/business buyer, the product owner has explicitly confirmed these commercial rules:

1. The wholesaler is the party responsible for paying PinMarket's transaction commission.
2. The transaction commission is based on goods actually delivered, rather than merely ordered or accepted goods.
3. The buyer's transaction funds are collected through PinMarket, which then operates the contractual settlement flow to the wholesaler.

These rules establish the initial B2B marketplace commercial model. They do not make PinMarket the seller/principal or transfer ownership of the goods to the platform. They also do not, by themselves, determine statutory seller identity, legal custody/payment-services characterization, the legal debtor before/after collection, tax invoice issuer, commission tax treatment, exact commission base calculations, or journal entries. Those matters require contractual and authoritative legal/tax validation.

The detailed definition and evidence of delivery, partial deliveries, returns, cancellations, commission adjustments, settlement timing, reserves, and payout failure handling remain open for architecture and contract design.

**Status:** The three commercial rules above are explicitly confirmed by the product owner. Legal, tax, accounting-policy, and operational implementation details remain open.


## 16. Platform-Scoped Accounting Records for PinMarket Transactions

1. PinMarket's own accounting system must record the financial and documentary facts of transactions conducted through the PinMarket platform, including marketplace sales between stores and end customers, wholesale sales between wholesalers and stores, and wholesale transactions between wholesalers where the transaction is conducted through PinMarket.
2. The platform's accounting records must support traceability from marketplace order and transaction to relevant seller-issued/buyer-received documents, delivery facts, collections, platform fees/commissions, refunds/adjustments, settlement statements, and payouts, as applicable.
3. Transactions conducted entirely outside PinMarket must remain only in the relevant businesses' own accounting records; they must not be imported into PinMarket's accounting records merely because the parties are PinMarket members.
4. Recording a platform-mediated transaction in PinMarket's books does not make PinMarket the seller/principal, does not make the seller's gross sale platform revenue, and does not authorize copying the seller's or buyer's complete private ledger into PinMarket.
5. PinMarket's accounting records must distinguish its own income and expenses from amounts collected, held, payable, receivable, clearing, or otherwise administered on behalf of transaction parties. The legal and accounting classification of each balance remains subject to contract and applicable law.
6. The seller remains responsible for its own sales document and accounting records in the ordinary intermediary model. PinMarket may retain the authorized document data/reference needed for platform accounting, compliance, dispute handling, and reconciliation; the statutory issuer and required document form must be validated separately.

**Status:** Explicitly agreed platform product requirement: PinMarket records platform-mediated transactions in its own accounting records, while off-platform transactions remain outside PinMarket accounting. Exact record/document scope, legal issuer, retention, privacy, recognition, and journal treatment remain open.
 
## 17. One Accounting Product for Stores and Wholesalers

1. The same PinMarket Accounting product must be usable by both retail stores and wholesalers; wholesaler use must not require a separate accounting product.
2. Differences between retail and wholesale workflows should be addressed through business capabilities and configuration around the shared accounting foundation, rather than by creating unrelated accounting cores solely because the business has a different commercial profile.
3. This product requirement does not mean that separate legal entities or independently accountable business units share one general ledger. Each accounting entity must retain its own books and financial records.
4. The detailed business-profile taxonomy, capability bundles, multi-activity organization model, branch accounting, and release priorities remain subject to architecture design and are not finalized by this decision.

**Status:** The shared-product requirement for retail stores and wholesalers is confirmed. Detailed profile taxonomy, capability design, accounting-entity structure, and release scope remain open.


## 18. Independent Party Management and Receivables & Payables Boundaries

The product owner has approved the following logical domain boundaries for the standalone accounting product:

1. **Party Management** is a distinct business capability responsible for canonical identity and shared master data for business counterparties (people and organizations) used by the accounting product. It must support parties that have no PinMarket account or marketplace membership.
2. **Party identity is distinct from a party's role and financial relationship.** Customer, supplier, employee, owner, platform, PSP, and other roles are explicit contextual relationships; they must not create duplicate global identities merely because the same party acts in several capacities.
3. **Receivables & Payables (AR/AP)** is an independent logical bounded context and the authoritative owner of organization-scoped financial open items and their lifecycle: receivables, payables, advances, deposits, unapplied balances, due/aging information, allocation/unallocation, and open-item reconciliation.
4. Sales and Purchasing retain ownership of their commercial source documents and publish eligible, traceable facts to AR/AP. Treasury retains ownership of receipts, payments, execution evidence, and confirmed money movements. Accounting Core retains ownership of accounting policy, journal posting, and the general ledger.
5. AR/AP references Party identities; it does not own canonical identity. It owns financial relationships and open-item records scoped to the relevant Organization/Accounting Entity and other approved dimensions.
6. The initial architecture is a **modular monolith with logical bounded-context separation**. This decision does not approve a separate deployable service, database, Django app, or independent release topology. Those choices require later technical validation.
7. The accounting product and these capabilities must remain independently usable without PinMarket membership or connectivity. PinMarket integration may reference authorized Party identifiers and marketplace transaction facts through versioned contracts; it must not become the master owner of the accounting product's private counterparty or open-item data.

**Status:** Explicitly approved product and logical architecture decision (2026-11-25), under delegated high-sensitivity decision authority. Physical deployment, internal app/module layout, detailed Party attributes and merge rules, accounting-entity scoping, open-item recognition triggers, accounting policy, legal/tax treatment, and first-release scope remain open unless separately approved.

## 19. PinMarket Organization Governance for the Product Ecosystem

1. The PinMarket organization, understood as the accountable organization/project authority for the PinMarket ecosystem (not the marketplace application itself), is the governance owner of the ecosystem-wide identifier namespace and the authoritative contract/registry governance framework.
2. This governance ownership covers the authority to define namespace policy and to establish the registry and release-governance model for official ecosystem contracts and identifiers. The exact accountable people/roles, approval workflow, legal-entity mapping, and operational registry custody remain subject to the related F1 decisions and must be specified before authoritative releases.
3. Accounting, Inventory, Marketplace, Logistics, and future ecosystem products remain independently owned products/bounded contexts. Central namespace governance does not merge their domains, transfer their business-data ownership, or require a shared runtime, database, deployment, or repository.
4. The Accounting product must remain independently usable, including offline and by businesses with no PinMarket marketplace membership. Namespace/registry governance must not create a runtime dependency on the marketplace or require private accounting data to be copied to PinMarket.
5. The namespace authority must be durable and portable: identifiers already issued must remain resolvable across repository, hosting, domain, infrastructure, organizational-structure, or product changes. Any transfer of governance authority must be explicit, authenticated, auditable, and preserve historical resolution.
6. This decision approves the organizational governance direction only. It does not select a concrete URI/domain, claim that an existing URN is registered, approve producer uniqueness or identity lifecycle, assign individual registry roles, or freeze schemas, canonical encodings, or release procedures.

**Status:** Explicitly approved direction for F1-01 (2026-11-26). Concrete namespace/URI, legal ownership evidence, named role assignments, registry operations, producer identity, and remaining F1 decisions remain open.

## 20. Registry Ownership and Official Release Governance

1. The PinMarket organization is the accountable owner of the ecosystem-wide official contract/identifier Registry and retains ultimate responsibility for its integrity, continuity, and authoritative publication.
2. Registry maintenance and official release approval are distinct responsibilities. A Registry Maintainer may curate records, prepare changes, preserve history, and operate publication tooling, but maintenance access alone does not authorize an official release.
3. An official release requires a recorded approval by an authorized Release Approver after the required review evidence is available. The approval and release record must be attributable, auditable, and bound to the exact immutable release artifact.
4. Independent review is required before official release. The exact review depth, permitted role combinations, separation-of-duty exceptions, and assurance consequences remain subject to F1-06 and the relevant release-risk policy; this decision does not require four different people or four separate organizations.
5. Published releases are immutable. Corrections and changes are issued as new releases, preserving prior artifacts and their historical resolution.
6. Operational roles attach to accountable roles/mandates rather than named individuals, so continuity survives personnel changes. Named people, staffing, emergency succession, technical controls, signing methods, and publication tooling remain to be specified before authoritative releases.
7. This decision establishes the governance model only. It does not freeze the registry lifecycle, compatibility policy, schema format, canonical encoding, cryptographic algorithm, release automation, or implementation.

**Status:** Explicitly approved F1-02 governance direction (2026-11-26). F1-06 role-collision principles are approved in §24; named mandates, operational enforcement, Registry lifecycle (F1-07), compatibility authority (F1-09), and operational release procedure remain open.

## 21. Producer Identity — Stable Identity per Independent Writer (F1-03; Partially Approved)

**Owner disposition (2026-11-26):** The owner approved the foundational rule that every independently writable Accounting installation/replica has its own stable, non-recycled producer identity. An installation identity must not be silently shared by simultaneously writable clones or restores. A copied/restored instance must resolve ownership of the prior identity before it can resume producing under that identity; where exclusive continuity cannot be established, it must be assigned a new producer identity and preserve an explicit lineage link to its predecessor.

This approval establishes the identity boundary and the no-ambiguous-concurrent-reuse invariant only. It does **not** approve:
- a claim of mathematically guaranteed global uniqueness from random identifier generation alone;
- a specific identifier format, bit length, generator, registration service, or namespace URI;
- a complete clone/restore detection mechanism, particularly while devices are offline;
- producer authentication, attestation, signing keys, device binding, or trust level;
- global sequence allocation, ordering, idempotency-key scope, or exactly-once execution;
- producer retirement, revocation, rotation, transfer, recovery, or merge procedures in full;
- any wire schema, canonical encoding, registry release, or implementation.

A producer identity identifies an independent writer, not a human, store, legal entity, machine hardware fingerprint, process, or database file. Several processes sharing one coordinated local database may use the same producer identity; independent writable replicas must not.

**Status:** F1-03 partially approved at the foundational identity/invariant level. Detailed lifecycle, uniqueness assurance, clone/restore protocol, and trust controls remain open and require further design.

## 22. Identity-Class Separation and Non-Collision Rules (F1-04)

**Owner disposition (2026-11-26): Approved.** The owner approves the semantic separation of the identity classes and the non-collision rules defined in SYSTEM_ARCHITECTURE.md §32.86.

The approved classes are Contract, Schema, Profile, Registry Release, Producer, Run, Command, Attempt, Idempotency Key, Outcome, Effect, Artifact, and Publication. Lineage is modeled primarily as typed relationships between identified objects, not as a mandatory independent identity class. Correlation ID is optional tracing/grouping metadata, not an identity or proof of causation.

The approved invariants include:
1. Identity classes are not interchangeable, even if their identifiers share the same textual representation.
2. Every uniqueness claim must state its scope and enforcing authority; unqualified global uniqueness claims are prohibited.
3. A logical Command ID remains stable across retries/redelivery; each execution Attempt has a distinct Attempt ID.
4. Attempt, transport acknowledgement, and Outcome do not independently prove the existence or absence of an external Effect.
5. One command may produce zero, one, or multiple Effects; partial and compensating effects are separately identifiable and explicitly linked to their causes.
6. Idempotency Keys are interpreted only within declared scope, operation semantics, fingerprint, and retention policy.
7. Artifact identity, content digest, and Publication identity remain distinct; one artifact may be referenced by multiple publications.
8. Historical verification resolves exact immutable Contract/Schema/Profile/Registry Release revisions.
9. Lineage uses typed relationships with exact endpoints; correlation, timestamps, clocks, and local counters do not substitute for identity, causality, ordering, or effect evidence.

This approval does **not** select UUID/ULID, identifier syntax, bit length, encoding, generation algorithm, global uniqueness mechanism, producer trust or clone/restore protocol, concrete idempotency scope/expiry/retry policy, state vocabularies, sequence/timestamp/retention rules, canonical encoding, hashes, signatures, wire schemas, journal posting, tax, statutory treatment, or implementation.

**Status:** F1-04 approved at semantic identity-class and non-collision-invariant level (2026-11-26). Technical constructions and dependent F1/F2/F3 decisions remain open.

## 23. Correlation, Trace, and Causation Boundaries (F1-05)

**Owner disposition (2026-11-26): Approved.** The owner approves the semantic separation and boundaries in SYSTEM_ARCHITECTURE.md §32.87.

The approved concepts are:
- **Correlation ID:** optional business/operational grouping metadata.
- **Trace ID:** identifier for an observability trace; it is not a durable business identity.
- **Span/Activity ID:** identifier for one activity/span within a trace.
- **Causation reference:** an explicit typed reference to the exact cause object/event/command/effect.

Approved rules:
1. Correlation is optional by default unless a versioned operation/profile explicitly requires it.
2. Correlation and trace metadata do not substitute for Producer, Run, Command, Attempt, Outcome, Effect, Artifact, Publication, or Idempotency Key identities.
3. Shared correlation does not prove causation; causation requires an explicit typed, resolvable reference.
4. Correlation, trace IDs, timestamps, lexical sorting, and arrival order do not independently establish ordering.
5. Correlation is not a deduplication/idempotency key and grants no authorization, ownership, or trust.
6. Correlation issuer/scope must be understood where values are compared; no global uniqueness is implied.
7. Propagated correlation is untrusted metadata and must not overwrite stronger local identity or causation facts.
8. Correlation/trace values should be opaque and must not encode PII, account/payment details, credentials, or bearer tokens.
9. Missing or malformed correlation does not invalidate otherwise complete financial evidence unless the exact applicable versioned profile explicitly requires it and defines the failure disposition.
10. Multiple business contexts require explicit multiple typed links rather than ambiguous overloading of one scalar correlation field.

This approval does **not** select field names, wire/schema shape, identifier syntax or generation, uniqueness guarantees, trace vendor/protocol/sampling, propagation headers, causal relation vocabulary, sequence/event-time policy, retention/access/redaction implementation, idempotency/retry rules, canonical encoding, signatures, or implementation.

**Status:** F1-05 approved at semantic boundary and non-authority level (2026-11-26). Technical representation, observability protocol, causal vocabulary, and operational controls remain open.

## 24. Role Independence and Constrained Assurance for Registry Releases (F1-06)

**Owner disposition (2026-11-26): Approved — Option A with four additional constraints.** The owner approves the F1-06 role-collision and assurance model in SYSTEM_ARCHITECTURE.md §32.88, including Tier C only under the following restrictions:

1. Tier C is limited to editorial-only, non-normative, non-breaking changes that do not alter the meaning or behavior of any contract, schema, profile, policy, or release.
2. Tier C must not be used for any change affecting security, identity, trust, cryptography/evidence assurance, financial meaning, canonicalization, compatibility guarantees, or governance/release authority.
3. The person acting as both Independent Reviewer and Release Approver must be independent of the Author and of every person who materially authored, edited, curated, controlled, or supplied the candidate or its material evidence. The role collision and reduced assurance must be explicitly recorded.
4. If there is any reasonable ambiguity about whether a change has semantic, normative, compatibility, security, identity, trust, financial, or governance impact, it is ineligible for Tier C and must follow the applicable higher-assurance path with separate reviewer and approver.

Approved role rules:
- Author + Registry Maintainer is permitted with disclosure, provided the combined acts do not undermine another required independence condition.
- Author + Independent Reviewer and Author + Release Approver are prohibited for the same candidate/change.
- Reviewer + Approver are distinct persons for Tier R and Tier H. They may be the same person only in qualifying Tier C cases under all four constraints above.
- Tier H requires three distinct persons for Author, Independent Reviewer, and Release Approver, with independent challenge evidence and any separately required second approval.
- Independence is determined from actual contribution and control of the candidate/evidence, not job title. Material changes after review invalidate the affected review/approval and require review of the new immutable candidate.
- If the required independence cannot be established, the candidate remains draft/deferred and must not be represented as an officially approved release.

This approval settles the semantic role-collision principles, Tier C boundary, assurance downgrade, and no-independence disposition. It does **not** appoint named people, establish legal mandates, define identity proofing/signatures/key custody, finalize risk taxonomy beyond these boundaries, approve detailed emergency runbooks, freeze Registry lifecycle (F1-07) or compatibility authority (F1-09), or authorize a production Registry, publication workflow, schema, or implementation.

**Status:** F1-06 approved at governance-policy level (2026-11-26); operational enforcement, named mandates, risk classification mechanics, lifecycle and implementation remain open.


## 25. Official Registry Release Lifecycle (F1-07)

**Owner disposition (2026-11-26): Approved — eight lifecycle principles.** The owner approves the F1-07 lifecycle model documented in SYSTEM_ARCHITECTURE.md §32.89 and OPEN_DECISIONS.md §91, with the following binding semantic decisions:

1. Candidate revisions and Official Registry Releases are distinct lifecycle objects with separate state machines. Candidate dispositions include Draft, InReview, ChangesRequested, Approved, Rejected, and Deferred/Held; an Official Release follows Active, Deprecated, and Retired.
2. Approval is bound to the exact candidate digest. Approval, immutable release creation/publication, and activation are distinct events; approval alone does not create or activate a release.
3. Multiple immutable releases of one contract family may be Active concurrently where the applicable compatibility and consumer policy permits. No floating `latest` reference is authoritative.
4. Rejection is terminal for that exact candidate revision. A materially revised proposal requires a new linked candidate revision; material changes invalidate review/approval for the changed content.
5. Deprecation and retirement restrict future adoption/selection but do not delete, mutate, or destroy exact historical resolution of the release and its evidence.
6. Emergency suspension/compromise is an orthogonal protective disposition, not a normal lifecycle state. It may restrict use while preserving the release's normal lifecycle and history; it cannot authorize a new release.
7. A precautionary restriction may be cleared only after documented independent review concludes the suspicion was unfounded or adequately contained. Confirmed compromise of integrity, authenticity, or trustworthiness is permanent for that exact release. Replacement requires a new release identity and the applicable governance path, with typed lineage to the compromised release.
8. Every emergency action requires retrospective independent review. The deadline and detailed operational runbook are deferred to subsequent governance work.

This approval is semantic and governance-level. It does not approve F1-08 exact historical-resolution mechanics, F1-09 compatibility authority, detailed transition evidence schemas, staffing/mandates, identity proofing, signatures/key custody, emergency deadlines/runbooks, Registry implementation, publication workflow, schema, storage/API, or production deployment. Those remain separately scoped work.

**Status:** F1-07 approved at lifecycle-semantic level (2026-11-26); F1-08 and F1-09 remain separate owner decisions.


## 26. Exact Historical Resolution of Immutable Registry Releases (F1-08)

**Owner disposition (2026-11-26): Approved — eight semantic principles.** The owner delegates this high-sensitivity architecture disposition to the architecture lead, who approves the F1-08 model in SYSTEM_ARCHITECTURE.md §32.90 and OPEN_DECISIONS.md §92 as follows:

1. An authoritative historical reference identifies one exact typed immutable Registry Release; family names, ranges, aliases, mutable URLs, branches, channels, and floating `latest` are not authoritative historical references.
2. Exact resolution verifies the artifact against an integrity binding, proposed as a content digest; algorithm, canonical encoding, and wire format remain open.
3. Historical resolution is separate from prospective selection. A newly selected release is pinned to its exact identity before the operation becomes authoritative.
4. Deprecated and Retired releases remain resolvable for historical interpretation. Successor lineage never causes automatic substitution.
5. Missing, ambiguous, unavailable, unsupported, integrity-failing, and trust-restricted outcomes remain distinguishable; no silent fallback is permitted.
6. Offline exact resolution is permitted only from a locally available artifact whose exact identity and integrity can be verified. Otherwise the exact reference is preserved and processing is deferred or fails closed.
7. Artifact identity/integrity, trust/protective status, and permission to use are distinct determinations.
8. Business records and derived evidence retain the exact release reference required for historical interpretation; Registry ownership does not extend to those business records.

This approval is semantic and architectural. It does not approve identifier/URI encoding, digest algorithm, canonicalization, signatures, schema, API, database, resolver/cache implementation, compatibility authority (F1-09), trust levels/offline risk policy (F5), publication/replication/recovery (F6), retention/deletion/privacy (F7), or production behavior.

**Status:** F1-08 approved at semantic level (2026-11-26); F1-09 remains separate.


## 27. Compatibility Classification and Authority (F1-09)

**Delegated architecture disposition (2026-11-26): Approved — semantic baseline.** Under the user's explicit delegation of high-sensitivity architecture decisions, the architecture lead approves the F1-09 baseline in SYSTEM_ARCHITECTURE.md §32.91 and OPEN_DECISIONS.md §93:

1. Compatibility is a scoped relation between exact release identities and declared consumer profile, direction, operation surface, and assumptions; it is not a global release/version label.
2. Backward and forward compatibility are independently assessed; bidirectional compatibility requires evidence for both.
3. Structural, behavioral, semantic, security/trust, financial, and operational dimensions are considered; structural acceptance alone is insufficient.
4. Editorial-only, compatible-within-scope, conditionally compatible, breaking/incompatible, and unknown/unassessed are distinct outcomes. Unknown is never compatible.
5. Producers may propose but cannot self-authorize authoritative compatibility claims; independent review/approval under F1-06 is required proportionate to affected risk.
6. Assessments bind exact release identities/digests, consumer profile/scope, assumptions, evidence and rationale. Material changes require reassessment.
7. Prospective selection requires an eligible exact Active release, applicable compatibility evidence, satisfied conditions, and separate lifecycle/trust authorization. No silent fallback, transformation, or substitution.
8. Compatibility is directional and non-transitive. Breaking changes require a new release identity and governed migration without mutating predecessor history.

This is a semantic baseline only. It does not approve detailed risk-tier procedures, named mandates, assessment schema/enums, evidence formats/test harness, semver policy, automated selection, transformation contracts, runtime enforcement, legal/statutory certification, or implementation. Financial and tax semantics remain separately governed.

**Status:** F1-09 approved at semantic-baseline level (2026-11-26); implementation and detailed operational controls remain open.


## 28. Accounting Core Journal Posting — Cross-Cutting Architecture Baseline (2026-11-26)

**Delegated high-sensitivity architecture disposition: Approved — bounded-context and journal-control principles only.** The architecture lead approves the eight cross-cutting principles in SYSTEM_ARCHITECTURE.md §32.92 and OPEN_DECISIONS.md §94:

1. Source ownership remains bounded across Sales/Purchasing, Inventory, Treasury, AR/AP, Accounting Core, and PinMarket; no external domain writes journal tables.
2. Economic recognition, operational status, money movement, settlement, allocation, and GL posting are distinct facts.
3. Accounting Core is the final GL recognition/posting authority; AR/AP operational open-item acceptance is an independent gate.
4. Recognition obligation identity is distinct from source event, attempt, idempotency key, Accounting Event, and Journal ID; duplicate active effects for one obligation/unit/purpose are prohibited, while legitimate partial recognition/corrections require explicit units and lineage.
5. Posting is atomic; posted journals are immutable; corrections use linked reversal/adjustment effects.
6. Posting outcomes are durable and explicit; retries preserve identity and materially changed economic input requires a new linked identity/revision.
7. Effective/occurred, confirmed, received/recorded, value, and posting dates remain distinct; closed-period behavior requires explicit policy.
8. Posting provenance pins exact source revision, recognition obligation/unit, policy/mapping revisions, evidence, authority, and correction lineage.

**Approval boundary:** This does not approve event-specific recognition timing, account codes/mappings, debit/credit templates, chart hierarchy, tax/e-invoice, FX, GRNI, advances, cheque/payment discharge, PSP/marketplace legal classification, composite-versus-linked defaults, schemas, APIs, database design, or implementation. Those remain separate workflow and jurisdiction decisions.

**Status:** Cross-cutting Accounting Core architecture baseline approved (2026-11-26); detailed posting policies remain open.


## 29. Recognition Obligation Identity and Dual-Consumer Convergence (2026-11-26)

**Delegated high-sensitivity architecture disposition: Approved — semantic baseline.** The architecture lead approves the identity and convergence rules in SYSTEM_ARCHITECTURE.md §32.93 and OPEN_DECISIONS.md §95:

1. Source Identity, Recognition Obligation ID, Recognition Unit ID, Source Event ID, Command/Attempt ID, Accounting Event ID, Journal/Journal Line ID, AR/AP Open Item ID, and correlation/causation references are distinct and non-substitutable.
2. Recognition Obligation is scoped by Accounting Entity, Source Identity, and controlled purpose; Accounting Core owns its identity and purpose taxonomy.
3. Producers supply stable source-unit business keys where available; Accounting Core binds them to Recognition Unit identity. Identity must not be derived from mutable descriptions, amount, timestamp, array position, or UI state.
4. One original recognition effect per unit/purpose is allowed; later partial/correction/reversal/adjustment effects require explicit identities and lineage.
5. Source revision ordering is monotonic or uses an equivalently verifiable supersession protocol; missing/ambiguous predecessors defer or quarantine absent a verifiable authoritative snapshot.
6. Duplicate event identity with identical verified content returns prior outcome; same identity with changed content is an integrity/security conflict.
7. AR/AP operational acceptance and Accounting Core GL recognition are independent consumers/gates; either may proceed first. Later Open Item correlation does not create another recognition obligation or journal.
8. Accounting Core atomically commits command/source-unit binding, decision, journal if any, audit, and outbox. Delivery is at-least-once with idempotent inbox processing; no transport exactly-once claim.
9. Policy changes do not silently mutate obligation identity or repost history; re-evaluation is explicit, authorized, versioned, and audited.

**Boundary:** This approval does not finalize Accounting Entity modeling, producer identity syntax, purpose-code values, partial-recognition policy per workflow, correction vocabulary, schemas, DB constraints/locking/isolation, outbox/inbox implementation, retention/privacy, or event-specific accounting policy.

**Status:** Semantic identity/convergence baseline approved (2026-11-26); implementation and workflow-specific accounting decisions remain open.


## 30. Canonical Recognition Source and Multi-Route Convergence (2026-11-26)

**Delegated high-sensitivity architecture disposition: Approved — semantic clarification.** Every Recognition Obligation has exactly one canonical authoritative source identity for its original economic fact. Other routes, adapters, upstream records, manual workflows, webhooks, and replays that describe the same fact are linked provenance/evidence references, not independent recognition sources. They must resolve or register against the same canonical obligation before posting. A route unable to prove the canonical link is deferred/quarantined and cannot create a parallel obligation. Manual journals cannot bypass a known source obligation by using a different command/UI identity; a genuinely independent adjustment must declare its distinct purpose and relationship to the original effect.

A source aggregate's revision order must be assigned by one authoritative revision allocator or an explicit fork/conflict/supersession protocol. Independent offline devices cannot create globally authoritative order from local timestamps or counters alone.

**Boundary:** This does not define the exact canonical-link schema, revision protocol, producer identity mechanism, database constraints, or implementation. See SYSTEM_ARCHITECTURE.md §32.94 and OPEN_DECISIONS.md §96.


## 31. Sales, Customer Receipt, and Return Recognition-Unit Boundaries (2026-11-26)

**Delegated high-sensitivity architecture disposition: Approved — semantic workflow boundaries only.** The architecture lead approves the separation and source-unit rules in SYSTEM_ARCHITECTURE_ADDENDUM.md §32.96 and OPEN_DECISIONS.md §98:

1. Store Sales is the canonical source for store-side sales, including PinMarket-originated sales; PinMarket order/fulfillment identifiers remain linked upstream evidence and do not create a second seller-side recognition source.
2. Sales recognition units may be whole-document, line, fulfillment portion, or installment only when policy and source contracts explicitly support that granularity; UI/event splitting alone creates no new unit.
3. Each Treasury tender component is independently identified and confirmed; partial tender success cannot mark the whole receipt/sale paid.
4. Customer receipts before an eligible sale/open item are not automatically revenue; advance/deposit/unapplied treatment remains policy-dependent.
5. Authorization, capture, provider settlement, payout, bank credit, fee, withholding, reserve, refund, and chargeback remain distinct facts/units.
6. Sales credit note, physical return, Treasury refund, provider chargeback, and GL reversal/adjustment remain separate linked effects.
7. Inventory owns valuation/issue facts; Sales cannot create COGS or stock effects.
8. Composite posting is allowed only when every included source/unit independently passes its policy/evidence gate; later events post as linked effects and cannot duplicate a unit.
9. Tax components may be carried as source facts, but tax point, VAT/e-invoice, legal validity, and statutory treatment require jurisdiction-specific policy and research.

**Boundary:** No revenue recognition trigger, tax treatment, account mapping, debtor/claim holder, provider evidence hierarchy, fee/reserve/withholding/FX policy, COGS valuation method, or first-release scope is approved.


## 32. Purchasing, GRNI, Supplier Advance, and Payment Source Boundaries (2026-11-26)

**Delegated high-sensitivity architecture disposition: Approved — semantic source/identity boundaries only.** The architecture lead approves the ownership and identity rules in SYSTEM_ARCHITECTURE_ADDENDUM.md §32.97 and OPEN_DECISIONS.md §99:

1. Purchasing owns commercial purchase documents and supplier claims; Inventory owns physical receipt, condition, movement, and valuation facts; service owners supply service acceptance; AR/AP owns operational supplier open items/advances/allocations; Treasury owns payment execution and confirmed movements; Accounting Core owns GL recognition and journals.
2. Goods receipt, supplier invoice, purchase order, service acceptance, payment instruction, confirmed payment, allocation, and journal are distinct facts.
3. GRNI, where policy requires it, uses a canonical accepted receipt/acceptance source and stable units; later invoice matching must not duplicate the original economic recognition. GRNI necessity, timing, measurement, reversal, and account remain open.
4. Invoice-before-receipt may be held, advance/prepayment, deposit, or another policy disposition; no automatic expense/payable/inventory posting is inferred.
5. Supplier advance requires separate agreement/authorization and confirmed Treasury movement; it is not automatically expense or inventory.
6. Cheque lifecycle, bank transfer legs, creditor discharge, payment allocation, and GL effect remain separate; legal discharge evidence requires current authoritative research.
7. Returns, supplier credits, physical goods return, refunds, bank recovery, and GL corrections are separate linked effects.
8. Partial/many-to-many allocations require stable units, cumulative bounds, and explicit matching/FX policy.

**Boundary:** No GRNI policy, recognition trigger/measurement, journal template, account mapping, supplier advance classification, cheque/Sayad rule, bank-finality rule, tax/FX treatment, or first-release scope is approved.


## 33. POS/PSP and Marketplace Settlement Boundaries (2026-11-26)

**Delegated high-sensitivity architecture disposition: Approved — semantic integration and ownership boundaries only.** The architecture lead approves the rules in SYSTEM_ARCHITECTURE_ADDENDUM.md §32.98 and OPEN_DECISIONS.md §100:

1. Provider adapters normalize provider-specific evidence into a versioned provider-neutral contract while preserving raw evidence, provider/account scope, capability profile, identities, timestamps, authentication result, and unknown states.
2. Provider capabilities are explicit, account/contract-scoped and evidence-backed; they are not inferred from names or UI behavior.
3. Authorization, capture, provider clearing, settlement batch/line, fee/deduction/reserve/refund/chargeback, payout, bank movement, seller allocation, and GL posting are distinct identities/facts.
4. Store Sales remains canonical for seller-side sales; PinMarket owns marketplace order lifecycle and its own platform records; seller GL remains private and owned by seller Accounting Core.
5. Gross sales are not silently netted into payout. Commission, fees, refunds, chargebacks, reserves, withholding, FX, and other adjustments remain separately identified.
6. Master merchant account or platform payout does not establish principal/agent, merchant-of-record, custody, debtor, or seller-discharge legal status.
7. Seller-level attribution and multi-seller allocation must remain traceable through line-level source identities and deterministic shared-cost/discount/tax/rounding rules.
8. Refund, chargeback, dispute, reserve, recovery, and negative balance are distinct and require evidence and contractual responsibility.
9. Reconciliation preserves source, capture, settlement, payout, bank, seller subledger, and GL layers.
10. Webhook security, privacy minimization, prohibited card-data controls, and unknown-outcome reconciliation are mandatory architecture concerns.

**Boundary:** No legal role/custody/discharge conclusion, provider API, capability implementation, journal template, tax/fee/withholding/FX rule, bank-finality policy, PCI certification, or MVP channel scope is approved.


## 34. Standalone Accounting V1 — Independent Practical First Release (2026-11-26)

**Delegated high-sensitivity product/architecture disposition: Approved — target capability boundary.** The architecture lead approves the standalone V1 target in SYSTEM_ARCHITECTURE_ADDENDUM.md §32.99 and OPEN_DECISIONS.md §101:

1. Core Accounting is intended to be free and independently usable without PinMarket membership, connectivity, or marketplace data.
2. V1 must support practical daily bookkeeping for small/medium retail and wholesale businesses, not merely a demo general ledger.
3. Required capabilities include organization/access, accounting foundation/opening balances, manual-first sales/purchases, AR/AP, Treasury, core reports, traceable Inventory valuation handoff, offline-first operation, data protection/backup/restore, and optional versioned integration.
4. Manual-first bank/provider evidence is acceptable when verified, authorized, auditable, and reconciled; live bank/PSP APIs are not prerequisites.
5. Inventory remains a separate domain/product; Accounting consumes valuation/stock-cost facts and does not own physical stock or invent COGS.
6. PinMarket integration is optional; seller private GL is not shared with the marketplace.
7. Payroll, fixed assets, manufacturing, advanced enterprise workflows, complex FX, live bank/PSP automation, advanced chargeback/reserve/payout orchestration, and automated statutory filing are deferred unless separately promoted and validated.
8. Release acceptance requires end-to-end reconciliation, duplicate/concurrency/retry/correction/period-close tests, offline conflict tests, tested backup/restore, tenant/security/audit controls, and a real pilot operating period.
9. Statutory tax/e-invoice claims are permitted only for requirements verified against current authoritative Iranian sources and validated in implementation; otherwise excluded from compliance claims.

**Boundary:** This approves the target capability and release-quality gates, not detailed Accounting Entity model, chart, recognition policies, account mappings, tax/legal interpretation, APIs, database, deployment, or implementation.


## 35. Standalone V1 Retail and Wholesale Acceptance Baseline (2026-11-26)

**Delegated high-sensitivity product disposition: Approved — acceptance scenarios and evidence requirements.** The architecture lead approves the retail and wholesale pilot scenarios and cross-cutting resilience/security gates in SYSTEM_ARCHITECTURE_ADDENDUM.md §32.100 and OPEN_DECISIONS.md §102. A V1 pilot must prove end-to-end source-to-AR/AP/Treasury/Inventory-handoff/GL reconciliation, duplicate/concurrency/offline/recovery behavior, security, backup/restore, and audit. A balanced-journal-only demonstration is not sufficient. No pilot execution, statutory compliance, or implementation readiness is implied by this approval.


## 36. Organization, Accounting Entity, and Branch — V1 Boundary (2026-11-26)

**Delegated high-sensitivity architecture disposition: Approved — logical ownership and V1 scope only.** The architecture lead approves SYSTEM_ARCHITECTURE_ADDENDUM.md §32.101 and OPEN_DECISIONS.md §103:

1. Organization is an administrative/workspace container, not automatically a legal person, taxpayer, or accounting book.
2. Legal Person/Business Owner is distinct from Organization and Accounting Entity.
3. Accounting Entity owns one set of books; every journal, period, recognition obligation, and GL report is scoped to exactly one Accounting Entity.
4. Branch is an operational/analytical dimension sharing the Accounting Entity ledger by default; a separate ledger is required only where legal/accounting requirements establish a separate Accounting Entity.
5. Warehouse, location, channel, and cost center remain distinct dimensions.
6. V1 supports one active Accounting Entity per workspace with optional multiple branches. Multi-entity administration, consolidation, inter-entity balances, eliminations, and shared-service accounting are deferred. Multiple legal entities may use separate workspaces in V1.
7. Organization membership alone does not grant book access; explicit Accounting Entity/Branch grants are required.
8. Branch totals reconcile to entity totals; cross-entity activity is explicit and cannot be created by moving historical journals.
9. Legal identity/tax identity/entity mapping changes preserve historical records and require evidenced, versioned transitions.

**Boundary:** No Iranian legal-form eligibility, branch statutory-books rule, tax identity, invoice issuer/numbering, statutory reporting, or consolidation treatment is decided. These require authoritative current research.


## 37. Shared Sales/Purchasing Document Backbone and Offline Numbering (2026-11-26)

**Delegated high-sensitivity architecture disposition: Approved — logical document architecture.** The architecture lead approves SYSTEM_ARCHITECTURE_ADDENDUM.md §32.102 and OPEN_DECISIONS.md §104: shared document envelope with type-specific aggregates; separate internal/document/display/statutory/external identities; bounded source ownership; immutable issued snapshots with linked corrections; distinct issuance, delivery, tax submission, fulfillment, AR/AP and GL facts; entity-scoped documents and validated branch/channel attribution; offline drafts with distinct temporary references; and no last-write-wins rewriting of issued history.

**Boundary:** No statutory document taxonomy, issuer rule, number series, legal offline issuance, POS/tax invoice relationship, or Iranian legal/tax behavior is approved.


## 38. Capability-Scoped Authorization and Offline Privilege Baseline (2026-11-26)

**Delegated high-sensitivity architecture disposition: Approved — authorization architecture baseline.** The architecture lead approves SYSTEM_ARCHITECTURE_ADDENDUM.md §32.103 and OPEN_DECISIONS.md §105: authorization is scoped by actor, entity, branch, capability, resource/state, action, risk/amount, data class, device/offline context and policy version; issuance/posting/payment/allocation/integration permissions are distinct; human/service identities are separate; approvals bind to exact revisions; sole-proprietor single-person operation may be configured for low-risk actions where law/risk permit; offline authority is explicit and bounded; sensitive actions are audited; and break-glass access is limited and reviewed.

**Boundary:** Detailed roles, thresholds, self-approval matrix, legal credentials, offline lease/device cryptography, and implementation remain open.


## 39. V1 End-to-End Source Event and Recognition Unit Boundaries (2026-11-26)

**Delegated high-sensitivity architecture disposition: Approved — cross-domain event boundaries only.** The architecture lead approves SYSTEM_ARCHITECTURE_ADDENDUM.md §32.104 and OPEN_DECISIONS.md §106. The decision establishes canonical source ownership and non-equivalence across sales, fulfillment, customer tender/receipt, allocation, purchasing, goods receipt, supplier invoice/payment, returns/refunds/chargebacks, provider settlement, bank statements, and opening balances. It does not approve workflow-specific recognition timing, account mapping, journal templates, tax, FX, or legal treatment.

**Boundary:** Source-event schemas remain blocked on Accounting Entity/producer authority, stable unit cardinality, F2 amount/currency/time/error semantics, per-workflow recognition/evidence/period rules, and R94/INV-REC proof mapping.


## 40. F2 Shared Semantic Vocabulary — F2-01…F2-10 (2026-11-26)

**Delegated high-sensitivity architecture disposition: Approved — semantic baseline only.** The architecture lead approves F2-01…F2-10 as recorded in SYSTEM_ARCHITECTURE_ADDENDUM.md §32.105 and OPEN_DECISIONS.md §107: orthogonal state dimensions; operation-scoped terminality and explicit unknown effects; append-only history/qualified snapshots; distinct time semantics; explicit missingness/applicability; exact decimal/no binary float/no implicit rounding; explicit currency and FX provenance; typed amount categories separate from sign/debit-credit; scoped idempotency with same-input convergence/changed-input conflict and reconciliation before unsafe retry; and layer-specific errors with fail-closed unknown side-effect outcomes.

**Boundary:** This does not freeze schemas, enums, lexical grammar, canonical bytes, database numeric types, precision/magnitude limits, currency catalogue, rounding mode/stage, idempotency TTL/fingerprint field set, provider error mappings, APIs, or runtime implementation. It does not approve journal posting, tax, FX accounting, legal discharge, or statutory policy.

**Deferrals:** Universal numeric bounds, currency catalogue/legal support, per-operation rounding, provider idempotency expiry/reuse, provider error/retry matrices, F1-01 URI/domain, and F1-03 global producer uniqueness remain explicitly deferred with owners/triggers in OPEN_DECISIONS.md §107.


## 41. F2 Semantic Closure and Explicit Proof Deferrals (2026-11-26)

**Delegated high-sensitivity architecture disposition: Approved.** F2-01…F2-10 are approved at semantic level. The F2 semantic decision phase is closed, with P80-04, P80-06, P80-10, P80-16, P80-18, P80-21, P80-22 and P80-20 explicitly deferred to owner roles and revisit triggers in SYSTEM_ARCHITECTURE_ADDENDUM.md §32.106 and OPEN_DECISIONS.md §108.

This closure is not proof execution, conformance-profile freeze, F3 schema/encoding approval, or implementation authorization. F1-01 and F1-03 global namespace/producer guarantees remain deferred at their recorded boundaries. No production retry, provider, journal, tax, FX, or statutory behavior is approved by this closure.


## 42. V1 Persistence and Deployment — Prototype Direction (2026-11-26)

**Delegated high-sensitivity architecture disposition: Approved for proof-of-capability only.** The architecture lead approves evaluating a Django modular monolith with one local authoritative application service and PostgreSQL database per workspace/Accounting Entity, browser clients over the store LAN, and internet-independent core operation. All authoritative writes pass through the local service. V1 does not use independently writable per-device SQLite replicas or multi-master financial journal merging.

The proof must cover atomic/balanced journals, immutability/reversal, idempotency/conflict, PostgreSQL concurrency, journal/audit/outbox crash recovery, entity isolation, backup/restore, migration recovery, and LAN operation without internet.

**Boundary:** This is not production persistence approval. Exact versions, ORM/migrations, OS/installer/container, encryption/key custody, hardware/SLO, RPO/RTO, cloud/remote access, disconnected client writes, and production schema remain open. The PoC uses synthetic/test-only monetary profiles and does not claim statutory compliance.
