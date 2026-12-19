
import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
from engines.models import npv, irr, capm, wacc, dcf_valuation
from engines.risk import monte_carlo_npv, sensitivity_npv
from engines.forecasting import moving_average_forecast
from engines.optimisation import allocate_budget
from engines.impact import calculate_impact
from agents.orchestrator import run_workflow
from utils.report_generator import build_report

st.set_page_config(page_title="QuantForge AI", page_icon="📊", layout="wide", initial_sidebar_state="expanded")

# Theme and visual system
st.markdown("""
<style>
:root {--qf-bg:#0b1726;--qf-panel:#12263b;--qf-teal:#18c6ae;--qf-blue:#48a9df;}
.stApp {background:linear-gradient(135deg,#0b1726 0%,#102238 55%,#0b1726 100%);}
[data-testid="stHeader"] {background:rgba(11,23,38,.85);}
[data-testid="stSidebar"] {background:linear-gradient(180deg,#081522 0%,#102b40 55%,#0b1c2d 100%);border-right:1px solid #24516a;}
[data-testid="stSidebar"] [data-testid="stMarkdownContainer"] p,
[data-testid="stSidebar"] label,
[data-testid="stSidebar"] [data-testid="stCaptionContainer"] {color:#d9e8f2!important;}
[data-testid="stSidebar"] [data-testid="stAlert"] {background:#16364b!important;border:1px solid #28627a!important;color:#e8f6ff!important;}
[data-testid="stSidebar"] [data-testid="stAlert"] p {color:#e8f6ff!important;}
[data-testid="stSidebar"] input,[data-testid="stSidebar"] textarea,
[data-testid="stSidebar"] [data-baseweb="select"] > div,
[data-testid="stSidebar"] [data-testid="stNumberInput"] input {
 background:#17354b!important;color:#f4fbff!important;border:1px solid #3a6680!important;border-radius:9px!important;
}
[data-testid="stSidebar"] [data-testid="stNumberInput"] button {background:#21475f!important;color:#eaf7ff!important;border:1px solid #3a6680!important;}
[data-testid="stSidebar"] [data-testid="stVerticalBlock"] {gap:.75rem;}
[data-testid="stSidebar"] hr {border-color:#31546a!important;}
[data-testid="stSidebar"] [data-testid="stMetric"] {background:#16364b!important;}
.stApp [data-baseweb="input"] input,.stApp [data-baseweb="textarea"] textarea,
.stApp [data-baseweb="select"] > div,.stApp [data-testid="stNumberInput"] input {
 background:#173149!important;color:#f4f8fc!important;border:1px solid #365a73!important;
}
.stApp [data-baseweb="input"] input::placeholder,.stApp textarea::placeholder {color:#a8bdcc!important;}
.stApp [data-testid="stNumberInput"] button {background:#21445d!important;color:#eaf5fc!important;}
.stApp [data-testid="stSelectbox"] svg {fill:#eaf5fc!important;}
.stApp [data-testid="stSlider"] [role="slider"] {background:#20c6b0!important;}
.stApp [data-testid="stCheckbox"] label,.stApp [data-testid="stRadio"] label {color:#e2edf5!important;}
.block-container {padding-top:1.6rem;padding-bottom:2.5rem;max-width:1500px;}
h1,h2,h3 {color:#f3f7fb!important;letter-spacing:-.02em;}
p, label, .stMarkdown {color:#d4e0eb;}
div[data-testid="stMetric"] {background:linear-gradient(145deg,#17344d,#12283d);border:1px solid #284a63;padding:15px 17px;border-radius:14px;}
div[data-testid="stMetric"] label {color:#a9c1d3!important;}
div[data-testid="stMetricValue"] {color:#f7fbff!important;}
.stTabs [data-baseweb="tab-list"] {gap:7px;background:#102238;padding:9px;border-radius:13px;}
.stTabs [data-baseweb="tab"] {background:#183149;border-radius:9px;padding:10px 16px;color:#dce8f1;}
.stTabs [aria-selected="true"] {background:#18a995!important;color:white!important;}
.stButton>button, .stDownloadButton>button {border:0;border-radius:9px;background:linear-gradient(90deg,#159d91,#167eb0);color:white;font-weight:650;}
div[data-testid="stAlert"] {border-radius:12px;}
.qf-hero {background:linear-gradient(115deg,#14334b,#126e75);border:1px solid #267b83;border-radius:18px;padding:24px 26px;margin:8px 0 20px 0;}
.qf-kicker {color:#8fe8dc;text-transform:uppercase;letter-spacing:.16em;font-size:.75rem;font-weight:700;}
.qf-sub {color:#c8dce9;font-size:1rem;margin-top:6px;}
.qf-card {background:linear-gradient(145deg,#17334a,#12283d);border:1px solid #2b4b63;border-radius:15px;padding:17px 18px;height:100%;}
.qf-card small {color:#a8c0d1;}
.qf-card strong {color:#f5f9fc;font-size:1.35rem;display:block;margin-top:5px;}
.qf-note {color:#9eb5c7;font-size:.82rem;}
.qf-section {background:linear-gradient(120deg,#15334b,#163f4c);border:1px solid #2c6874;border-radius:15px;padding:16px 19px;margin:8px 0 16px 0;}
.qf-formula {background:#10283b;border:1px solid #2d536c;border-left:4px solid #18c6ae;border-radius:10px;padding:12px 15px;margin:7px 0;color:#e3f0f7;}
.qf-pill {display:inline-block;background:#174d58;color:#aaf3e6;border:1px solid #2a8a84;padding:4px 10px;border-radius:20px;font-size:.76rem;font-weight:700;margin-right:6px;}
hr {border-color:#294257!important;}

/* QuantForge vibrant enterprise theme: override Streamlit's default white surfaces */
:root {
 --qf-bg:#071426; --qf-panel:#102541; --qf-panel2:#152f50;
 --qf-cyan:#22d3ee; --qf-teal:#2dd4bf; --qf-violet:#a78bfa;
 --qf-pink:#f472b6; --qf-amber:#fbbf24; --qf-green:#4ade80;
}
html, body, [class*="css"] { color-scheme:dark; }
.stApp {
 background:
 radial-gradient(ellipse at 8% 8%,rgba(14,165,233,.19),transparent 32%),
 radial-gradient(ellipse at 92% 18%,rgba(139,92,246,.16),transparent 30%),
 linear-gradient(135deg,#071426 0%,#0b1d35 48%,#10172f 100%) !important;
}
[data-testid="stSidebar"] {
 background:linear-gradient(180deg,#071426 0%,#10294a 48%,#211b45 100%) !important;
 border-right:1px solid rgba(34,211,238,.42)!important;
}
[data-testid="stSidebar"] [data-testid="stVerticalBlock"] > div {background:transparent;}
[data-testid="stSidebar"] [data-testid="stAlert"],
[data-testid="stSidebar"] [data-testid="stMetric"] {
 background:linear-gradient(135deg,#12365a,#1c3158)!important;
 color:#effaff!important; border:1px solid rgba(34,211,238,.35)!important;
}
[data-testid="stSidebar"] input,
[data-testid="stSidebar"] textarea,
[data-testid="stSidebar"] [data-baseweb="select"] > div,
[data-testid="stSidebar"] [data-testid="stNumberInput"] input,
[data-testid="stSidebar"] [data-testid="stTextInput"] input {
 background:linear-gradient(120deg,#142e4c,#1c3155)!important;
 color:#f8fbff!important; -webkit-text-fill-color:#f8fbff!important;
 border:1px solid #3d78a5!important; border-radius:10px!important;
}
[data-testid="stSidebar"] [data-testid="stNumberInput"] button {
 background:#214b70!important;color:#eafaff!important;border:1px solid #3d78a5!important;
}
[data-testid="stSidebar"] [data-testid="stMarkdownContainer"] p,
[data-testid="stSidebar"] label,
[data-testid="stSidebar"] [data-testid="stCaptionContainer"] {color:#dcecff!important;}
.stApp input,.stApp textarea,
.stApp [data-baseweb="select"] > div,
.stApp [data-testid="stNumberInput"] input {
 background:linear-gradient(120deg,#142e4c,#1a3153)!important;
 color:#f8fbff!important; -webkit-text-fill-color:#f8fbff!important;
 border:1px solid #3c7199!important; border-radius:10px!important;
}
.stApp input::placeholder,.stApp textarea::placeholder {color:#9eb8d2!important;-webkit-text-fill-color:#9eb8d2!important;}
.stApp [data-testid="stNumberInput"] button {background:#214b70!important;color:#fff!important;}
.stApp [data-testid="stSelectbox"] svg {fill:#dff8ff!important;}
.stApp [data-testid="stSlider"] [role="slider"] {background:#22d3ee!important;}
.stApp [data-testid="stCheckbox"] label,.stApp [data-testid="stRadio"] label {color:#e6f1ff!important;}
.stTabs [data-baseweb="tab-list"] {
 background:linear-gradient(90deg,#102b4a,#24204b)!important;
 border:1px solid rgba(34,211,238,.28)!important;padding:9px;border-radius:15px;gap:8px;
}
.stTabs [data-baseweb="tab"] {
 background:linear-gradient(135deg,#1a3a5b,#302653)!important;
 color:#d9eaff!important;border:1px solid rgba(167,139,250,.24)!important;
 border-radius:10px;padding:10px 15px;font-weight:650;
}
.stTabs [aria-selected="true"] {
 background:linear-gradient(110deg,#0891b2,#2563eb,#7c3aed)!important;
 color:#fff!important;border:1px solid #67e8f9!important;
 box-shadow:0 5px 18px rgba(34,211,238,.22);
}
.stButton>button,.stDownloadButton>button {
 background:linear-gradient(100deg,#0891b2,#2563eb 55%,#7c3aed)!important;
 color:white!important;border:1px solid rgba(125,211,252,.45)!important;
 box-shadow:0 5px 16px rgba(37,99,235,.2);font-weight:700;
}
div[data-testid="stMetric"] {
 background:linear-gradient(145deg,#153a5b,#22234b 72%,#30214d)!important;
 border:1px solid rgba(96,165,250,.42)!important;
 box-shadow:0 8px 22px rgba(0,0,0,.18);
}
div[data-testid="stMetric"] label {color:#a9d9f5!important;}
div[data-testid="stMetricValue"] {color:#f8fbff!important;}
.qf-hero {
 background:linear-gradient(112deg,rgba(8,145,178,.88),rgba(37,99,235,.82) 54%,rgba(124,58,237,.78))!important;
 border:1px solid rgba(103,232,249,.7)!important;
 box-shadow:0 14px 36px rgba(14,165,233,.16);
}
.qf-card {background:linear-gradient(145deg,#153a5b,#22234b)!important;border:1px solid rgba(96,165,250,.38)!important;}
.qf-section {background:linear-gradient(110deg,#123b5b,#25315b,#3b2458)!important;border:1px solid rgba(103,232,249,.4)!important;}
.qf-formula {background:linear-gradient(100deg,#102b48,#20264c)!important;border-left:4px solid #22d3ee!important;}
.qf-status {
 display:flex;align-items:center;gap:11px;padding:13px 12px;margin:10px 0;
 border-radius:13px;border:1px solid rgba(125,211,252,.38);
 box-shadow:0 7px 18px rgba(0,0,0,.2);color:#f7fbff!important;
}
.qf-status-live {background:linear-gradient(105deg,#064e3b,#065f72 70%,#164e63);}
.qf-status-ai {background:linear-gradient(105deg,#312e81,#4338ca 58%,#6d28d9);}
.qf-status-demo {background:linear-gradient(105deg,#78350f,#92400e 55%,#9d174d);}
.qf-status b {display:block;font-size:.78rem;letter-spacing:.06em;color:#fff!important;}
.qf-status small {display:block;color:#dbeafe!important;font-size:.75rem;margin-top:3px;}
.qf-status-tag {margin-left:auto;padding:4px 8px;border-radius:20px;background:rgba(255,255,255,.16);font-size:.66rem;font-weight:800;letter-spacing:.04em;color:#fff!important;}
.qf-status-dot {width:10px;height:10px;border-radius:50%;background:#4ade80;box-shadow:0 0 12px #4ade80;flex:0 0 auto;}
.qf-status-demo .qf-status-dot {background:#fbbf24;box-shadow:0 0 12px #fbbf24;}
.qf-status-ai .qf-status-dot {background:#c4b5fd;box-shadow:0 0 12px #c4b5fd;}
[data-testid="stAlert"] {background:linear-gradient(110deg,#12365a,#202750)!important;color:#effaff!important;border:1px solid rgba(96,165,250,.4)!important;}
[data-testid="stAlert"] p {color:#effaff!important;}
[data-testid="stExpander"] {background:linear-gradient(120deg,#102b48,#1b2447)!important;border:1px solid rgba(96,165,250,.3)!important;border-radius:12px!important;}
hr {border-color:rgba(103,232,249,.25)!important;}

</style>
""", unsafe_allow_html=True)

