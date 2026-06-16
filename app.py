import os
from datetime import date

import pandas as pd
import plotly.express as px
import streamlit as st

# -----------------------------
# Page Config
# -----------------------------
st.set_page_config(
    page_title="KidneyCare AI",
    page_icon="🩺",
    layout="wide"
)

DATA_FILE = "kidney_data.csv"

# -----------------------------
# Custom CSS
# -----------------------------
st.markdown(
    """
<style>
    .main {
        background: linear-gradient(180deg, #f7fbff 0%, #eef7f3 100%);
    }

    .title-box {
        background: linear-gradient(135deg, #2b7de9, #28b487);
        padding: 24px;
        border-radius: 22px;
        color: white;
        box-shadow: 0 8px 24px rgba(0,0,0,0.14);
        margin-bottom: 18px;
    }

    .title-box h1 {
        margin: 0;
        font-size: 38px;
        font-weight: 800;
    }

    .title-box p {
        margin-top: 8px;
        font-size: 18px;
    }

    .info-card {
        background: white;
        padding: 20px;
        border-radius: 18px;
        box-shadow: 0 5px 18px rgba(0,0,0,0.08);
        margin-bottom: 16px;
        border: 1px solid #edf2f7;
    }

    .info-card h3 {
        margin-top: 0;
        color: #1f3c88;
    }

    .metric-card {
        background: white;
        padding: 20px;
        border-radius: 18px;
        text-align: center;
        box-shadow: 0 5px 18px rgba(0,0,0,0.08);
        margin-bottom: 14px;
        border: 1px solid #edf2f7;
    }

    .metric-value {
        font-size: 30px;
        font-weight: 800;
        color: #1f3c88;
    }

    .metric-label {
        font-size: 15px;
        color: #475569;
        margin-top: 4px;
    }

    .status-green {
        background: #e8fff1;
        color: #146c43;
        padding: 16px;
        border-radius: 14px;
        font-weight: 800;
        border-left: 7px solid #22c55e;
        margin-bottom: 12px;
        font-size: 17px;
    }

    .status-yellow {
        background: #fff9e6;
        color: #8a6d1d;
        padding: 16px;
        border-radius: 14px;
        font-weight: 800;
        border-left: 7px solid #facc15;
        margin-bottom: 12px;
        font-size: 17px;
    }

    .status-red {
        background: #ffecec;
        color: #9f1239;
        padding: 16px;
        border-radius: 14px;
        font-weight: 800;
        border-left: 7px solid #ef4444;
        margin-bottom: 12px;
        font-size: 17px;
    }

    .footer-note {
        background: #f1f5f9;
        padding: 14px;
        border-radius: 14px;
        font-size: 14px;
        color: #334155;
        margin-top: 18px;
        border-left: 5px solid #64748b;
    }

    .simple-step {
        background: #f8fafc;
        padding: 12px;
        border-radius: 12px;
        margin-bottom: 8px;
        border-left: 5px solid #2b7de9;
    }

    div.stButton > button {
        border-radius: 12px;
        padding: 0.65rem 1rem;
        font-weight: 700;
    }
</style>
""",
    unsafe_allow_html=True
)

# -----------------------------
# Helper Functions
# -----------------------------
def load_data():
    if os.path.exists(DATA_FILE):
        return pd.read_csv(DATA_FILE)
    return pd.DataFrame(columns=[
        "Date", "Patient Name", "Creatinine", "eGFR",
        "Urea", "Potassium", "Systolic BP", "Diastolic BP", "Notes"
    ])


def save_data(new_row):
    df = load_data()
    df = pd.concat([df, pd.DataFrame([new_row])], ignore_index=True)
    df.to_csv(DATA_FILE, index=False)


