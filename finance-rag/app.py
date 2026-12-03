import html
import os
import re
import requests
import streamlit as st

API_URL = os.getenv("API_URL", "http://localhost:8000")

st.set_page_config(
    page_title="Finance RAG Analyst",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded",
)

# --- CUSTOM DARK NAVY + CYAN/BLUE THEME CSS ---
st.markdown(
    """
<style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');

    :root {
        --bg-navy-deep: #060d1f;
        --bg-navy-card: rgba(13, 25, 48, 0.88);
        --bg-navy-card-hover: rgba(18, 34, 64, 0.95);
        --border-subtle: rgba(56, 189, 248, 0.18);
        --border-glow: rgba(0, 242, 254, 0.55);
        --cyan-accent: #00f2fe;
        --blue-accent: #38bdf8;
        --blue-deep: #2563eb;
        --text-primary: #f1f5f9;
        --text-muted: #94a3b8;
    }

    html, body, [class*="css"] {
        font-family: 'Inter', -apple-system, BlinkMacSystemFont, sans-serif;
        color: var(--text-primary);
    }

    /* Main Application Canvas */
    [data-testid="stAppViewContainer"] {
        background:
            radial-gradient(circle at 12% 8%, rgba(0, 242, 254, 0.08) 0%, transparent 38%),
            radial-gradient(circle at 88% 15%, rgba(59, 130, 246, 0.11) 0%, transparent 42%),
            linear-gradient(180deg, #050b1a 0%, #081229 55%, #060d1f 100%);
        color: var(--text-primary);
    }

    [data-testid="stHeader"] {
        background: rgba(6, 13, 31, 0.65);
        backdrop-filter: blur(10px);
    }

    .block-container {
        padding-top: 2rem;
        padding-bottom: 3rem;
        max-width: 1280px;
    }

    /* Sidebar Styling */
    [data-testid="stSidebar"] {
        background: linear-gradient(180deg, #081024 0%, #0b1630 100%);
        border-right: 1px solid var(--border-subtle);
    }

    [data-testid="stSidebar"] h2,
    [data-testid="stSidebar"] h3 {
        color: #e2e8f0;
        font-weight: 700;
        letter-spacing: -0.01em;
    }

    /* Hero Banner */
    .hero-card {
        background: linear-gradient(135deg, rgba(13, 27, 54, 0.92) 0%, rgba(10, 22, 46, 0.85) 100%);
        border: 1px solid var(--border-subtle);
        border-radius: 16px;
        padding: 1.5rem 1.75rem;
        margin-bottom: 1.5rem;
        box-shadow: 0 12px 32px rgba(2, 8, 23, 0.45);
        position: relative;
        overflow: hidden;
    }

    .hero-card::before {
        content: "";
        position: absolute;
        top: 0;
        left: 0;
        right: 0;
        height: 3px;
        background: linear-gradient(90deg, #00f2fe 0%, #38bdf8 50%, #2563eb 100%);
    }

    .hero-badge {
        display: inline-block;
        font-size: 0.72rem;
        font-weight: 700;
        letter-spacing: 0.08em;
        text-transform: uppercase;
        color: var(--cyan-accent);
        background: rgba(0, 242, 254, 0.1);
        border: 1px solid rgba(0, 242, 254, 0.28);
        border-radius: 999px;
        padding: 0.25rem 0.75rem;
        margin-bottom: 0.75rem;
    }

    .hero-title {
        font-size: clamp(1.55rem, 2.6vw, 2.25rem);
        font-weight: 800;
        letter-spacing: -0.025em;
        line-height: 1.2;
        margin: 0 0 0.5rem 0;
        background: linear-gradient(90deg, #ffffff 0%, #7dd3fc 52%, #00f2fe 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
    }

    .hero-subtitle {
        color: var(--text-muted);
        font-size: 0.98rem;
        line-height: 1.55;
        margin: 0;
        max-width: 780px;
    }

    /* Section Headings */
    .section-header {
        display: flex;
        align-items: center;
        gap: 0.55rem;
        font-size: 1.12rem;
        font-weight: 700;
        color: #f8fafc;
        margin: 0.4rem 0 0.85rem 0;
        letter-spacing: -0.01em;
    }

    .section-accent-dot {
        width: 9px;
        height: 9px;
        border-radius: 50%;
        background: linear-gradient(135deg, #00f2fe, #3b82f6);
        box-shadow: 0 0 10px rgba(0, 242, 254, 0.75);
        display: inline-block;
    }

    /* Metric Cards */
    [data-testid="stMetric"] {
        background: var(--bg-navy-card);
        border: 1px solid var(--border-subtle);
        border-radius: 14px;
        padding: 1.1rem 1.25rem;
        transition: transform 0.22s ease, border-color 0.22s ease, box-shadow 0.22s ease;
        box-shadow: 0 6px 20px rgba(2, 8, 23, 0.35);
    }

    [data-testid="stMetric"]:hover {
        transform: translateY(-2px);
        border-color: var(--border-glow);
        background: var(--bg-navy-card-hover);
        box-shadow: 0 10px 26px rgba(0, 242, 254, 0.14);
    }

    [data-testid="stMetricLabel"] {
        color: var(--text-muted) !important;
        font-size: 0.82rem !important;
        font-weight: 600 !important;
        text-transform: uppercase;
        letter-spacing: 0.05em;
    }

    [data-testid="stMetricValue"] {
        color: #f8fafc !important;
        font-size: clamp(1.35rem, 2vw, 1.75rem) !important;
        font-weight: 700 !important;
        letter-spacing: -0.02em;
    }

    [data-testid="stMetricDelta"] {
        font-size: 0.82rem !important;
    }

    /* Native Bordered Containers */
    [data-testid="stVerticalBlockBorderWrapper"] {
        background: var(--bg-navy-card);
        border: 1px solid var(--border-subtle) !important;
        border-radius: 16px !important;
        padding: 0.35rem 0.45rem;
        box-shadow: 0 10px 28px rgba(2, 8, 23, 0.35);
        transition: border-color 0.22s ease;
    }

    /* Inputs & Selectboxes */
    div[data-baseweb="input"],
    div[data-baseweb="textarea"],
    div[data-baseweb="select"] > div {
        background-color: rgba(8, 16, 36, 0.9) !important;
        border-radius: 10px !important;
        border: 1px solid rgba(56, 189, 248, 0.22) !important;
        color: #f8fafc !important;
        transition: border-color 0.2s ease, box-shadow 0.2s ease;
    }

    div[data-baseweb="input"]:focus-within,
    div[data-baseweb="textarea"]:focus-within,
    div[data-baseweb="select"] > div:focus-within {
        border-color: var(--cyan-accent) !important;
        box-shadow: 0 0 0 2px rgba(0, 242, 254, 0.18) !important;
    }

    textarea, input {
        color: #f8fafc !important;
    }

    /* Buttons */
    div[data-testid="stButton"] button {
        border-radius: 10px;
        font-weight: 600;
        padding: 0.55rem 1rem;
        border: 1px solid rgba(56, 189, 248, 0.28);
        background-color: rgba(15, 29, 58, 0.9);
        color: #e2e8f0;
        transition: all 0.22s cubic-bezier(0.25, 0.8, 0.25, 1);
    }

    div[data-testid="stButton"] button:hover {
        transform: translateY(-2px);
        border-color: var(--cyan-accent);
        color: var(--cyan-accent);
        box-shadow: 0 6px 18px rgba(0, 242, 254, 0.2);
    }

    div[data-testid="stButton"] button[kind="primary"] {
        background: linear-gradient(90deg, #2563eb 0%, #0284c7 50%, #00d2ff 100%);
        border: none;
        color: #ffffff !important;
        font-weight: 700;
        box-shadow: 0 6px 18px rgba(0, 210, 255, 0.25);
    }

    div[data-testid="stButton"] button[kind="primary"]:hover {
        transform: translateY(-2px);
        color: #ffffff !important;
        box-shadow: 0 8px 24px rgba(0, 242, 254, 0.45);
        filter: brightness(1.06);
    }

    /* File Uploader */
    [data-testid="stFileUploaderDropzone"] {
        background-color: rgba(10, 20, 44, 0.78);
        border: 1.5px dashed rgba(56, 189, 248, 0.38);
        border-radius: 12px;
        transition: border-color 0.2s ease, background-color 0.2s ease;
    }

    [data-testid="stFileUploaderDropzone"]:hover {
        border-color: var(--cyan-accent);
        background-color: rgba(14, 29, 60, 0.92);
    }

    /* Uploaded File List Card */
    .file-list-box {
        background: rgba(9, 19, 40, 0.85);
        border: 1px solid var(--border-subtle);
        border-radius: 10px;
        padding: 0.65rem 0.8rem;
        margin: 0.65rem 0 0.9rem 0;
    }

    .file-list-title {
        font-size: 0.76rem;
        font-weight: 700;
        text-transform: uppercase;
        letter-spacing: 0.06em;
        color: var(--blue-accent);
        margin-bottom: 0.45rem;
    }

    .file-pill {
        display: flex;
        justify-content: space-between;
        align-items: center;
        gap: 0.5rem;
        background: rgba(30, 58, 138, 0.22);
        border: 1px solid rgba(56, 189, 248, 0.16);
        border-radius: 8px;
        padding: 0.38rem 0.6rem;
        margin-bottom: 0.35rem;
        font-size: 0.82rem;
        color: #e2e8f0;
    }

    .file-pill:last-child {
        margin-bottom: 0;
    }

    .file-pill-name {
        overflow: hidden;
        text-overflow: ellipsis;
        white-space: nowrap;
        font-weight: 500;
    }

    .file-pill-size {
        color: var(--cyan-accent);
        font-size: 0.74rem;
        font-weight: 600;
        flex-shrink: 0;
    }

    /* Sidebar Stats Panel */
    .sidebar-stat-card {
        background: rgba(11, 23, 48, 0.88);
        border: 1px solid var(--border-subtle);
        border-radius: 12px;
        padding: 0.85rem 0.95rem;
        margin-top: 0.75rem;
    }

    .sidebar-stat-row {
        display: flex;
        justify-content: space-between;
        align-items: center;
        padding: 0.38rem 0;
        border-bottom: 1px solid rgba(148, 163, 184, 0.12);
        font-size: 0.84rem;
    }

    .sidebar-stat-row:last-child {
        border-bottom: none;
    }

    .sidebar-stat-label {
        color: var(--text-muted);
    }

    .sidebar-stat-value {
        color: #f8fafc;
        font-weight: 600;
        background: rgba(56, 189, 248, 0.12);
        border: 1px solid rgba(56, 189, 248, 0.2);
        padding: 0.12rem 0.48rem;
        border-radius: 6px;
        font-size: 0.79rem;
    }

    /* AI Answer & Source Citations */
    .answer-header {
        display: flex;
        align-items: center;
        justify-content: space-between;
        flex-wrap: wrap;
        gap: 0.5rem;
        padding-bottom: 0.65rem;
        margin-bottom: 0.75rem;
        border-bottom: 1px solid rgba(56, 189, 248, 0.18);
    }

    .answer-badge {
        display: inline-flex;
        align-items: center;
        gap: 0.4rem;
        font-size: 0.8rem;
        font-weight: 700;
        text-transform: uppercase;
        letter-spacing: 0.06em;
        color: var(--cyan-accent);
        background: rgba(0, 242, 254, 0.1);
        border: 1px solid rgba(0, 242, 254, 0.28);
        border-radius: 999px;
        padding: 0.25rem 0.75rem;
    }

    .answer-question {
        font-size: 0.86rem;
        color: var(--text-muted);
        font-style: italic;
    }

    .sources-label {
        font-size: 0.78rem;
        font-weight: 700;
        text-transform: uppercase;
        letter-spacing: 0.06em;
        color: var(--blue-accent);
        margin: 0.9rem 0 0.5rem 0;
    }

    .sources-grid {
        display: flex;
        flex-wrap: wrap;
        gap: 0.55rem;
    }

    .source-chip {
        display: inline-flex;
        align-items: center;
        gap: 0.45rem;
        background: rgba(15, 31, 66, 0.95);
        border: 1px solid rgba(56, 189, 248, 0.26);
        border-radius: 10px;
        padding: 0.42rem 0.75rem;
        font-size: 0.84rem;
        color: #e2e8f0;
        transition: border-color 0.2s ease, transform 0.2s ease;
    }

    .source-chip:hover {
        border-color: var(--cyan-accent);
        transform: translateY(-1px);
    }

    .source-page {
        background: rgba(0, 242, 254, 0.14);
        color: var(--cyan-accent);
        font-weight: 700;
        font-size: 0.75rem;
        padding: 0.1rem 0.45rem;
        border-radius: 6px;
    }

    /* Alert Styling */
    div[data-testid="stAlert"] {
        border-radius: 12px;
    }

    /* Responsive Adjustments */
    @media (max-width: 768px) {
        .block-container {
            padding-top: 1.25rem;
            padding-left: 1rem;
            padding-right: 1rem;
        }
        .hero-card {
            padding: 1.15rem 1.2rem;
        }
    }
</style>
""",
    unsafe_allow_html=True,
)


