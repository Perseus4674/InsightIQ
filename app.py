import streamlit as st
import pandas as pd
import plotly.express as px
import google.generativeai as genai
import tempfile
import os
import time
from dotenv import load_dotenv

from utils.insight_engine import generate_ai_summary
from utils.visualizer import auto_generate_visuals
from utils.chat_engine import chat_with_dataset
from utils.pdf_report import generate_pdf_report

load_dotenv()
genai.configure(api_key=os.getenv("GOOGLE_API_KEY"))

st.set_page_config(
    page_title="InsightIQ — AI Business Partner",
    page_icon="🧠",
    layout="wide",
    initial_sidebar_state="expanded"
)

st.markdown("""
    <style>
    html, body, [class*="css"] {
        font-family: 'Inter', sans-serif;
        background: #0e1117;
        color: #e0e0e0;
    }

    ::-webkit-scrollbar {
        width: 10px;
    }
    ::-webkit-scrollbar-track {
        background: #1e1e1e;
    }
    ::-webkit-scrollbar-thumb {
        background: #555;
        border-radius: 5px;
    }

    section[data-testid="stSidebar"] {
        background-color: #121418;
        border-right: 1px solid #2b2b2b;
    }

    .stCard {
        background: linear-gradient(145deg, #1e1e24, #18181d);
        border: 1px solid #333;
        border-radius: 15px;
        padding: 1.5rem;
        box-shadow: 0 4px 15px rgba(0,0,0,0.3);
        transition: transform 0.2s;
    }
    .stCard:hover {
        transform: translateY(-2px);
        border-color: #555;
    }

    div.stButton > button {
        background: linear-gradient(135deg, #2563EB, #1D4ED8);
        color: white;
        border: none;
        border-radius: 8px;
        padding: 0.6em 1.5em;
        font-weight: 600;
        transition: all 0.3s ease;
    }
    div.stButton > button:hover {
        background: linear-gradient(135deg, #3B82F6, #2563EB);
        box-shadow: 0 4px 12px rgba(37, 99, 235, 0.4);
    }

    h1, h2, h3 {
        color: #f0f0f0 !important;
        font-weight: 700;
    }
    .highlight {
        color: #60A5FA;
    }
    </style>
""", unsafe_allow_html=True)

if "df" not in st.session_state:
    st.session_state.df = None
if "analysis_done" not in st.session_state:
    st.session_state.analysis_done = False
if "messages" not in st.session_state:
    st.session_state.messages = [
        {"role": "assistant",
         "content": "Hello! I'm InsightIQ. Upload your data, and I'll help you uncover the hidden stories within it."}
    ]

with st.sidebar:
    st.title("🧠 InsightIQ")
    st.caption("Your AI Business Partner")
    st.markdown("---")

    selected_page = st.radio(
        "Navigate",
        ["Home", "Analysis Dashboard", "Chat with Data", "About"],
        index=0
    )

    st.markdown("---")
    if st.session_state.df is not None:
        st.success(f"✅ Data Loaded: {len(st.session_state.df)} rows")
    else:
        st.info("Waiting for data...")

if selected_page == "Home":
    st.markdown("<h1 style='text-align: center;'>Welcome to <span class='highlight'>InsightIQ</span></h1>",
                unsafe_allow_html=True)
    st.markdown(
        "<p style='text-align: center; font-size: 1.2em; color: #aaa;'>Drop your raw data. Get executive-level strategy.</p>",
        unsafe_allow_html=True)

    st.markdown("---")

    col1, col2, col3 = st.columns(3)

    with col1:
        st.markdown("""
        <div class="stCard">
            <h3>📂 Upload</h3>
            <p>Drag and drop your CSV files. We handle the cleaning and processing instantly.</p>
        </div>
        """, unsafe_allow_html=True)

    with col2:
        st.markdown("""
        <div class="stCard">
            <h3>👁️ Visualize</h3>
            <p>Auto-generated charts and KPIs that matter to your business context.</p>
        </div>
        """, unsafe_allow_html=True)

    with col3:
        st.markdown("""
        <div class="stCard">
            <h3>🤖 Consult</h3>
            <p>Chat with Gemini 2.0 Flash to ask "Why?" and "What next?".</p>
        </div>
        """, unsafe_allow_html=True)

    st.markdown("### 🚀 Get Started")
    uploaded_file = st.file_uploader("Upload your dataset (CSV)", type=["csv"], help="Maximum size 200MB")

    if uploaded_file:
        try:
            df = pd.read_csv(uploaded_file)
            st.session_state.df = df
            st.session_state.analysis_done = False
            st.toast("Data uploaded successfully! Head to the Dashboard.", icon="✅")
            time.sleep(1)
        except Exception as e:
            st.error(f"Oops! Something went wrong reading that file: {e}")

