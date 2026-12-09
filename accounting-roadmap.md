# PinMarket Accounting — Product Roadmap

**Repository:** `reza-bagheri66/accounting`  
**Branch:** `main`  
**Document type:** Living product, architecture, and delivery roadmap  
**Last reviewed:** 2026-12-09  
**Current overall stage:** Journal Core — executable test manifest and traceability review; Harness verification pending  
**Implementation status:** An isolated Django/PostgreSQL PoC harness exists under `poc/` and is implemented at the bootstrap/domain-validation level. Its CI/runtime verification is not yet confirmed. Persistent Journal Core models, migrations, atomic posting, database immutability, durable idempotency, adversarial concurrency/recovery proof, and production implementation are not complete.

---

## 1. Why this roadmap exists

This document is the project's navigation and progress-tracking record. It should make it possible to answer, at any time:

- What are we building?
- What has been agreed?
- What has been designed, and what is still only a proposal?
- What stage are we currently working on?
- What must be completed before moving forward?
- What has been implemented, tested, released, and verified?
- What are the next concrete steps?

This is a roadmap, not a substitute for the detailed project records:

| Document | Authority and purpose |
|---|---|
| `PRODUCT_DECISIONS.md` | The authoritative record of explicitly approved product decisions |
| `OPEN_DECISIONS.md` | Unresolved questions, proposals, assumptions, deferred items, and research tasks |
| `SYSTEM_ARCHITECTURE.md` | Detailed architecture model, domain boundaries, candidate data models, workflows, and contracts |
| `accounting-roadmap.md` | Overall direction, phases, milestones, current status, and progress history |

If this roadmap conflicts with an explicitly approved decision, `PRODUCT_DECISIONS.md` takes precedence. Detailed design proposals must not be treated as approved decisions merely because they appear in `SYSTEM_ARCHITECTURE.md`.

## 2. Product vision

Build an independent, dependable, Offline-First accounting and business-management product for stores, wholesalers, and other small-to-medium businesses.

The product must:

1. Work as a standalone product without requiring PinMarket membership.
2. Offer a genuinely useful free edition for small and medium businesses.
3. Support future professional and enterprise capabilities.
4. Keep business financial and operational data accessible and exportable.
5. Support essential operations while internet connectivity is unavailable.
6. Synchronize safely after connectivity returns, without silent data loss, duplicate transactions, or financial/inventory inconsistency.
7. Keep accounting and inventory as independent domains with explicit contracts and separate data ownership.
8. Integrate optionally with the PinMarket marketplace.
9. Distinguish physical/in-store sales, PinMarket sales, and other online/external sales.
10. Preserve auditability, security, traceability, and the integrity of historical financial records.

The long-term product scope includes sales, purchasing, inventory, accounting, receivables, payables, treasury, cash and bank operations, cheques, tax, payroll, fixed assets, reporting, organization/branch management, permissions, documents, integrations, and offline synchronization. This list is not a promise that every capability belongs in the first release.

## 3. Product architecture principles

The following are approved product-level principles where recorded in `PRODUCT_DECISIONS.md`; detailed implementation choices remain subject to review:

- Product independence from PinMarket; marketplace integration is optional.
- Offline-First is a foundational requirement.
- Accounting and inventory have separate data ownership.
- Cross-domain communication uses explicit, controlled contracts rather than direct writes to another domain's private data.
- Sales channel is structured transaction data, not merely a reporting label.
- Organizational roles and specialist responsibilities are distinct concepts.
- Financial and operational records remain accessible and exportable.
- The product must be able to evolve beyond its initial free edition.

Candidate technical choices such as modular monolith, database topology, client platforms, local storage, sync protocol, event infrastructure, and deployment model are not approved solely by being mentioned in design documents.

## 4. How progress is measured

Use these status labels consistently:

- **Not started** — work has not begun.
- **In progress** — active design, implementation, or validation is underway.
- **Designed — provisional** — a meaningful design exists, but it contains proposals or unresolved decisions.
- **Ready for decision** — alternatives and consequences have been documented and require explicit approval.
- **Agreed** — explicitly approved and recorded in `PRODUCT_DECISIONS.md`.
- **Implemented** — code exists; this does not imply that it is tested or production-ready.
- **Verified** — required automated/manual tests and acceptance checks passed.
- **Released** — deployed or delivered as an identified product release.
- **Blocked** — progress depends on an unresolved decision, external research, or prerequisite.

A topic is not complete merely because it has a section in an architecture document. Design completion requires agreed boundaries, lifecycle, invariants, failure cases, authorization, audit requirements, offline behavior, integration contracts, and a documented list of remaining decisions.

Implementation completion requires code, migrations where applicable, tests, security review, operational recovery, and acceptance evidence.

## 5. Current project snapshot — 2026-11-27

This snapshot reflects the project documentation and the PoC repository tree reviewed on this date. It is not a claim of a passing test run or production readiness.

| Area | Current status | Notes |
|---|---|---|
| Product identity and strategy | Agreed / documented | Independent accounting product; optional PinMarket integration |
| Product scope and free-edition principles | Agreed at principle level | First-release scope remains open |
| Offline-First requirement | Agreed requirement; technical design open | Local data, synchronization, conflict resolution, and recovery still need decisions |
| Accounting and inventory separation | Agreed boundary | Detailed cross-domain contracts remain in design |
| Accounting core and general ledger | Designed — provisional | Posting lifecycle, event contracts, chart of accounts, periods, and accounting policy require decisions |
| Party, receivables, payables, and settlement | Designed — provisional | Exact subledger ownership and reconciliation rules remain open |
| Treasury and money movement | Designed — provisional | Extensive conceptual lifecycle and recognition matrix exist; policy and statutory details remain open |
| Sales | Designed — provisional | Orders, invoices, returns, channels, and marketplace flow need detailed closure |
| Purchasing | Designed — provisional | Detailed workflow and exception coverage documented; matching, GRNI, landed cost, and policy decisions remain open |
| Inventory domain | In progress — detailed design | Warehouse/location, units, movement ledger, availability/reservations, operational documents, quality, traceability, and custody have substantial provisional design coverage |
| Inventory costing and valuation | Open / dependent | Must be coordinated with accounting policy and Iranian requirements |
| Tax and Iranian compliance | Research required | Official requirements, e-invoicing, tax treatment, retention, and interfaces need authoritative verification |
| Organization, branches, identity, and permissions | Designed — provisional | Tenant isolation, scopes, separation of duties, and offline authorization remain open |
| Notifications, tasks, and workflows | Designed — provisional | Detailed models and execution policies remain open |
| Documents and files | Designed — provisional | Security, retention, offline availability, and lifecycle remain open |
| Reporting and business intelligence | Designed — provisional | Definitions, source-of-truth rules, and KPI governance remain open |
| API and external integration | Initial design / open | Contracts, versioning, security, replay, and PinMarket adapter need detailed design |
| PinMarket marketplace boundary | Agreed at product-boundary level | `orders` owns marketplace order lifecycle; `stores` owns store profile/settings/staff; `accounts` owns global identity/authentication; accounting integration remains behind versioned contracts and must not become a second seller portal |
| Payroll | Not started — detailed design | Scope, legal rules, payroll accounting, and integrations remain to be designed |
| Fixed assets | Not started — detailed design | Acquisition, depreciation, disposal, impairment, and accounting treatment remain to be designed |
| Security and operational resilience | Cross-cutting design incomplete | Threat model, backup/restore, observability, incident response, and recovery need closure |
| First release and delivery plan | Not started | MVP scope, release gates, and edition boundaries remain open |
| Software implementation | PoC harness implemented — verification pending | Isolated Django/PostgreSQL bootstrap and domain validator exist under `poc/`; persistence, migrations, posting, concurrency proof, and CI result are not yet verified |

**Current working focus (review checkpoint 2026-12-09):** F1-07/F1-08/F1-09 semantic dispositions and F2-01…F2-10 semantic closure remain recorded at their approved scopes; global F1 namespace/producer guarantees and F2 proof/F3 profile gates remain deferred. The Journal Core PoC fixture (§32.109/OPEN_DECISIONS.md §111) and isolated Django/PostgreSQL harness bootstrap (§32.110/§112) are present in `main`. JC-01.2 Executable Test Manifest + Traceability has been approved by the Product Owner on 2026-12-09 as the bounded test-manifest baseline for the next Journal Core PoC stage. Approval covers overall scope, structure, and traceability only; individual [RP] entries, OQs, and tests marked Proposed/Deferred/Blocked retain those dispositions. This is not approval of production schema, persistence design, implementation, merge, or release. The current review identified four documentation corrections: qualify unverified historical v0.2 provenance, align this roadmap checkpoint with the review state, disambiguate the superseded JC-PST-07 heading, and repair the Manifest's closing sentence. All four corrections have been applied and read back from the review branch; the documentation correction pass is complete, subject to the Product Owner's disposition. The original standalone v0.2 source artifact remains unavailable, so exact historical wording cannot be independently verified. CI remains **Not verified**: run `45896132847` failed before runner allocation with no retrievable logs, and no successful run is established for baseline `main` commit `85642d6fc5bee9a7895dde771dfb23b082071849`. No Django check, domain test, or PostgreSQL runtime test is claimed as passed. Persistent models, migrations, atomic posting, DB immutability, durable idempotency, race/failure tests, and backup/restore remain unverified/unimplemented. Next sequence: read-back verification of the four documentation corrections → Product Owner disposition of the Manifest → executable test manifest finalization → Harness verification → separate persistence design review. Workflow-specific journal patterns, recognition triggers, account mapping, tax/FX/legal policies remain open. Inventory is independent and active; PinMarket integration remains optional.

## 6. Roadmap phases and milestones

### Phase 0 — Project foundation and product definition

**Goal:** Establish the product identity, strategic constraints, and governance.

Work:
- Define the product as independent from PinMarket.
- Define target users and long-term capability scope.
- Establish the free-edition principle and future edition strategy.
- Establish Offline-First as a core requirement.
- Define the independence of accounting and inventory.
- Establish sales-channel separation.
- Establish the three-document decision governance process.

**Current status:** Substantially completed at the product-principle level. Continue to refine only when a genuine product decision is needed.

**Exit criteria:**
- Product identity and core constraints are recorded in `PRODUCT_DECISIONS.md`.
- Open scope questions are recorded in `OPEN_DECISIONS.md`.
- Architecture and roadmap authority are clear.

### Phase 1 — Domain map and system boundaries

**Goal:** Identify the domains, their responsibilities, data ownership, and allowed interactions.

Candidate domains:
- Organization, identity, membership, and access
- Catalog and shared business references
- Sales
- Purchasing
- Inventory
- Accounting Core and General Ledger
- Party Management and subledgers
- Treasury
- Tax and Compliance
- Payroll
- Fixed Assets
- Documents and Files
- Reporting
- Notifications, Tasks, and Workflows
- Integration/API
- Offline storage and Synchronization

**Current status:** Initial domain map and many ownership boundaries are documented; detailed boundary validation remains in progress.

**Exit criteria:**
- Each domain has a clear owner for its records.
- Cross-domain commands/events and prohibited direct dependencies are documented.
- Shared concepts and duplicated ownership are resolved.
- Critical end-to-end flows have traceable contracts.

### Phase 2 — Detailed domain architecture

**Goal:** Design each business domain before committing to implementation structure.

Recommended work sequence:

1. Accounting Core, General Ledger, accounting periods, posting, and chart of accounts.
2. Party Management, receivables, payables, and settlement allocation.
3. Treasury: cash, bank, receipts, payments, transfers, cheques, POS, PSP, and reconciliation.
4. Sales: orders, invoices, returns, discounts, channels, and delivery boundaries.
5. Purchasing: requests, quotations, orders, receipts, supplier invoices, matching, returns, advances, and landed costs.
6. Inventory: warehouses, locations, products, units, movement ledger, balances, reservations, operational documents, quality, lots, serials, expiry, and custody.
7. Inventory costing and valuation, coordinated with Accounting Core.
8. Tax and statutory compliance.
9. Organization, branches, users, roles, permissions, and approvals.
10. Payroll and employee-related accounting.
11. Fixed assets and depreciation.
12. Documents, files, notifications, tasks, workflows, and reporting.
13. API, integrations, and PinMarket marketplace adapter.

**Current status:** In progress. Accounting Core, party/subledger, Treasury, Sales, Purchasing, and several Inventory areas have provisional design coverage. The current active workstream is Accounting Core journal-posting patterns. Inventory remains a separate ongoing design area, not a subordinate Accounting subsystem. Payroll and fixed assets need detailed design. Tax requires official research.

**Exit criteria for each domain:**
- Purpose, scope, and explicit non-goals.
- Data ownership and conceptual entities.
- Lifecycle and state transitions.
- Normal, partial, exceptional, cancellation, and correction flows.
- Invariants and concurrency controls.
- Authorization, approval, audit, and evidence requirements.
- Offline behavior, idempotency, and synchronization contract.
- Accounting effects and other domain integration contracts.
- Reporting requirements and traceability.
- Open decisions and external research.
- Explicit approval status.

### Phase 3 — Cross-domain architecture and end-to-end workflows