# --- HELPERS ---
def card_container():
    """Return a bordered Streamlit container with graceful fallback for older versions."""
    try:
        return st.container(border=True)
    except TypeError:
        return st.container()


def escape_markdown_dollars(text: str) -> str:
    """Prevent paired currency symbols ($10B ... $12B) from rendering as KaTeX math."""
    if not text:
        return ""
    return re.sub(r"(?<!\\)\$", r"\\$", text)


def format_file_size(num_bytes: int) -> str:
    if num_bytes < 1024:
        return f"{num_bytes} B"
    if num_bytes < 1024 * 1024:
        return f"{num_bytes / 1024:.1f} KB"
    return f"{num_bytes / (1024 * 1024):.2f} MB"


def format_market_cap(cap):
    """Return (primary_display, detail_display) for market cap without inventing data."""
    if isinstance(cap, (int, float)):
        if cap >= 1_000_000_000_000:
            compact = f"${cap / 1_000_000_000_000:.2f}T"
        elif cap >= 1_000_000_000:
            compact = f"${cap / 1_000_000_000:.2f}B"
        elif cap >= 1_000_000:
            compact = f"${cap / 1_000_000:.2f}M"
        else:
            compact = f"${cap:,.0f}"
        return compact, f"${cap:,.0f} USD"
    return str(cap), "Reported by Yahoo Finance"


