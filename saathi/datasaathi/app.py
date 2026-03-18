"""
DataSaathi — AI-Powered Business Intelligence for Indian SMBs
Main Streamlit Application
"""

import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt
import matplotlib
matplotlib.use("Agg")
import re
import os

from database import init_db, save_upload, get_history, get_recent_uploads
from gemini import configure_gemini, get_insights, chat_with_data
from whatsapp import send_whatsapp_summary, format_summary_message

# ─── Page Config ────────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="DataSaathi — AI Business Intelligence",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ─── Custom CSS ─────────────────────────────────────────────────────────────────
st.markdown("""
<style>
    #MainMenu {visibility: hidden;}
    footer {visibility: hidden;}
    header {visibility: hidden;}

    .block-container {
        padding-top: 1rem;
        padding-bottom: 1rem;
    }

    .hero-banner {
        background: linear-gradient(135deg, #1565c0 0%, #0d47a1 50%, #1a237e 100%);
        padding: 2rem;
        border-radius: 16px;
        text-align: center;
        margin-bottom: 2rem;
        box-shadow: 0 8px 32px rgba(13, 71, 161, 0.3);
    }
    .hero-banner h1 { color: #ffffff; font-size: 2.4rem; font-weight: 800; margin: 0; letter-spacing: 2px; }
    .hero-banner p { color: #90caf9; font-size: 1rem; margin: 0.5rem 0 0 0; }

    .kpi-card {
        background: #ffffff; border-radius: 12px; padding: 1.5rem 1rem;
        text-align: center; box-shadow: 0 2px 12px rgba(0,0,0,0.06);
        border-top: 4px solid #1565c0; margin-bottom: 1rem;
    }
    .kpi-card .label { font-size: 0.75rem; color: #78909c; text-transform: uppercase; letter-spacing: 1px; font-weight: 600; margin-bottom: 0.3rem; }
    .kpi-card .value { font-size: 1.5rem; color: #1565c0; font-weight: 700; }
    .kpi-card .value.green { color: #2e7d32; }
    .kpi-card .value.red { color: #c62828; }

    .section-title {
        font-size: 1.2rem; font-weight: 700; color: #1565c0;
        margin: 2rem 0 1rem 0; padding-bottom: 0.5rem;
        border-bottom: 3px solid #e3f2fd;
    }

    .insight-card {
        background: #ffffff; border-radius: 12px; padding: 1.5rem;
        box-shadow: 0 2px 12px rgba(0,0,0,0.06); border-left: 5px solid #2e7d32;
        margin-bottom: 1rem; line-height: 1.8; color: #1a1a2e;
    }
    .insight-card * { color: #1a1a2e; }
    .insight-card strong, .insight-card b { color: #0d47a1; }

    .chat-q {
        background: #e3f2fd; border-radius: 12px; padding: 0.8rem 1.2rem;
        margin: 0.5rem 0; font-weight: 600; color: #1a1a2e;
    }
    .chat-a {
        background: #ffffff; border-radius: 12px; padding: 1rem 1.2rem;
        margin: 0.3rem 0 1.2rem 0; box-shadow: 0 1px 6px rgba(0,0,0,0.05);
        border-left: 4px solid #1565c0; line-height: 1.7; color: #1a1a2e;
    }
    .chat-a * { color: #1a1a2e; }

    .welcome-panel { text-align: center; padding: 4rem 2rem; color: #546e7a; }
    .welcome-panel h2 { color: #1565c0; margin-bottom: 0.5rem; }

    /* Sidebar */
    .sidebar-brand {
        background: linear-gradient(135deg, #1565c0, #0d47a1);
        padding: 1.2rem 1rem; border-radius: 12px;
        text-align: center; margin-bottom: 0.5rem;
    }
    .sidebar-brand h2 { color: #ffffff !important; font-size: 1.4rem; font-weight: 800; margin: 0; letter-spacing: 1px; }
    .sidebar-brand p { color: #90caf9 !important; font-size: 0.78rem; margin: 0.2rem 0 0 0; }

    .sidebar-section {
        font-size: 0.72rem; font-weight: 700; color: #7a8599 !important;
        text-transform: uppercase; letter-spacing: 1.5px; margin: 1rem 0 0.4rem 0;
    }
</style>
""", unsafe_allow_html=True)