# The API is not declared LIVE merely because a key exists; it is verified by a successful model response.
try:
    groq_key = str(st.secrets.get("GROQ_API_KEY", "")).strip()
except Exception:
    groq_key = ""
if "qf_ai_mode" not in st.session_state:
    st.session_state.qf_ai_mode = "demo" if not groq_key else "unverified"
if not groq_key:
    st.session_state.qf_ai_mode = "demo"

with st.sidebar:
    st.markdown("## ◈ QuantForge AI")
    st.caption("Engineering Financial Intelligence")
    st.markdown("---")
    st.markdown("**SYSTEM STATUS**")
    st.markdown(
        '<div class="qf-status qf-status-live"><span class="qf-status-dot"></span>'
        '<div><b>CALCULATION ENGINE</b><small>Available · Python models active</small></div>'
        '<span class="qf-status-tag">ONLINE</span></div>',
        unsafe_allow_html=True
    )
    current_mode = st.session_state.qf_ai_mode
    if current_mode == "live":
        ai_class, ai_tag, ai_text = "qf-status-ai", "LIVE AI", "Groq model responding"
    elif current_mode == "unverified":
        ai_class, ai_tag, ai_text = "qf-status-demo", "NOT VERIFIED", "API key configured; verify on first AI request"
    else:
        ai_class, ai_tag, ai_text = "qf-status-demo", "DEMO MODE", "Rule-based fallback active"
    st.markdown(
        f'<div class="qf-status {ai_class}"><span class="qf-status-dot"></span>'
        f'<div><b>AI PROVIDER</b><small>{ai_text}</small></div>'
        f'<span class="qf-status-tag">{ai_tag}</span></div>',
        unsafe_allow_html=True
    )
    st.caption("Financial calculations remain available without Groq.")
    st.markdown("---")
    st.markdown("**WORKSPACE**")
    scenario_name = st.text_input("Scenario name", "Manufacturing line investment")
    currency = st.selectbox("Reporting currency", ["PKR", "USD", "EUR", "GBP"], index=0)
    st.markdown("---")
    st.caption("Prototype build • Human review required")

