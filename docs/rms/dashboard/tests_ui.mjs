// Optional, dependency-free real-browser smoke test. Uses an isolated temporary profile and fake project.
import {spawn} from "node:child_process";
import {mkdtemp,writeFile,mkdir,copyFile,rm,access} from "node:fs/promises";
import os from "node:os";import path from "node:path";import {fileURLToPath} from "node:url";import assert from "node:assert/strict";
const here=path.dirname(fileURLToPath(import.meta.url)),temp=await mkdtemp(path.join(os.tmpdir(),"og-board-test-")),root=path.join(temp,"project/docs/rms/dashboard");
const bins=[process.env.CHROME_BIN,"/Applications/Google Chrome.app/Contents/MacOS/Google Chrome","/usr/bin/google-chrome","/usr/bin/chromium"].filter(Boolean);let browser,server,exe;
const delay=ms=>new Promise(ok=>setTimeout(ok,ms));
async function until(fn,description){for(let i=0;i<80;i++){if(await fn())return;await delay(100);}throw Error("timeout: "+description);}
try{
 for(const candidate of bins){try{await access(candidate);exe=candidate;break;}catch{}}
 if(!exe)throw Error("Set CHROME_BIN to an installed Chrome/Chromium executable. Nothing is downloaded.");
 await mkdir(root,{recursive:true});for(const p of ["serve.py","index.html","app.js","styles.css"])await copyFile(path.join(here,p),path.join(root,p));
 await writeFile(path.join(root,"status.json"),JSON.stringify({updated_at:"2025-01-01T00:00:00Z",headline:"Recorded checkpoint",founder_ask:"No decision",next_checkpoint:"Tomorrow",lanes:[{id:"m",name:"Memory",state:"Waiting",summary:"Two runs verified",next:"Try alternate",agents:[{name:"Atlas",role:"research",state:"done"}]}]}));
 await writeFile(path.join(root,"reports.jsonl"),[{at:"2025-01-01T00:00:01Z",title:"First observation",kind:"finding",agent:"Atlas",lane:"m",summary:"<script>alert(1)</script> stays text."},{at:"2025-01-01T00:01:01Z",title:"Second decision",kind:"decision",agent:"Tess",lane:"m",summary:"Hold the comparison."}].map(JSON.stringify).join("\n"));
 await writeFile(path.join(root,"../MASTER_BUILD_PLAN.md"),"# Example source\n<em>inert</em>");server=spawn("python3",["-B","serve.py","--port","0"],{cwd:root,stdio:["ignore","pipe","pipe"]});
 let banner="";server.stdout.on("data",x=>banner+=x);await until(()=>banner.includes("http://"),"local HTTP start");const url=banner.match(/http:\/\/127\.0\.0\.1:\d+\//)[0];
 browser=spawn(exe,["--headless=new","--remote-debugging-pipe","--disable-background-networking","--disable-component-update","--disable-sync","--no-first-run","--no-default-browser-check","--disable-extensions","--disable-gpu","--metrics-recording-only","--host-resolver-rules=MAP * ~NOTFOUND, EXCLUDE localhost, EXCLUDE 127.0.0.1","--user-data-dir="+path.join(temp,"chrome")],{stdio:["ignore","ignore","ignore","pipe","pipe"]});
 let buf="",serial=0,sess=null;const pending=new Map(),errors=[];
 browser.stdio[4].on("data",d=>{buf+=d.toString();let end;while((end=buf.indexOf("\0"))>=0){const raw=buf.slice(0,end);buf=buf.slice(end+1);if(!raw)continue;const m=JSON.parse(raw),p=pending.get(m.id);if(p){pending.delete(m.id);clearTimeout(p.timer);if(m.error)p.no(Error(m.error.message));else p.ok(m.result);}else if(m.method==="Runtime.exceptionThrown")errors.push(m.params.exceptionDetails.text);}});
 const send=(method,params={},sessionId=sess)=>new Promise((ok,no)=>{const id=++serial,timer=setTimeout(()=>{pending.delete(id);no(Error("No browser response: "+method));},8000);pending.set(id,{ok,no,timer});browser.stdio[3].write(JSON.stringify({id,method,params,...(sessionId?{sessionId}:{})})+"\0");});
 const {targetId}=await send("Target.createTarget",{url:"about:blank"});sess=(await send("Target.attachToTarget",{targetId,flatten:true})).sessionId;
 await send("Runtime.enable");await send("Page.enable");await send("Page.navigate",{url});
 const run=async expression=>{const r=await send("Runtime.evaluate",{expression,returnByValue:true,awaitPromise:true});if(r.exceptionDetails)throw Error(r.exceptionDetails.text);return r.result.value;};
 await until(()=>run("document.getElementById('headline')?.textContent==='Recorded checkpoint'"),"dashboard render").catch(async e=>{console.error(await run("JSON.stringify([location.href,document.title,document.body?.innerText.slice(0,500)])"),errors);throw e;});
 assert.equal(await run("document.getElementById('fresh').textContent"),"Last report ≥1h ago");
 await run("document.querySelector('.lane summary').click()");assert.equal(await run("document.querySelector('.lane details').open"),true);
 await run("document.querySelector('[data-tab=journal]').click()");assert.equal(await run("document.querySelectorAll('.entry').length"),2);
 await run("const k=document.getElementById('kind');k.value='decisions';k.dispatchEvent(new Event('change'))");assert.equal(await run("document.querySelector('.entry h3').textContent"),"Second decision");
 await run("const q=document.getElementById('search');q.value='missing';q.dispatchEvent(new Event('input'))");assert.match(await run("document.getElementById('feed').textContent"),/No briefs match/);
 await run("document.querySelector('[data-tab=library]').click();document.querySelector('[data-id=build-plan]').click()");
 await until(()=>run("document.getElementById('doc-text').textContent.includes('<em>inert</em>')"),"inert source preview");assert.equal(await run("document.querySelector('#doc-text em')"),null);
 await send("Emulation.setDeviceMetricsOverride",{width:375,height:812,deviceScaleFactor:1,mobile:true});
 for(const tab of ["overview","journal","library"]){await run("document.querySelector('[data-tab="+tab+"]').click()");assert.equal(await run("document.documentElement.scrollWidth<=innerWidth"),true,"mobile overflow: "+tab);}
 // Deep links and the default tell the story first; byte-verified evidence is opt-in.
 const proofCases=[["missing","whether Operations had matched","request the missing corrected source"],["clean","it confirmed that the team had matched","MATCHED at CXL-14"]];
 for(const [variant,story,raw] of proofCases){
   await send("Page.navigate",{url:url+"#review-"+variant});
   await until(()=>run("document.querySelector('#review-"+variant+"-choice')?.getAttribute('aria-pressed')==='true' && !document.getElementById('overview').hidden"),"phone link "+variant);
   assert.equal(await run("document.querySelector('#review-"+variant+"-text').innerText.includes("+JSON.stringify(story)+")"),true);
   assert.equal(await run("document.querySelector('#review-"+variant+"-text').innerText.includes('other ticket was unrelated')"),true);
   assert.equal(await run("document.querySelector('#review-"+variant+"-proof').open"),false);
   assert.equal(await run("document.querySelector('#review-"+variant+"-text').innerText.includes('known cut')"),false);
   await run("document.querySelector('#review-"+variant+"-proof summary').click()");
   assert.equal(await run("document.querySelector('#review-"+variant+"-text').innerText.includes("+JSON.stringify(raw)+")"),true);
   assert.equal(await run("document.documentElement.scrollWidth<=innerWidth"),true);
 }
 await writeFile(path.join(root,"status.json"),"garbled");await run("document.getElementById('refresh').click();");await until(()=>run("document.getElementById('warnings').textContent.includes('status file')"),"bad file warning");
 assert.deepEqual(errors,[]);console.log("Chrome UI smoke passed: founder brief + stale marker, roster disclosure, category and text filters, inert document rendering, 375px layout (3 views), malformed data recovery; no JS exceptions.");
}finally{
 for(const child of [browser,server]){if(child&&child.exitCode===null&&child.signalCode===null){const done=new Promise(ok=>child.once("exit",ok));child.kill("SIGTERM");await Promise.race([done,delay(1000)]);}}
 await rm(temp,{recursive:true,force:true,maxRetries:4,retryDelay:125});
}