# ─── Session State ──────────────────────────────────────────────────────────────
if "df" not in st.session_state:
    st.session_state.df = None
if "insights" not in st.session_state:
    st.session_state.insights = None
if "chat_history" not in st.session_state:
    st.session_state.chat_history = []
if "data_summary" not in st.session_state:
    st.session_state.data_summary = None

# ─── Init ────────────────────────────────────────────────────────────────────────
init_db()


# ─── Helpers ─────────────────────────────────────────────────────────────────────
def _find_col(df, keywords):
    for c in df.columns:
        for kw in keywords:
            if kw in c.lower():
                return c
    return None


def generate_data_summary(df):
    parts = [
        f"Dataset: {len(df)} rows, {len(df.columns)} columns.",
        f"Columns: {', '.join(df.columns.tolist())}",
    ]
    for c in df.select_dtypes(include=["number"]).columns:
        parts.append(f"{c}: min={df[c].min()}, max={df[c].max()}, mean={df[c].mean():.2f}, total={df[c].sum()}")

    product_col = _find_col(df, ["product", "item", "name"])
    revenue_col = _find_col(df, ["revenue", "sales", "amount"])
    units_col = _find_col(df, ["unit", "quantity", "qty"])
    date_col = _find_col(df, ["date", "time"])

    if product_col and revenue_col:
        pr = df.groupby(product_col)[revenue_col].sum().sort_values(ascending=False)
        parts.append(f"\nRevenue by product:\n{pr.to_string()}")
        parts.append(f"Top product: {pr.index[0]} (₹{pr.iloc[0]:,.0f})")
        parts.append(f"Worst product: {pr.index[-1]} (₹{pr.iloc[-1]:,.0f})")

    if product_col and units_col:
        pu = df.groupby(product_col)[units_col].sum().sort_values(ascending=False)
        parts.append(f"\nUnits by product:\n{pu.to_string()}")

    if date_col and revenue_col:
        try:
            df_copy = df.copy()
            df_copy[date_col] = pd.to_datetime(df_copy[date_col])
            dr = df_copy.groupby(date_col)[revenue_col].sum()
            parts.append(f"\nDaily revenue:\n{dr.to_string()}")
        except Exception:
            pass

    return "\n".join(parts)


def get_summary_dict(df):
    s = {"num_rows": len(df)}
    revenue_col = _find_col(df, ["revenue", "sales", "amount"])
    units_col = _find_col(df, ["unit", "quantity"])
    product_col = _find_col(df, ["product", "item", "name"])
    if revenue_col:
        s["total_revenue"] = float(df[revenue_col].sum())
    if units_col:
        s["total_units"] = int(df[units_col].sum())
    if product_col and revenue_col:
        pr = df.groupby(product_col)[revenue_col].sum().sort_values(ascending=False)
        s["top_product"] = str(pr.index[0])
        s["worst_product"] = str(pr.index[-1])
    return s


