# Insure360‑GH: Ghana Insurance Platform (Living Requirements Spec)

**Version:** 0.1 (2025‑08‑09)  
**Scope:** One‑stop platform for Ghanaian insurers covering Core Ops (UW/Policy/Claims/Reinsurance/Billing), Finance & Subledger, IFRS 17 Engine (GMM/PAA/VFA, Reinsurance‑held, Transition), NIC Solvency (Life & Non‑Life), SDR reporting, HR, Sales/Distribution, Marketing, Risk, Analytics.

---

## 1. Regulatory anchors (authoritative references)
- IFRS 17—overview, model & disclosures: IFRS Foundation (standard page & fact sheet).  
  - https://www.ifrs.org/issued-standards/list-of-standards/ifrs-17-insurance-contracts/  
  - https://www.ifrs.org/content/dam/ifrs/project/insurance-contracts/ifrs-standard/ifrs-17-factsheet.pdf
- IFRS 17 project summaries & targeted amendments:  
  - https://www.ifrs.org/-/media/project/insurance-contracts/ifrs-standard/ifrs-17-project-summary.pdf  
  - https://www.ifrs.org/content/dam/ifrs/project/amendments-to-ifrs-17/project-summary-amends-to-ifrs17.pdf
- NIC Ghana (regulator): portal & Insurance Act 2021 (Act 1061):  
  - https://nicgh.org/  
  - https://www.a2ii.org/sites/default/files/2021-10/ghana_insurance_act_2021.pdf
- NIC Solvency Frameworks (Non‑Life; Life):  
  - https://nicgh.org/wp-content/uploads/2022/11/Solvency-Framework-Non-Life-112022.pdf  
  - https://nicgh.org/wp-content/uploads/2022/11/Solvency-Framework-Life-112022.pdf
- GoG / MoF: Insurance Sector Strengthening Strategy (ISSS):  
  - https://mofep.gov.gh/sites/default/files/reports/economic/Insurance-Sector-Strengthening-Strategy.pdf

> **Effective date reminder:** IFRS 17 is effective for annual reporting periods beginning on/after 1 Jan 2023.

---

## 2. Vision & non‑goals
**Vision:** Deliver an API‑first, auditable, modular platform that automates IFRS 17 and Ghana‑specific supervision while powering end‑to‑end insurance operations.

**Non‑goals (v1):** Full IFRS 9 investment accounting (provide interface), broker settlement clearing house (phase 2), advanced ML pricing (ship baseline, enable plug‑ins).

---

## 3. Capabilities & acceptance criteria

### 3.1 IFRS 17 Measurement Engine
- **Models:** GMM/BBA, PAA, VFA; **Reinsurance‑held** as standalone; **Transition** (Full/Modified/Fair Value).
- **Core math:** fulfilment cash flows (discounted), **Risk Adjustment** (confidence‑level), **CSM** init & roll‑forward with coverage‑unit release, finance accretion, assumption changes routing, onerous tests & loss component.
- **Acceptance:** For test datasets, period movements reconcile to subledger within ±0.5% and reproduce disclosure tables (movement analysis, revenue split).

### 3.2 IFRS 17 Subledger & GL Posting
- **Features:** Chart of Accounts, posting rules (recognition, service, finance, assumption changes, loss component, OCI policy), journal approvals, period locks, audit trail, GL export (CSV/API).
- **Acceptance:** 100% journals derive from event sources; JE pack cross‑foots to IFRS 17 movement analysis & GL TB.

### 3.3 NIC Solvency & SDR
- **Solvency:** Parameterized Life & Non‑Life calculators; early‑warning thresholds; board pack.
- **SDR:** File builders & validators per NIC templates; presigned download links; submission calendar.
- **Acceptance:** Sample scenarios reproduce framework examples; validator passes all SDR checks.

### 3.4 Core Insurance Ops
- **Product Factory & Rating** (versioned tariffs, rule engine), **Underwriting**, **Policy Admin**, **Billing/Collections** (card, Mobile Money), **Claims** (FNOL→reserve→settlement, fraud signals), **Reinsurance** (ceding, retro, recoveries), **Portals** (agent/broker/customer/USSD), **Docs & e‑Sign**, **Commissions**.
- **Acceptance:** E2E scenario (quote→bind→bill→claim) feeds IFRS 17 & solvency with zero manual re‑key.

### 3.5 Enterprise Functions
- **Finance:** GL, AP/AR, fixed assets interface, cash‑management, expense allocation to cohorts.
- **HR:** Org, roles, payroll interface, leave & shifts, competency tracking (actuaries, underwriters), training (ISSS alignment).
- **Sales & Distribution:** CRM, pipeline, broker mgmt, commissions, incentives, lead attribution.
- **Marketing:** Campaigns, segments, consent, multi‑channel (email/SMS/USSD), ROI tracking.
- **Risk & Compliance:** ORSA‑style dashboards, KRI/KCIs, incidents, policy attestations, maker‑checker, audit logs.
- **Analytics:** Semantic layer, KPI store, self‑service BI; ML hooks for pricing, churn, fraud.

---

## 4. Architecture (service map)
- **ingestion‑svc**, **ops‑svc**, **ifrs17‑engine‑svc**, **subledger‑svc**, **solvency‑svc**, **sdr‑svc**, **reporting‑svc**, **crm‑svc**, **hr‑svc**, **marketing‑svc**.
- **Data:** Postgres (OLTP), object storage (files), Kafka (events), columnar warehouse (DuckDB/BigQuery).

**Event topics:** `policy.events`, `claim.events`, `cashflow.ingested`, `ifrs17.measurement.ready`, `journal.posted`, `solvency.ready`.

---

## 5. Data model (see ERD.md for full Mermaid diagrams)
Core entities: Party, Product, Policy, ContractGroup (portfolio/group/annual cohort), Cashflow (typed), Curves, RAParams, CSM, ReinsuranceHeld, JournalEntry; plus Ops (Quote, UWDecision, Claim, Reserve, Recovery), Finance (Account, Ledger, JE), CRM (Lead, Opportunity), HR (Employee, Role).

---

## 6. API surface (see openapi.yaml)
Key endpoints: /contracts, /quotes, /cashflows, /ifrs17/measurements, /subledger/journals, /solvency/calc, /reports/sdr, /claims/*, /reinsurance/*, /crm/*, /hr/*, /marketing/*, /ops/*.

---

## 7. Controls & auditability
- Period locks & re‑runs with full reproducibility.
- Parameterized policy choices (OCI policy, coverage units, RA confidence level).
- Maker‑checker for postings & SDR.
- End‑to‑end lineage: source → measurement → journal → report.

---

## 8. Roadmap (12 weeks)
1‑2: Data contracts, ERD, ingestion.  
3‑4: IFRS 17 engine core (PV, RA, CSM).  
5‑6: PAA, Reinsurance‑held, subledger postings.  
7‑8: Disclosures, transition, OCI policy.  
9‑10: Solvency & SDR services.  
11‑12: QA, parallel run, performance, governance.

---

## 9. Risks & mitigations
- **Coverage‑unit judgment:** provide configurable methods and disclosure notes.  
- **Data granularity gaps:** ship DQ rules & exception views; backfilling playbook.  
- **Talent capacity (ISSS):** embed training modules & role‑based help.

---

## 10. Appendices
- Links (above) and local research pointers (solvency forms, sector studies).
- Change log and versioning rubric.
