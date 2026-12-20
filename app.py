import streamlit as st
import pandas as pd
import random

st.set_page_config(
    page_title="CWS Donor Relationship Management (CRM)",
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
if "approved_receipts" not in st.session_state:
    st.session_state.approved_receipts = []

DEFAULT_FX_RATE = 92.36  # 1 USD to INR (Dec 17, 2026 reference)

# --- 2. SYNTHETIC DATASET: ALL 100 DONORS + CONVERSATION HISTORIES (ZERO REAL PII) ---
@st.cache_data
def load_simulated_data(fx_rate: float):
    random.seed(42)
    programs = [
        "Wild Seve (Conflict Relief)",
        "Wild Shaale (Rural Education)",
        "Tiger Corridor Research",
        "General Conservation",
    ]
    staff_owners = [
        "Chirag R",
        "Abdul Rauf",
        "Ashley Philomen",
        "Anand U",
        "Manohar K N",
        "Parthiban D",
    ]
    companies = [
        "Self / Independent",
        "EcoTech Bengaluru",
        "GreenLeaf Analytics",
        "Apex BioSystems",
        "Sahyadri Ventures",
        "Global Nature Partners",
        "Civic Impact Labs",
    ]
    sent_items = [
        "Q3 Wild Seve Field Update PDF",
        "Annual Conservation Impact Report",
        "Thank You Receipt & 80G Confirmation",
        "Webinar Invite: Tiger Corridors",
        "Pitch Deck: Rural Education 2027",
        "Donor Check-in Call Summary",
    ]
    indian_sources = ["Razorpay Website", "Flodesk Newsletter", "Direct Referral", "Webinar"]
    intl_sources = ["International Portal", "Global Foundation Grant", "Flodesk Global Campaign", "Wire Transfer"]

    rows = []
    histories = {}

    for i in range(1, 101):
        is_international = i > 75  # 75 Indian (INR) + 25 International (USD)
        is_institutional = (i % 5 == 0)  # 80% Individual, 20% Institutional
        donor_id = f"SIM_CWS_{100 + i}"
        program = random.choice(programs)
        assigned_staff = random.choice(staff_owners)
        last_sent_item = random.choice(sent_items)

        f_month = random.randint(1, 5)
        f_day = random.randint(1, 28)
        first_interaction = f"2026-{f_month:02d}-{f_day:02d}"

        is_active = (i % 3 != 0)
        if is_active:
            l_month = random.randint(9, 12)
            l_day = random.randint(1, 18)
            donor_status = "Active"
        else:
            l_month = random.randint(4, 7)
            l_day = random.randint(1, 28)
            donor_status = "Inactive"
        last_interaction = f"2026-{l_month:02d}-{l_day:02d}"

        if not is_international:
            region = "Indian"
            currency = "INR"
            donor_type = "Institutional" if is_institutional else "Individual"
            if is_institutional:
                idx = i // 5
                name = f"CSR_Foundation_{idx} [SIMULATED]"
                email = f"csr_foundation_{idx}@example.com"
                company_affiliation = f"CSR Foundation {idx}"
                amount_inr = float(random.choice([250000, 350000, 400000, 500000, 750000]))
                pitched_amount_inr = amount_inr + float(random.choice([100000, 250000, 500000]))
                source = "Direct CSR"
                category = "Institutional Partner"
                pan_number = f"AAACC{1000 + idx}F"
                pan_status = "Verified"
                compliance_status = "80G / Sec 135 Ready"
                tranche_status = random.choice(["Tranche 1 of 2 Disbursed", "Tranche 2 of 3 Disbursed", "Final Tranche Pending"])
                uc_due = f"2027-0{random.randint(1, 3)}-15"
                uc_status = random.choice(["UC Draft Ready", "Pending Finance Sign-Off", "Submitted"])
            else:
                name = f"Supporter_{i} [SIMULATED]"
                email = f"supporter_{i}@example.com"
                company_affiliation = random.choice(companies)
                amount_inr = float(random.choice([1500, 2500, 3000, 5000, 7500, 10000, 15000, 25000]))
                pitched_amount_inr = amount_inr + float(random.choice([2000, 5000, 10000, 25000]))
                source = random.choice(indian_sources)
                category = "Mid-Level Supporter" if amount_inr >= 10000 else "Individual Donor"
                missing_pan = (i % 7 == 0)
                pan_number = "MISSING" if missing_pan else f"ABCPS{1000 + i}K"
                pan_status = "Missing (UPI)" if missing_pan else "Verified"
                compliance_status = "Flagged: Missing PAN" if missing_pan else "80G Ready"
                tranche_status = "N/A"
                uc_due = "N/A"
                uc_status = "N/A"
            amount_usd = round(amount_inr / fx_rate, 2)
            pitched_amount_usd = round(pitched_amount_inr / fx_rate, 2)
            amt_label = f"₹{amount_inr:,.0f}"
            pitch_label = f"₹{pitched_amount_inr:,.0f}"
        else:
            region = "International"
            currency = "USD"
            donor_type = "Institutional" if is_institutional else "Individual"
            idx = i - 75
            if is_institutional:
                name = f"Global_Conservation_Trust_{idx} [SIMULATED]"
                email = f"grants_trust_{idx}@example.com"
                company_affiliation = f"Global Conservation Trust {idx}"
                amount_usd = float(random.choice([5000, 10000, 15000, 20000]))
                pitched_amount_usd = amount_usd + float(random.choice([5000, 10000, 15000]))
                source = "Global Foundation Grant"
                category = "International Partner"
                pan_number = f"FTAX-{2000 + idx}"
                pan_status = "Foreign Tax ID OK"
                compliance_status = "FCRA Verified"
                tranche_status = random.choice(["Grant Tranche 1 of 2", "Grant Tranche 2 of 2"])
                uc_due = f"2027-0{random.randint(1, 3)}-28"
                uc_status = random.choice(["UC Draft Ready", "Pending Board Review", "Submitted"])
            else:
                name = f"Intl_Supporter_{idx} [SIMULATED]"
                email = f"intl_supporter_{idx}@example.com"
                company_affiliation = random.choice(companies)
                amount_usd = float(random.choice([50, 100, 250, 500, 1000]))
                pitched_amount_usd = amount_usd + float(random.choice([100, 250, 500, 1000]))
                source = random.choice([s for s in intl_sources if s != "Global Foundation Grant"])
                category = "Global Mid-Level" if amount_usd >= 500 else "Global Individual"
                pending_kyc = (i % 6 == 0)
                pan_number = "PENDING" if pending_kyc else f"PASS-{3000 + idx}"
                pan_status = "Pending Passport ID" if pending_kyc else "Passport ID OK"
                compliance_status = "Flagged: FCRA KYC Pending" if pending_kyc else "FCRA Verified"
                tranche_status = "N/A"
                uc_due = "N/A"
                uc_status = "N/A"
            amount_inr = round(amount_usd * fx_rate, 2)
            pitched_amount_inr = round(pitched_amount_usd * fx_rate, 2)
            amt_label = f"${amount_usd:,.2f}"
            pitch_label = f"${pitched_amount_usd:,.2f}"

        rows.append({
            "id": donor_id,
            "name": name,
            "region": region,
            "donor_type": donor_type,
            "donor_status": donor_status,
            "program": program,
            "currency": currency,
            "amount_inr": amount_inr,
            "amount_usd": amount_usd,
            "pitched_amount_inr": pitched_amount_inr,
            "pitched_amount_usd": pitched_amount_usd,
            "first_interaction": first_interaction,
            "last_interaction": last_interaction,
            "last_sent_item": last_sent_item,
            "assigned_staff": assigned_staff,
            "company_affiliation": company_affiliation,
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

        # Build simulated multi-step conversation history for EACH donor
        mid_month = min(f_month + 2, max(f_month, l_month))
        mid_date = f"2026-{mid_month:02d}-{random.randint(1, 25):02d}"
        histories[donor_id] = [
            {
                "date": first_interaction,
                "channel": f"Inbound ({source})",
                "staff": assigned_staff,
                "summary": f"[SIMULATED] First interaction. Donor expressed interest in {program}.",
                "sent_item": "Welcome Kit & Program Brochure PDF",
            },
            {
                "date": mid_date,
                "channel": "Email / Call",
                "staff": assigned_staff,
                "summary": f"[SIMULATED] Pitched {pitch_label} contribution for {program}. Received {amt_label}.",
                "sent_item": "Thank You Receipt & Impact Snapshot",
            },
            {
                "date": last_interaction,
                "channel": "Follow-Up Call",
                "staff": assigned_staff,
                "summary": f"[SIMULATED] Latest check-in ({donor_status} donor). Confirmed receipt of prior update and discussed next steps.",
                "sent_item": last_sent_item,
            },
        ]

    return pd.DataFrame(rows), histories

# --- 3. LOGIN GATE (INDIAN vs INTERNATIONAL) ---
if not st.session_state.authenticated:
    _, center, _ = st.columns([1, 1.5, 1])
    with center:
        st.title("🌿 Centre for Wildlife Studies")
        st.subheader("Donor Relationship Management (CRM) Portal")
        st.info("⚠️ **Simulated Sandbox:** Uses only synthetic `SIM_CWS_` records. Zero live donor PII is stored.")

        with st.form("cws_login"):
            staff_name = st.text_input("Staff Name / Coordinator ID", value="Chirag R")
            passcode = st.text_input("Workspace Passcode", type="password", value="cws2026")
            scope = st.radio(
                "Select Donor Ledger & Currency:",
                [
                    "🇮🇳 Indian Donors (INR ₹)",
                    "🌍 International Donors (USD $)",
                    "🌐 Consolidated View (INR ₹ & USD $)",
                ],
            )
            if st.form_submit_button("Login to CRM Workspace →", use_container_width=True):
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
    st.caption(f"User: **{st.session_state.staff_user}** | Relationship CRM")

    scope_options = [
        "🇮🇳 Indian Donors (INR ₹)",
        "🌍 International Donors (USD $)",
        "🌐 Consolidated View (INR ₹ & USD $)",
    ]
    active_scope = st.selectbox(
        "Active Ledger Scope",
        scope_options,
        index=scope_options.index(st.session_state.donor_scope),
    )
    st.session_state.donor_scope = active_scope

    fx_rate = st.number_input("FX Rate (1 USD in ₹)", min_value=50.0, max_value=150.0, value=DEFAULT_FX_RATE, step=0.1)
    df, histories = load_simulated_data(fx_rate)

    if "Indian" in active_scope:
        scoped_df = df[df["region"] == "Indian"].copy()
    elif "International" in active_scope:
        scoped_df = df[df["region"] == "International"].copy()
    else:
        scoped_df = df.copy()

    st.divider()
    st.subheader("Filter CRM Pipeline")
    donor_type = st.radio("Donor Type (Individual First)", ["Individual", "All", "Institutional"])
    status_filter = st.radio("Donor Status", ["All", "Active", "Inactive"])
    staff_list = ["All"] + sorted(scoped_df["assigned_staff"].unique().tolist())
    staff_filter = st.selectbox("Assigned Staff", staff_list)
    programs = ["All"] + sorted(scoped_df["program"].unique().tolist())
    focus = st.selectbox("Conservation Focus", programs)

    filtered_df = scoped_df.copy()
    if donor_type != "All":
        filtered_df = filtered_df[filtered_df["donor_type"] == donor_type]
    if status_filter != "All":
        filtered_df = filtered_df[filtered_df["donor_status"] == status_filter]
    if staff_filter != "All":
        filtered_df = filtered_df[filtered_df["assigned_staff"] == staff_filter]
    if focus != "All":
        filtered_df = filtered_df[filtered_df["program"] == focus]

    if st.button("🔒 Log Out / Switch Region", use_container_width=True):
        st.session_state.authenticated = False
        st.rerun()

# --- 5. TOP-LEVEL ACTIVE vs INACTIVE & PIPELINE DASHBOARD ---
st.title("🌿 CWS Donor Relationship Management (CRM)")
st.caption(f"Workspace: **{active_scope}** | 1 USD = ₹{fx_rate:.2f} | Synthetic Data (`SIM_CWS_101`–`SIM_CWS_200`)")

active_cnt = (scoped_df["donor_status"] == "Active").sum()
inactive_cnt = (scoped_df["donor_status"] == "Inactive").sum()
k1, k2, k3, k4, k5 = st.columns(5)
k1.metric("Active Donors", active_cnt)
k2.metric("Inactive Donors", inactive_cnt)
k3.metric("Total Received (INR ₹)", f"₹{filtered_df['amount_inr'].sum():,.0f}")
k4.metric("Total Received (USD $)", f"${filtered_df['amount_usd'].sum():,.2f}")
k5.metric("Total Pitched (INR ₹)", f"₹{filtered_df['pitched_amount_inr'].sum():,.0f}")

tab1, tab2, tab3, tab4, tab5, tab6 = st.tabs([
    "📋 Donor 360° & Full History",
    "📊 Active vs. Inactive Dashboard",
    "🧠 AI Note Processing",
    "🧾 Thank You Receipts",
    "⚖️ PAN / Tax Check",
    "🏛️ GrantTrack 135 (UC Certificates)",
])

# TAB 1: Donor 360° CRM Directory + FULL CONVERSATION HISTORY
with tab1:
    q = st.text_input("🔍 Quick Search by Name, ID, Company, or Staff:", placeholder="e.g. SIM_CWS_101...")
    view_df = filtered_df.copy()
    if q:
        view_df = view_df[
            view_df["name"].str.contains(q, case=False)
            | view_df["id"].str.contains(q, case=False)
            | view_df["company_affiliation"].str.contains(q, case=False)
            | view_df["assigned_staff"].str.contains(q, case=False)
        ]

    st.caption(f"Showing **{len(view_df)}** matching donor records")
    cols = [
        "id", "name", "donor_status", "donor_type", "assigned_staff",
        "company_affiliation", "first_interaction", "last_interaction",
        "last_sent_item", "pitched_amount_inr", "amount_inr", "amount_usd",
    ]
    st.dataframe(view_df[cols], use_container_width=True, hide_index=True)

    with st.expander("🔎 View Specific Donor 360° Profile & Full Conversation History", expanded=True):
        if not view_df.empty:
            selected_id = st.selectbox("Select Donor ID to inspect full history", view_df["id"].tolist())
            d = view_df[view_df["id"] == selected_id].iloc[0]
            c1, c2, c3 = st.columns(3)
            c1.write(f"**Name:** {d['name']}")
            c1.write(f"**Status:** {d['donor_status']}")
            c1.write(f"**Company / Affiliation:** {d['company_affiliation']}")
            c1.write(f"**Assigned Staff:** {d['assigned_staff']}")
            c2.write(f"**First Interaction:** {d['first_interaction']}")
            c2.write(f"**Last Interaction:** {d['last_interaction']}")
            c2.write(f"**Last Item Sent:** {d['last_sent_item']}")
            c2.write(f"**Acquisition Source:** {d['source']}")
            c3.write(f"**Pitched Amount:** ₹{d['pitched_amount_inr']:,.0f} (${d['pitched_amount_usd']:,.2f})")
            c3.write(f"**Received Amount:** ₹{d['amount_inr']:,.0f} (${d['amount_usd']:,.2f})")
            c3.write(f"**PAN / Tax ID:** {d['pan_number']} ({d['pan_status']})")
            c3.write(f"**Focus Area:** {d['program']}")

            st.divider()
            st.subheader(f"💬 Full Conversation & Interaction History — {selected_id}")
            donor_history = list(histories.get(selected_id, []))
            # Append any new human-reviewed notes saved for this donor during the session
            for n in st.session_state.saved_notes:
                if n["donor_id"] == selected_id:
                    donor_history.append({
                        "date": "2026-12-20",
                        "channel": "AI Note Capture (Approved)",
                        "staff": st.session_state.staff_user,
                        "summary": f"{n['note']} | Reminder: {n['reminder']}",
                        "sent_item": "Draft Pending Manual Dispatch",
                    })
            st.dataframe(pd.DataFrame(donor_history), use_container_width=True, hide_index=True)

# TAB 2: Active vs. Inactive Dashboard
with tab2:
    st.subheader("Active vs. Inactive Donor Breakdown")
    col_a, col_b = st.columns(2)
    with col_a:
        st.write("**Donor Count: Active vs. Inactive**")
        st.bar_chart(scoped_df["donor_status"].value_counts())
    with col_b:
        st.write("**Active vs. Inactive by Donor Type (INR ₹ Pitched)**")
        st.bar_chart(scoped_df.groupby(["donor_status", "donor_type"])["pitched_amount_inr"].sum().unstack(fill_value=0))

    st.write("**Summary by Status & Staff Owner**")
    owner_tbl = (
        scoped_df.groupby(["assigned_staff", "donor_status"], as_index=False)[["amount_inr", "pitched_amount_inr"]]
        .sum()
        .sort_values("pitched_amount_inr", ascending=False)
    )
    st.dataframe(owner_tbl, use_container_width=True, hide_index=True)

# TAB 3: AI Note Processing (Human-in-the-Loop)
with tab3:
    st.subheader("Call Note Capture & Human-Reviewed Follow-Up")
    st.caption("Accepted notes automatically appear in that donor's Full Conversation History in Tab 1.")
    if not filtered_df.empty:
        note_donor = st.selectbox("Link Note to Donor Profile:", filtered_df["id"].tolist(), key="note_donor")
        raw_note = st.text_area(
            "Coordinator Call / Meeting Note:",
            value="[SIMULATED] Spoke with donor regarding next quarter's Wild Seve support. Shared program overview.",
            height=100,
        )
        draft_reminder = (
            f"Follow up with {note_donor} within 7 days to confirm pledged amount, "
            "log what was sent, and verify tax/receipt details before dispatching a Thank You receipt."
        )
        edited_reminder = st.text_area("Suggested Follow-Up Reminder (Accept / Edit / Reject):", value=draft_reminder, height=80)
        b1, b2 = st.columns(2)
        if b1.button("✅ Accept & Save to Donor History"):
            st.session_state.saved_notes.append({
                "donor_id": note_donor,
                "note": raw_note,
                "reminder": edited_reminder,
                "status": "Approved Draft",
            })
            st.success(f"Saved note to {note_donor}'s conversation history. Nothing was sent automatically.")
        if b2.button("❌ Reject Suggestion"):
            st.warning("Suggestion discarded. No action logged.")

        if st.session_state.saved_notes:
            st.write("**Staff-Reviewed Reminder Queue**")
            st.dataframe(pd.DataFrame(st.session_state.saved_notes), use_container_width=True, hide_index=True)

# TAB 4: Thank You Receipts
with tab4:
    st.subheader("Thank You Receipt Generator (Human-Reviewed Draft)")
    st.caption("Review and approve manually before sending to any donor.")
    if not filtered_df.empty:
        rec_id = st.selectbox("Select Donor for Thank You Receipt:", filtered_df["id"].tolist(), key="rec_donor")
        donor = filtered_df[filtered_df["id"] == rec_id].iloc[0]

        receipt_text = (
            f"THANK YOU RECEIPT (DRAFT — SIMULATED DATA)\n"
            f"--------------------------------------------------\n"
            f"Organization: Centre for Wildlife Studies (CWS)\n"
            f"Donor Name: {donor['name']} ({donor['id']})\n"
            f"Company / Affiliation: {donor['company_affiliation']}\n"
            f"Assigned Coordinator: {donor['assigned_staff']}\n"
            f"Region / Tax Track: {donor['region']} — {donor['compliance_status']}\n"
            f"PAN / Tax ID: {donor['pan_number']}\n"
            f"Conservation Program: {donor['program']}\n"
            f"Amount Received (INR): ₹{donor['amount_inr']:,.2f}\n"
            f"Amount Received (USD): ${donor['amount_usd']:,.2f}\n"
            f"Date of Last Interaction: {donor['last_interaction']}\n\n"
            f"Dear {donor['name'].replace(' [SIMULATED]', '')},\n"
            f"Thank you for your generous contribution toward {donor['program']}. "
            f"Your support directly strengthens our field conservation work.\n\n"
            f"Warm regards,\n{donor['assigned_staff']} | Centre for Wildlife Studies\n"
        )
        edited_receipt = st.text_area("Editable Thank You Receipt Draft:", value=receipt_text, height=260)
        c1, c2 = st.columns(2)
        if c1.button("✅ Mark Receipt Approved for Manual Sending"):
            st.session_state.approved_receipts.append({
                "donor_id": donor["id"],
                "donor_name": donor["name"],
                "assigned_staff": donor["assigned_staff"],
                "amount_inr": donor["amount_inr"],
                "status": "Approved for Manual Send",
            })
            st.success(f"Approved Thank You receipt draft for {donor['id']}.")
        c2.download_button(
            label="📥 Download Thank You Receipt Draft (.txt)",
            data=edited_receipt.encode("utf-8"),
            file_name=f"{donor['id']}_thank_you_receipt.txt",
            mime="text/plain",
        )

        if st.session_state.approved_receipts:
            st.write("**Approved Receipt Queue (Manual Dispatch)**")
            st.dataframe(pd.DataFrame(st.session_state.approved_receipts), use_container_width=True, hide_index=True)

# TAB 5: Lightweight PAN / Tax Check
with tab5:
    st.subheader("PAN / KYC Check (Lightweight Reference)")
    flagged = filtered_df[filtered_df["compliance_status"].str.contains("Flagged", case=False)]
    c1, c2 = st.columns(2)
    c1.metric("Records Ready", len(filtered_df) - len(flagged))
    c2.metric("Flagged (Missing PAN / KYC)", len(flagged))

    show_flagged_only = st.checkbox("Show only flagged records (Missing PAN / Pending KYC)")
    rec_df = flagged if show_flagged_only else filtered_df
    st.dataframe(
        rec_df[["id", "name", "donor_status", "region", "assigned_staff", "pan_number", "pan_status", "compliance_status"]],
        use_container_width=True,
        hide_index=True,
    )
    if not flagged.empty:
        st.download_button(
            label="📥 Export Flagged PAN / KYC Exceptions (CSV)",
            data=flagged.to_csv(index=False).encode("utf-8"),
            file_name="cws_flagged_pan_kyc_exceptions.csv",
            mime="text/csv",
        )

# TAB 6: GrantTrack 135 (CSR Tranches & Utilization Certificates)
with tab6:
    st.subheader("GrantTrack 135: Institutional Tranches & Utilization Certificate (UC) Generator")
    inst_df = scoped_df[scoped_df["donor_type"] == "Institutional"]
    if inst_df.empty:
        st.info("No institutional donors in the current ledger scope.")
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