# ═══════════════════════════════════════════════════════════════════════════════
# SIDEBAR — Clean & Simple
# ═══════════════════════════════════════════════════════════════════════════════
with st.sidebar:
    st.markdown("""
    <div class="sidebar-brand">
        <h2>📊 DataSaathi</h2>
        <p>AI Business Intelligence</p>
    </div>
    """, unsafe_allow_html=True)

    # Navigation
    st.markdown('<div class="sidebar-section">Navigation</div>', unsafe_allow_html=True)
    page = st.radio(
        "Go to",
        ["📤 Upload & Analyze", "📜 View History", "⚙️ Settings"],
        captions=[
            "Upload CSV/Excel & view dashboard",
            "See past uploads & compare data",
            "API keys, WhatsApp & app info"
        ]
    )

    st.divider()

    # Gemini API Key
    st.markdown('<div class="sidebar-section">Google Gemini AI</div>', unsafe_allow_html=True)
    gemini_key = st.text_input(
        "🔑 Gemini API Key",
        type="password",
        key="gemini_api_key",
        help="Get your free key at ai.google.dev"
    )
    if gemini_key:
        configure_gemini(gemini_key)
        st.success("✅ AI Ready")
    else:
        st.warning("⚠️ Enter API key to use AI")
        st.caption("[Get free key →](https://ai.google.dev)")

    st.divider()

    # Language
    st.markdown('<div class="sidebar-section">Language</div>', unsafe_allow_html=True)
    hindi_mode = st.toggle("🇮🇳 Enable Hindi Mode", help="AI will respond in Hindi (Roman script)")
    lang = "Hindi" if hindi_mode else "English"
    if hindi_mode:
        st.markdown("🟢 AI responses in **Hindi** (Romanised)")
    else:
        st.markdown("🔵 AI responses in **English**")


# ═══════════════════════════════════════════════════════════════════════════════
# HEADER
# ═══════════════════════════════════════════════════════════════════════════════
st.markdown("""
<div class="hero-banner">
    <h1>📊 DataSaathi</h1>
    <p>AI-Powered Business Intelligence for Indian SMBs</p>
</div>
""", unsafe_allow_html=True)