**Goal:** Verify that the independently designed domains work together without violating ownership.

Required end-to-end scenarios:
- Purchase order → goods receipt → supplier invoice → payable → payment → bank reconciliation.
- Customer order → fulfillment/reservation → sales invoice → receivable → receipt → settlement.
- Physical cash sale and card/POS sale, including provider settlement and bank deposit.
- Purchase return and sales return with distinct physical and financial effects.
- Stock transfer between warehouses and branches.
- Stock count, discrepancy approval, and inventory adjustment.
- Marketplace order ingestion, fulfillment, cancellation, return, fee deduction, and seller settlement.
- Goods received before supplier invoice (GRNI/accrual policy).
- Customer/supplier advances and partial allocation.
- Offline sale or receipt on multiple devices followed by synchronization.
- Period close, late-arriving evidence, reversal, and correction.

**Status:** Not yet closed. Several component flows have provisional designs; integrated contracts and scenario validation remain future work.

**Exit criteria:**
- Each scenario has a sequence and ownership map.
- No duplicate posting or direct cross-domain data mutation.
- Failure, retry, timeout, replay, and compensation behavior is explicit.
- Reconciliation and audit evidence are defined.

### Phase 4 — Technical architecture and technology validation

**Goal:** Choose implementation technologies based on approved requirements, not preference alone.

Research and decisions:
- Modular monolith versus alternative deployment topology.
- Backend and application framework.
- Web, desktop, and mobile client strategy.
- Central database and local/offline database.
- Offline synchronization protocol and conflict-resolution strategy.
- Event delivery, transactional outbox/inbox, retries, and dead-letter handling.
- API and schema versioning.
- Authentication, authorization, tenant isolation, and secret management.
- File storage, encryption, backup, and restore.
- Observability, logging, metrics, tracing, and operational diagnostics.
- Performance, scale, availability, and deployment model.

**Status:** Not finalized. Candidate directions must remain proposals until validated.

**Exit criteria:**
- Architecture decision records explain alternatives and trade-offs.
- Critical technical risks have proof-of-concept evidence.
- Offline and synchronization design passes failure and conflict scenarios.
- Security, backup, restore, and upgrade strategies are documented.

### Phase 5 — First-release definition and product planning

**Goal:** Select a coherent, genuinely useful first release without attempting to implement the entire long-term scope at once.

Work:
- Identify target business profiles and their critical daily workflows.
- Separate essential capabilities from advanced/enterprise capabilities.
- Define free-edition boundaries without locking users out of their own data.
- Prioritize by user value, financial correctness, operational risk, and dependencies.
- Define acceptance criteria and measurable release outcomes.
- Identify features that must be deferred.

**Status:** Not started. The long-term product scope exists, but MVP scope and release commitments are not approved.

**Exit criteria:**
- MVP capability list and explicit exclusions.
- Dependency-aware release sequence.
- Acceptance criteria per workflow.
- Data migration, export, support, and recovery expectations.
- Agreed release plan recorded in the project documents.

### Phase 6 — Implementation foundation

**Goal:** Build the secure and testable platform foundation before implementing broad business features.

Candidate work packages:
- Repository structure, coding standards, CI, and development environments.
- Organization and tenant boundaries.
- Identity, membership, authentication, authorization, and audit foundations.
- Database migration discipline and test infrastructure.
- Domain module boundaries and dependency enforcement.
- API/event contract conventions.
- Idempotency and transactional event delivery.
- Local persistence and synchronization foundation.
- Backup, restore, observability, and diagnostics.

**Status:** Not assessed; implementation must be verified separately.

**Exit criteria:**
- CI and automated tests run reliably.
- Tenant isolation and authorization are tested.
- Domain boundaries are enforced.
- Migrations and backup/restore are validated.
- Offline synchronization foundation passes duplicate, retry, and conflict tests.

### Phase 7 — Business capability implementation

**Goal:** Implement approved domains in dependency-aware vertical slices.

A candidate implementation order, subject to MVP approval:
1. Organization, identity, permissions, and audit.
2. Catalog and Party Management.
3. Accounting periods, chart of accounts, journal engine, and ledger.
4. Inventory movement and balance foundation.
5. Sales and purchasing core workflows.
6. Receivables, payables, and settlement allocation.
7. Treasury and reconciliation.
8. Offline synchronization and multi-device workflows.
9. Reports and exports.
10. Tax, payroll, fixed assets, and advanced integrations according to release scope.

Each slice must include UI/API, domain rules, persistence, permissions, audit, tests, reporting needs, and offline behavior where applicable. Avoid implementing isolated CRUD screens without complete business invariants.

**Status:** Not assessed; no feature is marked implemented or verified by this roadmap.

### Phase 8 — Integration, compliance, and hardening

**Goal:** Validate the complete product under real-world conditions.

Work:
- PinMarket integration and external adapters.
- Tax and e-invoicing compliance based on current authoritative requirements.
- POS/PSP and bank integration validation.
- Security threat modeling and penetration testing.
- Concurrent and multi-device testing.
- Offline conflict, retry, and recovery testing.
- Financial reconciliation and audit testing.
- Performance and scale testing.
- Backup/restore and disaster-recovery drills.
- Data export and migration testing.
- Accessibility and usability review.

**Status:** Not started.

### Phase 9 — Pilot, release, and continuous evolution

**Goal:** Release safely, learn from real usage, and evolve without compromising financial integrity.

Work:
- Internal acceptance and controlled pilot.
- Data migration and onboarding.
- Monitoring, support, incident response, and rollback.
- Release notes and versioned upgrade paths.
- User feedback and prioritization.
- Professional/enterprise evolution based on validated needs.

**Status:** Not started.

## 7. Current next actions

1. Treat the Product Owner-approved JC-01.2 scope/structure/traceability baseline as the input to executable test-manifest finalization. Resolve [RP] items and blocking OQs individually; retain Proposed/Deferred/Blocked status until each has its own disposition.
2. Finalize the Executable Test Manifest and its source/test traceability without changing approved semantic requirements or treating local OQ labels as official registry IDs.
3. Verify the existing PoC harness against PostgreSQL 18.7. First obtain a real GitHub Actions run with allocated runner and inspect its steps/logs, or execute the exact pinned environment locally; preserve interpreter/package/database versions, full output, and exit codes. Do not infer a test result from workflow status alone.
4. Only after harness verification, prepare a separate persistence design proposal for the minimal test-only Entity, Period, Account, Recognition Unit, Posting Command, Journal, Journal Line, Audit Record, and Outbox Event model. Define composite ownership constraints, uniqueness, immutability boundary, and deterministic lock order before schema approval.
5. After explicit review/authorization of that persistence proposal, implement migrations and DB-level immutability enforcement on a dedicated branch; test bypass attempts and rollback behavior. Application-level model overrides alone are not sufficient.
6. Add independent-connection tests for duplicate command, different command/same recognition unit, period-close race, lost acknowledgement, reversal lineage, and journal/audit/outbox atomicity.
7. Add Trial Balance reconciliation and reproducible backup/restore evidence; retain the complete §32.109 evidence manifest.
8. Continue workflow-specific Journal Posting Patterns in parallel at semantic level. Keep production recognition, chart/account mapping, tax/FX, statutory behavior, inventory costing, and PinMarket integration outside this synthetic PoC.
9. Keep Inventory/Warehouse independent and active; do not infer completion from Journal Core work.


## 8. Definition of design completion

A domain should not be marked **Designed — complete** until the following checklist has been reviewed:

- [ ] Purpose, scope, non-goals, and owner are explicit.
- [ ] Entities and relationships are defined at the appropriate conceptual level.
- [ ] Lifecycle, states, transitions, and terminal states are documented.
- [ ] Partial, exceptional, cancellation, return, and correction scenarios are covered.
- [ ] Invariants, uniqueness, concurrency, and idempotency are defined.
- [ ] Authorization, approvals, separation of duties, and audit evidence are covered.
- [ ] Offline operation, synchronization, conflicts, and retry behavior are covered.
- [ ] Cross-domain contracts and accounting recognition boundaries are documented.
- [ ] Reporting, search, export, and traceability requirements are covered.
- [ ] Legal, tax, privacy, and external dependencies are researched where required.
- [ ] Open decisions are recorded and owners/dependencies are clear.
- [ ] The user has explicitly approved any decision that is to become binding.

## 9. Definition of implementation and release completion

For each implemented capability:

- [ ] Code follows the approved domain boundaries.
- [ ] Database constraints and migrations enforce critical invariants.
- [ ] Unit, integration, contract, and relevant end-to-end tests pass.
- [ ] Authorization and tenant-isolation tests pass.
- [ ] Duplicate, retry, concurrency, and failure scenarios are tested.
- [ ] Offline and synchronization tests pass where applicable.
- [ ] Audit history and operational diagnostics are present.
- [ ] Backup, restore, and data-export implications are validated.
- [ ] User acceptance criteria pass.
- [ ] Release notes and upgrade/rollback considerations are documented.

A feature must not be labelled **Verified** or **Released** without evidence.

## 10. Progress log

Add a dated entry whenever a meaningful milestone is completed, a decision is approved, a phase changes, or a blocker materially changes.

| Date | Milestone / change | Evidence | Status |
|---|---|---|---|
| 2026-12-09 | Independent review of PR #1 identified remaining source-provenance, R94 mapping, traceability-boundary, and roadmap-record corrections. Corrections have been applied on the review branch; JC-01.2 remains Draft/Proposed and the original standalone v0.2 source artifact remains unavailable for exact comparison. | `JC-01.2_WORKING_DRAFT.md`; live `SYSTEM_ARCHITECTURE.md` §§32.95.2–32.95.3; `OPEN_DECISIONS.md` catalogue | Review corrections in progress; not approved / not implemented |
| 2026-11-25 | Product identity, product principles, and documentation governance established in project records | `PRODUCT_DECISIONS.md` | Recorded |
| 2026-11-25 | Core accounting, party/subledger, treasury, sales, and purchasing architecture discussions consolidated | `SYSTEM_ARCHITECTURE.md`, `OPEN_DECISIONS.md` | Provisional design |
| 2026-11-25 | Detailed purchasing architecture and open purchase decisions recorded | `SYSTEM_ARCHITECTURE.md` §24; `OPEN_DECISIONS.md` §14 | Provisional design |
| 2026-11-25 | Inventory architecture expanded across warehouse/location, units, movement ledger, availability/reservations, operational documents, and quality/traceability | `SYSTEM_ARCHITECTURE.md` §§26–31; `OPEN_DECISIONS.md` §§16–21 | In progress |
| 2026-11-25 | Treasury money movement, reconciliation, end-to-end integration, and accounting recognition design expanded | `SYSTEM_ARCHITECTURE.md` §32; `OPEN_DECISIONS.md` §§22–24 | Provisional design |
| 2026-11-25 | PinMarket-to-accounting product boundary clarified: `orders`, `stores`, and `accounts` retain distinct ownership; Accounting remains a separate workspace and receives marketplace facts through controlled integration | `PRODUCT_DECISIONS.md` §12; `SYSTEM_ARCHITECTURE.md` §32.21 | Agreed boundary; detailed contracts open |
| 2026-11-25 | Accounting recognition matrix and end-to-end Treasury/accounting chain documented; exact journal and statutory policies remain open | `SYSTEM_ARCHITECTURE.md` §§32.22–32.23; `OPEN_DECISIONS.md` §§23–24 | Provisional design |
| 2026-11-25 | This roadmap created to provide a single project navigation and progress view | `accounting-roadmap.md` | Recorded |
| 2026-11-25 | Initial journal-posting patterns for credit sales, immediate cash/POS sales, mixed tender, later receipts, and the inventory-cost boundary documented; policy choices remain open | `SYSTEM_ARCHITECTURE.md` §32.24; `OPEN_DECISIONS.md` §25 | Proposed architecture |
| 2026-11-25 | Customer receipt posting patterns, many-to-many allocation, advances, unidentified receipts, cheque custody/collection, PSP/bank evidence, and proposed Party/AR-AP ownership documented; final ownership and policy remain open | `SYSTEM_ARCHITECTURE.md` §32.25; `OPEN_DECISIONS.md` §26 | Proposed architecture |

| 2026-11-25 | Supplier advance before invoice designed across authorization, confirmed Treasury movement, AR/AP advance, later payable, partial application, refund/return, FX, Offline-First, and reconciliation | SYSTEM_ARCHITECTURE.md §32.48; OPEN_DECISIONS.md §48 | Proposed design; accounting, tax, FX, payment-method, and MVP decisions remain open |

| 2026-11-25 | Designed separate cheque-instrument and bank-transfer lifecycles, distinguishing authorization, issue/submission, delivery/presentation, confirmed movement, beneficiary discharge, AP allocation, GL effect, returns, unknown outcomes, and reconciliation | SYSTEM_ARCHITECTURE.md §32.49; OPEN_DECISIONS.md §49 | Proposed; Iranian cheque/Sayad law, discharge, journal, bank-finality, and MVP decisions remain open |

