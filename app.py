import streamlit as st
import pandas as pd

st.set_page_config(page_title="CWS Donor Relationship Management", page_icon="🌿", layout="wide")

# --- 1. SESSION STATE INITIALIZATION ---
if "authenticated" not in st.session_state:
    st.session_state.authenticated = False
if "donor_scope" not in st.session_state:
    st.session_state.donor_scope = "Indian (INR ₹)"
if "staff_user" not in st.session_state:
    st.session_state.staff_user = ""

# Configurable FX Rate for Consolidated Reporting
USD_TO_INR = 84.50

# --- 2. SYNTHETIC DATASET (SIMULATED ONLY - ZERO REAL CWS PII) ---
@st.cache_data
def load_simulated_data():
    data = [
        # Indian Donors (INR)
        {"id": "SIM_CWS_101", "name": "Supporter_1 [SIMULATED]", "region": "Indian", "donor_type": "Individual",
         "program": "Wild Seve (Conflict Relief)", "currency": "INR", "amount_inr": 5000, "amount_usd": round(5000/USD_TO_INR, 2),
         "compliance_tag": "80G / PAN Verified", "source": "Razorpay Website", "email": "supporter_1@example.com", "last_contact": "2026-08-14"},
        {"id": "SIM_CWS_102", "name": "CSR_Foundation_1 [SIMULATED]", "region": "Indian", "donor_type": "Institutional",
         "program": "Wild Shaale (Rural Education)", "currency": "INR", "amount_inr": 500000, "amount_usd": round(500000/USD_TO_INR, 2),
         "compliance_tag": "Sec 135 CSR / UC Due", "source": "Direct CSR", "email": "csr_foundation_1@example.com", "last_contact": "2026-07-20"},
        {"id": "SIM_CWS_103", "name": "Supporter_2 [SIMULATED]", "region": "Indian", "donor_type": "Individual",
         "program": "General Conservation", "currency": "INR", "amount_inr": 1500, "amount_usd": round(1500/USD_TO_INR, 2),
         "compliance_tag": "Missing PAN (UPI Flag)", "source": "Flodesk Newsletter", "email": "supporter_2@example.com", "last_contact": "2026-09-01"},
        
        # International Donors (USD)
        {"id": "SIM_CWS_201", "name": "Intl_Supporter_1 [SIMULATED]", "region": "International", "donor_type": "Individual",
         "program": "Tiger Corridor Research", "currency": "USD", "amount_usd": 250.00, "amount_inr": round(250*USD_TO_INR, 2),
         "compliance_tag": "FCRA / Wire Verified", "source": "International Portal", "email": "intl_supporter_1@example.com", "last_contact": "2026-08-19"},
        {"id": "SIM_CWS_202", "name": "Global_Conservation_Trust_1 [SIMULATED]", "region": "International", "donor_type": "Institutional",
         "program": "Wild Seve (Conflict Relief)", "currency": "USD", "amount_usd": 15000.00, "amount_inr": round(15000*USD_TO_INR, 2),
         "compliance_tag": "FCRA Grant / Annual Report Due", "source": "Global Foundation Grant", "email": "grants_trust1@example.com", "last_contact": "2026-07-28"},
        {"id": "SIM_CWS_203", "name": "Intl_Supporter_2 [SIMULATED]", "region": "International", "donor_type": "Individual",
         "program": "Wild Shaale (Rural Education)", "currency": "USD", "amount_usd": 100.00, "amount_inr": round(100*USD_TO_INR, 2),
         "compliance_tag": "FCRA / Passport ID Pending", "source": "Flodesk Global Campaign", "email": "intl_supporter_2@example.com", "last_contact": "2026-09-05"},
    ]
    return pd.DataFrame(data)

df = load_simulated_data()

# --- 3. LOGIN & WORKSPACE SELECTION GATE ---
if not st.session_state.authenticated:
    st.markdown("<br>", unsafe_allow_html=True)
    col1, col2, col3 = st.columns([1, 1.4, 1])
    with col2:
        st.title("🌿 Centre for Wildlife Studies")
        st.subheader("Donor Relationship Management (DRM) Portal")
        st.info("⚠️ **Simulated Sandbox:** All records use synthetic `SIM_CWS_` identifiers. Zero live CWS donor data is stored.")
        
        with st.form("login_form"):
            username = st.text_input("Staff Name / Coordinator ID", value="CWS_Fundraising_Lead")
            passcode = st.text_input("Workspace Access Code", type="password", value="cws2026")
            region_choice = st.radio(
                "Select Donor Ledger & Currency Workspace:",
                [
                    "🇮🇳 Indian Donors (INR ₹ | Form 10BD & 80G)",
                    "🌍 International Donors (USD $ | FCRA Compliance)",
                    "🌐 Consolidated View (INR ₹ & USD $)"
                ]
            )
            submitted = st.form_submit_button("Enter DRM Workspace →", use_container_width=True)
            
            if submitted:
                if username.strip() and passcode.strip():
                    st.session_state.authenticated = True
                    st.session_state.staff_user = username.strip()
                    st.session_state.donor_scope = region_choice
                    st.rerun()
                else:
                    st.error("Please enter both Staff Name and Access Code.")
    st.stop()