# ═══════════════════════════════════════════════════════════════════════════════
# PAGE — UPLOAD & ANALYZE
# ═══════════════════════════════════════════════════════════════════════════════
if page == "📤 Upload & Analyze":

    st.markdown('<div class="section-title">📤 Upload Your Business Data</div>', unsafe_allow_html=True)

    col_up, col_sample = st.columns([4, 1])
    with col_up:
        uploaded_file = st.file_uploader("Upload CSV or Excel", type=["csv", "xlsx", "xls"],
                                         label_visibility="collapsed")
    with col_sample:
        use_sample = st.button("📂 Sample Data", use_container_width=True)

    if uploaded_file is not None:
        try:
            st.session_state.df = pd.read_csv(uploaded_file) if uploaded_file.name.endswith(".csv") else pd.read_excel(uploaded_file)
            st.success(f"✅ **{uploaded_file.name}** loaded — {len(st.session_state.df)} rows")
            save_upload(uploaded_file.name, get_summary_dict(st.session_state.df))
        except Exception as e:
            st.error(f"Error: {e}")

    if use_sample:
        sample_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "sample_data.csv")
        if os.path.exists(sample_path):
            st.session_state.df = pd.read_csv(sample_path)
            st.success(f"✅ Sample data loaded — {len(st.session_state.df)} rows")
            save_upload("sample_data.csv", get_summary_dict(st.session_state.df))
        else:
            st.error("sample_data.csv not found!")

    # Dashboard
    if st.session_state.df is not None:
        df = st.session_state.df
        st.session_state.data_summary = generate_data_summary(df)

        with st.expander("📋 Data Preview", expanded=False):
            st.dataframe(df.head(15), use_container_width=True, hide_index=True)

        revenue_col = _find_col(df, ["revenue", "sales", "amount"])
        units_col = _find_col(df, ["unit", "quantity"])
        product_col = _find_col(df, ["product", "item", "name"])
        date_col = _find_col(df, ["date", "time"])

        # KPI Cards
        st.markdown('<div class="section-title">📈 Dashboard</div>', unsafe_allow_html=True)
        k1, k2, k3, k4 = st.columns(4)

        total_revenue = df[revenue_col].sum() if revenue_col else 0
        total_units = int(df[units_col].sum()) if units_col else 0
        top_product = worst_product = "N/A"
        if product_col and revenue_col:
            pr = df.groupby(product_col)[revenue_col].sum().sort_values(ascending=False)
            top_product = pr.index[0]
            worst_product = pr.index[-1]

        with k1:
            st.markdown(f'<div class="kpi-card"><div class="label">💰 Total Revenue</div><div class="value">₹{total_revenue:,.0f}</div></div>', unsafe_allow_html=True)
        with k2:
            st.markdown(f'<div class="kpi-card"><div class="label">📦 Units Sold</div><div class="value">{total_units:,}</div></div>', unsafe_allow_html=True)
        with k3:
            st.markdown(f'<div class="kpi-card"><div class="label">🏆 Top Product</div><div class="value green">{top_product}</div></div>', unsafe_allow_html=True)
        with k4:
            st.markdown(f'<div class="kpi-card"><div class="label">⚠️ Needs Attention</div><div class="value red">{worst_product}</div></div>', unsafe_allow_html=True)

        # Charts
        ch1, ch2 = st.columns(2)

        if product_col and revenue_col:
            with ch1:
                product_revenue = df.groupby(product_col)[revenue_col].sum().sort_values(ascending=True)
                fig, ax = plt.subplots(figsize=(6, 4))
                colors = ["#90caf9" if i < len(product_revenue) - 1 else "#1565c0" for i in range(len(product_revenue))]
                ax.barh(product_revenue.index, product_revenue.values, color=colors, height=0.6)
                for i, (val, name) in enumerate(zip(product_revenue.values, product_revenue.index)):
                    ax.text(val + 80, i, f"₹{val:,.0f}", va="center", fontsize=8, color="#333")
                ax.set_title("Revenue by Product", fontsize=12, fontweight="bold", color="#1565c0", pad=12)
                ax.set_xlabel("")
                ax.spines["top"].set_visible(False)
                ax.spines["right"].set_visible(False)
                ax.spines["bottom"].set_visible(False)
                ax.tick_params(bottom=False, labelbottom=False)
                plt.tight_layout()
                st.pyplot(fig)
                plt.close()

        if date_col and revenue_col:
            with ch2:
                try:
                    df_chart = df.copy()
                    df_chart[date_col] = pd.to_datetime(df_chart[date_col])
                    daily = df_chart.groupby(date_col)[revenue_col].sum().sort_index()
                    fig, ax = plt.subplots(figsize=(6, 4))
                    ax.plot(daily.index, daily.values, color="#1565c0", linewidth=2.5, marker="o",
                            markersize=5, markerfacecolor="#ffffff", markeredgewidth=2, markeredgecolor="#1565c0")
                    ax.fill_between(daily.index, daily.values, alpha=0.08, color="#1565c0")
                    ax.set_title("Revenue Trend", fontsize=12, fontweight="bold", color="#1565c0", pad=12)
                    ax.spines["top"].set_visible(False)
                    ax.spines["right"].set_visible(False)
                    ax.tick_params(axis="x", rotation=45)
                    ax.yaxis.set_major_formatter(plt.FuncFormatter(lambda x, _: f"₹{x:,.0f}"))
                    plt.tight_layout()
                    st.pyplot(fig)
                    plt.close()
                except Exception:
                    st.info("Could not parse dates for trend chart.")

        # AI Insights
        st.markdown('<div class="section-title">🤖 AI Business Insights</div>', unsafe_allow_html=True)

        if st.button("✨ Generate Insights", type="primary", use_container_width=True):
            if not gemini_key:
                st.error("⚠️ Please enter your Gemini API key in the sidebar to use AI features.")
            else:
                with st.spinner("Analyzing your data with AI…"):
                    success, result = get_insights(st.session_state.data_summary, lang)
                    if success:
                        st.session_state.insights = result
                    else:
                        st.session_state.insights = None
                        st.error(result)

        if st.session_state.insights:
            insight_html = st.session_state.insights.replace('•', '&#8226;')
            insight_html = re.sub(r'\*\*(.+?)\*\*', r'<strong>\1</strong>', insight_html)
            insight_html = insight_html.replace(chr(10), '<br>')
            st.markdown(f'<div class="insight-card">{insight_html}</div>', unsafe_allow_html=True)

            # WhatsApp send (only if configured in Settings)
            twilio_sid = st.session_state.get("t_sid", "")
            twilio_token = st.session_state.get("t_tok", "")
            whatsapp_number = st.session_state.get("wa_num", "")
            if twilio_sid and twilio_token and whatsapp_number:
                if st.button("📱 Send Summary to WhatsApp", use_container_width=True):
                    with st.spinner("Sending…"):
                        lines = [l.strip() for l in st.session_state.insights.split("\n") if l.strip()]
                        alert = lines[0] if lines else "No alerts"
                        msg = format_summary_message(top_product, total_revenue, alert)
                        result = send_whatsapp_summary(whatsapp_number, msg, twilio_sid, twilio_token)
                        if result["success"]:
                            st.success(f"✅ Sent! SID: {result['message_sid']}")
                        else:
                            st.error(f"❌ {result['error']}")

        # Chat
        st.markdown('<div class="section-title">💬 Ask DataSaathi</div>', unsafe_allow_html=True)

        question = st.chat_input("Ask about your data, e.g. 'Which product should I restock?'")
        if question:
            if not gemini_key:
                st.error("⚠️ Please enter your Gemini API key in the sidebar first.")
            else:
                with st.spinner("Thinking…"):
                    success, answer = chat_with_data(question, st.session_state.data_summary, lang)
                    if success:
                        st.session_state.chat_history.append({"q": question, "a": answer})
                    else:
                        st.error(answer)

        for chat in reversed(st.session_state.chat_history):
            st.markdown(f'<div class="chat-q">🧑 {chat["q"]}</div>', unsafe_allow_html=True)
            answer_html = re.sub(r'\*\*(.+?)\*\*', r'<strong>\1</strong>', chat["a"])
            answer_html = answer_html.replace(chr(10), '<br>')
            st.markdown(f'<div class="chat-a">🤖 {answer_html}</div>', unsafe_allow_html=True)

    else:
        st.markdown("""
        <div class="welcome-panel">
            <h2>Welcome to DataSaathi 👋</h2>
            <p>Upload your business data (CSV or Excel) to get started,<br>
            or click <b>Sample Data</b> to try it out instantly.</p>
        </div>
        """, unsafe_allow_html=True)