| 2026-11-27 | Corrected PostgreSQL 18 Compose named-volume target to `/var/lib/postgresql`; file and architecture records read back | `poc/compose.yaml`; `SYSTEM_ARCHITECTURE_ADDENDUM.md` §32.112; `OPEN_DECISIONS.md` §114 | Repository correction committed; local container/persistence test pending |
| 2026-11-27 | Inspected first PoC CI run and retry; both failed before runner allocation (`runner_id=0`), with no steps/logs and no tests executed | `SYSTEM_ARCHITECTURE_ADDENDUM.md` §32.111; `OPEN_DECISIONS.md` §113; run `45896132847` | Blocked before execution; not a code/test failure and no pass claimed |
| 2026-11-27 | Added isolated Django/PostgreSQL Journal Core PoC bootstrap, exact-Decimal test validator, domain tests, PostgreSQL 18 runtime gate, and CI workflow | `poc/`; `.github/workflows/journal-core-poc.yml`; `SYSTEM_ARCHITECTURE_ADDENDUM.md` §32.110; `OPEN_DECISIONS.md` §112 | Implemented — CI verification pending; no persistence or posting implementation claimed |
| 2026-11-27 | Approved and documented deterministic test-only monetary/source fixtures, idempotency/reversal semantics, and reproducible evidence contract for Journal Core PoC | `SYSTEM_ARCHITECTURE_ADDENDUM.md` §32.109; `OPEN_DECISIONS.md` §111 | Test-only PoC contract approved; no production policy, code, tests, or PoC execution claimed |

## 11. Rules for maintaining this roadmap

1. Update this file whenever a phase, milestone, or current working focus materially changes.
2. Keep the current project snapshot honest; never infer implementation status from architecture documentation.
3. Record only explicitly approved decisions as **Agreed**.
4. Keep proposals and unresolved questions in `OPEN_DECISIONS.md`.
5. Keep detailed architecture in `SYSTEM_ARCHITECTURE.md`.
6. When a decision is approved, update all affected records consistently.
7. Do not mark a domain complete merely because its initial conceptual design exists.
8. Do not mark code as verified without test and acceptance evidence.
9. Record blockers and dependencies rather than hiding them in prose.
10. At the start of a new work session, read this roadmap together with the three authoritative project documents and reconcile the current state before continuing.

---

**Current checkpoint (verified 2026-11-27):** F1-07/F1-08/F1-09 semantic approvals and F2 semantic closure are recorded; their operational/technical deferrals remain in force. The latest Accounting Core milestone is the Journal Core PoC plan (§32.108/§110), now supplemented by an approved test-only fixture and deterministic command/evidence contract (§32.109/§111). The next work is the minimal Django/PostgreSQL PoC skeleton and executable test manifest. The repository remains documentation-only; no implementation or test result is claimed. Workflow-specific journal templates, recognition triggers, account mapping, tax/FX/legal policies remain open. Inventory remains independent and active; PinMarket integration remains optional.

**Current checkpoint:** The project remains in the domain-architecture design stage. Sales documents/channel attribution (§32.29), the integrated direct/PinMarket lifecycle (§32.30), ownership contracts (§32.31), and the AR/AP bounded-context evaluation (§32.32) are documented. The current recommendation is one logical AR/AP owner for open items and allocations, separate from Party master identity, Treasury movement execution, commercial documents, and Accounting Core GL. A modular-monolith implementation is preferred initially; no separate service/database is implied. The one-store-ledger and intermediary/store-as-seller premises remain approved; AR/AP bounded-context approval, Party master-data ownership, legal debtor, collection contracts, account taxonomy, allocation policy, and journal mapping remain open in OPEN_DECISIONS.md §§29–32. Next focus: resolve the AR/AP bounded-context and Party master-data decisions, then validate open-item creation and posting contracts before implementation. Inventory valuation boundaries and Iranian statutory research remain open. Inventory is a separate system/domain. No implementation or release status is claimed.


- **Next payment-pattern stage:** supplier payments, partial/multiple payable allocation, supplier advances, unidentified debits, third-party beneficiaries, cheques issued, bank transfers, fees/deductions, and refunds are documented provisionally in §32.26. Unresolved policy questions are tracked in §27 of OPEN_DECISIONS.md.

| 2026-11-25 | Supplier payment patterns, partial/multiple payable allocation, advances, unidentified debits, third-party payments, issued cheques, transfers, fees/deductions, refunds, and reconciliation controls documented provisionally | `SYSTEM_ARCHITECTURE.md` §32.26; `OPEN_DECISIONS.md` §27 | Proposed architecture |


| 2026-11-25 | PinMarket confirmed as an intermediary marketplace in the ordinary store-sale model; store-as-seller, single store ledger, separately identified commission, collection, and seller settlement consequences documented | `PRODUCT_DECISIONS.md` §13; `SYSTEM_ARCHITECTURE.md` §32.27; `OPEN_DECISIONS.md` §28 | Business-model premise agreed; accounting/legal details provisional |

| 2026-11-25 | Approved one store-owned ledger for direct and PinMarket sales, with structured channel attribution and both channel-separated and consolidated reporting | `PRODUCT_DECISIONS.md` §14; `SYSTEM_ARCHITECTURE.md` §32.28; `OPEN_DECISIONS.md` §7 | Product requirement agreed; detailed reporting/model design open |


| 2026-11-25 | Sales document and channel-attribution architecture expanded: document/source/line distinctions, immutable snapshots, channel vs tender/fulfillment/settlement, returns, marketplace ingestion, offline idempotency, and report traceability | `SYSTEM_ARCHITECTURE.md` §32.29; `OPEN_DECISIONS.md` §29 | Proposed architecture; detailed policies open |


| 2026-11-25 | Integrated end-to-end direct and PinMarket sales lifecycle documented: commercial initiation, fulfillment, sales documents, recognition, collection, settlement, returns, gross-to-net reconciliation, idempotency, and traceability | `SYSTEM_ARCHITECTURE.md` §32.30; `OPEN_DECISIONS.md` §30 | Proposed architecture; policy and legal decisions open |


| 2026-11-25 | Domain ownership and integration contracts proposed for Sales, Treasury, Party/AR-AP, and Accounting Core, including intermediary collection/debtor scenarios, allocation, subledger-to-GL reconciliation, and open-item controls | `SYSTEM_ARCHITECTURE.md` §32.31; `OPEN_DECISIONS.md` §31 | Recommended architecture; Party/AR-AP and legal/accounting policy decisions remain open |


| 2026-11-25 | Evaluated distributed AR/AP ownership versus a dedicated bounded context; recommended one logical AR/AP owner, separate from Party master identity, Treasury movement execution, commercial documents, and Accounting Core GL; modular-monolith implementation favored initially | SYSTEM_ARCHITECTURE.md §32.32; OPEN_DECISIONS.md §32 | Recommended architecture; bounded-context approval and technical topology remain open |


| 2026-11-25 | B2B wholesale marketplace baseline recorded: wholesaler pays transaction commission, commission is delivery-based, and buyer funds are collected through PinMarket; Purchasing, commission, collection, settlement, and reconciliation architecture documented provisionally | PRODUCT_DECISIONS.md §15; SYSTEM_ARCHITECTURE.md §32.33; OPEN_DECISIONS.md §33 | Three commercial rules agreed; detailed architecture proposed and legal/accounting decisions open |

**Current checkpoint (2026-11-25):** B2B wholesale marketplace architecture has been added. The confirmed commercial rules are: wholesaler-paid transaction commission, delivered-goods commission basis, and platform collection of buyer funds. The recommended design separates PinMarket marketplace order lifecycle, buyer-side Accounting Purchasing, wholesaler-side Sales, independent Inventory, platform Treasury, platform commission calculation, each party's AR/AP, and each party's Accounting Core. This is a provisional ownership/workflow design, not implementation status or a legal/tax conclusion. Delivery evidence, commission base/formula, returns, legal debtor, collection authority, tax invoicing, recognition triggers, payout terms, and release scope remain open in OPEN_DECISIONS.md §33. Existing intermediary/store-as-seller and one-ledger principles remain intact.


| 2026-11-25 | Confirmed and documented platform accounting scope: PinMarket records transactions mediated through its marketplace (B2C and B2B); wholly off-platform transactions remain only in participant books; platform records must not be confused with seller gross revenue or participant general ledgers | PRODUCT_DECISIONS.md §16; SYSTEM_ARCHITECTURE.md §32.34; OPEN_DECISIONS.md §34 | Platform-scope product rule agreed; detailed subledger, document, privacy, legal and posting design open |

**Current checkpoint (2026-11-25):** The platform accounting boundary is now explicit: PinMarket's own accounting records cover platform-mediated transactions, including B2C and B2B wholesale trades; transactions conducted entirely outside PinMarket are excluded even when participants are registered users. The platform records its own income, collections/clearing, third-party funds, commission, settlement obligations, refunds, and related transaction evidence as applicable; it does not recognize participant gross sales as its own revenue by default and does not import participant general ledgers. Detailed platform transaction subledger, document custody, statutory invoice issuer, legal treatment of collected funds, revenue recognition, privacy/retention, and reconciliation remain open in OPEN_DECISIONS.md §34.

| 2026-11-25 | Confirmed the shared accounting-product requirement for retail stores and wholesalers; documented a provisional multi-profile model separating business activity, transaction role, and accounting entity | PRODUCT_DECISIONS.md §17; SYSTEM_ARCHITECTURE.md §32.35; OPEN_DECISIONS.md §35 | Shared-product requirement confirmed; profile taxonomy, entity/branch rules, capability boundaries, and release scope remain open |

**Current checkpoint (2026-11-25):** The accounting product is intended to serve both retail stores and wholesalers through one shared accounting foundation, not separate accounting products. The architecture proposal separates (1) business activity/profile, (2) role in each transaction, and (3) accounting entity that owns the books. Retail/wholesale workflows are modeled as extensible capabilities around common ledger, Sales/Purchasing, Treasury, AR/AP, audit, reporting, and Offline-First foundations. Manufacturer/distributor profiles, multi-activity configuration, branch versus accounting-entity boundaries, capability entitlements, document variants, and first-release scope remain proposals/open decisions in SYSTEM_ARCHITECTURE.md §32.35 and OPEN_DECISIONS.md §35. This is architecture documentation only; no implementation or release status is claimed.

| 2026-11-25 | Documented provisional Organization, legal person/business owner, Accounting Entity, and Branch boundaries; recommended one ledger per Accounting Entity with branches as operational/reporting dimensions by default | SYSTEM_ARCHITECTURE.md §32.36; OPEN_DECISIONS.md §36 | Architecture recommendation only; legal mapping, branch statutory treatment, MVP entity count, and multi-entity scope remain open |

**Current checkpoint (2026-11-25):** The proposed model separates the Organization as administrative/access container, the legal person/business owner, the Accounting Entity as owner of books, and Branch/Location as an operational/reporting dimension by default. The recommended baseline is one authoritative ledger per Accounting Entity, with multiple branches sharing it unless legal/accounting requirements require separate books. A multi-entity-ready logical model is recommended, while first-release support for multiple entities, inter-entity transactions, consolidation, statutory branch treatment, document numbering, and branch reporting remain open. See SYSTEM_ARCHITECTURE.md §32.36 and OPEN_DECISIONS.md §36. No implementation or legal conclusion is claimed.


| 2026-11-25 | Defined a proposed shared commercial document backbone for Sales and Purchasing, with separate ownership for Orders, Inventory, Treasury, and Accounting Core; distinguished commercial documents, operational events, and journal postings | SYSTEM_ARCHITECTURE.md §32.37; OPEN_DECISIONS.md §37 | Architecture proposal only; statutory document rules, recognition gates, numbering/offline policy, mixed-source documents, and MVP scope remain open |

**Current checkpoint (2026-11-25):** The proposed Sales/Purchasing model uses a shared conceptual document envelope while preserving separate bounded-context ownership and type-specific lifecycles. Commercial documents, operational execution evidence, Treasury movements, and Accounting Core journal postings are distinct but traceably linked. Issued snapshots are immutable; corrections use linked records or controlled void/replacement workflows. Sales channel, purchase source, transaction role, fulfillment location, tender, settlement route, and Accounting Entity remain separate dimensions. See SYSTEM_ARCHITECTURE.md §32.37 and OPEN_DECISIONS.md §37. No statutory/legal or implementation decision is claimed.


| 2026-11-25 | Documented proposed branch attribution, entity-owned numbering series, separation of internal/display/statutory identifiers, atomic online allocation, and safe offline draft/final-number handling | SYSTEM_ARCHITECTURE.md §32.38; OPEN_DECISIONS.md §38 | Architecture proposal only; legal numbering scope, branch series, statutory issuance, and offline legal issuance remain open |

**Current checkpoint (2026-11-25):** The proposed numbering model separates immutable internal document identity, human-readable business display number, and statutory/external identifiers. Accounting Entity owns numbering policy by default; Branch is an attribution dimension and joins a series only when policy or law requires it. Online sequential allocation must be atomic, unique within its configured scope, and retry-safe. Offline devices create stable local IDs and temporary references; final authoritative sequential/legal numbers are allocated at the permitted issuance boundary unless a legally validated offline reservation mechanism is adopted. Branch issuer, fulfillment, receiving, warehouse, and delivery locations remain distinct. See SYSTEM_ARCHITECTURE.md §32.38 and OPEN_DECISIONS.md §38. No statutory/legal conclusion or implementation status is claimed.


