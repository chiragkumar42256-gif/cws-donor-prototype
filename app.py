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
                idx = i // 5
                name = f"CSR_Foundation_{idx} [SIMULATED]"
                email = f"csr_foundation_{idx}@example.com"
                amount_inr = float(random.choice([250000, 350000, 400000, 450000, 500000, 750000, 1000000]))
                source = "Direct CSR"
                category = "Major CSR Grant"
                pan_number = f"AAACC{1000 + idx}F"
                pan_status = "Verified"
                compliance_status = "Sec 135 CSR Active"
                tranche_status = random.choice(["Tranche 1 of 2 Disbursed", "Tranche 2 of 3 Disbursed", "Final Tranche Pending"])
                uc_due = f"2027-0{random.randint(1, 3)}-15"
                uc_status = random.choice(["UC Draft Ready", "Pending Finance Sign-Off", "Submitted"])
            else:
                name = f"Supporter_{i} [SIMULATED]"
                email = f"supporter_{i}@example.com"
                amount_inr = float(random.choice([1500, 1800, 2000, 2200, 2500, 3000, 4500, 5000, 6000, 7500, 10000, 12000]))
                source = random.choice([s for s in indian_sources if s != "Direct CSR"])
                category = "Mid-Level Supporter" if amount_inr >= 10000 else "Retail Donor"
                missing_pan = (i % 7 == 0)
                pan_number = "MISSING" if missing_pan else f"ABCPS{1000 + i}K"
                pan_status = "Missing (UPI)" if missing_pan else "Verified"
                compliance_status = "Flagged: Missing PAN (10BD)" if missing_pan else "80G / Form 10BD Ready"
                tranche_status = "N/A"
                uc_due = "N/A"
                uc_status = "N/A"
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
                pan_number = f"FTAX-{2000 + idx}"
                pan_status = "Foreign Tax ID OK"
                compliance_status = "FCRA Grant Active"
                tranche_status = random.choice(["Grant Tranche 1 of 2", "Grant Tranche 2 of 2"])
                uc_due = f"2027-0{random.randint(1, 3)}-28"
                uc_status = random.choice(["UC Draft Ready", "Pending Board Review", "Submitted"])
            else:
                name = f"Intl_Supporter_{idx} [SIMULATED]"
                email = f"intl_supporter_{idx}@example.com"
                amount_usd = float(random.choice([50, 100, 150, 250, 500, 1000]))
                source = random.choice([s for s in intl_sources if s != "Global Foundation Grant"])
                category = "Global Mid-Level" if amount_usd >= 500 else "Global Retail"
                pending_kyc = (i % 6 == 0)
                pan_number = "PENDING" if pending_kyc else f"PASS-{3000 + idx}"
                pan_status = "Pending Passport ID" if pending_kyc else "Passport ID OK"
                compliance_status = "Flagged: FCRA KYC Pending" if pending_kyc else "FCRA Verified"
                tranche_status = "N/A"
                uc_due = "N/A"
                uc_status = "N/A"
            amount_inr = round(amount_usd * fx_rate, 2)

        rows.append({
            "id": donor_id,
            "name": name,
            "region": region,
            "donor_type": donor_type,
            "program": program,
            "currency": currency,
            "amount_inr": amount_inr,
            "amount_usd": amount_usd,
            "last_contact": last_contact,
            "source": source,
            "email": email,
            "category": category,
            "pan_number": pan_number,
            "pan_status": pan_status,
            "compliance_status": compliance_status,
            "tranche_status": tranche_status,
            "uc_due": uc_due,
            "uc_status": uc_status,
        })

    return pd.DataFrame(rows)

# --- 3. LOGIN GATE (INDIAN vs INTERNATIONAL) ---
if not st.session_state.authenticated:
    _, center, _ = st.columns([1, 1.5, 1])
    with center:
        st.title("🌿 Centre for Wildlife Studies")
        st.subheader("Donor Relationship Management (DRM) Portal")
        st.info("⚠️ **Simulated Sandbox:** Uses only synthetic `SIM_CWS_` records. Zero live donor PII is stored.")

        with st.form("cws_login"):
            staff_name = st.text_input("Staff Name / Coordinator ID", value="CWS_Fundraising_Lead")
            passcode = st.text_input("Workspace Passcode", type="password", value="cws2026")
            scope = st.radio(
                "Select Donor Ledger & Currency:",
                [
                    "🇮🇳 Indian Donors (INR ₹ | Form 10BD & 80G)",
                    "🌍 International Donors (USD $ | FCRA Compliance)",
                    "🌐 Consolidated View (INR ₹ & USD $)",
                ],
            )
            if st.form_submit_button("Login to Workspace →", use_container_width=True):
                if staff_name.strip() and passcode.strip():
                    st.session_state.authenticated = True
                    st.session_state.staff_user = staff_name.strip()
                    st.session_state.donor_scope = scope
                    st.rerun()
                else:
                    st.error("Enter both Staff Name and Passcode.")
    st.stop()

