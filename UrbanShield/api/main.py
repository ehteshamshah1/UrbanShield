"""UrbanShield demo operations API. Never use for real emergency dispatch."""
import os, sqlite3, secrets, time
from pathlib import Path
from datetime import datetime, timezone
from typing import Optional
from collections import defaultdict, deque
from fastapi import FastAPI, HTTPException, Header, Request
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

DB=Path(os.getenv("URBANSHIELD_DB",Path(__file__).resolve().parents[1]/"urbanshield.db"))
app=FastAPI(title="UrbanShield Operations API",version="1.0")
app.add_middleware(CORSMiddleware,allow_origins=os.getenv("CORS_ORIGINS","http://localhost:5173").split(","),allow_methods=["*"],allow_headers=["*"])
TOKENS={}
LOGIN_ATTEMPTS=defaultdict(deque)
PUBLIC_REPORTS=defaultdict(deque)
PUBLIC_TRACKS=defaultdict(deque)
TOKEN_TTL_SECONDS=8*60*60
def client_key(request:Request):
 return request.client.host if request.client else "unknown"
def enforce_window(store,key,limit,window,message):
 now=time.time();events=store[key]
 while events and now-events[0]>=window:events.popleft()
 if len(events)>=limit:raise HTTPException(429,message)
 events.append(now)

@app.middleware("http")
async def security_headers(request:Request,call_next):
 response=await call_next(request)
 response.headers["X-Content-Type-Options"]="nosniff"
 response.headers["X-Frame-Options"]="DENY"
 response.headers["Referrer-Policy"]="strict-origin-when-cross-origin"
 response.headers["Permissions-Policy"]="geolocation=(self), camera=(), microphone=()"
 return response

PRODUCTION=os.getenv("APP_ENV","development").lower()=="production"
USERS={"admin":(os.getenv("ADMIN_PASSWORD","" if PRODUCTION else "Shield@2026"),"System Administrator","Administrator"),"dispatcher":(os.getenv("DISPATCHER_PASSWORD","" if PRODUCTION else "Dispatch@2026"),"Operations Dispatcher","Dispatcher"),"responder":(os.getenv("RESPONDER_PASSWORD","" if PRODUCTION else "Rescue@2026"),"Field Responder","Responder")}
def db():
 c=sqlite3.connect(DB);c.row_factory=sqlite3.Row;return c
def stamp():return datetime.now(timezone.utc).isoformat()
def init():
 with db() as c:
  c.executescript("""CREATE TABLE IF NOT EXISTS incidents(id TEXT PRIMARY KEY,title TEXT,type TEXT,severity TEXT,status TEXT,location TEXT,description TEXT,reported_by TEXT,assigned_unit TEXT,created_at TEXT,updated_at TEXT);
  CREATE TABLE IF NOT EXISTS resources(id TEXT PRIMARY KEY,name TEXT,type TEXT,zone TEXT,status TEXT,contact TEXT);
  CREATE TABLE IF NOT EXISTS hospitals(id INTEGER PRIMARY KEY,name TEXT,zone TEXT,specialties TEXT,status TEXT,capacity_note TEXT);
  CREATE TABLE IF NOT EXISTS audit(id INTEGER PRIMARY KEY AUTOINCREMENT,incident_id TEXT,actor TEXT,action TEXT,detail TEXT,created_at TEXT);""")
  cols={r["name"] for r in c.execute("PRAGMA table_info(incidents)")}
  if "reporter_phone" not in cols:c.execute("ALTER TABLE incidents ADD COLUMN reporter_phone TEXT")
  if "workflow_stage" not in cols:c.execute("ALTER TABLE incidents ADD COLUMN workflow_stage TEXT DEFAULT 'Intake'")
  if not c.execute("SELECT COUNT(*) FROM resources").fetchone()[0]:
   c.executemany("INSERT INTO resources VALUES(?,?,?,?,?,?)",[("AMB-01","Ambulance 01","Ambulance","Saddar","Available","1122"),("AMB-02","Ambulance 02","Ambulance","Clifton","Available","1122"),("FIR-01","Fire Unit 01","Fire","Korangi","Available","16"),("POL-01","Police Unit 01","Police","Gulshan","Available","15"),("RES-01","Rescue Team 01","Rescue","Malir","Busy","1122"),("AMB-03","Ambulance 03","Ambulance","Gulshan","Maintenance","1122")])
  if not c.execute("SELECT COUNT(*) FROM hospitals").fetchone()[0]:
   c.executemany("INSERT INTO hospitals VALUES(?,?,?,?,?,?)",[(101,"City Care Hospital","Saddar","Emergency, General","Listed","Capacity not verified"),(104,"Coastal Medical Centre","Clifton","General, Trauma","Listed","Capacity not verified"),(109,"DHA Emergency Hospital","DHA","Emergency","Listed","Capacity not verified"),(115,"PECHS Community Hospital","PECHS","General","Listed","Capacity not verified"),(121,"Gulshan Medical Complex","Gulshan","Emergency, General","Listed","Capacity not verified"),(130,"Malir District Hospital","Malir","General","Listed","Capacity not verified")])