def money(v, cur=currency):
    return f"{cur} {v:,.0f}"

def chart_layout(fig, height=330):
    fig.update_layout(
        template="plotly_dark", height=height, paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)", margin=dict(l=15,r=15,t=48,b=15),
        font=dict(color="#d9e6ef"), title_font=dict(size=16,color="#f3f7fb"),
        legend=dict(orientation="h",yanchor="bottom",y=1.02,xanchor="right",x=1)
    )
    fig.update_xaxes(gridcolor="rgba(150,180,200,.12)",zerolinecolor="rgba(150,180,200,.15)")
    fig.update_yaxes(gridcolor="rgba(150,180,200,.12)",zerolinecolor="rgba(150,180,200,.15)")
    return fig

st.markdown("""
<div class="qf-hero">
 <div class="qf-kicker">Agentic Financial Engineering & Quantitative Intelligence</div>
 <h1 style="font-size:2.45rem;margin:8px 0 0 0;">QuantForge AI</h1>
 <div style="font-size:1.08rem;color:#bcece6;font-weight:600;">Engineering Financial Intelligence.</div>
 <div class="qf-sub">Model financial outcomes. Quantify uncertainty. Compare alternatives. Make decisions with evidence.</div>
</div>
""", unsafe_allow_html=True)

tabs = st.tabs([
    "◈ Executive Dashboard", "▤ Financial Engineering", "◉ Risk Lab",
    "⌁ Forecasting", "⚖ Optimisation", "♧ Impact Assessment",
    "✧ AI Decision Workflow", "▣ Reports & Learning"
])

