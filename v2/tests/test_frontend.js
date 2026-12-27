'use strict';
// Smoke-test DOM markup generation and browser-demo actions without a browser engine.
// Actual CSS rendering and real user interaction must be checked in a browser.
const fs=require('fs'),path=require('path'),vm=require('vm'),assert=require('assert');
const root=path.resolve(__dirname,'../static');
const seed=JSON.parse(fs.readFileSync(path.join(root,'seed.json'),'utf8'));
const elements={'#app':{innerHTML:''},'#modal':{},'#toast':{},'#results':{innerHTML:''}};
const document={querySelector:k=>elements[k],addEventListener:()=>{}};
const context=vm.createContext({
 document,window:{addEventListener:()=>{}},location:{hash:''},structuredClone,
 setTimeout:()=>{},clearTimeout:()=>{},console,Date,Math,
 fetch:async url=>url==='seed.json'?{ok:true,json:async()=>seed}:{ok:false,json:async()=>({detail:'Static demo'})}
});
vm.runInContext(fs.readFileSync(path.join(root,'app.js'),'utf8'),context);
const run=code=>vm.runInContext(code,context);
const render=k=>{run("location.hash='#/"+k+"';render()");assert(elements['#app'].innerHTML.includes('workheader'));};
(async()=>{
 await new Promise(resolve=>setImmediate(resolve));
 assert(elements['#app'].innerHTML.includes('Keep industry'));
 let pages=0;
 for(const role of ['admin','manager','engineer','procurement','executive']){
  await run("openRole('"+role+"')");
  for(const k of run("['overview',...user.permissions]")){
   render(k);pages++;
   if(k==='overview')assert(elements['#app'].innerHTML.includes('site-ledger'));
   if(k==='maintenance')assert(elements['#results'].innerHTML.includes('lane-header'));
   if(k==='suppliers')assert(elements['#results'].innerHTML.includes('supplier-row'));
   if(k==='inventory')assert(elements['#results'].innerHTML.includes('stock-track'));
   if(k==='requests')assert(elements['#results'].innerHTML.includes('steps'));
  }
 }
 await run("openRole('admin')");render('overview');
 for(const name of run("summary.zones.map(s=>s.name)")){
  run("selectedSite="+JSON.stringify(name)+";render()");
  assert(elements['#app'].innerHTML.includes('aria-pressed="true"'));
 }
 await run("openRole('engineer')");
 run("browserAction('request.create',{title:'Demo request',description:'Test request',type:'Maintenance',priority:'High'})");
 let id=run("store.requests.at(-1).id");
 assert.throws(()=>run("browserAction('request.status',{id:"+JSON.stringify(id)+",status:'In review'})"));
 await run("openRole('manager')");
 run("browserAction('request.status',{id:"+JSON.stringify(id)+",status:'In review'})");
 assert.equal(run("store.requests.at(-1).status"),'In review');
 await run("openRole('engineer')");
 run("browserAction('maintenance.status',{id:'WO-1001',status:'Scheduled'})");
 assert.equal(run("store.maintenance.find(x=>x.id==='WO-1001').status"),'Scheduled');
 await run("openRole('procurement')");
 let old=run("store.inventory.find(x=>x.id==='SKU-201').stock");
 run("browserAction('inventory.adjust',{id:'SKU-201',change:-2,reason:'Test issue'})");
 assert.equal(run("store.inventory.find(x=>x.id==='SKU-201').stock"),old-2);
 await run("openRole('executive')");
 assert.throws(()=>run("browserAction('inventory.adjust',{id:'SKU-201',change:99,reason:'Denied'})"));
 console.log('PASS:',pages,'role/page combinations, site selection, workflow actions, permission restrictions.');
})().catch(e=>{console.error(e);process.exit(1);});
