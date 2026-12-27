"""FlowChain local server. Browser demo is intentionally separate from server auth."""
from __future__ import annotations
import hashlib, hmac, json, os, re, secrets, sqlite3, time
from datetime import datetime, timezone
from pathlib import Path
from contextlib import contextmanager
from collections import defaultdict, deque
from threading import Lock
from fastapi import FastAPI, HTTPException, Request, Response, Body
from fastapi.staticfiles import StaticFiles
from fastapi.responses import JSONResponse

ROOT=Path(__file__).resolve().parent
DB=Path(os.environ.get("FLOWCHAIN_DB",str(ROOT/"data"/"flowchain.sqlite")))
SEED=json.loads((ROOT/"static"/"seed.json").read_text())
COOKIE="flowchain_session"
TTL=8*3600
ROLE_NAMES={"admin":"System administrator","manager":"Operations manager","engineer":"Maintenance engineer","procurement":"Procurement specialist","executive":"Executive viewer"}
READ={
"admin": {"assets","maintenance","suppliers","inventory","requests","analytics","access","audit"},
"manager":{"assets","maintenance","suppliers","inventory","requests","analytics"},
"engineer":{"assets","maintenance","inventory","requests"},
"procurement":{"suppliers","inventory","requests"},
"executive":{"analytics"},
}
WRITE={
"admin":{"asset.create","asset.status","maintenance.create","maintenance.status","supplier.create","supplier.status","inventory.adjust","request.create","request.status","access.review"},
"manager":{"asset.status","maintenance.create","maintenance.status","request.create","request.status"},
"engineer":{"maintenance.create","maintenance.status","request.create"},
"procurement":{"supplier.create","supplier.status","inventory.adjust","request.create"},
"executive":set(),
}
SCHEMA="""
CREATE TABLE IF NOT EXISTS workspaces (id TEXT PRIMARY KEY, mode TEXT NOT NULL CHECK(mode IN ('demo','local')), created TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS users (id TEXT PRIMARY KEY, workspace TEXT NOT NULL REFERENCES workspaces(id), name TEXT NOT NULL,email TEXT NOT NULL,
 password_hash TEXT NOT NULL, role TEXT NOT NULL, status TEXT NOT NULL CHECK(status IN ('Pending','Approved','Rejected','Disabled')), created TEXT NOT NULL,
 UNIQUE(workspace,email));
CREATE TABLE IF NOT EXISTS sessions (token_hash TEXT PRIMARY KEY, user_id TEXT NOT NULL REFERENCES users(id), csrf TEXT NOT NULL, expires INTEGER NOT NULL);
CREATE TABLE IF NOT EXISTS entities (workspace TEXT NOT NULL REFERENCES workspaces(id), kind TEXT NOT NULL, id TEXT NOT NULL, payload TEXT NOT NULL,
 PRIMARY KEY(workspace,kind,id));
CREATE TABLE IF NOT EXISTS audit (id TEXT PRIMARY KEY, workspace TEXT NOT NULL REFERENCES workspaces(id), actor TEXT NOT NULL, event TEXT NOT NULL, entity TEXT NOT NULL, detail TEXT NOT NULL, time TEXT NOT NULL);
CREATE INDEX IF NOT EXISTS audit_workspace_time ON audit(workspace,time);
"""
def now(): return datetime.now(timezone.utc).isoformat(timespec='seconds')
def uid(prefix): return prefix+"-"+secrets.token_hex(5).upper()
def fail(code,detail): raise HTTPException(code,detail)
def sha(s): return hashlib.sha256(s.encode()).hexdigest()
def password_hash(p):
    salt=secrets.token_hex(16)
    d=hashlib.pbkdf2_hmac("sha256",p.encode(),bytes.fromhex(salt),600_000)
    return "pbkdf2_sha256$600000$"+salt+"$"+d.hex()
