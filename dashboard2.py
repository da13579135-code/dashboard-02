import streamlit as st
import pandas as pd
import numpy as np
import plotly.graph_objects as go
import plotly.express as px
from plotly.subplots import make_subplots
import warnings
warnings.filterwarnings("ignore")
try:
    import yfinance as yf
    _yf_available = True
except ImportError:
    _yf_available = False

# ─────────────────────────────────────────────
# PAGE CONFIG
# ─────────────────────────────────────────────
st.set_page_config(
    page_title="NBIS · Nebius Group Analysis",
    page_icon="🛸",
    layout="wide",
    initial_sidebar_state="collapsed",
)

# ─────────────────────────────────────────────
# THEME / CSS
# ─────────────────────────────────────────────
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:ital,opsz,wght@0,9..40,300;0,9..40,400;0,9..40,600;0,9..40,700;0,9..40,800&family=IBM+Plex+Mono:wght@400;700&display=swap');

html, body, [class*="css"] {
    font-family: 'DM Sans', sans-serif;
    background-color: #050912;
    color: #e8eaf0;
}

.stApp { background-color: #050912; }

/* Hide streamlit chrome */
#MainMenu, footer, header { visibility: hidden; }
.block-container { padding-top: 1.5rem; padding-bottom: 2rem; }

/* Metric cards */
.metric-card {
    background: linear-gradient(135deg, #0d1426 0%, #111827 100%);
    border: 1px solid #1e3a5f;
    border-radius: 12px;
    padding: 20px 24px;
    margin: 6px 0;
}
.metric-label {
    font-family: 'IBM Plex Mono', monospace;
    font-size: 0.68rem;
    color: #4a90d9;
    text-transform: uppercase;
    letter-spacing: 0.12em;
    margin-bottom: 6px;
}
.metric-value {
    font-family: 'DM Sans', sans-serif;
    font-size: 1.9rem;
    font-weight: 800;
    color: #ffffff;
    line-height: 1.1;
}
.metric-delta {
    font-family: 'IBM Plex Mono', monospace;
    font-size: 0.72rem;
    color: #34d399;
    margin-top: 4px;
}
.metric-delta-neg { color: #f87171; }

/* Section headers */
.section-header {
    font-family: 'DM Sans', sans-serif;
    font-size: 1.4rem;
    font-weight: 800;
    color: #ffffff;
    border-left: 4px solid #3b82f6;
    padding-left: 14px;
    margin: 28px 0 14px 0;
    letter-spacing: -0.01em;
}

/* Hero */
.hero-title {
    font-family: 'DM Sans', sans-serif;
    font-size: 3.2rem;
    font-weight: 800;
    background: linear-gradient(135deg, #60a5fa 0%, #a78bfa 50%, #34d399 100%);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    line-height: 1.1;
    letter-spacing: -0.03em;
}
.hero-sub {
    font-family: 'IBM Plex Mono', monospace;
    font-size: 0.82rem;
    color: #4a90d9;
    letter-spacing: 0.1em;
    text-transform: uppercase;
    margin-top: 8px;
}

/* Story pills */
.pill {
    display: inline-block;
    padding: 4px 12px;
    border-radius: 999px;
    font-family: 'IBM Plex Mono', monospace;
    font-size: 0.7rem;
    font-weight: 700;
    letter-spacing: 0.06em;
    text-transform: uppercase;
    margin-right: 8px;
    margin-bottom: 8px;
}
.pill-bull { background: rgba(52,211,153,0.15); border: 1px solid #34d399; color: #34d399; }
.pill-bear { background: rgba(248,113,113,0.15); border: 1px solid #f87171; color: #f87171; }
.pill-neutral { background: rgba(96,165,250,0.15); border: 1px solid #60a5fa; color: #60a5fa; }

/* Timeline item */
.timeline-item {
    border-left: 2px solid #1e3a5f;
    padding: 0 0 16px 20px;
    position: relative;
    margin-left: 8px;
}
.timeline-dot {
    width: 10px; height: 10px;
    border-radius: 50%;
    background: #3b82f6;
    position: absolute;
    left: -6px;
    top: 4px;
}
.timeline-date {
    font-family: 'IBM Plex Mono', monospace;
    font-size: 0.65rem;
    color: #60a5fa;
    text-transform: uppercase;
    letter-spacing: 0.08em;
}
.timeline-text {
    font-size: 0.9rem;
    color: #d1d5db;
    margin-top: 3px;
    line-height: 1.5;
}

/* Info boxes */
.bull-box {
    background: rgba(52,211,153,0.06);
    border: 1px solid rgba(52,211,153,0.3);
    border-radius: 10px;
    padding: 16px 20px;
    margin: 8px 0;
}
.bear-box {
    background: rgba(248,113,113,0.06);
    border: 1px solid rgba(248,113,113,0.3);
    border-radius: 10px;
    padding: 16px 20px;
    margin: 8px 0;
}
.bull-box h4 { color: #34d399; font-family: 'DM Sans', sans-serif; margin: 0 0 8px 0; }
.bear-box h4 { color: #f87171; font-family: 'DM Sans', sans-serif; margin: 0 0 8px 0; }
.bull-box p, .bear-box p { font-size: 0.88rem; color: #d1d5db; margin: 4px 0; line-height: 1.5; }

/* Divider */
.fancy-divider {
    border: none;
    border-top: 1px solid #1e3a5f;
    margin: 28px 0;
}

/* Tab styling override */
.stTabs [data-baseweb="tab-list"] {
    gap: 4px;
    background-color: #0d1426;
    border-radius: 10px;
    padding: 4px;
    border: 1px solid #1e3a5f;
}
.stTabs [data-baseweb="tab"] {
    font-family: 'IBM Plex Mono', monospace;
    font-size: 0.72rem;
    font-weight: 700;
    text-transform: uppercase;
    letter-spacing: 0.08em;
    color: #6b7280;
    border-radius: 7px;
    padding: 8px 16px;
}
.stTabs [aria-selected="true"] {
    background: linear-gradient(135deg, #1d4ed8, #4f46e5);
    color: #ffffff !important;
}

.verdict-box {
    background: linear-gradient(135deg, #0d1426 0%, #0f1e38 100%);
    border: 2px solid #3b82f6;
    border-radius: 14px;
    padding: 24px 28px;
    margin: 12px 0;
}
</style>
""", unsafe_allow_html=True)

# ─────────────────────────────────────────────
# PLOTLY DARK THEME
# ─────────────────────────────────────────────
PLOT_BG    = "#050912"
PLOT_PAPER = "#050912"
GRID_CLR   = "#1a2744"
TEXT_CLR   = "#9ca3af"
FONT_FAM   = "DM Sans, IBM Plex Mono, monospace"

def dark_layout(fig, title="", height=380):
    fig.update_layout(
        height=height,
        title=dict(text=title, font=dict(family=FONT_FAM, size=14, color="#9ca3af"), x=0.01),
        paper_bgcolor=PLOT_PAPER,
        plot_bgcolor=PLOT_BG,
        font=dict(family=FONT_FAM, color=TEXT_CLR),
        legend=dict(bgcolor="rgba(0,0,0,0)", font=dict(size=11, color="#e8eaf0")),
        margin=dict(l=12, r=12, t=40, b=12),
        xaxis=dict(gridcolor=GRID_CLR, zeroline=False, tickfont=dict(size=10)),
        yaxis=dict(gridcolor=GRID_CLR, zeroline=False, tickfont=dict(size=10)),
    )
    return fig

# ─────────────────────────────────────────────
# DATA
# ─────────────────────────────────────────────

# Quarterly revenue ($M)
q_rev = pd.DataFrame({
    "Quarter": ["Q4 2023","Q1 2024","Q2 2024","Q3 2024","Q4 2024",
                 "Q1 2025","Q2 2025","Q3 2025","Q4 2025"],
    "Total Revenue": [6.7, 13.8, 21.1, 44.7, 37.9,
                      55.3, 105.1, 141.8, 227.7],
    "AI Cloud Revenue": [5.4, 10.9, 17.2, 38.3, 32.1,
                         48.2, 94.6, 128.3, 210.0],
})
q_rev["YoY Growth %"] = [None, None, None, None, 466, 385, 625, 617, 547]

# Annual revenue + forecasts
annual = pd.DataFrame({
    "Year":    [2023, 2024, 2025, "2026 Bull", "2026 Base", "2026 Bear"],
    "Revenue": [21.6, 117.5, 529.8, 3400, 3200, 2800],
    "Type":    ["Actual","Actual","Actual","Forecast","Forecast","Forecast"],
})
years_clean = [2023, 2024, 2025]
rev_clean   = [21.6, 117.5, 529.8]

scenarios = {
    "Bull 🚀": {"2026": 3400, "2027": 9000, "2028": 16000, "2029": 24000, "2030": 34000,
                 "color": "#34d399", "ebitda": 0.40},
    "Base 📊": {"2026": 3100, "2027": 6500, "2028": 11000, "2029": 16000, "2030": 22000,
                 "color": "#60a5fa", "ebitda": 0.32},
    "Bear 🐻": {"2026": 2800, "2027": 4500, "2028": 6500, "2029": 9000, "2030": 12000,
                 "color": "#f87171", "ebitda": 0.18},
}

# Power ramp (MW)
power_df = pd.DataFrame({
    "Date":  ["Q4 2024","Q1 2025","Q2 2025","Q3 2025","Q4 2025","Q4 2026E"],
    "MW":    [50, 80, 115, 155, 170, 900],
    "Type":  ["Actual"]*5 + ["Guided"],
})

# Contracted backlog
backlog_df = pd.DataFrame({
    "Customer": ["Meta Platforms", "Microsoft", "Other Enterprise"],
    "Value ($B)": [27, 19.4, 3.0],
    "Period": ["2027–2031", "2027–2031", "2026–2028"],
})

# Competitor comparison
comps = pd.DataFrame({
    "Company":        ["Nebius (NBIS)", "CoreWeave", "Lambda Labs", "AWS", "Azure"],
    "Rev Growth YoY": [479, 168, 95, 17, 21],
    "Geo Diversified": [1, 0, 0, 1, 1],
    "NVIDIA Alliance": [1, 1, 0, 0, 0],
    "Hyperscaler Backed": [1, 0, 0, 0, 0],
    "Market Cap ($B)": [41, 40.7, 1.5, 2100, 3200],
    "Public": [1, 1, 0, 1, 1],
})

# Analyst targets
analyst_df = pd.DataFrame({
    "Analyst Firm":     ["Northwise","Seeking Alpha","Techi.com","Simply Wall St","Motley Fool"],
    "12m Target ($)":   [266, 266, 211, 85, 163],
    "Scenario":         ["Base","Base","Bull","Conservative","Base"],
    "Bear Target ($)":  [125, 125, 100, 70, 80],
    "Bull Target ($)":  [386, 386, 278, 170, 278],
})

# Risk scoring
risks = pd.DataFrame({
    "Risk":         ["CapEx Execution","Power Availability","Competition",
                     "Contract Fulfillment","Geopolitical","Dilution Risk","AI Demand Softening"],
    "Severity":     [9, 8, 7, 8, 6, 7, 6],
    "Probability":  [7, 8, 7, 5, 5, 8, 5],
    "Category":     ["Operational","Infrastructure","Market","Commercial","Political","Financial","Market"],
})
risks["Risk Score"] = risks["Severity"] * risks["Probability"]

# ─────────────────────────────────────────────
# HERO SECTION
# ─────────────────────────────────────────────
st.markdown("""
<div style="padding: 20px 0 8px 0;">
  <div class="hero-sub">NASDAQ: NBIS · AI Infrastructure · Deep Dive Report · May 2026</div>
  <div class="hero-title">Nebius Group<br>The $46B Bet on AI's<br>Physical Foundation</div>
  <div style="margin-top:14px; font-size:1.05rem; color:#9ca3af; max-width:680px; line-height:1.65;">
    From the ashes of Russia's Google to the frontlines of global AI compute.
    Nebius is building data centers, GPU clusters, and cloud infrastructure —
    with contracts from <strong style="color:#60a5fa;">Meta</strong> and <strong style="color:#60a5fa;">Microsoft</strong> worth nearly $50B.
    This is the story of how it could define the next decade of AI — or spectacularly collapse under its own weight.
  </div>
  <div style="margin-top:18px;">
    <span class="pill pill-bull">547% YoY Revenue Growth</span>
    <span class="pill pill-bull">$1.25B ARR</span>
    <span class="pill pill-bull">$46B Contracted Backlog</span>
    <span class="pill pill-bear">$16-20B CapEx 2026</span>
    <span class="pill pill-bear">-$446M Net Income</span>
    <span class="pill pill-neutral">NVIDIA Strategic Partner</span>
  </div>
</div>
""", unsafe_allow_html=True)

# ─────────────────────────────────────────────
# LIVE STOCK DATA via yfinance
# ─────────────────────────────────────────────
@st.cache_data(ttl=60)  # refresh every 60 sec
def fetch_nbis():

    if not _yf_available:
        return None, None, None

    try:
        ticker = yf.Ticker("NBIS")

        # LIVE intraday data (reliable)
        intraday = ticker.history(
            period="1d",
            interval="1m",
            prepost=True
        )

        if intraday.empty:
            return None, None, None

        # Current live price
        price = float(
            intraday["Close"].dropna().iloc[-1]
        )

        # Fast metadata
        fast = ticker.fast_info

        prev_close = fast.get("previous_close")
        market_cap = fast.get("market_cap")

        # YTD performance
        hist = ticker.history(period="ytd")

        if not hist.empty:
            ytd_start = float(hist["Close"].iloc[0])

            ytd_pct = (
                (price - ytd_start)
                / ytd_start
            ) * 100

        else:
            ytd_pct = None

        return price, market_cap, ytd_pct

    except Exception as e:
        print("Yahoo Finance Error:", e)
        return None, None, None

live_price, live_mktcap, live_ytd = fetch_nbis()

price_str  = f"${live_price:,.2f}"  if live_price  else "$—"
ytd_str    = f"+{live_ytd:.1f}% YTD" if live_ytd and live_ytd >= 0 else (f"{live_ytd:.1f}% YTD" if live_ytd else "Live via yfinance")
mktcap_str = (f"${live_mktcap/1e9:.1f}B" if live_mktcap else "$~41B")

# ─────────────────────────────────────────────
# KPI ROW
# ─────────────────────────────────────────────
st.markdown('<hr class="fancy-divider">', unsafe_allow_html=True)
k1, k2, k3, k4, k5, k6 = st.columns(6)

kpis = [
    (k1, "Stock Price (Live)", price_str, ytd_str, True),
    (k2, "Market Cap (Live)", mktcap_str, "NASDAQ: NBIS", True),
    (k3, "2025 Revenue", "$529.8M", "+351% YoY", True),
    (k4, "ARR (End 2025)", "$1.25B", "Target: $7-9B by 2026", True),
    (k5, "Cash on Hand", "$3.7B", "End of 2025", True),
    (k6, "Net Loss 2025", "-$446.7M", "Investing phase", False),
]

for col, label, val, delta, pos in kpis:
    delta_cls = "metric-delta" if pos else "metric-delta metric-delta-neg"
    col.markdown(f"""
    <div class="metric-card">
      <div class="metric-label">{label}</div>
      <div class="metric-value">{val}</div>
      <div class="{delta_cls}">{delta}</div>
    </div>""", unsafe_allow_html=True)

# ─────────────────────────────────────────────
# TABS
# ─────────────────────────────────────────────
st.markdown('<hr class="fancy-divider">', unsafe_allow_html=True)

tab1, tab2, tab3, tab4, tab5, tab6 = st.tabs([
    "📖 The Story",
    "📈 Revenue & Growth",
    "🔮 Projections",
    "⚡ Infrastructure",
    "⚖️ Bull vs Bear",
    "🧮 Stock Forecast",
])

# ══════════════════════════════════════════════
# TAB 1: THE STORY
# ══════════════════════════════════════════════
with tab1:
    st.markdown('<div class="section-header">Origin Story: Russia\'s Google Reborn</div>', unsafe_allow_html=True)
    
    col_a, col_b = st.columns([1, 1])
    with col_a:
        st.markdown("""
        <div style="font-size:0.95rem; line-height:1.75; color:#d1d5db;">
        <p>Nebius Group wasn't built from a garage or a startup idea. It was carved from the corpse of <strong style="color:#60a5fa;">Yandex N.V.</strong> — Russia's dominant search engine, once valued at $30+ billion and dubbed <em>"Russia's Google."</em></p>
        <p>When Russia invaded Ukraine in February 2022, NASDAQ suspended Yandex trading overnight. The company's international assets were trapped in limbo for two years. Then, in a remarkable pivot, <strong style="color:#60a5fa;">Arkady Volozh</strong> — co-founder and visionary — renounced his Russian citizenship, separated the non-Russian assets, and relaunched the company as Nebius Group with a singular mission: <em>build the physical infrastructure of the AI era.</em></p>
        <p>In October 2024, NBIS resumed trading on NASDAQ — not as a search company, but as an <strong style="color:#34d399;">AI cloud provider</strong> armed with $2.5B in cash, world-class engineering talent, and a Finnish data center already generating revenue.</p>
        </div>
        """, unsafe_allow_html=True)
    
    with col_b:
        # Timeline
        events = [
            ("1997", "Yandex founded by Arkady Volozh"),
            ("2011", "Yandex IPOs on NASDAQ raising $1.3B — Russia's largest tech IPO"),
            ("Feb 2022", "Russia invades Ukraine. NASDAQ suspends Yandex trading"),
            ("Jul 2024", "Yandex sells all Russian assets; retains non-Russian business"),
            ("Aug 2024", "Company renamed to Nebius Group N.V."),
            ("Oct 2024", "NBIS resumes NASDAQ trading — 462% annual revenue growth"),
            ("Feb 2025", "Reports $117.5M full-year 2024 revenue (+462% YoY)"),
            ("Mar 2026", "Meta ($27B) + Microsoft ($19.4B) contracts announced; stock +15% in one day"),
            ("May 2026", "ARR hits $1.25B; 2026 guidance: $3-3.4B revenue"),
        ]
        for date, text in events:
            st.markdown(f"""
            <div class="timeline-item">
              <div class="timeline-dot"></div>
              <div class="timeline-date">{date}</div>
              <div class="timeline-text">{text}</div>
            </div>""", unsafe_allow_html=True)
    
    st.markdown('<div class="section-header">What Does Nebius Actually Do?</div>', unsafe_allow_html=True)
    
    c1, c2, c3, c4 = st.columns(4)
    segments = [
        ("🖥️", "AI Cloud", "GPU clusters, cloud platforms, InfiniBand networking. Core of the business. Grew 802% YoY in Q4 2025.", "#60a5fa"),
        ("🤖", "AI Studio", "Inference & fine-tuning platform. 60K+ registered users. Integrates with Hugging Face & LlamaIndex.", "#a78bfa"),
        ("🏷️", "Toloka", "Data labeling for AI development. B2B enterprise data partner.", "#f59e0b"),
        ("🎓", "TripleTen / Avride", "Edtech reskilling platform + autonomous driving subsidiary. Optionality plays.", "#34d399"),
    ]
    for col, icon, name, desc, color in zip([c1,c2,c3,c4], *zip(*[(s[0],s[1],s[2],s[3]) for s in segments])):
        col.markdown(f"""
        <div class="metric-card" style="border-color:{color}33; min-height:160px;">
          <div style="font-size:1.8rem; margin-bottom:8px;">{icon}</div>
          <div style="font-weight:700; color:{color}; font-size:1rem; margin-bottom:6px;">{name}</div>
          <div style="font-size:0.82rem; color:#9ca3af; line-height:1.5;">{desc}</div>
        </div>""", unsafe_allow_html=True)
    
    st.markdown('<div class="section-header">The Key Players & Strategic Alliances</div>', unsafe_allow_html=True)
    
    col_x, col_y = st.columns(2)
    with col_x:
        st.markdown("""
        <div class="bull-box">
        <h4>🤝 NVIDIA — $2B Direct Investment</h4>
        <p>NVIDIA invested $2 billion directly into Nebius, giving them preferred access to the latest GPU hardware including the Vera Rubin NVL72 platform. This is not just money — it's a strategic stamp of approval from the world's most important AI chipmaker.</p>
        </div>
        <div class="bull-box">
        <h4>🤝 Meta — $27B Contract (2027–2031)</h4>
        <p>Meta signed a 5-year dedicated AI cloud capacity deal worth up to $27 billion, powered by Nvidia's Vera Rubin platform. Deliveries start in early 2027. This alone represents 50x Nebius's 2025 revenue.</p>
        </div>
        """, unsafe_allow_html=True)
    with col_y:
        st.markdown("""
        <div class="bull-box">
        <h4>🤝 Microsoft — $19.4B Contract (2027–2031)</h4>
        <p>Microsoft committed up to $19.4 billion for GPU compute from Nebius's New Jersey data center. Combined with Meta, this gives Nebius ~$46B in contracted backlog — legally binding demand.</p>
        </div>
        <div class="bull-box">
        <h4>🤝 Eigen AI Acquisition — $643M</h4>
        <p>Nebius acquired Eigen AI, a leading inference optimization company, for $643M. This deepens the software stack and positions Nebius to capture higher-margin inference workloads, not just raw GPU rental.</p>
        </div>
        """, unsafe_allow_html=True)

# ══════════════════════════════════════════════
# TAB 2: REVENUE & GROWTH
# ══════════════════════════════════════════════
with tab2:
    st.markdown('<div class="section-header">Quarterly Revenue Trajectory</div>', unsafe_allow_html=True)
    
    fig_q = go.Figure()
    fig_q.add_trace(go.Bar(
        x=q_rev["Quarter"], y=q_rev["Total Revenue"],
        name="Total Revenue ($M)",
        marker_color="#3b82f6",
        marker_line_color="#60a5fa", marker_line_width=1,
        opacity=0.85,
    ))
    fig_q.add_trace(go.Bar(
        x=q_rev["Quarter"], y=q_rev["AI Cloud Revenue"],
        name="AI Cloud Revenue ($M)",
        marker_color="#6366f1",
        marker_line_color="#a78bfa", marker_line_width=1,
        opacity=0.9,
    ))
    fig_q.add_trace(go.Scatter(
        x=q_rev["Quarter"], y=q_rev["YoY Growth %"],
        name="YoY Growth %",
        yaxis="y2",
        mode="lines+markers",
        line=dict(color="#34d399", width=2.5, dash="dot"),
        marker=dict(size=7),
    ))
    fig_q.update_layout(
        barmode="overlay",
        yaxis2=dict(title="YoY Growth %", overlaying="y", side="right",
                    tickfont=dict(size=10, color="#34d399"), gridcolor="rgba(0,0,0,0)"),
        legend=dict(orientation="h", y=1.05, font=dict(color="#e8eaf0")),
    )
    dark_layout(fig_q, height=400)
    st.plotly_chart(fig_q, use_container_width=True)
    
    st.markdown('<div class="section-header">Annual Revenue (Actual + Context)</div>', unsafe_allow_html=True)
    
    col_a, col_b = st.columns([1.6, 1])
    with col_a:
        years_all = [2021, 2022, 2023, 2024, 2025]
        rev_all   = [21.6, 14.0, 21.6, 117.5, 529.8]  # pre-2024 = legacy non-Russia
        
        fig_ann = go.Figure()
        fig_ann.add_trace(go.Scatter(
            x=years_all, y=rev_all,
            fill="tozeroy",
            fillcolor="rgba(59,130,246,0.12)",
            line=dict(color="#60a5fa", width=3),
            mode="lines+markers+text",
            marker=dict(size=9, color="#60a5fa"),
            text=[f"${v}M" for v in rev_all],
            textposition="top center",
            textfont=dict(size=11, color="#e8eaf0"),
            name="Annual Revenue",
        ))
        dark_layout(fig_ann, "Annual Revenue ($M) — Actual", height=320)
        fig_ann.update_layout(xaxis=dict(tickmode="array", tickvals=years_all, tickformat="d"))
        st.plotly_chart(fig_ann, use_container_width=True)
    
    with col_b:
        st.markdown("""
        <div class="metric-card" style="margin-top:40px;">
          <div class="metric-label">2024 Full Year</div>
          <div class="metric-value">$117.5M</div>
          <div class="metric-delta">+462% YoY</div>
        </div>
        <div class="metric-card">
          <div class="metric-label">2025 Full Year</div>
          <div class="metric-value">$529.8M</div>
          <div class="metric-delta">+351% YoY</div>
        </div>
        <div class="metric-card">
          <div class="metric-label">Q4 2025 ARR Run Rate</div>
          <div class="metric-value">$1.25B</div>
          <div class="metric-delta">Q4 alone: $227.7M</div>
        </div>
        <div class="metric-card">
          <div class="metric-label">AI Cloud Q4 Growth</div>
          <div class="metric-value">802%</div>
          <div class="metric-delta">YoY in Q4 2025</div>
        </div>
        """, unsafe_allow_html=True)
    
    st.markdown('<div class="section-header">Unit Economics & EBITDA Trajectory</div>', unsafe_allow_html=True)
    
    ebitda_data = pd.DataFrame({
        "Period":       ["Q1 2025","Q2 2025","Q3 2025","Q4 2025","2026E"],
        "EBITDA Margin":[-80, -40, 19, 24, 40],
        "Status":       ["Loss","Loss","Positive","Positive","Guided"],
    })
    
    colors = ["#f87171" if v < 0 else "#34d399" for v in ebitda_data["EBITDA Margin"]]
    colors[-1] = "#f59e0b"  # Guided
    
    fig_ebitda = go.Figure(go.Bar(
        x=ebitda_data["Period"],
        y=ebitda_data["EBITDA Margin"],
        marker_color=colors,
        text=[f"{v}%" for v in ebitda_data["EBITDA Margin"]],
        textposition="outside",
        textfont=dict(size=12),
    ))
    fig_ebitda.add_hline(y=0, line_color="#9ca3af", line_dash="dash", line_width=1)
    dark_layout(fig_ebitda, "Adjusted EBITDA Margin %", height=300)
    st.plotly_chart(fig_ebitda, use_container_width=True)
    
    st.markdown("""
    <div style="background:rgba(59,130,246,0.08); border:1px solid #1e3a5f; border-radius:10px; padding:16px 20px; font-size:0.88rem; color:#9ca3af; line-height:1.7;">
    <strong style="color:#60a5fa;">Key Insight:</strong> Nebius flipped from deeply negative EBITDA to <strong style="color:#34d399;">+24% EBITDA margin</strong> in just two quarters (Q3–Q4 2025). 
    This is the classic AI infrastructure J-curve — massive upfront losses during the build phase, then explosive margin expansion as utilization climbs. 
    Management targets <strong style="color:#f59e0b;">40% EBITDA margin</strong> for 2026, which at $3B revenue implies $1.2B in EBITDA — a number that would force a complete valuation re-rating.
    </div>
    """, unsafe_allow_html=True)

# ══════════════════════════════════════════════
# TAB 3: PROJECTIONS
# ══════════════════════════════════════════════
with tab3:
    st.markdown('<div class="section-header">Revenue Scenario Analysis (2025–2030)</div>', unsafe_allow_html=True)
    
    proj_years = [2025, 2026, 2027, 2028, 2029, 2030]
    base_2025  = 529.8
    
    fig_proj = go.Figure()
    # Add actual
    fig_proj.add_trace(go.Scatter(
        x=[2023, 2024, 2025], y=[21.6, 117.5, 529.8],
        mode="lines+markers",
        line=dict(color="#ffffff", width=3),
        marker=dict(size=8, color="#ffffff"),
        name="Actual",
    ))
    
    for label, sc in scenarios.items():
        rev_sc = [base_2025] + [sc[str(y)] for y in range(2026, 2031)]
        ebitda_vals = [r * sc["ebitda"] for r in rev_sc]
        fig_proj.add_trace(go.Scatter(
            x=proj_years, y=rev_sc,
            mode="lines+markers",
            line=dict(color=sc["color"], width=2.5, dash="dot" if "Bear" in label else "solid"),
            marker=dict(size=7),
            name=f"Revenue — {label}",
        ))
    
    dark_layout(fig_proj, "Revenue Projections ($M) — 3 Scenarios", height=420)
    fig_proj.update_layout(xaxis=dict(tickmode="array", tickvals=[2023,2024,2025,2026,2027,2028,2029,2030], tickformat="d"))
    st.plotly_chart(fig_proj, use_container_width=True)
    
    # Scenario table
    st.markdown('<div class="section-header">Detailed Scenario Assumptions</div>', unsafe_allow_html=True)
    
    sc_table = []
    for label, sc in scenarios.items():
        sc_table.append({
            "Scenario": label,
            "2026 Rev": f"${sc['2026']:,}M",
            "2027 Rev": f"${sc['2027']:,}M",
            "2030 Rev": f"${sc['2030']:,}M",
            "EBITDA Margin": f"{int(sc['ebitda']*100)}%",
            "2030 EBITDA": f"${int(sc['2030']*sc['ebitda']):,}M",
            "Key Assumption": (
                "Full $46B backlog execution, 1GW+ by EOY, inference takes off" if "Bull" in label else
                "~75% backlog execution, some power delays, steady margin expansion" if "Base" in label else
                "Power shortfalls, contract renegotiations, execution issues"
            )
        })
    sc_df = pd.DataFrame(sc_table)
    
    def color_scenario(val):
        if "Bull" in str(val):    return "color: #34d399"
        if "Base" in str(val):    return "color: #60a5fa"
        if "Bear" in str(val):    return "color: #f87171"
        return ""
    
    st.dataframe(
        sc_df,
        hide_index=True,
        use_container_width=True,
    )
    
    st.markdown('<div class="section-header">Contracted Backlog — The $46B Foundation</div>', unsafe_allow_html=True)
    
    col_a, col_b = st.columns([1, 1])
    with col_a:
        fig_pie = go.Figure(go.Pie(
            labels=backlog_df["Customer"],
            values=backlog_df["Value ($B)"],
            hole=0.55,
            marker=dict(colors=["#3b82f6","#6366f1","#34d399"],
                        line=dict(color=PLOT_BG, width=3)),
            textfont=dict(size=12, family=FONT_FAM),
        ))
        fig_pie.add_annotation(
            text="$49.4B<br>Total",
            x=0.5, y=0.5, showarrow=False,
            font=dict(size=16, color="#ffffff", family=FONT_FAM),
        )
        dark_layout(fig_pie, "Contracted Backlog Breakdown ($B)", height=320)
        st.plotly_chart(fig_pie, use_container_width=True)
    
    with col_b:
        st.markdown("""
        <div style="margin-top:30px;">
        <div class="metric-card" style="border-color:#3b82f633;">
          <div class="metric-label">Meta Platforms</div>
          <div class="metric-value">$27B</div>
          <div class="metric-delta">5-year deal • 2027–2031 • Vera Rubin GPU platform</div>
        </div>
        <div class="metric-card" style="border-color:#6366f133;">
          <div class="metric-label">Microsoft</div>
          <div class="metric-value">$19.4B</div>
          <div class="metric-delta">5-year deal • New Jersey data center • GPU compute</div>
        </div>
        <div class="metric-card" style="border-color:#34d39933;">
          <div class="metric-label">Total Backlog vs 2025 Revenue</div>
          <div class="metric-value">93x</div>
          <div class="metric-delta">The math only works if they build fast enough</div>
        </div>
        </div>
        """, unsafe_allow_html=True)
    
    st.markdown("""
    <div style="background:rgba(248,113,113,0.06); border:1px solid rgba(248,113,113,0.3); border-radius:10px; padding:16px 20px; font-size:0.88rem; color:#d1d5db; line-height:1.7; margin-top:12px;">
    <strong style="color:#f87171;">⚠️ Critical Context:</strong> These contracts represent committed <em>capacity reservations</em>, not guaranteed payments. Revenue only flows once Nebius builds and activates the physical infrastructure. 
    The $16-20B 2026 CapEx plan is specifically designed to convert this backlog into real, deliverable compute capacity. Execution speed is everything.
    </div>
    """, unsafe_allow_html=True)

# ══════════════════════════════════════════════
# TAB 4: INFRASTRUCTURE
# ══════════════════════════════════════════════
with tab4:
    st.markdown('<div class="section-header">The Physical Build: Megawatts = Revenue</div>', unsafe_allow_html=True)
    
    st.markdown("""
    <div style="font-size:0.92rem; color:#9ca3af; line-height:1.7; margin-bottom:16px;">
    In AI infrastructure, <strong style="color:#60a5fa;">power (megawatts) is the binding constraint</strong> — not GPUs, not customers. 
    Nebius has signed contracts for demand. NVIDIA guarantees GPU supply. The bottleneck is physical power at data centers. 
    This chart tells the real growth story.
    </div>
    """, unsafe_allow_html=True)
    
    power_extended = pd.DataFrame({
        "Date":  ["Q4 2024","Q1 2025","Q2 2025","Q3 2025","Q4 2025","Q4 2026E","2027E"],
        "MW":    [50, 80, 115, 155, 170, 900, 3000],
        "Type":  ["Actual","Actual","Actual","Actual","Actual","Guided","Contracted Power Target"],
    })
    
    clr_map = {"Actual": "#60a5fa", "Guided": "#f59e0b", "Contracted Power Target": "#34d399"}
    colors_p = [clr_map[t] for t in power_extended["Type"]]
    
    fig_pwr = go.Figure(go.Bar(
        x=power_extended["Date"],
        y=power_extended["MW"],
        marker_color=colors_p,
        text=[f"{v} MW" for v in power_extended["MW"]],
        textposition="outside",
        textfont=dict(size=11),
    ))
    fig_pwr.add_hline(y=2500, line_color="#a78bfa", line_dash="dash", line_width=1.5,
                      annotation_text="2.5GW Contracted Power (target)", annotation_font_color="#a78bfa")
    dark_layout(fig_pwr, "Active Power Capacity (Megawatts)", height=360)
    st.plotly_chart(fig_pwr, use_container_width=True)
    
    col_a, col_b = st.columns(2)
    
    with col_a:
        st.markdown('<div class="section-header">Data Center Locations</div>', unsafe_allow_html=True)
        locations = [
            ("🇫🇮 Finland", "Primary EU hub. Original Yandex data center. Operational.", "active"),
            ("🇮🇸 Iceland", "Renewable energy advantage. Operational.", "active"),
            ("🇬🇧 United Kingdom", "Operational. EU enterprise proximity.", "active"),
            ("🇮🇱 Israel", "MENA region hub. Operational.", "active"),
            ("🇺🇸 New Jersey, USA", "Microsoft contract delivery hub. Operational.", "active"),
            ("🇺🇸 Kansas City, USA", "Expanding. Central US compute.", "active"),
            ("🌍 9 New Sites Announced", "Multi-region expansion. 2026–2027 buildout.", "planned"),
        ]
        for loc, desc, status in locations:
            color = "#34d399" if status == "active" else "#f59e0b"
            st.markdown(f"""
            <div style="border-left:3px solid {color}; padding:6px 12px; margin:6px 0; background:rgba(0,0,0,0.2); border-radius:0 6px 6px 0;">
              <strong style="color:#e8eaf0;">{loc}</strong>
              <div style="font-size:0.8rem; color:#9ca3af; margin-top:2px;">{desc}</div>
            </div>""", unsafe_allow_html=True)
    
    with col_b:
        st.markdown('<div class="section-header">Technology Stack (Vertical Integration)</div>', unsafe_allow_html=True)
        stack = [
            ("🧮 AI Studio", "Inference & fine-tuning — high margin SaaS layer", "#a78bfa", 95),
            ("☁️ Nebius Cloud Platform", "Managed AI services, storage, networking", "#60a5fa", 80),
            ("🔗 Nebius Fabric", "Proprietary InfiniBand networking software", "#3b82f6", 70),
            ("🖥️ Custom Server Racks", "Self-designed hardware for GPU optimization", "#6366f1", 60),
            ("⚡ Power Contracts", "2.5GW+ contracted. The real moat.", "#34d399", 100),
        ]
        for name, desc, color, pct in stack:
            st.markdown(f"""
            <div style="margin:10px 0;">
              <div style="display:flex; justify-content:space-between; margin-bottom:4px;">
                <span style="font-weight:600; color:#e8eaf0; font-size:0.88rem;">{name}</span>
                <span style="font-size:0.75rem; color:{color}; font-family:monospace;">Proprietary</span>
              </div>
              <div style="font-size:0.78rem; color:#9ca3af; margin-bottom:6px;">{desc}</div>
              <div style="height:5px; background:#1e3a5f; border-radius:999px;">
                <div style="height:5px; width:{pct}%; background:{color}; border-radius:999px;"></div>
              </div>
            </div>""", unsafe_allow_html=True)
        
        st.markdown("""
        <div style="margin-top:14px; font-size:0.82rem; color:#9ca3af; line-height:1.6; background:rgba(59,130,246,0.06); border:1px solid #1e3a5f; border-radius:8px; padding:12px;">
        Unlike competitors who simply rent NVIDIA GPUs and resell access, Nebius designs its own racks, 
        networking software, and power infrastructure. This vertical integration compresses costs and makes 
        Nebius more competitive on pricing — a critical differentiator against AWS and Azure.
        </div>
        """, unsafe_allow_html=True)
    
    # Capex chart — redesigned for clarity
    st.markdown('<div class="section-header">CapEx Intensity — The Double-Edged Sword</div>', unsafe_allow_html=True)

    st.markdown("""
    <div style="font-size:0.88rem; color:#9ca3af; line-height:1.65; margin-bottom:14px;">
    The bars below show <strong style="color:#f87171;">what Nebius spends</strong> (CapEx — building data centers, buying GPUs)
    vs. <strong style="color:#34d399;">what it earns</strong> (Revenue). The gap tells the story:
    right now Nebius is spending far more than it earns — on purpose — to build infrastructure that will generate
    revenue for years. Think of it like buying a factory: the cost is upfront, the profits come later.
    </div>
    """, unsafe_allow_html=True)

    periods   = ["Q1 2025", "Q2 2025", "Q3 2025", "Full Year 2026E"]
    capex_vals = [500,       500,        955,        18000]
    rev_vals   = [55.3,      105.1,      141.8,      3200]
    # For display, convert 2026E to $B for readability, keep others in $M
    capex_labels = ["$500M", "$500M", "$955M", "$18B"]
    rev_labels   = ["$55M",  "$105M", "$142M", "$3.2B"]

    fig_capex = go.Figure()
    fig_capex.add_trace(go.Bar(
        x=periods, y=capex_vals,
        name="💸 Capital Spent (CapEx)",
        marker_color="#f87171",
        marker_line_color="#fca5a5", marker_line_width=1,
        opacity=0.85,
        text=capex_labels,
        textposition="outside",
        textfont=dict(size=12, color="#fca5a5"),
    ))
    fig_capex.add_trace(go.Bar(
        x=periods, y=rev_vals,
        name="💰 Revenue Earned",
        marker_color="#34d399",
        marker_line_color="#6ee7b7", marker_line_width=1,
        opacity=0.85,
        text=rev_labels,
        textposition="outside",
        textfont=dict(size=12, color="#6ee7b7"),
    ))
    # Annotation arrow for the 2026E gap
    fig_capex.add_annotation(
        x="Full Year 2026E", y=18000,
        text="Spending ~5.6x<br>what it earns",
        showarrow=True, arrowhead=2, arrowcolor="#f59e0b",
        ax=80, ay=-60,
        font=dict(size=11, color="#f59e0b"),
        bgcolor="rgba(15,20,40,0.8)",
        bordercolor="#f59e0b", borderwidth=1, borderpad=6,
    )
    fig_capex.update_layout(
        barmode="group",
        height=400,
        paper_bgcolor=PLOT_BG, plot_bgcolor=PLOT_BG,
        font=dict(family=FONT_FAM, color=TEXT_CLR),
        legend=dict(orientation="h", y=1.06, font=dict(color="#e8eaf0", size=12)),
        margin=dict(l=12, r=12, t=50, b=12),
        xaxis=dict(gridcolor=GRID_CLR, zeroline=False),
        yaxis=dict(gridcolor=GRID_CLR, zeroline=False,
                   title=dict(text="$ Amount (note: mixed M and B scale)",
                              font=dict(size=10, color="#6b7280"))),
    )
    st.plotly_chart(fig_capex, use_container_width=True)

    st.markdown("""
    <div style="display:flex; gap:12px; flex-wrap:wrap; margin-top:4px;">
      <div style="flex:1; min-width:200px; background:rgba(248,113,113,0.07); border:1px solid rgba(248,113,113,0.3); border-radius:8px; padding:12px 16px;">
        <div style="color:#f87171; font-weight:700; font-size:0.85rem; margin-bottom:4px;">⚠️ The Risk</div>
        <div style="font-size:0.82rem; color:#d1d5db; line-height:1.6;">If data centers are delayed or customers reduce orders, all that spent capital becomes a sunk cost with no revenue to show for it.</div>
      </div>
      <div style="flex:1; min-width:200px; background:rgba(52,211,153,0.07); border:1px solid rgba(52,211,153,0.3); border-radius:8px; padding:12px 16px;">
        <div style="color:#34d399; font-weight:700; font-size:0.85rem; margin-bottom:4px;">✅ The Upside</div>
        <div style="font-size:0.82rem; color:#d1d5db; line-height:1.6;">Once built, data centers run at very low marginal cost. Revenue scales up while spending levels off — that's when margins explode toward 40%+.</div>
      </div>
      <div style="flex:1; min-width:200px; background:rgba(245,158,11,0.07); border:1px solid rgba(245,158,11,0.3); border-radius:8px; padding:12px 16px;">
        <div style="color:#f59e0b; font-weight:700; font-size:0.85rem; margin-bottom:4px;">📌 Context</div>
        <div style="font-size:0.82rem; color:#d1d5db; line-height:1.6;">AWS did the same thing in 2010–2014. Years of heavy losses followed by a profit machine that now generates most of Amazon's earnings.</div>
      </div>
    </div>
    """, unsafe_allow_html=True)

# ══════════════════════════════════════════════
# TAB 5: BULL VS BEAR
# ══════════════════════════════════════════════
with tab5:
    st.markdown('<div class="section-header">The Investment Thesis — Both Sides</div>', unsafe_allow_html=True)
    
    col_bull, col_bear = st.columns(2)
    
    with col_bull:
        st.markdown("""
        <div style="text-align:center; padding:10px; background:rgba(52,211,153,0.1); border-radius:8px; margin-bottom:12px;">
          <span style="font-size:1.5rem;">🚀</span>
          <div style="font-family:'DM Sans',sans-serif; font-weight:800; font-size:1.1rem; color:#34d399; margin-top:4px;">THE BULL CASE</div>
          <div style="font-family:monospace; font-size:0.7rem; color:#34d399;">Why Nebius Becomes the Next AWS</div>
        </div>
        """, unsafe_allow_html=True)
        
        bulls = [
            ("$46B Legally Binding Demand", "Meta and Microsoft have signed contracts. This isn't speculative demand — it's the infrastructure they need to run the next generation of AI models. The contracts survive even if AI spending slows."),
            ("NVIDIA's $2B Bet", "When the world's most important AI chipmaker invests $2 billion directly and gives you preferred GPU access, that's not just capital — it's a validation that changes how enterprise customers view you."),
            ("547% Revenue Growth Isn't Slowing", "Most companies slow down as they scale. Nebius accelerated from 466% YoY in Q4 2024 to 547% in Q4 2025. The GPU compute market is so undersupplied that demand outpaces every addition."),
            ("Margin Flip Already Happened", "Going from -80% EBITDA in Q1 2025 to +24% in Q4 2025 is not incremental — it's proof of the AI infrastructure J-curve thesis. At 40% margins on $3B revenue = $1.2B EBITDA in 2026."),
            ("Engineering DNA That AWS Doesn't Have", "Yandex engineers built one of the world's most advanced search and cloud infrastructures. That institutional knowledge doesn't exist at AWS, Google, or Azure's GPU cloud divisions."),
            ("Geographic Moat", "EU data sovereignty rules are getting stricter. EU companies increasingly want EU-based AI compute. Nebius's European footprint is a structural competitive advantage that's hard to replicate fast."),
        ]
        for title, body in bulls:
            st.markdown(f"""
            <div class="bull-box">
              <h4>✅ {title}</h4>
              <p>{body}</p>
            </div>""", unsafe_allow_html=True)
    
    with col_bear:
        st.markdown("""
        <div style="text-align:center; padding:10px; background:rgba(248,113,113,0.1); border-radius:8px; margin-bottom:12px;">
          <span style="font-size:1.5rem;">🐻</span>
          <div style="font-family:'DM Sans',sans-serif; font-weight:800; font-size:1.1rem; color:#f87171; margin-top:4px;">THE BEAR CASE</div>
          <div style="font-family:monospace; font-size:0.7rem; color:#f87171;">Why Nebius Could Spectacularly Fail</div>
        </div>
        """, unsafe_allow_html=True)
        
        bears = [
            ("$16-20B CapEx Could Destroy Value", "Spending 5-6x annual revenue on capital expenditures is an extraordinary bet. If utilization rates disappoint or GPU prices drop, this CapEx becomes stranded assets. The debt burden could be crippling."),
            ("Contracts ≠ Revenue Until Infrastructure Exists", "The $46B backlog means nothing if Nebius can't build fast enough. Every MW of power activation delay pushes revenue out. Power permitting and grid interconnection can take years, not months."),
            ("Competition From the Hyperscalers Themselves", "AWS, Azure, and GCP are not standing still. They're all expanding GPU capacity. If they decide to compete aggressively on price for the same customers, Nebius's margins evaporate."),
            ("Russian Origins = Geopolitical Overhang", "Despite the restructuring, some institutional investors still avoid NBIS due to Yandex associations. New sanctions, regulatory scrutiny, or perception shifts could crush the stock regardless of fundamentals."),
            ("CoreWeave Already Has More Revenue & Scale", "CoreWeave had $5.1B revenue vs Nebius's $530M in 2025. While Nebius grows faster, CoreWeave has a 2-year head start in the US market with similar customer relationships."),
            ("Open Source AI Commoditizes Compute Demand", "If models like DeepSeek or Meta's Llama become so efficient that AI runs on consumer hardware, enterprise demand for GPU compute could be far lower than projected — and the entire thesis collapses."),
        ]
        for title, body in bears:
            st.markdown(f"""
            <div class="bear-box">
              <h4>⚠️ {title}</h4>
              <p>{body}</p>
            </div>""", unsafe_allow_html=True)
    
    # Risk matrix
    st.markdown('<div class="section-header">Risk Matrix</div>', unsafe_allow_html=True)
    
    fig_risk = go.Figure(go.Scatter(
        x=risks["Probability"],
        y=risks["Severity"],
        mode="markers+text",
        text=risks["Risk"],
        textposition="top center",
        textfont=dict(size=10, color="#e8eaf0"),
        marker=dict(
            size=risks["Risk Score"] / 5,
            color=risks["Risk Score"],
            colorscale=[[0,"#34d399"],[0.5,"#f59e0b"],[1,"#f87171"]],
            showscale=True,
            colorbar=dict(title="Risk Score", tickfont=dict(size=9)),
            line=dict(color=PLOT_BG, width=2),
        ),
    ))
    fig_risk.update_layout(
        xaxis_title="Probability (1-10)", yaxis_title="Severity (1-10)",
        xaxis=dict(range=[3,10], gridcolor=GRID_CLR),
        yaxis=dict(range=[4,11], gridcolor=GRID_CLR),
    )
    dark_layout(fig_risk, "Risk Matrix — Bubble Size = Risk Score (Severity × Probability)", height=420)
    st.plotly_chart(fig_risk, use_container_width=True)
    
    # Competitor comparison
    st.markdown('<div class="section-header">Competitive Landscape</div>', unsafe_allow_html=True)
    
    fig_comp = go.Figure()
    for _, row in comps.iterrows():
        color = "#60a5fa" if row["Company"] == "Nebius (NBIS)" else "#4a5568"
        size  = 25 if row["Company"] == "Nebius (NBIS)" else 14
        fig_comp.add_trace(go.Scatter(
            x=[row["Rev Growth YoY"]],
            y=[row["Market Cap ($B)"]],
            mode="markers+text",
            text=[row["Company"]],
            textposition="top center",
            textfont=dict(size=10, color="#e8eaf0"),
            marker=dict(size=size, color=color, line=dict(color="#ffffff", width=1.5)),
            name=row["Company"],
            showlegend=False,
        ))
    fig_comp.update_layout(
        xaxis_title="Revenue Growth YoY (%)",
        yaxis_title="Market Cap ($B) — Log Scale",
        yaxis_type="log",
        xaxis=dict(gridcolor=GRID_CLR),
        yaxis=dict(gridcolor=GRID_CLR),
    )
    dark_layout(fig_comp, "Competitors: Growth vs Scale (Nebius highlighted)", height=380)
    st.plotly_chart(fig_comp, use_container_width=True)

# ══════════════════════════════════════════════
# TAB 6: STOCK FORECAST
# ══════════════════════════════════════════════
with tab6:
    st.markdown('<div class="section-header">Stock Price Scenarios (12-Month & 5-Year)</div>', unsafe_allow_html=True)
    
    # Analyst consensus
    col_a, col_b, col_c = st.columns(3)
    targets = [
        (col_a, "Bear Target", "$125", "If execution stumbles", "#f87171"),
        (col_b, "Base / Consensus", "$163–$211", "27 Buy ratings", "#60a5fa"),
        (col_c, "Bull Target", "$266–$386", "If backlog converts", "#34d399"),
    ]
    for col, label, val, sub, color in targets:
        col.markdown(f"""
        <div class="metric-card" style="border-color:{color}33; text-align:center; padding:24px 12px;">
          <div class="metric-label">{label}</div>
          <div style="font-size:2rem; font-weight:800; color:{color}; font-family:'DM Sans',sans-serif;">{val}</div>
          <div style="font-size:0.75rem; color:#9ca3af; margin-top:6px; font-family:monospace;">{sub}</div>
        </div>""", unsafe_allow_html=True)
    
    # Simulated stock path using Monte Carlo-style trajectories
    st.markdown('<div class="section-header">Monte Carlo Price Simulation (1-Year)</div>', unsafe_allow_html=True)
    
    np.random.seed(42)
    days = 252
    current_price = live_price if live_price else 180.57
    
    # Scenario parameters: (drift_annual, vol_annual, label, color, fill_color, n_paths)
    mc_scenarios = [
        (0.30, 0.55, "Base Case", "#60a5fa", "rgba(96,165,250,0.08)", 200),
        (0.85, 0.60, "Bull Case", "#34d399", "rgba(52,211,153,0.08)", 100),
        (-0.30, 0.65, "Bear Case", "#f87171", "rgba(248,113,113,0.08)", 100),
    ]
    
    fig_mc = go.Figure()
    
    for drift_ann, vol_ann, label, color, fill_color, n_paths in mc_scenarios:
        dt = 1/252
        drift_daily = (drift_ann - 0.5 * vol_ann**2) * dt
        vol_daily   = vol_ann * np.sqrt(dt)
        
        paths = np.zeros((days+1, n_paths))
        paths[0] = current_price
        for d in range(1, days+1):
            paths[d] = paths[d-1] * np.exp(drift_daily + vol_daily * np.random.randn(n_paths))
        
        x_vals = list(range(days+1))
        
        # Plot individual paths (faint)
        for i in range(min(n_paths, 30)):
            fig_mc.add_trace(go.Scatter(
                x=x_vals, y=paths[:, i],
                mode="lines",
                line=dict(color=color, width=0.4),
                opacity=0.15,
                showlegend=False,
                hoverinfo="none",
            ))
        
        # Plot median path
        median_path = np.median(paths, axis=1)
        p10 = np.percentile(paths, 10, axis=1)
        p90 = np.percentile(paths, 90, axis=1)
        
        fig_mc.add_trace(go.Scatter(
            x=x_vals, y=median_path,
            mode="lines",
            line=dict(color=color, width=2.5),
            name=f"{label} (Median: ${median_path[-1]:.0f})",
        ))
        fig_mc.add_trace(go.Scatter(
            x=x_vals + x_vals[::-1],
            y=list(p90) + list(p10[::-1]),
            fill="toself",
            fillcolor=fill_color,
            line=dict(color="rgba(0,0,0,0)"),
            showlegend=False,
            hoverinfo="none",
        ))
    
    fig_mc.add_hline(y=current_price, line_color="#9ca3af", line_dash="dash",
                     annotation_text=f"Current: ${current_price}", annotation_font_color="#9ca3af")
    fig_mc.update_layout(
        xaxis_title="Trading Days",
        yaxis_title="Stock Price ($)",
        xaxis=dict(gridcolor=GRID_CLR),
        yaxis=dict(gridcolor=GRID_CLR),
    )
    dark_layout(fig_mc, "Monte Carlo Simulation — 1 Year (400 paths)", height=420)
    st.plotly_chart(fig_mc, use_container_width=True)
    
    st.markdown("""
    <div style="font-size:0.8rem; color:#6b7280; line-height:1.5; padding:8px 12px; border-left:2px solid #1e3a5f;">
    ⚠️ Monte Carlo simulation uses historical-analog volatility (55-65% annually, consistent with NBIS's 15% weekly volatility) and scenario-adjusted drift. 
    This is for illustrative purposes only and does not constitute financial advice. Past volatility does not predict future returns.
    </div>
    """, unsafe_allow_html=True)
    
    # 5-year price targets
    st.markdown('<div class="section-header">5-Year Implied Stock Price (EV/Revenue Model)</div>', unsafe_allow_html=True)
    
    fwd_years = [2026, 2027, 2028, 2029, 2030]
    shares_out = 250  # approx million shares
    
    mult_bull, mult_base, mult_bear = 12, 8, 5  # EV/Revenue multiples
    
    def price_scenario(revs, multiple):
        return [(r * multiple * 1000) / shares_out for r in revs]
    
    bull_revs = [3.4, 9.0, 16.0, 24.0, 34.0]
    base_revs = [3.1, 6.5, 11.0, 16.0, 22.0]
    bear_revs = [2.8, 4.5, 6.5, 9.0, 12.0]
    
    fig_5yr = go.Figure()
    for revs, mult, label, color, dash in [
        (bull_revs, mult_bull, "Bull (12x Rev)", "#34d399", "solid"),
        (base_revs, mult_base, "Base (8x Rev)",  "#60a5fa", "solid"),
        (bear_revs, mult_bear, "Bear (5x Rev)",  "#f87171", "dot"),
    ]:
        prices = price_scenario(revs, mult)
        fig_5yr.add_trace(go.Scatter(
            x=fwd_years, y=prices,
            mode="lines+markers+text",
            name=f"{label}",
            line=dict(color=color, width=2.5, dash=dash),
            marker=dict(size=8),
            text=[f"${p:.0f}" for p in prices],
            textposition="top center",
            textfont=dict(size=10),
        ))
    fig_5yr.add_hline(y=current_price, line_color="#ffffff", line_dash="dash", line_width=1,
                      annotation_text=f"Today {price_str}", annotation_font_color="#ffffff")
    fig_5yr.update_layout(
        xaxis_title="Year", yaxis_title="Implied Stock Price ($)",
        xaxis=dict(gridcolor=GRID_CLR, tickmode="array", tickvals=fwd_years),
        yaxis=dict(gridcolor=GRID_CLR),
    )
    dark_layout(fig_5yr, "Implied Stock Price by Scenario — EV/Revenue Model", height=380)
    st.plotly_chart(fig_5yr, use_container_width=True)
    
    # VERDICT
    st.markdown('<div class="section-header">The Verdict</div>', unsafe_allow_html=True)
    st.markdown(f"""
    <div class="verdict-box">
      <div style="font-family:'DM Sans',sans-serif; font-size:1.4rem; font-weight:800; color:#ffffff; margin-bottom:12px;">
        🛸 Nebius: The Most Consequential Bet in AI Infrastructure
      </div>
      <div style="font-size:0.93rem; color:#d1d5db; line-height:1.8;">
        <p>Nebius is not a typical growth stock. It is a <strong style="color:#60a5fa;">compressed hyperscaler buildout</strong> — attempting in 18 months what AWS took 5 years to achieve. The contracts are real. The engineering talent is elite. The GPU supply is secured. And the demand for AI compute is structural, not cyclical.</p>
        <p>The <strong style="color:#34d399;">bull case is extraordinary</strong>: $46B in contracted backlog, NVIDIA's blessing, a proven management team, and a J-curve already inflecting positive. At $3B revenue and 40% EBITDA margins, this is a fundamentally different company than it was 12 months ago.</p>
        <p>The <strong style="color:#f87171;">bear case is severe</strong>: $16-20B in CapEx against $3B in revenue. Capital intensity ratios that would alarm any traditional investor. Power permitting delays, execution risk at unprecedented scale, and competitors with more resources and longer runways. If the infrastructure buildout stalls, the equity could lose 50-80% of its value.</p>
        <p>The honest analysis: <strong style="color:#f59e0b;">this is a binary-outcome stock</strong>. For investors who believe AI infrastructure demand is secular and that execution is the only variable, Nebius offers the highest-quality leverage to that thesis available in public markets today. For everyone else, it is a stock to watch from the sidelines until 2026 milestones (800MW+ active, $3B+ revenue) are confirmed.</p>
      </div>
      <div style="margin-top:16px; padding-top:16px; border-top:1px solid #1e3a5f; display:flex; gap:20px; flex-wrap:wrap;">
        <div><span style="font-family:monospace; font-size:0.7rem; color:#9ca3af;">ANALYST CONSENSUS</span><br><span style="color:#34d399; font-weight:700;">27 BUY / 0 SELL</span></div>
        <div><span style="font-family:monospace; font-size:0.7rem; color:#9ca3af;">AVG 12M TARGET</span><br><span style="color:#60a5fa; font-weight:700;">$163–$211</span></div>
        <div><span style="font-family:monospace; font-size:0.7rem; color:#9ca3af;">CURRENT PRICE</span><br><span style="color:#ffffff; font-weight:700;">{price_str}</span></div>
        <div><span style="font-family:monospace; font-size:0.7rem; color:#9ca3af;">RISK LEVEL</span><br><span style="color:#f87171; font-weight:700;">VERY HIGH</span></div>
        <div><span style="font-family:monospace; font-size:0.7rem; color:#9ca3af;">UPSIDE/DOWNSIDE</span><br><span style="color:#f59e0b; font-weight:700;">+100–+150% / -50–80%</span></div>
      </div>
    </div>
    """, unsafe_allow_html=True)

# Footer
st.markdown("""
<hr class="fancy-divider">
<div style="text-align:center; font-family:'IBM Plex Mono',monospace; font-size:0.65rem; color:#374151; padding:12px 0; line-height:1.8;">
  NEBIUS GROUP (NBIS) ANALYSIS DASHBOARD · DATA AS OF MAY 2026<br>
  Sources: Nebius IR, Seeking Alpha, Motley Fool, Techi.com, Simply Wall St, Northwise Project, StockAnalysis.com<br>
  ⚠️ THIS IS NOT FINANCIAL ADVICE. FOR EDUCATIONAL & RESEARCH PURPOSES ONLY. ⚠️
</div>
""", unsafe_allow_html=True)