def extract_error_detail(response: requests.Response) -> str:
    try:
        payload = response.json()
        if isinstance(payload, dict) and payload.get("detail"):
            return str(payload["detail"])
    except ValueError:
        pass
    return response.text or f"HTTP {response.status_code}"


def fetch_stats() -> None:
    """Fetch database and model statistics from the FastAPI /stats endpoint."""
    try:
        res = requests.get(f"{API_URL}/stats", timeout=5)
        if res.status_code == 200:
            data = res.json()
            st.session_state["stats_data"] = data
            st.session_state["stats_error"] = None
            st.session_state["api_online"] = True
        else:
            st.session_state["stats_data"] = None
            st.session_state["stats_error"] = extract_error_detail(res)
            st.session_state["api_online"] = False
    except (requests.exceptions.RequestException, ValueError) as exc:
        st.session_state["stats_data"] = None
        st.session_state["stats_error"] = f"API offline ({exc})"
        st.session_state["api_online"] = False
    st.session_state["stats_initialized"] = True


def fetch_market_data(ticker: str) -> None:
    """Fetch live market data from the FastAPI /market/{ticker} endpoint."""
    try:
        res = requests.get(f"{API_URL}/market/{ticker}", timeout=10)
        if res.status_code == 200:
            st.session_state["market_data"] = res.json()
            st.session_state["market_error"] = None
        else:
            st.session_state["market_data"] = None
            st.session_state["market_error"] = (
                f"Could not fetch market data for {ticker}: {extract_error_detail(res)}"
            )
    except (requests.exceptions.RequestException, ValueError) as exc:
        st.session_state["market_data"] = None
        st.session_state["market_error"] = f"Market API request failed for {ticker}: {exc}"
    st.session_state["last_market_ticker"] = ticker