# ═══════════════════════════════════════════════════════════════════════════════
# PAGE — VIEW HISTORY
# ═══════════════════════════════════════════════════════════════════════════════
elif page == "📜 View History":
    st.markdown('<div class="section-title">📜 Upload History</div>', unsafe_allow_html=True)

    history = get_history()
    if history:
        hist_df = pd.DataFrame(history)
        cols = [c for c in ["filename", "upload_date", "total_revenue", "total_units", "top_product", "worst_product", "num_rows"] if c in hist_df.columns]
        st.dataframe(
            hist_df[cols].rename(columns={
                "filename": "File", "upload_date": "Date", "total_revenue": "Revenue (₹)",
                "total_units": "Units", "top_product": "Top Product",
                "worst_product": "Worst Product", "num_rows": "Rows"
            }),
            use_container_width=True, hide_index=True
        )

        st.markdown('<div class="section-title">📊 Compare Latest Uploads</div>', unsafe_allow_html=True)
        recent = get_recent_uploads(limit=2)
        if len(recent) >= 2:
            cur, prev = recent[0], recent[1]
            c1, c2 = st.columns(2)
            with c1:
                st.markdown(f"**Current:** {cur['filename']}")
                st.metric("Revenue", f"₹{cur.get('total_revenue', 0):,.0f}",
                          delta=f"₹{cur.get('total_revenue', 0) - prev.get('total_revenue', 0):,.0f}")
                st.metric("Units", f"{cur.get('total_units', 0):,}",
                          delta=f"{cur.get('total_units', 0) - prev.get('total_units', 0):,}")
            with c2:
                st.markdown(f"**Previous:** {prev['filename']}")
                st.metric("Revenue", f"₹{prev.get('total_revenue', 0):,.0f}")
                st.metric("Units", f"{prev.get('total_units', 0):,}")
        else:
            st.info("Upload at least 2 files to compare.")
    else:
        st.info("No history yet — upload a file to get started!")