| 2026-11-25 | Documented proposed capability-scoped authorization for accounting records and document actions, separating access, preparation, approval, issuance, posting, administration, offline grants, service identities, and audit evidence | SYSTEM_ARCHITECTURE.md §32.39; OPEN_DECISIONS.md §39 | Architecture proposal; permission catalogue, approval matrix, offline policy, and legal requirements remain open |

**Current checkpoint (2026-11-25):** Capability-scoped authorization is now documented as the next cross-cutting design layer. The proposal evaluates each action against identity, resource, Organization, Accounting Entity, Branch, capability, and document state; separates read/create/edit/approve/issue/post/administer; binds final number allocation to authorized issuance; and treats offline grants as limited, expiring evidence that must be re-authorized on synchronization. Approval thresholds, self-approval, role bundles, delegation, break-glass, service-account scopes, and statutory issuer requirements remain open in OPEN_DECISIONS.md §39. No final permission policy, implementation, or legal compliance is claimed.


| 2026-11-25 | Approved logical ownership of Party Management and AR/AP under explicit delegated high-sensitivity authority; bounded deployment choice to a modular monolith and kept legal/accounting policy decisions open | PRODUCT_DECISIONS.md §18; SYSTEM_ARCHITECTURE.md §32.40; OPEN_DECISIONS.md §40 | Logical boundary approved; detailed contracts and technical/legal validation remain open |


| 2026-11-25 | Proposed AR/AP Open Item aggregate, source event contract, corrections, allocation boundary, offline behavior, concurrency, audit, and subledger-to-GL reconciliation acceptance scenarios | SYSTEM_ARCHITECTURE.md §32.41; OPEN_DECISIONS.md §41 | Proposed design; producer contracts and policy decisions remain open |


| 2026-11-25 | Proposed Sales/Purchasing/Treasury producer contracts, marketplace adapter boundary, allocatable source, atomic AllocateOpenItems command, offline intents, and acceptance scenarios | SYSTEM_ARCHITECTURE.md §32.42; OPEN_DECISIONS.md §42 | Proposed design; detailed policy and contract decisions remain open |


| 2026-11-25 | Proposed append-only allocation ledger, balance invariants, concurrency enforcement, operational-vs-GL status, event correlation, and three reconciliation layers | SYSTEM_ARCHITECTURE.md §32.43; OPEN_DECISIONS.md §43 | Proposed design; recognition ownership and event-ordering decisions remain open |


| 2026-11-25 | Proposed separation of commercial source truth, AR/AP operational open-item acceptance, and Accounting Core GL recognition authority; documented event choreography, idempotency, ordering, and reporting distinctions | SYSTEM_ARCHITECTURE.md §32.44; OPEN_DECISIONS.md §44 | Recommendation only; recognition authority and operational acceptance gate remain open |


| 2026-11-25 | Added source-specific AR/AP operational acceptance gate, evidence matrix, partial fulfillment/installment safeguards, held/review outcomes, and independent Accounting Core evaluation | SYSTEM_ARCHITECTURE.md §32.45; OPEN_DECISIONS.md §45 | Proposed design; evidence policy and legal sufficiency remain open |


| 2026-11-25 | Proposed Recognition Obligation/Unit identities, purpose keys, revision ordering, duplicate-route convergence, posting uniqueness, and correction lineage | SYSTEM_ARCHITECTURE.md §32.46; OPEN_DECISIONS.md §46 | Proposed design; key taxonomy and partial-recognition scope remain open |


| 2026-11-25 | Added end-to-end supplier purchase-to-pay sequence, partial-payment example, direct-vs-transit settlement alternatives, receipt/claim matching, exception recovery, and cross-domain invariants | SYSTEM_ARCHITECTURE.md §32.47; OPEN_DECISIONS.md §47 | Proposed design; recognition, payment-discharge, legal, and account policies remain open |

**Current checkpoint (2026-11-25):** Supplier advance paid before invoice is documented provisionally in SYSTEM_ARCHITECTURE.md §32.48. The design separates authorization, confirmed Treasury movement, AR/AP operational advance, later Purchasing claim/payable, append-only application, refund/return, Accounting Core recognition, and reconciliation. No final journal, account mapping, tax/FX rule, payment-discharge rule, or statutory treatment is approved. Next focus: validate issued-cheque and bank-transfer/transit evidence, then POS/PSP and marketplace settlement. See OPEN_DECISIONS.md §48. No implementation or release status is claimed.

**Current checkpoint (2026-11-25):** SYSTEM_ARCHITECTURE.md §32.49 documents provisional issued-cheque and bank-transfer lifecycles. Cheque issue/delivery is not equated with bank clearance; transfer submission/acceptance is not equated with source debit, beneficiary credit, or final creditor discharge. Direct settlement, instrument-outstanding, and transit/clearing treatments remain alternatives. See OPEN_DECISIONS.md §49. Next: POS/PSP collection and settlement batches, including fees, reserves, refunds, chargebacks, and marketplace gross-to-net reconciliation. No statutory or implementation status is claimed.


| 2026-11-25 | Designed provider-neutral POS/PSP lifecycle, webhook/idempotency security, settlement arithmetic, refunds, chargebacks, reserves, payout reconciliation, marketplace gross-to-net, offline POS limits, and cross-domain ownership | SYSTEM_ARCHITECTURE.md §32.50; OPEN_DECISIONS.md §50 | Proposed design; provider, legal, tax, merchant-of-record, recognition, and MVP decisions remain open |

**Current checkpoint (2026-11-25):** SYSTEM_ARCHITECTURE.md §32.50 documents the provisional POS/PSP collection-to-payout lifecycle and seven reconciliation layers. Authorization, capture, settlement, bank payout, seller discharge, AR/AP allocation, and GL recognition remain distinct. Marketplace seller entitlement, platform commission, PSP fee responsibility, reserves, refunds, and chargebacks are separately represented. See OPEN_DECISIONS.md §50. Next: define provider capability contracts and a manual-import/idempotent-webhook reconciliation MVP, then research current authoritative Iranian payment and tax requirements. No implementation or release status is claimed.


| 2026-11-25 | Converted POS/PSP architecture into provider-neutral contracts and a deliberately narrow reconciliation MVP boundary | SYSTEM_ARCHITECTURE.md §32.51; OPEN_DECISIONS.md §51 | Proposed design; provider selection, legal/tax, custody, accounting, and production integration remain open |

| 2026-11-25 | Defined provider capability registry and provider-neutral persistence boundaries: provider-account isolation, intent/attempt/transaction/event/batch/payout/reconciliation/evidence records, canonical uniqueness, state projections, many-to-many payout topology, adapter snapshots, Offline-First sync metadata, and persistence invariants | SYSTEM_ARCHITECTURE.md §32.52; OPEN_DECISIONS.md §52 | Proposed design; persistence technology, provider, legal/tax/accounting policy, and pilot scope remain open |
| 2026-11-25 | Narrowed §32.52 into implementation-level aggregate/lifecycle contracts: capability verification lifecycle, downgrade handling, database invariants, concurrency/idempotency, replay, Offline-First sync, adapter compatibility, and reconciliation closure | SYSTEM_ARCHITECTURE.md §32.53; OPEN_DECISIONS.md §53 | Proposed implementation architecture; provider, legal/tax policy, exact schema and deployment remain open |

**Current checkpoint (2026-11-25):** §32.51 defines the provider-neutral payment contracts and reconciliation MVP boundary; §32.52 defines the persistence model and capability-registry structure; §32.53 now narrows these into aggregate boundaries, lifecycle contracts, database-enforceable invariants, concurrency/idempotency, replay, Offline-First synchronization, adapter compatibility, and reconciliation closure rules. Next: define the capability-verification evidence model and provider-neutral persistence contract-test matrix before provider-specific integration.


| 2026-11-25 | Defined capability verification evidence hierarchy, scoped assertions, evidence quality/provenance, downgrade and adapter activation gates | SYSTEM_ARCHITECTURE.md §32.54; OPEN_DECISIONS.md §54 | Proposed architecture; evidence authority, expiry, persistence, and governance remain open |
| 2026-11-25 | Defined executable provider-neutral contract-test specification, canonical outcomes, fixture requirements, financial invariants, blocker gates, and test-run evidence | SYSTEM_ARCHITECTURE.md §32.55; OPEN_DECISIONS.md §55 | Proposed test architecture; test framework, simulator, CI and production test policy remain open |
| 2026-11-25 | Defined provider-neutral schema/aggregate fixture packs, real-database constraint/concurrency tests, migration compatibility, deterministic isolation, and reproducible test manifests | SYSTEM_ARCHITECTURE.md §32.56; OPEN_DECISIONS.md §56 | Proposed persistence test architecture; database engine, schema mapping, test framework and CI topology remain open |

**Current checkpoint (2026-11-25):** §32.54 defines the capability-verification evidence model and scoped assertion lifecycle; §32.55 turns provider-neutral behavior into executable test-case contracts and activation blockers; §32.56 defines deterministic fixture packs and the layered schema/aggregate persistence test strategy, including real-database concurrency and migration compatibility. These are architecture/test specifications only: no test harness, provider adapter, provider pilot, database engine, legal/tax policy, or production integration is claimed. Next: resolve the persistence-baseline decisions needed to implement the real-database schema/aggregate contract suite, then build and run the provider-neutral test harness before selecting a provider.


| 2026-11-25 | Added persistence baseline decision framework separating authoritative server storage, local/offline storage, sync protocol, deployment topology, and ORM/tooling; defined hard gates and proof-spike evidence | SYSTEM_ARCHITECTURE.md §32.57; OPEN_DECISIONS.md §57 | No database/ORM selected; PostgreSQL and SQLite are evaluation candidates only |
 
**Current checkpoint (2026-11-25):** §32.54–§32.56 specify capability evidence, executable provider-neutral test contracts, and schema/aggregate fixture strategy. §32.57 now separates the persistence decisions that must be evaluated independently: authoritative server database, local/offline storage, synchronization, deployment topology, and ORM/migration tooling. No engine or ORM is approved. Next: turn the §32.57 hard gates into a concrete proof-spike plan and compare candidate server/local engines using real transaction, concurrency, isolation, encryption, backup/restore, and offline-recovery evidence. Only after that gate should the approved baseline and production schema be established.


| 2026-11-25 | Defined the persistence proof-of-capability plan: server-side atomicity/idempotency/concurrency/isolation/recovery and separate local/offline encryption/sync/crash/upgrade tests; added hard-gate outcomes and reproducible evidence package | SYSTEM_ARCHITECTURE.md §32.58; OPEN_DECISIONS.md §58 | Plan only; no candidate tested or approved and no benchmark results claimed |

**Current checkpoint (2026-11-25):** §32.54–§32.56 define capability evidence, provider-neutral test contracts, and schema/aggregate fixtures; §32.57 separates authoritative server persistence, local/offline storage, synchronization, deployment, and ORM/tooling decisions; §32.58 maps the persistence hard gates to a reproducible proof-of-capability plan. Server and local proof are explicitly independent. No database, local encryption product, ORM, provider, production schema, or deployment topology is approved. Next: define candidate shortlist, workload/SLO assumptions, test ownership, and local data threat model; execute the isolated proof spike and publish immutable evidence before making the persistence decision.


| 2026-11-25 | Defined workload archetypes for small retail, wholesale, and multi-branch organizations; separated interactive, bulk, background, close/reporting, and offline-sync loads; specified storage-growth, SLO, noisy-neighbor, correctness-under-load, and capacity-envelope methodology | SYSTEM_ARCHITECTURE.md §32.59; OPEN_DECISIONS.md §59 | Framework only; no market averages, numeric SLOs, support limits, benchmarks, or engine selection claimed |

**Current checkpoint (2026-11-25):** §32.54–§32.56 define capability evidence, provider-neutral test contracts, and schema/aggregate fixtures; §32.57 separates persistence decisions; §32.58 defines the server and local proof-of-capability plan; §32.59 defines workload archetypes and measurable capacity/performance dimensions. W1 small retailer, W2 wholesale/high-document merchant, and W3 multi-branch organization are test shapes, not assumed market averages. No numeric SLO, capacity envelope, database, ORM, provider, or deployment topology is approved. Next: collect representative product workload inputs, agree provisional SLO/RPO/RTO and support envelopes, then create reproducible benchmark fixtures and compare candidate engines under equivalent correctness and durability guarantees.


| 2026-11-25 | Specified reproducible W1/W2/W3 benchmark scenarios, operation catalogue, workload mixes, deterministic synthetic fixtures, concurrency cases, independent correctness oracle, metrics, test stages, and immutable result artifacts | SYSTEM_ARCHITECTURE.md §32.60; OPEN_DECISIONS.md §60 | Specification only; no benchmark run, production SLO, capacity limit, or candidate decision claimed |