def password_ok(p,stored):
    if not stored.startswith("pbkdf2_sha256$"): return False
    try:
        _,iterations,salt,expected=stored.split("$")
        value=hashlib.pbkdf2_hmac("sha256",p.encode(),bytes.fromhex(salt),int(iterations)).hex()
        return hmac.compare_digest(value,expected)
    except (ValueError,TypeError): return False
@contextmanager
def db():
    DB.parent.mkdir(parents=True,exist_ok=True)
    c=sqlite3.connect(DB,timeout=15,isolation_level="DEFERRED")
    c.row_factory=sqlite3.Row
    c.execute("PRAGMA foreign_keys=ON")
    c.execute("PRAGMA busy_timeout=15000")
    try:
        with c: yield c
    finally: c.close()
def log(c,w,actor,event,entity,detail):
    c.execute("INSERT INTO audit VALUES (?,?,?,?,?,?,?)",(uid("EVT"),w,actor,event,entity,detail,now()))
def record_save(c,w,kind,record):
    c.execute("INSERT INTO entities VALUES (?,?,?,?) ON CONFLICT(workspace,kind,id) DO UPDATE SET payload=excluded.payload",
              (w,kind,record["id"],json.dumps(record,separators=(",",":"))))
def list_records(c,w,kind):
    return [json.loads(r["payload"]) for r in c.execute("SELECT payload FROM entities WHERE workspace=? AND kind=? ORDER BY id",(w,kind))]
def record_get(c,w,kind,rid):
    row=c.execute("SELECT payload FROM entities WHERE workspace=? AND kind=? AND id=?",(w,kind,rid)).fetchone()
    if not row: fail(404,"Record not found in this workspace.")
    return json.loads(row["payload"])
def seed_workspace(c,w,mode):
    c.execute("INSERT INTO workspaces VALUES (?,?,?)",(w,mode,now()))
    for kind,records in SEED.items():
        if kind=="observations": continue
        for rec in records: record_save(c,w,kind,rec)
    log(c,w,"System","WORKSPACE_CREATED",w,"Synthetic operational sample loaded")
def provision_demo(c,w):
    for role,label in ROLE_NAMES.items():
        c.execute("INSERT INTO users VALUES (?,?,?,?,?,?,?,?)",(uid("USR"),w,label,f"{role}@demo.example.test","!",role,"Approved",now()))
    c.execute("INSERT INTO users VALUES (?,?,?,?,?,?,?,?)",(uid("USR"),w,"Sample access applicant","applicant@demo.example.test","!","engineer","Pending",now()))
def init_db():
    with db() as c:
        c.executescript(SCHEMA)
        c.execute("PRAGMA journal_mode=WAL")
        if not c.execute("SELECT id FROM workspaces WHERE id='local'").fetchone():
            seed_workspace(c,"local","local")
        admin=c.execute("SELECT id FROM users WHERE workspace='local' AND role='admin'").fetchone()
        p=os.environ.get("FLOWCHAIN_ADMIN_PASSWORD")
        if not admin and p:
            if len(p)<12 or len(p)>128: raise RuntimeError("FLOWCHAIN_ADMIN_PASSWORD must be 12–128 characters.")
            email=os.environ.get("FLOWCHAIN_ADMIN_EMAIL","admin@flowchain.example.test").strip().lower()
            c.execute("INSERT INTO users VALUES (?,?,?,?,?,?,?,?)",(uid("USR"),"local","System administrator",email,password_hash(p),"admin","Approved",now()))
init_db()
app=FastAPI(title="FlowChain",version="2.0",docs_url=None,redoc_url=None,openapi_url=None)
@app.middleware("http")
async def secure_headers(request,call_next):
    response=await call_next(request)
    response.headers["X-Content-Type-Options"]="nosniff"
    response.headers["Referrer-Policy"]="same-origin"
    response.headers["X-Frame-Options"]="DENY"
    response.headers["Content-Security-Policy"]="default-src 'self'; img-src 'self' data:; font-src 'self'; style-src 'self' 'unsafe-inline'; script-src 'self'; connect-src 'self'; frame-ancestors 'none'; base-uri 'self'; form-action 'self'"
    if request.url.path.startswith("/api/"): response.headers["Cache-Control"]="no-store"
    return response