# ═══════════════════════════════════════════════════════════════════════════════
# PAGE — SETTINGS
# ═══════════════════════════════════════════════════════════════════════════════
elif page == "⚙️ Settings":
    st.markdown('<div class="section-title">⚙️ Settings & Configuration</div>', unsafe_allow_html=True)

    # ── Section 1: Gemini API ──
    st.markdown("### 🔑 Google Gemini AI")
    st.markdown("Power your AI insights and chat with Google's Gemini API.")

    col_key, col_status = st.columns([3, 1])
    with col_key:
        st.info("Enter your Gemini API key in the **sidebar** on the left.")
    with col_status:
        if gemini_key:
            st.success("✅ Connected")
        else:
            st.warning("⚠️ Not set")

    with st.expander("📖 How to get a free Gemini API key"):
        st.markdown("""
1. Visit **[ai.google.dev](https://ai.google.dev)**
2. Sign in with your Google account
3. Click **"Get API Key"**
4. Click **"Create API Key"**
5. Copy the key and paste it in the sidebar

> 💡 **Free tier** gives ~60 requests/minute — plenty for testing!
        """)

    st.divider()

    # ── Section 2: WhatsApp Alerts ──
    st.markdown("### 📱 WhatsApp Alerts (Twilio)")
    st.markdown("Send daily business summaries to your WhatsApp number via Twilio.")

    wa_col1, wa_col2 = st.columns(2)
    with wa_col1:
        twilio_sid = st.text_input("🔑 Twilio Account SID", type="password", key="t_sid",
                                    help="Find this on your Twilio Console dashboard")
        twilio_token = st.text_input("🔐 Twilio Auth Token", type="password", key="t_tok",
                                      help="Find this on your Twilio Console dashboard")
    with wa_col2:
        whatsapp_number = st.text_input("📱 Your WhatsApp Number", placeholder="+919876543210", key="wa_num",
                                         help="Include country code, e.g. +91 for India")
        if twilio_sid and twilio_token and whatsapp_number:
            st.success("✅ WhatsApp is configured and ready!")
        else:
            st.caption("Enter all three fields to enable WhatsApp alerts.")

    with st.expander("📖 How to set up Twilio WhatsApp Sandbox (Free)"):
        st.markdown("""
1. Create a free account at **[twilio.com/try-twilio](https://www.twilio.com/try-twilio)**
2. Go to **Messaging → Try it out → Send a WhatsApp message**
3. Send `join <sandbox-keyword>` to the Twilio WhatsApp number shown
4. Copy your **Account SID** and **Auth Token** from the Console Dashboard
5. Enter them above along with your WhatsApp number

> ⚠️ The sandbox expires after **72 hours** of inactivity — rejoin by sending the join message again.
        """)

    st.divider()

    # ── Section 3: About ──
    st.markdown("### ℹ️ About DataSaathi")
    st.markdown("""
**DataSaathi** is an AI-powered business intelligence tool designed for Indian SMBs.

| Feature | Description |
|---|---|
| 📤 File Upload | CSV & Excel with auto column detection |
| 📊 Dashboard | Revenue metrics, bar & line charts |
| 🤖 AI Insights | 3-5 actionable insights via Google Gemini |
| 💬 Chat | Ask questions about your data in plain English |
| 🇮🇳 Hindi Mode | Toggle AI responses to Hindi (Romanised) |
| 📱 WhatsApp | Send summary alerts via Twilio |
| 📜 History | Past uploads with week-over-week comparison |
    """)

    st.divider()

    # Status
    st.markdown("### 📡 Connection Status")
    s1, s2 = st.columns(2)
    with s1:
        if gemini_key:
            st.success("✅ Gemini AI — Connected")
        else:
            st.error("❌ Gemini AI — Not connected")
    with s2:
        if st.session_state.get("t_sid") and st.session_state.get("t_tok"):
            st.success("✅ Twilio WhatsApp — Configured")
        else:
            st.warning("⚠️ Twilio WhatsApp — Not configured")


# ─── Footer ──────────────────────────────────────────────────────────────────
st.divider()
st.caption("DataSaathi — AI Business Intelligence for Indian SMBs • Built with Streamlit & Gemini")