def add_demo_data():
    demo = pd.DataFrame([
        {
            "Date": "2026-01-10",
            "Patient Name": "Demo Patient",
            "Creatinine": 2.1,
            "eGFR": 38,
            "Urea": 46,
            "Potassium": 4.8,
            "Systolic BP": 138,
            "Diastolic BP": 88,
            "Notes": "Regular checkup"
        },
        {
            "Date": "2026-02-10",
            "Patient Name": "Demo Patient",
            "Creatinine": 2.3,
            "eGFR": 34,
            "Urea": 50,
            "Potassium": 5.0,
            "Systolic BP": 142,
            "Diastolic BP": 90,
            "Notes": "Doctor advised monitoring"
        },
        {
            "Date": "2026-03-10",
            "Patient Name": "Demo Patient",
            "Creatinine": 2.5,
            "eGFR": 31,
            "Urea": 55,
            "Potassium": 5.3,
            "Systolic BP": 145,
            "Diastolic BP": 92,
            "Notes": "Continue medicines and follow up"
        }
    ])
    demo.to_csv(DATA_FILE, index=False)


def clean_data(df):
    if df.empty:
        return df
    df = df.copy()
    df["Date"] = pd.to_datetime(df["Date"], errors="coerce")
    numeric_cols = ["Creatinine", "eGFR", "Urea", "Potassium", "Systolic BP", "Diastolic BP"]
    for col in numeric_cols:
        df[col] = pd.to_numeric(df[col], errors="coerce")
    df = df.dropna(subset=["Date"])
    df = df.sort_values("Date")
    return df


def get_latest_record(df):
    df = clean_data(df)
    if df.empty:
        return None
    return df.iloc[-1]


def get_overall_status(latest):
    if latest is None:
        return "No data available. Add the first monthly report.", "yellow"

    creatinine = latest["Creatinine"]
    egfr = latest["eGFR"]
    potassium = latest["Potassium"]
    sbp = latest["Systolic BP"]
    dbp = latest["Diastolic BP"]

    red_conditions = (
        creatinine >= 3.0 or
        egfr < 30 or
        potassium >= 5.5 or
        sbp >= 160 or
        dbp >= 100
    )

    yellow_conditions = (
        creatinine >= 1.5 or
        egfr < 60 or
        potassium >= 5.1 or
        sbp >= 140 or
        dbp >= 90
    )

    if red_conditions:
        return "Alert: Please discuss this report with the doctor soon.", "red"
    if yellow_conditions:
        return "Need doctor discussion: Some values need careful monitoring.", "yellow"
    return "Stable: Continue regular monitoring and doctor follow-up.", "green"


def get_trend_message(df):
    df = clean_data(df)
    if len(df) < 2:
        return "Add at least two reports to compare this month with the previous month."

    prev = df.iloc[-2]
    latest = df.iloc[-1]
    messages = []

    if latest["Creatinine"] > prev["Creatinine"]:
        messages.append(f"Creatinine increased from {prev['Creatinine']} to {latest['Creatinine']}.")
    elif latest["Creatinine"] < prev["Creatinine"]:
        messages.append(f"Creatinine decreased from {prev['Creatinine']} to {latest['Creatinine']}.")
    else:
        messages.append(f"Creatinine is stable at {latest['Creatinine']}.")

    if latest["eGFR"] > prev["eGFR"]:
        messages.append(f"eGFR improved from {prev['eGFR']} to {latest['eGFR']}.")
    elif latest["eGFR"] < prev["eGFR"]:
        messages.append(f"eGFR decreased from {prev['eGFR']} to {latest['eGFR']}.")
    else:
        messages.append(f"eGFR is stable at {latest['eGFR']}.")

    if latest["Potassium"] >= 5.5:
        messages.append("Potassium looks high. Please ask the doctor.")
    elif latest["Potassium"] >= 5.1:
        messages.append("Potassium is slightly high. Monitor carefully.")

    if latest["Systolic BP"] >= 140 or latest["Diastolic BP"] >= 90:
        messages.append("Blood pressure is high. BP control is important for kidney patients.")

    return " ".join(messages)