init()
def auth(h:Optional[str]):
 t=(h or "").replace("Bearer ","")
 session=TOKENS.get(t)
 if not session:raise HTTPException(401,"Sign in required")
 if session.get("expires_at",0)<=time.time():
  TOKENS.pop(t,None)
  raise HTTPException(401,"Session expired. Please sign in again.")
 return session
def log(c,i,u,a,d):c.execute("INSERT INTO audit(incident_id,actor,action,detail,created_at) VALUES(?,?,?,?,?)",(i,u["name"],a,d,stamp()))
class Login(BaseModel):username:str;password:str
class NewIncident(BaseModel):
 title:str=Field(min_length=3,max_length=120);type:str;severity:str;location:str;description:str=""
class PatchIncident(BaseModel):
 status:Optional[str]=None;assigned_unit:Optional[str]=None;severity:Optional[str]=None;description:Optional[str]=None
@app.get("/api/health")
def health():return {"status":"ok","mode":"DEMO"}
@app.post("/api/auth/login")
def login(x:Login,request:Request):
 key=client_key(request);enforce_window(LOGIN_ATTEMPTS,key,12,900,"Too many sign-in attempts. Try again in 15 minutes.");u=USERS.get(x.username.lower())
 if not u or not secrets.compare_digest(u[0],x.password):raise HTTPException(401,"Invalid username or password")
 t=secrets.token_urlsafe(32);TOKENS[t]={"username":x.username.lower(),"name":u[1],"role":u[2],"expires_at":time.time()+TOKEN_TTL_SECONDS}
 return {"token":t,"user":TOKENS[t]}
@app.get("/api/auth/me")
def me(authorization:Optional[str]=Header(None)):return auth(authorization)
@app.get("/api/overview")
def overview(authorization:Optional[str]=Header(None)):
 auth(authorization)
 with db() as c:
  rows=c.execute("SELECT status,severity,COUNT(*) n FROM incidents GROUP BY status,severity").fetchall()
  recent=c.execute("SELECT * FROM incidents ORDER BY created_at DESC LIMIT 6").fetchall()
  resources=c.execute("SELECT status,COUNT(*) n FROM resources GROUP BY status").fetchall()
  return {"incidents":sum(x["n"] for x in rows),"active":sum(x["n"] for x in rows if x["status"] not in ("Resolved","Closed")),"critical":sum(x["n"] for x in rows if x["severity"]=="Critical" and x["status"] not in ("Resolved","Closed")),"resources":[dict(x) for x in resources],"recent":[dict(x) for x in recent],"by_status":[dict(x) for x in rows]}
@app.get("/api/incidents")
def incidents(authorization:Optional[str]=Header(None)):
 auth(authorization)
 with db() as c:return [dict(x) for x in c.execute("SELECT * FROM incidents ORDER BY created_at DESC")]
@app.post("/api/incidents")
def create(x:NewIncident,authorization:Optional[str]=Header(None)):
 u=auth(authorization);i="INC-"+secrets.token_hex(3).upper();t=stamp()
 with db() as c:
  c.execute("INSERT INTO incidents(id,title,type,severity,status,location,description,reported_by,assigned_unit,created_at,updated_at) VALUES(?,?,?,?,?,?,?,?,?,?,?)",(i,x.title,x.type,x.severity,"Reported",x.location,x.description,u["name"],None,t,t));log(c,i,u,"Incident reported",x.title)
 return {"id":i,"message":"Incident created"}
