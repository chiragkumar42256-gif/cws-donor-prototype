<div align="center">

# 🌿 Offline-First Donor & CSR Governance Engine
### Built for the **Centre for Wildlife Studies (CWS)**

[![Live Prototype](https://img.shields.io/badge/Live_Demo-Streamlit_App-107c54?style=for-the-badge&logo=streamlit&logoColor=white)](https://cws-donor-prototype-ezetnr6uhtvbomckyzu646.streamlit.app)
[![Python](https://img.shields.io/badge/Python-3.10+-0b192c?style=for-the-badge&logo=python&logoColor=white)](https://www.python.org/)
[![Database](https://img.shields.io/badge/Storage-Offline_SQLite-f58220?style=for-the-badge&logo=sqlite&logoColor=white)](https://www.sqlite.org/)
[![Compliance](https://img.shields.io/badge/Indian_Tax-Rule_18AB_%7C_Sec_135-1d4ed8?style=for-the-badge)](#3-indian-statutory--csr-compliance-engine)

**Atria Societal Impact Projects (ASIP) — Semester 3 (IA-1) | Team Challengers**  
*Atria Institute of Technology, Bengaluru*

</div>

---

## 📌 Executive Summary

The **Centre for Wildlife Studies (CWS)** manages a dual-track donor ecosystem spanning grassroots retail givers across India and multi-crore corporate CSR partnerships supporting frontline programs such as **Wild Seve** (human-wildlife conflict relief) and **Wild Shaale** (rural environmental education).

Currently, bridging Razorpay UPI payments, Flodesk newsletters, WhatsApp field logs, and manual Excel spreadsheets consumes **1,500+ staff hours annually** while exposing CWS to Indian tax penalties and corporate grant delays.

**Our Solution:** A lightweight, **100% offline-first** donor relationship management, tax reconciliation, and CSR tranche governance portal engineered with **Python, Streamlit, and local SQLite**—delivering **94% lower 3-year Total Cost of Ownership (₹33,600)** than commercial CRMs with **₹0 per-user seat fees**.

---

## 📊 Quantified Impact & Baseline Metrics

| Key Metric | Current Status Quo | Our Targeted CWS Build | Impact Delivered |
| :--- | :--- | :--- | :--- |
| **Modeled Donor Pipeline** | Fragmented across 4 tools | **₹1,62,29,200 (₹1.62 Cr)** across 100 profiles | Single 360° source of truth |
| **Monthly UPI Reconciliation** | 15–20 hours/month manual check | **< 0.4 seconds** automated CSV match | **1,500+ clerical hours saved/yr** |
| **3-Year Total Cost (TCO)** | ₹5.5L – ₹8.5L+ (Enterprise CRMs) | **₹33,600** *(₹12,000 setup + ₹600/mo)* | **94% cost reduction** |
| **Per-User Seat Fees** | $36–$100 / user / month | **₹0 (Unlimited researchers & staff)** | Zero penalty for team growth |
| **Section 115BBC (30% Tax) Risk** | High (unverified UPI receipts) | Instant missing-PAN flags + self-serve links | Eliminates 30% anonymous tax risk |
| **CSR Section 135 Governance** | Manual calendar tracking | Automated **45-day** Utilization Certificate alerts | Prevents 40-40-20 tranche freezes |

---

## 🔍 Root Causes & Field Discovery Insights

Grounded in on-site field immersion at **Yuktha Charitable Trust (Hebbal, Bengaluru)**, **10 structured interviews** (NGO Operations Leads, Corporate CSR Heads, and Chartered Accountants), and enterprise architecture benchmarking:

1. **Siloed Donor & Engagement Stack:** Payments live in Razorpay, campaigns in Flodesk, field updates in WhatsApp/calls, and tax records in isolated Excel files—causing institutional memory loss whenever coordinators transition.
2. **Dual-Track Capital Asymmetry:**
   * **Institutional CSR (30 Partners):** Accounts for **₹1,58,70,000 (97.8% of total pledged capital)**, governed by Companies Act **Section 135** (`40-40-20` milestone tranches and CA-certified Utilization Certificates).
   * **Retail 80G Givers (70 Donors):** Accounts for **₹3,59,200 (2.2%)**, characterized by high-frequency Razorpay UPI transactions that frequently omit donor PAN details.
3. **Zero-Connectivity Forest Reality:** Field coordinators working in remote wildlife corridors cannot rely on cloud-only CRMs; data entry and donor lookup must work **100% offline** via local SQLite storage.
4. **Human-in-the-Loop Trust Requirement:** NGO leadership strictly rejects autonomous AI outbound emails to major institutional donors—requiring a mandatory coordinator approval gate on every drafted message.

---

## 🖥️ Core Application Modules (5-Tab Architecture)

### 1. 📋 Offline-First Donor 360° Directory
* **Local SQLite Vault:** Instant offline search and filtering across 100 donor profiles (`Individual` vs. `Institutional`) and conservation focus areas (*Wild Seve*, *Wild Shaale*, *General Conservation*).
* **Zero Seat Fees:** Unlimited access for field biologists, interns, coordinators, and finance staff.

### 2. 📊 Giving Analytics & Cohort Health
* **Dual-Track Visibility:** Separates the **₹1.58 Cr Institutional CSR Pipeline** from **₹3.59 L Retail Giving** and tracks average contribution size (`₹1,62,292`).
* **Initiative Attribution:** Visualizes donor distribution across giving tiers (`Major CSR Grant`, `Mid-Level Supporter`, `Retail Donor`) and conservation programs in real time.

### 3. 🤖 Human-Gated AI Note Processor
* **1-Box Field Ingestion:** Converts unstructured phone call or WhatsApp meeting notes into structured action items, program tags, and polite follow-up email drafts.
* **Strict Approval Gate:** Never sends messages autonomously—every draft stays queued for human review and sign-off.

### 4. 💸 ReconcileFlow & One-Click CBDT Form 10BD
* **Sub-Second CSV Matching:** Parses raw Razorpay/bank UPI statements and auto-matches transactions against the Donor 360° directory in **< 0.4 seconds**.
* **Automated PAN Collection Trigger:** Flags missing-PAN UPI transactions (preventing **30% Section 115BBC** anonymous donation penalties) and generates pre-filled verification links.
* **One-Click CBDT Form 10BD Export:** Outputs an audit-ready CSV compliant with **Income Tax Rule 18AB**, eliminating **₹200/day Section 234G** late filing fines.

### 5. 🏛️ GrantTrack 135 (Corporate CSR Tranche Governance)
* **Dedicated Section 135 Ledger:** Tracks all 30 corporate foundation grants separately from retail donations, monitoring MOU status and `40-40-20` tranche releases.
* **45-Day UC Compliance Gate:** Triggers proactive alerts 45 days ahead of **Utilization Certificate (UC)** deadlines so corporate disbursements never stall.

---

## 🏗️ System Architecture & Tech Stack

```text
┌──────────────────────┐     ┌───────────────────────┐     ┌──────────────────────┐
│  Razorpay / Bank CSV │     │   Python Core Logic   │     │   Local SQLite DB    │
│  & Field Call Notes  │────▶│  • UPI Auto-Matcher   │────▶│  • 100% Offline-First│
└──────────────────────┘     │  • Rule 18AB Validator│     │  • Encrypted PII     │
                             │  • 45-Day UC Engine   │     └──────────┬───────────┘
                             └───────────────────────┘                │
                                                                      ▼
┌──────────────────────┐     ┌───────────────────────┐     ┌──────────────────────┐
│ Audit-Ready Outputs  │     │  Human Approval Gate  │     │ Streamlit Web Portal │
│ • CBDT Form 10BD CSV │◀────│  • Zero Auto-Emails   │◀────│  • 5 Operational Tabs│
│ • CSR UC Alerts      │     │  • Role-Based Access  │     │  • ₹0 Seat Licenses  │
└──────────────────────┘     └───────────────────────┘     └──────────────────────┘
```

* **Core Logic & Reconciliation:** Python 3.10+ (`pandas`, `sqlite3`)
* **Web Application Interface:** Streamlit
* **Local Storage:** SQLite (Zero vendor lock-in; 100% CSV/SQL exportable schema owned by CWS)
* **Privacy & Governance (DPDP Act 2023):** Local CWS-controlled data sovereignty, PAN masking, role-based access control (finance-only PAN visibility), and zero public AI model training on donor PII.

---

## 🚀 Quick Start (Run Locally)

### Prerequisites
* Python `3.10` or higher
* `pip` package manager

### Installation & Launch
```bash
# 1. Clone the repository
git clone https://github.com/team-challengers-atria/cws-donor-governance-portal.git
cd cws-donor-governance-portal

# 2. Create and activate a virtual environment (recommended)
python -m venv venv
source venv/bin/activate        # On Windows: venv\Scripts\activate

# 3. Install required packages
pip install -r requirements.txt

# 4. Launch the Streamlit application
streamlit run app.py
```

The portal will open automatically in your browser at `http://localhost:8501` and run offline using the bundled local SQLite database.

---

## 🗺️ 4-Phase Engineering & Validation Roadmap

1. **Phase 1 (Weeks 1–2) — Field Discovery & Statutory Mapping:** Completed Yuktha Charitable Trust field visit, 10 practitioner interviews, and CBDT Rule 18AB / CSR Section 135 schema mapping.
2. **Phase 2 (Weeks 3–4) — Offline-First Prototype Engineering:** Built and stress-tested the 5-tab Python + SQLite portal with 100 modeled donor profiles and sub-second CSV reconciliation.
3. **Phase 3 (Weeks 5–6) — DPDP Privacy & Security Hardening:** Implemented local encrypted SQLite storage, PAN masking, role-based access control, and human-in-the-loop AI gates.
4. **Phase 4 (6-Week CWS Sandbox Pilot) — Zero-Risk Validation:** Parallel shadow run using anonymized Razorpay/bank CSVs and Chartered Accountant Form 10BD schema sign-off prior to live cutover.

---

## 👥 Team Challengers — Atria Institute of Technology, Bengaluru

| Member | Department | Role & Ownership |
| :--- | :--- | :--- |
| **Chirag R Kumar** | B.E. CSE (Sem 3) | **Team Lead** — Problem Diagnosis, Core Integration & Live Demo |
| **Anand** | B.E. CSE (Sem 3) | **Field Immersion Lead** — NGO Visits & Ground-Reality Discovery |
| **Abdul** | B.E. CSE (Sem 3) | **Operations & Synthesis** — Practitioner Matrix & Dual-Track Modeling |
| **Ashley Philomen Andrew** | B.E. CSE (Sem 3) | **Frontend & Analytics** — Donor 360° Directory & Cohort Visualizations |
| **Manohar** | B.E. CSE (Sem 3) | **Compliance & Economics** — ReconcileFlow, Form 10BD & 3-Year TCO |
| **Parthiban D** | B.E. ECE (Sem 3) | **Architecture & Governance** — System Design, DPDP Privacy & Pilot Roadmap |

---

<div align="center">
  <sub>Built with purpose for the <b>Centre for Wildlife Studies (CWS)</b> • Turning 1,500+ administrative hours back into frontline wildlife conservation.</sub>
</div>