def render_status_box(message, color):
    if color == "green":
        st.markdown(f'<div class="status-green">🟢 {message}</div>', unsafe_allow_html=True)
    elif color == "yellow":
        st.markdown(f'<div class="status-yellow">🟡 {message}</div>', unsafe_allow_html=True)
    else:
        st.markdown(f'<div class="status-red">🔴 {message}</div>', unsafe_allow_html=True)


def metric_card(label, value):
    st.markdown(
        f"""
        <div class="metric-card">
            <div class="metric-value">{value}</div>
            <div class="metric-label">{label}</div>
        </div>
        """,
        unsafe_allow_html=True
    )


def show_title(title, subtitle):
    st.markdown(
        f"""
        <div class="title-box">
            <h1>{title}</h1>
            <p>{subtitle}</p>
        </div>
        """,
        unsafe_allow_html=True
    )

# -----------------------------
# Sidebar
# -----------------------------
st.sidebar.title("🩺 KidneyCare AI")
st.sidebar.caption("Simple kidney report tracker")

mode = st.sidebar.radio(
    "Select Section",
    ["Home", "Patient Entry", "Simple Patient View", "Doctor Dashboard", "Doctor Summary", "About Project"]
)

st.sidebar.markdown("---")
if st.sidebar.button("Load Demo Data"):
    add_demo_data()
    st.sidebar.success("Demo data added successfully. Refresh or open dashboard.")

st.sidebar.markdown("---")
st.sidebar.info("For demo/share purpose, use sample data. Do not upload private medical data in public apps.")

# -----------------------------
# Load Data
# -----------------------------
df = load_data()

# -----------------------------
# Home
# -----------------------------
if mode == "Home":
    show_title("🩺 KidneyCare AI", "Simple and smart kidney health tracking for patients and families")

    col1, col2 = st.columns([2, 1])

    with col1:
        st.markdown(
            """
            <div class="info-card">
                <h3>Why this app?</h3>
                <p>
                Kidney patients often check <b>creatinine</b>, <b>eGFR</b>, potassium,
                urea, and blood pressure every month. This app helps families save reports,
                see trends, and prepare better for doctor visits.
                </p>
            </div>
            <div class="info-card">
                <h3>What this app does</h3>
                <ul>
                    <li>Save monthly kidney report values</li>
                    <li>Show simple color-based health status</li>
                    <li>Track creatinine, eGFR, potassium, urea, and BP</li>
                    <li>Show trend charts for better understanding</li>
                    <li>Create doctor-ready summary</li>
                </ul>
            </div>
            """,
            unsafe_allow_html=True
        )

    with col2:
        latest = get_latest_record(df)
        status_msg, status_color = get_overall_status(latest)
        st.markdown('<div class="info-card"><h3>Current Quick Status</h3></div>', unsafe_allow_html=True)
        render_status_box(status_msg, status_color)
        st.markdown(
            """
            <div class="footer-note">
            <b>Medical Note:</b> This app is only for tracking and discussion support.
            It is not a diagnosis or treatment tool.
            </div>
            """,
            unsafe_allow_html=True
        )

# -----------------------------
# Patient Entry
# -----------------------------
elif mode == "Patient Entry":
    show_title("➕ Add Monthly Report", "Enter monthly kidney report values manually")

    with st.form("patient_form"):
        c1, c2 = st.columns(2)

        with c1:
            patient_name = st.text_input("Patient Name", value="Demo Patient")
            report_date = st.date_input("Report Date", value=date.today())
            creatinine = st.number_input("Creatinine", min_value=0.0, max_value=20.0, value=1.0, step=0.1)
            egfr = st.number_input("eGFR", min_value=0.0, max_value=150.0, value=60.0, step=1.0)

        with c2:
            urea = st.number_input("Urea / BUN", min_value=0.0, max_value=300.0, value=30.0, step=1.0)
            potassium = st.number_input("Potassium", min_value=0.0, max_value=10.0, value=4.5, step=0.1)
            systolic_bp = st.number_input("Systolic BP", min_value=50, max_value=250, value=120, step=1)
            diastolic_bp = st.number_input("Diastolic BP", min_value=30, max_value=150, value=80, step=1)

        notes = st.text_area("Notes / Symptoms / Medicine Changes")
        submitted = st.form_submit_button("Save Report")

        if submitted:
            new_row = {
                "Date": str(report_date),
                "Patient Name": patient_name,
                "Creatinine": creatinine,
                "eGFR": egfr,
                "Urea": urea,
                "Potassium": potassium,
                "Systolic BP": systolic_bp,
                "Diastolic BP": diastolic_bp,
                "Notes": notes
            }
            save_data(new_row)
            st.success("Report saved successfully!")

