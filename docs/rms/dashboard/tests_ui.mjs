// Optional, dependency-free real-browser smoke test. Uses an isolated temporary profile and fake project.
import {spawn} from "node:child_process";
import {mkdtemp,writeFile,mkdir,copyFile,rm,access} from "node:fs/promises";
import os from "node:os";import path from "node:path";import {fileURLToPath} from "node:url";import assert from "node:assert/strict";
const here=path.dirname(fileURLToPath(import.meta.url)),temp=await mkdtemp(path.join(os.tmpdir(),"og-board-test-")),root=path.join(temp,"project/docs/rms/dashboard");
const bins=[process.env.CHROME_BIN,"/Applications/Google Chrome.app/Contents/MacOS/Google Chrome","/usr/bin/google-chrome","/usr/bin/chromium"].filter(Boolean);let browser,server,exe;const live=process.argv.includes("--existing-readiness");let url;
const delay=ms=>new Promise(ok=>setTimeout(ok,ms));
async function until(fn,description){for(let i=0;i<80;i++){if(await fn())return;await delay(100);}throw Error("timeout: "+description);}
try{
 for(const candidate of bins){try{await access(candidate);exe=candidate;break;}catch{}}
 if(!exe)throw Error("Set CHROME_BIN to an installed Chrome/Chromium executable. Nothing is downloaded.");
 if(!live){
 await mkdir(root,{recursive:true});for(const p of ["serve.py","index.html","app.js","styles.css"])await copyFile(path.join(here,p),path.join(root,p));
 await writeFile(path.join(root,"status.json"),JSON.stringify({updated_at:"2025-01-01T00:00:00Z",headline:"Recorded checkpoint",founder_ask:"No decision",next_checkpoint:"Tomorrow",lanes:[{id:"m",name:"Memory",state:"Waiting",summary:"Two runs verified",next:"Try alternate",agents:[{name:"Atlas",role:"research",state:"done"}]}]}));
 await writeFile(path.join(root,"reports.jsonl"),[{at:"2025-01-01T00:00:01Z",title:"First observation",kind:"finding",agent:"Atlas",lane:"m",summary:"<script>alert(1)</script> stays text."},{at:"2025-01-01T00:01:01Z",title:"Second decision",kind:"decision",agent:"Tess",lane:"m",summary:"Hold the comparison."}].map(JSON.stringify).join("\n"));
 await writeFile(path.join(root,"../MASTER_BUILD_PLAN.md"),"# Example source\n<em>inert</em>");server=spawn("python3",["-B","serve.py","--port","0"],{cwd:root,stdio:["ignore","pipe","pipe"]});
 let banner="";server.stdout.on("data",x=>banner+=x);await until(()=>banner.includes("http://"),"local HTTP start");url=banner.match(/http:\/\/127\.0\.0\.1:\d+\//)[0];
 }else{url="http://127.0.0.1:8765/#readiness";}
 browser=spawn(exe,["--headless=new","--remote-debugging-pipe","--disable-background-networking","--disable-component-update","--disable-sync","--no-first-run","--no-default-browser-check","--disable-extensions","--disable-gpu","--metrics-recording-only","--host-resolver-rules=MAP * ~NOTFOUND, EXCLUDE localhost, EXCLUDE 127.0.0.1","--user-data-dir="+path.join(temp,"chrome")],{stdio:["ignore","ignore","ignore","pipe","pipe"]});
 let buf="",serial=0,sess=null;const pending=new Map(),errors=[];
 browser.stdio[4].on("data",d=>{buf+=d.toString();let end;while((end=buf.indexOf("\0"))>=0){const raw=buf.slice(0,end);buf=buf.slice(end+1);if(!raw)continue;const m=JSON.parse(raw),p=pending.get(m.id);if(p){pending.delete(m.id);clearTimeout(p.timer);if(m.error)p.no(Error(m.error.message));else p.ok(m.result);}else if(m.method==="Runtime.exceptionThrown")errors.push(m.params.exceptionDetails.text);}});
 const send=(method,params={},sessionId=sess)=>new Promise((ok,no)=>{const id=++serial,timer=setTimeout(()=>{pending.delete(id);no(Error("No browser response: "+method));},8000);pending.set(id,{ok,no,timer});browser.stdio[3].write(JSON.stringify({id,method,params,...(sessionId?{sessionId}:{})})+"\0");});
 const {targetId}=await send("Target.createTarget",{url:"about:blank"});sess=(await send("Target.attachToTarget",{targetId,flatten:true})).sessionId;
 await send("Runtime.enable");await send("Page.enable");await send("Page.navigate",{url});
 const run=async expression=>{const r=await send("Runtime.evaluate",{expression,returnByValue:true,awaitPromise:true});if(r.exceptionDetails)throw Error(r.exceptionDetails.text);return r.result.value;};
 if(live){
   await until(()=>run("location.hash==='#readiness' && !document.getElementById('readiness-body')?.hidden && !document.getElementById('overview').hidden"),"scoped readiness deep link");
   for(const [width,mobile] of [[1100,false],[375,true]]){
    await send("Emulation.setDeviceMetricsOverride",{width,height:845,deviceScaleFactor:1,mobile});
    const snap=await run("JSON.parse(document.getElementById('readiness-snapshot').textContent)");
    assert.equal(snap.components.length,15);assert.equal(snap.production_target,150);
    assert.equal(await run("document.getElementById('mvp-value').innerText"),"≈ "+Math.round(snap.mvp_score));
    assert.equal(await run("document.getElementById('mvp-bar').value"),snap.mvp_score);
    assert.equal(await run("document.getElementById('hardening-value').innerText"),snap.hardening_earned+" / 50 hardening credits");
    assert.equal(await run("document.getElementById('next-proof-title').innerText"),snap.next_checkpoint.title);
    await run("document.getElementById('next-proof-details').open=false;document.querySelector('#next-proof-details>summary').click()");
    assert.equal(await run("document.getElementById('next-proof-criteria').innerText"),snap.next_checkpoint.proof.join("\n"));
    await run("document.getElementById('readiness-breakdown').open=false;document.querySelector('#readiness-breakdown>summary').click()");
    assert.equal(await run("document.querySelectorAll('#readiness-components>.ready-component>summary>strong').length"),15);
    await run("{const row=document.querySelector('#readiness-components>.ready-component');row.open=false;row.querySelector('summary').click();}");
    assert.equal(await run("document.querySelector('#readiness-components>.ready-component .component-proof').innerText.includes("+JSON.stringify(snap.components[0].next)+")"),true);
    assert.deepEqual(await run("Array.from(document.querySelectorAll('#draft-evidence .draft-verdict code'),el=>el.innerText)"),["ok","ok","ok"]);
    await run("document.getElementById('review-clean-choice').click()");assert.equal(await run("document.getElementById('review-clean-text').innerText.includes('ready to close')"),true);
    await run("document.getElementById('review-missing-choice').click()");assert.equal(await run("document.getElementById('review-missing-text').innerText.includes('Keep the ticket open')"),true);
    await run("document.querySelector('[data-tab=journal]').click()");assert.equal(await run("document.getElementById('journal').hidden"),false);
    await run("document.querySelector('[data-tab=library]').click()");assert.equal(await run("document.getElementById('library').hidden"),false);
    await run("document.querySelector('a[href=\"#readiness\"]').click()");await until(()=>run("!document.getElementById('overview').hidden"),"same-hash mast link");
    const ticks=await run("Array.from(document.querySelectorAll('.readiness-ticks span'),e=>{const b=e.getBoundingClientRect();return {left:b.left,right:b.right};})");
    assert(ticks[0].right<=ticks[1].left && ticks[1].right<=ticks[2].left,"overlapping milestones at "+width);
    assert.equal(await run("document.documentElement.scrollWidth<=innerWidth"),true,"horizontal overflow at "+width);
   }
   assert.deepEqual(errors,[]);console.log("Existing local Fieldnotes verified at 1100px and 375px: 15 weighted components, earned MVP and separate hardening, both milestones, expandable integration proof, prior controls. No new listener.");
 }else{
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
 // Founder comparison: same wording verdict does not mean the same evidence.
 await run("document.querySelector('[data-tab=overview]').click()");
 assert.deepEqual(await run("Array.from(document.querySelectorAll('#draft-evidence .draft-verdict code'),el=>el.innerText)"),["ok","ok","ok"]);
 assert.deepEqual(await run("Array.from(document.querySelectorAll('#draft-evidence .evidence-comparison strong'),el=>el.innerText)"),["No order evidence.","The order status was supported.","Only the fill was supported."]);
 assert.equal(await run("document.querySelector('#draft-evidence').innerText.includes('no delivery receipt')"),true);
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
 }
}finally{
 for(const child of [browser,server]){if(child&&child.exitCode===null&&child.signalCode===null){const done=new Promise(ok=>child.once("exit",ok));child.kill("SIGTERM");await Promise.race([done,delay(1000)]);}}
 await rm(temp,{recursive:true,force:true,maxRetries:4,retryDelay:125});
}