def origin_check(request):
    origin=request.headers.get("origin")
    if origin:
        permitted={f"{request.url.scheme}://{request.url.netloc}"}
        configured=os.environ.get("FLOWCHAIN_ORIGIN")
        if configured: permitted.add(configured.rstrip("/"))
        if origin not in permitted: fail(403,"Invalid request origin.")
def user_from(c,request,required=True,mutation=False):
    token=request.cookies.get(COOKIE)
    row=None
    if token:
        row=c.execute("""SELECT u.*,s.csrf,s.token_hash,w.mode FROM sessions s JOIN users u ON s.user_id=u.id
            JOIN workspaces w ON w.id=u.workspace WHERE s.token_hash=? AND s.expires>? AND u.status='Approved'""",(sha(token),int(time.time()))).fetchone()
    if not row:
        if required: fail(401,"Please sign in.")
        return None
    if mutation:
        origin_check(request)
        check=request.headers.get("x-csrf-token","")
        if not hmac.compare_digest(check,row["csrf"]): fail(403,"Invalid request token.")
    return row
def public_user(row):
    return {k:row[k] for k in ("id","name","email","role","status","mode")}|{"roleName":ROLE_NAMES[row["role"]],"csrf":row["csrf"],"permissions":sorted(READ[row["role"]]),"actions":sorted(WRITE[row["role"]])}
def new_session(c,response,request,user_id):
    token=secrets.token_urlsafe(36); csrf=secrets.token_urlsafe(28)
    old=request.cookies.get(COOKIE)
    if old: c.execute("DELETE FROM sessions WHERE token_hash=?",(sha(old),))
    c.execute("DELETE FROM sessions WHERE expires<=?",(int(time.time()),))
    c.execute("INSERT INTO sessions VALUES (?,?,?,?)",(sha(token),user_id,csrf,int(time.time())+TTL))
    response.set_cookie(COOKIE,token,max_age=TTL,httponly=True,samesite="strict",secure=os.environ.get("FLOWCHAIN_SECURE_COOKIE")=="1" or request.url.scheme=="https",path="/")
    row=c.execute("SELECT u.*,w.mode,? AS csrf FROM users u JOIN workspaces w ON w.id=u.workspace WHERE u.id=?",(csrf,user_id)).fetchone()
    return public_user(row)
def str_field(data,k,minlen=1,maxlen=140,default=None):
    val=data.get(k,default)
    if not isinstance(val,str) or not minlen<=len(val.strip())<=maxlen: fail(422,f"Invalid {k}.")
    return val.strip()
def password_field(data,minimum):
    val=data.get("password")
    if not isinstance(val,str) or not minimum<=len(val)<=128: fail(422,"Invalid password length.")
    return val
def enum_field(data,k,values):
    val=data.get(k)
    if val not in values: fail(422,f"Invalid {k}.")
    return val
def int_field(data,k,lo,hi):
    val=data.get(k)
    if isinstance(val,bool) or not isinstance(val,int) or not lo<=val<=hi: fail(422,f"Invalid {k}.")
    return val
def date_field(data,k):
    d=str_field(data,k,10,10)
    try: datetime.fromisoformat(d)
    except ValueError: fail(422,"Invalid date.")
    return d
def email_field(data):
    val=str_field(data,"email",5,180).lower()
    if not re.fullmatch(r"[^\s@]+@[^\s@]+\.[^\s@]+",val): fail(422,"Enter a valid email address.")
    return val
_attempts=defaultdict(deque); _attempt_lock=Lock()
def throttle(request,kind,max_attempts=12):
    key=(kind,request.client.host if request.client else "local")
    t=time.monotonic()
    with _attempt_lock:
        q=_attempts[key]
        while q and t-q[0]>300: q.popleft()
        if len(q)>=max_attempts: fail(429,"Too many attempts. Try again later.")
        q.append(t)