# --- 4. SIDEBAR & FILTERS ---
with st.sidebar:
    st.title("🌿 Centre for Wildlife Studies")
    st.caption(f"User: **{st.session_state.staff_user}** | Offline-First Engine")

    scope_options = [
        "🇮🇳 Indian Donors (INR ₹ | Form 10BD & 80G)",
        "🌍 International Donors (USD $ | FCRA Compliance)",
        "🌐 Consolidated View (INR ₹ & USD $)",
    ]
    active_scope = st.selectbox(
        "Active Ledger Scope",
        scope_options,
        index=scope_options.index(st.session_state.donor_scope),
    )
    st.session_state.donor_scope = active_scope

    fx_rate = st.number_input("FX Rate (1 USD in ₹)", min_value=50.0, max_value=150.0, value=DEFAULT_FX_RATE, step=0.1)
    df = load_simulated_data(fx_rate)

    if "Indian" in active_scope:
        scoped_df = df[df["region"] == "Indian"].copy()
    elif "International" in active_scope:
        scoped_df = df[df["region"] == "International"].copy()
    else:
        scoped_df = df.copy()

    st.divider()
    st.metric("Total Pledged (INR ₹)", f"₹{scoped_df['amount_inr'].sum():,.0f}")
    st.metric("Total Pledged (USD $)", f"${scoped_df['amount_usd'].sum():,.2f}")
    st.metric("Total Active Donors", len(scoped_df))
    st.divider()

    st.subheader("Filter Directory")
    donor_type = st.radio("Donor Type", ["All", "Individual", "Institutional"])
    programs = ["All"] + sorted(scoped_df["program"].unique().tolist())
    focus = st.selectbox("Conservation Focus", programs)

    filtered_df = scoped_df.copy()
    if donor_type != "All":
        filtered_df = filtered_df[filtered_df["donor_type"] == donor_type]
    if focus != "All":
        filtered_df = filtered_df[filtered_df["program"] == focus]

    if st.button("🔒 Log Out / Switch Region", use_container_width=True):
        st.session_state.authenticated = False
        st.rerun()

# --- 5. MAIN DASHBOARD (ALL 5 TABS + PAN/10BD + UC CERTIFICATES + USD) ---
st.title("🌿 CWS Donor Relationship Management (DRM)")
st.caption(f"Workspace: **{active_scope}** | 1 USD = ₹{fx_rate:.2f} | Synthetic Data (`SIM_CWS_101`–`SIM_CWS_200`)")

tab1, tab2, tab3, tab4, tab5 = st.tabs([
    "📋 Donor 360° Directory",
    "📊 Giving Analytics & Cohorts",
    "🧠 AI Note Processing",
    "⚖️ ReconcileFlow & PAN / Form 10BD",
    "🏛️ GrantTrack 135 (CSR & UC Certificates)",
])

# TAB 1: Donor 360° Directory
with tab1:
    q = st.text_input("🔍 Quick Search by Name or ID:", placeholder="Type to filter...")
    view_df = filtered_df.copy()
    if q:
        view_df = view_df[
            view_df["name"].str.contains(q, case=False) | view_df["id"].str.contains(q, case=False)
        ]

    st.caption(f"Showing **{len(view_df)}** matching donor records")
    cols = ["id", "name", "region", "donor_type", "program", "amount_inr", "amount_usd", "last_contact", "source", "category", "pan_number"]
    st.dataframe(view_df[cols], use_container_width=True, hide_index=True)

    with st.expander("🔎 View Specific Donor 360° Profile", expanded=True):
        if not view_df.empty:
            selected_id = st.selectbox("Select Donor ID", view_df["id"].tolist())
            d = view_df[view_df["id"] == selected_id].iloc[0]
            c1, c2, c3 = st.columns(3)
            c1.write(f"**Name:** {d['name']}")
            c1.write(f"**Email:** {d['email']}")
            c1.write(f"**Region / Ledger:** {d['region']} ({d['currency']})")
            c2.write(f"**Category:** {d['category']}")
            c2.write(f"**Lifetime Total (INR):** ₹{d['amount_inr']:,.0f}")
            c2.write(f"**Lifetime Total (USD):** ${d['amount_usd']:,.2f}")
            c3.write(f"**Focus Area:** {d['program']}")
            c3.write(f"**PAN / Tax ID:** {d['pan_number']} ({d['pan_status']})")
            c3.write(f"**Compliance:** {d['compliance_status']}")

# TAB 2: Giving Analytics & Cohorts
with tab2:
    st.subheader("Program & Region Giving Breakdown")
    col_a, col_b = st.columns(2)
    with col_a:
        st.write("**Total Giving by Program (INR ₹)**")
        st.bar_chart(filtered_df.groupby("program")["amount_inr"].sum())
    with col_b:
        st.write("**Total Giving by Program (USD $)**")
        st.bar_chart(filtered_df.groupby("program")["amount_usd"].sum())

    cohort_tbl = (
        filtered_df.groupby(["region", "category"], as_index=False)[["amount_inr", "amount_usd"]]
        .sum()
        .sort_values("amount_inr", ascending=False)
    )
    st.write("**Cohort Summary (INR ₹ & USD $)**")
    st.dataframe(cohort_tbl, use_container_width=True, hide_index=True)