@app.patch("/api/incidents/{iid}")
def patch(iid:str,x:PatchIncident,authorization:Optional[str]=Header(None)):
 u=auth(authorization);v=x.model_dump(exclude_none=True)
 if u["role"] not in {"Administrator","Dispatcher"}:raise HTTPException(403,"Dispatcher authorization required")
 if "status" in v:raise HTTPException(400,"Use the verification and dispatch workflow to change incident status")
 if not v:raise HTTPException(400,"No changes supplied")
 if "status" in v and v["status"] not in ["Reported","Verified","Dispatched","On Scene","Resolved","Closed"]:raise HTTPException(400,"Invalid status")
 with db() as c:
  if not c.execute("SELECT id FROM incidents WHERE id=?",(iid,)).fetchone():raise HTTPException(404,"Incident not found")
  c.execute("UPDATE incidents SET "+",".join(k+"=?" for k in v)+",updated_at=? WHERE id=?",[*v.values(),stamp(),iid]);log(c,iid,u,"Incident updated",str(v))
 return {"message":"Incident updated"}
@app.get("/api/resources")
def resources(authorization:Optional[str]=Header(None)):
 auth(authorization)
 with db() as c:return [dict(x) for x in c.execute("SELECT * FROM resources ORDER BY type,name")]
@app.patch("/api/resources/{rid}")
def resource(rid:str,status:str,authorization:Optional[str]=Header(None)):
 u=auth(authorization)
 if u["role"] not in {"Administrator","Dispatcher"}:raise HTTPException(403,"Dispatcher authorization required")
 if status not in ["Available","Busy","Maintenance"]:raise HTTPException(400,"Invalid status")
 with db() as c:
  if not c.execute("UPDATE resources SET status=? WHERE id=?",(status,rid)).rowcount:raise HTTPException(404,"Resource not found")
 return {"message":"Updated"}
@app.get("/api/hospitals")
def hospitals(authorization:Optional[str]=Header(None)):
 auth(authorization)
 with db() as c:return [dict(x) for x in c.execute("SELECT * FROM hospitals ORDER BY name")]
@app.get("/api/audit")
def audit(authorization:Optional[str]=Header(None)):
 auth(authorization)
 with db() as c:return [dict(x) for x in c.execute("SELECT * FROM audit ORDER BY id DESC LIMIT 100")]
@app.get("/api/route")
def route(start:str,end:str,authorization:Optional[str]=Header(None)):
 auth(authorization)
 from backend.data import ROADS
 from backend.algorithms.graph import Graph
 g=Graph()
 for a,b,w in ROADS:g.add_edge(a,b,w)
 d,p=g.dijkstra(start,end)
 if not p:raise HTTPException(404,"No route in demonstration network")
 return {"minutes":d,"path":p,"source":"Illustrative academic road network"}


class CitizenReport(BaseModel):
 reporter_name:str=Field(min_length=2,max_length=80)
 phone:str=Field(min_length=7,max_length=24)
 title:str=Field(min_length=3,max_length=120)
 type:str
 location:str=Field(min_length=2,max_length=160)
 description:str=Field(min_length=5,max_length=1200)

@app.post("/api/public/reports")
def citizen_report(x:CitizenReport):
 allowed={"Medical","Road Accident","Fire","Flood","Rescue","Other"}
 if x.type not in allowed:raise HTTPException(400,"Invalid incident type")
 i="CIT-"+secrets.token_hex(4).upper();t=stamp()
 with db() as c:
  c.execute("INSERT INTO incidents(id,title,type,severity,status,location,description,reported_by,assigned_unit,created_at,updated_at,reporter_phone) VALUES(?,?,?,?,?,?,?,?,?,?,?,?)",
   (i,x.title,x.type,"Medium","Reported",x.location,x.description,x.reporter_name,None,t,t,x.phone))
  c.execute("INSERT INTO audit(incident_id,actor,action,detail,created_at) VALUES(?,?,?,?,?)",(i,"Public Citizen","Citizen report submitted",x.title,t))
 return {"reference":i,"status":"Reported","message":"Your report has been submitted to the demonstration operations desk."}