@app.get("/api/health")
def health():
    with db() as c:
        local_ready=bool(c.execute("SELECT 1 FROM users WHERE workspace='local' AND role='admin' AND status='Approved'").fetchone())
    return {"mode":"server","version":"2.0","localRegistrationEnabled":local_ready}
@app.get("/api/session")
def session(request:Request):
    with db() as c: return {"user":public_user(user_from(c,request))}
@app.post("/api/demo")
def demo(request:Request,response:Response,data:dict=Body(...)):
    origin_check(request);role=enum_field(data,"role",ROLE_NAMES)
    with db() as c:
        current=user_from(c,request,required=False)
        if current:
            if current["mode"]!="demo": fail(409,"Sign out before opening a demo workspace.")
            user_from(c,request,mutation=True);w=current["workspace"]
        else:
            throttle(request,"demo",60); w=uid("DEMO");seed_workspace(c,w,"demo");provision_demo(c,w)
        row=c.execute("SELECT * FROM users WHERE workspace=? AND email=? AND status='Approved'",(w,f"{role}@demo.example.test")).fetchone()
        if not row: fail(403,"This demo role is not available.")
        log(c,w,row["name"],"DEMO_SESSION",row["id"],"Role selected in isolated demo workspace")
        return {"user":new_session(c,response,request,row["id"])}
@app.post("/api/auth/register")
def register(request:Request,data:dict=Body(...)):
    origin_check(request);throttle(request,"register")
    email=email_field(data);name=str_field(data,"name",2,80);password=password_field(data,12)
    with db() as c:
        if not c.execute("SELECT 1 FROM users WHERE workspace='local' AND role='admin' AND status='Approved'").fetchone(): fail(503,"Local administrator has not been configured.")
        if c.execute("SELECT id FROM users WHERE workspace='local' AND email=?",(email,)).fetchone(): fail(409,"An account or access request already exists.")
        rid=uid("USR")
        c.execute("INSERT INTO users VALUES (?,?,?,?,?,?,?,?)",(rid,"local",name,email,password_hash(password),"engineer","Pending",now()))
        log(c,"local",name,"ACCESS_REQUESTED",rid,"New account awaiting administrator review")
        return {"status":"Pending","message":"Access request submitted. An administrator must approve it."}
@app.post("/api/auth/login")
def login(request:Request,response:Response,data:dict=Body(...)):
    origin_check(request);throttle(request,"login")
    email=email_field(data);passw=password_field(data,1)
    with db() as c:
        row=c.execute("SELECT * FROM users WHERE workspace='local' AND email=?",(email,)).fetchone()
        if not row or not password_ok(passw,row["password_hash"]): fail(401,"Incorrect email or password.")
        if row["status"]!="Approved": fail(403,"Account access is not approved.")
        log(c,"local",row["name"],"SIGNED_IN",row["id"],"Authenticated account session")
        return {"user":new_session(c,response,request,row["id"])}
@app.post("/api/auth/logout")
def logout(request:Request,response:Response):
    with db() as c:
        row=user_from(c,request,mutation=True)
        c.execute("DELETE FROM sessions WHERE token_hash=?",(row["token_hash"],))
        log(c,row["workspace"],row["name"],"SIGNED_OUT",row["id"],"Session ended")
    response.delete_cookie(COOKIE,path="/")
    return {"ok":True}

