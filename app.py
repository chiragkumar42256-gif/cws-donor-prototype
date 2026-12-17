import streamlit as st
import pandas as pd
import random

st.set_page_config(
    page_title="CWS Donor Relationship Management (DRM)",
    page_icon="🌿",
    layout="wide",
)

# --- 1. SESSION STATE ---
if "authenticated" not in st.session_state:
    st.session_state.authenticated = False
if "donor_scope" not in st.session_state:
    st.session_state.donor_scope = "🌐 Consolidated View (INR ₹ & USD $)"
if "staff_user" not in st.session_state:
    st.session_state.staff_user = ""
if "saved_notes" not in st.session_state:
    st.session_state.saved_notes = []

DEFAULT_FX_RATE = 92.36  # 1 USD to INR (Dec 17, 2026 reference)

# --- 2. SYNTHETIC DATASET: ALL 100 DONORS (SIMULATED ONLY - ZERO REAL CWS PII) ---
@st.cache_data
def load_simulated_data(fx_rate: float) -> pd.DataFrame:
    random.seed(42)  # Keeps the 100 records consistent on every reload
    programs = [
        "Wild Seve (Conflict Relief)",
        "Wild Shaale (Rural Education)",
        "Tiger Corridor Research",
        "General Conservation",
    ]
    indian_sources = ["Razorpay Website", "Flodesk Newsletter", "Direct CSR", "Webinar"]
    intl_sources = ["International Portal", "Global Foundation Grant", "Flodesk Global Campaign", "Wire Transfer"]

    rows = []
    for i in range(1, 101):
        is_international = i > 75  # 75 Indian (INR) + 25 International (USD) = 100 Donors
        is_institutional = (i % 5 == 0)  # 20% Institutional, 80% Individual
        donor_id = f"SIM_CWS_{100 + i}"
        program = random.choice(programs)
        month = random.randint(4, 11)
        day = random.randint(1, 28)
        last_contact = f"2026-{month:02d}-{day:02d}"

        if not is_international:
            region = "Indian"
            currency = "INR"
            donor_type = "Institutional" if is_institutional else "Individual"
            if is_institutional:
                name = f"CSR_Foundation_{i // 5} [SIMULATED]"
                email = f"csr_foundation_{i // 5}@example.com"
                amount_inr = float(random.choice([250000, 350000, 400000, 450000, 500000, 750000, 1000000]))
                source = "Direct CSR"
                category = "Major CSR Grant"
                pan_status = "Verified"
                compliance_status = "Sec 135 CSR Active"
                tranche_status = random.choice(["Tranche 1 of 2 Disbursed", "Tranche 2 of 3 Disbursed", "Final Tranche Pending"])
                uc_due = f"2027-0{random.randint(1, 3)}-15"
            else:
                name = f"Supporter_{i} [SIMULATED]"
                email = f"supporter_{i}@example.com"
                amount_inr = float(random.choice([1500, 1800, 2000, 2200, 2500, 3000, 4500, 5000, 6000, 7500, 10000, 12000]))
                source = random.choice([s for s in indian_sources if s != "Direct CSR"])
                category = "Mid-Level Supporter" if amount_inr >= 10000 else "Retail Donor"
                missing_pan = (i % 7 == 0)
                pan_status = "Missing (UPI)" if missing_pan else "Verified"
                compliance_status = "Flagged: Missing PAN (10BD)" if missing_pan else "80G / Form 10BD Ready"
                tranche_status = "N/A"
                uc_due = "N/A"
            amount_usd = round(amount_inr / fx_rate, 2)
        else:
            region = "International"
            currency = "USD"
            donor_type = "Institutional" if is_institutional else "Individual"
            idx = i - 75
            if is_institutional:
                name = f"Global_Conservation_Trust_{idx} [SIMULATED]"
                email = f"grants_trust_{idx}@example.com"
                amount_usd = float(random.choice([5000, 10000, 15000, 20000, 25000]))
                source = "Global Foundation Grant"
                category = "International Grant"
                pan_status = "Foreign Tax ID OK"
                compliance_status = "FCRA Grant Active"
                tranche_status = random.choice(["Grant Tranche 1 of 2", "Grant Tranche 2 of 2"])
                uc_due = f"2027-0{random.randint(1, 3)}-28"
            else:
                name = f"Intl_Supporter_{idx} [SIMULATED]"
                email = f"intl_supporter_{idx}@example.com"
                amount_usd = float(random.choice([50, 100, 150, 250, 500, 1000]))
                source = random.choice([s for s in intl_sources if s != "Global Foundation Grant"])
                category = "Global Mid-Level" if amount_usd >= 500 else "Global Retail"
                pending_kyc = (i % 6 == 0)
                pan_status = "Pending Passport ID" if pending_kyc else "Passport ID OK"
                compliance_status = "Flagged: FCRA KYC Pending" if pending_kyc else "FCRA Verified"
                tranche_status = "N/A"
                uc_due = "N/A"
            amount_inr = round(amount_usd * fx_rate, 2)

        rows.append({
            "id": donor_id,
            "name": name,
            "region": region,
            "donor_type": donor_type,