@app.get("/api/public/reports/{reference}")
def track_citizen_report(reference:str,phone:str,request:Request):
 enforce_window(PUBLIC_TRACKS,client_key(request),15,900,"Too many tracking attempts. Please try again later.")
 with db() as c:
  row=c.execute("SELECT id,title,type,status,location,created_at,updated_at FROM incidents WHERE id=? AND reporter_phone=?",(reference.upper(),phone)).fetchone()
 if not row:raise HTTPException(404,"No report found for that reference and phone number")
 return dict(row)

@app.get("/api/public/hospitals")
def public_hospitals():
 with db() as c:
  return [dict(x) for x in c.execute("SELECT id,name,zone,specialties,capacity_note FROM hospitals ORDER BY name")]


# Extended incident intake, dispatch workflow and read-only DBMS explorer.
class CitizenReportV2(BaseModel):
 reporter_name:str=Field(min_length=2,max_length=80)
 phone:str=Field(min_length=7,max_length=24)
 title:str=Field(min_length=3,max_length=120)
 type:str
 location:str=Field(min_length=2,max_length=160)
 description:str=Field(min_length=5,max_length=2000)
 latitude:float
 longitude:float
 landmark:str=""
 occurred_at:str=""
 people_affected:int=Field(default=1,ge=0,le=1000)
 injuries:str=""
 hazards:str=""
 police_required:bool=False
 fir_status:str="Not applicable"
 fir_reference:str=""

@app.post("/api/public/reports/v2")
def citizen_report_v2(x:CitizenReportV2,request:Request):
 enforce_window(PUBLIC_REPORTS,client_key(request),5,900,"Too many reports from this network. Please try again later.")
 allowed={"Medical","Road Accident","Fire","Flood","Rescue","Other"}
 if x.type not in allowed:raise HTTPException(400,"Invalid incident type")
 if not (-90<=x.latitude<=90 and -180<=x.longitude<=180):raise HTTPException(400,"Invalid map coordinates")
 if x.fir_status not in {"Not applicable","Police requested","Reported to police","FIR registered"}:raise HTTPException(400,"Invalid police/FIR status")
 i="CIT-"+secrets.token_hex(4).upper();t=stamp()
 details={"description":x.description,"latitude":x.latitude,"longitude":x.longitude,"landmark":x.landmark,"occurred_at":x.occurred_at,"people_affected":x.people_affected,"injuries":x.injuries,"hazards":x.hazards,"police_required":x.police_required,"fir_status":x.fir_status,"fir_reference":x.fir_reference}
 import json
 with db() as c:
  cols={r["name"] for r in c.execute("PRAGMA table_info(incidents)")}
  for col,typ in [("latitude","REAL"),("longitude","REAL"),("landmark","TEXT"),("people_affected","INTEGER"),("police_required","INTEGER"),("fir_status","TEXT"),("fir_reference","TEXT"),("workflow_stage","TEXT")]:
   if col not in cols:c.execute(f"ALTER TABLE incidents ADD COLUMN {col} {typ}")
  c.execute("INSERT INTO incidents(id,title,type,severity,status,location,description,reported_by,assigned_unit,created_at,updated_at,reporter_phone,latitude,longitude,landmark,people_affected,police_required,fir_status,fir_reference,workflow_stage) VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)",
   (i,x.title,x.type,"Medium","Reported",x.location,json.dumps(details),x.reporter_name,None,t,t,x.phone,x.latitude,x.longitude,x.landmark,x.people_affected,int(x.police_required),x.fir_status,x.fir_reference,"Intake"))
  c.execute("INSERT INTO audit(incident_id,actor,action,detail,created_at) VALUES(?,?,?,?,?)",(i,"Public Citizen","Citizen report submitted",x.title,t))
 return {"reference":i,"status":"Reported","message":"Report submitted to the academic demonstration desk."}

class DispatchRequest(BaseModel):
 unit_id:str=Field(min_length=3,max_length=30)
 rationale:str=Field(min_length=8,max_length=500)
 priority_confirmation:bool=False