# -----------------------------
# Simple Patient View
# -----------------------------
elif mode == "Simple Patient View":
    show_title("🙂 Simple Patient View", "Easy view for patients and family members")

    latest = get_latest_record(df)
    if latest is None:
        st.warning("No data available. Please add monthly report first or load demo data.")
    else:
        status_msg, status_color = get_overall_status(latest)
        render_status_box(status_msg, status_color)

        c1, c2, c3, c4 = st.columns(4)
        with c1:
            metric_card("Creatinine", latest["Creatinine"])
        with c2:
            metric_card("eGFR", latest["eGFR"])
        with c3:
            metric_card("Potassium", latest["Potassium"])
        with c4:
            metric_card("BP", f"{latest['Systolic BP']}/{latest['Diastolic BP']}")

        st.markdown('<div class="info-card"><h3>Simple Explanation</h3></div>', unsafe_allow_html=True)
        st.info(get_trend_message(df))

        st.markdown(
            """
            <div class="info-card">
                <h3>What to do next?</h3>
                <div class="simple-step">1. Show this report to the doctor.</div>
                <div class="simple-step">2. Ask whether creatinine is increasing or stable.</div>
                <div class="simple-step">3. Ask whether eGFR, potassium, and BP are safe.</div>
                <div class="simple-step">4. Follow only the doctor's medicine and diet advice.</div>
            </div>
            """,
            unsafe_allow_html=True
        )

# -----------------------------
# Doctor Dashboard
# -----------------------------
elif mode == "Doctor Dashboard":
    show_title("📊 Doctor Dashboard", "Detailed monitoring dashboard with charts")

    df = clean_data(df)
    if df.empty:
        st.warning("No data available. Please add monthly report first or load demo data.")
    else:
        latest = df.iloc[-1]
        a, b, c, d = st.columns(4)
        with a:
            metric_card("Latest Creatinine", latest["Creatinine"])
        with b:
            metric_card("Latest eGFR", latest["eGFR"])
        with c:
            metric_card("Latest Potassium", latest["Potassium"])
        with d:
            metric_card("Latest BP", f"{latest['Systolic BP']}/{latest['Diastolic BP']}")

        st.markdown("### Saved Records")
        st.dataframe(df, use_container_width=True)

        col1, col2 = st.columns(2)
        with col1:
            fig1 = px.line(df, x="Date", y="Creatinine", markers=True, title="Creatinine Trend")
            st.plotly_chart(fig1, use_container_width=True)
        with col2:
            fig2 = px.line(df, x="Date", y="eGFR", markers=True, title="eGFR Trend")
            st.plotly_chart(fig2, use_container_width=True)

        col3, col4 = st.columns(2)
        with col3:
            fig3 = px.line(df, x="Date", y="Potassium", markers=True, title="Potassium Trend")
            st.plotly_chart(fig3, use_container_width=True)
        with col4:
            fig4 = px.line(df, x="Date", y=["Systolic BP", "Diastolic BP"], markers=True, title="Blood Pressure Trend")
            st.plotly_chart(fig4, use_container_width=True)

        csv = df.to_csv(index=False).encode("utf-8")
        st.download_button("Download Data as CSV", csv, "kidneycare_data.csv", "text/csv")