# --- 4. SIDEBAR & WORKSPACE SWITCHER ---
with st.sidebar:
    st.title("🌿 Centre for Wildlife Studies")
    st.caption(f"Logged in as: **{st.session_state.staff_user}**")
    
    # Allow switching between Indian & International anytime after login
    active_scope = st.selectbox(
        "Active Ledger Scope",
        [
            "🇮🇳 Indian Donors (INR ₹ | Form 10BD & 80G)",
            "🌍 International Donors (USD $ | FCRA Compliance)",
            "🌐 Consolidated View (INR ₹ & USD $)"
        ],
        index=[
            "🇮🇳 Indian Donors (INR ₹ | Form 10BD & 80G)",
            "🌍 International Donors (USD $ | FCRA Compliance)",
            "🌐 Consolidated View (INR ₹ & USD $)"
        ].index(st.session_state.donor_scope)
    )
    st.session_state.donor_scope = active_scope
    st.divider()

    # Filter dataframe based on login workspace selection
    if "Indian" in active_scope:
        filtered_df = df[df["region"] == "Indian"].copy()
        st.metric("Total Domestic Pledged (INR)", f"₹{filtered_df['amount_inr'].sum():,.0f}")
        st.metric("Equivalent in USD (Ref)", f"${filtered_df['amount_usd'].sum():,.2f}")
    elif "International" in active_scope:
        filtered_df = df[df["region"] == "International"].copy()
        st.metric("Total International Pledged (USD)", f"${filtered_df['amount_usd'].sum():,.2f}")
        st.metric("Equivalent in INR (Audit Ref)", f"₹{filtered_df['amount_inr'].sum():,.0f}")
    else:
        filtered_df = df.copy()
        st.metric("Domestic Total (INR)", f"₹{df[df['region']=='Indian']['amount_inr'].sum():,.0f}")
        st.metric("International Total (USD)", f"${df[df['region']=='International']['amount_usd'].sum():,.2f}")

    st.metric("Active Donors in View", len(filtered_df))
    st.divider()
    
    donor_type_filter = st.radio("Donor Category", ["All", "Individual", "Institutional"])
    if donor_type_filter != "All":
        filtered_df = filtered_df[filtered_df["donor_type"] == donor_type_filter]

    if st.button("🔒 Log Out / Switch Workspace", use_container_width=True):
        st.session_state.authenticated = False
        st.rerun()

# --- 5. MAIN DASHBOARD ---
st.title("🌿 CWS Donor Relationship Management (DRM)")
st.caption(f"Active Workspace: **{active_scope}** | Synthetic Dataset (`SIM_CWS_`)")

tab1, tab2, tab3 = st.tabs(["📋 Donor 360° Directory", "⚖️ Compliance (10BD / FCRA)", "✍️ Human-Gated Next Steps"])

with tab1:
    search = st.text_input("🔍 Search by Donor Name or SIM_CWS ID:")
    if search:
        filtered_df = filtered_df[
            filtered_df["name"].str.contains(search, case=False) |
            filtered_df["id"].str.contains(search, case=False)
        ]

    # Display currency columns cleanly based on workspace
    display_cols = ["id", "name", "region", "donor_type", "program", "amount_usd", "amount_inr", "compliance_tag", "source", "last_contact"]
    st.dataframe(filtered_df[display_cols], use_container_width=True, hide_index=True)

    st.subheader("🔎 View Specific Donor 360° Profile")
    if not filtered_df.empty:
        selected_id = st.selectbox("Select Donor ID", filtered_df["id"].tolist())
        donor = filtered_df[filtered_df["id"] == selected_id].iloc[0]
        c1, c2, c3 = st.columns(3)
        c1.write(f"**Name:** {donor['name']}")
        c1.write(f"**Region / Ledger:** {donor['region']} ({donor['currency']})")
        c2.write(f"**Contribution (USD):** ${donor['amount_usd']:,.2f}")
        c2.write(f"**Contribution (INR):** ₹{donor['amount_inr']:,.0f}")
        c3.write(f"**Compliance Status:** {donor['compliance_tag']}")
        c3.write(f"**Acquisition Source:** {donor['source']}")

with tab2:
    st.subheader("Statutory & Cross-Border Compliance Monitor")
    if "International" in active_scope:
        st.write("**FCRA Compliance Queue (USD Ledger):** Tracks foreign passport/tax ID verification, designated FCRA bank account inflows, and annual MHA reporting.")
    elif "Indian" in active_scope:
        st.write("**CBDT Form 10BD & Section 135 CSR Queue (INR Ledger):** Flags missing PANs on UPI gifts and tracks CSR Utilization Certificates.")
    else:
        st.write("**Dual-Ledger Compliance:** Separates domestic 80G/CSR funds from FCRA foreign contributions to prevent regulatory commingling.")
    st.dataframe(filtered_df[["id", "name", "region", "amount_usd", "amount_inr", "compliance_tag"]], use_container_width=True, hide_index=True)

with tab3:
    st.subheader("Staff-Reviewed Draft Next Steps (Zero Automated Sending)")
    if not filtered_df.empty:
        target = filtered_df.iloc[0]
        draft_msg = (
            f"Dear {target['name'].replace(' [SIMULATED]', '')},\n\n"
            f"Thank you for your generous support of {target['program']} "
            f"(${target['amount_usd']:,.2f} / ₹{target['amount_inr']:,.0f}). "
            f"We are sharing our quarterly conservation field update for your review."
        )
        st.text_area("Editable Outreach Draft (Requires Coordinator Approval):", value=draft_msg, height=130)
        st.button("✅ Mark Draft Approved for Manual Dispatch")
