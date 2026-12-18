"""UrbanShield demo operations API. Never use for real emergency dispatch."""
import os, sqlite3, secrets
from pathlib import Path
from datetime import datetime, timezone
from typing import Optional
from fastapi import FastAPI, HTTPException, Header
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

DB=Path(os.getenv("URBANSHIELD_DB",Path(__file__).resolve().parents[1]/"urbanshield.db"))
app=FastAPI(title="UrbanShield Operations API",version="1.0")
app.add_middleware(CORSMiddleware,allow_origins=os.getenv("CORS_ORIGINS","http://localhost:5173").split(","),allow_methods=["*"],allow_headers=["*"])
TOKENS={}
USERS={"admin":("Shield@2026","System Administrator","Administrator"),"dispatcher":("Dispatch@2026","Operations Dispatcher","Dispatcher"),"responder":("Rescue@2026","Field Responder","Responder")}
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
  if not c.execute("SELECT COUNT(*) FROM resources").fetchone()[0]:
   c.executemany("INSERT INTO resources VALUES(?,?,?,?,?,?)",[("AMB-01","Ambulance 01","Ambulance","Saddar","Available","1122"),("AMB-02","Ambulance 02","Ambulance","Clifton","Available","1122"),("FIR-01","Fire Unit 01","Fire","Korangi","Available","16"),("POL-01","Police Unit 01","Police","Gulshan","Available","15"),("RES-01","Rescue Team 01","Rescue","Malir","Busy","1122"),("AMB-03","Ambulance 03","Ambulance","Gulshan","Maintenance","1122")])
  if not c.execute("SELECT COUNT(*) FROM hospitals").fetchone()[0]:
   c.executemany("INSERT INTO hospitals VALUES(?,?,?,?,?,?)",[(101,"City Care Hospital","Saddar","Emergency, General","Listed","Capacity not verified"),(104,"Coastal Medical Centre","Clifton","General, Trauma","Listed","Capacity not verified"),(109,"DHA Emergency Hospital","DHA","Emergency","Listed","Capacity not verified"),(115,"PECHS Community Hospital","PECHS","General","Listed","Capacity not verified"),(121,"Gulshan Medical Complex","Gulshan","Emergency, General","Listed","Capacity not verified"),(130,"Malir District Hospital","Malir","General","Listed","Capacity not verified")])
init()
def auth(h:Optional[str]):
 t=(h or "").replace("Bearer ","")
 if t not in TOKENS:raise HTTPException(401,"Sign in required")
 return TOKENS[t]
def log(c,i,u,a,d):c.execute("INSERT INTO audit(incident_id,actor,action,detail,created_at) VALUES(?,?,?,?,?)",(i,u["name"],a,d,stamp()))
class Login(BaseModel):username:str;password:str
class NewIncident(BaseModel):
 title:str=Field(min_length=3,max_length=120);type:str;severity:str;location:str;description:str=""
class PatchIncident(BaseModel):
 status:Optional[str]=None;assigned_unit:Optional[str]=None;severity:Optional[str]=None;description:Optional[str]=None
@app.get("/api/health")
def health():return {"status":"ok","mode":"DEMO"}
@app.post("/api/auth/login")
def login(x:Login):
 u=USERS.get(x.username.lower())
 if not u or not secrets.compare_digest(u[0],x.password):raise HTTPException(401,"Invalid username or password")
 t=secrets.token_urlsafe(32);TOKENS[t]={"username":x.username.lower(),"name":u[1],"role":u[2]}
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
 auth(authorization)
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
def track_citizen_report(reference:str,phone:str):
 with db() as c:
  row=c.execute("SELECT id,title,type,status,location,created_at,updated_at FROM incidents WHERE id=? AND reporter_phone=?",(reference.upper(),phone)).fetchone()
 if not row:raise HTTPException(404,"No report found for that reference and phone number")
 return dict(row)

@app.get("/api/public/hospitals")
def public_hospitals():
 with db() as c:
  return [dict(x) for x in c.execute("SELECT id,name,zone,specialties,capacity_note FROM hospitals ORDER BY name")]