# Shared investment case defaults
with tabs[0]:
    st.subheader("Investment intelligence overview")
    st.caption(f"Active scenario: {scenario_name} • Illustrative assumptions — not actual company results")
    a,b,c = st.columns(3)
    investment = a.number_input("Initial investment",min_value=0.0,value=20_000_000.0,step=500_000.0,key="dash_inv")
    discount_pct = b.number_input("Discount rate (%)",min_value=0.0,value=15.0,step=.5,key="dash_rate")
    years = c.number_input("Project life (years)",min_value=1,max_value=30,value=5,key="dash_years")
    flows_text = st.text_input("Annual net cash flows (comma-separated)", "6500000,7000000,7500000,8000000,8500000",key="dash_flows")
    try:
        flows=[float(v.strip()) for v in flows_text.split(",")]
        if len(flows)!=int(years): raise ValueError("Enter exactly one cash flow for each project year.")
        if not flows: raise ValueError("At least one cash flow is required.")
        rate=discount_pct/100
        npv_value=npv(rate,[-investment]+flows)
        irr_value=irr([-investment]+flows)
        payback=None
        cumulative=-investment
        for idx,cf in enumerate(flows,1):
            prior=cumulative; cumulative+=cf
            if cumulative>=0 and cf>0:
                payback=(idx-1)+(-prior/cf); break
        k1,k2,k3,k4=st.columns(4)
        k1.metric("Net present value",money(npv_value), "Value created" if npv_value>=0 else "Value shortfall")
        k2.metric("Internal rate of return",f"{irr_value*100:.2f}%")
        k3.metric("Simple payback",f"{payback:.2f} years" if payback is not None else "Beyond project life")
        k4.metric("Project duration",f"{int(years)} years")
        left,right=st.columns([1.5,1])
        with left:
            years_labels=[f"Year {i}" for i in range(1,len(flows)+1)]
            fig=go.Figure()
            fig.add_trace(go.Bar(x=years_labels,y=flows,name="Net cash flow",marker_color="#18c6ae"))
            fig.add_trace(go.Scatter(x=years_labels,y=flows,name="Cash-flow trend",mode="lines+markers",line=dict(color="#56b8ed",width=3)))
            fig.update_layout(title="Projected annual cash flows",yaxis_title=f"Cash flow ({currency})")
            st.plotly_chart(chart_layout(fig,350),use_container_width=True)
        with right:
            pv=[cf/((1+rate)**i) for i,cf in enumerate(flows,1)]
            fig2=go.Figure(go.Waterfall(name="Value bridge",orientation="v",measure=["relative"]*len(pv)+["total"],
                x=[f"PV Year {i}" for i in range(1,len(pv)+1)]+["Total PV"],
                y=pv+[sum(pv)],connector={"line":{"color":"#66849b"}},
                increasing={"marker":{"color":"#18c6ae"}},decreasing={"marker":{"color":"#e87979"}},totals={"marker":{"color":"#56b8ed"}}))
            fig2.update_layout(title="Present value of inflows",yaxis_title=currency)
            st.plotly_chart(chart_layout(fig2,350),use_container_width=True)
        st.markdown("#### Decision signal")
        if npv_value>0:
            st.success("Positive NPV under the entered assumptions. This indicates value creation at the selected discount rate; it is not an automatic investment recommendation.")
        elif npv_value<0:
            st.warning("Negative NPV under the entered assumptions. Revisit cash flows, costs, timing and discount rate.")
        else: st.info("NPV is approximately zero under the entered assumptions.")
    except Exception as exc:
        st.error(f"Input validation: {exc}")
    st.markdown('<div class="qf-note">All figures are scenario outputs generated by deterministic Python calculations. Validate source data, tax, working capital, financing and timing before relying on results.</div>',unsafe_allow_html=True)

