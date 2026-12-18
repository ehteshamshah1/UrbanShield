"""UrbanShield Streamlit edition: Python-first academic DSA simulation."""
from __future__ import annotations
import sys, sqlite3, secrets
from pathlib import Path
from datetime import datetime, timezone
import pandas as pd
import streamlit as st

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
[data-testid="stAppViewContainer"]{background:linear-gradient(145deg,#07111d,#0d1c2a 65%,#102b2b)}
[data-testid="stHeader"]{background:rgba(7,17,29,.8)}
[data-testid="stSidebar"]{background:#0b1623;border-right:1px solid #26384b}
.block-container{padding-top:1.6rem;max-width:1440px}
h1,h2,h3{color:#edf5fb!important}
div[data-testid="stMetric"]{background:#122334;border:1px solid #294155;padding:15px;border-radius:13px}
div[data-testid="stMetricLabel"]{color:#9aabba}
div[data-testid="stMetricValue"]{color:#f4f8fc}
div.stButton>button[kind="primary"]{background:#16a878;border:0;color:white;border-radius:9px;font-weight:650}
div.stButton>button{border-radius:9px}
div[data-testid="stForm"]{background:#101e2c;border:1px solid #26384b;border-radius:13px;padding:16px}
.hero{background:linear-gradient(120deg,#102b3b,#122337 55%,#12352f);border:1px solid #2a4b55;border-radius:17px;padding:24px;margin-bottom:18px}
.hero p{color:#b8c9d7;margin:0}
.eyebrow{color:#20d49a;font-size:.75rem;font-weight:750;letter-spacing:.13em;text-transform:uppercase}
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
    st.markdown('<div class="hero"><div class="eyebrow">UrbanShield Operations</div><h1>Staff sign in</h1><p>Python-powered incident management and Data Structures & Algorithms laboratory.</p></div>',unsafe_allow_html=True)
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
    st.markdown('<div class="hero"><div class="eyebrow">Public access · Academic simulation</div><h1>Citizen incident portal</h1><p>Submit a sample incident or track a demonstration report.</p></div>',unsafe_allow_html=True)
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
    st.markdown('<div class="hero"><div class="eyebrow">Operations console</div><h1>UrbanShield overview</h1><p>Monitor sample incidents and response resources.</p></div>',unsafe_allow_html=True)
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
    st.markdown('<div class="hero"><div class="eyebrow">Core subject · DSA in Python</div><h1>Python DSA Laboratory</h1><p>All algorithms execute directly in Python. No separate API server or JavaScript algorithm implementation.</p></div>',unsafe_allow_html=True)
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

with st.sidebar:
    st.markdown("## 🛡️ UrbanShield")
    st.caption("Python-first emergency response simulation")
    page=st.radio("Navigation",["Overview","Citizen Portal","Incident Management","DSA Laboratory","Resources","Database Explorer"],label_visibility="collapsed")
    st.divider()
    if user():
        st.write("**"+user()["name"]+"**"); st.caption(user()["role"])
        if st.button("Sign out",use_container_width=True):
            st.session_state.pop("user",None); st.rerun()
    else: st.caption("Public visitor")
    st.divider(); st.caption("ACADEMIC DEMO ONLY")
    st.caption("Not connected to real emergency services.")

if page=="Citizen Portal": citizen()
elif page=="DSA Laboratory": dsa_lab()
elif page=="Overview":
    if user(): overview()
    else: login()
elif page=="Incident Management":
    if user(): manage_incidents()
    else: st.warning("Sign in to access operations."); login()
elif page=="Resources": resources_page()
elif page=="Database Explorer":
    if user(): database_page()
    else: st.warning("Sign in to access the database explorer."); login()