# --- SESSION STATE INITIALIZATION ---
DEFAULT_STATE = {
    "q_input": "",
    "t_input": "",
    "stats_data": None,
    "stats_error": None,
    "stats_initialized": False,
    "api_online": False,
    "rag_result": None,
    "rag_error": None,
    "last_question": "",
    "market_data": None,
    "market_error": None,
    "last_market_ticker": "",
}
for state_key, default_val in DEFAULT_STATE.items():
    if state_key not in st.session_state:
        st.session_state[state_key] = default_val


def clear_text() -> None:
    """Clear question, ticker, and displayed query results safely via callback."""
    st.session_state["q_input"] = ""
    st.session_state["t_input"] = ""
    st.session_state["rag_result"] = None
    st.session_state["rag_error"] = None
    st.session_state["last_question"] = ""
    st.session_state["market_data"] = None
    st.session_state["market_error"] = None
    st.session_state["last_market_ticker"] = ""


if not st.session_state["stats_initialized"]:
    fetch_stats()


# --- SIDEBAR: DOCUMENT INGESTION & DATABASE STATS ---
with st.sidebar:
    st.markdown("## 1. Document Ingestion")
    st.caption("Upload quarterly earnings PDFs to embed and store in the vector index.")

    uploaded_files = st.file_uploader(
        "Upload Quarterly PDFs",
        type="pdf",
        accept_multiple_files=True,
        help="Select one or more financial PDF documents to index.",
    )

    if uploaded_files:
        pills_html = "".join(
            f"""
            <div class="file-pill">
                <span class="file-pill-name">📄 {html.escape(f.name)}</span>
                <span class="file-pill-size">{format_file_size(f.size)}</span>
            </div>
            """
            for f in uploaded_files
        )
        st.markdown(
            f"""
            <div class="file-list-box">
                <div class="file-list-title">Queued PDFs ({len(uploaded_files)})</div>
                {pills_html}
            </div>
            """,
            unsafe_allow_html=True,
        )

    if st.button("Index Documents", type="primary", use_container_width=True):
        if not uploaded_files:
            st.error("Please upload at least one PDF before indexing.")
        else:
            with st.spinner("Indexing and embedding documents..."):
                files_payload = [
                    ("files", (f.name, f.getvalue(), "application/pdf"))
                    for f in uploaded_files
                ]
                try:
                    res = requests.post(f"{API_URL}/ingest", files=files_payload, timeout=180)
                    if res.status_code == 200:
                        data = res.json()
                        if data.get("already_chunked"):
                            st.info(
                                f"These {data.get('files', len(uploaded_files))} document(s) "
                                f"are already indexed ({data.get('chunks', 0):,} total chunks in DB)."
                            )
                        else:
                            st.success(
                                f"Indexed {data.get('files', len(uploaded_files))} file(s) "
                                f"and stored {data.get('chunks', 0):,} chunks."
                            )
                        fetch_stats()
                    else:
                        st.error(f"Indexing failed: {extract_error_detail(res)}")
                except (requests.exceptions.RequestException, ValueError) as exc:
                    st.error(
                        f"Failed to connect to API: {exc}. Make sure FastAPI is running."
                    )

    st.divider()
    st.markdown("## Database & Engine Stats")

    if st.button("Refresh Stats", use_container_width=True):
        with st.spinner("Refreshing stats..."):
            fetch_stats()

    stats = st.session_state["stats_data"]
    if st.session_state["api_online"] and isinstance(stats, dict):
        if "error" in stats:
            st.warning(f"Backend online — {stats['error']}")
        else:
            st.markdown(
                f"""
                <div class="sidebar-stat-card">
                    <div class="sidebar-stat-row">
                        <span class="sidebar-stat-label">Total Chunks</span>
                        <span class="sidebar-stat-value">{stats.get('total_chunks', 0):,}</span>
                    </div>
                    <div class="sidebar-stat-row">
                        <span class="sidebar-stat-label">Collection</span>
                        <span class="sidebar-stat-value">{html.escape(str(stats.get('collection_name', 'N/A')))}</span>
                    </div>
                    <div class="sidebar-stat-row">
                        <span class="sidebar-stat-label">LLM Model</span>
                        <span class="sidebar-stat-value">{html.escape(str(stats.get('llm_model', 'N/A')))}</span>
                    </div>
                    <div class="sidebar-stat-row">
                        <span class="sidebar-stat-label">Embeddings</span>
                        <span class="sidebar-stat-value">{html.escape(str(stats.get('embedding_model', 'N/A')))}</span>
                    </div>
                </div>
                """,
                unsafe_allow_html=True,
            )
    else:
        st.error("API offline — start the FastAPI server to inspect stats.")