with tabs[1]:
    st.subheader("Financial engineering workbench")
    sub=st.tabs(["CAPM & WACC","DCF Valuation","Cash-flow Analysis"])
    with sub[0]:
        l,r=st.columns(2)
        with l:
            st.markdown("### CAPM")
            rf=st.number_input("Risk-free rate (%)",value=10.0,key="capm_rf")/100
            beta=st.number_input("Levered beta",value=1.2,key="capm_beta")
            market=st.number_input("Expected market return (%)",value=17.0,key="capm_market")/100
            ke=capm(rf,beta,market)
            st.metric("Cost of equity",f"{ke*100:.2f}%")
            st.latex(r"K_e=R_f+\\beta(R_m-R_f)")
        with r:
            st.markdown("### Weighted average cost of capital")
            eq=st.number_input("Market value of equity",value=60_000_000.0,key="w_eq")
            debt=st.number_input("Market value of debt",value=40_000_000.0,key="w_debt")
            ke2=st.number_input("Cost of equity (%)",value=18.4,key="w_ke")/100
            kd=st.number_input("Pre-tax cost of debt (%)",value=12.0,key="w_kd")/100
            tax=st.number_input("Corporate tax (%)",value=29.0,key="w_tax")/100
            st.metric("WACC",f"{wacc(eq,debt,ke2,kd,tax)*100:.2f}%")
            st.latex(r"WACC=\\frac{E}{D+E}K_e+\\frac{D}{D+E}K_d(1-T)")
    with sub[1]:
        st.markdown("### Discounted cash-flow valuation")
        fcf_text=st.text_input("Forecast free cash flows", "5000000,6000000,7000000,8000000,9000000")
        d_rate=st.number_input("Discount rate (%)",value=15.0,key="dcfr")/100
        growth=st.number_input("Terminal growth (%)",value=4.0,key="dcfg")/100
        if st.button("Calculate enterprise value",key="dcf_btn"):
            try:
                fcfs=[float(x.strip()) for x in fcf_text.split(",")]
                res=dcf_valuation(fcfs,d_rate,growth)
                x,y,z=st.columns(3)
                x.metric("Enterprise value",money(res["enterprise_value"]))
                y.metric("PV explicit cash flows",money(res["pv_explicit_cash_flows"]))
                z.metric("PV terminal value",money(res["present_value_terminal"]))
                st.bar_chart(pd.DataFrame({"Value": [res["pv_explicit_cash_flows"],res["present_value_terminal"]]},index=["Explicit period","Terminal value"]))
                st.caption("Gordon growth terminal value assumes a stable perpetual growth rate and is highly sensitive to the spread between discount rate and growth.")
            except Exception as exc: st.error(str(exc))
    with sub[2]:
        st.markdown("### NPV and IRR calculator")
        initial=st.number_input("Initial outlay",value=20_000_000.0,key="cf_init")
        cf_text=st.text_input("Cash flows by year", "6500000,7000000,7500000,8000000,8500000",key="cf_text")
        r_pct=st.number_input("Discount rate (%)",value=15.0,key="cf_rate")/100
        if st.button("Evaluate cash flows",key="cf_btn"):
            try:
                cf=[float(x.strip()) for x in cf_text.split(",")]
                full=[-initial]+cf
                m,n=st.columns(2); m.metric("NPV",money(npv(r_pct,full))); n.metric("IRR",f"{irr(full)*100:.2f}%")
            except Exception as exc: st.error(str(exc))

with tabs[2]:
    st.subheader("Risk engineering laboratory")
    st.write("Explore uncertainty using user-defined triangular distributions. Simulation outputs are conditional on these assumptions.")
    x,y,z=st.columns(3)
    outlay=x.number_input("Initial outlay",value=20_000_000.0,key="risk_out")
    base=x.number_input("Base annual cash flow",value=7_000_000.0,key="risk_base")
    r=y.number_input("Discount rate (%)",value=15.0,key="risk_rate")/100
    down=y.slider("Downside deviation (%)",0,80,20)/100
    up=z.slider("Upside deviation (%)",0,100,25)/100
    runs=z.select_slider("Simulation runs",options=[1000,5000,10000,25000],value=5000)
    if st.button("Run Monte Carlo simulation"):
        try:
            result=monte_carlo_npv(outlay,[base]*5,r,down,up,runs)
            m1,m2,m3,m4=st.columns(4)
            m1.metric("Mean NPV",money(result["mean"]))
            m2.metric("Median NPV",money(result["median"]))
            m3.metric("Downside probability",f'{result["probability_negative"]*100:.1f}%')
            m4.metric("5th percentile",money(result["p05"]))
            fig=px.histogram(x=result["samples"],nbins=55,color_discrete_sequence=["#18c6ae"],labels={"x":f"NPV ({currency})"},title="Distribution of simulated NPV")
            fig.add_vline(x=0,line_dash="dash",line_color="#f1b75b",annotation_text="Break-even")
            st.plotly_chart(chart_layout(fig,390),use_container_width=True)
            st.caption(f'95% simulation interval: {money(result["p05"])} to {money(result["p95"])}. Not a statistical confidence interval for real-world outcomes.')
        except Exception as exc: st.error(str(exc))
    st.markdown("#### Sensitivity analysis")
    if st.button("Generate sensitivity matrix"):
        rows=sensitivity_npv(outlay,[base]*5,r,{"cash_flow":[.7,.85,1,1.15,1.3],"discount_rate":[.10,.12,.15,.18,.20]})
        df=pd.DataFrame(rows)
        pivot=df.pivot(index="cash_flow_factor",columns="discount_rate",values="npv")
        fig=px.imshow(pivot,aspect="auto",color_continuous_scale="RdYlGn",origin="lower",labels=dict(x="Discount rate",y="Cash-flow multiplier",color="NPV"))
        st.plotly_chart(chart_layout(fig,380),use_container_width=True)
        st.dataframe(df.style.format({"npv":"{:,.0f}","cash_flow_factor":"{:.0%}","discount_rate":"{:.1%}"}),use_container_width=True)

with tabs[3]:
    st.subheader("Quantitative forecasting studio")
    series=st.text_input("Historical observations (comma-separated)", "120,130,128,145,151,160,158,172")
    horizon=st.slider("Forecast horizon",1,12,4)
    if st.button("Build forecast"):
        try:
            vals=[float(x.strip()) for x in series.split(",")]
            fc=moving_average_forecast(vals,horizon,window=min(3,len(vals)))
            hist=pd.DataFrame({"Period":[f"Observed {i+1}" for i in range(len(vals))],"Value":vals,"Type":"Historical"})
            pred=pd.DataFrame({"Period":[f"Forecast {i+1}" for i in range(len(fc))],"Value":fc,"Type":"Forecast"})
            all_data=pd.concat([hist,pred],ignore_index=True)
            fig=px.line(all_data,x="Period",y="Value",color="Type",markers=True,color_discrete_map={"Historical":"#56b8ed","Forecast":"#18c6ae"},title="Historical series and baseline forecast")
            st.plotly_chart(chart_layout(fig,370),use_container_width=True)
            st.dataframe(pred,use_container_width=True)
            st.info("Baseline moving-average method only. Validate seasonality, structural breaks and out-of-sample error before operational use.")
        except Exception as exc: st.error(str(exc))