elif selected_page == "Analysis Dashboard":
    st.title("📈 Executive Dashboard")

    if st.session_state.df is None:
        st.warning("Please upload a dataset on the Home page first.")
        st.stop()

    df = st.session_state.df

    if not st.session_state.analysis_done:
        with st.status("🤖 AI is analyzing your data...", expanded=True) as status:
            st.write("🔍 Scanning data structure...")
            time.sleep(0.5)
            st.write("📊 Identifying key trends...")
            time.sleep(0.5)
            st.write("✨ Generating executive insights...")
            status.update(label="Analysis Complete!", state="complete", expanded=False)
        st.session_state.analysis_done = True

    tab1, tab2, tab3 = st.tabs(["📊 Visuals", "🧠 AI Insights", "📄 Export"])

    with tab1:
        st.markdown("### Key Metrics & Trends")
        auto_generate_visuals(df)

    with tab2:
        st.markdown("### 💡 Strategic Analysis")
        if "summary" not in st.session_state:
            st.session_state.summary = generate_ai_summary(df)

        st.markdown(f"""
        <div style="background-color: #1a1e23; padding: 20px; border-radius: 10px; border-left: 5px solid #2563EB;">
            {st.session_state.summary}
        </div>
        """, unsafe_allow_html=True)

    with tab3:
        st.markdown("### 📦 Download Report")
        st.write("Get a professional PDF report containing these insights and charts.")

        if st.button("Generate PDF Report"):
            with st.spinner("Compiling charts and text..."):
                chart_files = []
                tmpdir = tempfile.gettempdir()
                for col in df.select_dtypes(include=["float64", "int64"]).columns[:2]:
                    fig = px.histogram(df, x=col)
                    path = os.path.join(tmpdir, f"{col}_chart.png")
                    fig.write_image(path)
                    chart_files.append(path)

                pdf_path = generate_pdf_report(df, st.session_state.summary, chart_files)

                with open(pdf_path, "rb") as f:
                    st.download_button(
                        label="📥 Download PDF",
                        data=f,
                        file_name="InsightIQ_Report.pdf",
                        mime="application/pdf"
                    )

elif selected_page == "Chat with Data":
    st.title("💬 Chat with InsightIQ")

    if st.session_state.df is None:
        st.info("👋 Hey there! I need a dataset to answer your questions. Please upload one on the Home page.")
    else:
        for message in st.session_state.messages:
            with st.chat_message(message["role"]):
                st.markdown(message["content"])

        if prompt := st.chat_input("Ask me anything about your data (e.g., 'Why did sales drop in March?')"):
            st.session_state.messages.append({"role": "user", "content": prompt})

            with st.chat_message("user"):
                st.markdown(prompt)

            with st.chat_message("assistant"):
                message_placeholder = st.empty()
                full_response = ""

                with st.spinner("Analyzing..."):
                    try:
                        ai_response = chat_with_dataset(st.session_state.df, prompt)

                        for chunk in ai_response.split():
                            full_response += chunk + " "
                            time.sleep(0.02)
                            message_placeholder.markdown(full_response + "▌")

                        message_placeholder.markdown(full_response)
                    except Exception as e:
                        error_msg = "I ran into an issue analyzing that. Could you rephrase?"
                        message_placeholder.markdown(error_msg)
                        full_response = error_msg

            st.session_state.messages.append({"role": "assistant", "content": full_response})

elif selected_page == "About":
    st.title("⚙️ Under the Hood")
    st.markdown("""
        ### Built by Ishan Jain

        **InsightIQ** bridges the gap between raw numbers and human decision-making. 
        It leverages **Google's Gemini 2.0 Flash** for speed and reasoning capabilities.

        #### Tech Stack
        * **Frontend:** Streamlit (Python)
        * **Reasoning:** Gemini 2.0 Flash API
        * **Data Ops:** Pandas & Plotly
    """)

    st.markdown("---")
    st.markdown("Connect on [LinkedIn](https://linkedin.com/in/ishan-jain-40b353346) | View on [GitHub](https://github.com/Perseus4674)")