**Current checkpoint (2026-11-25):** §32.54–§32.56 define provider capability evidence and persistence test contracts; §32.57–§32.58 separate persistence choices and specify proof gates; §32.59–§32.60 define workload profiles and reproducible benchmark scenarios; §32.61–§32.62 define canonical benchmark artifacts, value/status semantics, independent golden financial cases and initial acceptance gates. §32.63 defines layered structural, referential, integrity, financial-semantic, evidence and comparison validation. §32.64 now proposes field-level contracts for all nine artifacts, a shared identity vocabulary, command/attempt/idempotency/effect semantics, environment evidence, metric/oracle/result fields and a cross-file consistency matrix. This remains design only: no schema, validator, fixture bundle, harness, benchmark run, database, ORM, production accounting policy, tax treatment, SLO, hardware profile or capacity limit is implemented or selected. Next: review the field-level crosswalk and decide authoritative schema/fixture repository and contract owners; then draft JSON Schema and golden artifacts only after that gate. Inventory remains an independent active design workstream.


| 2026-11-25 | Proposed versioned benchmark manifest/result contracts, independent financial oracle, fair candidate comparison gates, immutable evidence rules, and initial smoke/functional boundary | SYSTEM_ARCHITECTURE.md §32.61; OPEN_DECISIONS.md §61 | Design proposal only; schemas, harness, tests, and database selection remain open |


| 2026-11-25 | Defined canonical benchmark artifact contracts, JSON/NDJSON value and status rules, illustrative manifest/result instances, command/outcome identity, independent allocation and synthetic journal golden cases, G01–G12 catalogue, and fail-closed smoke/functional acceptance gates | SYSTEM_ARCHITECTURE.md §32.62; OPEN_DECISIONS.md §62 | Proposed contract design only; schemas, harness, execution, candidate selection and production accounting policy remain open |


| 2026-11-25 | Decomposed benchmark validation into structural, cross-artifact, integrity, financial-semantic, evidence and comparison layers; defined non-recursive bundle digest handling, oracle independence, fail-closed outcomes, compatibility rules and V01–V12 mutation cases | SYSTEM_ARCHITECTURE.md §32.63; OPEN_DECISIONS.md §63 | Validation design only; repository authority, schemas, validator and harness remain open |


| 2026-11-25 | Defined proposed field-level contracts and identity semantics for all nine benchmark artifacts, plus cross-file consistency matrix and contract-freeze gate | SYSTEM_ARCHITECTURE.md §32.64; OPEN_DECISIONS.md §64 | Contract proposal only; schemas, validators, repository authority and harness remain open |


| 2026-11-25 | Produced a complete proposed field-level crosswalk for all nine benchmark artifacts, shared primitives, conditionality, semantic checks, G01–G12/V01–V12 coverage, compatibility rules, Draft 2020-12 readiness assessment, and repository-authority options | SYSTEM_ARCHITECTURE.md §32.65; OPEN_DECISIONS.md §65 | Crosswalk proposal only; contract freeze, repository authority, schemas, validators, harness and benchmark execution remain open |

**Current checkpoint (2026-11-25):** §32.64 established canonical artifact fields and cross-file identity semantics. §32.65 now maps all nine artifacts to proposed JSON representations, required/conditional rules, constraints, semantic validation and golden/mutation coverage. Draft 2020-12 is structurally feasible for most fields, but authoritative schema implementation is blocked by unresolved status vocabularies, object closure, identity/precision bounds, correlation semantics, environment evidence requirements, percentile evidence, canonicalization interoperability and bundle-finalization topology. Repository authority remains undecided; the recommendation is to defer a new repository and retain accounting as the current documentation authority without designating a permanent schema repository. No schemas, validators, harness, benchmark, database/ORM, production accounting policy, tax treatment, SLO or capacity limit has been implemented or selected. Inventory remains an independent active design workstream. Next: resolve the freeze blockers and consolidate status/identity/time/decimal/bundle registries before drafting non-authoritative JSON Schema review files.


| 2026-11-25 | Consolidated status dimensions, execution/command terminality, identity scopes and retention principles, correlation optionality, UTC/monotonic time semantics, exact decimal lexical rules, and non-circular two-phase bundle finalization; added G13–G16/V13–V21 | SYSTEM_ARCHITECTURE.md §32.66; OPEN_DECISIONS.md §66 | Reconciliation proposal only; owner approvals, canonicalization vectors, precision/retention bounds, repository authority and implementation remain open |

**Current checkpoint (2026-11-25):** §32.66 reconciles the status vocabularies into independent dimensions; separates command outcomes from run lifecycle; proposes optional correlation_id; defines wall-clock versus stream/causal/monotonic ordering; specifies exact decimal-string/scale semantics; and resolves the result/index digest cycle through a two-phase immutable bundle publication with a detached root envelope. These are proposals, not frozen contracts. Exact operation transition tables, ID/URN registry, idempotency retention, precision ceilings, clock thresholds, JCS/NDJSON interoperability, signature/trusted timestamp policy and repository authority remain open. No schema, validator, harness, database/ORM, production accounting policy, tax treatment, SLO, capacity limit or benchmark has been implemented or selected. Inventory remains an independent active design workstream. Next: §32.67 registry catalogue and canonical test-vector matrix, followed by a consistency audit across §§32.61–32.66.


| 2026-11-25 | Added proposed registries for statuses, operations, identifiers, currencies/scales, metrics, units, canonicalization, bundle profiles and failure codes; added decimal/time/ID vectors, JCS J01–J04, NDJSON N01 and bundle-root B01; reconciled §§32.61–32.66 | SYSTEM_ARCHITECTURE.md §32.67; OPEN_DECISIONS.md §67 | Candidate vectors only; independent cross-language verification, registry ownership, precision/retention bounds, repository authority and contract freeze remain open |

**Current checkpoint (2026-11-25):** §32.67 provides a proposed registry catalogue and candidate vectors for status/ID/URN, decimal/currency scale, timestamps/stream ordering, canonical JSON, NDJSON and two-phase bundle-root construction. JCS/NDJSON/root digests require independent reproduction by at least two implementations before approval. The section reconciles lifecycle versus terminal result status, optional correlation metadata and detached bundle attestation with §§32.61–32.66. Registry governance, bounds, retention, clock thresholds, signature/trusted-time policy and repository authority remain open. No schema, validator, harness, database/ORM, production accounting policy, tax treatment, SLO, capacity limit or benchmark has been implemented or selected. Inventory remains an independent active design workstream. Next: §32.68 line-by-line consistency audit and independent vector verification plan.


| 2026-11-26 | Performed §32.68 cross-file consistency audit; verified J01–J04, N01 and B01 digests/byte lengths; found and recorded the proposed schema URN namespace mismatch between §§32.62 and 32.67; defined independent verification and freeze blockers | SYSTEM_ARCHITECTURE.md §32.68; OPEN_DECISIONS.md §68 | Audit proposal only; namespace, registry ownership, operation transitions, retention, precision, clock thresholds, cross-language verification, publication/signature policy, repository authority and reviewers remain open |

**Current checkpoint (2026-11-26):** §32.68 confirms the documented canonical-byte SHA-256 vectors are internally reproducible and identifies one concrete proposal-level inconsistency: §32.62 and §32.67 use different benchmark schema URN prefixes. Neither is authoritative. The next stage is §32.69: non-authoritative cross-file field matrix and contract-freeze checklist. No schema, validator, harness, database/ORM, production accounting policy, tax treatment, SLO, capacity limit or benchmark has been implemented or selected.


| 2026-11-26 | Produced §32.69 non-authoritative cross-file contract matrix covering artifact ownership, identity/reference classes, status/time/decimal/digest semantics, conditional applicability, ten cross-file conflicts and a contract-freeze checklist | SYSTEM_ARCHITECTURE.md §32.69; OPEN_DECISIONS.md §69 | Design review only; namespace, correlation optionality, envelope timestamps, lifecycle/result semantics, bundle finalization, precision/currency, ID profiles, bundle profiles, result precedence, reviewers and repository authority remain open |

**Current checkpoint (2026-11-26; after §32.69):** The work has advanced from the §32.68 consistency audit to a detailed nine-artifact cross-file matrix and freeze checklist. The matrix distinguishes source ownership from downstream references/derivations and maps run/artifact/command/attempt/idempotency/outcome/effect/correlation identities; independent status dimensions; wall-clock, stream sequence and monotonic time; exact decimal/currency/scale; digest scope; and suite-conditional fields. Ten retained or newly explicit cross-file issues (CF-01–CF-10) are registered in OPEN_DECISIONS.md §69. The two URN prefixes remain deliberately unresolved; correlation optionality and bundle finalization wording require owner confirmation. No implementation, authoritative schema, registry release, validator, harness, benchmark, database/ORM, production journal policy, tax treatment, SLO or capacity limit has been selected or completed. Next: review and resolve CF-01/CF-02, then the envelope/finalization group CF-03–CF-06; proceed to the remaining owner decisions and independent freeze checklist. Inventory remains an independent active design workstream.


| 2026-11-26 | Completed §32.70 standards-informed review of CF-01/CF-02; clarified URN registration requirement, JSON Schema canonical URI distinction, correlation semantics, registry governance roles/lifecycle and freeze evidence | SYSTEM_ARCHITECTURE.md §32.70; OPEN_DECISIONS.md §70 | Recommendations only; identifier authority/domain control, correlation confirmation, named governance assignments, CF-03–CF-10 and contract freeze remain open |

**Current checkpoint (2026-11-26; after §32.70):** §32.70 did not choose either competing URN. RFC 8141 means a URN-shaped string is not an authoritative URN without registered NID/namespace governance; JSON Schema 2020-12 allows a canonical `$id` URI that need not be a retrievable URL. Recommendation is a controlled-domain HTTPS identifier if organizational control is confirmed, otherwise deliberate evaluation of formal URN registration. CF-02 recommendation is optional correlation metadata that never replaces command/attempt/idempotency/effect/causation identity. Logical registry roles, immutable lifecycle and compatibility controls are proposed but not assigned/approved. No registry/schema/validator/harness/benchmark/implementation has been created. Next: obtain identifier-authority evidence and confirm correlation optionality; then review CF-03–CF-06 together. Inventory remains an independent active design workstream.


| 2026-11-26 | Reconciled proposed artifact-specific timestamps, append-only lifecycle versus terminal result, stable bundle-index references, two-phase payload/index finalization and detached non-recursive root binding | SYSTEM_ARCHITECTURE.md §32.71; OPEN_DECISIONS.md §71 | Architecture proposal only; CF-03–CF-06 remain open/proposed; no schema, validator, harness, signature policy or implementation authorized |

**Current checkpoint (2026-11-26; after §32.71):** CF-03–CF-06 now have a unified candidate contract topology. Timestamp semantics distinguish artifact creation, event/request, observation/sample, record/ingestion, stream sequence and monotonic duration; result.json is proposed to contain only terminal execution status, while any lifecycle history remains a separate append-only, profile-controlled stream; terminal execution is independent from bundle publication/finalization. The proposed finalization flow freezes payload artifacts (including the terminal result), computes payload digests, constructs and digests bundle-index.json, derives a non-recursive canonical root statement, and creates a detached publication envelope outside the digest scopes it binds. bundle_index_ref remains a stable locator/version and is never back-patched with a final digest. These are proposals, not approved contracts. Timestamp requiredness/precision, lifecycle-stream necessity, locator semantics, exact root preimage/envelope fields, publication atomicity, signature/trusted-time policy and responsible approvers remain open. No schema, registry release, validator, harness, benchmark, database/ORM, production journal policy, tax treatment, SLO or capacity limit has been implemented or selected. Inventory remains an independent active design workstream.

**Next checkpoint:** §32.72 — adversarial finalization and timestamp/lifecycle mutation matrix, mapped to G01–G16 and V01–V21. This remains contract review; do not draft authoritative schemas or begin implementation before the applicable freeze approvals.


| 2026-11-26 | Built §32.72 adversarial finalization and timestamp/lifecycle mutation matrix A72-01–A72-24; cross-mapped G01–G16 and V01–V21; reconciled root preimage with §32.66 and validation layers with §32.63 | SYSTEM_ARCHITECTURE.md §32.72; OPEN_DECISIONS.md §72 | Test-design proposal only; no tests executed, no schemas/validator/harness/publication service implemented; publication, lifecycle, clock and retention rules remain open |

**Current checkpoint (2026-11-26; after §32.72):** The architecture now has local adversarial scenarios for inventory closure, payload/index/root/envelope tampering, self-reference, stable locator substitution, partial publication, false finalized claims, supersession overwrite, independent status gates, lifecycle ordering, clock precision/semantics/monotonicity, unknown outcomes, canonicalization ambiguity and cross-layer failure laundering. The matrix preserves G01–G16 and V01–V21 meanings and adds only local A72-* scenario labels, not global test IDs. It reconciles the detailed §32.66 root preimage (index schema/version, index digest, canonicalization profile/version and sorted artifact descriptors) with §32.71's detached-envelope boundary, and retains §32.63's L0–L6 validation separation. No tests were run; no schema, validator, harness, fixture, publication/signing service, database/ORM, production journal policy, tax treatment, SLO or capacity limit has been implemented or approved. Open decisions include publication atomicity/recovery, locator trust/versioning, root preimage approval, detached publisher authentication, lifecycle stream/transition rules, clock/monotonic semantics, supersession retention/redaction and verifier trust bootstrap. Inventory remains an independent active design workstream.