with tabs[4]:
    st.subheader("Capital allocation optimiser")
    budget=st.number_input("Available budget",value=25_000_000.0,key="opt_budget")
    projects_text=st.text_area("Projects: one per line as name,cost,benefit","Automation,10000000,18000000\nEnergy efficiency,6000000,9500000\nQuality upgrade,8000000,12000000\nTraining,3000000,4500000")
    if st.button("Optimise portfolio"):
        try:
            items=[]
            for line in projects_text.splitlines():
                if not line.strip(): continue
                name,cost,benefit=line.split(",")
                items.append({"name":name.strip(),"cost":float(cost),"benefit":float(benefit)})
            result=allocate_budget(items,budget)
            l,r=st.columns([1,1.3])
            l.metric("Selected benefit",money(result["total_benefit"]))
            l.metric("Budget utilised",money(result["total_cost"]))
            l.metric("Unallocated budget",money(budget-result["total_cost"]))
            chosen=pd.DataFrame(result["selected"])
            if not chosen.empty:
                fig=px.bar(chosen,x="name",y="benefit",color="benefit",color_continuous_scale="Tealgrn",title="Selected project benefits")
                r.plotly_chart(chart_layout(fig,330),use_container_width=True)
                st.dataframe(chosen,use_container_width=True)
            else: st.warning("No projects selected under the current budget.")
        except Exception as exc: st.error(f"Check each project line: {exc}")