@app.post("/api/incidents/{iid}/dispatch")
def dispatch_incident(iid:str,x:DispatchRequest,authorization:Optional[str]=Header(None)):
 u=auth(authorization)
 if u["role"] not in {"Administrator","Dispatcher"}:raise HTTPException(403,"Dispatcher authorization required")
 if not x.priority_confirmation:raise HTTPException(400,"Confirm dispatch authorization before proceeding")
 with db() as c:
  incident=c.execute("SELECT * FROM incidents WHERE id=?",(iid,)).fetchone()
  if not incident:raise HTTPException(404,"Incident not found")
  if incident["status"]!="Verified":raise HTTPException(409,"Verify the incident before dispatch authorization")
  unit=c.execute("SELECT * FROM resources WHERE id=?",(x.unit_id,)).fetchone()
  if not unit:raise HTTPException(404,"Response unit not found")
  if unit["status"]!="Available":raise HTTPException(409,"Selected unit is not available")
  now=stamp()
  c.execute("UPDATE resources SET status='Busy' WHERE id=?",(x.unit_id,))
  c.execute("UPDATE incidents SET status='Dispatched',workflow_stage='Dispatched',assigned_unit=?,updated_at=? WHERE id=?",(x.unit_id,now,iid))
  c.execute("INSERT INTO audit(incident_id,actor,action,detail,created_at) VALUES(?,?,?,?,?)",(iid,u["name"],"Unit dispatched",f"{x.unit_id}: {x.rationale}",now))
 return {"message":"Dispatch recorded","incident_id":iid,"unit_id":x.unit_id,"status":"Dispatched","dispatched_at":now}

class WorkflowUpdate(BaseModel):
 stage:str
 notes:str=Field(min_length=3,max_length=1000)
 outcome:str=""

@app.post("/api/incidents/{iid}/workflow")
def update_workflow(iid:str,x:WorkflowUpdate,authorization:Optional[str]=Header(None)):
 u=auth(authorization)
 transitions={"Dispatched":{"Acknowledged"},"Acknowledged":{"En Route"},"En Route":{"On Scene"},"On Scene":{"Resolved"},"Resolved":{"Closed"}}
 if x.stage not in {"Acknowledged","En Route","On Scene","Resolved","Closed"}:raise HTTPException(400,"Unsupported workflow stage")
 with db() as c:
  row=c.execute("SELECT * FROM incidents WHERE id=?",(iid,)).fetchone()
  if not row:raise HTTPException(404,"Incident not found")
  current=row["workflow_stage"] if "workflow_stage" in row.keys() and row["workflow_stage"] else ("Dispatched" if row["status"]=="Dispatched" else "Intake")
  if x.stage not in transitions.get(current,set()):raise HTTPException(409,f"Invalid workflow transition: {current} → {x.stage}")
  if x.stage=="Closed" and u["role"] not in {"Administrator","Dispatcher"}:raise HTTPException(403,"Only a dispatcher can close a case")
  now=stamp();status={"On Scene":"On Scene","Resolved":"Resolved","Closed":"Closed"}.get(x.stage,row["status"])
  c.execute("UPDATE incidents SET workflow_stage=?,status=?,updated_at=? WHERE id=?",(x.stage,status,now,iid))
  c.execute("INSERT INTO audit(incident_id,actor,action,detail,created_at) VALUES(?,?,?,?,?)",(iid,u["name"],"Workflow: "+x.stage,x.notes+(" | Outcome: "+x.outcome if x.outcome else ""),now))
  if x.stage=="Closed" and row["assigned_unit"]:c.execute("UPDATE resources SET status='Available' WHERE id=?",(row["assigned_unit"],))
 return {"message":"Workflow stage recorded","stage":x.stage,"status":status,"updated_at":now}

@app.get("/api/incidents/{iid}/history")
def incident_history(iid:str,authorization:Optional[str]=Header(None)):
 auth(authorization)
 with db() as c:return [dict(r) for r in c.execute("SELECT actor,action,detail,created_at FROM audit WHERE incident_id=? ORDER BY id",(iid,))]

@app.get("/api/db/schema")
def db_schema(authorization:Optional[str]=Header(None)):
 u=auth(authorization)
 if u["role"]!="Administrator":raise HTTPException(403,"Administrator access required")
 with db() as c:
  names=[r["name"] for r in c.execute("SELECT name FROM sqlite_master WHERE type='table' AND name NOT LIKE 'sqlite_%' ORDER BY name")]
  return [{"table":n,"columns":[dict(x) for x in c.execute(f"PRAGMA table_info({n})")],"rows":c.execute(f"SELECT COUNT(*) FROM \"{n}\"").fetchone()[0]} for n in names]