# TAB 3: AI Note Processing (Human-in-the-Loop)
with tab3:
    st.subheader("AI Call Note Capture & Human-Reviewed Follow-Up")
    st.caption("Nothing is sent to a donor automatically. All suggestions stay as drafts for staff review.")
    if not filtered_df.empty:
        note_donor = st.selectbox("Link Note to Donor Profile:", filtered_df["id"].tolist(), key="note_donor")
        raw_note = st.text_area(
            "Coordinator Call / Event Note:",
            value="[SIMULATED] Spoke with donor about quarterly Wild Seve updates. Donor requested tax receipt confirmation.",
            height=100,
        )
        draft_reminder = (
            f"Follow up with {note_donor} within 7 days with the requested program update and "
            "verify PAN / KYC documentation before Form 10BD / FCRA filing."
        )
        edited_reminder = st.text_area("Suggested Follow-Up Reminder (Accept / Edit / Reject):", value=draft_reminder, height=80)
        b1, b2 = st.columns(2)
        if b1.button("✅ Accept & Save to Staff Queue"):
            st.session_state.saved_notes.append({"donor_id": note_donor, "note": raw_note, "reminder": edited_reminder, "status": "Approved Draft"})
            st.success(f"Saved human-reviewed reminder for {note_donor}.")
        if b2.button("❌ Reject Suggestion"):
            st.warning("Suggestion discarded. No action logged.")

        if st.session_state.saved_notes:
            st.write("**Staff-Reviewed Reminder Queue**")
            st.dataframe(pd.DataFrame(st.session_state.saved_notes), use_container_width=True, hide_index=True)

# TAB 4: ReconcileFlow & PAN Card / Form 10BD / FCRA
with tab4:
    st.subheader("ReconcileFlow: PAN Card Check, Form 10BD (Indian) & FCRA (International)")
    flagged = filtered_df[filtered_df["compliance_status"].str.contains("Flagged", case=False)]
    c1, c2, c3 = st.columns(3)
    c1.metric("Records Compliant / Ready", len(filtered_df) - len(flagged))
    c2.metric("Flagged (Missing PAN / KYC)", len(flagged))
    c3.metric("Total Value at Risk (INR ₹)", f"₹{flagged['amount_inr'].sum():,.0f}")

    show_flagged_only = st.checkbox("Show only flagged records (Missing PAN / Pending KYC)")
    rec_df = flagged if show_flagged_only else filtered_df
    st.dataframe(
        rec_df[["id", "name", "region", "amount_inr", "amount_usd", "pan_number", "pan_status", "compliance_status"]],
        use_container_width=True,
        hide_index=True,
    )

    if not flagged.empty:
        csv_data = flagged.to_csv(index=False).encode("utf-8")
        st.download_button(
            label="📥 Export Flagged PAN / KYC Exceptions (CSV)",
            data=csv_data,
            file_name="cws_flagged_pan_kyc_exceptions.csv",
            mime="text/csv",
        )

# TAB 5: GrantTrack 135 (CSR Tranches & Utilization Certificates)
with tab5:
    st.subheader("GrantTrack 135: Institutional Tranches & Utilization Certificate (UC) Generator")
    inst_df = filtered_df[filtered_df["donor_type"] == "Institutional"]
    if inst_df.empty:
        st.info("No institutional donors in the current filter selection.")
    else:
        st.dataframe(
            inst_df[["id", "name", "region", "program", "amount_inr", "amount_usd", "tranche_status", "uc_due", "uc_status"]],
            use_container_width=True,
            hide_index=True,
        )

        st.divider()
        st.subheader("📄 Generate Draft Utilization Certificate (UC)")
        uc_id = st.selectbox("Select Institutional Grant for UC Draft:", inst_df["id"].tolist(), key="uc_donor")
        grant = inst_df[inst_df["id"] == uc_id].iloc[0]

        uc_text = (
            f"UTILIZATION CERTIFICATE (DRAFT — SIMULATED DATA)\n"
            f"--------------------------------------------------\n"
            f"Organization: Centre for Wildlife Studies (CWS)\n"
            f"Donor / Partner: {grant['name']} ({grant['id']})\n"
            f"Region / Compliance Track: {grant['region']} — {grant['compliance_status']}\n"
            f"Tax / Registration ID: {grant['pan_number']}\n"
            f"Conservation Program: {grant['program']}\n"
            f"Disbursed Amount (INR): ₹{grant['amount_inr']:,.2f}\n"
            f"Disbursed Amount (USD): ${grant['amount_usd']:,.2f}\n"
            f"Tranche Status: {grant['tranche_status']}\n"
            f"UC Due Date: {grant['uc_due']}\n\n"
            f"Certification: This draft certifies that the above grant allocation is designated "
            f"solely for the specified conservation activities and awaits Finance Sign-Off.\n"
        )
        st.text_area("Draft Utilization Certificate Preview:", value=uc_text, height=260)
        st.download_button(
            label="📥 Download Draft UC (.txt)",
            data=uc_text.encode("utf-8"),
            file_name=f"{grant['id']}_draft_uc.txt",
            mime="text/plain",
        )