with tabs[5]:
    st.markdown('<div class="qf-section"><span class="qf-pill">IMPACT INTELLIGENCE</span><span class="qf-pill">6 DIMENSIONS</span><h2 style="margin:10px 0 4px 0;">Impact Assessment Studio</h2><div style="color:#c4dce8;">Translate operational change into measurable financial, environmental, social and strategic outcomes.</div></div>',unsafe_allow_html=True)
    st.caption("Enter a baseline, reporting period and evidence source. Outputs are estimates until independently verified.")
    with st.expander("Measurement methodology & formulas",expanded=False):
        st.markdown('<div class="qf-formula"><b>Emissions avoided</b> = Energy reduction (kWh) × Emission factor (kg CO₂e/kWh)</div>',unsafe_allow_html=True)
        st.markdown('<div class="qf-formula"><b>Energy reduction (%)</b> = (Baseline energy − Project energy) ÷ Baseline energy × 100</div>',unsafe_allow_html=True)
        st.markdown('<div class="qf-formula"><b>Waste diversion (%)</b> = Waste avoided ÷ Baseline waste × 100</div>',unsafe_allow_html=True)
        st.markdown('<div class="qf-formula"><b>Simple payback</b> = Initial project CAPEX ÷ Annual operating savings</div>',unsafe_allow_html=True)
        st.markdown('<div class="qf-formula"><b>Monetised carbon benefit</b> = Emissions avoided (tonnes CO₂e) × Assumed carbon value per tonne</div>',unsafe_allow_html=True)
        st.caption("Do not add unlike units into a single impact score. Keep assumptions, boundaries, time periods and evidence traceable.")

    st.markdown("#### 01 / Project inputs")
    c1,c2,c3=st.columns(3)
    with c1:
        project_capex=st.number_input("Initial project CAPEX",min_value=0.0,value=20_000_000.0,step=500_000.0,key="imp_capex")
        jobs=st.number_input("Net jobs created",min_value=0,value=12,key="imp_jobs")
        training_hours=st.number_input("Employee training hours / year",min_value=0.0,value=240.0,key="imp_training")
    with c2:
        baseline_energy=st.number_input("Baseline annual energy (kWh)",min_value=0.0,value=100_000.0,key="imp_base_energy")
        energy=st.number_input("Annual energy reduction (kWh)",min_value=0.0,value=15_000.0,key="imp_energy")
        factor=st.number_input("Grid emission factor (kg CO₂e/kWh)",min_value=0.0,value=.45,format="%.4f",key="imp_factor")
    with c3:
        baseline_waste=st.number_input("Baseline annual waste (kg)",min_value=0.0,value=10_000.0,key="imp_base_waste")
        waste=st.number_input("Annual waste reduction (kg)",min_value=0.0,value=2_000.0,key="imp_waste")
        savings=st.number_input("Annual operating savings",min_value=0.0,value=2_500_000.0,step=100_000.0,key="imp_savings")

    st.markdown("#### 02 / Targets, valuation & evidence")
    t1,t2,t3,t4=st.columns(4)
    jobs_target=t1.number_input("Jobs target",min_value=1,value=15,key="imp_job_target")
    energy_target=t2.number_input("Energy reduction target (kWh)",min_value=1.0,value=20_000.0,key="imp_energy_target")
    waste_target=t3.number_input("Waste reduction target (kg)",min_value=1.0,value=2_500.0,key="imp_waste_target")
    savings_target=t4.number_input("Annual savings target",min_value=1.0,value=3_000_000.0,key="imp_savings_target")
    carbon_price=st.number_input("Optional carbon value per tonne CO₂e",min_value=0.0,value=0.0,step=100.0,key="imp_carbon_price",help="Set to zero unless a defensible internal or market carbon value is available.")
    evidence=st.text_area("Baseline, source, reporting period and verification status", "Illustrative assumptions only. Replace with metered energy data, waste records, HR records and finance-approved savings; reporting period: 12 months.",key="imp_evidence")

    if st.button("Generate impact assessment",type="primary",key="impact_generate"):
        try:
            if energy>baseline_energy: st.warning("Energy reduction exceeds baseline energy. Check units and baseline.")
            if waste>baseline_waste: st.warning("Waste reduction exceeds baseline waste. Check units and baseline.")
            impact=calculate_impact(jobs,energy,factor,waste,savings)
            avoided=impact["environmental"]["estimated_annual_emissions_avoided_kg_co2e"]
            energy_pct=(energy/baseline_energy*100) if baseline_energy else 0
            waste_pct=(waste/baseline_waste*100) if baseline_waste else 0
            payback=(project_capex/savings) if savings>0 else None
            carbon_value=(avoided/1000)*carbon_price
            annual_benefit=savings+carbon_value
            st.markdown("#### 03 / Executive impact indicators")
            m1,m2,m3,m4=st.columns(4)
            m1.metric("Annual emissions avoided",f"{avoided:,.0f} kg CO₂e")
            m2.metric("Energy reduction",f"{energy_pct:.1f}%")
            m3.metric("Waste reduction",f"{waste_pct:.1f}%")
            m4.metric("Simple payback",f"{payback:.1f} years" if payback is not None else "Not available")
            m5,m6,m7=st.columns(3)
            m5.metric("Net jobs created",f"{jobs:,}")
            m6.metric("Annual operating savings",money(savings))
            m7.metric("Annual benefit incl. carbon value",money(annual_benefit))

            st.markdown("#### 04 / Visual impact intelligence")
            left,right=st.columns([1.1,1])
            with left:
                attainment=[min(jobs/jobs_target*100,150),min(energy/energy_target*100,150),min(waste/waste_target*100,150),min(savings/savings_target*100,150)]
                radar=go.Figure()
                radar.add_trace(go.Scatterpolar(r=attainment+[attainment[0]],theta=["Jobs","Energy","Waste","Savings","Jobs"],fill="toself",name="Target attainment",line=dict(color="#18c6ae",width=3),fillcolor="rgba(24,198,174,.22)"))
                radar.add_trace(go.Scatterpolar(r=[100,100,100,100,100],theta=["Jobs","Energy","Waste","Savings","Jobs"],name="Target (100%)",line=dict(color="#f2b84b",dash="dash",width=2)))
                radar.update_layout(title="Target attainment radar (%)",polar=dict(radialaxis=dict(visible=True,range=[0,150],gridcolor="#35536a"),bgcolor="rgba(0,0,0,0)"))
                st.plotly_chart(chart_layout(radar,390),use_container_width=True)
            with right:
                # A donut only combines monetary values with the same currency/unit.
                pie_labels=["Operating savings"]
                pie_values=[savings]
                if carbon_value>0:
                    pie_labels.append("Indicative carbon value")
                    pie_values.append(carbon_value)
                donut=go.Figure(go.Pie(labels=pie_labels,values=pie_values,hole=.62,sort=False,
                    marker=dict(colors=["#18c6ae","#4aa9e8"],line=dict(color="#102235",width=3)),
                    textinfo="label+percent",hovertemplate="%{label}<br>"+currency+" %{value:,.0f}<extra></extra>"))
                donut.update_layout(title="Annual monetised benefit mix",annotations=[dict(text=f"{currency}<br>{annual_benefit:,.0f}",x=.5,y=.5,font_size=16,showarrow=False)])
                st.plotly_chart(chart_layout(donut,390),use_container_width=True)

            # Gauge for emissions reduction against a user-defined target.
            gauge=go.Figure(go.Indicator(mode="gauge+number+delta",value=energy_pct,
                title={"text":"Energy reduction vs baseline (%)"},delta={"reference":energy_target/baseline_energy*100 if baseline_energy else 0},
                gauge={"axis":{"range":[0,max(100,energy_pct*1.15,energy_target/baseline_energy*100 if baseline_energy else 100)],"tickcolor":"#dce9f2"},
                       "bar":{"color":"#18c6ae"},"bgcolor":"#12283b","bordercolor":"#35566d",
                       "steps":[{"range":[0,50],"color":"#263b50"},{"range":[50,80],"color":"#245b66"},{"range":[80,100],"color":"#1b756c"}],
                       "threshold":{"line":{"color":"#f2b84b","width":4},"thickness":.8,"value":energy_target/baseline_energy*100 if baseline_energy else 0}}))
            st.plotly_chart(chart_layout(gauge,280),use_container_width=True)

            st.markdown("#### 05 / Impact dimensions")
            dims=[
                ("Financial","Operating savings, CAPEX and payback"),
                ("Economic","Local procurement, productivity and value-chain effects — evidence required"),
                ("Environmental",f"{avoided:,.0f} kg CO₂e avoided; {waste:,.0f} kg waste reduction"),
                ("Social",f"{jobs:,} net jobs; {training_hours:,.0f} training hours"),
                ("Operational","Energy efficiency, waste intensity and process performance"),
                ("Strategic","Resilience, compliance, capability and alignment — qualitative evidence required")]
            cards=st.columns(3)
            for idx,(title,desc) in enumerate(dims):
                cards[idx%3].markdown(f'<div class="qf-card"><small>IMPACT DIMENSION {idx+1:02d}</small><strong style="font-size:1.05rem">{title}</strong><div style="color:#c6d9e5;margin-top:8px">{desc}</div></div>',unsafe_allow_html=True)
            st.markdown("#### 06 / Calculation record")
            st.latex(r"\text{CO}_2\text{e avoided (kg)}=\Delta E\;(\text{kWh})\times EF\;(\text{kg CO}_2\text{e/kWh})")
            st.latex(r"\text{Energy reduction (\%)}=\frac{E_{baseline}-E_{project}}{E_{baseline}}\times100")
            st.latex(r"\text{Simple payback (years)}=\frac{\text{Project CAPEX}}{\text{Annual operating savings}}")
            record=pd.DataFrame([
                ["Net jobs created",jobs,"jobs","User input"],["Training hours",training_hours,"hours/year","User input"],
                ["Energy reduction",energy,"kWh/year","User input"],["Energy reduction rate",energy_pct,"% of baseline","Calculated"],
                ["Emissions avoided",avoided,"kg CO₂e/year","Calculated from energy × factor"],
                ["Waste reduction",waste,"kg/year","User input"],["Waste reduction rate",waste_pct,"% of baseline","Calculated"],
                ["Operating savings",savings,currency+"/year","User input"],["Indicative carbon value",carbon_value,currency+"/year","Calculated; only if carbon price supplied"],
                ["Simple payback",payback if payback is not None else np.nan,"years","Calculated; excludes financing, tax and ramp-up"]
            ],columns=["Indicator","Value","Unit","Method / status"])
            st.dataframe(record,use_container_width=True,hide_index=True)
            st.download_button("Download impact assessment (CSV)",record.to_csv(index=False),file_name="quantforge_impact_assessment.csv",mime="text/csv")
            st.info("Evidence register: "+evidence)
            st.warning("Estimates are not independently verified. Carbon monetisation is illustrative unless supported by a defensible carbon price. Economic and strategic impacts require additional evidence; no composite impact score is calculated.")
        except Exception as exc:
            st.error(f"Unable to calculate impact assessment: {exc}")