# --- HERO HEADER ---
st.markdown(
    """
<div class="hero-card">
    <div class="hero-badge">AI Financial Intelligence Workspace</div>
    <h1 class="hero-title">Finance RAG – Intelligent Analyst Engine</h1>
    <p class="hero-subtitle">
        Analyze quarterly financial filings with source-grounded AI answers and pair document insights
        with live Yahoo Finance market valuations in a unified dashboard.
    </p>
</div>
""",
    unsafe_allow_html=True,
)


# --- DASHBOARD METRIC CARDS ---
stats = st.session_state["stats_data"]
api_online = st.session_state["api_online"]

if api_online and isinstance(stats, dict) and "error" not in stats:
    chunks_value = f"{stats.get('total_chunks', 0):,}"
    chunks_delta = f"Collection: {stats.get('collection_name', 'chroma')}"
    status_value = "Online"
    status_delta = f"{stats.get('llm_model', 'LLM')} • {stats.get('embedding_model', 'Embed')}"
    status_delta_color = "normal"
elif api_online and isinstance(stats, dict) and "error" in stats:
    chunks_value = "0"
    chunks_delta = str(stats["error"])
    status_value = "Online (Empty)"
    status_delta = "Upload PDFs to initialize DB"
    status_delta_color = "off"
else:
    chunks_value = "—"
    chunks_delta = "Unavailable while API offline"
    status_value = "Offline"
    status_delta = "FastAPI server not reachable"
    status_delta_color = "inverse"

