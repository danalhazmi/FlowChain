import os, tempfile, unittest, sys
from pathlib import Path
tmp=tempfile.TemporaryDirectory()
os.environ["FLOWCHAIN_DB"]=str(Path(tmp.name)/"tests.sqlite")
os.environ["FLOWCHAIN_ADMIN_PASSWORD"]="Test-only-password!2026"
os.environ["FLOWCHAIN_ADMIN_EMAIL"]="admin@example.test"
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from server import app
from fastapi.testclient import TestClient

class FlowChainTests(unittest.TestCase):
    def setUp(self): self.client=TestClient(app); self.user=None
    def post(self,path,payload,expected=200,csrf=True,client=None):
        c=client or self.client
        r=c.post("/api/"+path,json=payload,headers={"X-CSRF-Token":self.user["csrf"]} if csrf and self.user else {})
        self.assertEqual(r.status_code,expected,r.text)
        return r.json()
    def role(self,name):
        self.user=self.post("demo",{"role":name})["user"];return self.user
    def state(self):return self.client.get("/api/state").json()
    def test_roles_and_transitions(self):
        self.role("engineer")
        s=self.state();self.assertEqual(len(s["assets"]),68);self.assertNotIn("suppliers",s);self.assertNotIn("users",s);self.assertNotIn("observations",s)
        self.post("action",{"action":"inventory.adjust","payload":{"id":"SKU-201","change":2,"reason":"Test"}},403)
        p={"title":"Inspection request","type":"Maintenance","priority":"High","description":"Inspect sample equipment"}
        self.post("action",{"action":"request.create","payload":p},403,False)
        rec=self.post("action",{"action":"request.create","payload":p})["record"]
        self.assertIn(rec["id"],[r["id"] for r in self.state()["requests"]])
        self.role("manager")
        self.post("action",{"action":"request.status","payload":{"id":rec["id"],"status":"Completed"}},409)
        for status in ["In review","Approved","Completed"]:
            self.post("action",{"action":"request.status","payload":{"id":rec["id"],"status":status}})
        self.role("executive");s=self.state();self.assertEqual(len(s["observations"]),120);self.assertNotIn("assets",s)
        self.post("action",{"action":"request.status","payload":{"id":rec["id"],"status":"Completed"}},403)
        self.role("admin");self.assertTrue(any(r["entity"]==rec["id"] for r in self.state()["audit"]))
        second=TestClient(app);u=second.post("/api/demo",json={"role":"manager"}).json()["user"]
        r=second.post("/api/action",json={"action":"request.status","payload":{"id":rec["id"],"status":"In review"}},headers={"X-CSRF-Token":u["csrf"]})
        self.assertEqual(r.status_code,404)
    def test_inventory_maintenance_and_access(self):
        self.role("procurement")
        self.post("action",{"action":"inventory.adjust","payload":{"id":"SKU-201","change":-999,"reason":"Test"}},422)
        old=next(r["stock"] for r in self.state()["inventory"] if r["id"]=="SKU-201")
        self.post("action",{"action":"inventory.adjust","payload":{"id":"SKU-201","change":2,"reason":"Sample receipt"}})
        self.assertEqual(next(r["stock"] for r in self.state()["inventory"] if r["id"]=="SKU-201"),old+2)
        self.role("engineer")
        work=self.post("action",{"action":"maintenance.create","payload":{"asset":"AST-300","title":"Check seals","type":"Preventive","priority":"Low","due":"2026-12-29","assignee":"Maintenance team"}})["record"]
        self.post("action",{"action":"maintenance.status","payload":{"id":work["id"],"status":"Completed"}},409)
        self.post("action",{"action":"maintenance.status","payload":{"id":work["id"],"status":"In progress"}})
        self.post("action",{"action":"maintenance.status","payload":{"id":work["id"],"status":"Completed"}})
        self.role("admin")
        pending=next(r for r in self.state()["users"] if r["status"]=="Pending")
        self.post("action",{"action":"access.review","payload":{"id":pending["id"],"role":"procurement","status":"Approved"}})
        self.assertEqual(next(r["role"] for r in self.state()["users"] if r["id"]==pending["id"]),"procurement")
    def test_real_registration_and_revoke(self):
        p={"name":"Test user","email":"person@example.test","password":"Test-only-person!2026"}
        self.post("auth/register",p)
        self.post("auth/login",p,403)
        self.user=self.post("auth/login",{"email":"admin@example.test","password":"Test-only-password!2026"})["user"]
        r=next(x for x in self.state()["users"] if x["email"]==p["email"])
        self.post("action",{"action":"access.review","payload":{"id":r["id"],"status":"Approved","role":"engineer"}})
        member=TestClient(app);login=member.post("/api/auth/login",json=p);self.assertEqual(login.status_code,200,login.text)
        self.assertIn("httponly",login.headers["set-cookie"].lower())
        self.assertNotIn("users",member.get("/api/state").json())
        self.post("action",{"action":"access.review","payload":{"id":r["id"],"status":"Disabled","role":"engineer"}})
        self.assertEqual(member.get("/api/state").status_code,401)
        self.post("auth/logout",{})
        self.assertEqual(self.client.get("/api/state").status_code,401)
    def test_static_and_origins(self):
        self.assertEqual(self.client.get("/api/state").status_code,401)
        for f in ["/","/app.js","/styles.css","/seed.json","/media/industrial-complex.webp"]:
            self.assertEqual(self.client.get(f).status_code,200,f)
        self.assertEqual(self.client.post("/api/demo",json={"role":"admin"},headers={"Origin":"https://unrelated.example"}).status_code,403)
        self.assertEqual(self.client.get("/api/health").json()["mode"],"server")

if __name__=="__main__": unittest.main()