**Next checkpoint:** §32.73 — publication/recovery trust boundary and evidence-retention model, including producer versus storage/repository versus independent verifier authority, partial uploads, retries, concurrent publication, supersession, retention and privacy-preserving redaction. Continue contract review only; no implementation before relevant owner approvals.


| 2026-11-26 | Defined the proposed publication/recovery trust boundary across Producer, Storage/Repository and Independent Verifier; specified logical atomic visibility, idempotent retries, crash recovery, concurrency conflict handling, immutable supersession lineage and evidence retention/redaction controls | SYSTEM_ARCHITECTURE.md §32.73; OPEN_DECISIONS.md §73 | Architecture proposal only; storage primitive, role independence, trust bootstrap, retention/legal-hold policy and implementation remain open |

**Current checkpoint (2026-11-26; after §32.73):** §32.73 separates producer assertions, storage receipt/preservation evidence and independent verifier findings. It proposes staged immutable uploads with a single logical commit/visibility point, pinned object versions, idempotent same-input retries, conflict on key reuse with changed inputs, recovery after lost acknowledgements, and explicit behavior for concurrent finalizers. Corrections/redactions create new immutable publications with predecessor lineage; they never overwrite historical evidence. Retention is evidence-class-specific, with legal hold, deletion completeness, privacy review of hashes/identifiers and redacted derivatives treated as explicit controls. No storage product, atomicity primitive, trust/key/signature profile, retention duration, legal policy or service has been selected or implemented. Next: §32.74 should consolidate assurance classes, role-collision risks, trust-bootstrap failures, commit primitive proof obligations and retention/redaction dependencies into a control-ownership matrix. Inventory remains an independent active design workstream.


| 2026-11-26 | Consolidated §§32.61–32.73 into proposed E0–E7 assurance classes, a control-ownership matrix, role-collision analysis, trust-bootstrap failure matrix, commit proof obligations and retention/redaction dependency matrix | SYSTEM_ARCHITECTURE.md §32.74; OPEN_DECISIONS.md §74 | Architecture proposal only; assurance vocabulary, owners, trust bootstrap, commit primitive, recovery, lineage, retention/privacy and proof gates remain open |

**Current checkpoint (2026-11-26; after §32.74):** §32.74 converts the publication/recovery design into a claim-scoped assurance model: received, integrity-preserved, authenticated origin, structurally valid, semantically valid, reproducible, published/sealed and comparison-eligible are explicitly separated. It assigns proposed control ownership and independent challenge points, analyzes role collisions, enumerates trust-bootstrap failures, and defines proof obligations for atomic visibility, conditional commit, idempotent retry, changed-input conflict, version pinning, crash recovery, retention/hold ordering, supersession safety, read consistency and audit completeness. Retention/redaction dependencies are also made explicit. These are not approved registry values or implementation contracts. Next: §32.75 should perform a final cross-section reconciliation of §§32.61–32.74 and identify the smallest explicit owner-decision set needed before authoritative contract artifacts are drafted. Inventory remains an independent active design workstream.


| 2026-11-26 | Completed §32.75 final cross-section reconciliation of §§32.61–§32.74; separated proposal-level resolutions from owner decisions; collapsed the backlog into eight dependency-ordered freeze gates F1–F8; identified implementation/technology/legal items that can be deferred without blocking the first contract freeze | SYSTEM_ARCHITECTURE.md §32.75; OPEN_DECISIONS.md §75 | Reconciliation proposal only; F1–F8 remain unapproved owner decisions; no schema, registry, validator, harness, benchmark, database/ORM, production accounting policy, tax treatment, SLO or capacity limit approved |

**Current checkpoint (2026-11-26; after §32.75):** §§32.61–§32.74 are now reconciled as one dependency chain. The architecture distinguishes what is already coherent by proposal from what still requires explicit owner approval. The previous backlog is collapsed into F1 Contract Authority & Identity, F2 Shared Semantic Vocabulary, F3 Canonical Evidence Encoding, F4 Finalization & Integrity, F5 Trust & Assurance, F6 Publication & Recovery, F7 Retention/Lineage/Privacy, and F8 Conformance & Comparison. Implementation technology, database/ORM, storage vendor, production SLO/capacity, optional stronger attestation technology, legal retention durations and benchmark execution can be deferred when excluded explicitly by the first frozen profile. No owner decision is implied by §32.75. Next: obtain/record the F1–F3 owner decisions, then freeze the corresponding semantic substrate before drafting authoritative review artifacts. Inventory remains an independent active design workstream.


| 2026-11-26 | Converted F1 Contract Authority & Identity into a finite decision packet: authority roles, namespace recommendation, identity-class separation, producer uniqueness, correlation semantics, registry lifecycle and nine F1 exit criteria | SYSTEM_ARCHITECTURE.md §32.76; OPEN_DECISIONS.md §76 | Proposal/decision packet only; F1-01..F1-09 remain open and unapproved; PRODUCT_DECISIONS.md unchanged |

**Current checkpoint (2026-11-26; after §32.76):** F1 is no longer a broad conceptual backlog. It is a bounded nine-item owner decision set covering identifier authority, registry/release authority, producer namespace, identity classes, correlation, role independence, registry lifecycle, historical version resolution and compatibility authority. The recommended direction preserves accounting independence from PinMarket and implementation technology. Next: resolve F1-01..F1-09; in parallel, prepare the F2 Shared Semantic Vocabulary packet without silently treating F1 recommendations as approved.


| 2026-11-26 | Prepared §32.77 F2 Shared Semantic Vocabulary decision packet: orthogonal status dimensions, terminality/uncertainty, lifecycle, time, missing-value, decimal/currency, idempotency and error semantics; recorded ten owner decisions | SYSTEM_ARCHITECTURE.md §32.77; OPEN_DECISIONS.md §77 | Proposal only; F2-01..F2-10 remain open; no universal enum, wire schema, numeric ceiling, journal/tax policy or implementation approved |

**Current checkpoint (2026-11-26; after §32.77):** F2 is decomposed into ten owner decisions. The key architecture rule is that command execution, logical command disposition, business outcome, durable effect, evidence validation, publication, comparison eligibility and applicability are orthogonal. Time concepts, exact decimal/currency semantics, idempotency and error handling are separately defined but not frozen. F1 remains open and no F1/F2 recommendation is an approved product decision. Next: owner review of F1 and F2; prepare F3 Canonical Evidence Encoding only as a dependent proposal until semantic prerequisites are approved.


| 2026-11-26 | Completed §32.78 adversarial reconciliation for F2: 24 collision scenarios, 12 candidate invariants, cross-domain dependency findings and technology-neutral proof obligations | SYSTEM_ARCHITECTURE.md §32.78; OPEN_DECISIONS.md §78 | Analysis only; F1 and F2 remain open; no semantic enum, numeric policy, schema, harness or implementation approved |

**Current checkpoint (2026-11-26; after §32.78):** F2's semantic vocabulary has been challenged against 24 adversarial cases. The highest-risk collisions are command versus durable effect under lost acknowledgements, idempotency versus changed input/expiry, event time versus stream order/snapshot freshness, exact decimal value versus rounding/encoding, currency conversion versus source-value preservation, and verifier applicability versus unsupported checks. Twelve candidate invariants and technology-neutral proof obligations are recorded. Next: §32.79 consolidates F2 into a bounded owner decision packet and separates semantic choices from F3 canonical encoding. F1 remains open; no owner approval is implied.


| 2026-11-26 | Consolidated F2 into eight owner decision groups and specified the F2 semantic / F3 deterministic-encoding boundary | SYSTEM_ARCHITECTURE.md §32.79; OPEN_DECISIONS.md §79 | Decision packet only; all G1–G8 remain proposed/open; F1 remains open; no enum/schema/canonical encoding or accounting policy approved |

**Current checkpoint (2026-11-26; after §32.79):** F2-01…F2-10 are grouped into G1 state/terminality, G2 idempotency/uncertain effects, G3 cancellation/compensation/reversal, G4 time/history/snapshots, G5 decimal/rounding, G6 currency/conversion, G7 missingness/applicability and G8 error taxonomy/cross-domain disposition. F2 meaning is explicitly separated from F3 encoding. Next: §32.80 builds a traceability/coverage matrix mapping all groups to the 24 C78 adversarial scenarios, 12 I78 candidate invariants and proof obligations; identify any gaps before owner review. PRODUCT_DECISIONS.md remains unchanged.


| 2026-11-26 | Mapped G1–G8 to F2-01…F2-10, all C78-01…C78-24, I78-01…I78-12 and proof obligations; identified seven mandatory gaps | SYSTEM_ARCHITECTURE.md §32.80; OPEN_DECISIONS.md §80 | Traceability complete at identifier level; proof depth incomplete; F1/F2 open; no implementation authorized |

**Current checkpoint (2026-11-26; after §32.80):** All 24 C78 scenarios and 12 candidate invariants now map to the eight F2 groups, but identifier coverage is not proof completeness. Seven mandatory gaps remain before F2 freeze: idempotency expiry/replay (P80-04), cancellation/compensation races (P80-06), decimal overflow (P80-10), error taxonomy/provider mapping (P80-16), cross-replica key scope/F1 authority (P80-18), profile-specific missingness (P80-21), and operation retry-safety matrix (P80-22). Jurisdiction-specific currency/legal catalog work is deferred with an explicit owner. Next: §32.81 creates adversarial supplements for the mandatory gaps. PRODUCT_DECISIONS.md remains unchanged.


| 2026-11-26 | Added 41 numbered adversarial scenarios across six scenario-bearing F2 gaps plus the P80-22 retry-class matrix, retry-class matrix and cross-gap interaction review | SYSTEM_ARCHITECTURE.md §32.81; OPEN_DECISIONS.md §81 | Proof designs only; all seven gaps remain open; F1/F2 remain open; no runtime policy or implementation approved |

**Current checkpoint (2026-11-26; after §32.81):** P80-04/P80-06/P80-10/P80-16/P80-18/P80-21/P80-22 now have 41 uniquely numbered local adversarial cases S81-01…S81-41. Cross-gap interactions include expiry with uncertain effects, cancellation with retry, duplicate compensation, decimal overflow with changed-input replay, unknown provider errors, namespace rotation/offline outbox, redaction/missingness and provider dedupe expiry. The operation retry matrix distinguishes read-only, idempotent, non-idempotent, conditionally idempotent, compensatable, local transaction, outbox/inbox and unknown operations. These are proposed proof designs, not executed tests; all seven gaps remain open. Next: §32.82 cross-gap consistency review and a consolidated owner approve/defer/reject sheet. PRODUCT_DECISIONS.md remains unchanged.


| 2026-11-26 | Completed §32.82 cross-gap consistency review; verified 41 unique S81 scenarios; defined candidate first conformance/evidence-profile boundaries and consolidated F1/F2 approve/defer/reject owner decisions | SYSTEM_ARCHITECTURE.md §32.82; OPEN_DECISIONS.md §82 | Review and decision packet only; F1/F2 remain open; first profile not frozen; no schema, validator, runtime policy, provider retry behavior, production posting rule, tax treatment or implementation authorized |

**Current checkpoint (2026-11-26; after §32.82 and F1-01 disposition):** The seven mandatory F2 gaps have been reconciled across identity/idempotency/expiry, provider deduplication, error/retry authorization, cancellation/compensation, decimal/fingerprint semantics, missingness/redaction, time/retention, external effect versus local posting, provider mapping history and offline/multi-device identity. The §32.81 catalogue contains 41 unique S81-01…S81-41 scenarios; P80-22 is a retry-class matrix, not another numbered range. The candidate first profile still excludes global producer uniqueness, exactly-once external execution, unverified provider guarantees, frozen schemas/enums/canonical bytes, universal numeric/rounding/currency rules, production journal mapping, tax/legal conclusions and production payment execution.