active_ticker = st.session_state.get("t_input", "")
ticker_value = active_ticker if active_ticker else "None"
ticker_delta = "Live Yahoo Finance feed" if active_ticker else "Select a ticker below"

kpi1, kpi2, kpi3 = st.columns(3)
with kpi1:
    st.metric(
        label="Total Indexed Chunks",
        value=chunks_value,
        delta=chunks_delta,
        delta_color="off",
    )
with kpi2:
    st.metric(
        label="Selected Stock Ticker",
        value=ticker_value,
        delta=ticker_delta,
        delta_color="off",
    )
with kpi3:
    st.metric(
        label="Application / API Status",
        value=status_value,
        delta=status_delta,
        delta_color=status_delta_color,
    )

st.markdown("<div style='height: 0.75rem;'></div>", unsafe_allow_html=True)


# --- DOCUMENT QUESTION ANSWERING & MARKET SELECTION ---
st.markdown(
    '<div class="section-header"><span class="section-accent-dot"></span>2. Document Question Answering &amp; Market Data</div>',
    unsafe_allow_html=True,
)

with card_container():
    colA, colB = st.columns([3, 1.3])
    with colA:
        question = st.text_area(
            "Enter your financial analysis question:",
            key="q_input",
            height=96,
            placeholder="e.g., What were the key drivers of Cloud revenue growth in Q4, and how did operating margin change?",
        )
    with colB:
        ticker_options = [
            "",
            "MSFT",
            "AAPL",
            "NVDA",
            "TSLA",
            "GOOGL",
            "RELIANCE.NS",
            "TCS.NS",
            "HDFCBANK.NS",
            "^GSPC",
        ]
        ticker = st.selectbox(
            "Market Data Ticker:",
            options=ticker_options,
            key="t_input",
            format_func=lambda x: "None (Documents only)" if x == "" else x,
            help="Select a stock ticker to pull live Yahoo Finance data alongside your answer.",
        )

    btn_col1, btn_col2, _ = st.columns([1.8, 1.4, 4.8])
    with btn_col1:
        ask_btn = st.button("Ask Document", type="primary", use_container_width=True)
    with btn_col2:
        st.button("Clear Fields", on_click=clear_text, use_container_width=True)


