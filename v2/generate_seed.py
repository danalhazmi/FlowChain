import csv,json
from pathlib import Path
from collections import defaultdict
ROOT=Path(__file__).resolve().parent
rows=list(csv.DictReader((ROOT/'data/operations.csv').open()))
obs=[]
for r in rows:
    obs.append(dict(date=r['Date'].split(' ')[0],asset=r['Asset_ID'],category=r['Category'],zone=r['Zone'],
        repairCost=float(r['Repair_Cost']),downtime=float(r['Downtime_Hours']),risk=float(r['Risk_Score']),
        reportedStock=int(r['Inventory_Stock']),loss=float(r['Total_Loss']),efficiency=float(r['Efficiency_Rating'])))
latest={}
for o in sorted(obs,key=lambda x:x['date']): latest[o['asset']]=o
assets=[]
names={'Structural':'Structural assembly','Hydraulic':'Hydraulic system','Electrical':'Electrical unit','Telemetry':'Telemetry module'}
for k,o in sorted(latest.items()):
    assets.append(dict(id=k,name=f"{names.get(o['category'],o['category'])} · {k[-3:]}",category=o['category'],zone=o['zone'],
        status='Review required' if o['risk']>=7 else 'Operational',risk=o['risk'],efficiency=o['efficiency'],lastObservation=o['date']))
suppliers=[{'id':'SUP-001','name':'Coastal Industrial Supply','category':'Mechanical components','region':'Western','status':'Approved','delivery':94,'lead':12,'risk':'Low'},
{'id':'SUP-002','name':'Gulf Process Equipment','category':'Hydraulic systems','region':'Eastern','status':'Approved','delivery':87,'lead':18,'risk':'Medium'},
{'id':'SUP-003','name':'Harbor Control & Sensors','category':'Instrumentation','region':'Western','status':'Under review','delivery':79,'lead':21,'risk':'High'},
{'id':'SUP-004','name':'Central Electrical Works','category':'Electrical spares','region':'Central','status':'Approved','delivery':96,'lead':7,'risk':'Low'},
{'id':'SUP-005','name':'Red Sea Freight Services','category':'Transport & logistics','region':'Western','status':'Approved','delivery':91,'lead':9,'risk':'Low'},
{'id':'SUP-006','name':'Eastern Materials Group','category':'Structural materials','region':'Eastern','status':'Under review','delivery':83,'lead':16,'risk':'Medium'}]
maintenance=[]
review=[a for a in assets if a['status']=='Review required'][:6]
for n,a in enumerate(review):
    maintenance.append({'id':f'WO-{1001+n}','asset':a['id'],'title':['Inspect pressure and seals','Verify condition and connections','Review performance trend','Scheduled component inspection','Inspect vibration / telemetry','Preventive service'][n], 'type':'Corrective' if n<3 else 'Preventive','priority':['High','High','Medium','Medium','Low','Medium'][n], 'status':['Open','In progress','Open','Scheduled','Completed','Scheduled'][n], 'due':f'2026-12-{28+n%3}', 'assignee':['Maintenance team','Electrical team','Maintenance team','Reliability team','Maintenance team','Reliability team'][n]})
inventory=[]
parts=[('Hydraulic seal kit','Hydraulic',24,12, 'SUP-002'),('Industrial sensor','Telemetry',7,12,'SUP-003'),('Control relay','Electrical',35,15,'SUP-004'),('Filter cartridge','Hydraulic',18,8,'SUP-002'),('Structural fastener set','Structural',62,20,'SUP-006'),('Terminal block','Electrical',9,10,'SUP-004'),('Sensor cable','Telemetry',26,10,'SUP-003'),('Mechanical coupling','Structural',4,8,'SUP-001')]
for n,(name,category,stock,reorder,supplier) in enumerate(parts):
    inventory.append({'id':f'SKU-{201+n}','name':name,'category':category,'stock':stock,'reorder':reorder,'supplier':supplier,'location': ['Yanbu Industrial City','Jubail Industrial City','Jeddah Islamic Port'][n%3]})
requests=[{'id':'REQ-301','title':'Replenish telemetry spare parts','type':'Inventory','priority':'High','status':'Submitted','owner':'Procurement specialist','ownerId':'','date':'2026-12-27','description':'Review stock levels and order eligible spares.'},
{'id':'REQ-302','title':'Authorize hydraulic inspection','type':'Maintenance','priority':'High','status':'In review','owner':'Maintenance engineer','ownerId':'','date':'2026-12-27','description':'Review proposed corrective maintenance job.'},
{'id':'REQ-303','title':'Review supplier qualification','type':'Supplier','priority':'Medium','status':'Approved','owner':'Procurement specialist','ownerId':'','date':'2026-12-26','description':'Review supporting vendor information.'},
{'id':'REQ-304','title':'Replace control relay stock','type':'Inventory','priority':'Low','status':'Completed','owner':'Procurement specialist','ownerId':'','date':'2026-12-25','description':'Completed sample replenishment process.'}]
out={'observations':obs,'assets':assets,'maintenance':maintenance,'suppliers':suppliers,'inventory':inventory,'requests':requests}
(ROOT/'static'/'seed.json').write_text(json.dumps(out,separators=(',',':'),ensure_ascii=False))
print({k:len(v) for k,v in out.items()})