class ReadQuery(BaseModel):
 sql:str=Field(min_length=6,max_length=2000)

@app.post("/api/db/query")
def db_query(x:ReadQuery,authorization:Optional[str]=Header(None)):
 u=auth(authorization)
 if u["role"]!="Administrator":raise HTTPException(403,"Administrator access required")
 statement=x.sql.strip()
 if not statement.lower().startswith(("select ","with ","pragma table_info")) or ";" in statement.rstrip(";"):
  raise HTTPException(400,"Only one read-only SELECT/WITH query is allowed")
 denied={"insert","update","delete","drop","alter","create","replace","attach","detach","vacuum","reindex"}
 if any(word in statement.lower().replace("("," ").replace(")"," ").split() for word in denied):
  raise HTTPException(400,"Write or schema-changing SQL is blocked")
 with db() as c:
  try:
   c.execute("PRAGMA query_only=ON")
   cur=c.execute(statement);rows=[dict(r) for r in cur.fetchmany(200)]
   return {"columns":[d[0] for d in cur.description or []],"rows":rows,"limited":len(rows)==200}
  except sqlite3.Error as e:raise HTTPException(400,str(e))

class VerifyRequest(BaseModel):
 notes:str=Field(min_length=5,max_length=500)
@app.post("/api/incidents/{iid}/verify")
def verify_incident(iid:str,x:VerifyRequest,authorization:Optional[str]=Header(None)):
 u=auth(authorization)
 if u["role"] not in {"Administrator","Dispatcher"}:raise HTTPException(403,"Dispatcher authorization required")
 with db() as c:
  row=c.execute("SELECT * FROM incidents WHERE id=?",(iid,)).fetchone()
  if not row:raise HTTPException(404,"Incident not found")
  if row["status"]!="Reported":raise HTTPException(409,"Only reported incidents can be verified")
  now=stamp();c.execute("UPDATE incidents SET status='Verified',workflow_stage='Verified',updated_at=? WHERE id=?",(now,iid))
  c.execute("INSERT INTO audit(incident_id,actor,action,detail,created_at) VALUES(?,?,?,?,?)",(iid,u["name"],"Incident verified",x.notes,now))
 return {"message":"Incident verified","status":"Verified"}

# Python-backed DSA laboratory endpoint. Algorithms execute on the API server.
@app.get("/api/dsa/lab")
def dsa_lab(start:str="Saddar",search:str="",authorization:Optional[str]=Header(None)):
    auth(authorization)
    from backend.algorithms.dsa_lab import BinaryMinHeap, build_incident_hash_table
    from backend.algorithms.graph import Graph
    from backend.structures.linked_list import SinglyLinkedList
    from backend.data import LOCATIONS, ROADS

    if start not in LOCATIONS:
        raise HTTPException(400,"Unknown graph start location")
    with db() as c:
        incidents_data=[dict(row) for row in c.execute("SELECT * FROM incidents ORDER BY created_at ASC")]
    heap=BinaryMinHeap()
    for incident in incidents_data:
        heap.push(incident)
    ordered=heap.ordered_items()

    hash_table=build_incident_hash_table(incidents_data)
    found=hash_table.get(search.strip().upper()) if search.strip() else None

    graph=Graph()
    for first,second,weight in ROADS:
        graph.add_edge(first,second,weight)

    chain=SinglyLinkedList()
    for incident in incidents_data:
        chain.append({"id":incident.get("id"),"title":incident.get("title"),"status":incident.get("status")})

    return {
        "incident_count":len(incidents_data),
        "priority_queue":ordered,
        "hash_buckets":hash_table.bucket_summary(),
        "hash_result":found,
        "bfs":graph.bfs(start),
        "dfs":graph.dfs(start),
        "graph_vertices":graph.vertices(),
        "linked_list":chain.to_list(),
        "complexities":{
            "heap":"Insert O(log n), peek O(1), remove O(log n)",
            "hash":"Average lookup O(1), worst-case O(n); separate chaining",
            "graph":"BFS O(V + E), DFS O(V + E)",
            "linked_list":"Append O(n) in this implementation; traversal O(n)"
        }
    }