with tabs[6]:
    st.subheader("Agentic decision workflow")
    st.caption("Six specialist analyses and a strategic synthesis use Groq when available. If a request fails, the complete workflow falls back to clearly labelled deterministic demo outputs.")
    question=st.text_area("Decision question","Should a manufacturing company invest PKR 20 million in a new production line?")
    context=st.text_area("Facts and assumptions","Initial investment: PKR 20 million. Forecast annual cash flows: PKR 6.5m, 7m, 7.5m, 8m, 8.5m. Discount rate: 15%.")
    if st.button("Run decision workflow"):
        with st.spinner("Running specialist analyses..."):
            result=run_workflow(question,context)
        st.session_state.qf_ai_mode = result["mode"]
        if result["mode"] == "live":
            st.success("LIVE AI MODE — Groq completed the specialist analyses and strategic synthesis.")
        else:
            st.warning("DEMO MODE — " + result.get("fallback_reason", "Live AI was unavailable.") +
                       " The workflow completed using deterministic prototype guidance.")
        formatted_summary = result["summary"].replace("\\n", "\n")
        st.markdown(formatted_summary)
        with st.expander("View specialist agent outputs"):
            st.json(result["agent_outputs"])
        st.download_button("Download workflow report",build_report(question,result),file_name="quantforge_decision_report.md",mime="text/markdown")

with tabs[7]:
    st.subheader("Reports, learning and development roadmap")
    st.markdown("#### Exportable analysis")
    st.write("Use the workflow tab to generate a structured Markdown decision report. PDF and Excel export are planned enhancements.")
    st.markdown("#### Development status")
    status=pd.DataFrame([
        ["Financial engines","NPV, IRR, CAPM, WACC, DCF","Prototype"],
        ["Risk","Monte Carlo NPV and sensitivity","Baseline"],
        ["Forecasting","Moving average","Baseline"],
        ["Optimisation","Single-period budget allocation","Baseline"],
        ["Impact","Initial social, environmental and financial indicators","Prototype"],
        ["Agents","Seven-role workflow scaffold","Not autonomous"],
        ["Deployment","Local Streamlit app","Local"],
        ["Production controls","Authentication, audit trail, model governance","Planned"]
    ],columns=["Module","Capability","Status"])
    st.dataframe(status,use_container_width=True,hide_index=True)
    st.markdown("#### Learning sequence")
    st.markdown("1. Time value of money, NPV and IRR  \n2. CAPM, WACC and DCF  \n3. Probability, distributions and Monte Carlo  \n4. Forecasting and backtesting  \n5. Optimisation and constraints  \n6. Impact measurement and evidence  \n7. LLM fundamentals and agent orchestration  \n8. Security, auditability and deployment")
    st.download_button("Download current module status (CSV)",status.to_csv(index=False),file_name="quantforge_module_status.csv",mime="text/csv")

st.markdown("---")
st.markdown('<div style="text-align:center;color:#8da7ba;font-size:.82rem;">QUANTFORGE AI • Engineering Financial Intelligence • © 2026 Afshan Ghulam Hussain • Prototype — outputs require human validation</div>',unsafe_allow_html=True)