**F1-01 disposition (2026-11-26):** The owner approved PinMarket organization-level governance ownership for the ecosystem namespace and official registry authority, explicitly not the Marketplace application and not a competing Accounting namespace authority. Accounting, Inventory, Marketplace, Logistics and future products remain independent bounded contexts; governance does not create runtime/database coupling or transfer private business-data ownership. F1-01 is partially approved only: concrete URI/domain, proof of durable organizational control, custody/renewal/recovery/transfer arrangements and named operational roles remain deferred. No authoritative identifier may be minted yet. F1-02 is now approved at governance-model level: PinMarket organization owns the official Registry; maintenance is separated from release approval; official releases require recorded authorized approval after independent review and are immutable. Detailed role-collision rules (F1-06), lifecycle (F1-07), compatibility authority (F1-09), staffing and technical enforcement remain open. F1-03 is now partially approved at the foundational identity-boundary level: every independently writable installation/replica has its own stable, non-recycled producer identity; ambiguous concurrent clone/restore reuse is prohibited; when exclusive continuity is unproven, a new identity with predecessor lineage is required. Identifier generation, global uniqueness assurance, offline clone detection, trust and full lifecycle remain open. F1-07…F1-09 and F2-G1…G8 remain open; F1-05 is approved at semantic boundary/non-authority level and F1-06 is now approved at governance-policy level. F1-04 is approved at semantic identity-class and non-collision-invariant level: Contract, Schema, Profile, Registry Release, Producer, Run, Command, Attempt, Idempotency Key, Outcome, Effect, Artifact and Publication are distinct classes; Lineage is primarily typed relationships; Correlation is optional tracing metadata. Explicit uniqueness scopes, stable Command across retries, distinct Attempts, independent Effect identity and exact immutable definition resolution are approved. Identifier formats/generation, global uniqueness, detailed idempotency/retry/retention policies, state vocabularies and canonical encoding remain open. F1-05 proposal is documented in SYSTEM_ARCHITECTURE.md §32.87 and OPEN_DECISIONS.md §88: distinguish Correlation ID, Trace ID, Span/Activity ID and typed causation references; correlation is optional by default and has no identity, causation, ordering, deduplication or authorization authority. The owner approved F1-05 at semantic boundary/non-authority level on 2026-11-26. Technical representation, trace protocol, causal vocabulary, and operational controls remain open. F1-06 owner disposition is recorded in PRODUCT_DECISIONS.md §24, SYSTEM_ARCHITECTURE.md §32.88, and OPEN_DECISIONS.md §90.1: Option A approved with four binding Tier C constraints. F1-06 is closed at the semantic governance-policy level; named mandates, operational risk classification, emergency runbooks and technical enforcement remain open. Next: prepare the F1-07 Registry lifecycle decision packet. The benchmark/evidence-contract work does not replace the separate Accounting Core Journal Posting Patterns workstream.

**GitHub update record (2026-11-26):** SYSTEM_ARCHITECTURE.md §32.82 was committed as c6a6bd606d288475c25ac6596f4b9617771af237; OPEN_DECISIONS.md §82 was committed as 52f1f804d4e33738f6e87b84193f4748091ec8c2. This roadmap entry is recorded in the subsequent commit after those two updates.

| 2026-11-26 | Recorded owner disposition for F1-01: PinMarket organization-level namespace/registry governance approved; concrete URI and durable-control evidence deferred | PRODUCT_DECISIONS.md §19; SYSTEM_ARCHITECTURE.md §32.83; OPEN_DECISIONS.md §83 | F1-01 partially approved only; no authoritative URI/identifier or registry release authorized; F1-02…F1-09 and F2 remain open |

**GitHub update record (2026-11-26):** PRODUCT_DECISIONS.md §19 committed as 247477ae9ba64991ae52c81fee655bc7de5286c2; OPEN_DECISIONS.md §83 committed as b7873b3a83ac0dca611ab36890730925d00668db; SYSTEM_ARCHITECTURE.md §32.83 committed as 5fe6cee8843db6d0b7ce69f4de803973156812ae. This roadmap checkpoint is recorded in the following commit.

| 2026-11-26 | Recorded owner approval for F1-02: PinMarket organization owns the official Registry; maintenance and release approval are distinct; independent review and attributable approval are required; releases are immutable | PRODUCT_DECISIONS.md §20; SYSTEM_ARCHITECTURE.md §32.84; OPEN_DECISIONS.md §84 | F1-02 approved at governance-model level; F1-06/F1-07/F1-09 details and operational enforcement remain open; no production Registry or publication authorized |

**GitHub update record (2026-11-26):** PRODUCT_DECISIONS.md §20 committed as 4a3d3f51ade4ad09cd8883b238c67dc75bb544ce; OPEN_DECISIONS.md §84 committed as 4373221c97e90ba7d4ada7ab7421a84f18dd2c2f; SYSTEM_ARCHITECTURE.md §32.84 committed as 8b162c9f7eeb20e51282ed5dd4195a862e2a9379. This roadmap checkpoint is recorded in the following commit.

| 2026-11-26 | Recorded partial owner approval for F1-03 producer identity boundary: stable non-recycled identity per independent writer; no ambiguous concurrent clone/restore reuse; new identity with predecessor lineage where exclusive continuity is unproven | PRODUCT_DECISIONS.md §21; SYSTEM_ARCHITECTURE.md §32.85; OPEN_DECISIONS.md §85 | F1-03 partially approved; identifier construction, global uniqueness assurance, offline clone detection, trust and full lifecycle remain open; no implementation authorized |

**GitHub update record (2026-11-26):** PRODUCT_DECISIONS.md §21 committed as b03e6e662b1302e4f8f92b4b22a5e9a2808c2fd2; OPEN_DECISIONS.md §85 committed as 7edf9c08157015a91b78a7285ef18309fb876359; SYSTEM_ARCHITECTURE.md §32.85 committed as 53fc3a5682443b388823a04a2fecad04d954370f. This roadmap checkpoint is recorded in the following commit.

| 2026-11-26 | Prepared F1-04 identity-class separation proposal with explicit non-collision rules, uniqueness-scope requirements, typed lineage, and adversarial proof cases | SYSTEM_ARCHITECTURE.md §32.86; OPEN_DECISIONS.md §86 | Proposal only; owner approval pending; no identifier format, global uniqueness, schema, canonical encoding, or runtime implementation approved |

**GitHub update record (2026-11-26):** SYSTEM_ARCHITECTURE.md §32.86 committed as aa3d58b73160954ca8b6acd3e481a8468e89fc00; OPEN_DECISIONS.md §86 committed as 558d879f1339090f40bd34354369ec3717a4f846. This roadmap checkpoint is recorded in the following commit.

| 2026-11-26 | Recorded owner approval for F1-04 semantic identity classes and non-collision rules | PRODUCT_DECISIONS.md §22; SYSTEM_ARCHITECTURE.md §32.86.6; OPEN_DECISIONS.md §87 | F1-04 approved at semantic level; formats, generation, global uniqueness, detailed idempotency/retry policy, state vocabularies and canonical encoding remain open; no implementation authorized |

**GitHub update record (2026-11-26):** PRODUCT_DECISIONS.md §22 committed as b3e97da0839f6a96608585da6f35f7c8cf7b7971; OPEN_DECISIONS.md §87 committed as 93dbf8c85f3a19a4b70a342d33649f75208ed1bc; SYSTEM_ARCHITECTURE.md §32.86.6 committed as 683948e8c661dafd59f74c11cbaf86de5957c58f. Status-table alignment commits are recorded after read-back verification.

| 2026-11-26 | Prepared F1-05 correlation/trace/causation boundary proposal, including optionality, non-authority rules, privacy minimization and adversarial proof cases | SYSTEM_ARCHITECTURE.md §32.87; OPEN_DECISIONS.md §88 | Proposal only; owner approval pending; no schema, trace protocol, causal vocabulary or implementation approved |

| 2026-11-26 | Recorded owner approval for F1-05 correlation/trace/causation semantic boundaries | PRODUCT_DECISIONS.md §23; SYSTEM_ARCHITECTURE.md §32.87.5; OPEN_DECISIONS.md §89 | F1-05 approved at semantic/non-authority level; schema, trace protocol, causal vocabulary, operational controls and implementation remain open |

**GitHub update record (2026-11-26):** PRODUCT_DECISIONS.md §23 committed as fbe02f310ca1328678e3f4fe0bd33b55288a47d5; OPEN_DECISIONS.md §89 committed as d72241ea225f13c543aaa4a8293f40e72aaa9b88; SYSTEM_ARCHITECTURE.md §32.87.5 committed as 69906149df4a27a9471c47dc911e2dfa87bf5daf. Summary/status alignment commits are recorded after read-back verification.

| 2026-11-26 | Prepared F1-06 role-collision, act-level independence and assurance-tier proposal with adversarial proof cases | SYSTEM_ARCHITECTURE.md §32.88; OPEN_DECISIONS.md §90 | Proposal only; owner approval pending; no staffing, identity proofing, signing or publication implementation authorized |

**GitHub update record (2026-11-26):** F1-05 approval: PRODUCT_DECISIONS.md §23 commit fbe02f310ca1328678e3f4fe0bd33b55288a47d5; OPEN_DECISIONS.md §89 commit d72241ea225f13c543aaa4a8293f40e72aaa9b88; SYSTEM_ARCHITECTURE.md §32.87.5 commit 69906149df4a27a9471c47dc911e2dfa87bf5daf. Summary/status alignment: OPEN_DECISIONS.md commit dab9b8ef89a42bb88a50d8e81a995faa05b46762; SYSTEM_ARCHITECTURE.md commit 12ea7adfef8d8b58dafd2e678b1162d9566c28b8.

**GitHub update record (2026-11-26):** F1-06 proposal: SYSTEM_ARCHITECTURE.md §32.88 commit 72d59306ba2e5b9f94b18de04e5ad7031d12e409; OPEN_DECISIONS.md §90 commit 00cbbdf11a8f42728cb8c21b92748dc5f1632479. This roadmap checkpoint is recorded in the following commit.
| 2026-11-26 | Recorded owner approval for F1-06 role independence and constrained assurance (Option A with four Tier C restrictions) | PRODUCT_DECISIONS.md §24; SYSTEM_ARCHITECTURE.md §32.88; OPEN_DECISIONS.md §90.1 | F1-06 approved at semantic governance-policy level; F1-07/F1-08/F1-09 remain open; no Registry/publication implementation authorized |

**Current checkpoint (2026-11-26; after F1-06 disposition):** F1-06 is approved as Option A with four binding Tier C constraints. The approval prohibits author self-review/self-approval; preserves separate Reviewer and Approver in Tier R and Tier H; requires three distinct persons in Tier H; limits Tier C to editorial-only, non-normative, non-breaking changes; excludes security, identity, trust, cryptography/evidence assurance, financial meaning, canonicalization, compatibility guarantees and governance/release authority; requires the combined Reviewer/Approver to be independent of the Author and all material candidate/evidence controllers; and disqualifies Tier C whenever impact is reasonably ambiguous. Lack of qualifying independence leaves the candidate draft/deferred. Next: design F1-07 Registry lifecycle. F1-08 historical resolution and F1-09 compatibility authority remain separate open decisions. No named mandates, operational Registry, publication workflow, schema, or implementation is authorized by this approval.
| 2026-11-26 | Prepared F1-07 Registry lifecycle decision packet, separating candidate revisions, immutable releases, lifecycle history, approval/activation, deprecation/retirement and emergency protective disposition | SYSTEM_ARCHITECTURE.md §32.89; OPEN_DECISIONS.md §91 | Proposal only; owner approval pending; F1-08/F1-09 remain separate; no Registry/publication implementation authorized |

**Current checkpoint (2026-11-26; F1-07/F1-08/F1-09 semantic baselines approved):** F1-07 lifecycle, F1-08 exact historical resolution, and F1-09 compatibility classification/authority have each been approved at semantic level under the user's explicit high-sensitivity decision delegation. F1-01 concrete namespace/URI and durable-control evidence remain deferred; F1-06/F1-07/F1-08/F1-09 operational mandates, evidence formats, risk procedures, trust, retention, publication/replication, and technical enforcement remain open where scoped. No production Registry, schema, publication workflow, or implementation is authorized. Current product-design focus returns to Accounting Core journal posting patterns and cross-domain financial recognition, while Inventory/Warehouse and PinMarket integration remain separate workstreams.

**GitHub update record (2026-11-26; F1-06 owner approval and cross-document alignment):** PRODUCT_DECISIONS.md §24 and §20 alignment: commit bd92c8392c2f82dfae3b660e57c9e54d35facde1; SYSTEM_ARCHITECTURE.md §§32.88–32.89 and F1-06 status alignment: commit c269c90c247d9728aaaf4ef6033c8ff8863110b9; OPEN_DECISIONS.md §§90.1–91 and F1-06 index alignment: commit f0bd559758fa1857e0f63e562be3ae8319aae60a. The preceding Roadmap checkpoint and F1-07 proposal log were committed as 68fb9f29203d30e1b8e3a6c09e4127dae3676883.
| 2026-11-26 | Recorded owner approval of F1-07 eight-principle Registry lifecycle model; closed semantic decision while preserving detailed mechanics as separate work | PRODUCT_DECISIONS.md §25; SYSTEM_ARCHITECTURE.md §32.89.7; OPEN_DECISIONS.md §91 | F1-07 approved at lifecycle-semantic level; F1-08/F1-09 remain separate; no Registry/publication implementation authorized |

**F1-07 decision checkpoint (2026-11-26):** The lifecycle proposal has been refined to avoid conflating candidate approval with release activation. Candidate revisions and official releases have separate state machines. Approval is bound to an exact digest; immutable release creation/publication and activation are distinct events. Compatible releases may coexist as Active. Emergency precautionary restriction is reversible only after documented independent clearance; confirmed compromise is permanent for that release and replacement requires a new identity. Owner disposition is pending. No technical implementation or production Registry is authorized.


**F1-07 owner disposition (2026-11-26):** Approved at lifecycle-semantic level across eight principles. Candidate revisions and immutable Official Releases have separate state machines; approval is exact-digest-bound and distinct from release creation/publication/activation; compatible releases may coexist; rejected candidate revisions are terminal; deprecation/retirement preserve historical resolution; emergency protection is orthogonal; confirmed compromise is permanent for the affected release; and every emergency action requires retrospective independent review. F1-07 is closed at the semantic decision level. Detailed transition evidence/authority, deadlines/runbooks and technical enforcement remain open; F1-08 and F1-09 remain separate decisions. No production Registry, schema, publication workflow or implementation is authorized.

