import os
import requests
import streamlit as st

# =========================
# Configuration
# =========================

API_URL = os.getenv("API_URL", "https://ngo-beneficiary-eligibility-analyzer.onrender.com")

st.set_page_config(
    page_title="NGO Beneficiary Eligibility Analyzer",
    page_icon="🤝",
    layout="wide",
    initial_sidebar_state="expanded",
)

# =========================
# Global styling
# =========================

st.markdown(
    """
    <style>
        /* Overall page */
        .main {
            background-color: #f7f9fb;
        }
        #MainMenu, footer {visibility: hidden;}

        /* Typography */
        html, body, [class*="css"] {
            font-family: "Segoe UI", "Helvetica Neue", Arial, sans-serif;
        }

        /* Header banner */
        .app-header {
            background: linear-gradient(135deg, #0f766e 0%, #134e4a 100%);
            padding: 2rem 2.5rem;
            border-radius: 14px;
            color: #ffffff;
            margin-bottom: 1.75rem;
        }
        .app-header h1 {
            margin: 0;
            font-size: 2rem;
            font-weight: 700;
        }
        .app-header p {
            margin-top: 0.4rem;
            font-size: 1rem;
            opacity: 0.9;
        }

        /* Section cards */
        .section-card {
            background: #ffffff;
            padding: 1.75rem;
            border-radius: 14px;
            box-shadow: 0 1px 3px rgba(0,0,0,0.08);
            border: 1px solid #e5e9ec;
            margin-bottom: 1.5rem;
        }
        .section-card h3 {
            margin-top: 0;
        }

        /* Buttons */
        div.stButton > button {
            background-color: #0f766e;
            color: white;
            border-radius: 8px;
            padding: 0.55rem 1.6rem;
            font-weight: 600;
            border: none;
            transition: background-color 0.2s ease;
        }
        div.stButton > button:hover {
            background-color: #0b5c56;
            color: white;
        }

        /* Result badges */
        .result-eligible {
            background-color: #ecfdf5;
            border: 1px solid #10b981;
            color: #065f46;
            padding: 1rem 1.25rem;
            border-radius: 10px;
            font-size: 1.05rem;
            font-weight: 600;
        }
        .result-not-eligible {
            background-color: #fef2f2;
            border: 1px solid #ef4444;
            color: #991b1b;
            padding: 1rem 1.25rem;
            border-radius: 10px;
            font-size: 1.05rem;
            font-weight: 600;
        }

        /* Sidebar */
        section[data-testid="stSidebar"] {
            background-color: #0f172a;
        }
        section[data-testid="stSidebar"] * {
            color: #e2e8f0 !important;
        }
    </style>
    """,
    unsafe_allow_html=True,
)

# =========================
# Sidebar
# =========================

with st.sidebar:
    st.markdown("## 🤝 About")
    st.markdown(
        "This tool helps NGO staff quickly assess whether an applicant "
        "is likely to be **eligible** for a beneficiary support program, "
        "using a trained machine learning model."
    )
    st.markdown("---")
    st.markdown("### How it works")
    st.markdown(
        "1. Enter applicant details\n"
        "2. Click **Predict**\n"
        "3. Review the eligibility result and confidence score"
    )
    st.markdown("---")
    st.markdown("### API status")
    try:
        health = requests.get(f"{API_URL}/", timeout=3)
        if health.status_code == 200:
            st.success("Backend connected")
        else:
            st.warning(f"Backend responded with status {health.status_code}")
    except Exception:
        st.error("Backend unreachable")
    st.caption(f"Endpoint: {API_URL}")

# =========================
# Header
# =========================

st.markdown(
    """
    <div class="app-header">
        <h1>NGO Beneficiary Eligibility Analyzer</h1>
        <p>Predict applicant eligibility instantly using a trained machine learning model.</p>
    </div>
    """,
    unsafe_allow_html=True,
)

# =========================
# Tabs
# =========================

tab_predict, tab_insights = st.tabs(["🔍 Eligibility Prediction", "📊 Dataset Insights"])

# ---------- Prediction Tab ----------
with tab_predict:
    st.markdown('<div class="section-card">', unsafe_allow_html=True)
    st.subheader("Applicant Details")

    col1, col2, col3 = st.columns(3)
    with col1:
        age = st.number_input("Age", min_value=0, max_value=120, value=30)
    with col2:
        income = st.number_input("Family Income (monthly)", min_value=0, value=10000, step=500)
    with col3:
        family_members = st.number_input("Family Members", min_value=1, value=4)

    col4, col5, col6 = st.columns(3)
    with col4:
        employment_status = st.selectbox(
            "Employment Status",
            ["Employed", "Unemployed", "Part-time"],
        )
    with col5:
        education_level = st.selectbox(
            "Education Level",
            ["Diploma", "Undergraduate", "Graduate", "Postgraduate"],
        )
    with col6:
        disability_status = st.selectbox(
            "Disability Status",
            ["Yes", "No"],
        )

    st.markdown("<br>", unsafe_allow_html=True)
    predict_clicked = st.button("Predict Eligibility", use_container_width=False)
    st.markdown("</div>", unsafe_allow_html=True)

    if predict_clicked:
        payload = {
            "age": age,
            "income": income,
            "family_members": family_members,
            "employment_status": employment_status,
            "education_level": education_level,
            "disability_status": disability_status,
        }

        with st.spinner("Analyzing applicant profile..."):
            try:
                response = requests.post(f"{API_URL}/predict", json=payload, timeout=15)
                response.raise_for_status()
                result = response.json()

                prediction = result.get("prediction", "Unknown")
                confidence = result.get("confidence", 0) * 100

                st.markdown('<div class="section-card">', unsafe_allow_html=True)
                st.subheader("Result")

                res_col, conf_col = st.columns([2, 1])
                with res_col:
                    css_class = (
                        "result-eligible" if prediction == "Eligible" else "result-not-eligible"
                    )
                    icon = "✅" if prediction == "Eligible" else "❌"
                    st.markdown(
                        f'<div class="{css_class}">{icon} Prediction: {prediction}</div>',
                        unsafe_allow_html=True,
                    )
                with conf_col:
                    st.metric("Model Confidence", f"{confidence:.2f}%")

                st.progress(min(max(confidence / 100, 0.0), 1.0))
                st.markdown("</div>", unsafe_allow_html=True)

            except requests.exceptions.RequestException as e:
                st.error(f"Could not reach the prediction service: {e}")
            except Exception as e:
                st.error(f"Unexpected error: {e}")

# ---------- Insights Tab ----------
with tab_insights:
    st.markdown('<div class="section-card">', unsafe_allow_html=True)
    st.subheader("Income Distribution")
    st.image("screenshots/income_distribution.png", use_container_width=True)
    st.markdown("</div>", unsafe_allow_html=True)

    st.markdown('<div class="section-card">', unsafe_allow_html=True)
    st.subheader("Eligibility Distribution")
    st.image("screenshots/eligibility_distribution.png", use_container_width=True)
    st.markdown("</div>", unsafe_allow_html=True)

    st.markdown('<div class="section-card">', unsafe_allow_html=True)
    st.subheader("Education Level Distribution")
    st.image("screenshots/education_distribution.png", use_container_width=True)
    st.markdown("</div>", unsafe_allow_html=True)

st.caption("NGO Beneficiary Eligibility Analyzer · Powered by a trained ML classification model")
