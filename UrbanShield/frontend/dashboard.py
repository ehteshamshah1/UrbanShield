"""UrbanShield — interactive Streamlit dashboard.
All city locations, hospitals, incidents and travel times are simulated academic data.
"""
from __future__ import annotations

import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

import streamlit as st
import pandas as pd
import plotly.graph_objects as go
import plotly.express as px

from backend.data import LOCATIONS, ROADS, HOSPITALS
from backend.main import build_system
from backend.structures.hash_table import HashTable
from backend.structures.bst import BinarySearchTree
from backend.structures.linked_list import SinglyLinkedList
from backend.algorithms.binary_search import binary_search
from backend.algorithms.complexity import benchmark_searches
from frontend.karachi_live_map import render_karachi_map

st.set_page_config(
    page_title="UrbanShield | Emergency Intelligence",
    page_icon="🛡️",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ------------------------------- Theme ------------------------------------
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700;800&family=Space+Grotesk:wght@500;600;700&display=swap');
:root { --bg:#0b1220; --panel:#111c2e; --panel2:#152238; --line:#24344c;
        --muted:#91a2b9; --text:#edf4ff; --teal:#2dd4bf; --blue:#60a5fa; }
html, body, [class*="css"] { font-family:'DM Sans',sans-serif; }
.stApp { background: radial-gradient(ellipse at 70% 0%, #152a42 0%, #0b1220 45%); color:var(--text); }
.block-container { padding-top:1.6rem; padding-bottom:2.5rem; max-width:1500px; }
h1,h2,h3 { font-family:'Space Grotesk',sans-serif; letter-spacing:-.03em; color:#f4f8ff; }
h1 { font-size:2.2rem!important; }
[data-testid="stSidebar"] { background:#0a1424; border-right:1px solid #24344c; }
[data-testid="stSidebar"] * { color:#dce8f8; }
div[data-testid="stMetric"] { background:linear-gradient(145deg,#14243a,#101b2c); border:1px solid #263951;
 border-radius:15px; padding:17px 18px; }
div[data-testid="stMetricLabel"] { color:#91a2b9; }
div[data-testid="stMetricValue"] { color:#f3f8ff; font-family:'Space Grotesk'; }
div.stButton > button, div.stFormSubmitButton > button { background:linear-gradient(90deg,#0f9f91,#0b827d);
 color:white; border:0; border-radius:10px; font-weight:700; min-height:2.7rem; }
div.stButton > button:hover { background:#14b8a6; color:white; border:0; }
div[data-testid="stTabs"] button { border-radius:9px; }
.eyebrow { color:#2dd4bf; font-size:.73rem; letter-spacing:.16em; font-weight:800; text-transform:uppercase; }
.hero { background:linear-gradient(110deg,rgba(20,43,66,.95),rgba(15,31,51,.72));
 border:1px solid #2a405b; border-radius:20px; padding:25px 28px; margin-bottom:18px; }
.hero p { color:#a9bad0; margin-bottom:0; }
.pill { display:inline-block; border:1px solid #285a60; color:#6ee7d8; background:#103239;
 border-radius:30px; padding:4px 10px; font-size:.75rem; font-weight:700; }
.small-muted { color:#91a2b9; font-size:.85rem; }
.section-card { background:#111c2e; border:1px solid #263951; border-radius:16px; padding:17px 19px; }
div[data-testid="stDataFrame"] { border:1px solid #263951; border-radius:12px; overflow:hidden; }
hr { border-color:#24344c; }

/* ---------------- Premium command-center refinements ---------------- */
.stApp {
  background:
    radial-gradient(900px 480px at 88% -8%, rgba(20,184,166,.14), transparent 62%),
    radial-gradient(700px 420px at 0% 18%, rgba(59,130,246,.10), transparent 58%),
    linear-gradient(135deg,#080f1b 0%,#0b1422 48%,#0a1220 100%);
}
.block-container { max-width: 1580px; padding-left: 2.2rem; padding-right: 2.2rem; }
[data-testid="stSidebar"] {
  background: linear-gradient(180deg,#091321 0%,#0d1b2c 100%);
  border-right: 1px solid rgba(99,142,180,.20);
}
[data-testid="stSidebar"] [data-testid="stRadio"] > label {
  color:#6ee7d8; font-size:.70rem; font-weight:800; letter-spacing:.15em;
}
[data-testid="stSidebar"] [role="radiogroup"] label {
  border:1px solid transparent; border-radius:11px; padding:.55rem .7rem;
  transition:all .18s ease; margin:.12rem 0;
}
[data-testid="stSidebar"] [role="radiogroup"] label:hover {
  background:rgba(45,212,191,.08); border-color:rgba(45,212,191,.18);
}
[data-testid="stSidebar"] [role="radiogroup"] label:has(input:checked) {
  background:linear-gradient(100deg,rgba(20,184,166,.20),rgba(59,130,246,.10));
  border-color:rgba(45,212,191,.35);
}
div[data-testid="stMetric"] {
  position:relative; overflow:hidden;
  background:linear-gradient(145deg,rgba(21,39,61,.96),rgba(12,26,43,.96));
  border:1px solid rgba(94,135,174,.25); border-radius:18px;
  padding:20px 20px 18px; box-shadow:0 12px 28px rgba(0,0,0,.16);
  transition:transform .18s ease,border-color .18s ease;
}
div[data-testid="stMetric"]:hover { transform:translateY(-2px); border-color:rgba(45,212,191,.48); }
div[data-testid="stMetric"]::after {
  content:""; position:absolute; right:-28px; top:-38px; width:100px; height:100px;
  border-radius:50%; background:rgba(45,212,191,.07); filter:blur(2px);
}
div[data-testid="stMetricLabel"] p { color:#9fb2c9!important; font-weight:600; }
div[data-testid="stMetricValue"] { font-size:2rem; letter-spacing:-.04em; }
div.stButton > button, div.stFormSubmitButton > button {
  background:linear-gradient(105deg,#0f9f91,#087e87 58%,#1769a6);
  box-shadow:0 7px 18px rgba(8,145,140,.18);
  transition:all .18s ease;
}
div.stButton > button:hover, div.stFormSubmitButton > button:hover {
  transform:translateY(-1px); box-shadow:0 10px 24px rgba(20,184,166,.25);
}
.stTextInput input, .stTextArea textarea, .stNumberInput input,
.stSelectbox [data-baseweb="select"] > div, .stMultiSelect [data-baseweb="select"] > div {
  background:#0d1b2c!important; border-color:#2a4059!important; border-radius:11px!important;
}
[data-testid="stTabs"] [role="tab"] {
  background:rgba(18,34,54,.72); border:1px solid rgba(94,135,174,.16);
  border-radius:10px 10px 0 0; padding:.55rem 1rem;
}
[data-testid="stTabs"] [aria-selected="true"] {
  background:rgba(20,184,166,.13)!important; border-color:rgba(45,212,191,.35)!important;
}
[data-testid="stExpander"] {
  background:rgba(15,29,47,.68); border:1px solid rgba(94,135,174,.22);
  border-radius:14px; overflow:hidden;
}
[data-testid="stDataFrame"], [data-testid="stTable"] {
  border:1px solid rgba(94,135,174,.25); border-radius:14px; overflow:hidden;
  box-shadow:0 8px 24px rgba(0,0,0,.12);
}
div[data-testid="stAlert"] { border-radius:13px; }
.hero {
  position:relative; overflow:hidden;
  background:linear-gradient(112deg,rgba(18,48,70,.96),rgba(14,31,52,.86) 58%,rgba(10,49,56,.72));
  border:1px solid rgba(67,190,180,.27); border-radius:22px;
  padding:28px 30px; box-shadow:0 18px 45px rgba(0,0,0,.16);
}
.hero::after {
  content:""; position:absolute; right:-65px; top:-105px; width:260px; height:260px;
  border:1px solid rgba(110,231,216,.15); border-radius:50%;
  box-shadow:0 0 0 25px rgba(110,231,216,.025),0 0 0 55px rgba(110,231,216,.02);
  pointer-events:none;
}
.section-card {
  background:linear-gradient(145deg,rgba(21,39,61,.96),rgba(13,27,44,.96));
  border:1px solid rgba(94,135,174,.24); border-radius:16px;
  padding:18px 20px; box-shadow:0 10px 24px rgba(0,0,0,.13);
}
.eyebrow { color:#5eead4; }
.pill { box-shadow:inset 0 0 12px rgba(45,212,191,.06); }
.small-muted { color:#9aacc2; }
hr { border-color:rgba(94,135,174,.22); }
.command-topbar {
  display:flex; align-items:center; justify-content:space-between; gap:14px;
  padding:11px 15px; margin:0 0 22px; border-radius:13px;
  background:rgba(12,26,43,.78); border:1px solid rgba(94,135,174,.22);
  color:#a9bad0; font-size:.78rem; letter-spacing:.04em;
}
.command-topbar .brand { color:#eaf4ff; font-weight:800; letter-spacing:.08em; }
.command-topbar .live { color:#6ee7d8; font-weight:800; }
@media (max-width: 700px) {
  .block-container { padding-left:1rem; padding-right:1rem; padding-top:1rem; }
  .hero { padding:20px; }
  .command-topbar { align-items:flex-start; flex-direction:column; }
  h1 { font-size:1.75rem!important; }
}


/* Final polish: typography, surfaces, navigation and responsive spacing */
.stApp, [data-testid="stAppViewContainer"] { color:#e8f0fb; }
[data-testid="stHeader"] { background:rgba(8,15,27,.72); }
[data-testid="stSidebar"] .stMarkdown h2 { font-size:1.55rem; letter-spacing:-.04em; }
[data-testid="stSidebar"] [data-testid="stCaptionContainer"] p { color:#91a7bf; }
[data-testid="stSidebar"] [role="radiogroup"] label p { font-weight:650; }
[data-testid="stSidebar"] [role="radiogroup"] label:has(input:checked) p { color:#75f0df!important; }
.stMarkdown p, .stCaption { line-height:1.65; }
h2 { margin-top:1.25rem!important; }
h3 { color:#dce9f8!important; }
[data-testid="stPlotlyChart"] { background:linear-gradient(145deg,rgba(17,31,49,.45),rgba(10,22,37,.25)); border:1px solid rgba(94,135,174,.15); border-radius:16px; padding:7px; }
[data-testid="stDataFrame"] { background:rgba(13,27,44,.55); }
[data-testid="stForm"] { background:linear-gradient(145deg,rgba(19,37,58,.72),rgba(12,25,41,.72)); border:1px solid rgba(94,135,174,.23); border-radius:17px; padding:18px; }
[data-testid="stMetricDelta"] { font-weight:700; }
[data-testid="stSelectbox"] label, [data-testid="stTextInput"] label,
[data-testid="stNumberInput"] label, [data-testid="stTextArea"] label { color:#b8c9dc; font-weight:650; }
.command-masthead {
  position:relative; overflow:hidden; display:flex; align-items:center; justify-content:space-between;
  gap:18px; padding:22px 25px; margin:3px 0 20px; border-radius:20px;
  background:linear-gradient(110deg,rgba(18,43,66,.97),rgba(13,29,49,.94) 62%,rgba(10,48,54,.86));
  border:1px solid rgba(75,190,180,.26); box-shadow:0 15px 38px rgba(0,0,0,.14);
}
.command-masthead:after { content:""; position:absolute; width:220px; height:220px; right:-72px; top:-115px;
  border:1px solid rgba(110,231,216,.17); border-radius:50%;
  box-shadow:0 0 0 22px rgba(110,231,216,.025),0 0 0 48px rgba(110,231,216,.018); }
.command-masthead h1 { margin:5px 0 4px!important; font-size:2rem!important; }
.command-masthead p { color:#a9bad0; margin:0; }
.command-masthead .eyebrow { margin:0; }
.command-masthead .masthead-status { z-index:1; white-space:nowrap; border:1px solid rgba(45,212,191,.27);
  background:rgba(9,35,42,.55); color:#77eadc; border-radius:999px; padding:8px 12px;
  font-size:.72rem; font-weight:800; letter-spacing:.06em; }
@media (max-width:700px) {
  .command-masthead { align-items:flex-start; flex-direction:column; padding:19px; }
  .command-masthead h1 { font-size:1.65rem!important; }
  .command-masthead .masthead-status { white-space:normal; }
}


/* Guided application workspace */
.block-container{max-width:1460px;padding-top:1.15rem}
[data-testid="stSidebar"]{min-width:255px}
[data-testid="stSidebar"] [data-testid="stRadio"] label{padding:.62rem .78rem!important}
[data-testid="stSidebar"] [data-testid="stRadio"] label:has(input:checked){background:rgba(20,184,166,.14)!important;border-left:3px solid #2dd4bf!important}
.app-brand{display:flex;align-items:center;gap:11px;padding:8px 2px 15px}
.app-brand-mark{display:grid;place-items:center;width:42px;height:42px;border-radius:13px;color:#71f0df;font-size:1.35rem;background:#153c4b;border:1px solid rgba(94,234,212,.25)}
.app-brand-name{color:#f1f7ff;font-size:1.12rem;font-weight:800}
.app-brand-sub{color:#91a7bf;font-size:.72rem}
.workflow-grid{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:13px;margin:13px 0 22px}
.workflow-card{min-height:140px;border:1px solid rgba(94,135,174,.24);border-radius:16px;padding:17px;background:linear-gradient(145deg,#14273c,#0c1a2b)}
.workflow-card .step{color:#5eead4;font-size:.69rem;font-weight:800;letter-spacing:.13em}
.workflow-card h3{font-size:1.03rem!important;margin:.55rem 0 .35rem!important}
.workflow-card p{color:#9fb2c9;font-size:.84rem;line-height:1.5;margin:0}
.purpose-strip{padding:13px 16px;border-radius:13px;margin:10px 0 17px;background:rgba(20,184,166,.07);border:1px solid rgba(45,212,191,.18);color:#b8cbdc}
.purpose-strip b{color:#75eadc}
.page-intro{color:#a9bad0;font-size:.94rem;margin:-8px 0 18px;max-width:900px}
@media(max-width:850px){.workflow-grid{grid-template-columns:1fr}}


/* UrbanShield application redesign — clear hierarchy, quieter surfaces, strong actions */
:root{--app-bg:#f3f6fa;--app-ink:#17263b;--app-muted:#63748a;--app-line:#dce4ed;--app-blue:#145b8f;--app-red:#c43c4b}
.stApp{background:#f3f6fa!important;color:#17263b!important}
[data-testid="stAppViewContainer"]{background:#f3f6fa!important}
[data-testid="stHeader"]{background:rgba(243,246,250,.94)!important}
.block-container{max-width:1540px!important;padding:1.1rem 2rem 2.4rem!important}
h1,h2,h3,h4,.stMarkdown{color:#17263b}
h1{font-size:2rem!important;font-weight:750!important;letter-spacing:-.04em!important}
h2{font-size:1.35rem!important;font-weight:750!important}
h3{font-size:1.03rem!important;font-weight:750!important}
p{color:#52647a}
[data-testid="stSidebar"]{background:#10243a!important;border-right:1px solid #203c57!important}
[data-testid="stSidebar"] *{color:#e6eef7}
[data-testid="stSidebar"] [data-testid="stCaptionContainer"] p{color:#9db1c7!important}
[data-testid="stSidebar"] [data-testid="stRadio"]>label{color:#8fb6d4!important;font-size:.68rem!important;letter-spacing:.13em!important}
[data-testid="stSidebar"] [role="radiogroup"] label{padding:.66rem .8rem!important;margin:.18rem 0!important;border-radius:10px!important;border:1px solid transparent!important}
[data-testid="stSidebar"] [role="radiogroup"] label:has(input:checked){background:#1b3b57!important;border:1px solid #315d7c!important;border-left:3px solid #45c4b4!important}
[data-testid="stSidebar"] [role="radiogroup"] label p{color:#dce8f4!important;font-weight:650!important}
[data-testid="stSidebar"] [role="radiogroup"] label:has(input:checked) p{color:#fff!important}
.app-brand{padding:12px 4px 18px!important}
.app-brand-mark{background:#174b59!important;color:#74e2d4!important}
.app-brand-name{font-size:1.18rem!important}
.command-topbar{background:#fff!important;border:1px solid #dce4ed!important;border-radius:12px!important;color:#66768a!important;box-shadow:0 2px 8px rgba(20,40,60,.035)!important}
.command-topbar .brand{color:#1c344d!important}
.command-topbar .live{color:#087f70!important}
.command-masthead,.hero{background:#fff!important;border:1px solid #dce4ed!important;border-radius:16px!important;box-shadow:0 4px 18px rgba(24,48,72,.045)!important;padding:22px 25px!important}
.command-masthead:after,.hero:after{display:none!important}
.command-masthead h1{color:#17263b!important;font-size:1.9rem!important}
.command-masthead p,.hero p{color:#66768a!important}
.command-masthead .eyebrow,.eyebrow{color:#087f70!important}
.command-masthead .masthead-status{background:#e8f6f3!important;color:#087f70!important;border:1px solid #bde5dc!important}
.pill{background:#e8f6f3!important;color:#087f70!important;border:1px solid #bde5dc!important;box-shadow:none!important}
.page-intro{color:#63748a!important;margin:0 0 18px!important}
.purpose-strip{background:#edf6fa!important;border:1px solid #d5e8f0!important;color:#42586c!important}
.purpose-strip b{color:#145b8f!important}
.workflow-grid{gap:14px!important}
.workflow-card,.section-card{background:#fff!important;border:1px solid #dce4ed!important;border-radius:14px!important;box-shadow:0 3px 12px rgba(24,48,72,.035)!important}
.workflow-card{min-height:132px!important}
.workflow-card .step{color:#087f70!important}
.workflow-card h3{color:#1c344d!important}
.workflow-card p{color:#63748a!important}
div[data-testid="stMetric"]{background:#fff!important;border:1px solid #dce4ed!important;border-radius:13px!important;box-shadow:0 3px 12px rgba(24,48,72,.035)!important;padding:15px 17px!important}
div[data-testid="stMetric"]:hover{transform:none!important;border-color:#b9d6df!important}
div[data-testid="stMetricLabel"] p{color:#63748a!important}
div[data-testid="stMetricValue"]{color:#17263b!important;font-size:1.75rem!important}
div[data-testid="stMetricDelta"]{color:#087f70!important}
.stButton>button,.stFormSubmitButton>button{background:#145b8f!important;color:#fff!important;border:1px solid #145b8f!important;border-radius:9px!important;min-height:2.65rem!important;font-weight:700!important;box-shadow:0 2px 5px rgba(20,91,143,.12)!important}
.stButton>button:hover,.stFormSubmitButton>button:hover{background:#0f486f!important;border-color:#0f486f!important;transform:translateY(-1px)!important}
.stButton>button:focus,.stFormSubmitButton>button:focus{outline:3px solid rgba(20,91,143,.2)!important}
.stTextInput input,.stTextArea textarea,.stNumberInput input,.stSelectbox [data-baseweb="select"]>div,.stMultiSelect [data-baseweb="select"]>div{background:#fff!important;color:#17263b!important;border:1px solid #cbd7e3!important;border-radius:9px!important}
[data-testid="stTabs"] [role="tab"]{background:#eaf0f5!important;color:#52647a!important;border:1px solid #dce4ed!important;border-radius:8px 8px 0 0!important}
[data-testid="stTabs"] [aria-selected="true"]{background:#fff!important;color:#145b8f!important;border-color:#cbd7e3!important}
[data-testid="stExpander"]{background:#fff!important;border:1px solid #dce4ed!important;border-radius:12px!important}
[data-testid="stDataFrame"],[data-testid="stTable"]{background:#fff!important;border:1px solid #dce4ed!important;border-radius:12px!important;box-shadow:none!important}
[data-testid="stPlotlyChart"]{background:#fff!important;border:1px solid #e1e8ef!important;border-radius:12px!important}
[data-testid="stForm"]{background:#fff!important;border:1px solid #dce4ed!important;border-radius:14px!important}
[data-testid="stAlert"]{border-radius:10px!important}
hr{border-color:#dce4ed!important}
.small-muted{color:#8ea1b5!important}
@media(max-width:700px){.block-container{padding:1rem!important}.command-topbar{gap:7px!important}.command-masthead{padding:18px!important}}
</style>
""", unsafe_allow_html=True)

# --------------------------- Existing DSA core -----------------------------
@st.cache_resource
def get_graph():
    return build_system()

graph = get_graph()
bst = BinarySearchTree()
for hospital in HOSPITALS:
    bst.insert(hospital["id"], hospital)

if "incident_table" not in st.session_state:
    st.session_state.incident_table = HashTable()
if "incident_history" not in st.session_state:
    st.session_state.incident_history = SinglyLinkedList()
if "incident_counter" not in st.session_state:
    st.session_state.incident_counter = 100
if "route_result" not in st.session_state:
    st.session_state.route_result = None

def navigate_to(target):
    st.session_state["main_navigation"] = target

def get_incidents():
    return st.session_state.incident_history.to_list()

def add_incident(location, kind, severity, details):
    st.session_state.incident_counter += 1
    incident_id = f"US-{st.session_state.incident_counter}"
    record = {
        "id": incident_id, "location": location, "type": kind,
        "severity": severity, "details": details or "No additional details",
        "status": "Open",
    }
    st.session_state.incident_table.insert(incident_id, record)
    st.session_state.incident_history.append(record)
    return incident_id

def severity_color(level):
    return {"Critical":"#fb7185", "High":"#f97316", "Medium":"#fbbf24", "Low":"#34d399"}.get(level, "#60a5fa")

def make_network(path=None):
    # Abstract schematic positions for the simulated network, not geographic coordinates.
    pos = {
        "Saddar":(0.1,0.56), "Clifton":(0.0,0.15), "DHA":(0.28,0.02),
        "PECHS":(0.43,0.57), "Gulshan":(0.68,0.72),
        "Gulistan-e-Johar":(0.91,0.53), "North Nazimabad":(0.35,0.94),
        "Liaquatabad":(0.62,0.94), "Korangi":(0.40,0.25), "Malir":(0.88,0.12),
    }
    route_edges = set()
    if path and len(path)>1:
        route_edges = {frozenset((path[i],path[i+1])) for i in range(len(path)-1)}
    ex, ey, ec, ew, et = [], [], [], [], []
    for a,b,w in ROADS:
        x0,y0=pos[a]; x1,y1=pos[b]
        active=frozenset((a,b)) in route_edges
        ex += [x0,x1,None]; ey += [y0,y1,None]
        ec.append("#2dd4bf" if active else "#344963")
        ew.append(4 if active else 1.5)
        et.append(f"{a} ↔ {b}: {w} min")
    # Individual edge traces keep route edges highlighted.
    fig=go.Figure()
    for a,b,w in ROADS:
        x0,y0=pos[a]; x1,y1=pos[b]
        active=frozenset((a,b)) in route_edges
        fig.add_trace(go.Scatter(x=[x0,x1],y=[y0,y1],mode="lines",
            line=dict(color="#2dd4bf" if active else "#344963",width=4 if active else 1.6),
            hovertemplate=f"{a} ↔ {b}<br>Illustrative travel time: {w} min<extra></extra>",
            showlegend=False))
    xs=[pos[n][0] for n in LOCATIONS]; ys=[pos[n][1] for n in LOCATIONS]
    fig.add_trace(go.Scatter(x=xs,y=ys,mode="markers+text",
        text=LOCATIONS,textposition="top center",textfont=dict(color="#dce8f8",size=10),
        marker=dict(size=17,color="#1b9b91",line=dict(color="#8ff5e8",width=1.5)),
        hovertemplate="%{text}<extra>City node</extra>",showlegend=False))
    fig.update_layout(height=440,margin=dict(l=10,r=10,t=10,b=10),
        paper_bgcolor="rgba(0,0,0,0)",plot_bgcolor="rgba(0,0,0,0)",
        xaxis=dict(visible=False,range=[-0.12,1.08]),yaxis=dict(visible=False,range=[-0.08,1.08],scaleanchor="x"),
        font=dict(color="#dce8f8"),hoverlabel=dict(bgcolor="#14243a",font_color="white"))
    return fig

# ------------------------------ Sidebar -----------------------------------
with st.sidebar:
    st.markdown("""
    <div class="app-brand"><div class="app-brand-mark">⬡</div>
    <div><div class="app-brand-name">UrbanShield</div><div class="app-brand-sub">CITY RESPONSE WORKSPACE</div></div></div>
    """,unsafe_allow_html=True)
    st.caption("A guided workspace for exploring urban response operations.")
    st.divider()
    page=st.radio("WORKSPACE",[
        "Overview","Karachi Live Map","City Network & Routes","Incident Command","Hospital Directory","DSA Lab"
    ],format_func=lambda x: {
        "Overview":"⌂  Operations Home",
        "Karachi Live Map":"◎  Karachi Live Map",
        "City Network & Routes":"⌁  Route Network",
        "Incident Command":"＋  Incident Desk",
        "Hospital Directory":"✚  Facility Directory",
        "DSA Lab":"⌘  DSA Workbench",
    }[x],key="main_navigation",label_visibility="visible")
    st.divider()
    st.markdown("<span class='pill'>● SIMULATION MODE</span>",unsafe_allow_html=True)
    st.markdown("<p class='small-muted'>OpenStreetMap city basemap · OSM facility data · OSRM routing demo<br>Not for real emergency dispatch.</p>",unsafe_allow_html=True)

# ------------------------------- Header -----------------------------------
st.markdown("""
<div class="command-topbar">
  <span class="brand">🛡️ URBANSHIELD <span style="color:#5eead4">/</span> OPERATIONS</span>
  <span>ACADEMIC DEMONSTRATION NETWORK</span>
  <span class="live">● SYSTEM ONLINE · SIMULATION</span>
</div>
""", unsafe_allow_html=True)
page_descriptions = {
    "Overview": "Command overview · City network intelligence and response snapshot",
    "Karachi Live Map": "Real Karachi basemap · OpenStreetMap facilities · OSRM road routing",
    "City Network & Routes": "Graph intelligence · BFS, DFS and shortest illustrative travel-time routes",
    "Incident Command": "Incident operations · Register, search and inspect simulated records",
    "Hospital Directory": "Hospital index · Binary Search Tree and Binary Search demonstrations",
    "DSA Lab": "Algorithm explorer · Data structures, traversal and complexity",
}
st.markdown(f"""
<div class="command-masthead">
  <div>
    <div class="eyebrow">INTELLIGENT URBAN EMERGENCY & DISASTER RESPONSE</div>
    <h1>{page}</h1>
    <p>{page_descriptions[page]}</p>
  </div>
  <div class="masthead-status">● SIMULATION ENVIRONMENT</div>
</div>
""", unsafe_allow_html=True)

incidents=get_incidents()
critical=sum(1 for x in incidents if x["severity"]=="Critical")
open_count=sum(1 for x in incidents if x["status"]=="Open")

if page=="Overview":
    st.markdown("""
    <div class="hero">
      <span class="pill">OPERATIONS WORKSPACE</span>
      <h2 style="margin:12px 0 5px">Good evening. Your city response workspace is ready.</h2>
      <p>One place to inspect Karachi, register a simulated incident, review facilities and test response routes.</p>
    </div>
    """,unsafe_allow_html=True)
    st.markdown("<div class='purpose-strip'><b>Operational flow</b> &nbsp; 1. Locate the event &nbsp; → &nbsp; 2. Record the incident &nbsp; → &nbsp; 3. Review facilities &nbsp; → &nbsp; 4. Analyze a route. <br><span class='small-muted'>This is an academic simulation; it does not contact emergency services or dispatch responders.</span></div>",unsafe_allow_html=True)

    st.subheader("Operations at a glance")
    c1,c2,c3,c4=st.columns(4)
    c1.metric("Open incidents",open_count,"Current session")
    c2.metric("Critical incidents",critical,"Requires review" if critical else "None recorded")
    c3.metric("Mapped road nodes",len(LOCATIONS),"Illustrative graph")
    c4.metric("Registered incidents",len(incidents),"Session records")

    st.subheader("Choose an operation")
    st.caption("Each workspace has one clear job. Select a task to open its working screen.")
    cards=st.columns(3)
    with cards[0]:
        st.markdown("<div class='workflow-card'><div class='step'>01 / CITY INTELLIGENCE</div><h3>Explore Karachi</h3><p>Open the real basemap, inspect community-mapped facilities and estimate a road route.</p></div>",unsafe_allow_html=True)
        st.button("Open Karachi map  →",key="home_open_map",use_container_width=True,on_click=navigate_to,args=("Karachi Live Map",))
    with cards[1]:
        st.markdown("<div class='workflow-card'><div class='step'>02 / INCIDENT MANAGEMENT</div><h3>Incident desk</h3><p>Create a demo incident, search its ID and review the session incident register.</p></div>",unsafe_allow_html=True)
        st.button("Open incident desk  →",key="home_open_incidents",use_container_width=True,on_click=navigate_to,args=("Incident Command",))
    with cards[2]:
        st.markdown("<div class='workflow-card'><div class='step'>03 / ROUTE ANALYSIS</div><h3>Route network</h3><p>Compare connected areas and run Dijkstra on the sample road graph.</p></div>",unsafe_allow_html=True)
        st.button("Open route analysis  →",key="home_open_routes",use_container_width=True,on_click=navigate_to,args=("City Network & Routes",))

    left,right=st.columns([1.35,1])
    with left:
        st.subheader("City connectivity")
        st.plotly_chart(make_network(),use_container_width=True,config={"displayModeBar":False})
        st.caption("Schematic graph for DSA demonstration. Lines and travel weights are not live road conditions.")
    with right:
        st.subheader("Incident register")
        if incidents:
            df=pd.DataFrame(incidents)
            st.dataframe(df[["id","type","location","severity","status"]].tail(8),hide_index=True,use_container_width=True)
            counts=df["severity"].value_counts().rename_axis("Severity").reset_index(name="Incidents")
            pie=px.pie(counts,names="Severity",values="Incidents",hole=.68,color="Severity",
                color_discrete_map={k:severity_color(k) for k in ["Critical","High","Medium","Low"]})
            pie.update_layout(height=250,margin=dict(t=10,b=10,l=5,r=5),paper_bgcolor="rgba(0,0,0,0)",
                font_color="#52647a",legend=dict(orientation="h",y=-.15))
            st.plotly_chart(pie,use_container_width=True)
        else:
            st.info("No incident has been registered in this session.")
            st.button("Create the first incident  →",key="home_first_incident",use_container_width=True,
                      on_click=navigate_to,args=("Incident Command",))
    st.subheader("Engineering workbench")
    a,b,c=st.columns(3)
    a.markdown("**Graph algorithms**  \nBFS · DFS · Dijkstra")
    b.markdown("**Incident indexing**  \nCustom Hash Table · Separate chaining")
    c.markdown("**Record structures**  \nLinked List · BST · Binary Search")

elif page=="Karachi Live Map":
    st.markdown("<p class='page-intro'>Purpose: explore Karachi geographically and inspect community-mapped public-safety and medical facilities. Use the route planner for a road-network estimate between two coordinates.</p>",unsafe_allow_html=True)
    render_karachi_map()

elif page=="City Network & Routes":
    st.markdown("<p class='page-intro'>Purpose: understand how a graph represents connected city areas, then use Dijkstra to calculate the lowest-weight path in the sample network. All edge weights are illustrative minutes.</p>",unsafe_allow_html=True)
    st.markdown("#### Route analysis")
    l,r=st.columns([1.5,1])
    with l:
        start=st.selectbox("Origin",LOCATIONS,index=0,key="route_origin")
    with r:
        destination=st.selectbox("Destination",LOCATIONS,index=5,key="route_destination")
    if st.button("Calculate shortest-time route",use_container_width=False,key="calculate_graph_route"):
        distance,path=graph.dijkstra(start,destination)
        st.session_state.route_result={"distance":distance,"path":path,"start":start,"end":destination}\n        st.toast("Shortest path calculated.", icon="🧭")
    result=st.session_state.route_result
    route=result["path"] if result and result["start"]==start and result["end"]==destination else None
    if result and route:
        m1,m2=st.columns(2)
        m1.metric("Illustrative travel time",f"{result['distance']} min")
        m2.metric("Stops in route",len(route))
        st.success("  →  ".join(route))
    st.plotly_chart(make_network(route),use_container_width=True,config={"displayModeBar":False})
    st.caption("Highlighted links show the Dijkstra route. Edge weights are illustrative minutes, not live traffic estimates.")
    with st.expander("Explore graph traversal"):
        x,y=st.columns(2)
        traversal_start=st.selectbox("Traversal start node",LOCATIONS,key="traversal_start")
        x.markdown("**Breadth-First Search (BFS)**")
        x.code(" → ".join(graph.bfs(traversal_start)))
        y.markdown("**Depth-First Search (DFS)**")
        y.code(" → ".join(graph.dfs(traversal_start)))
    with st.expander("Road adjacency list"):
        st.json(graph.adjacency)

elif page=="Incident Command":
    st.markdown("<p class='page-intro'>Purpose: create and search sample emergency records. Each new record is indexed in the custom Hash Table and appended to the Linked List history. Data lasts for this app session only.</p>",unsafe_allow_html=True)
    st.markdown("#### Incident operations")
    form_col,info_col=st.columns([1,1])
    with form_col:
        with st.form("new_incident",clear_on_submit=True):
            st.subheader("＋ Register incident")
            loc=st.selectbox("Location",LOCATIONS)
            kind=st.selectbox("Incident category",["Road accident","Fire","Flood","Medical emergency","Infrastructure","Other"])
            severity=st.select_slider("Severity",options=["Low","Medium","High","Critical"],value="Medium")
            details=st.text_area("Incident notes",placeholder="Brief description (optional)",height=90)
            submit=st.form_submit_button("Create incident record",use_container_width=True)
        if submit:
            new_id=add_incident(loc,kind,severity,details)
            st.success(f"Incident {new_id} created and indexed.")
    with info_col:
        st.subheader("Data structure monitor")
        st.metric("Hash Table load factor",f"{st.session_state.incident_table.load_factor():.2f}")
        st.metric("Linked List nodes",len(st.session_state.incident_history))
        st.caption("Hash Table supports key-based lookup; Linked List preserves the order in which incidents were appended.")
        query=st.text_input("Search incident ID",placeholder="US-101")
        if st.button("Search Hash Table",use_container_width=True,key="search_incident_hash"):
            found=st.session_state.incident_table.get(query.strip().upper())
            if found: st.success("Record found"); st.json(found)
            else: st.warning("No matching incident ID.")
    st.divider()
    st.subheader("Incident history")
    if incidents:
        df=pd.DataFrame(incidents)
        st.dataframe(df[["id","location","type","severity","status","details"]],hide_index=True,use_container_width=True)
        st.caption("Records shown above are traversed from the custom Singly Linked List.")
        with st.expander("Visualize linked-list chain"):
            chain="HEAD"
            for record in incidents:
                chain+=f"  →  [{record['id']}]"
            chain+="  →  NULL"
            st.code(chain)
    else:
        st.info("No incidents recorded in this browser session.")

elif page=="Hospital Directory":
    st.markdown("<p class='page-intro'>Purpose: browse the project's sample facility dataset and test two search techniques: Binary Search Tree lookup and Binary Search over sorted IDs. This is not a verified live hospital directory.</p>",unsafe_allow_html=True)
    st.markdown("#### Facility records")
    hdf=pd.DataFrame(HOSPITALS)
    st.dataframe(hdf.rename(columns={"id":"Hospital ID","name":"Hospital","location":"Area","type":"Category"}),
                 hide_index=True,use_container_width=True)
    left,right=st.columns(2)
    with left:
        st.subheader("BST lookup")
        bst_id=st.number_input("Hospital ID to find with BST",min_value=1,step=1,value=101,key="bst_lookup")
        if st.button("Search BST",key="search_hospital_bst"):
            found=bst.search(int(bst_id))
            if found: st.success(f"Found: {found['name']} · {found['location']}"); st.json(found)
            else: st.warning("Hospital ID not found.")
        st.caption("BST search follows left/right key comparisons.")
    with right:
        st.subheader("Binary Search")
        sorted_ids=sorted(h["id"] for h in HOSPITALS)
        bs_id=st.number_input("Hospital ID to find with Binary Search",min_value=1,step=1,value=109,key="bs_lookup")
        if st.button("Search sorted IDs",key="search_hospital_binary"):
            idx=binary_search(sorted_ids,int(bs_id))
            if idx!=-1: st.success(f"Found at sorted array index {idx}.")
            else: st.warning("Hospital ID not found.")
        st.caption(f"Sorted search array: {sorted_ids}")
    with st.expander("BST traversal output"):
        st.write("Inorder (ascending IDs):",bst.inorder())
        st.write("Preorder:",bst.preorder())
        st.write("Postorder:",bst.postorder())

elif page=="DSA Lab":
    st.markdown("<p class='page-intro'>Purpose: inspect the computer-science concepts that power the prototype. Choose a tab to see stored records, traversal output, bucket distribution and complexity trade-offs.</p>",unsafe_allow_html=True)
    st.markdown("#### Engineering workbench")
    tabs=st.tabs(["Hash Table","Binary Search Tree","Linked List","Complexity"])
    with tabs[0]:
        table=st.session_state.incident_table
        st.subheader("Custom Hash Table · Separate Chaining")
        st.write(f"Capacity: **{table.capacity}**  ·  Items: **{table.size}**  ·  Load factor: **{table.load_factor():.2f}**")
        bucket_rows=[]
        for i,bucket in enumerate(table.buckets):
            bucket_rows.append({"Bucket":i,"Entries":" → ".join(str(k) for k,_ in bucket) if bucket else "—","Chain length":len(bucket)})
        st.dataframe(pd.DataFrame(bucket_rows),hide_index=True,use_container_width=True)
        st.caption("Each key is mapped to a bucket. Colliding keys share a bucket through separate chaining. Resizing occurs when load factor exceeds 0.75.")
    with tabs[1]:
        st.subheader("Hospital BST traversal")
        st.write("Inorder traversal returns hospital records in ascending ID order.")
        st.dataframe(pd.DataFrame([{"ID":x["id"],"Hospital":x["name"]} for x in bst.inorder()]),hide_index=True,use_container_width=True)
        st.caption("This sample BST is not self-balancing; worst-case search can be O(n).")
    with tabs[2]:
        st.subheader("Singly Linked List · Incident history")
        if incidents:
            cols=st.columns(min(len(incidents),4))
            for i,record in enumerate(incidents):
                with cols[i%len(cols)]:
                    st.markdown(f"<div class='section-card'><b>{record['id']}</b><br><span style='color:#91a2b9'>{record['type']}</span><br><span style='color:{severity_color(record['severity'])}'>{record['severity']}</span></div>",unsafe_allow_html=True)
            st.markdown("`HEAD`  →  "+"  →  ".join(f"`{x['id']}`" for x in incidents)+"  →  `NULL`")
        else:
            st.info("Add incidents to see the linked-list nodes.")
    with tabs[3]:
        st.subheader("Algorithm complexity reference")
        complexity=pd.DataFrame([
            ["Hash Table lookup","O(1) average","O(n) worst"],
            ["BST search","O(log n) average*","O(n) worst"],
            ["Linked List traversal","O(n)","O(n)"],
            ["Binary Search","O(log n)","O(log n)"],
            ["BFS / DFS","O(V + E)","O(V + E)"],
            ["Dijkstra (heap)","O((V + E) log V)","O((V + E) log V)"],
        ],columns=["Operation","Typical / Average","Worst case"])
        st.dataframe(complexity,hide_index=True,use_container_width=True)
        st.caption("*Average BST performance assumes reasonably distributed insertions; this implementation is not balanced.")
        st.subheader("Linear vs Binary Search benchmark")
        st.code(str(benchmark_searches()))
        st.caption("Measured times vary by machine and run. Big-O is the theoretical growth rate.")

st.divider()
st.markdown("<p class='small-muted' style='text-align:center'>URBANSHIELD · ACADEMIC DSA PROTOTYPE · SIMULATED DATA ONLY · NOT FOR REAL EMERGENCY DISPATCH</p>",unsafe_allow_html=True)