**Next architecture focus:** F1-09 — compatibility authority. Define compatibility as a scoped, directional relation between exact releases and declared consumer profiles, not a global label attached to a version. Keep F1 benchmark/evidence governance separate from Accounting Core Journal Posting Patterns.


**F1-08 disposition (2026-11-26):** Approved at semantic level by delegated high-sensitivity architecture review — all eight principles in SYSTEM_ARCHITECTURE.md §32.90 and OPEN_DECISIONS.md §92. The decision pins historical references to exact typed immutable releases with integrity binding, separates historical resolution from prospective selection, preserves deprecated/retired history, prohibits silent substitution, defines fail-closed outcomes and offline exact-cache constraints, separates trust from integrity, and requires exact references in business records. F1-08 is closed at semantic level. F1-09 compatibility authority remains separate. No encoding, schema, API, cache, resolver, or implementation is approved.


**F1-09 disposition (2026-11-26):** Approved at semantic-baseline level by delegated high-sensitivity architecture review. Compatibility is scoped to exact releases, consumer profiles, direction, operation surface and assumptions; backward/forward directions are assessed separately; structural, behavioral, semantic, security/trust, financial and operational dimensions are covered; unknown is not compatible; producers cannot self-authorize; evidence is exact-input-bound and reassessment is required after material change; prospective selection is fail-closed and separate from lifecycle/trust; compatibility is directional and non-transitive; breaking changes require new release identity and governed migration. See SYSTEM_ARCHITECTURE.md §32.91 and OPEN_DECISIONS.md §93. Detailed operational controls, schemas, test harness, automated selection and implementation remain open.

**Next architecture focus:** consolidate the F1 contract/Registry decisions and return effort to the Accounting Core Journal Posting Patterns and domain architecture. F1-01 concrete namespace controls and the detailed F1-06/F1-07/F1-08/F1-09 operational/technical boundaries remain open where explicitly recorded. Do not treat F1 semantic closure as authorization to implement a production Registry. Keep Inventory/Warehouse architecture and PinMarket integration as separately owned workstreams.


**Accounting Core journal baseline (2026-11-26):** Approved the cross-cutting bounded-context and journal-control principles in PRODUCT_DECISIONS.md §28 and SYSTEM_ARCHITECTURE.md §32.92. This does not approve event-specific recognition timing, journal templates, account mappings, tax/FX, statutory behavior, or implementation. The next design task is to consolidate recognition-obligation identity and dual-consumer authority from OPEN_DECISIONS.md §§44–46 into a precise model before finalizing workflow-specific sales, purchase, treasury, and marketplace posting policies.


**Recognition obligation and dual-consumer baseline (2026-11-26):** Approved the semantic identity layers, source-unit binding, purpose-scoped uniqueness, revision ordering, payload conflict handling, independent AR/AP and Accounting Core consumption, idempotent late correlation, and atomic Accounting Core decision/journal/audit/outbox baseline. See PRODUCT_DECISIONS.md §29, SYSTEM_ARCHITECTURE.md §32.93, and OPEN_DECISIONS.md §95. Next: adversarially validate the identity model across sales, purchasing/GRNI, advances, returns, treasury instruments, PSP, marketplace settlement, and opening balances; do not freeze schemas or implement before Accounting Entity and per-workflow unit semantics are resolved.


**Recognition identity adversarial review (2026-11-26):** Added R94-01…R94-20 proof obligations in SYSTEM_ARCHITECTURE.md §32.94 / OPEN_DECISIONS.md §96. Clarified one canonical authoritative source per Recognition Obligation, with all alternate routes represented as provenance, and required authoritative revision allocation or explicit offline fork/conflict/supersession. The next design stage is to map each R94 case to concrete invariants and later executable PostgreSQL/offline/recovery proofs. No tests are claimed executed.


**Recognition identity proof map (2026-11-26):** Mapped R94-01…R94-20 to INV-REC-01…INV-REC-15 and explicit enforcement boundaries in SYSTEM_ARCHITECTURE.md §32.95 / OPEN_DECISIONS.md §97. Clarified that AR/AP rejection after valid GL posting is a reconciliation exception, cross-entity corrections require linked inter-entity effects, aggregated journal lines need effect-level allocation evidence, and offline multi-writer edits remain provisional until authoritative conflict resolution. Next work: validate the source-unit model across concrete business workflows and determine which workflows are eligible for the first independently usable release.


**Sales and customer receipt recognition-unit baseline (2026-11-26):** Approved semantic source ownership and unit boundaries in PRODUCT_DECISIONS.md §31, SYSTEM_ARCHITECTURE_ADDENDUM.md §32.96, and OPEN_DECISIONS.md §98. Store Sales is canonical for seller-side sale; PinMarket order facts remain provenance; Treasury tender components, PSP capture/settlement/bank credit, returns/refunds/chargebacks, Inventory valuation and GL effects remain distinct. No revenue/tax/account mapping or legal policy is approved. Next: validate purchasing, GRNI, supplier advances/payments, cheques/transfers and supplier returns against the same identity and posting model.


**Purchasing and supplier payment recognition-unit baseline (2026-11-26):** Approved semantic source ownership and identity boundaries in PRODUCT_DECISIONS.md §32, SYSTEM_ARCHITECTURE_ADDENDUM.md §32.97, and OPEN_DECISIONS.md §99. Purchasing, Inventory, service acceptance, AR/AP, Treasury, and Accounting Core remain distinct; GRNI, supplier advances, payment/cheque/transfer execution, allocation, returns, and GL recognition cannot be conflated. No GRNI, journal, account, tax, FX, cheque/Sayad, or legal discharge policy is approved. Next: consolidate POS/PSP, marketplace settlement, fees, reserves, refunds/chargebacks and bank reconciliation into one provider-neutral recognition-unit map.


**POS/PSP and marketplace settlement baseline (2026-11-26):** Approved semantic provider-neutral integration and accounting ownership boundaries in PRODUCT_DECISIONS.md §33, SYSTEM_ARCHITECTURE_ADDENDUM.md §32.98, and OPEN_DECISIONS.md §100. Provider capabilities require evidence and scope; capture, settlement, payout, bank movement, seller claims, fees, reserves, refunds, chargebacks, and GL are distinct. Seller private ledgers remain separate from PinMarket platform records. Legal roles, provider finality, fee/tax/FX, seller allocation, statutory research, security implementation, and MVP scope remain open. Next: define a practical standalone first-release capability boundary and cross-workflow acceptance criteria without waiting for live bank/PSP or PinMarket integrations.


**Standalone Accounting V1 target (2026-11-26):** Approved the practical independent first-release capability boundary in PRODUCT_DECISIONS.md §34, SYSTEM_ARCHITECTURE_ADDENDUM.md §32.99, and OPEN_DECISIONS.md §101. The product must work without PinMarket, live bank/PSP APIs, or marketplace connectivity; cover daily retail/wholesale bookkeeping, AR/AP, Treasury, GL/reporting, traceable inventory valuation handoff, offline operation, security, backup and restore; and pass real pilot reconciliation. Legal/tax compliance claims require authoritative current Iranian research and implementation validation. Next: define segment-specific end-to-end acceptance scenarios and minimum source documents/recognition gates for retail and wholesale.


**Retail/wholesale V1 acceptance baseline (2026-11-26):** Approved the two pilot operating scenarios and resilience/security evidence gates in PRODUCT_DECISIONS.md §35, SYSTEM_ARCHITECTURE_ADDENDUM.md §32.100, and OPEN_DECISIONS.md §102. The next design stage is to turn the accepted scenarios into detailed end-to-end source-event and recognition-unit matrices, then identify the first technical proof-of-capability slice. No tests or pilots are claimed to have run.


**Organization/Accounting Entity/Branch V1 boundary (2026-11-26):** Approved one Accounting Entity per V1 workspace with optional branches sharing the ledger by default; Organization, legal owner, Accounting Entity, Branch, Warehouse, location, channel and cost center remain distinct. Every journal/period/recognition obligation is entity-scoped; multi-entity/consolidation is deferred. See PRODUCT_DECISIONS.md §36, SYSTEM_ARCHITECTURE_ADDENDUM.md §32.101, and OPEN_DECISIONS.md §103. Iranian legal forms, branch statutory-book rules, tax identity and invoice issuer/numbering remain subject to authoritative research.


**Document and authorization architecture baselines (2026-11-26):** Approved the shared type-specific document backbone, identity/number separation, immutable issued snapshots, offline draft boundary, and capability-scoped authorization principles. See PRODUCT_DECISIONS.md §§37–38, SYSTEM_ARCHITECTURE_ADDENDUM.md §§32.102–32.103, and OPEN_DECISIONS.md §§104–105. Statutory issuer/numbering/offline rules and detailed roles/thresholds remain open. Next: define the V1 end-to-end source-event matrices and identify the smallest technical proof slice that can be built without prematurely freezing unresolved legal/tax or F2 money semantics.


**V1 source-event matrix (2026-11-26):** Approved the canonical source ownership and non-equivalence matrix in PRODUCT_DECISIONS.md §39, SYSTEM_ARCHITECTURE_ADDENDUM.md §32.104, and OPEN_DECISIONS.md §106. The next gate is to resolve F2 amount/currency/time/error semantics and the remaining source authority/unit-key details before source-event schema freeze. Then prepare a technical proof-of-capability slice for immutable balanced journals, idempotent recognition, and PostgreSQL concurrency/recovery.


**F2 semantic baseline (2026-11-26):** Approved F2-01…F2-10 semantics in PRODUCT_DECISIONS.md §40, SYSTEM_ARCHITECTURE_ADDENDUM.md §32.105, and OPEN_DECISIONS.md §107. Exact schema/encoding, numeric bounds, currency catalogue, operation-specific rounding, provider idempotency expiry/reuse, provider error/retry mappings, and global F1-01/F1-03 guarantees remain deferred with explicit owners/triggers. Next: update F2 traceability against C78/I78/S81/P80, close the mandatory proof gaps or explicitly defer them, then prepare F3 encoding only for approved semantics.


**F2 semantic closure (2026-11-26):** F2-01…F2-10 are approved at semantic level; the shared F2 semantic decision phase is closed. Mandatory proof gaps P80-04/06/10/16/18/21/22 and currency catalogue P80-20 are explicitly deferred with owner roles and revisit triggers in PRODUCT_DECISIONS.md §41, SYSTEM_ARCHITECTURE_ADDENDUM.md §32.106, and OPEN_DECISIONS.md §108. No proof is claimed executed/passed; no F3 schema, canonical encoding, validator, production profile, or implementation is authorized. Next: prepare F3 provisional encoding alternatives and a traceability crosswalk only, while keeping F1-01/F1-03 global guarantees and profile-specific proof gates explicit.


**V1 persistence PoC direction (2026-11-26):** Approved for proof-of-capability only: Django modular monolith, one local authoritative service/database per workspace, PostgreSQL candidate, browser clients over LAN, and internet-independent core; no multi-master financial journal merge in V1. The repository currently contains documentation only; implementation skeleton, migrations, tests, CI and executed proof do not yet exist. See PRODUCT_DECISIONS.md §42, SYSTEM_ARCHITECTURE_ADDENDUM.md §32.107, and OPEN_DECISIONS.md §109. Next: prepare the implementation skeleton and test plan only after confirming the F2 profile/monetary test fixtures and source-event contracts needed for the PoC.


**Journal Core PoC plan (2026-11-26):** Defined the first isolated technical proof slice in SYSTEM_ARCHITECTURE_ADDENDUM.md §32.108 and OPEN_DECISIONS.md §110: one Accounting Entity/period, test-only chart/currency, balanced immutable journal, idempotent recognition, atomic journal/audit/outbox, linked reversal, PostgreSQL two-connection concurrency, crash/lost-ack, trial balance, and backup/restore. No code or tests have been executed. Passing this PoC will trigger a separate production design review.


**Current checkpoint (reviewed 2026-12-09):** The review baseline remains `main` commit `85642d6fc5bee9a7895dde771dfb23b082071849`; the documentation-only PR branch is separate and does not change `main`. PR #1 contains the JC-01.2 Manifest and roadmap updates and remains open, Draft, and unmerged. The four identified documentation corrections have been applied and read back from the review branch; the correction pass is complete. The standalone original v0.2 artifact remains unavailable, and the Manifest must not claim independently verified verbatim preservation. CI/runtime verification remains **Not verified**; run `45896132847` failed before runner allocation with no retrievable logs. No Django check, domain test, or PostgreSQL runtime test is claimed as passed. The Product Owner has approved JC-01.2 as a bounded test-manifest baseline (scope, structure, and traceability only); this does not approve each [RP] entry or resolve OQs. No production schema, persistence design, implementation, merge, or release is authorized by this checkpoint. Next: verify the corrected files, obtain the Product Owner's separate disposition of the Manifest, then verify the harness, and only afterward open a separate persistence-design review.