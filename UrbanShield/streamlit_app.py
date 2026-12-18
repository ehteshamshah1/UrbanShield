"""UrbanShield Streamlit edition: Python-first academic DSA simulation."""
from __future__ import annotations
import sys, sqlite3, secrets
from pathlib import Path
from datetime import datetime, timezone
import pandas as pd
import plotly.graph_objects as go
import math
import streamlit as st
import folium
import plotly.express as px
from streamlit_folium import st_folium

APP_DIR = Path(__file__).resolve().parent
if str(APP_DIR) not in sys.path:
    sys.path.insert(0, str(APP_DIR))

from api.main import DB, USERS, db, init, stamp
from api.dsa import BinaryMinHeap, IncidentHashTable, build_graph
from backend.data import LOCATIONS, ROADS
from backend.structures.linked_list import SinglyLinkedList

st.set_page_config(page_title="UrbanShield | Python DSA", page_icon="🛡️", layout="wide")
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700;800&family=Space+Grotesk:wght@500;600;700&display=swap');
:root{--mint:#27e0a1;--cyan:#45c8f5;--ink:#eaf4fb;--muted:#9bb0c2;--panel:rgba(16,31,47,.78);--line:rgba(124,167,194,.19)}
html,body,[class*="css"]{font-family:'DM Sans',sans-serif}
[data-testid="stAppViewContainer"]{background:radial-gradient(ellipse at 8% 5%,rgba(25,175,142,.15),transparent 32%),radial-gradient(ellipse at 92% 15%,rgba(45,145,220,.17),transparent 34%),linear-gradient(145deg,#050c16 0%,#091827 52%,#0b2028 100%);background-attachment:fixed}
[data-testid="stAppViewContainer"]::before{content:"";position:fixed;inset:0;pointer-events:none;opacity:.12;background-image:radial-gradient(#9dd9e7 1px,transparent 1px);background-size:34px 34px;mask-image:linear-gradient(to bottom,black,transparent 85%);z-index:0}
[data-testid="stHeader"]{background:rgba(5,12,22,.68);backdrop-filter:blur(18px)}
[data-testid="stSidebar"]{background:linear-gradient(180deg,rgba(8,22,35,.98),rgba(7,16,27,.98));border-right:1px solid var(--line)}
[data-testid="stSidebar"]>div{padding-top:1.2rem}
.block-container{padding-top:1.7rem;padding-bottom:4rem;max-width:1500px;position:relative;z-index:1}
h1,h2,h3{font-family:'Space Grotesk',sans-serif!important;color:#f1f8fc!important;letter-spacing:-.035em}
h1{font-size:2.55rem!important}
p,label,.stMarkdown{color:#d2e0eb}
small,.small-muted{color:var(--muted)}
.hero{position:relative;overflow:hidden;background:linear-gradient(115deg,rgba(15,48,62,.94),rgba(16,35,57,.91) 56%,rgba(13,64,56,.87));border:1px solid rgba(83,210,185,.26);border-radius:24px;padding:30px 34px;margin:4px 0 24px;box-shadow:0 18px 55px rgba(0,0,0,.23),inset 0 1px 0 rgba(255,255,255,.08);transform:perspective(1000px) rotateX(0deg);animation:heroIn .85s cubic-bezier(.2,.8,.2,1) both}
.hero:before{content:"";position:absolute;width:360px;height:360px;right:-95px;top:-205px;border-radius:50%;background:radial-gradient(circle,rgba(39,224,161,.25),rgba(69,200,245,.08) 48%,transparent 70%);animation:orb 8s ease-in-out infinite alternate}
.hero:after{content:"";position:absolute;left:-20%;bottom:-90px;width:75%;height:2px;background:linear-gradient(90deg,transparent,#35e6b2,transparent);filter:blur(2px);animation:scan 6s ease-in-out infinite}
.hero h1{font-size:clamp(2rem,4vw,3.2rem)!important;margin:.35rem 0 .55rem!important;position:relative;z-index:1}
.hero p{color:#b9ccda;margin:0;max-width:780px;position:relative;z-index:1;font-size:1.02rem}
.eyebrow{color:#54efbd;font-size:.72rem;font-weight:800;letter-spacing:.19em;text-transform:uppercase;position:relative;z-index:1}
.hero-icon{display:inline-flex;width:54px;height:54px;align-items:center;justify-content:center;border-radius:17px;background:linear-gradient(145deg,rgba(39,224,161,.2),rgba(69,200,245,.12));border:1px solid rgba(94,236,200,.35);font-size:27px;box-shadow:0 0 28px rgba(39,224,161,.15);animation:float 4s ease-in-out infinite}
div[data-testid="stMetric"]{background:linear-gradient(145deg,rgba(20,42,60,.92),rgba(13,29,44,.9));border:1px solid rgba(120,169,194,.2);padding:18px 20px;border-radius:18px;box-shadow:0 12px 30px rgba(0,0,0,.18),inset 0 1px 0 rgba(255,255,255,.06);transition:transform .25s,border-color .25s,box-shadow .25s;animation:rise .65s both}
div[data-testid="stMetric"]:hover{transform:translateY(-6px) rotateX(2deg);border-color:rgba(39,224,161,.55);box-shadow:0 18px 38px rgba(0,0,0,.28),0 0 22px rgba(39,224,161,.09)}
div[data-testid="stMetricLabel"]{color:#9eb6c8;font-weight:600}
div[data-testid="stMetricValue"]{color:#f4fbff;font-family:'Space Grotesk',sans-serif}
div.stButton>button{border:1px solid rgba(112,170,191,.25);border-radius:12px;background:linear-gradient(135deg,rgba(25,54,72,.95),rgba(16,39,55,.95));color:#eaf7fb;font-weight:700;transition:all .22s ease;box-shadow:0 5px 16px rgba(0,0,0,.16)}
div.stButton>button:hover{border-color:#36dfaa;color:#fff;transform:translateY(-3px);box-shadow:0 10px 24px rgba(25,210,155,.16)}
div.stButton>button[kind="primary"],button[kind="primaryFormSubmit"]{background:linear-gradient(110deg,#0da879,#18c99a 55%,#20a9c4);border:0;color:#041b19;box-shadow:0 8px 24px rgba(20,201,151,.23)}
div[data-testid="stForm"]{background:rgba(14,30,46,.72);border:1px solid var(--line);border-radius:18px;padding:20px;box-shadow:0 15px 40px rgba(0,0,0,.16);backdrop-filter:blur(12px)}
div[data-testid="stTabs"] button{font-weight:700;color:#a9bdcb;border-radius:10px 10px 0 0}
div[data-testid="stTabs"] button[aria-selected="true"]{color:#5af0bd!important;border-bottom:2px solid #28dca5!important}
div[data-testid="stDataFrame"]{border:1px solid var(--line);border-radius:15px;overflow:hidden;box-shadow:0 12px 28px rgba(0,0,0,.14)}
[data-testid="stExpander"]{border:1px solid var(--line);border-radius:14px;background:rgba(14,30,46,.5)}
[data-testid="stAlert"]{border-radius:13px}
[data-testid="stRadio"] label{padding:7px 10px;border-radius:10px;transition:background .2s}
[data-testid="stRadio"] label:hover{background:rgba(39,224,161,.09)}
.stTextInput input,.stTextArea textarea,[data-baseweb="select"]>div{background:rgba(5,17,29,.72)!important;border-color:rgba(120,169,194,.24)!important;border-radius:11px!important;color:#eff8fc!important}
div[data-testid="stCaptionContainer"]{color:#8fa9ba}
@keyframes heroIn{from{opacity:0;transform:translateY(22px) scale(.985)}to{opacity:1;transform:translateY(0) scale(1)}}
@keyframes rise{from{opacity:0;transform:translateY(16px)}to{opacity:1;transform:translateY(0)}}
@keyframes float{0%,100%{transform:translateY(0) rotate(-3deg)}50%{transform:translateY(-8px) rotate(3deg)}}
@keyframes orb{from{transform:translate3d(0,0,0) scale(.92)}to{transform:translate3d(-45px,55px,0) scale(1.15)}}
@keyframes scan{0%,100%{transform:translateX(-15%);opacity:.2}50%{transform:translateX(65%);opacity:.9}}
@media(prefers-reduced-motion:reduce){*,*:before,*:after{animation:none!important;transition:none!important;scroll-behavior:auto!important}}
</style>
""", unsafe_allow_html=True)

init()

def rows(sql, params=()):
    with db() as con:
        return [dict(r) for r in con.execute(sql, params).fetchall()]

def run(sql, params=()):
    with db() as con:
        con.execute(sql, params)

def add_audit(incident_id, actor, action, detail):
    run("INSERT INTO audit(incident_id,actor,action,detail,created_at) VALUES(?,?,?,?,?)",
        (incident_id,actor,action,detail,stamp()))

def user():
    return st.session_state.get("user")

def login():
    st.markdown('<div class="hero"><div style="display:flex;gap:18px;align-items:center"><div class="hero-icon">🛡️</div><div><div class="eyebrow">URBANSHIELD OPERATIONS · PYTHON POWERED</div><h1>Command begins with clarity</h1></div></div><p>Python-powered incident management and Data Structures & Algorithms laboratory.</p></div>',unsafe_allow_html=True)
    c1,c2=st.columns([1,1])
    with c1:
        with st.form("login"):
            name=st.text_input("Username",placeholder="admin")
            password=st.text_input("Password",type="password")
            submit=st.form_submit_button("Sign in",type="primary",use_container_width=True)
        if submit:
            record=USERS.get(name.strip().lower())
            if record and secrets.compare_digest(record[0],password):
                st.session_state.user={"username":name.strip().lower(),"name":record[1],"role":record[2]}
                st.rerun()
            st.error("Invalid username or password.")
    with c2:
        st.subheader("Demo accounts")
        st.info("Administrator: admin\n\nDispatcher: dispatcher\n\nResponder: responder")
        st.caption("Demo passwords are documented in the repository README. Never enter real personal or emergency data.")

def citizen():
    st.markdown('<div class="hero"><div style="display:flex;gap:18px;align-items:center"><div class="hero-icon">🛰️</div><div><div class="eyebrow">PUBLIC ACCESS · ACADEMIC SIMULATION</div><h1>Citizen incident portal</h1></div></div><p>Submit a sample incident or track a demonstration report.</p></div>',unsafe_allow_html=True)
    t1,t2,t3=st.tabs(["Submit report","Track report","Hospitals"])
    with t1:
        with st.form("citizen"):
            a,b=st.columns(2)
            reporter=a.text_input("Your name")
            phone=b.text_input("Contact number (demo only)")
            title=st.text_input("Incident title")
            c,d=st.columns(2)
            kind=c.selectbox("Incident type",["Medical","Road Accident","Fire","Flood","Rescue","Other"])
            location=d.selectbox("Area",LOCATIONS)
            description=st.text_area("Description")
            submit=st.form_submit_button("Submit demonstration report",type="primary")
        if submit:
            if min(len(reporter.strip()),len(phone.strip()),len(title.strip()),len(description.strip())) < 5:
                st.error("Please complete all fields with valid details.")
            else:
                ref="CIT-"+secrets.token_hex(4).upper(); now=stamp()
                with db() as con:
                    con.execute("""INSERT INTO incidents
                    (id,title,type,severity,status,location,description,reported_by,assigned_unit,created_at,updated_at,reporter_phone)
                    VALUES(?,?,?,?,?,?,?,?,?,?,?,?)""",
                    (ref,title.strip(),kind,"Medium","Reported",location,description.strip(),reporter.strip(),None,now,now,phone.strip()))
                    con.execute("INSERT INTO audit(incident_id,actor,action,detail,created_at) VALUES(?,?,?,?,?)",
                    (ref,"Public Citizen","Citizen report submitted",title.strip(),now))
                st.success("Report created. Reference: "+ref)
    with t2:
        with st.form("tracking"):
            ref=st.text_input("Report reference")
            phone=st.text_input("Contact number used")
            check=st.form_submit_button("Track")
        if check:
            found=rows("SELECT id,title,type,status,location,created_at,updated_at FROM incidents WHERE id=? AND reporter_phone=?",(ref.strip().upper(),phone.strip()))
            if found: st.dataframe(pd.DataFrame(found),use_container_width=True,hide_index=True)
            else: st.warning("No matching report found.")
    with t3:
        hospitals=rows("SELECT id,name,zone,specialties,status,capacity_note FROM hospitals ORDER BY name")
        if hospitals: st.dataframe(pd.DataFrame(hospitals),use_container_width=True,hide_index=True)
        st.caption("Hospital and capacity information is illustrative, not live verified availability.")

def overview():
    incidents=rows("SELECT * FROM incidents ORDER BY created_at DESC")
    resources=rows("SELECT * FROM resources ORDER BY type,name")
    active=[x for x in incidents if x["status"] not in ("Resolved","Closed")]
    critical=[x for x in active if x["severity"]=="Critical"]
    available=[x for x in resources if x["status"]=="Available"]
    st.markdown('<div class="hero"><div style="display:flex;gap:18px;align-items:center"><div class="hero-icon">📡</div><div><div class="eyebrow">LIVE OPERATIONS CONSOLE</div><h1>UrbanShield command center</h1></div></div><p>Monitor sample incidents and response resources.</p></div>',unsafe_allow_html=True)
    a,b,c,d=st.columns(4)
    a.metric("Total incidents",len(incidents)); b.metric("Active incidents",len(active))
    c.metric("Critical active",len(critical)); d.metric("Available units",len(available))
    st.subheader("Recent incidents")
    if incidents: st.dataframe(pd.DataFrame(incidents[:15]),use_container_width=True,hide_index=True)
    else: st.info("No incidents yet. Submit a sample report through Citizen Portal.")
    st.subheader("Response resources")
    if resources: st.dataframe(pd.DataFrame(resources),use_container_width=True,hide_index=True)

def manage_incidents():
    st.title("Incident management")
    who=user(); incidents=rows("SELECT * FROM incidents ORDER BY created_at DESC")
    if not incidents: st.info("No incidents available."); return
    st.dataframe(pd.DataFrame(incidents),use_container_width=True,hide_index=True)
    if who["role"] not in ("Administrator","Dispatcher"):
        st.info("Read-only access for responder role."); return
    selected=st.selectbox("Select incident", [x["id"] for x in incidents])
    record=next(x for x in incidents if x["id"]==selected)
    st.write(f"**{record['title']}** · {record['severity']} · {record['status']} · {record['location']}")
    if record["status"]=="Reported":
        with st.form("verify"):
            notes=st.text_input("Verification notes","Sample report reviewed for academic demonstration.")
            verify=st.form_submit_button("Verify incident",type="primary")
        if verify:
            run("UPDATE incidents SET status='Verified',workflow_stage='Verified',updated_at=? WHERE id=?",(stamp(),selected))
            add_audit(selected,who["name"],"Incident verified",notes)
            st.success("Incident verified."); st.rerun()
    available=rows("SELECT * FROM resources WHERE status='Available' ORDER BY name")
    with st.form("update_incident"):
        severity=st.selectbox("Severity",["Critical","High","Medium","Low"],index=["Critical","High","Medium","Low"].index(record["severity"]) if record["severity"] in ["Critical","High","Medium","Low"] else 2)
        unit=st.selectbox("Available unit",["Unassigned"]+[x["id"] for x in available])
        save=st.form_submit_button("Save changes")
    if save:
        run("UPDATE incidents SET severity=?,assigned_unit=?,updated_at=? WHERE id=?",(severity,None if unit=="Unassigned" else unit,stamp(),selected))
        add_audit(selected,who["name"],"Incident updated",f"Severity: {severity}; Unit: {unit}")
        st.success("Updated."); st.rerun()
    with st.expander("Audit history"):
        history=rows("SELECT actor,action,detail,created_at FROM audit WHERE incident_id=? ORDER BY id",(selected,))
        if history: st.dataframe(pd.DataFrame(history),use_container_width=True,hide_index=True)

def dsa_lab():
    st.markdown('<div class="hero"><div style="display:flex;gap:18px;align-items:center"><div class="hero-icon">⚡</div><div><div class="eyebrow">CORE SUBJECT · DATA STRUCTURES & ALGORITHMS</div><h1>Python DSA Laboratory</h1></div></div><p>All algorithms execute directly in Python. No separate API server or JavaScript algorithm implementation.</p></div>',unsafe_allow_html=True)
    incidents=rows("SELECT id,title,type,severity,status,location,created_at FROM incidents ORDER BY created_at DESC")
    tabs=st.tabs(["Priority Queue","Hash Table","BFS / DFS","Dijkstra","Linked List"])
    with tabs[0]:
        st.subheader("Custom Binary Min-Heap")
        heap=BinaryMinHeap()
        for item in incidents: heap.push(item)
        ordered=heap.ordered()
        a,b,c=st.columns(3); a.metric("Input records",len(incidents)); b.metric("Ordered records",len(ordered)); c.metric("Top severity",ordered[0]["severity"] if ordered else "—")
        if ordered: st.dataframe(pd.DataFrame(ordered),use_container_width=True,hide_index=True)
        st.code("Insert O(log n) | Peek O(1) | Extract O(log n) | Build all O(n log n)")
        st.caption("Custom implementation: api/dsa.py → BinaryMinHeap")
    with tabs[1]:
        st.subheader("Custom Hash Table — Separate Chaining")
        table=IncidentHashTable(capacity=11)
        for item in incidents: table.insert(item["id"],item)
        key=st.text_input("Search incident reference",placeholder="CIT-XXXXXXXX")
        a,b,c=st.columns(3); a.metric("Capacity",table.capacity); b.metric("Records",len(incidents)); c.metric("Load factor",f"{len(incidents)/table.capacity:.2f}")
        if key.strip():
            result=table.search(key)
            if result: st.success("Record found"); st.json(result)
            else: st.warning("No matching key.")
        buckets=table.snapshot()
        if buckets: st.dataframe(pd.DataFrame(buckets),use_container_width=True,hide_index=True)
        st.code("Average lookup O(1) | Worst case O(n)")
        st.caption("Custom implementation: api/dsa.py → IncidentHashTable")
    with tabs[2]:
        st.subheader("Graph traversal")
        start=st.selectbox("Starting vertex",LOCATIONS)
        graph=build_graph(); bfs=graph.bfs(start); dfs=graph.dfs(start)
        a,b=st.columns(2)
        a.markdown("**Breadth-First Search**"); a.write(" → ".join(bfs)); a.caption("Queue-based · O(V + E)")
        b.markdown("**Depth-First Search**"); b.write(" → ".join(dfs)); b.caption("Recursive · O(V + E)")
        st.markdown("**Weighted adjacency network**")
        st.dataframe(pd.DataFrame([{"From":x,"To":y,"Minutes":w} for x,y,w in ROADS]),use_container_width=True,hide_index=True)
        st.caption("Implementation: backend/algorithms/graph.py")
        # Interactive 3D network view: node positions are for visualization only;
        # BFS/DFS above are the actual Python traversal results.
        coords={}
        for i,node in enumerate(LOCATIONS):
            angle=2*math.pi*i/max(1,len(LOCATIONS))
            coords[node]=(math.cos(angle)*3.2, math.sin(angle)*3.2, math.sin(angle*2)*1.1)
        edge_x=[]; edge_y=[]; edge_z=[]
        for u,v,w in ROADS:
            if u in coords and v in coords:
                edge_x += [coords[u][0],coords[v][0],None]
                edge_y += [coords[u][1],coords[v][1],None]
                edge_z += [coords[u][2],coords[v][2],None]
        node_x=[coords[n][0] for n in LOCATIONS]
        node_y=[coords[n][1] for n in LOCATIONS]
        node_z=[coords[n][2] for n in LOCATIONS]
        fig=go.Figure()
        fig.add_trace(go.Scatter3d(x=edge_x,y=edge_y,z=edge_z,mode="lines",line=dict(color="rgba(61,207,183,.48)",width=4),hoverinfo="none",name="Road connections"))
        fig.add_trace(go.Scatter3d(x=node_x,y=node_y,z=node_z,mode="markers+text",text=LOCATIONS,textposition="top center",marker=dict(size=8,color=list(range(len(LOCATIONS))),colorscale=[[0,"#19c995"],[1,"#43bdf0"]],line=dict(color="#d7fff2",width=1)),textfont=dict(color="#d9edf5",size=10),hovertemplate="<b>%{text}</b><extra>District node</extra>",name="Districts"))
        fig.update_layout(height=480,margin=dict(l=0,r=0,t=10,b=0),paper_bgcolor="rgba(0,0,0,0)",scene=dict(bgcolor="rgba(0,0,0,0)",xaxis=dict(visible=False),yaxis=dict(visible=False),zaxis=dict(visible=False),camera=dict(eye=dict(x=1.55,y=1.55,z=1.2))),showlegend=False)
        st.markdown("### ✨ 3D district network")
        st.plotly_chart(fig,use_container_width=True,config={"displayModeBar":False})
    with tabs[3]:
        st.subheader("Dijkstra shortest path")
        a,b=st.columns(2)
        start=a.selectbox("Source",LOCATIONS,index=0,key="route_source")
        end=b.selectbox("Destination",LOCATIONS,index=len(LOCATIONS)-1,key="route_destination")
        if st.button("Calculate route",type="primary"):
            distance,path=build_graph().dijkstra(start,end)
            if path:
                st.success(f"Shortest illustrative route: {distance} minutes")
                st.markdown(" → ".join("**"+node+"**" for node in path))
            else: st.warning("No path found.")
        st.code("O((V + E) log V) using adjacency list and Python heapq")
        st.warning("Road weights are illustrative academic values, not live traffic or emergency routing.")
    with tabs[4]:
        st.subheader("Singly Linked List — Audit history")
        history=rows("SELECT id,actor,action,detail,created_at FROM audit ORDER BY id DESC LIMIT 20")
        history.reverse(); linked=SinglyLinkedList()
        for item in history: linked.append(item)
        a,b=st.columns(2); a.metric("Nodes",len(linked)); b.metric("Append complexity", "O(n)")
        if linked.to_list(): st.dataframe(pd.DataFrame(linked.to_list()),use_container_width=True,hide_index=True)
        else: st.info("Audit list is empty. Submit or update a sample incident to add nodes.")
        st.code("Append O(n) | Search O(n) | Traversal O(n)")
        st.caption("Implementation: backend/structures/linked_list.py")

def resources_page():
    st.title("Resources and hospitals")
    for title,sql in [("Response units","SELECT * FROM resources ORDER BY type,name"),("Hospital directory","SELECT * FROM hospitals ORDER BY name")]:
        st.subheader(title); data=rows(sql)
        if data: st.dataframe(pd.DataFrame(data),use_container_width=True,hide_index=True)
    st.caption("All entries are sample data for academic demonstration.")

def database_page():
    if user()["role"]!="Administrator": st.error("Administrator access required."); return
    st.title("Database Explorer")
    st.caption("Read-only SQLite inspection for DBMS demonstration.")
    tables=rows("SELECT name FROM sqlite_master WHERE type='table' AND name NOT LIKE 'sqlite_%' ORDER BY name")
    names=[x["name"] for x in tables]
    if not names: st.info("No tables found."); return
    selected=st.selectbox("Table",names)
    data=rows(f'SELECT * FROM "{selected}" LIMIT 100')
    if data: st.dataframe(pd.DataFrame(data),use_container_width=True,hide_index=True)
    else: st.info("Table is empty.")
    with st.expander("Run read-only SQL"):
        sql=st.text_area("SELECT query","SELECT name FROM sqlite_master WHERE type='table'")
        if st.button("Run query"):
            statement=sql.strip().rstrip(";")
            if not statement.lower().startswith(("select ","with ")) or ";" in statement:
                st.error("Only one SELECT or WITH query is allowed.")
            else:
                try:
                    with db() as con:
                        con.execute("PRAGMA query_only=ON")
                        cur=con.execute(statement); result=[dict(r) for r in cur.fetchmany(200)]
                    st.dataframe(pd.DataFrame(result),use_container_width=True,hide_index=True)
                except sqlite3.Error as exc: st.error(str(exc))
    st.caption(f"Database: {DB.name}. Free cloud storage is temporary.")

def ensure_extended_schema():
    with db() as con:
        cols={r["name"] for r in con.execute("PRAGMA table_info(incidents)")}
        additions={"latitude":"REAL","longitude":"REAL","landmark":"TEXT","people_affected":"INTEGER DEFAULT 1","injuries":"TEXT","hazards":"TEXT","police_required":"INTEGER DEFAULT 0","fir_status":"TEXT","fir_reference":"TEXT","occurred_at":"TEXT"}
        for name,kind in additions.items():
            if name not in cols: con.execute(f"ALTER TABLE incidents ADD COLUMN {name} {kind}")
ensure_extended_schema()

def citizen_full():
    st.markdown('<div class="hero"><div class="eyebrow">COMMUNITY SAFETY · PUBLIC ACCESS</div><h1>Citizen response portal</h1><p>Submit a detailed sample incident, pin its location and track its reference. Academic simulation only.</p></div>',unsafe_allow_html=True)
    t1,t2,t3=st.tabs(["📝 Report an incident","🔎 Track a report","🏥 Hospital directory"])
    with t1:
        fmap=folium.Map(location=[24.8607,67.0011],zoom_start=10,tiles="CartoDB dark_matter")
        map_state=st_folium(fmap,height=300,width=None,key="citizen_pin_map")
        clicked=(map_state or {}).get("last_clicked") or {}
        lat=clicked.get("lat",24.8607); lon=clicked.get("lng",67.0011)
        st.caption(f"Selected coordinates: {lat:.5f}, {lon:.5f} · Click the map to move the pin.")
        with st.form("citizen_full_form"):
            a,b=st.columns(2); reporter=a.text_input("Reporter name"); phone=b.text_input("Contact number (demo only)")
            title=st.text_input("Incident title"); c,d=st.columns(2)
            kind=c.selectbox("Incident type",["Medical","Road Accident","Fire","Flood","Rescue","Other"])
            location=d.selectbox("District / area",LOCATIONS)
            landmark=st.text_input("Nearest landmark"); occurred=st.text_input("When did it happen?","Just now")
            people=st.number_input("People affected",min_value=0,max_value=1000,value=1)
            injuries=st.text_area("Injuries / medical needs"); hazards=st.text_area("Hazards or additional risks")
            description=st.text_area("Situation description"); police=st.checkbox("Police assistance requested")
            fir=st.selectbox("Police / FIR status",["Not applicable","Police requested","Reported to police","FIR registered"])
            fir_ref=st.text_input("FIR reference (if applicable)")
            submit=st.form_submit_button("Submit demonstration report",type="primary",use_container_width=True)
        if submit:
            if min(len(reporter.strip()),len(phone.strip()),len(title.strip()),len(description.strip()))<3:
                st.error("Please complete reporter, contact, title and description fields.")
            else:
                ref="CIT-"+secrets.token_hex(4).upper(); now=stamp()
                with db() as con:
                    con.execute("""INSERT INTO incidents
                    (id,title,type,severity,status,location,description,reported_by,assigned_unit,created_at,updated_at,reporter_phone,latitude,longitude,landmark,people_affected,injuries,hazards,police_required,fir_status,fir_reference,workflow_stage,occurred_at)
                    VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)""",
                    (ref,title.strip(),kind,"Medium","Reported",location,description.strip(),reporter.strip(),None,now,now,phone.strip(),lat,lon,landmark,people,injuries,hazards,int(police),fir,fir_ref,"Intake",occurred))
                    con.execute("INSERT INTO audit(incident_id,actor,action,detail,created_at) VALUES(?,?,?,?,?)",(ref,"Public Citizen","Citizen report submitted",title.strip(),now))
                st.success(f"Demonstration report created. Reference: {ref}")
                st.warning("This portal does not contact emergency services. Do not enter real sensitive information.")
    with t2:
        with st.form("citizen_track_full"):
            ref=st.text_input("Report reference"); phone=st.text_input("Contact number used at submission")
            track=st.form_submit_button("Track report",type="primary")
        if track:
            found=rows("SELECT id,title,type,status,workflow_stage,location,created_at,updated_at FROM incidents WHERE id=? AND reporter_phone=?",(ref.strip().upper(),phone.strip()))
            if found:
                st.success("Matching demonstration report found."); st.dataframe(pd.DataFrame(found),use_container_width=True,hide_index=True)
                hist=rows("SELECT actor,action,detail,created_at FROM audit WHERE incident_id=? ORDER BY id",(ref.strip().upper(),))
                if hist: st.dataframe(pd.DataFrame(hist),use_container_width=True,hide_index=True)
            else: st.warning("No matching report found.")
    with t3:
        hospitals=rows("SELECT id,name,zone,specialties,status,capacity_note FROM hospitals ORDER BY name")
        if hospitals: st.dataframe(pd.DataFrame(hospitals),use_container_width=True,hide_index=True)
        st.caption("Hospital names and capacity are illustrative, not verified live availability.")

def live_operations_page():
    st.markdown('<div class="hero"><div class="eyebrow">CITY NETWORK · ROUTE INTELLIGENCE</div><h1>Live Operations Map</h1><p>Illustrative district map. Routes use the Python Dijkstra implementation, not live traffic.</p></div>',unsafe_allow_html=True)
    coords={"Saddar":(24.8615,67.0099),"Clifton":(24.8138,67.0305),"DHA":(24.80,67.05),"PECHS":(24.867,67.063),"Gulshan":(24.926,67.09),"Gulistan-e-Johar":(24.92,67.13),"North Nazimabad":(24.94,67.03),"Liaquatabad":(24.90,67.04),"Korangi":(24.83,67.13),"Malir":(24.89,67.20)}
    a,b=st.columns([1.6,1])
    with a:
        fmap=folium.Map(location=[24.88,67.05],zoom_start=10,tiles="CartoDB dark_matter")
        for u,v,w in ROADS:
            if u in coords and v in coords: folium.PolyLine([coords[u],coords[v]],color="#36d9b0",weight=3,opacity=.7,tooltip=f"{u} to {v}: {w} illustrative min").add_to(fmap)
        for name,point in coords.items(): folium.CircleMarker(point,radius=7,color="#7df3d2",fill=True,fill_color="#16bd91",tooltip=name).add_to(fmap)
        st_folium(fmap,height=470,width=None,key="operations_network_map")
    with b:
        st.subheader("Route planner · Dijkstra")
        start=st.selectbox("Origin",LOCATIONS,index=0,key="ops_route_start")
        end=st.selectbox("Destination",LOCATIONS,index=len(LOCATIONS)-1,key="ops_route_end")
        if st.button("Calculate shortest route",type="primary"):
            distance,path=build_graph().dijkstra(start,end); st.session_state["ops_route_result"]={"distance":distance,"path":path}
        result=st.session_state.get("ops_route_result")
        if result:
            st.metric("Estimated sample travel time",f"{result['distance']} min" if result["path"] else "No route")
            if result["path"]: st.success(" → ".join(result["path"]))
        st.warning("No live GPS, traffic, road closures or real dispatch.")
        st.write("Network vertices:",", ".join(LOCATIONS))
    st.subheader("Weighted road edges")
    st.dataframe(pd.DataFrame([{"From":u,"To":v,"Illustrative minutes":w} for u,v,w in ROADS]),use_container_width=True,hide_index=True)

def analytics_page():
    st.markdown('<div class="hero"><div class="eyebrow">OPERATIONAL INTELLIGENCE</div><h1>Analytics & Insights</h1><p>Charts generated from the sample incident and resource database.</p></div>',unsafe_allow_html=True)
    incidents=rows("SELECT type,severity,status,location FROM incidents")
    resources=rows("SELECT type,status,zone FROM resources")
    if not incidents: st.info("Submit a sample incident to populate analytics."); return
    df=pd.DataFrame(incidents); a,b=st.columns(2)
    with a:
        st.subheader("Incidents by severity"); fig=px.pie(df,names="severity",hole=.58)
        fig.update_layout(template="plotly_dark",paper_bgcolor="rgba(0,0,0,0)",font_color="#eaf4fb"); st.plotly_chart(fig,use_container_width=True)
    with b:
        st.subheader("Incident categories"); counts=df.groupby("type").size().reset_index(name="total")
        fig=px.bar(counts,x="type",y="total",color="type"); fig.update_layout(template="plotly_dark",paper_bgcolor="rgba(0,0,0,0)",showlegend=False); st.plotly_chart(fig,use_container_width=True)
    c,d=st.columns(2)
    with c:
        st.subheader("Workflow status"); counts=df.groupby("status").size().reset_index(name="total")
        fig=px.bar(counts,x="status",y="total",color="status"); fig.update_layout(template="plotly_dark",paper_bgcolor="rgba(0,0,0,0)",showlegend=False); st.plotly_chart(fig,use_container_width=True)
    with d:
        st.subheader("Incidents by district"); counts=df.groupby("location").size().reset_index(name="total")
        fig=px.bar(counts,x="location",y="total"); fig.update_layout(template="plotly_dark",paper_bgcolor="rgba(0,0,0,0)"); st.plotly_chart(fig,use_container_width=True)
    if resources: st.dataframe(pd.DataFrame(resources).groupby(["type","status"]).size().reset_index(name="units"),use_container_width=True,hide_index=True)

def activity_page():
    st.markdown('<div class="hero"><div class="eyebrow">TRACEABILITY · AUDIT</div><h1>Activity Log</h1><p>Timestamped actions recorded by the demonstration application.</p></div>',unsafe_allow_html=True)
    history=rows("SELECT id,incident_id,actor,action,detail,created_at FROM audit ORDER BY id DESC LIMIT 200")
    if history: st.dataframe(pd.DataFrame(history),use_container_width=True,hide_index=True)
    else: st.info("No activity has been recorded yet.")

def resources_full_page():
    st.markdown('<div class="hero"><div class="eyebrow">RESPONSE CAPACITY</div><h1>Resources & Hospitals</h1><p>Manage sample unit availability and inspect the hospital directory.</p></div>',unsafe_allow_html=True)
    who=user(); t1,t2=st.tabs(["🚑 Response units","🏥 Hospitals"])
    with t1:
        data=rows("SELECT * FROM resources ORDER BY type,name")
        if data: st.dataframe(pd.DataFrame(data),use_container_width=True,hide_index=True)
        if who and who["role"] in ("Administrator","Dispatcher") and data:
            selected=st.selectbox("Select unit",[x["id"] for x in data]); current=next(x for x in data if x["id"]==selected)
            status=st.selectbox("New availability",["Available","Busy","Maintenance"],index=["Available","Busy","Maintenance"].index(current["status"]))
            if st.button("Update resource status",type="primary"):
                run("UPDATE resources SET status=? WHERE id=?",(status,selected))
                run("INSERT INTO audit(incident_id,actor,action,detail,created_at) VALUES(?,?,?,?,?)",(None,who["name"],"Resource status updated",f"{selected}: {status}",stamp()))
                st.success("Resource updated."); st.rerun()
        else: st.info("Read-only resource access.")
    with t2:
        hospitals=rows("SELECT * FROM hospitals ORDER BY name")
        if hospitals: st.dataframe(pd.DataFrame(hospitals),use_container_width=True,hide_index=True)
        st.caption("Sample facilities only; no verified availability.")

def manage_incidents_full():
    who=user(); st.markdown('<div class="hero"><div class="eyebrow">INCIDENT COMMAND · WORKFLOW</div><h1>Incident Management</h1><p>Verify reports, authorize sample dispatch, progress response workflow and inspect audit history.</p></div>',unsafe_allow_html=True)
    incidents=rows("SELECT * FROM incidents ORDER BY created_at DESC")
    if not incidents: st.info("No incidents yet. Use Citizen Portal to create a demonstration report."); return
    st.dataframe(pd.DataFrame(incidents),use_container_width=True,hide_index=True)
    selected=st.selectbox("Open incident",[x["id"] for x in incidents]); record=next(x for x in incidents if x["id"]==selected)
    st.markdown(f"### {record['title']} · {selected}")
    st.write(f"{record['type']} · {record['location']} · **{record['severity']}** · **{record['status']}**")
    role=who["role"]
    if role in ("Administrator","Dispatcher") and record["status"]=="Reported":
        with st.form("full_verify"):
            notes=st.text_area("Verification notes","Reviewed for academic demonstration.")
            verify=st.form_submit_button("Verify incident",type="primary")
        if verify:
            run("UPDATE incidents SET status='Verified',workflow_stage='Verified',updated_at=? WHERE id=?",(stamp(),selected))
            add_audit(selected,who["name"],"Incident verified",notes); st.success("Verified."); st.rerun()
    if role in ("Administrator","Dispatcher") and record["status"]=="Verified":
        available=rows("SELECT * FROM resources WHERE status='Available' ORDER BY name")
        if available:
            with st.form("full_dispatch"):
                unit=st.selectbox("Available response unit",[x["id"] for x in available]); rationale=st.text_area("Dispatch rationale")
                confirm=st.checkbox("I confirm this is a simulated academic dispatch.")
                dispatch=st.form_submit_button("Authorize simulated dispatch",type="primary")
            if dispatch:
                if not confirm or len(rationale.strip())<8: st.error("Confirm simulation and provide rationale.")
                else:
                    now=stamp(); run("UPDATE resources SET status='Busy' WHERE id=?",(unit,))
                    run("UPDATE incidents SET status='Dispatched',workflow_stage='Dispatched',assigned_unit=?,updated_at=? WHERE id=?",(unit,now,selected))
                    add_audit(selected,who["name"],"Simulated dispatch",f"{unit}: {rationale}"); st.success("Dispatch recorded."); st.rerun()
        else: st.warning("No available sample units.")
    stage=record.get("workflow_stage") or ("Dispatched" if record["status"]=="Dispatched" else "Intake")
    transitions={"Dispatched":["Acknowledged"],"Acknowledged":["En Route"],"En Route":["On Scene"],"On Scene":["Resolved"],"Resolved":["Closed"]}
    allowed=transitions.get(stage,[])
    if allowed and (role!="Responder" or allowed[0]!="Closed"):
        with st.form("workflow_progress"):
            next_stage=st.selectbox("Next workflow stage",allowed); notes=st.text_area("Action notes")
            outcome=st.text_area("Outcome / handover"); advance=st.form_submit_button("Record workflow update")
        if advance:
            if len(notes.strip())<3 or (next_stage=="Resolved" and len(outcome.strip())<3): st.error("Add notes and a resolution outcome.")
            else:
                status={"On Scene":"On Scene","Resolved":"Resolved","Closed":"Closed"}.get(next_stage,record["status"])
                run("UPDATE incidents SET workflow_stage=?,status=?,updated_at=? WHERE id=?",(next_stage,status,stamp(),selected))
                add_audit(selected,who["name"],"Workflow: "+next_stage,notes+(" | Outcome: "+outcome if outcome else ""))
                if next_stage=="Closed" and record.get("assigned_unit"): run("UPDATE resources SET status='Available' WHERE id=?",(record["assigned_unit"],))
                st.success("Workflow updated."); st.rerun()
    if role in ("Administrator","Dispatcher"):
        with st.form("incident_priority"):
            severity=st.selectbox("Priority",["Critical","High","Medium","Low"],index=["Critical","High","Medium","Low"].index(record["severity"]) if record["severity"] in ["Critical","High","Medium","Low"] else 2)
            save=st.form_submit_button("Update priority")
        if save:
            run("UPDATE incidents SET severity=?,updated_at=? WHERE id=?",(severity,stamp(),selected))
            add_audit(selected,who["name"],"Priority updated",severity); st.success("Priority updated."); st.rerun()
    st.subheader("Incident details"); st.write(record.get("description") or "No description.")
    if record.get("latitude") is not None: st.caption(f"Map coordinates: {record['latitude']}, {record['longitude']}")
    history=rows("SELECT actor,action,detail,created_at FROM audit WHERE incident_id=? ORDER BY id",(selected,))
    if history: st.subheader("Audit history"); st.dataframe(pd.DataFrame(history),use_container_width=True,hide_index=True)

def settings_page():
    st.markdown('<div class="hero"><div class="eyebrow">WORKSPACE CONFIGURATION</div><h1>Settings & Security</h1><p>Application identity, deployment notes and security limitations.</p></div>',unsafe_allow_html=True)
    st.write({"name":user()["name"] if user() else "Public visitor","role":user()["role"] if user() else "Public","database":DB.name,"environment":"Academic demonstration"})
    st.warning("Academic demo only: demo credentials, no production password lifecycle, no login rate limiting and no managed persistent database.")
    st.markdown("- Never submit real citizen, medical, contact or emergency information.\\n- Do not reuse demo passwords.\\n- Configure private secrets and a managed database before any real deployment.\\n- This app does not contact emergency agencies.")

with st.sidebar:
    st.markdown("<div style=\"display:flex;align-items:center;gap:10px;margin:4px 0 8px\"><span style=\"font-size:30px;filter:drop-shadow(0 0 12px #16c99a)\">🛡️</span><span style=\"font-family:Space Grotesk;font-size:23px;font-weight:800;color:#eefbff\">URBAN<span style=\"color:#36e2ac\">SHIELD</span></span></div>",unsafe_allow_html=True)
    st.caption("Python-first emergency response simulation")
    page=st.radio("Navigation",["🏠  Overview","🌐  Citizen Portal","🗺️  Live Operations","🚨  Incident Management","🚑  Resources","📊  Analytics","🕘  Activity Log","⚡  DSA Laboratory","🗄️  Database Explorer","⚙️  Settings"],label_visibility="collapsed")
    st.divider()
    if user():
        st.write("**"+user()["name"]+"**"); st.caption(user()["role"])
        if st.button("Sign out",use_container_width=True):
            st.session_state.pop("user",None); st.rerun()
    else: st.caption("Public visitor")
    st.divider(); st.caption("ACADEMIC DEMO ONLY")
    st.caption("Not connected to real emergency services.")

page = page.split("  ", 1)[-1]

if page=="Citizen Portal": citizen_full()
elif page=="DSA Laboratory": dsa_lab()
elif page=="Overview":
    if user(): overview()
    else: login()
elif page=="Live Operations":
    if user(): live_operations_page()
    else: st.warning("Sign in to access operations."); login()
elif page=="Incident Management":
    if user(): manage_incidents_full()
    else: st.warning("Sign in to access operations."); login()
elif page=="Resources":
    if user(): resources_full_page()
    else: st.warning("Sign in to access resources."); login()
elif page=="Analytics":
    if user(): analytics_page()
    else: st.warning("Sign in to access analytics."); login()
elif page=="Activity Log":
    if user(): activity_page()
    else: st.warning("Sign in to access the audit log."); login()
elif page=="Settings": settings_page()
elif page=="Database Explorer":
    if user(): database_page()
    else: st.warning("Sign in to access the database explorer."); login()