def observed_summary():
    obs=SEED["observations"];zones={};months={}
    for x in obs:
        z=zones.setdefault(x["zone"],{"name":x["zone"],"records":0,"downtime":0,"effSum":0,"cost":0,"riskSum":0})
        z["records"]+=1;z["downtime"]+=x["downtime"];z["effSum"]+=x["efficiency"];z["riskSum"]+=x["risk"];z["cost"]+=x["repairCost"]
        m=months.setdefault(x["date"][:7],{"name":x["date"][:7],"downtime":0,"cost":0});m["downtime"]+=x["downtime"];m["cost"]+=x["repairCost"]
    return {"records":len(obs),"assets":len({x["asset"] for x in obs}),"downtime":sum(x["downtime"] for x in obs),"efficiency":sum(x["efficiency"] for x in obs)/len(obs),
            "risk":sum(x["risk"] for x in obs)/len(obs),"cost":sum(x["repairCost"] for x in obs),"loss":sum(x["loss"] for x in obs),
            "zones":[z|{"efficiency":z["effSum"]/z["records"],"risk":z["riskSum"]/z["records"]} for z in zones.values()],
            "months":sorted(months.values(),key=lambda x:x["name"]),"start":min(x["date"] for x in obs),"end":max(x["date"] for x in obs)}
SUMMARY=observed_summary()
@app.get("/api/state")
def state(request:Request):
    with db() as c:
        u=user_from(c,request);w=u["workspace"];role=u["role"];permissions=READ[role]
        res={"user":public_user(u),"summary":SUMMARY,"workspaceMode":u["mode"]}
        for k in ("assets","maintenance","suppliers","inventory","requests"):
            if k in permissions:
                records=list_records(c,w,k)
                if k=="requests" and role not in ("admin","manager"):
                    records=[r for r in records if r.get("ownerId")==u["id"] or (u["mode"]=="demo" and not r.get("ownerId") and r.get("owner","").lower()==ROLE_NAMES[role].lower())]
                res[k]=records
        if "analytics" in permissions: res["observations"]=SEED["observations"]
        if "access" in permissions:
            res["users"]=[dict(r) for r in c.execute("SELECT id,name,email,role,status,created FROM users WHERE workspace=? ORDER BY created DESC",(w,))]
        if "audit" in permissions:
            res["audit"]=[dict(r) for r in c.execute("SELECT id,actor,event,entity,detail,time FROM audit WHERE workspace=? ORDER BY time DESC,rowid DESC LIMIT 200",(w,))]
        return res