# --- ACTION HANDLING ---
if ask_btn:
    cleaned_question = question.strip()
    if not cleaned_question:
        st.warning("Please enter a question before querying the documents.")
    else:
        with st.spinner("Analyzing documents & fetching market data..."):
            try:
                res_rag = requests.post(
                    f"{API_URL}/ask",
                    json={"question": cleaned_question, "top_k": 4},
                    timeout=90,
                )
                if res_rag.status_code == 200:
                    st.session_state["rag_result"] = res_rag.json()
                    st.session_state["rag_error"] = None
                    st.session_state["last_question"] = cleaned_question
                else:
                    st.session_state["rag_result"] = None
                    st.session_state["rag_error"] = extract_error_detail(res_rag)
            except (requests.exceptions.RequestException, ValueError) as exc:
                st.session_state["rag_result"] = None
                st.session_state["rag_error"] = f"Failed to connect to API: {exc}"

            if ticker:
                fetch_market_data(ticker)
            else:
                st.session_state["market_data"] = None
                st.session_state["market_error"] = None
                st.session_state["last_market_ticker"] = ""
elif ticker != st.session_state["last_market_ticker"]:
    if ticker:
        with st.spinner(f"Fetching live market data for {ticker}..."):
            fetch_market_data(ticker)
    else:
        st.session_state["market_data"] = None
        st.session_state["market_error"] = None
        st.session_state["last_market_ticker"] = ""


# --- AI-GENERATED ANSWER & SOURCES ---
if st.session_state["rag_error"]:
    st.error(f"Analysis error: {st.session_state['rag_error']}")
elif st.session_state["rag_result"]:
    rag_data = st.session_state["rag_result"]
    st.markdown("<div style='height: 0.4rem;'></div>", unsafe_allow_html=True)

    with card_container():
        asked_q = html.escape(st.session_state.get("last_question", ""))
        st.markdown(
            f"""
            <div class="answer-header">
                <span class="answer-badge">🤖 Analyst Answer</span>
                <span class="answer-question">Query: &ldquo;{asked_q}&rdquo;</span>
            </div>
            """,
            unsafe_allow_html=True,
        )

        answer_text = rag_data.get("answer", "")
        st.markdown(escape_markdown_dollars(answer_text))

        sources = rag_data.get("sources") or []
        if sources:
            chips_html = "".join(
                f"""
                <div class="source-chip">
                    <span>📄 {html.escape(str(s.get('file', 'unknown')))}</span>
                    <span class="source-page">Page {html.escape(str(s.get('page', '?')))}</span>
                </div>
                """
                for s in sources
            )
            st.markdown(
                f"""
                <div class="sources-label">📚 Sources Used ({len(sources)})</div>
                <div class="sources-grid">{chips_html}</div>
                """,
                unsafe_allow_html=True,
            )


# --- STOCK MARKET SECTION ---
if ticker or st.session_state["market_data"] or st.session_state["market_error"]:
    display_ticker = ticker or st.session_state.get("last_market_ticker", "")
    st.markdown("<div style='height: 0.6rem;'></div>", unsafe_allow_html=True)
    st.markdown(
        f'<div class="section-header"><span class="section-accent-dot"></span>Live Market Data — {html.escape(display_ticker)}</div>',
        unsafe_allow_html=True,
    )

    if st.session_state["market_error"]:
        st.warning(st.session_state["market_error"])
    elif st.session_state["market_data"]:
        mkt = st.session_state["market_data"]
        price_raw = mkt.get("latest_price_usd", "N/A")
        price_display = (
            f"${price_raw:,.2f} USD"
            if isinstance(price_raw, (int, float))
            else str(price_raw)
        )
        cap_compact, cap_detail = format_market_cap(mkt.get("market_cap", "N/A"))

        mkt_col1, mkt_col2 = st.columns(2)
        with mkt_col1:
            st.metric(
                label=f"{mkt.get('ticker', display_ticker)} Latest Price",
                value=price_display,
                delta="Source: Yahoo Finance",
                delta_color="off",
            )
        with mkt_col2:
            st.metric(
                label=f"{mkt.get('ticker', display_ticker)} Market Capitalization",
                value=cap_compact,
                delta=cap_detail,
                delta_color="off",
            )