# -----------------------------
# Doctor Summary
# -----------------------------
elif mode == "Doctor Summary":
    show_title("📝 Doctor Visit Summary", "Quick summary before hospital visit")

    latest = get_latest_record(df)
    if latest is None:
        st.warning("No data available. Please add monthly report first or load demo data.")
    else:
        status_msg, status_color = get_overall_status(latest)
        render_status_box(status_msg, status_color)
        summary_text = get_trend_message(df)

        st.markdown('<div class="info-card"><h3>Latest Report</h3></div>', unsafe_allow_html=True)
        st.write(f"**Patient Name:** {latest['Patient Name']}")
        st.write(f"**Report Date:** {pd.to_datetime(latest['Date']).date()}")
        st.write(f"**Creatinine:** {latest['Creatinine']}")
        st.write(f"**eGFR:** {latest['eGFR']}")
        st.write(f"**Urea / BUN:** {latest['Urea']}")
        st.write(f"**Potassium:** {latest['Potassium']}")
        st.write(f"**Blood Pressure:** {latest['Systolic BP']}/{latest['Diastolic BP']}")

        st.markdown('<div class="info-card"><h3>Trend Summary</h3></div>', unsafe_allow_html=True)
        st.info(summary_text)

        st.markdown('<div class="info-card"><h3>Questions to Ask Doctor</h3></div>', unsafe_allow_html=True)
        st.markdown(
            """
            - Is creatinine stable or increasing?
            - Is eGFR improving or decreasing?
            - Is potassium within safe range?
            - Is blood pressure under control?
            - Do we need diet or medicine changes?
            - When should the next test be done?
            """
        )

        report_text = f"""
KidneyCare AI - Doctor Visit Summary

Patient Name: {latest['Patient Name']}
Report Date: {pd.to_datetime(latest['Date']).date()}

Latest Report:
Creatinine: {latest['Creatinine']}
eGFR: {latest['eGFR']}
Urea/BUN: {latest['Urea']}
Potassium: {latest['Potassium']}
Blood Pressure: {latest['Systolic BP']}/{latest['Diastolic BP']}

Trend Summary:
{summary_text}

Questions to Ask Doctor:
1. Is creatinine stable or increasing?
2. Is eGFR improving or decreasing?
3. Is potassium safe?
4. Is blood pressure controlled?
5. Do we need diet or medicine changes?
6. When is the next kidney test needed?

Disclaimer:
This tool is only for tracking and support. It is not a diagnosis tool.
"""

        st.download_button("Download Doctor Summary", report_text, "doctor_summary.txt", "text/plain")

# -----------------------------
# About Project
# -----------------------------
elif mode == "About Project":
    show_title("ℹ️ About KidneyCare AI", "A real-life healthcare project")

    st.markdown(
        """
        <div class="info-card">
            <h3>Project Idea</h3>
            <p>
            KidneyCare AI is a healthcare tracking app built for kidney patients who regularly check
            creatinine and related values. It helps patients and families save monthly records,
            understand trends, and prepare for doctor visits.
            </p>
        </div>

        <div class="info-card">
            <h3>Why this project is special</h3>
            <ul>
                <li>Inspired by a real family healthcare need</li>
                <li>Useful for both patients and doctors</li>
                <li>Simple for non-technical users</li>
                <li>Professional enough to show in portfolio</li>
            </ul>
        </div>

        <div class="info-card">
            <h3>Tech Stack</h3>
            <ul>
                <li>Python</li>
                <li>Streamlit</li>
                <li>Pandas</li>
                <li>Plotly</li>
                <li>CSV Storage</li>
            </ul>
        </div>

        <div class="info-card">
            <h3>Future Innovations</h3>
            <ul>
                <li>OCR report upload</li>
                <li>AI explanation in simple language</li>
                <li>Voice guidance</li>
                <li>Telugu / English language toggle</li>
                <li>Medicine reminder section</li>
                <li>Diet tracking</li>
            </ul>
        </div>
        """,
        unsafe_allow_html=True
    )

    st.warning("Medical Disclaimer: This app is for educational and tracking purposes only. It does not provide diagnosis or treatment.")