ZONES=sorted({x["zone"] for x in SEED["observations"]})
CATEGORIES=sorted({x["category"] for x in SEED["observations"]})
PRIORITIES=["Low","Medium","High","Critical"]
STATUS_TRANSITIONS={"Submitted":{"In review","Rejected"},"In review":{"Approved","Rejected"},"Approved":{"Completed"},"Completed":set(),"Rejected":set()}
MAINT_TRANSITIONS={"Open":{"Scheduled","In progress","Cancelled"},"Scheduled":{"In progress","Cancelled"},"In progress":{"Completed","Cancelled"},"Completed":set(),"Cancelled":set()}
@app.post("/api/action")
def action(request:Request,data:dict=Body(...)):
    a=str_field(data,"action",3,60); payload=data.get("payload",{})
    if not isinstance(payload,dict): fail(422,"Invalid payload.")
    with db() as c:
        u=user_from(c,request,mutation=True);w=u["workspace"];role=u["role"]
        if a not in WRITE[role]: fail(403,"Your role is not allowed to perform this action.")
        kind="";rec={};detail=a
        if a=="asset.create":
            kind="assets";rid=uid("AST")
            rec={"id":rid,"name":str_field(payload,"name",2,90),"category":enum_field(payload,"category",CATEGORIES),"zone":enum_field(payload,"zone",ZONES),"status":"Operational","risk":None,"efficiency":None,"lastObservation":None}
        elif a=="asset.status":
            kind="assets";rec=record_get(c,w,kind,str_field(payload,"id",1,40));rec["status"]=enum_field(payload,"status",["Operational","Review required","Maintenance","Offline"]);detail="Asset status: "+rec["status"]
        elif a=="maintenance.create":
            kind="maintenance";asset=str_field(payload,"asset",1,40);record_get(c,w,"assets",asset)
            rec={"id":uid("WO"),"asset":asset,"title":str_field(payload,"title",3,120),"type":enum_field(payload,"type",["Preventive","Corrective"]),"priority":enum_field(payload,"priority",PRIORITIES),"status":"Open","due":date_field(payload,"due"),"assignee":str_field(payload,"assignee",2,80)}
        elif a=="maintenance.status":
            kind="maintenance";rec=record_get(c,w,kind,str_field(payload,"id",1,40));st=enum_field(payload,"status",list(MAINT_TRANSITIONS))
            if st not in MAINT_TRANSITIONS.get(rec["status"],set()): fail(409,"Invalid work-order transition.")
            rec["status"]=st;detail="Work order: "+st
        elif a=="supplier.create":
            kind="suppliers";rec={"id":uid("SUP"),"name":str_field(payload,"name",2,90),"category":str_field(payload,"category",2,90),"region":enum_field(payload,"region",["Western","Eastern","Central","Northern","Southern"]),"status":"Under review","delivery":None,"lead":None,"risk":"Medium"}
        elif a=="supplier.status":
            kind="suppliers";rec=record_get(c,w,kind,str_field(payload,"id",1,40));rec["status"]=enum_field(payload,"status",["Approved","Under review","Suspended"]);detail="Supplier: "+rec["status"]
        elif a=="inventory.adjust":
            kind="inventory";rec=record_get(c,w,kind,str_field(payload,"id",1,40));old=rec["stock"];change=int_field(payload,"change",-100000,100000)
            if change==0 or old+change<0: fail(422,"Adjustment must be non-zero and cannot produce negative stock.")
            reason=str_field(payload,"reason",3,120);rec["stock"]=old+change;detail=f"Stock {old} → {rec['stock']}: {reason}"
        elif a=="request.create":
            kind="requests";rec={"id":uid("REQ"),"title":str_field(payload,"title",3,120),"type":enum_field(payload,"type",["Maintenance","Inventory","Supplier","Operations"]),"priority":enum_field(payload,"priority",PRIORITIES),"status":"Submitted","owner":u["name"],"ownerId":u["id"],"date":now()[:10],"description":str_field(payload,"description",3,500)}
        elif a=="request.status":
            kind="requests";rec=record_get(c,w,kind,str_field(payload,"id",1,40));st=enum_field(payload,"status",list(STATUS_TRANSITIONS))
            if st not in STATUS_TRANSITIONS.get(rec["status"],set()): fail(409,"Invalid request transition.")
            rec["status"]=st;detail="Request: "+st
        elif a=="access.review":
            rid=str_field(payload,"id",1,40);target=c.execute("SELECT * FROM users WHERE workspace=? AND id=?",(w,rid)).fetchone()
            if not target: fail(404,"Account not found.")
            if rid==u["id"]: fail(409,"You cannot change your own access.")
            if target["email"].endswith("@demo.example.test") and target["email"].split("@")[0] in ROLE_NAMES: fail(409,"Built-in demo identities cannot be changed.")
            st=enum_field(payload,"status",["Approved","Rejected","Disabled"])
            if target["status"]=="Pending" and st not in ("Approved","Rejected"): fail(409,"Pending applications must be approved or rejected.")
            if target["status"]!="Pending" and st=="Rejected": fail(409,"Only pending applications can be rejected.")
            newrole=enum_field(payload,"role",ROLE_NAMES)
            c.execute("UPDATE users SET status=?,role=? WHERE workspace=? AND id=?",(st,newrole,w,rid))
            c.execute("DELETE FROM sessions WHERE user_id=?",(rid,))
            log(c,w,u["name"],"ACCESS_"+st.upper(),rid,"Assigned role: "+newrole)
            return {"ok":True,"message":"Access updated."}
        if not kind: fail(422,"Unknown action.")
        record_save(c,w,kind,rec);log(c,w,u["name"],a.upper().replace(".","_"),rec["id"],detail)
        return {"ok":True,"record":rec}
app.mount("/",StaticFiles(directory=ROOT/"static",html=True),name="frontend")
